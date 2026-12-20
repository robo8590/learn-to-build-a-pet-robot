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
| Display, audio, **pan-tilt servos (PCA9685)** | Odometry integration → `/odom` |
| Head battery / docking state machine | IMU, robot battery gauge |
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
| Waveshare 7inch HDMI LCD (H), no case (Hshop 14628) | face/status display — 1024 × 600 IPS, 5-point capacitive touch, HDMI + VGA, 5 V from its USB port; on-board 4-pin speaker header with 2.6 W × 2 amp drives the TTS speakers (§6) |
| INMP441 I2S MEMS mic module (standalone breakout, Hshop) | ASR input (left channel only) on a 20 cm cable to the Pi 40-pin; `snd_rpi_googlevoicehat_soundcard` is a *software* overlay only — **no audio HAT board exists in the build** (§6) |
| 2× mini speaker 3 W 8 Ω enclosed (Hshop, 31×70 mm) | TTS output, in pods at the case-top corners, wired to the panel's 4-pin speaker header |

### 3.2 Drivetrain and control

| Part | Qty | Spec |
| --- | --- | --- |
| GB37-520 gearmotor | 4 | 12 V, 333 RPM, 30:1, Hall AB encoder |
| Mecanum wheel | 4 | 80 mm Ø × **37.4 mm wide** (hshop drawing), L+R pairs, 6.7 mm hex bore |
| Motor bracket | 4 | 37 mm, 3 mm steel L-bracket (hshop drawing matches `cad/params.py`) |
| Coupling | 4 | 6 mm bore × 12 mm hex × 18 mm long (hshop 12×18 listing) |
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
| MG90S servo | 2 | pan/tilt, Pi-owned via PCA9685 (§9.5.1) |
| PCA9685 16ch I2C PWM driver | 1 | servo PWM generation in the head case; Pi I²C master |
| CSI ribbon, 300 mm 22→15 FFC | 1 | Pi CSI → camera, service loops at both joints (§9.5.2, VERIFY length) |
| XL4015 buck converter | 2 | 5 A (verify 5.1 V under load; see §4.2) |
| Waveshare UPS Module 3S | 1 | 3S Li-ion, charge+balance+I²C gauge (see §4.3 for what it does *not* protect) |
| 18650 Li-ion cell | 3 | 2.5–3.5 Ah per cell, see §3.5 |
| Load-switch / eFuse board | 1 | ≥20 V, ≥15 A, hardware UVLO at 10.2 V — motor-tap protection (§4.3) |
| E-stop mushroom switch, Ø22 panel | 1 | NC, breaks the motor bus; upper plate rear-left (§9.10) |
| DC charge inlet, panel jack | 1 | Charger input **only** (fused 3 A) — never the motor bus |
| Hold-up capacitor | 1 | 2200 µF low-ESR on the 5.1 V Pi rail |
| TVS diode | 1 | ≥15 V standoff on the 12 V bus (brush transients) |
| Fuse, switch, XT60, 16 AWG | — | 15 A motor bus; 5 A servo branch; 3 A charge branch |

### 3.4 Deferred subsystems

| Part | Decision |
| --- | --- |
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
plus ~1 A of motor current at indoor speeds. The display adds ~4 W
continuous (0.85 A at 5 V, VERIFY) — budget roughly a quarter off the
runtimes below with the panel fitted and lit.

### 4.2 Rails

| Rail | Source | Load |
| --- | --- | --- |
| 12 V (9.0–12.6 V) | pack via 16 AWG + 15 A fuse + switch + e-stop + load-switch/eFuse (§4.3) | BTS7960 ×4 |
| 5.1 V / 5 A | XL4015 #1 (+ 2200 µF hold-up at the Pi end, in the case) | Pi 5 via **USB-C**, from the head UPS 3S rail through the buck (set 5.1 V) |
| 6 V, fused 5 A | XL4015 #2 | MG90S servo rail via the PCA9685 now, arm servos later |

The XL4015 is a 5 A-*peak* module; if the 5.1 V rail sags under Pi+lidar+NVMe load at first boot (§12), replace it with a rated 5 V/6 A converter rather than trusting the headline number. The hold-up capacitor rides the Pi through motor-stall sags on the shared pack that the buck alone would pass through as a brownout.

Power decision (revised): the Pi is fed **via USB-C from the buck**, not
through the 40-pin header and not from the UPS module's own USB-C 5 V
output. The buck trims the 3S rail to a precise 5.1 V. ⚠️ Known risk,
carried as a §12 bench gate: a non-PD USB-C supply can make the Pi 5 warn
and cap its USB peripheral current — which are the lidar and the ESP32.
Measure at first boot under full load (`vcgencmd get_throttled` + USB
peripheral check); fallbacks in order: the UPS module's own USB-C 5 V
output, then back to the 40-pin header feed. Servos never share this rail:
their 6 V comes from XL4015 #2, so a servo stall sags the battery, not the
Pi's buck output directly.

