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
| Camera, lidar, vision | 4× wheel PID |
| Sparky stack (ASR, TTS, LLM client) | Mecanum inverse kinematics |
| Display, audio | Odometry integration → `/odom` |
| Battery / docking state machine | IMU, pan-tilt PWM, battery gauge |
| | Watchdog: stops motors if the Pi stalls |

Linux scheduling jitter cannot close a motor loop, and a Pi hang must not leave
the robot driving. This split is the reason for the second MCU.

## 3. Parts

### 3.1 Existing

| Part | Role |
| --- | --- |
| Raspberry Pi 5, 8 GB | compute |
| Aluminium active cooler | cooling |
| Waveshare PCIe-to-M.2 (D) adapter | NVMe over PCIe FPC |
| Lexar 2280 250 GB NVMe | boot + ROS 2 workspace |
| INMP441 I2S MEMS mic | ASR input |
| MAX98357A I2S 3 W amp | TTS output |
| 3 W 8 Ω speaker | TTS output |

### 3.2 Drivetrain and control

| Part | Qty | Spec |
| --- | --- | --- |
| GB37-520 gearmotor | 4 | 12 V, 333 RPM, 30:1, Hall AB encoder |
| Mecanum wheel | 4 | 80 mm, L+R pairs, 6 mm coupling |
| Motor bracket | 4 | 37 mm, 3 mm steel L-bracket |
| Coupling | 4 | 6 mm bore to 6.7 mm hex, for the mecanum hub |
| Base plate | 1 | 300 × 236 × 2 mm aluminium, cut from `cad/out/` |
| Upper plate | 1 | 300 × 236 × 3 mm aluminium, cut from `cad/out/` |
| Standoff | 4 | M3, 60 mm, aluminium |
| BTS7960 H-bridge module | 5 | one spare |
| MKE-K01 ESP32-S3 dev kit | 2 | N4, DevKitC-1 compatible, one spare |
| MPU6050 | 1 | 6-axis IMU, I²C |

### 3.3 Sensing and power

| Part | Qty | Spec |
| --- | --- | --- |
| RPLIDAR C1M1 | 1 | 360°, 12 m, DToF, IP54 |
| Camera Module 3 | 1 | 75° standard, IMX708, 12 MP, autofocus |
| MG90S servo | 2 | pan/tilt |
| XL4015 buck converter | 2 | 5 A |
| Waveshare UPS Module 3S | 1 | 3S Li-ion, charge+balance+protect, I²C gauge |
| 18650 Li-ion cell | 3 | 2.5–3.5 Ah per cell, see §3.5 |
| Fuse, switch, XT60, 16 AWG | — | 15 A motor bus |

### 3.4 Deferred subsystems

| Part | Decision |
| --- | --- |
| Display | 3.5" SPI rejected (steals GPIO). 5" micro-HDMI, phase 2 |
| Arm | Deferred. Bus servos vs printed SO-ARM101 links |
| Depth camera | Deferred until grasping; AprilTags + Camera 3 first |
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

Runtime assumes ~12 W of compute (Pi 5 + NVMe + lidar + camera + buck losses)
plus ~1 A of motor current at indoor speeds.

### 4.2 Rails

| Rail | Source | Load |
| --- | --- | --- |
| 12 V (9.0–12.6 V) | pack via 16 AWG + 15 A fuse + switch | BTS7960 ×4 |
| 5.1 V / 5 A | XL4015 #1 | Pi 5 via **40-pin 5 V pins** |
| 6 V | XL4015 #2 | MG90S now, arm servos later |

The Pi is fed through the 40-pin header, not USB-C: there is no PD source in this
build, and a non-PD USB-C supply makes the Pi 5 warn and cap its USB
peripherals — which are the lidar and the ESP32.

### 4.3 The UPS module

Waveshare UPS Module 3S provides charging (12.6 V/2 A), cell balancing,
overcharge/overdischarge/overcurrent/short/reverse protection, and an I²C gauge
reporting voltage, current, and power. It supports charge-while-discharge, so the
robot can run docked.

Constraint: its battery output is on XH2.54, rated ~3 A. **Motor current must
tap the cell holder terminals directly**, through the fuse and switch. The module
then only manages charging, balancing, and telemetry.

### 4.4 Cutoffs

| Level | Threshold | Action |
| --- | --- | --- |
| Docking trigger | 20 % / ~11.4 V | navigate to dock |
| Firmware motor cutoff | 10.2 V | stop motors |
| Never exceed | 9.9 V (3.3 V/cell) | pack damage |

Publish `sensor_msgs/BatteryState` on `/battery_state` from the ESP32 at 1 Hz by
reading the module's I²C gauge. This single topic drives docking, cutoff, and the
spoken low-battery announcement.

## 5. Pi 5 interfaces

| Interface | Used for | Notes |
| --- | --- | --- |
| PCIe FPC | NVMe SSD | does not touch the 40-pin |
| MIPI CSI 15-pin | Camera Module 3 | 22→15 adapter ships with the Pi 5 |
| USB ×2 | lidar, ESP32-S3 | lidar needs its USB adapter board |
| micro-HDMI ×2 | display (phase 2) | no GPIO cost |
| 40-pin header | I²S audio + 5.1 V power in | otherwise free |
| I²S | BCLK 18, LRCLK 19, DOUT 20 → mic SD, DIN 21 → amp DIN | full duplex, one bus |

## 6. Audio

INMP441 mic and MAX98357A amp share one I²S bus: the Pi drives BCLK/LRCLK, mic
output on GPIO 20, amp input on GPIO 21. The Pi 5 has no analog jack.

