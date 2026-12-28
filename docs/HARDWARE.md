# Sparky Hardware — Mobile Platform

Build sheet for the Raspberry Pi 5 robot platform: parts, power, movement, and
body. This is the lab platform used to learn ROS 2 and movement; it is **not**
assumed to become Sparky's final body. For the application architecture see
[`ARCHITECTURE.md`](ARCHITECTURE.md); for install steps see [`SETUP.md`](SETUP.md).

Status: parts selected against local availability; dimensions and masses are
targets until the frame is built.

## 1. Goals and non-goals

| Goal | Detail |
| --- | --- |
| Learn ROS 2 properly | SLAM, Nav2, tf, odometry, docking |
| Indoor navigation | room to room, not a desk toy |
| Holds a screen | display for face/status; driven by the Pi |
| Carries an arm later | mounting points and power reserved now |
| Self-docking | charge contacts and battery telemetry from day one |

| Non-goal | Why |
| --- | --- |
| Balancing / two wheels | explicit deferral; a balance loop would have to live on an MCU and is a separate project |
| Legs / wheel-legged | open-source reference exists (Upkie) but out of scope |
| LanderPi / M3 Pro clone exactness | capability parity with local parts and our own ROS 2 distro |
| Becoming Sparky's final body | separate future decision |

## 2. System split

| Raspberry Pi 5 8 GB | ESP32-S3 |
| --- | --- |
| ROS 2 Jazzy | 500–1000 Hz motor loop |
| Nav2, SLAM, AMCL | 4× encoder read (PCNT hardware) |
| Camera (RGB-D + RGB), vision | 4× wheel PID |
| Sparky stack (ASR, TTS, LLM client) | Mecanum inverse kinematics |
| Display, audio, **SO-ARM101 + display tilt (STS3215)** | Odometry integration → `/odom` |
| Head battery / docking state machine | IMU, robot battery gauge |
| | Watchdog: stops motors if the Pi stalls |

Linux scheduling jitter cannot close a motor loop, and a Pi hang must not leave
the robot driving. This split is the reason for the second MCU.

## 3. Parts

### 3.1 Existing

| Part | Role |
| --- | --- |
| Raspberry Pi 5, 8 GB | compute |
| Aluminium active cooler (Hshop) | cooling, between the Pi and the M.2 board. Not the Raspberry Pi model; the shop gives no size |
| Waveshare PCIe-to-M.2 (D) adapter | NVMe over PCIe FPC, on top of the Pi on four brass spacers, with its own 40 mm cable |
| Lexar 2280 250 GB NVMe | boot + ROS 2 workspace |
| Waveshare 7inch HDMI LCD (H), no case (Hshop 14628) | face/status display — 1024 × 600 IPS, 5-point capacitive touch, HDMI + VGA, 5 V from UPS Module 3S (§4.2) |
| INMP441 I2S MEMS mic module (standalone breakout, Hshop) | ASR input (left channel only), round 18 mm board, on cable in `pod_base` front port to the Pi 40-pin; `snd_rpi_googlevoicehat_soundcard` is a *software* overlay only — **no audio HAT board exists in the build** (§6) |
| Comfast CF-922AC USB Wi-Fi adapter | network. Required: the user found the Pi's own Wi-Fi too weak with the hardware attached. Behind the pod (§9.6) |
| 1× mini speaker 3 W 8 Ω enclosed (Hshop, 31 × 70 × 16.65 mm) | TTS output, mounted inside `pod_base` front bay, driven by compact 3 W audio amp (§6) |

### 3.2 Drivetrain and control

| Part | Qty | Spec |
| --- | --- | --- |
| GB37-520 gearmotor | 4 | 12 V, 333 RPM, 30:1, Hall AB encoder |
| Mecanum wheel | 4 | 80 mm Ø × **37.4 mm wide** (hshop drawing), L+R pairs, 6.7 mm hex bore |
| Motor bracket | 4 | 37 mm, 3 mm steel L-bracket (hshop drawing matches `cad/params.py`) |
| Coupling | 4 | 6 mm bore × 12 mm hex × 18 mm long (hshop 12×18 listing). **Does not match the part owned**, which is 6.7 mm hex × 19 mm long like the wheel's bore; to fix with the rover work |
| Base plate | 1 | 300 × 236 × 2 mm aluminium, cut from `cad/out/` |
| Upper plate | 1 | 300 × 236 × 3 mm aluminium, cut from `cad/out/` |
| Standoff | 4 | M3, 60 mm, aluminium |
| BTS7960 H-bridge module | 5 | one spare |
| MKE-K01 ESP32-S3 dev kit | 2 | N4, DevKitC-1 compatible, one spare |
| MPU6050 | 1 | 6-axis IMU, I²C |

### 3.3 Sensing and power

| Part | Qty | Spec |
| --- | --- | --- |
| RGB-D depth camera | 1 | generic envelope ~95×25×37 mm (VERIFY model, D405/D435 class), USB3, left on the display top rail (§9.5) |
| Good RGB overview camera | 1 | Waveshare OV5640 (B), USB, autofocus, 9×62 mm board, 1080p at 30 fps, on the display top rail (mount: round 4) — the "look and …" VLM camera |
| Wrist RGB camera | 1 | small UVC/CSI module ~30×20×10 mm (VERIFY model) on the SO-ARM101 wrist link, lens forward |
| 12 V STS3215 C018 servo | 8 | 6× SO-ARM101 joints (`1:345`) + display pan (ID8, mast base) + display tilt (ID7, mast cradle) (§9.5) |
| Waveshare Bus Servo Adapter (A) | 1 | TTL servo bus interface in `pod_base`, on the Pi's UART (§5); powers the two display servos from the pod UPS battery output |
| Compact 3 W audio amp | 1 | I²S mono 3 W amp (MAX98357A board, Hshop) in `pod_base` driving the single 3 W 8 Ω speaker |
| USB3 cable, ~400 mm | 1 | Pi USB in `pod_base` → depth camera on display mast, service loops at pan/tilt (VERIFY length/power) |
| Small 5 V converter, fixed output | 1 | for the display, in `pod_base`: 9–12.6 V in, 5 V, at least 1.5 A continuous. Not bought (§4.2) |
| Powered USB hub | 1 | full robot only, on the rover (§5). Not bought |
| Waveshare UPS Module 3S | 2 | one in the pod, one in the rover (one owned). 3S Li-ion, charge+balance+I²C gauge + regulated 5 V, 5 A at most; battery output 2 A at most (§4.2–4.3) |
| 18650 Li-ion cell | 6 | three per UPS, 2.5–3.5 Ah per cell, see §3.5 |
| Load-switch / eFuse board | 1 | ≥20 V, ≥15 A, hardware UVLO at 10.2 V — motor-tap protection (§4.3) |
| E-stop mushroom switch, Ø22 panel | 1 | NC, breaks the motor bus; upper plate front-right `(130, −80)` (§9.10) |
| DC charge inlet, panel jack | 1 | Charger input **only** (fused 3 A) — never the motor bus |
| Hold-up capacitor | 1 | 2200 µF low-ESR on the 5.1 V Pi rail |
| TVS diode | 1 | ≥15 V standoff on the 12 V bus (brush transients) |
| Fuse, switch, XT60, 16 AWG | — | 15 A motor bus; 5 A servo branch; 3 A charge branch |

