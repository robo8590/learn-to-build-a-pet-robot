# Rover: wheels, control and navigation

## Two computers

| Raspberry Pi 5 8 GB | ESP32-S3 |
| --- | --- |
| ROS 2 Jazzy | 500–1000 Hz motor loop |
| Nav2, SLAM, AMCL | 4× encoder read (PCNT hardware) |
| Camera (RGB-D + RGB), vision | 4× wheel PID |
| Sparky stack (ASR, TTS, LLM client) | Mecanum inverse kinematics |
| Display, audio, **the display's two servos (STS3215)**, later an arm | Odometry integration → `/odom` |
| Head battery / docking state machine | IMU, robot battery gauge |
| | Watchdog: stops motors if the Pi stalls |

Linux scheduling jitter cannot close a motor loop, and a Pi hang must not leave
the robot driving. This split is the reason for the second MCU.

## ESP32-S3 (MKE-K01, N4)

DevKitC-1 compatible: official ESP32-S3-WROOM-1 module, CH343P USB-UART for
flashing, separate native USB OTG for micro-ROS, GPIO headers, RGB LED on
GPIO 48, RESET/BOOT buttons. N4 (4 MB flash, no PSRAM) is sufficient — PSRAM is
only for on-device vision and costs GPIO 33–37.

Why this chip: **four PCNT units** = four hardware quadrature decoders, zero CPU
cost; dual core so the control loop is never preempted by USB.

## Pins

| Function | Pins | Count |
| --- | --- | --- |
| 4× BTS7960 (RPWM / LPWM) | front left 15/16, front right 17/14, rear left 10/11, rear right 12/13 | 8 |
| 4× encoder (A / B) | front left 42/41, front right 40/39, rear left 38/47, rear right 21/18 | 8 |
| MPU6050, I²C | SDA 8, SCL 9 | 2 |
| Battery voltage behind the relays ([stop button](stop-button.md)) | 1, through a divider | 1 |
| All drivers on (`EN`), with 10 kΩ to ground | 36 | 1 |
| Motor current (`IS`), kept free, **not connected** | 4, 5, 6, 7 | 4 |
| Arm + display servos | — | 0 (the Pi has them, through the servo adapters) |
| micro-ROS | native USB (19/20) | 0 |
| **Total** | 2, 35 and 37 stay free | **24** |

**The pins are proposed.** 35 to 37 are free only on the N4. Compare the list with the labels on the real MKE-K01 before wiring.

Avoid: 19/20 (USB), 26–32 (flash), 33/34 (not brought out), 48 (LED), 0/3/45/46 (strapping),
43/44 (UART0 console).

**The drivers' enable inputs, proposed:** join `R_EN` and `L_EN` of all four boards in a lever connector, with 10 kΩ to ground, and switch them from pin 36.
With one button, motor power and the ESP32 start together. Tied to 3.3 V, the drivers could be on while the PWM pins are still undefined, and the
wheels could twitch. The program sets all PWM outputs to zero first, then pin 36 high. By its data sheet, pin 36 has no pull-up at start
and is not in the list of pins with a short pulse at power-up. VERIFY with a meter that it stays low from switch-on until then, and also while the ESP32 is being programmed. RPWM and LPWM alone set the direction.

**Proposed, to check on the real parts before wiring:**

- **BTS7960 `VCC`:** read the name of the small logic chip on the board. A 74HC244 at 5 V needs about
  3.5 V to read a high signal, and the ESP32 gives 3.3 V. So feed `VCC` with 3.3 V if it is an HC type,
  and with 5 V if it is an HCT type. Check on one motor before wiring four.
- **Encoders:** feed them with 3.3 V. If they do not count cleanly, use 5 V and a level shifter on all
  eight signals. The ESP32's inputs must never see 5 V.

## Motor drivers

| Property | Why BTS7960 |
| --- | --- |
| Interface | PWM + DIR straight into ESP32 LEDC; no bus in the control loop |
| Resolution | 12–14 bit at 20 kHz — above audible |
| Control | one register write, no vendor library |
| Headroom | 43 A means a 5 A stall is thermally invisible; no latch-off |
| Current sense | `IS` pin could give rough stall/jam detection, not connected yet |
| Voltage | works to 27 V, so a future 4S pack is not a driver replacement |

The current rating is not the requirement — the direct PWM interface is.

## Four mecanum wheels

Chosen because the reference platforms use it and because it gives three degrees
of freedom on the floor: forward, strafe, and rotate independently. The concrete
wins for this robot:

- Strafe sideways to align with a charging dock without turning.
- Keep the camera on a person's face while moving around a table.
- Correct lateral position while facing a table square-on for the arm.

Costs, accepted:

| Cost | Effect |
| --- | --- |
| Efficiency | 25–40 % of torque lost to roller slip; 333 RPM feels like ~200 |
| Floor dependence | hard, flat surfaces only; rugs, thresholds, cable runs are hazards |
| Odometry | lateral roller slip is invisible; `vy` is unreliable, so fuse the IMU |
| Contact | all four wheels must touch; the frame is aluminium plate and steel brackets, not printed |
| Tuning | per-wheel kinematics and a holonomic controller |

