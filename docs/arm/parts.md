# Arm SO-ARM101: files and parts, on hold

**ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.**

**This page is a record, not an order list.** It stays for comparing another arm with this one. The pod's two servos: [buy first](../pod/buy-first.md). Lengths in mm.

The arm would have been the official SO-101 **follower** with 12 V servos, built last: pod, rover, arm.

## 1. The order we had planned

| Step | What | Why |
| --- | --- | --- |
| 1 | (on hold) Buy the servos (A1), the adapter (A2), leads (A3) and the table supply with its fuse (A4 to A9) | every later step needs a servo in the hand |
| 2 | Test each servo alone, give it its number ([servo setup](../pod/details/servos.md)) | faulty ones can still be returned |
| 3 | Print `Gauge_0` and `Gauge_tight_1`, and try them on a servo | shows if the printer's sizes are right |
| 4 | Print the arm (section 2) | |
| 5 | Build and calibrate it on a table | |
| 6 | Measure adapter, fuse holder and plugs, then we release the last three parts of our own (section 3) | they hold these bought parts |

## 2. Official files (on hold, print nothing)

From [TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96), commit `141aea7`, licence Apache 2.0. It was still the newest version on 2026-12-30.

**Never print the shapes `so101_…` from our CAD model.** They are simplified outlines for collision checks, without holes for screws and servos.

| # | File in that repository | Qty | Size | Note |
| --- | --- | --- | --- | --- |
| P1 | `STL/Gauges/Gauge_0.STL` | 1 | 51 × 35 × 10 | **print first** |
| P2 | `STL/Gauges/Gauge_tight_1.STL` | 1 | 51 × 35 × 10 | **print first** |
| P3 | `STL/SO101/Follower/Prusa_Follower_SO101.stl` | 1 | plate 243 × 205, 87 high | **the whole arm, all 11 parts in one file**, already lying the right way |
| P4 | `Optional/SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module/stl/SO-ARM101_camera_wrist_mount.stl` | 1 | 66 × 43 × 35 | wrist camera's mount |

- **Printer bed of only 220 × 220:** take the single files instead of P3. The maker's plate for such printers (`Ender_Follower_SO101.stl`) is 216 × 215, too tight for most of them.
- **What is in P3**, one of each: Base, Base_motor_holder, Rotation_Pitch, Motor_holder_Base, Upper_arm, Under_arm, Motor_holder_Wrist, Wrist_Roll_Pitch, Wrist_Roll_Follower, Moving_Jaw, WaveShare_Mounting_Plate.
- **If the shop wants single files,** they are in `STL/SO101/Individual/`. Most of them lie differently there. `.venv-cad/bin/python cad/make.py arm package` collects them, and its `PRINT_LIST.csv` says for each part which side goes up: the same way as in P3. Never send `SO101 Assembly.stl`.
- **Not needed:** everything called Leader, Handle, Trigger or `Wrist_Roll_SO101`, the Seeedstudio plate, the Lego gauges.
- **A warning about `Moving_Jaw` or `Under_arm`** in the shop's program is harmless: a tiny extra shape lies fully inside the jaw, and two edges of the lower arm are open. The shop's automatic repair is enough.

**Tell the shop:**

| Setting | Arm (P3) | Camera mount (P4) |
| --- | --- | --- |
| Layer, nozzle | 0.2, 0.4 (maker) | the same |
| Infill | 20 % (maker: 15 %, and 20 % for print shops) | 40 % (maker) |
| Walls | 4 (our proposal; the maker gives no number) | 4 |
| Supports | everywhere below 45°, **but not inside the horizontal screw holes** (maker) | tree supports |
| Material | **PETG, decided by the user** | PETG |