### 4.3 The UPS module

Waveshare UPS Module 3S provides charging (12.6 V/2 A), cell balancing,
overcharge/overdischarge/overcurrent/short/reverse protection, and an I²C gauge
reporting voltage, current, and power. It supports charge-while-discharge, so the
robot can run docked.

Constraint: its battery output is on XH2.54, rated ~3 A. **Motor current must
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
| PCIe FPC | NVMe SSD on the (D) adapter **under** the Pi | needs the carrier pocket (§9.6/§9.10); does not touch the 40-pin |
| MIPI CSI 15-pin | Camera Module 3 | 22→15 adapter ships with the Pi 5 |
| USB-C | **5.1 V power in** (from head buck #1) | see §4.2 decision + bench gate |
| USB ×4 | lidar, ESP32-S3, display touch | lidar needs its USB adapter board; display touch is data-only here (panel powered via Power Only, §9.6) |
| micro-HDMI ×2 | display | HDMI→Micro HDMI adapter included with the LCD; no GPIO cost |
| 40-pin header | INMP441 I²S mic (20 cm cable) + PCA9685 I²C + head-UPS I²C gauge | no HAT is stacked; header carries signals only |
| I²S (overlay) | mic capture (left channel) | `snd_rpi_googlevoicehat_soundcard` overlay, see §6; speaker playback goes to the panel's HDMI audio instead |

## 6. Audio

**Decision (corrected against the fitted hardware): a standalone INMP441
I²S module plus the panel's speaker amplifier.** There is no audio HAT
board in this build: `snd_rpi_googlevoicehat_soundcard` is purely a
software overlay that creates the I²S capture device. Both the running
code (`sparky/asr/microphone.py`, `docs/SETUP.md`) and the physical wiring
agree with this; earlier drafts describing a stacked Voice HAT with the
mic wired into its slot were wrong and are superseded.

- **Mic:** the INMP441 breakout (Hshop) wires to the Pi 40-pin on a
  **20 cm cable** (VCC 3.3 V / GND / SCK / WS / SD, L/R grounded for the
  **left channel only** — the right slot carries impulse garbage, never
  downmix it; gain compensation `ROBOT_REC_GAIN=8` in the run script).
  In the case, the module sits in a printed pod on the **right wall**
  (port facing front-right, §9.6); route the cable along the carrier
  edge, away from buck switching noise and servo leads.
- **Speakers:** the display's **4-pin speaker header (on-board
  2.6 W × 2 amplifier, audio from HDMI)** drives two enclosed 3 W 8 Ω
  mini speakers in pods at the case-top corners (§9.6). TTS playback
  therefore goes to the **HDMI audio device**, not any I²S output —
  switch the playback device in config (§12 bench item). Speaker peaks
  draw from the panel's Power-Only feed; include them in the Buck #1
  load test (§4.2).
- INMP441 has **no hardware AEC**. Either run speexdsp/WebRTC echo cancellation or
  mute the mic while speaking. This is a real constraint on barge-in,
  unchanged by the speaker move (pods are now on the case top, the mic
  on the right wall — keep the leads twisted and off the servo runs).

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
| Pan/tilt servos | — | 0 (Pi-owned via PCA9685, §9.5.1) |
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
| Overall, wheels included | **300 × 317 mm** (wheel width 37.4 mm per hshop drawing) |
| Base plate underside above floor | 67 mm |
| Upper deck top above floor | 132 mm |
| Lidar scan plane | 200 mm, clear 360° |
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
| (bucks live in the head case, §9.6) | — | Pi/pan-tilt loads are in the head |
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
| Lidar | ~100 g |
| 4× BTS7960 | ~120 g |
| Camera + pan-tilt | ~90 g |
| Display panel + slim case + carrier | ~430 g (VERIFY panel + printed case) |
| Dovetail shoe + receiver (on robot) | ~80 g (VERIFY) |
| Head UPS in case (module + cells) | ~210 g (VERIFY) |
| Speakers + mic + PCA9685 (in head) | ~90 g (VERIFY) |
| **Total** | **≈ 3.75 kg** (head docked; robot UPS cells counted above) |

Steel L-brackets and aluminium plate add about 500 g over a printed frame. In
exchange the frame does not creep, the wheels stay square, and the motor
mounts do not crack at the screw holes — the two failure modes that end most
first builds.

### 9.4 Sensor and component placement