L/R layout (X configuration): **FL = L, FR = R, RL = R, RR = L**. Swapping sides
makes the robot spin instead of strafe.

## Motor numbers

| Spec | Value |
| --- | --- |
| Rated | 12 V, 333 RPM no-load, 250 RPM loaded |
| Gearbox | 30:1 |
| Encoder | Hall AB, 11 PPR per channel |
| Torque | 3.5 kg·cm rated, 5 kg·cm max |
| Current | 120 mA idle, ~1 A rated |
| Shaft | **6 mm** D-shaft |

Derived:

| Quantity | Value |
| --- | --- |
| Counts per wheel revolution | 11 × 4 × 30 = **1320** |
| Wheel circumference (80 mm) | 251.3 mm |
| Resolution | **0.19 mm per count** |
| Top speed at 333 RPM | **1.39 m/s** |
| Practical Nav2 speed | 0.3–0.5 m/s |

Coupling: **6 mm** variant. Set screw on the D-flat, threadlocker applied, and
runout checked by hand before powering up — a cocked coupling shakes the chassis
and corrupts depth-camera scans.

## Kinematics

Per-wheel linear speed for a mecanum base, with x forward, y left, ω positive
counter-clockwise, and `k = Lx + Ly` (half wheelbase + half track):

```
w_FL = ( vx - vy - k·ω ) / r
w_FR = ( vx + vy + k·ω ) / r
w_RL = ( vx + vy - k·ω ) / r
w_RR = ( vx - vy + k·ω ) / r
```

Forward kinematics for `/odom` is the same matrix solved backwards, integrating
each wheel's measured distance.

**Verify the signs on the bench**, not on paper: command pure `vy > 0` and
confirm the robot strafes left; command pure `ω` and confirm it rotates in place
with all four wheels contributing. Sign errors here are the most common mecanum
bug and look like "the robot dances instead of driving".

## Control loops

| Loop | Rate | Notes |
| --- | --- | --- |
| Encoder sampling | 1 kHz | PCNT hardware read |
| Wheel PID | 500–1000 Hz | PI with feed-forward; clamp integral |
| Odometry publish | 30–50 Hz | `/odom` + `odom → base_link` |
| IMU read | 100–200 Hz | heading rate for fusion |
| `/cmd_vel` timeout | 0.3 s | stop on loss (watchdog) |

Practical details:

- **Deadband:** a GB37-520 does not move below ~15–25 % duty. Build a
  duty-vs-speed calibration table at boot, or the robot will refuse small
  corrections.
- **Voltage compensation:** scale duty by `12.0 / measured_pack_voltage` so a
  fresh pack and a flat pack behave the same.
- **Covariance:** publish honest non-zero `pose.covariance`. Publishing zeros
  tells the EKF the odometry is perfect and makes fusion actively worse.
- **Current limit, not in version 1:** leave the BTS7960's `IS` pins **unconnected.** They give a voltage that grows with the current, and it can pass the ESP32's 3.3 V: with 10 kΩ on the board and a
  ratio of 8500 to 1, already at about 2.8 A ([a seller's formula](https://envistiamall.com/blogs/learn/bts7960-double-43a-high-power-motor-driver-module-user-guide), read as a search extract, not Infineon's data
  sheet). In a fault it can be higher still. First measure the resistor on the real board and plan a divider. Until then a stall shows in the encoders: power on, wheel not turning.

## Odometry and calibration

Targets: **1–2 % distance error**, **1–2° per 360° turn**.

1. Command 3 m straight; compare with the reported distance; scale wheel radius.
2. Command ten 360° turns; compare total heading; scale wheelbase/track.
3. Optional UMBmark square to separate systematic from random error.

Confirm with `ros2 run tf2_ros tf2_echo odom base_link` while pushing the robot
by hand: pose moves when pushed, stops when stopped.

Fusion: wheel odometry + MPU6050 through `robot_localization` (EKF) publish
`odom → base_link`; `slam_toolbox` or AMCL supplies `map → odom`.

## Nav2 sketch

| Item | Value |
| --- | --- |
| Controller | MPPI or DWB with holonomic support |
| Footprint | ~0.34 × 0.32 m, or a circular radius of 0.23 m |
| Max velocity | 0.4 m/s forward, 0.25 m/s lateral |
| Max rotation | 0.8 rad/s |
| Local costmap | rolling window ~3 m, RGB-D point-cloud obstacle layer |
| Global costmap | map + inflation ~0.35 m |
| Sensors | depth camera (`/depth/image`, point cloud), `/odom`, `/tf`, IMU |
| Recoveries | clear costmaps, turn on the spot. No backing up: nothing sees behind the robot ([safety rules](safety.md)) |