### 3.4 Deferred subsystems

| Part | Decision |
| --- | --- |
| Arm | **SO-ARM101** follower (6-DOF + gripper, 12 V STS3215 C018) deck-mounted in front of the pod (§9.5) |
| Depth camera | RGB-D on the display (above); replaces the removed 2D lidar for vision-only navigation |
| Charging dock | Phase 2, §10 |

### 3.5 Cell selection

The UPS module takes **18650 only**. A 21700 cell (21.2 × 70.2 mm) will not fit
the 18.4 × 65.0 mm bays; do not substitute it.

| Cell | Capacity | Discharge | Note |
| --- | --- | --- | --- |
| Unbranded 18650, 10C | 2500 mAh | 25 A | works; shorter cycle life |
| Samsung INR18650-35E | 3500 mAh | 8–10 A | tier-one; ~40% more runtime |
| EVE INR18650/35V | 3500 mAh | — | equivalent class |

Pack energy: 27.8 Wh at 2.5 Ah, 38.9 Wh at 3.5 Ah. Verify any cell before use:
3.4–3.6 V on arrival, no spot-weld marks, manufacturer marking present.

## 4. Power

### 4.1 Pack

3S Li-ion: 9.0–12.6 V, chosen because it matches 12 V motors without a
converter. 2S underdrives them; 4S overvolts by 35%.

| Capacity | Energy | Mixed runtime |
| --- | --- | --- |
| 2.5 Ah | 27.8 Wh | ~1.0 h |
| 3.5 Ah | 38.9 Wh | ~1.4 h |

Runtime assumes ~12 W of compute (Pi 5 + NVMe + depth/wrist cameras + buck losses)
plus ~1 A of motor current at indoor speeds. The display adds ~4 W
continuous (0.85 A at 5 V, VERIFY) — budget roughly a quarter off the
runtimes below with the panel fitted and lit.

### 4.2 Rails

| Rail | Source | Load |
| --- | --- | --- |
| 12 V (9.0–12.6 V) | pack via 16 AWG + 15 A fuse + switch + e-stop + load-switch/eFuse (§4.3) | BTS7960 ×4 (rover); the pod has its own supplies, see below |
| 5 V / 5 A | **Waveshare UPS Module 3S direct regulated 5 V output** (no external buck) | Pi 5 via the XH2.54-to-USB-C cable. The display has its own 5 V converter |

**Pod power (round 2, updated with the Wi-Fi adapter; estimates until bench-tested):**

| Supply | Feeds | Limit | Expected |
| --- | --- | --- | --- |
| UPS 5 V, one XH2.54 lead | Pi 5, NVMe, USB cameras, Wi-Fi, amp | 5 A (module); 3 A per XH2.54 contact with 22 AWG wire (JST) | 4.1–4.5 A at full load: **over the plug rating** |
| 5 V converter, fed by the UPS battery output | 7" display | 2 A fuse | 0.75–0.85 A (vendor FAQ), about 0.5 A at the battery |
| UPS battery output, XH2.54 | the converter, and the display pan and tilt servos through the servo adapter | 2 A (vendor) | under 1.5 A moving; one stalled servo alone draws 2.7 A |
| Separate 12 V supply | the arm, all six servos | sized in round 5 | never from the pod UPS |