| Item | Placement | Reason |
| --- | --- | --- |
| Lidar | mast on the upper deck rear | a mast at the same height as the camera creates a permanent blind wedge in every scan |
| Camera pan-tilt | turret on top of the display case (§9.5), tilt axis Z=336 | looks over the case top down at a floor book or up at a seated child; inside the display's lidar wedge, adds no new occlusion |
| Display | landscape in its case on the stand, front face X=158 (§9.6) | face reads over the camera head; crosses the scan plane in one known ±17.5° wedge, masked in software |
| Head mount | short dovetail shoe under the case slides into a receiver bolted to the deck grid (§9.6.1) | slide-to-dock with positive stop + locking thumb screw; same shoe mates the table dock |
| Battery + UPS | upper deck, on a printed adapter under the Pi 5, rotated 93 mm along X | at 60 × 93 it cannot lie between the motors below the base plate, and the rotated footprint clears both Ø24 cable passes with 8 mm to spare |
| Drivers (BTS7960 ×4) | base plate trays at (±95, ±58), §9.10 | one per motor, short 16 AWG runs |
| ESP32-S3 + IMU | base plate rear-centre carrier at (−60, 0) | USB reachable for flashing; IMU rigid on the same carrier |
| Pi 5 + NVMe | vertical inside the display case behind the panel (§9.6) | on the carrier: NVMe pocket toward the panel; cooler toward the rear cover |
| Speakers (×2) | PETG pods at the case-top corners, faces forward | clear of the pan-tilt sweep (params `check()`); driven by the panel 4-pin amp (§6) |
| Mic | INMP441 module in a pod on the case right wall | port faces front-right; 20 cm I²S cable to the Pi header (§6) |
| E-stop | upper plate rear-left (−125, 75), Ø22 panel hole | reachable from above/behind; breaks the motor bus only |
| Charge inlet + dock | panel jack (125, 0) on base plate; printed pogo bracket at the front edge | both feed the charger input only, never the motor bus |

### 9.5 Pan-tilt

Canonical numbers live in `cad/params.py` (`PANTILT_*`, `MG90S_*`, `CAM_*`);
the CAD model is `pantilt_parts()` in `cad/model.py`, and `params.check()`
sweeps the tilting corners over the full travel and prints the binding
clearances. Summary:

- **Layout.** Pan-tilt turret on top of the display case (§9.6): pan
  servo vertical in a printed turret well at case-top centre (134, 0);
  tilt servo horizontal (shaft along Y) bolted in the yoke cheeks; the
  Camera Module 3 board pockets in a printed tray on the tilt arm, lens
  centre at the tilt-axis height. Three printed PETG parts — turret
  pedestal, yoke (pan rotor), tilt arm (tilt rotor) — they print flat,
  need no supports, and a wrong servo hole costs a reprint, not a
  plate. Off-the-shelf pan-tilt kits cost more for the same function.
- **Height, honestly.** The tilt axis is at Z=336 and the swept top
  Z=357 — well above the lidar plane, on purpose. The 2D lidar only
  sees its own plane (Z=200), and the display case below the camera
  already occludes the ±17.5° forward wedge at that plane (§9.6); a
  small head *inside* that wedge's angular sector adds no new
  occlusion. (The earlier deck-mounted design kept the camera below
  the plane for the same reason; the case made it moot.) What matters
  instead is the down-tilt sweep against the case top: at full
  down-tilt the lens tip clears the case top by 33 mm. Servo wires
  exit the turret well through a slot in the case top (VERIFY
  alignment on the sample) down to the umbilical (§9.6.1).
- **Ranges.** Pan ±85° mechanical, ±80° commanded; tilt −55° (down) to
  +40° (up) mechanical, soft limits −50°/+35° commanded (the 5° margin
  is what the printed clearances are checked at, plus tolerance for
  horn clocking). At full down-tilt the tightest gaps are tray → pan
  horn 3.3 mm and tilt arm → yoke rails 2.4 mm — inside the yoke's open
  front bay, which exists for exactly this swing. There is no printed
  hard stop in v1: the end
  stops are the servo's own, kept out of reach by the soft limits.
  Pan coverage of ±80° plus base rotation is enough to face a speaker
  beside the robot; a continuous-rotation pan was rejected because the
  CSI ribbon cannot follow it.
- **Torque is not a constraint.** Tilting mass (arm + tray + camera +
  horn, ~35 g VERIFY) with CG ≤ 17 mm ahead of the tilt axis needs
  ≈ 0.06 kg·cm worst case — under 3 % of the MG90S's 2.2 kg·cm stall
  (6 V, VERIFY). The pan axis is vertical, so gravity never loads it.
  Spend the margin on cable drag and a mis-clocked horn, not on bigger
  servos. Bus servos with feedback only if the camera transform ever
  needs to be exact.