- **Why PETG when the maker prints in PLA+:** PLA slowly bends under load in a warm room ([printed parts](../pod/prints.md)). PETG is a little softer; the fourth wall makes up for part of it. The maker's fits are tested in PLA+ only, so **print the gauges in the same PETG on the same printer.**
- **Gauges:** the servo must go into `Gauge_0` by hand, without play. `Gauge_tight_1` is 0.1 smaller and shows how close you are. The maker shows the right fit in [this video](https://youtu.be/dss8E3DG2rA). If the servo does not go into `Gauge_0`, the shop must correct its settings before it prints P3.

## 3. Our own printed parts (on hold, print nothing)

| Part | Waits for |
| --- | --- |
| `arm_nut_frame` | the fit test piece from the same print service. Needed when the arm goes on the rover |
| `arm_adapter_box`, `arm_box_cover` | measured: servo adapter, fuse holder, lever connector, and the printed base |
| `arm_socket` | measured: the 12 V plug with its sleeve. Needed on the rover only |
| `shoulder_stop` | the arm. **Put it on only after the calibration**, and test it before the arm stands on the rover ([arm limits](limits.md)) |

Until the box is printed the adapter sits on the official plate from P3, at the back of the base. **On a table only:** on the rover it would stick out towards the pod.

## 4. Parts of this arm (on hold, buy nothing)

### Group A

| # | Part | Qty | Example | A replacement must |
| --- | --- | --- | --- | --- |
| A1 | Servo 12 V | 6 of one batch, not the pod's two | Feetech STS3215-**C018**, 12 V, 30 kg·cm, 1:345 | be exactly this type, not the 7.4 V ones (C001, C044, C046); each with **two round horns, screws and a lead** |
| A2 | Servo adapter | **1.** The pod keeps its own | Waveshare Bus Servo Adapter (A) | be this one |
| A3 | Servo leads, ready-made, 5264 plug with 3 contacts at both ends | 1 set: 3 × 300 and 3 × 900, unless one is left from the pod | Waveshare SR-Cable-5264-3PIN-MIX-6PCS | have the same order of contacts at both ends. Serves arm and pod |
| A4 | 12 V supply for the table | 1 | Mean Well GST120A12-P1M, 7.5 A at its plug | give 12 V, 5 A or more, plug 5.5 × 2.1 with + inside. Never 5 V, 19 V or 24 V |
| A5 | Adapter from a 5.5 × 2.1 socket to XT30 **female**, ready-made | 1 | – | carry 5 A or more |
| A6 | Lead with XT30 **male** at one end, open wires at the other | 1 | 16 AWG, about 300 | be ready soldered |
| A7 | Fuse holder in the wire, for blade fuses, with 5 fuses of 5 A | 1 | Littelfuse FHAC0001ZXJ | have leads of 16 AWG or thicker, and a cap |
| A8 | Lever connector, 2 wires | 2 | WAGO 221-412 | take 1.5 mm² |
| A9 | Socket strip with a switch | 1 | – | switch both mains wires |
| A10 | USB-A to USB-C cable, **with data** | 1 | 1 m. If the laptop has only USB-C sockets: USB-C to USB-C, or an adapter | – |

- **Why six servos in one order:** the arm's program refuses to start if its six servos have different firmware. One order usually means one batch. The pod's two hang on their own adapter, so theirs may differ.
- **The 12 V lead with its fuse (A4 to A9) comes together with the arm,** so the arm never runs without the fuse (decided by the user).
- **One adapter can set up any number of servos, one after the other.** The finished robot needs both at the same time: the arm's stays with the arm (USB), the pod's sits in the pod (wires to the Pi).
- **The wire size of A3 is not published.** VERIFY: after the load test in [arm assembly](assembly.md) the long lead may be warm to the hand, not hot. 22 AWG is right for it.

### Group B: small parts and tools

| # | Part | Qty | Where |
| --- | --- | --- | --- |
| B1 | M3 × 6 screws, machine thread, flat underside | 50; **should come with the servos** | 6 in the middle of the horns, 44 from the prints into the horns |
| B2 | M2 × 6 screws, self-tapping | 32; **should come with the servos** | 24 servos, 4 camera, 4 our adapter box |
| B3 | M3 × 8 screw and M3 hex nut | 2 + 2 | camera's mount; the maker says they do **not** come with the servos |
| B4 | Screw clamp, opens 30 or more | 2 | base on the table |
| B5 | Cable ties, 2.5 wide and at most 3.5 wide | 10 + 20 | leads |
| B6 | Heat shrink that fits over the plug of A4 and A5 | 1 | keeps A5 on for good |
| B7 | Cross-head screwdrivers size 0 and size 1, small flat screwdriver, side cutter, labels or a white pen | 1 each | the maker recommends 0 and 1 |

**Count the servo's screws when they arrive.** One seller lists 18 screws and two horns for a sister type (C047); for the C018 we found no list. If six bags give less than 50 and 32, buy the rest. The pod takes its screws from its own two bags.

### Group C: can wait

| # | Part | Qty | Example | A replacement must | Waits for |
| --- | --- | --- | --- | --- | --- |
| C1 | Wrist camera, USB (UVC) | 1 | InnoMaker U20CAM, board 32 × 32 | have a 32 × 32 board with holes in its four corners, give 640 × 480 at 30 fps as MJPEG, and let you turn the lens to focus | nothing. Can come later: only the two nuts B3 must go in while building |
| C2 | USB extension for it | 1 | 1 to 1.5 m, USB 2 | – | the length of the camera's own cable |
| C3 | Four M4 × 25 screws with nuts, `arm_nut_frame` | – | | – | the rover's order |
| C4 | Two M3 heat inserts and two M3 × 6 flat screws, one 2-way lever connector, two felt pads 1.5 thick, 1 thick foam tape | – | | – | our adapter box |
| C5 | Soft rubber 4 thick, 28 × 52 | 1 | | – | the shoulder stop |

**Must match each other:** A1 with A4 (both 12 V), A5 with A6 (XT30 female on the supply, male on the arm), A2 with A3 (5264 plug).

## 5. Checked against the maker's instructions

| Question | Answer | Source |
| --- | --- | --- |
| Do 12 V servos fit the printed parts? | yes. The maker offers them for the follower: same parts, "12V 5A+" supply. Robonine's videos build exactly this arm with six C018 | [README](https://github.com/TheRobotStudio/SO-ARM100#sourcing-parts), [Robonine](https://robonine.com/docs/so-arm101/follower/) |
| Which horns? | the two round ones that come with each servo. The driven one has teeth and gets an M3 × 6 in its middle, the other only slides on. Servo 5 gets only the driven one | [LeRobot guide](https://huggingface.co/docs/lerobot/so101) |
| Which screws? | M2 × 6 holds the servos, M3 × 6 everything on the horns | the same |
| Does anything need solder or glue? | no. (A drop of glue fixes the camera's focus at the end) | |
| Is our model the same shape as the files we print? | yes. We compared size, volume and surface of all 11 parts and the camera mount: the largest difference is 0.02 in length and 0.1 % in volume | own check, 2026-12-30 |

## 6. What "VERIFY" means for the arm

| Class | What | What settles it |
| --- | --- | --- |
| **1. Settled by the official files** | size of every arm part; the four holes in the base; the distances between the joints; that the servo fits; the screws; the camera's mount | nothing left to measure. The gauges check the printer, not the design |
| **2. Settled once the part is in your hand** | adapter A2: its holes, sockets and height; fuse holder A7; lever connector A8; XT30 pair with its sleeve; servo leads A3: length and thickness; camera C1: board, holes and cable; screws in the servo's bag | a caliper, one evening. It releases `arm_adapter_box`, `arm_box_cover` and `arm_socket` |
| **3. Only the built arm can show** | how far each joint turns with its cables; the leads in the gap of 21 in front of the pod; where the shoulder leans on `shoulder_stop`; weight and what it can lift; the torque limits; limp after switching off; the parked pose | the tests in [arm assembly](assembly.md) to 8 and [arm body](body.md) |

| Row in the CAD model | Its status should read |
| --- | --- |
| `so101_base`, `so101_rotation_pitch`, `so101_upper_arm`, `so101_lower_arm`, `so101_wrist`, `so101_gripper` | "Settled by the official files. Outline only: print the official STL (docs/arm/parts.md)" |
| the arm's six servos | "Settled by the maker's drawing" |
| wrist camera's mount | "Settled by the official files" |
| wrist camera's board | "Measure when bought: camera" |
| `arm_servo_adapter`, `arm_fuse_holder`, `arm_lever_connector` | "Measure when bought" |
| `arm_adapter_box`, `arm_box_cover` | "Waits for: adapter, fuse holder, lever connector measured" |
| `arm_socket` | "Waits for: XT30 plug measured" |
| `shoulder_stop`, its rubber | "Test on the built arm" |

## Measurement 11: when parts are here

- **Answer:** not owned, and built last (after pod and rover). The design uses the official SO-ARM101 files.
- **Settled by those files (2026-12-30), nothing to measure:** the base's four holes (within 0.04 of ours; a 4.5 bolt leaves room for the printer), its thickness at the screws, and how far it sticks out. `arm_package.py` takes the files from one fixed version and checks them.
- **Measure when the parts are here:** (a) servo adapter: length, width, height, holes, and where its sockets are;
  (b) fuse holder with its cap, and the WAGO 221-412; (c) XT30 plug with its sleeve; (d) thickness of the printed base where our box clips on;
  (e) whether a servo plug and its bend fit in 21; (f) the wrist camera's board: size, hole spacing (27 or 28), and height of
  the parts and the plug behind it (we allow 9).
- **Measure on the built arm:** weight with servos, without supply (we expect 810 to 840 g; the CAD still uses 667 g); how far each joint turns with its cables on; the shoulder stop's test ([arm limits](limits.md)).
- **Blocks:** printing `arm_adapter_box`, `arm_box_cover` and `arm_socket`. **Since the hold it blocks the upper plate and `arm_nut_frame` again:** their holes for the arm fit only the SO-ARM101.

| Part | Values | Source |
| --- | --- | --- |
| SO-101 arm base | about 110.9 × 87 × 72 overall | [Base_SO101.step](https://github.com/TheRobotStudio/SO-ARM100/blob/main/STEP/SO101/Base_SO101.step) |