- **Why the display has its own converter:** with the Wi-Fi adapter (0.4–0.5 A, from one
  user's test of the same chip) everything on the module's 5 V would need 5.0–5.4 A of its
  5 A. The converter takes the display off that rail. Use one with a fixed 5 V output: a
  wrongly set adjustable one can destroy the display.
- **A second UPS does not solve this.** It does not fit in the pod, and the Pi would still
  draw through one lead. The rover needs its own UPS anyway, so the full robot uses two.
- **Bench gate (§13):** run Pi, NVMe, display, cameras, Wi-Fi and audio together, watch
  `vcgencmd get_throttled`, and feel the XH2.54 plug and lead after 30 minutes. If the Pi
  throttles or the plug gets hot, move the depth camera and Wi-Fi to a powered hub, which
  takes more than 1 A off that lead.
- **UPS cells:** the acrylic panels are removed, so `pod_ups_cover` covers the bare cells.
  Never run the pod without it.
- **Display lead:** 24 AWG or thicker, fine-stranded because it bends at both the pan and
  the tilt joint, fuse at the converter's input. Do not power the display from
  a Pi USB port. Its touch cable must not feed 5 V back into the Pi: measure the touch
  plug's 5 V pin with only `Power Only` connected, and use a cable with that wire cut if
  it is live.
- **Servos:** set the torque limit of both display servos in firmware so that neither can
  draw stall current. The battery output still needs its own 2 A fuse.
- **Arm:** its 12 V supply plugs into the arm, not the pod. Only data and ground run from
  the servo adapter to the arm; leave the 12 V wire of that lead unconnected. The two
  12 V supplies are then never joined. Where that supply comes from on the rover is open
  (round 5).
- Do not tap the pod UPS's cell holder for more current. That bypasses its protection.

### 4.3 The UPS module

Waveshare UPS Module 3S provides charging (12.6 V/2 A), cell balancing,
overcharge/overdischarge/overcurrent/short/reverse protection, and an I²C gauge
reporting voltage, current, and power. It supports charge-while-discharge, so the
robot can run docked.

Constraint: its battery output is 2 A at most (vendor). In the rover, **motor current must
tap the cell holder terminals directly**, through the fuse and switch. The module
then only manages charging, balancing, and telemetry.

That tap bypasses the module's protection, so the motor bus gets its own
hardware protection chain — firmware is *not* the last line of defence:

```
cell tap (+) ─ fuse 15 A ─ main switch ─ e-stop (NC) ─ load-switch/eFuse ─ 12 V distribution ─ BTS7960 ×4
                                                                  │
                                          hardware UVLO 10.2 V, current limit ~15 A, >=20 V rated
                                          (independent of ESP32 firmware; ESP32 may also command it off)
```

- The **load-switch/eFuse** is the decision that makes the tap acceptable: its
  comparator-based undervoltage lockout opens the bus at 10.2 V and its current
  limit crowbars a dead short faster than the fuse, **even if the ESP32 is hung
  or dead**. The 15 A fuse remains for catastrophic faults; neither device
  alone is sufficient.
- The **e-stop** (mushroom, NC contacts) sits in the same series path — pressing
  it de-energises the motor bus regardless of software. It does not cut the Pi.
- The UPS module keeps its existing roles: charging, balancing, and the I²C
  gauge the ESP32 reads for `BatteryState`. Staged firmware shedding (servos →
  motors → announce) happens *before* the hardware UVLO trips (§4.4).
- **Charging is segregated:** the panel charge inlet and the dock pogo pins
  both wire (fused 3 A) to the UPS module's charger input only — never to the
  cell tap or motor bus. 16 AWG on the tap run, strain-relieved at the holder;
  no hot-plugging the tap.
- **The dock bracket itself conducts nothing.** It is printed PETG — an
  insulator that holds the two metal pogo pins clear of the conductive
  aluminium base plate and of each other. Current enters the robot only via
  the pins and their insulated wire tails (§10). Never print it in
  conductive filament, and keep bare pin tails/wire ends from touching the
  plate edge.

### 4.4 Cutoffs

| Level | Threshold | Action |
| --- | --- | --- |
| Docking trigger | 20 % / ~11.4 V | navigate to dock |
| Firmware servo/motor shed | ~10.8 V | servos off, then motors off (ESP32 commands the load-switch) |
| Hardware UVLO (load-switch) | 10.2 V | motor bus opened regardless of firmware |
| Never exceed | 9.9 V (3.3 V/cell) | pack damage |

Publish `sensor_msgs/BatteryState` on `/battery_state` from the ESP32 at 1 Hz by
reading the module's I²C gauge. This single topic drives docking, cutoff, and the
spoken low-battery announcement.

## 5. Pi 5 interfaces

| Interface | Used for | Notes |
| --- | --- | --- |
| PCIe FPC | NVMe SSD on the (D) adapter **on top of** the Pi in `pod_base` | the board is open beside the 40-pin header, so jumper wires leave past its edge |
| USB 3.0 | RGB-D depth camera on display mast | ~400 mm USB3 cable with tilt service loop (VERIFY bandwidth/power on bench) |
| MIPI CSI / USB 2.0 | Wrist RGB camera on SO-ARM101 wrist | flex loop across wrist joints (VERIFY final module interface) |
| USB-C | **5 V / 5 A power in** (directly from UPS Module 3S) | see §4.2 bench gate |
| USB ×4 | depth camera, main camera, display touch, Wi-Fi adapter | fills all four ports on a table. Add `usb_max_current_enable=1`: without a 5 A USB-C handshake the Pi gives all ports together 600 mA, with it 1.6 A. Expected about 1.5 A (VERIFY) |
| USB, full robot | the hub takes one Pi port and serves the Wi-Fi adapter, wrist camera and ESP32-S3 | powered hub on the rover, not in the pod. Its cable leaves through the floor opening. Fed from the rover UPS's 5 V output with its own fuse; choose one that does not feed 5 V back to the Pi |
| micro-HDMI ×2 | display, on the socket next to USB-C (`HDMI-A-1`) | HDMI cable routed up the display mast to `display_housing` |
| 40-pin header | INMP441 mic and amp on I²S (GPIO 18–21), pod-UPS gauge on I²C (GPIO 2, 3), servo adapter on UART0 (GPIO 14, 15) | no pin is used twice; no HAT; header carries signals only |
| I²S (overlay) | mic capture (left channel) | `snd_rpi_googlevoicehat_soundcard` overlay, see §6 |

**Servo adapter on UART.** This frees a USB port.

- **Levels:** the vendor's schematic shows all its logic at 3.3 V, so it is safe for the Pi.
- **Wiring:** jumper in position A, then TXD to pin 8, RXD to pin 10 and GND to pin 6 (the
  vendor joins RX to RX and TX to TX). Its servo voltage never goes to the Pi.
- **Protection:** put 1 kΩ in the RXD wire. The adapter drives that wire high whenever it
  has power, and the Pi may be off.
- **Setup:** `dtparam=uart0=on`, port `/dev/ttyAMA0`, serial console off.
- **Still to test:** the servos' 1 Mbit/s on this port. If it fails, use the adapter's USB
  socket; the pod then needs a powered hub on a table too.

## 6. Audio

**Decision (redesigned pod): 1× speaker + INMP441 mic inside `pod_base`.**
Both the single speaker and the INMP441 mic stay inside the stationary `pod_base`
stand instead of moving with the display, keeping audio wiring out of the moving
arm and pan/tilt joints. There is no audio HAT board in this build.

- **Mic:** the INMP441 breakout (Hshop) sits in a front port on `pod_base`
  (`POD_MIC_LOCAL`, right of the middle), wired to the Pi 40-pin inside the enclosure
  (left channel only via `snd_rpi_googlevoicehat_soundcard`; `ROBOT_REC_GAIN=8`). It lies
  in a printed pocket, sound hole to the wall, on a foam ring 2 thick with a hole in the
  middle. `pod_mic_cap` presses its rim down with two M2 screws.
- **Speaker (1× only):** a single enclosed 3 W 8 Ω mini speaker (`31 × 70 × 16.65 mm`)
  stands on its long edge behind the front-left grille of `pod_base` (`POD_SPEAKER_LOCAL`),
  held by four M3 screws through its ears with a foam ring between it and the wall,
  driven by a compact 3 W audio amp (I²S) inside `pod_base` rather than
  routing speaker wires back down from the display's 4-pin HDMI header.
- **Amp:** MAX98357A board, 20 × 18 mm, in heat-shrink so its contacts cannot touch another
  board. Leave its SD pin unconnected: the 1 MΩ resistor on the board (marked 105) selects
  the mix of left and right, as printed on its back.
- **One speaker, not stereo.** A second 31 × 70 × 16.65 speaker does not fit in the pod: no
  wall has a free place that keeps the plugs, vents and cables clear. Two at the front
  would need a longer pod and a new place for the microphone, and would sit only about 85
  apart, too close for much stereo effect. A second amp would also add 0.3–0.4 A at full
  volume to a 5 V supply that is already tight.
- **If stereo is wanted later:** two amps share BCLK, LRC and DIN. For the left one, connect
  SD to 3.3 V. For the right one, connect SD to 3.3 V through 330 kΩ (about 1.07 V at the
  pin; the datasheet's right channel is 0.83–1.24 V in the worst case). The datasheet's own
  value, 210 kΩ, assumes no other resistor. With the board's 1 MΩ to 5 V it gives 1.31 V,
  which may select left. Measure SD first on a new board: other makers fit other resistors.
- INMP441 has **no hardware AEC**. Run speexdsp/WebRTC echo cancellation or
  mute the mic while speaking.

## 7. Control board

### 7.1 ESP32-S3 (MKE-K01, N4)

DevKitC-1 compatible: official ESP32-S3-WROOM-1 module, CH343P USB-UART for
flashing, separate native USB OTG for micro-ROS, GPIO headers, RGB LED on
GPIO 48, RESET/BOOT buttons. N4 (4 MB flash, no PSRAM) is sufficient — PSRAM is
only for on-device vision and costs GPIO 33–37.

Why this chip: **four PCNT units** = four hardware quadrature decoders, zero CPU
cost; dual core so the control loop is never preempted by USB.

### 7.2 Pin budget

| Function | Pins | Count |
| --- | --- | --- |
| 4× BTS7960 (RPWM + LPWM) | — | 8 |
| 4× encoder A/B | PCNT | 8 |
| MPU6050 | I²C | 2 |
| Arm + display servos | — | 0 (Pi-owned via Bus Servo Adapter (A), §9.5) |
| micro-ROS | native USB (19/20) | 0 |
| **Total** | | **18** of ~36 |

Avoid: 19/20 (USB), 26–32 (flash), 33–37 (octal PSRAM), 0/3/45/46 (strapping),
43/44 (UART0 console).

Wire `EN` on each BTS7960 to 3.3 V and control direction with RPWM/LPWM only.

### 7.3 Motor drivers

| Property | Why BTS7960 |
| --- | --- |
| Interface | PWM + DIR straight into ESP32 LEDC; no bus in the control loop |
| Resolution | 12–14 bit at 20 kHz — above audible |
| Control | one register write, no vendor library |
| Headroom | 43 A means a 5 A stall is thermally invisible; no latch-off |
| Current sense | `IS` pin gives rough stall/jam detection |
| Voltage | works to 27 V, so a future 4S pack is not a driver replacement |

The current rating is not the requirement — the direct PWM interface is.

## 8. Movement

### 8.1 Drivetrain: 4WD mecanum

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

### 8.2 Motor numbers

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

### 8.3 Kinematics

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

### 8.4 Control loops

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
- **Current limit:** read the BTS7960 `IS` pins and cut duty on a stall so a
  gearbox is not cooked against furniture.

### 8.5 Odometry and calibration

Targets: **1–2 % distance error**, **1–2° per 360° turn**.

1. Command 3 m straight; compare with the reported distance; scale wheel radius.
2. Command ten 360° turns; compare total heading; scale wheelbase/track.
3. Optional UMBmark square to separate systematic from random error.

Confirm with `ros2 run tf2_ros tf2_echo odom base_link` while pushing the robot
by hand: pose moves when pushed, stops when stopped.

Fusion: wheel odometry + MPU6050 through `robot_localization` (EKF) publish
`odom → base_link`; `slam_toolbox` or AMCL supplies `map → odom`.

### 8.6 Nav2 configuration sketch

| Item | Value |
| --- | --- |
| Controller | MPPI or DWB with holonomic support |
| Footprint | ~0.30 × 0.26 m, or a circular radius of 0.18 m |
| Max velocity | 0.4 m/s forward, 0.25 m/s lateral |
| Max rotation | 0.8 rad/s |
| Local costmap | rolling window ~3 m, RGB-D point-cloud obstacle layer |
| Global costmap | map + inflation ~0.35 m |
| Sensors | depth camera (`/depth/image`, point cloud), `/odom`, `/tf`, IMU |
| Recoveries | clear costmaps, back up 0.3 m, spin |

### 8.7 Docking

| Layer | Method |
| --- | --- |
| Coarse | Nav2 to staging pose 0.7 m in front of the dock |
| Fine | AprilTag on dock + RGB-D depth camera |
| Confirm | UPS I²C charge current > 0.2 A |

Framework: `opennav_docking` with the `SimpleChargingDock` plugin
(`use_battery_status: true`, `staging_x_offset: -0.7`,
`controller.dock_collision_threshold: 0.3`). Camera detection feeds
`detected_dock_pose`; battery state feeds `isCharging()`.

Sequence: battery < 20 % → cancel task → navigate to staging → dock action (creep
at 0.04 m/s) → current detected → docked. Undock only above 95 %.

**Never decide "docked" from a pose** — only from current. Handle: dock pushed
away, missed contacts, 10 s timeout → back off 0.3 m and retry.

### 8.8 Safety limits

- Speed cap in firmware, not only in Nav2.
- `/cmd_vel` timeout stop.
- Physical e-stop switch on the 12 V bus.
- Tilt cutoff: if the IMU shows > 30° for 0.5 s, stop.
- Battery cutoff at 10.2 V.
- Announce low battery out loud before docking; silence looks like failure.

### 8.9 Not building

| Deferred | Reason |
| --- | --- |
| Balancing 2-wheel | balance loop must run on an MCU; separate project |
| Legs / wheel-legged | large effort, unrelated to ROS 2 learning |
| Ackermann steering | no benefit indoors |
| Suspension chassis (M3 Pro class) | not reproducible locally; rigid base is fine |

## 9. Robot body

### 9.1 Dimensions

All values are rendered from `cad/params.py`; the drawing set and the DXF are
generated from that one file.

| Property | Value |
| --- | --- |
| Base plate | 300 × 236 mm, 2 mm aluminium, R20 corners |
| Upper plate | 300 × 236 mm, 3 mm aluminium, R20 corners |
| Wheelbase (front–rear axle) | 220 mm |
| Track (left–right wheel plane) | 280 mm |
| Overall, wheels included | **300 × 317 mm** (wheel width 37.4 mm per hshop drawing) |
| Base plate underside above floor | 67 mm |
| Upper deck top above floor | 132 mm |
| Display top / RGB-D camera top | 396 mm / 449 mm above floor |
| Ground clearance | **20.0 mm under the bracket faces — the lowest point**; 21.5 mm under the motor bodies |
| Mass | ≈ 3.0 kg without arm |

### 9.2 Frame

Two flat plates, four steel brackets, four standoffs. Nothing is printed
structurally.

- The four 37 mm L-brackets bolt to the **underside** of the base plate and hang
  down, so the motors sit below the deck and the wheel flanges reach the floor.
  This is what puts the deck at 67 mm instead of below the axle.
- The motor bodies reach to within 4 mm of the centreline, so **track width is
  set by motor length, not by layout preference**. 280 mm between wheel planes
  is the minimum that clears the 95 mm motor bodies; the design has 8 mm of
  slack at the centre.
- Bracket feet mount through 8 mm slots, not round holes, so the axles can be
  squared after assembly.
- A 20 mm grid of M3 holes covers both decks. **No electronics are fastened
  directly to a plate**: each board gets a printed adapter that bolts to the
  grid, so a wrong hole costs a 20 g reprint instead of a 380 g recut. (The
  Pi's M2.5 pattern lives in the printed carrier pillars either way, §9.6.)
  Operator provisions (e-stop, charge inlet, dock
  bracket) are dedicated holes by necessity; see §9.10.
- Base plate: aluminium 5052, 2 mm — roughly 13× stiffer than 3 mm PETG over the
  same span, so no ribs and no shimming the wheels.
- Upper plate: aluminium 5052, 3 mm. Acrylic was the first choice and is fine
  for static boards, but PMMA creeps under sustained load and cracks from a
  drilled hole, so it cannot react an arm. Aluminium costs 320 g and removes the
  question; it is also the same material and shop as the base plate.

The decks are joined by four M3 × 60 mm standoffs at (±140, ±100), M3 × 8 screws
from each side. That leaves a 60 mm open gap between the plates. What occupies
it:

| Between the decks | Size | Why there |
| --- | --- | --- |
| UPS Module 3S + cells | 93 × 60 × 28 | hangs from the upper deck under the Pi; a 28 mm pack clears the 60 mm gap |
| (`pod_base` houses Pi 5, pod UPS, speaker, mic, servo adapter, one small converter for the display) | — | all pod compute/power/audio in `pod_base` |
| Wiring harness and the 12 V bus | — | the two Ø24 passes at (50, −50) and (−50, 50) |

The gap is open on all four sides, which keeps it cool and easy to wire, but it
also collects dust and a child can reach the fuse and switch through it. A
printed side shroud for the gap itself remains a later phase, not the plate cut.

Fabrication files, cut list, and the 1:1 fit-check template live in `cad/`
(see `cad/README.md`). The plate geometry is defined in `cad/params.py`; the
DXF and the PDF drawing set are rendered by `cad/build.py` with no third-party
package. An optional 3D assembly (`cad/model.py`) uses CadQuery and exists only
for visual checking before anything is cut.

### 9.3 Mass budget (estimate)

| Item | Mass |
| --- | --- |
| Base plate (2 mm aluminium) | ~380 g |
| Upper plate (3 mm aluminium) | ~570 g |
| 4× 37 mm L-brackets, standoffs, screws | ~260 g |
| Printed adapters, masts, battery retainer, carrier | ~180 g |
| 4× GB37-520 | ~800 g |
| 4× 80 mm mecanum wheels | ~280 g |
| 3× 18650 + UPS module | ~210 g |
| Pi 5 + cooler + NVMe + adapter | ~130 g |
| 4× BTS7960 | ~120 g |
| RGB-D depth camera + top rail | ~110 g (VERIFY) |
| Good RGB camera (on display top) | ~45 g (VERIFY) |
| Wrist RGB camera + saddle | ~30 g (VERIFY) |
| Display panel + housing, back, cable cover, bracket | ~450 g (display 230 g, weighed by the user; prints counted as solid) |
| Display mast (printed, on pod lid) | ~120 g (VERIFY) |
| `pod_base` shell + lid + speaker + mic + adapter + amp | ~280 g (VERIFY) |
| Pod UPS 3S in `pod_base` (module + cells) | ~210 g |
| SO-ARM101 6-DOF links + 8× 12 V STS3215 C018 | ~790 g (VERIFY) |
| **Total** | **≈ 4.9 kg** (pod mounted on rover) |

Steel L-brackets and aluminium plate add about 500 g over a printed frame. In
exchange the frame does not creep, the wheels stay square, and the motor
mounts do not crack at the screw holes — the two failure modes that end most
first builds.

### 9.4 Sensor and component placement

| Item | Placement | Reason |
| --- | --- | --- |
| (lidar removed) | — | camera-only navigation: RGB-D depth on the display replaces the 2D lidar |
| `pod_base` stand | `160 × 184 × 56 mm` PETG on upper deck rear `X=−120..+40` (or desktop) | holds Pi 5, UPS 3S, 1× speaker, INMP441 mic, Bus Servo Adapter (A), audio amp, 5 V converter; the Wi-Fi adapter is on its rear wall |
| SO-ARM101 arm | `base_so101_v2` deck-mounted at `X=95` (in front of pod), shoulder `Z=248` | 6-DOF arm + gripper (`12 V STS3215 C018`, `1:345`); low/front mount reaches the floor |
| Display mast (pan+tilt module) | `pan_tower` screwed to the `pod_base` lid at `X=−45`, two 6808-2RS bearings; ID8 pan servo inside + ID7 tilt servo in the mast cradle | decoupled from arm: pans `±90°` soft / `±110°` mech to face the user, tilts `−30°..+45°` via VESA `75×75` |
| Display | `177 × 132 × 22 mm` housing, plus a cable cover 28 wide on its left side, at `X=24..46, Z=292..424` | Waveshare 7" LCD only; no Pi/UPS inside; parked arm folds below its bottom edge |
| Depth camera | generic RGB-D body left on display top rail (`Z≈454`, top 473) | pans/tilts with the display; USB3 to Pi 5 |
| Good RGB camera | autofocus RGB body right on display top rail (`Z≈450`, top 464) | the "look and …" VLM camera; pans/tilts with the display |
| Wrist camera | small RGB module on top of the `so101_wrist` link | eye-in-hand final-grasp alignment; moves with the arm |
| Battery + UPS (rover) | under upper deck at `(30, 0)` | powers rover motors/ESP32; charges `pod_ups` when docked |
| Drivers (BTS7960 ×4) | base plate trays at `(±95, ±58)`, §9.10 | one per motor, short 16 AWG runs |
| ESP32-S3 + IMU | base plate rear-centre carrier at `(−60, 0)` | USB reachable for flashing; IMU rigid on the same carrier |
| E-stop | upper plate front-right `(130, −80)`, Ø22 panel hole | shifted clear of the relocated pod + arm base; breaks the motor bus only |
| Charge inlet + dock | panel jack `(125, 0)` on base plate; printed pogo bracket at front | both feed charger input only, never the motor bus |

### 9.5 SO-ARM101 + Display Pan-Tilt Kinematics

Canonical numbers live in `cad/params.py` (`SO101_*`, `STS3215_*`,
`DISPLAY_*`, `VESA_*`, `DEPTH_CAM_*`, `WRIST_CAM_*`); the CAD model is
`so101_arm_parts()` and `display_mast_parts()` in `cad/model.py`, and
`params.check()` sweeps the panning/tilting display + top cameras over
pan `±110°` × tilt `−30°..+45°` in 3D.

- **Decoupled pan/tilt display.** The Waveshare 7-inch display no longer
  rides on the arm. It is a detachable module on its own printed mast,
  screwed to the `pod_base` lid at `X=−45`: an **ID8 pan servo**
  in the tower turns it `±90°` soft (`±110°` mech) to face the user
  while talking, and an **ID7 tilt servo** in the cradle tilts it
  independently. Neither motion moves the arm, and the arm's parked fold
  stays below the display's bottom edge (`Z=292`) so the screen remains
  visible.
- **Mast servos.** The mast's cradle (tilt axis `45 mm` ahead of the
  pan axis and `170 mm` above `pod_base` top, i.e. `Z=358`) holds the
  tilt servo (`sts3215_servo_7_display_tilt`, horizontal Y-axis shaft);
  both its horns bolt to the printed **VESA 75×75 mm** yoke
  (`vesa_bracket`), which attaches via 4× M4 screws to brass inserts on
  the back of `display_housing`. The pan servo
  (`sts3215_servo_8_display_pan`, vertical Z shaft) sits in `pan_tower`
  and only turns `pan_hub`; two ball bearings carry the weight. Cables
  run in a loop behind the tower and mast (no continuous rotation).
  A flat HDMI ribbon has its own lane under the clamp bars (`cable_bar`)
  and over the cradle; it needs a mock-up before the clamps are final.
- **Deck-mounted arm, standard turret.** The detachable SO-ARM101 module
  docks **low on the upper plate in front of the pod** (`X=95` on its
  dock plate, shoulder at `Z=252`) in full-robot mode, with the standard
  `Rotation_Pitch` turret and `shoulder_lift` servo (`Joint 2`, `±90°`
  pan soft limit) carrying `upper_arm_so101_v1`, `lower_arm_so101_v1`,
  `wrist_roll_so101_v1`, and the `moving_jaw_so101_v1` gripper
  (`Joints 2–6`). The low/front mount reaches the floor in front of the
  robot; with the display no longer in the arm's plane, nothing blocks
  the downward workspace. (On the pod lid for table mode the same module
  sits ~56 mm higher — see §9.11.)
- **Parked fold.** The modelled ready pose folds the elbow back over the
  pod with the arm's base turned 40° (straight back would hit `pan_tower`)
  and the forearm forward, entirely below the display bottom edge —
  the screen stays visible whenever the arm is parked.
- **Clearances & torque.** Over the full pan × tilt sweep, the display +
  top cameras clear `pod_base` top by **≥89 mm**, never enter the arm
  turret/base boxes, and the swept bottom stays at `Z≈278` (arm base top
  `Z=198`). Worst-case static tilt load (`~876 g`, looking down 30° ≈
  `3.8 kg·cm`, with the display counted at 397 g) is **~38 %** of the 12 V STS3215
  C018's rated `10 kg·cm`. Pan gravity torque is ~0 (vertical axis).
- **Control & power.** All 8× **12 V STS3215 C018** servos daisy-chain
  on one TTL serial bus to the **Waveshare Bus Servo Adapter (A)**
  inside `pod_base` (UART to Pi 5). The pod UPS powers the two display
  servos; the arm has its own 12 V supply (§4.2). Module docks pass the
  bus/power through (§9.11).
- **Cameras (three).** On the display top rail: a generic **RGB-D depth
  camera** (left, `Y=−36`, VERIFY exact model, ~400 mm USB3 cable to the
  Pi 5 with pan/tilt service loops) for obstacle distance and arm target
  localization, and a **good autofocus RGB camera** (right, `Y=+52`) for
  the "look and …" VLM functions. A small **RGB wrist camera** sits in a
  printed saddle on top of the `so101_wrist` link, lens forward along
  the gripper, for final-grasp alignment (flex loop at the wrist,
  VERIFY interface).

### 9.6 Pod Base Stand, Display Mast & Slim VESA Display Housing

Canonical numbers live in `cad/params.py` (`POD_BASE_*`, `DISPLAY_*`,
`VESA_*`); the printed parts are in
`cad/pod_parts.py` and `cad/model.py` places them.

- **Pod Base (`pod_base_shell` + `pod_base_lid` + `pod_power_panel`, printed PETG):**
  `160 × 184 × 56 mm`, walls and floor 3, lid 4 with ribs 8 deep. Five posts each hold a
  M3 insert for a lid screw and a captive M4 nut. The rover bolts to the four corner posts
  from below (`POD_BASE_BOLTS`: `X = −112` and `+32`, `Y = ±84`). **These need new holes in
  the upper plate, added in round 5.** The table foot uses all five posts. Fix each nut
  with a drop of glue before the boards go in. Tighten the M4 bolts until snug only, about
  0.5 N·m: they squeeze the 5 mm of plastic under the nut.
- **Internal `pod_base` layout** (pod frame: from the pod's centre, +X front, +Y left):
  - `pi5_board` with `nvme_ssd` (the M.2 (D) board and SSD) on top, at the right, turned so
    the USB sockets face the rear and HDMI and USB-C face the middle. The cooler's fan draws
    air through the hole in the M.2 board.
  - `pod_ups` at the left, its four sockets to the front, under `pod_ups_cover`.
  - `servo_bus_adapter` in the lane between them, power and USB-C edge to the front.
  - `speaker_driver` behind the front-left grille; `mic_inmp441` behind a hole right of the
    front middle post; `audio_amp` in heat-shrink and `pod_buck`, both on foam tape
    on the floor.
  - `wifi_adapter` outside the rear wall, strapped into `pod_wifi_holder`, on a short USB 2.0
    extension through the rear notch. USB 3 sockets and cables make noise at 2.4 GHz, and
    metal weakens the signal. Its antennas point left and stay below the lid.
  - Charge jack and switch in `pod_power_panel`, on the left wall.
  - Cables: up through the lid slot; out at the rear through a notch the lid closes; down to
    the rover through an opening in the floor, straight under the slot.
- **Fixing the Pi:** the M.2 board already uses the Pi's four holes, so the stack stands on
  four M2.5 standoffs. The stack never comes apart:
  1. Turn the stack over. Replace the four screws under the Pi, **one at a time**, with M2.5
     male-female standoffs, 6 mm body and 6 mm thread. The thread goes up through the Pi and
     4.4 into the brass spacer.
  2. With the pod off the rover, stand the stack on the shell's floor, over the four holes.
  3. From below, start four M2.5 × 6 flat-head screws by hand, then tighten. They hold 3.1
     in the standoffs and end flush with the floor.
- **Opening the pod:** servos off, arm moved clear of the pod. **Hold or support the display
  and lid the whole time:** tipped back, their weight pulls the open pod over backwards on a
  table (estimate: 2 N·m against 0.6). On the rover they reach 289 behind the pod. Undo
  five M3 screws, lift the lid 12, then tip it back over the rear wall. This uses 28 of the
  40 spare length stored in each cable above the Pi's USB plugs.
- **Display housing (`display_housing`, `display_housing_back`, `display_cable_cover`,
  `display_ribbon_clamp`):** `177 × 132 × 22 mm`, printed PETG.
  - The Waveshare 7inch HDMI LCD (H) goes in from behind and hangs on its four ears. Thin
    washers under the ears bring its glass level with the bezel.
  - The back carries four M4 brass inserts on a **75 × 75 mm VESA pattern**. They are pressed
    in from inside against a shoulder, so the screws cannot pull them out.
  - The flat HDMI ribbon goes in through a slot in the back, under the clamp, folds at 45°
    and runs inside to the left side. HDMI and both USB plugs sit there under
    `display_cable_cover`, which comes off with two screws while the display is in place.
    The sockets are marked on the back. The display's VGA socket has a mini HDMI shape; it is
    not used, and the housing covers it.
    The ribbon needs the **straight** full-size HDMI end piece there; the angled ones do not
    fit. A round HDMI cable with an angled plug is the fallback.
  - Four M3 inserts in the top edge take the camera rail (round 4). The five buttons are
    reached through holes in the right side.
- **Tilt stops:** blocks on `display_mast` stop the yoke at −33.5° and +48.5°, also with the
  power off. Set the servo limits to −30° and +45° so it never pushes against them.
- **Camera-only note:** the legacy 2D lidar and its mast are removed;
  obstacle distance and navigation perception come from the display's
  RGB-D depth camera (plus wheel odometry/IMU fusion).

### 9.7 Arm (SO-ARM101)

The **SO-ARM101** follower arm (`6-DOF + gripper`, driven by `12 V STS3215 C018`
1:345 serial-bus servos) is a detachable module (§9.11): docked low on the
rover deck in front of `pod_base` in full-robot mode (§9.5), or on the pod
lid for table mode. It has a standard `Rotation_Pitch` turret and an RGB
wrist camera on the wrist link. The display is decoupled onto its own
pan/tilt mast module at the rear of the pod lid (ID8 pan + ID7 tilt) —
the arm no longer carries it.

### 9.8 Printed parts and fabrication

Nothing structural is printed. The plates are cut; the printed parts are
adapters and masts that carry no bending load.

| Part | How | Material / why |
| --- | --- | --- |
| Base plate | laser or waterjet | aluminium 5052, 2 mm — stiffness for the motor mounts |
| Upper plate | laser or waterjet | aluminium 5052, 3 mm — arm reaction and pan-tilt loads |
| L-brackets | bought | 3 mm steel, 37 mm motor pattern |
| Board adapters, masts, battery retainer | printed | PETG — tough, cheap, forgiving |
| Pan-tilt, dock bracket, display frames | printed | PETG; ASA if a part sits near the motor heat. The dock bracket **must be insulating PETG** (§10) — it isolates the pogo pins from the aluminium plate |
| Never | | PLA — creeps under load and in a warm room |

Tooling these parts require: digital calipers, an M3 fastener assortment, and a
filament dryer if printing PETG in this climate. Heat-set inserts are needed
only in printed adapters, not in the plates.

### 9.9 Assembly order

1. Print `cad/out/template.pdf` at 1:1 and check it against the real motor,
   bracket, wheel, Pi 5, and UPS module. Correct `cad/params.py` if anything
   disagrees.
2. Cut the two plates from the DXF. Bolt the four L-brackets to the underside of
   the base plate.
3. Mount the motors and wheels; verify the L/R pattern before wiring.
4. Wire the 12 V bus: fuse, switch, distribution.
5. Bring up one motor with the ESP32 and a bench supply; confirm encoder
   direction and PID sign.
6. Add the remaining three; confirm mecanum kinematics by hand test.
7. Stand off the upper plate; mount the Pi, boot from NVMe, install ROS 2 Jazzy.
8. Add depth + wrist cameras; confirm image/depth topics and USB bandwidth/power.
9. Calibrate odometry; run camera-based navigation; then Nav2.
10. Only then: dock, display, arm.

### 9.10 Between-decks layout (paper design, before cutting)

Everything between the plates bolts to the existing 20 mm grid through a
printed PETG adapter — no further plate holes beyond the provisions already in
`cad/params.py` (e-stop Ø22 upper, charge inlet Ø12 + dock-bracket holes base). Coordinates below are plate coordinates (mm, origin at
plate centre, +X front, +Y left); footprints and grid feet were checked against
the generated hole lists in `cad/geometry.py`, including the grid holes that
`_grid` omits near bracket slots and cable passes. Heights stack from the base
plate top (Z=69) within the 60 mm deck gap unless stated. Canonical layout
lives in `params.py` (`LAYOUT_*`, `WHEEL_HAND`) so templates/DXF/model follow it.

| Item | Position | Footprint / height | Adapter feet (grid holes) | Notes |
| --- | --- | --- | --- | --- |
| ESP32-S3 carrier | (−60, 0) | 56 × 32, ~12 tall | (−80,±20), (−40,±20) ✓ | USB faces the rear edge for flashing; clear of the UPS (starts X=−16) |
| MPU6050 IMU | (−38, 0) on the ESP32 carrier | 20 × 14 | — (same carrier) | Rigid with carrier; X-forward. Plan overlap with the carrier is intentional stacking |
| BTS7960 tray ×4 | (±95, ±58) | 56 × 44, module ~35 tall (VERIFY) | inboard tab to (±80,±40) ✓ + tab to (±80,±20) ✓ | One per motor; corner grid holes (±80,±60/80) are omitted near bracket slots, hence the inboard feet. Raised 6 mm: bracket-foot screw tips protrude ~3 mm above the base plate underneath |
| `pod_base`, display pan/tilt module, `vesa_bracket`, `display_housing`, depth/good-RGB/wrist cameras | `160 × 184 × 56` PETG stand (rear) + slim VESA housing on mast | `pod_base` bolts to `(-112, ±84)` and `(32, ±84)` on `upper_plate`, four new holes added in round 5; SO-ARM101 module docked at `X=95` in front of the pod (or on the lid, §9.11) | Houses Pi 5, `pod_ups` (direct 5V/5A + 12V 3S, no bucks), 1× speaker + amp, INMP441 mic, Bus Servo Adapter (A); pan/tilt display module on the lid dock, arm low in front |
| E-stop | upper (130, −80) Ø22 | panel switch body below deck | — (panel hole) | Front-right, reachable; shifted clear of relocated pod + arm base; NC contacts in the motor-bus series path (§4.3) |
| Charge inlet | base (125, 0) Ø12 | panel DC jack | — (panel hole) | Charger-input node only, fused 3 A; clear of front bracket slots |
| Dock bracket | base front edge (135, ±25) | PETG wrap: 2 bolt ears (26 wide, rear edge X=118) on the plate top + front face (76 wide, inner X=153, bottom Z=10), open between the ears so the charge inlet stays accessible | 2× M3 **through-bolt + nut under the plate** at the edge holes (one per ear; `DOCK_BRACKET_POS`) | Insulating carrier only — carries **no current**. 2× bought pogo pins through the front face at Z=25, pitch 20 (VERIFY, §10); their wires exit under the front edge and join the fused charger-input node |

Clearance rules the layout obeys: adapter feet land only on grid holes that
survive `geometry._grid` (verified by script against the generated plates);
nothing sits over a bracket-foot slot except the raised BTS trays (6 mm feet);
the robot-UPS footprint clears both cable passes and the ESP32 carrier.

Cable routes (paper): motor power 16 AWG from the cell tap along the base
plate edges to the fuse/load-switch cluster at the rear-left of the
gap (the e-stop panel switch itself sits front-right at `(130, −80)`, wired
into the same series path along the deck edge), then to each BTS tray; encoder pairs drop through the motor wire slots;
the head umbilical (charge + USB) runs from the deck socket behind the
dovetail receiver to the case inlet; charge inlet and dock
pogo leads run along the front edge to the UPS charger input. The pogo wire
tails are soldered behind the bracket's front face, exit downward/backward
from the wrap (below the plate's front edge, never touching its bare edge),
and join the same fused charger-input node as the charge inlet.

### 9.11 Detachable modules & dock interface

The pod stand is the hub; three modules dock to it (or, for the arm, to
the rover deck). Modules combine and test separately:

| Combination | Contents | Use |
| --- | --- | --- |
| Table tutor | pod stand + display pan/tilt module (depth + good RGB on top) | chat, "look and …" (good RGB primary, depth RGB fallback) |
| Table manipulator | pod stand + arm module (wrist RGB) + depth camera docked on pod overview shoe | desk pick/place; look functions via arm/depth cameras |
| Full robot | chassis + pod stand + display module + arm module + all 3 cameras | mobile manipulation (current CAD assembly) |

**Mechanical docks** — one universal pattern everywhere (located by two pins,
held by four screws; `cad/params.py` `DOCK_*`, relative to each dock centre):
4× M3 at `(±30, ±30)`, one Ø5 and one Ø6 steel pin at `(0, ∓34)` so a module fits
only one way, and an 18 × 32 cable slot centred 57 behind the pattern on the pod lid.
There is no connector block: cables pass through the slot and plug in.

| Dock | Position (pattern centre) | Mates with |
| --- | --- | --- |
| **Shared pod-lid dock** | pod lid, `X=−45` (the pan axis) | display module (`pan_tower`, 80×80 flange) **or** arm adapter plate (table mode, −35…+69 rel. centre), time-shared, never both at once. The arm on the pod needs the wider foot from round 5, or it tips |
| Arm dock — deck | upper plate front, pattern centre `X=78` (arm plate spans 43…147, fused under `so101_base`) | arm module plate (full-robot mode) |
| Camera shoe | display top rail (depth + good RGB), arm wrist saddle, pod-lid overview shoe | any camera module (common foot + USB-C/CSI) |

The arm module's plate is asymmetric relative to the pattern
(`ARM_DOCK_PLATE_DX=−35`, spans −35…+69): on the shared lid dock it spans
world `X=−80…+24`, clear of the cable slot, putting the arm base
centre at `X=−28` and shoulder at `(−40, Z≈308)`; on the deck dock the
same plate puts the base at `X=95`, shoulder `(83, Z=252)`. On the deck the arm
parks with its base turned `SO101_PARK_PAN_DEG` (40°): folding straight back runs
into `pan_tower`.

**Connections per module** (there is no connector block; cables pass through the lid slot):

| Signal | Path | Notes |
| --- | --- | --- |
| Display servos: 12 V, data, ground | one servo lead from the adapter in the pod | IDs 7 and 8 |
| Arm servos: data and ground only | servo lead from the adapter | IDs 1–6; the arm has its own 12 V supply (§4.2) |
| Display power, touch, HDMI | from the pod through the slot | HDMI: flat ribbon at the front of the slot, the round cables at the rear |
| Cameras | USB to the Pi | |

Software detects docks (servo IDs that answer + USB enumeration), assigns camera roles
(look/VLM: good RGB → depth RGB fallback; ACT: overview + wrist), and
loads the calibration/policy profile for the active arm dock (deck
shoulder `Z=252` vs lid shoulder `Z≈308`). Dock/undock only with servos
unpowered or holding — never hot-swap a live servo bus.

## 10. Charging dock

| Element | Spec |
| --- | --- |
| Supply | 12.6 V / 2 A from the UPS module's charger |
| Contacts | 2× spring pogo pins on robot front, ~25 mm height, 3 mm stroke |
| Plates | brass/copper 20 × 8 mm on the dock |
| Guidance | 60° V-funnel, ±40 mm capture |
| Base | weighted, rubber feet, against a wall |
| Marker | printed AprilTag on the dock face |

Front contacts rather than a floor ramp: simpler mechanically, and mecanum
strafing handles the last 20 mm of lateral error.

### 10.1 Dock bracket (robot side) — attachment, material, electrics

Canonical numbers live in `cad/params.py` (`DOCK_*`); the CAD model is
`_dock_parts()` in `cad/model.py`. Summary:

- **Attachment:** a printed PETG wrap over the base plate's front edge.
  Two ears lie flat on the plate top, one over each Ø3.4 hole at
  (135, ±25), and are through-bolted with 2× M3 × 10 screws — screw head on
  the ear, nut under the plate (no heat-set insert, no adhesive). The ears
  join a vertical front face that hangs 3 mm clear of the plate edge
  (inner face X=153, bottom edge Z=10), so the wrap locates against the
  edge without rubbing the cut aluminium. The ears are separate tabs with
  a gap between them, leaving the Ø12 charge inlet at (125, 0) exposed
  between the ears (6 mm clear each side).
- **Material:** PETG, **insulating — this is a safety property, not a
  preference.** The base plate is conductive 5052 aluminium. A metal
  bracket, conductive-filled filament, or bare wire tails touching the
  plate edge would short the charging pins to the plate and to each
  other. The bracket's job is purely mechanical: hold the pins at
  Z=25, pitch 20 mm (VERIFY against the bought pin), tips projecting
  5 mm past the front face (VERIFY), clear of the plate.
- **Electrical path (the only path):** dock brass/copper plates →
  pogo pins (bought metal contacts through the front face) → insulated
  wires soldered to the pin tails behind the face → out of the bottom/back
  of the wrap, under the plate's front edge → along the front edge →
  3 A fuse → UPS charger input. This is the same segregated node as the
  panel charge inlet (§4.3): charger input only, never the cell tap or
  the motor bus. Mark polarity at the pins before first docking; the
  pins are not interchangeable once wired.

Still VERIFY on a bought sample before printing the final bracket:
pin barrel diameter/bore (modelled Ø4), pitch (20 mm), protrusion and
stroke, and the wire-tail exit — all in `params.py` as `DOCK_PIN_*`.

## 11. Rejected options

| Option | Why rejected |
| --- | --- |
| TT-motor chassis (MKE-R01, acrylic kits) | no encoders, 8.4 V ceiling, toy scale, no part transfers |
| MKE-M17 (L9110) | 0.8 A / 1.5 A peak, 6–9 V — dies on a 12 V motor |
| MKE-M18 (BD62130) | 3 A is adequate, but I²C, 8-bit duty, no encoder input, latching protection |
| LiPo pack | replaced by 18650 + UPS module: safer, docks in place, no balance ritual |
| Waveshare UPS HAT (E) | 4S = 16.8 V, wrong for 12 V motors; consumes the 40-pin |
| Geekworm X750 | 5 V / 2.5 A, below Pi 5 needs; Pi 4 form factor |
| ESP32-S3-WROOM-1 bare module | SMD component, needs a custom PCB |
| ESP32-S3-EYE | camera demo board, wrong form factor |
| Camera Module 3 Wide (120°) | RGB-D on the display mast covers the workspace; a wide RGB-only module adds no depth |
| 2D lidar (RPLIDAR C1M1 / STL-19P / A1M8) | removed in the camera-only redesign: RGB-D depth on the display replaces it for obstacle distance; saves mass, power and the rear mast |

## 12. Wish list (deferred — not in current CAD/BOM)

- [ ] **Lift column under the arm/display pod** — a telescoping/scissor lift
  that raises the SO-ARM101 shoulder (currently `Z=248`) for high shelves
  and counters, instead of lengthening the arm links (which costs payload
  torque and stiffness). Revisit when a household task needs targets above
  ~600 mm; then check column stiffness, tip-over stability with the arm
  raised/extended, cable/harness flex, and re-run the reach + torque
  checks in `cad/params.py`. Deliberately **not** modelled in CAD yet.

## 13. Open items

- [ ] Measure direct 5 V / 5 A rail from the UPS Module 3S into the Pi 5 + 7" display under full load (`vcgencmd get_throttled`, USB peripheral power check — §4.2), and check that the two display servos stay under the 2 A battery output with their torque limits set.
- [ ] Bench-test the Waveshare 7inch HDMI LCD (H) on the Pi 5: forced `video=HDMI-A-1:1024x600@60`, 5-point touch over USB, and TTS playback via the single `3 W 8 Ω` speaker + amp inside `pod_base`.
- [ ] Measure the `VERIFY` numbers on the Waveshare 7" LCD, `SO-ARM101` kit, `12 V STS3215 C018` servos, `Bus Servo Adapter (A)`, `audio amp`, the RGB-D depth camera and wrist camera models, update `cad/params.py`, and re-run `python3 cad/build.py` + `cad/model.py` before printing final parts.
- [ ] Make the face renderer fullscreen/scaled at 1024 × 600 (`sparky/display/face.py`).
- [ ] Bench-integrate the RGB-D depth camera + wrist RGB camera (drivers, USB bandwidth/power on the Pi 5, extrinsic calibration) for camera-only navigation.
- [ ] Choose the powered USB hub for the rover (§5), and check that it does not feed 5 V back to the Pi.
- [ ] Test the servo adapter on the Pi's UART at 1 Mbit/s, with 1 kΩ in the RXD wire (§5).
- [ ] Buy the display's fixed 5 V converter and test it under load before connecting the display (§4.2).
- [ ] Rover, from the owned-parts check: coupling, motor length and ESP32 version (`POD_DESIGN_LOG.md`, round 2 update).
- [ ] Bench-flex the display HDMI/USB umbilical across the mast tilt sweep (`−30°..+45°`) and the wrist-camera flex loop across the arm joints.
- [ ] Weigh the assembled `pod_base` + SO-ARM101 + VESA display pod and tip-test both on a desk (arm extended forward) and on the rover under braking.