- **Alignment.** Board centre ≈ lens centre, so the tilt axis passes
  through the lens height and the tray only needs the board's 24 × 24
  footprint pocketed — its own holes (if the sample board has them,
  VERIFY) are a bonus, not the retention. Published transform chain
  (neutral, metres): `base_link → camera_pan` at (0.134, 0, 0.315)
  rotating about Z; `camera_pan → camera_tilt` at (+0.006, 0, +0.021)
  rotating about Y; `camera_tilt → camera_link` at the board centre
  (+0.0158, 0, 0) ahead of the tilt axis. Plug the measured lens offset
  (VERIFY on the sample) into the last link, not into the print.

### 9.5.1 Control and power

- **Owner:** the **Pi 5, standalone** (§2 split revised). Pan/tilt
  must work with the head undocked on the table, so it cannot depend
  on the chassis ESP32. The Pi never bit-bangs servos from Linux
  GPIO (jitter under ROS/ASR load): a **PCA9685 16ch I²C PWM driver**
  on the carrier generates the pulses in hardware. Commands are
  target `camera_pan_joint` / `camera_tilt_joint` angles from the Pi
  app/vision node; the servo node slews each servo at a capped rate
  (≤ 120 °/s pan, ≤ 90 °/s tilt, so the ribbon and the image are not
  whipped) and clamps to the soft limits above before converting to
  pulse width. The ESP32 controls only the chassis (§2, §7.2).
- **Pulse mapping:** 50 Hz, centre pulse 1500 µs at the joint zero,
  10 µs/deg nominal — but calibrate per sample at commissioning
  (clone MG90S travel and centre vary, VERIFY): sweep to the soft
  limits, record the pulses that reach them without hitting the servo
  end stops, and store those in the Pi servo node. Never command into
  an end stop: a stalled MG90S is a 6 V space heater wired to the arm rail.
- **Power:** the fused 6 V XL4015 rail (§4.2) feeds the PCA9685 servo
  rail (V+), logic from the Pi's 3.3 V, common ground at one point.
  Never servo power from the Pi 5.1 V rail. Two MG90S at stall draw
  ~2 A together (VERIFY) — inside the 5 A branch fuse, and staged
  shedding (§4.4) drops the servo rail first at low battery. Servo
  *signals* never leave the head: the umbilical no longer carries them.
- **No feedback:** PWM servos report nothing. Publish the joints from
  the **commanded** angle, slew-rate limited the same way. Good
  enough for aiming and for the dock AprilTag; not for metrology.
- **Boot behaviour:** PCA9685 outputs stay disabled until the Pi servo
  node initialises, then both servos drive to pan 0 / tilt 0 (level,
  forward), slowly. Fit the horns *after* powering the servo to its
  centre pulse, with the horn's long axis along X (pan) / along the
  arm (tilt); a one-spline error is fixed by re-seating the horn,
  never by shifting the pulse map.

### 9.5.2 CSI ribbon service loops

A 15-pin FFC work-hardens and fails at a bending joint — the most
common DIY turret failure — so both joints get slack, in a longer
ribbon than the straight-line distance needs (specify 300 mm 22→15
FFC, VERIFY against the sampled path; the stock 200 mm cable is
likely too short once the loops are in).

- **Pan loop:** ribbon runs up from the Pi CSI port (inside the case,
  behind the panel) through a slot in the case top behind the turret
  well, then rises in a vertical Ω loop behind the yoke crossbar and
  clamps to the yoke 12 mm behind the pan axis, so pan rotation moves
  the clamp on a 12 mm radius instead of winding the cable. ≥ 30 mm
  of slack; bend radius ≥ 15 mm (`PANTILT_RIBBON_BEND_MIN`) at both
  pan extremes.
- **Tilt loop:** from the yoke clamp the ribbon runs forward under
  the tilt servo (8 mm clear of its underside) and up behind the tray
  to the camera connector, with ~15 mm of slack absorbed at the tilt
  axis; bend radius ≥ 10 mm at both tilt extremes.
- **Commissioning check (VERIFY):** 200 full pan+tilt sweeps lockstep
  at the soft limits, fingers on the loops — no kink tighter than the
  radii above, no contact with the horn or cheeks, image never drops.
  Re-check after any ribbon re-route.

Still VERIFY on bought samples before printing the final parts: MG90S
body/ear-hole pitch and horn size (the turret ear rails are slotted for
the ear screws, and the horn must stay inside the Ø27 sweep the ears
leave clear above them),
Camera Module 3 board size, lens-centre offset and connector position,
both masses. All are `VERIFY` constants in `params.py`; everything
re-renders from them.

### 9.6 Display case