INMP441 has **no hardware AEC**. Either run speexdsp/WebRTC echo cancellation or
mute the mic while speaking. This is a real constraint on barge-in.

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
| Pan/tilt servos | LEDC | 2 |
| micro-ROS | native USB (19/20) | 0 |
| **Total** | | **20** of ~36 |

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
and corrupts lidar scans.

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
| Local costmap | rolling window ~3 m, lidar + obstacle layer |
| Global costmap | map + inflation ~0.35 m |
| Sensors | `/scan` (C1M1), `/odom`, `/tf`, IMU |
| Recoveries | clear costmaps, back up 0.3 m, spin |

### 8.7 Docking

| Layer | Method |
| --- | --- |
| Coarse | Nav2 to staging pose 0.7 m in front of the dock |
| Fine | AprilTag on dock + Camera Module 3 |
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
| Overall, wheels included | **300 × 320 mm** |
| Base plate underside above floor | 67 mm |
| Upper deck top above floor | 132 mm |
| Lidar scan plane | 200 mm, clear 360° |
| Ground clearance | 21.5 mm under the motor bodies |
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
  grid, so a wrong hole costs a 20 g reprint instead of a 380 g recut.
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
| 2× XL4015 (5 V, 6 V) | 35 × 20 each | close to the load they feed, one cable pass away |
| Wiring harness and the 12 V bus | — | the two Ø24 passes at (50, −50) and (−50, 50) |

The gap is open on all four sides, which keeps it cool and easy to wire, but it
also collects dust and a child can reach the fuse and switch through it. A
printed side shroud is part of the pan-tilt phase, not the plate cut.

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
| Printed adapters, masts, battery retainer | ~120 g |
| 4× GB37-520 | ~800 g |
| 4× 80 mm mecanum wheels | ~280 g |
| 3× 18650 + UPS module | ~210 g |
| Pi 5 + cooler + NVMe + adapter | ~130 g |
| Lidar | ~100 g |
| 4× BTS7960 | ~120 g |
| Camera + pan-tilt | ~90 g |
| **Total** | **≈ 3.0 kg** |

Steel L-brackets and aluminium plate add about 500 g over a printed frame. In
exchange the frame does not creep, the wheels stay square, and the motor
mounts do not crack at the screw holes — the two failure modes that end most
first builds.

### 9.4 Sensor and component placement

| Item | Placement | Reason |
| --- | --- | --- |
| Lidar | mast on the upper deck rear | a mast at the same height as the camera creates a permanent blind wedge in every scan |
| Camera pan-tilt | front, below the lidar plane | can look down at a table without blocking the scan |
| Battery + UPS | upper deck, on a printed adapter under the Pi 5, rotated 93 mm along X | at 60 × 93 it cannot lie between the motors below the base plate, and the rotated footprint clears both Ø24 cable passes with 8 mm to spare |
| Drivers | base plate, near the motors | short 16 AWG runs |
| Pi 5 + NVMe | upper deck, ventilated | heat rises; do not enclose |
| E-stop | rear-facing, reachable | panic stop without reaching under the robot |

### 9.5 Pan-tilt

- 2× MG90S on the PWM path; bus servos with position feedback only if the
  camera transform needs to be exact.
- PWM servos give no feedback: publish `camera_pan_joint` from the **commanded**
  angle. Good enough for aiming, not for metrology.
- Route the CSI ribbon with a **service loop** at the pan joint. A 15-pin FFC
  work-hardens and fails there — the most common DIY turret failure.
- Print the bracket; off-the-shelf pan-tilt kits cost more for the same function.

### 9.6 Display

- 3.5" SPI rejected: it consumes GPIO and sits on the header.
- Phase 2: **5" micro-HDMI panel**, powered from the 5 V rail, mounted above the
  camera or on the front face.
- Face/status rendering already exists in the app's display layer; the panel is
  just an output.

### 9.7 Arm (deferred)

| Option | Fit |
| --- | --- |
| Bus-servo arm (6× LX-16A + brackets + buck) | position feedback, integrates with the controller |
| Printed SO-ARM101 links + servos | cheapest once a printer exists; LeRobot ecosystem |

Mounting: four M4 inserts on a printed riser that bolts to the upper deck grid.
Reserve the 6 V rail and 2× extra GPIO now so the arm is a bolt-on.

### 9.8 Printed parts and fabrication

Nothing structural is printed. The plates are cut; the printed parts are
adapters and masts that carry no bending load.

| Part | How | Material / why |
| --- | --- | --- |
| Base plate | laser or waterjet | aluminium 5052, 2 mm — stiffness for the motor mounts |
| Upper plate | laser or waterjet | aluminium 5052, 3 mm — arm reaction and pan-tilt loads |
| L-brackets | bought | 3 mm steel, 37 mm motor pattern |
| Board adapters, masts, battery retainer | printed | PETG — tough, cheap, forgiving |
| Pan-tilt, dock contacts | printed | PETG; ASA if a part sits near the motor heat |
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
8. Add lidar, then camera; confirm `/scan` and image topics.
9. Calibrate odometry; run SLAM; then Nav2.
10. Only then: dock, display, arm.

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
| Camera Module 3 Wide (120°) | pan-tilt supplies coverage; the 75° lens is faster and sharper |
| STL-19P / A1M8 lidar | C1M1 is cheaper, sealed, ±30 mm, and reads dark furniture |

## 12. Open items

- [ ] Measure 5.1 V at the 40-pin on first boot.
- [ ] Confirm `opennav_docking` is present in the Jazzy image.
- [ ] Print `cad/out/template.pdf` at 1:1 and check every plate dimension against
      the real motor, bracket, wheel, Pi 5, and UPS module.
- [ ] Measure the four `VERIFY` numbers in `cad/params.py` with calipers.
- [ ] Calibrate wheel radius and wheelbase before any Nav2 tuning.
- [ ] Confirm all four wheels carry load on a flat floor before tuning.