Canonical numbers live in `cad/params.py` (`DISPLAY_*`, `CASE_*`); the
CAD model is `case_parts()` in `cad/model.py`, and `params.check()`
proves the Pi stack fits behind the panel and prints the lidar wedge.
The panel no longer stands on posts over the deck — it lives in a
printed case with everything behind it, and the case is the head.

- **Chosen panel:** Waveshare 7inch HDMI LCD (H), no case (Hshop 14628) —
  1024 × 600 IPS, 5-point capacitive touch, HDMI + VGA (VGA unused),
  HDMI→Micro HDMI adapter included, on-board 4-pin speaker header with
  2.6 W × 2 amp. Vendor drawing: 164.9 × 124.27 mm overall incl. ears,
  mounting holes 156.9 × 114.96, screen+PCB 6.88 mm thick, ~750–850 mA
  at 5 V (all VERIFY on the sample; Waveshare revises the PCB). The
  3.5" SPI alternative stays rejected: it consumes GPIO and the I²S
  pins the mic needs.
- **The case** (`display_case` + `display_case_back`, printed PETG,
  SLIM): 172 × 132 × **48 mm** — bezel, side/bottom/top walls (3 mm)
  forming an open-back shell, plus a removable vented rear cover.
  Slimmed from 62 mm once the audio HAT left the stack; depth is now
  set by the Pi zone (below) with ~5 mm air gap to the cover. The
  panel sits in the bezel window (glass flush with the case front at
  X=158), screwed through its own ear holes into bezel pads; the OSD
  buttons stay reachable through a slot in the left wall (VERIFY
  alignment). Front face X=158 is the robot's display face; the case
  sits on its dovetail shoe (§9.6.1) with its bottom at Z=146 docked.
- **Carrier + inside the case.** One printed PETG **carrier frame**
  behind the panel carries *all* head electronics and bolts to the
  case shell (its load path is the shell, not the panel PCB); the
  rear cover carries nothing (vents + buck-pot slots only, 4× M3
  into shell bosses). Front-to-back (Pi zone, `CASE_STACK_NEED`
  34 mm vs 38.1 mm available, VERIFY reserves): panel back → carrier
  (4 mm, with the NVMe pocket on its panel side: PCIe adapter +
  2280 SSD live between carrier and Pi board) → Pi 5 board vertical
  on standoff pillars (component side rear) → active cooler. No
  audio HAT exists any more (§6): the INMP441 breakout is in a pod
  on the right wall, cabled to the header. Below the Pi on the
  carrier: the head UPS (93 × 60 × 28, centre Z=179) in a tray with
  a cell retainer; beside it at Y=±62, both XL4015 bucks (5.1 V
  right, 6 V left) heatsink-out on standoffs (≥3 mm air to the
  carrier, §9.6 thermal rule); PCA9685 strip beside the Pi at
  Y=+60. Buck pots are set before closing, or reached through cover
  slots. Heat: Pi (~8 W) + panel driver + bucks in a sealed-ish
  box — the vents are a design requirement, not trim; bench-soak
  the closed case before trusting it (§12). If internal air near
  the carrier exceeds ~60 °C sustained, reprint the carrier in ASA.
- **Audio on the case.** Two enclosed 3 W 8 Ω speakers (31 × 70 mm,
  PH2.0) stand in printed pods at the **case-top corners** (Y=±68,
  faces forward, rubber-isolated from the case top), wired to the
  panel's 4-pin speaker header (§6). The mic pod is on the **right
  wall** near the top front corner. Pod/driver heights and the
  pan-tilt sweep clearance are checked in `params.check()`.
- **The lidar wedge, honestly.** The case crosses the scan plane
  (Z=200) across its full width, occluding a static ±17.5° forward
  sector as seen from the rear mast. That is the design's known cost
  for a face display on a 200 mm robot — a smaller or lower display
  cannot show a readable face. Mitigation is in software, and it is
  cheap because the sector is exact and fixed: mask ±18° forward in
  the scan→costmap path (treat as unknown, never as an obstacle
  return), and let the camera — on the case top, looking through that
  sector (§9.5) — cover forward obstacle checks. Do not "fix" stray
  case returns by filtering to a narrower sector blind.
- **Connectors and power.** Panel ports cluster on the robot-right
  edge inside the case (HDMI, Touch USB, Power Only USB, HP jack, VGA;
  VERIFY against the sample — mirror the connector blocks if the
  revision flips sides). The carrier has a cut-out window over this
  cluster. HDMI and Touch USB are short internal jumpers to the Pi
  behind the panel (the Pi's micro-HDMI and USB ports are
  centimetres away — no external cables at all). Power: Pi via
  USB-C from Buck #1 (§4.2); the panel's Power Only port, fed from
  the same 5.1 V buck via a fused (2 A) tap — not from the Pi's USB.
  The panel's inputs are isolated (vendor), so touch-data and power
  never back-feed each other. The speaker header is connected: it
  drives the two top-corner speakers (§6).
- **Software.** Pi 5 runs the KMS driver: force the panel mode with
  `video=HDMI-A-1:1024x600@60` in `/boot/firmware/cmdline.txt`
  (Waveshare's `hdmi_cvt`/`hdmi_mode` instructions are legacy and
  ignored). The face renderer (`sparky/display/face.py`) currently
  opens a fixed 480 × 320 window — on the fitted panel it must run
  fullscreen/scaled to 1024 × 600; that is an app change still open
  (§12), not a case change. Touch is a standard USB HID device with
  no GPIO cost. TTS playback switches to the panel's HDMI audio
  device (speakers on the 4-pin amp, §6); pan-tilt joints are owned
  by a Pi servo node driving the PCA9685 (§9.5.1).

Still VERIFY on the bought panel: overall outline, ear-hole pitch and
diameter, thickness at the ports, port/button edge assignment, mass,
and 5 V draw — the case bezel and Pi stack are placed on those
numbers. All are `VERIFY` constants in `params.py`.

### 9.6.1 Detachable head: short dovetail mount + table dock (later)

The head is a solid, self-contained unit: slim display case (§9.6)
with carrier, Pi/UPS/bucks/PCA9685 inside, pan-tilt turret and
speaker pods on top. Its bottom carries a **short dovetail shoe**
(~40 mm slide) that engages a printed receiver bolted to the upper
deck. Docked at a fixed vertical angle, it is the robot's head;
undocked, it slides onto the **table dock** (same receiver pattern
on a hinge base — angle range designed later, `TABLE_DOCK_TILT_TBD`
in `params.py`) as a standalone companion, powered by its internal
head UPS. Canonical numbers: `CASE_*`/`MOUNT_*` in `cad/params.py`;
models are `case_parts()` / `mount_parts()` / `pantilt_parts()` in
`cad/model.py`. (Replaces the deleted 195×210 aluminium stand plate
and the 170 mm deck rails: two large parts gone, ~250 g lighter.)

- **What stayed with the robot.** Lidar + mast, ESP32-S3 + IMU,
  motors/drivers, robot UPS + cells under the deck, e-stop, dock
  bracket, and the fixed receiver itself. The headless base is a
  drivable chassis with no ROS, no vision and no face; accepted —
  the companion lives entirely in the head (display, mic, speakers,
  camera, pan-tilt, Pi and head UPS all travel together).
- **The dovetail mount.** The receiver (`head_mount_receiver`:
  flange reaching back to the X=60 deck grid line for its bolts,
  two cheeks forming a 21 mm centre groove, front stop cap) bolts
  to existing grid holes — no new plate holes. The case shoe
  (`head_mount_shoe`: shoulder plate + 20 mm centre fin) slides
  front-to-back into the groove (0.5 mm/side clearance, `check()`)
  until it meets the stop — that sets the position every time —
  then **one thumb screw** at (120, 0) through the shoe into an
  under-receiver nut block locks it: captured vertically by the
  dovetail, locked longitudinally by the screw. Secure under
  chassis vibration, still no-tools to dock/undock (target < 1 min):
  unplug umbilical → loosen thumb screw → slide back → lift out.
- **Table dock (later phase).** The same receiver pattern on a
  weighted base with a toothed tilt hinge + thumb knob. Tilt range
  is deliberately undecided (`TABLE_DOCK_TILT_TBD`); the head CG
  must stay inside the dock's support polygon at full recline —
  VERIFY by weighing the assembled head and tip-testing at the
  extremes (§12) once the range is chosen. Nothing in the head
  changes when the dock is designed: the shoe pattern is the contract.
- **Electrical interface.** One locking umbilical (deck socket block
  just behind the receiver → inlet on the case rear-bottom face,
  GX12-class 8-way or equivalent, VERIFY pinout at the bench)
  carries: 12 V charge ×2 and GND ×2 from the robot UPS, USB D+/D−
  for the Pi↔ESP32 micro-ROS link, and one dock-detect pin. It is
  plugged by hand after sliding home (a blind-mate pogo block is
  the obvious v2 upgrade once dock repeatability is proven).
  Servo PWM **no longer crosses**: the Pi owns the pan-tilt
  standalone via the in-head PCA9685 (§9.5.1), and servo power
  never crosses either (the 6 V buck is in the case).
- **Power, docked vs tabletop.** No OR-ing, no switch-over: the head
  always runs from its own UPS (in the case, §9.6), whose bucks make
  5.1 V (Pi + display) and 6 V (servos) in both modes. Docked, the
  umbilical feeds the head UPS's charger input from the robot UPS
  (fused 3 A, same segregated node as §4.3's charger input — charge
  only, never the cell tap); the module supports charge-while-
  discharge, so docked operation is mains-like with battery backup.
  The robot UPS keeps its §4.3 roles and additionally charges the
  head; staged shedding (§4.4) still drops servos first. Note the
  docked robot now carries two batteries and two charge
  paths — each UPS charges only from its own segregated input, and
  neither bus ever parallels the other.
- **Watch-outs.** Overall height is ~357 mm (camera swept top) and
  head mass is high — check robot tip-over under braking/accel on
  the bench (§12). The case is a warm sealed box (§9.6 vents) and
  the receiver groove collects crumbs — blow it out at dock time.
  The deck cable passes remain usable (the receiver at the front
  edge is clear of (50,−50)/(−50,50)).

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
8. Add lidar, then camera; confirm `/scan` and image topics.
9. Calibrate odometry; run SLAM; then Nav2.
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
| XL4015 ×2 (5.1 V / 6 V) | on carrier in display case beside head UPS, Y=±62 (§9.6) | 54 × 23 × 18 (VERIFY display variant), heatsink-out on standoffs | carrier pockets (printed) | Pots set before closing the cover (or through cover slots, VERIFY); every load they feed is in the head |
| UPS Module 3S + cells (robot) | under upper deck, centre (30, 0) | 93 × 60 × 28, top 4 mm below upper deck | printed hanger bolted to the deck grid | Cells reachable from the side; clears both Ø24 passes by 8 mm edge-to-edge |
| Head UPS + Pi 5 + PCA9685 | on the carrier in the slim display case (§9.6) | carrier pocket (PCIe adapter + 2280 NVMe, VERIFY ≤ pocket incl. FPC bend) → Pi board → active cooler; PCA9685 strip at Y=+60 | carrier frame screws to case-shell bosses (M3 + inserts); Pi on M2.5 pillars | Stack depth 38.1 available vs 34 need (params `check()`); no audio HAT in the stack |
| Speakers ×2 + mic | pods at case-top corners (Y=±68); mic pod on right wall | 31 × 70 × ~22 each (VERIFY depth) | pods bolt through case top/right walls | Panel 4-pin amp drives speakers (§6); INMP441 pod faces front-right on a 20 cm cable |
| Dovetail head mount | receiver X=98…150 (flange to X=60), Y ±40 on deck front | shoe 40 × 64 under case; fin 20 wide in 21 groove | receiver flange bolts to grid holes (60/100, ±40); thumb screw at (120, 0) into nut block | Slides forward to dock, back + lift to undock (§9.6.1); same shoe pattern for the table dock later |
| Camera pan-tilt | case-top turret (134, 0) (§9.5/§9.6) | flange 44 × 52 on slim case top; well + yoke; tilt axis Z=336 | 4× M3 through the turret flange into case-top bosses | Down-tilt clears case top by 33 mm (lens) / 3.3 mm (tray→horn) (params `check()`) |
| E-stop | upper (−125, 75) Ø22 | panel switch body below deck | — (panel hole) | Rear-left, reachable; NC contacts in the motor-bus series path (§4.3) |
| Charge inlet | base (125, 0) Ø12 | panel DC jack | — (panel hole) | Charger-input node only, fused 3 A; clear of front bracket slots |
| Dock bracket | base front edge (135, ±25) | PETG wrap: 2 bolt ears (26 wide, rear edge X=118) on the plate top + front face (76 wide, inner X=153, bottom Z=10), open between the ears so the charge inlet stays accessible | 2× M3 **through-bolt + nut under the plate** at the edge holes (one per ear; `DOCK_BRACKET_POS`) | Insulating carrier only — carries **no current**. 2× bought pogo pins through the front face at Z=25, pitch 20 (VERIFY, §10); their wires exit under the front edge and join the fused charger-input node |

Clearance rules the layout obeys: adapter feet land only on grid holes that
survive `geometry._grid` (verified by script against the generated plates);
nothing sits over a bracket-foot slot except the raised BTS trays (6 mm feet);
the robot-UPS footprint clears both cable passes and the ESP32 carrier.

Cable routes (paper): motor power 16 AWG from the cell tap along the base
plate edges to the fuse/e-stop/load-switch cluster at the rear-left of the
gap, then to each BTS tray; encoder pairs drop through the motor wire slots;
the head umbilical (charge + USB) runs from the deck socket behind the
dovetail receiver to the case inlet; charge inlet and dock
pogo leads run along the front edge to the UPS charger input. The pogo wire
tails are soldered behind the bracket's front face, exit downward/backward
from the wrap (below the plate's front edge, never touching its bare edge),
and join the same fused charger-input node as the charge inlet.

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
| Camera Module 3 Wide (120°) | pan-tilt supplies coverage; the 75° lens is faster and sharper |
| STL-19P / A1M8 lidar | C1M1 is cheaper, sealed, ±30 mm, and reads dark furniture |

## 12. Open items

- [ ] Measure 5.1 V at the Pi's USB-C input on first boot under
      Pi+lidar+NVMe+display+speaker load (`vcgencmd get_throttled`, USB
      peripheral power check — the non-PD USB-C risk, §4.2), and soak
      XL4015 #1 thermally; fall back per §4.2 if it sags or caps USB.
- [ ] Confirm `opennav_docking` is present in the Jazzy image.
- [ ] Bench-test the Waveshare 7inch HDMI LCD (H) on the Pi 5: forced
      `video=HDMI-A-1:1024x600@60`, 5-point touch over USB, TTS playback
      to the HDMI audio device through the 4-pin speaker header (the
      §6 device switch), speaker peaks included in the Buck #1 load.
- [ ] Measure the display `VERIFY` numbers on the sample panel (outline,
      ear-hole pitch/diameter, thickness, port-edge assignment, mass, 5 V
      draw), update `cad/params.py`, and re-run the CAD build + model
      before printing the case/carrier — bezel pads are placed on the
      vendor hole pitch.
- [ ] Make the face renderer fullscreen/scaled at 1024 × 600 (today
      `sparky/display/face.py` opens a fixed 480 × 320 window), and mask
      the ±18° forward lidar wedge behind the display in scan processing
      (§9.6) before the first Nav2 run with the panel fitted.
- [ ] Print `cad/out/template.pdf` at 1:1 and check every plate dimension against
      the real motor, bracket, wheel, Pi 5, and UPS module — including the
      mecanum L/R hands printed at each wheel (FL=L, FR=R, RL=R, RR=L).
- [ ] Measure the `VERIFY` numbers in `cad/params.py` with calipers on the sample
      drivetrain (motor length/shaft, bracket 27 mm row, coupling seating);
      wheel width 37.4 and coupling 18 are from hshop drawings — confirm anyway.
- [ ] Bench-verify the §9.10 stack heights on owned parts: PCIe adapter + 2280
      SSD thickness in the carrier pocket (incl. FPC bend), active-cooler
      height vs the slim stack need, BTS7960 module height vs the 60 mm gap,
      speaker enclosure depth vs the top pods, PCA9685 module size vs its
      carrier strip, and every adapter foot against real grid holes.
- [ ] Set and test the load-switch/eFuse UVLO (10.2 V) and current limit on the
      bench **before** it is wired to the pack; verify the e-stop opens the
      motor bus with the ESP32 held in reset.
- [ ] Calibrate wheel radius and wheelbase before any Nav2 tuning.
- [ ] Confirm all four wheels carry load on a flat floor before tuning.
- [ ] Measure the pan-tilt `VERIFY` numbers on bought samples (MG90S body,
      ear pitch, horn, stall current at 6 V; Camera Module 3 board, lens
      offset, connector; CSI ribbon length for the §9.5.2 loops), update
      `cad/params.py`, and re-run `python3 cad/build.py` + the CadQuery
      model before printing the pedestal/yoke/tilt arm.
- [ ] Bench-flex the CSI ribbon: 200 full soft-limit pan+tilt sweeps, no
      bend under the §9.5.2 radii, no image dropouts, no loop contact.
- [ ] Dock/undock the head on its dovetail 20× (§9.6.1): fin enters
      the groove without force, slide stops positively, thumb screw
      reaches the nut block; weigh the assembled head, confirm CG
      inside the shoe polygon, and tip-test the docked robot under
      braking (head mass is high, overall height ~357 mm). Table-dock
      hinge range still TBD — design it against the same shoe pattern.
- [ ] Bench-soak the closed slim display case (§9.6): Pi/cooler/carrier/
      UPS/bucks temperatures with vents as modelled (carrier goes ASA
      if its zone sustains >60 °C); verify mic-pod port alignment,
      speaker-pod vibration isolation (no camera blur while speaking),
      and buck-pot access on the sample rear cover.
- [ ] Bench-prove Pi-owned pan-tilt standalone (§9.5.1): PCA9685 I²C
      drive from the Pi (shared bus with the UPS gauge), slew/soft
      limits, servo-stall with no Pi brownout or camera dropout —
      with the head undocked, no ESP32 involved.
- [ ] Prove head charging docked (robot UPS → umbilical → head UPS
      charger input, fused 3 A) with no Pi brownout on plug/unplug, and
      that neither UPS bus parallels the other (§9.6.1).
