# Log: rover and arm

Rounds 5 and 11, and the stop button's place. Old entries keep their wording, so they name pages that no longer exist, such as `HARDWARE.md` §4.2. [The table](README.md) says where that text is now.

## Round 5 — Arm, rover and table use

- **Driver:** mech
- **Reviewer:** integration
- **Date:** 2026-12-29
- **Status:** approved by integration. Nothing here is released for cutting, printing or buying.

### Decision

- **Arm on the rover:** its own base straight on the upper plate, pan axis at X 122, **50 to the left**. One number sets the
  50: `ARM_DOCK_Y`. No adapter plate. Four nuts lie in `arm_nut_frame` under the plate.
- **Upper plate:** four holes for the pod, a slot under the pod's cable opening, four holes for the arm, two for the nut
  frame, and one cable pass at (50, 50). The old e-stop hole and the pass at (50, −50) are gone. **Not to be cut yet.**
- **Parked pose:** folded, turned 87° to the left.
- **Two display positions:** driving pan 0, tilt −15°; arm work pan −20°, tilt −30°.
- **Arm on the pod:** `arm_lid_adapter`, and a table foot of 12 mm plywood, 340 × 340, on all five posts.
- **Wrist camera:** in the arm's official 32 × 32 mount. `wrist_cam_stand` holds the same board on a table.
- **Arm's supply:** two fused feeds, proposed and unproven. Load limits, driving rule and hub requirements: `HARDWARE.md` §4.2, §8.8 and §9.7.
- **E-stop, START, relay, load switch:** only space is reserved. The user decides (C14).
- **Second stop on a cable:** proposed. It opens both paths, an empty socket stops the robot, and a shorting plug replaces it for
  driving (`HARDWARE.md` §4.3).

### Reasons

- In the middle, the arm hides its own working area. 50 to the left, the depth camera sees 59 % of the targets instead of 34 %, and
  the gripper 84 % instead of 42 %. The right side sees less of the gripper.
- A deck adapter would only raise the arm. The base's own holes reach the plate, and the frame lets one person fit the nuts.
- Plywood holds as much as 3 mm aluminium (3.6 against 3.5 times the tipping moment) and is easier to have cut.

### Corrected during the round

- **E-stop distance.** Earlier messages gave 74 and 125 to the arm. **Both were wrong:** they came from poses 10° apart, and
  the 125 belonged to a dock on the right. A finer search gives 20 for that place. The best place found is at the rear on the base plate: 30 from the
  button's edge, 62 from a hand behind it. No place that we searched, along the rear and at START, reaches 120.
- **All other distances from the coarse search,** searched again. Worst pose for a moving arm, measured for a parked one:

| Distance from the arm to | Before | Now |
| --- | --- | --- |
| Display, over its whole movement, arm parked | 16.8 | **19.5** (new parked pose) |
| Wi-Fi mast, arm parked | 191 | **191** |
| Wi-Fi mast, arm moving | not stated | **0: it can hit it** |
| Hand's room at charge jack and switch, arm parked | 75 further | **40 further**, but the room itself is now larger (60 out). 100 in all |
| Charge jack and switch, arm moving | "within reach" | **0** |
| Hand at START, arm parked | 166 | **115** (START has moved, exact shapes) |
| START, arm moving | 0 | **0** |
| E-stop, arm moving | 74 | **30** to its edge, 62 to a hand (new place) |
| Cabled stop, arm moving | 81 to the socket | **43** to the plug, 45 to the socket, 71 to the hanging cable, 101 to the cable on the floor |
| Rover tips forward, sideways, backward, 250 g far out | 0.33, 0.58, – g | **0.32, 0.55, 0.54 g** |

  My second search still missed poses: the reviewer found one at 61 from the plug where it said 81. The third one starts from 730 000
  random poses and repeats the reviewer's result. In the closest poses the arm's slightly enlarged shapes just graze the upper plate, so
  the real distances may be a little larger, not smaller, as far as this search can tell.
- **Load limits.** An earlier "500 g held close" is withdrawn. One table now, in §9.7.
- **Relay space** first took the spanner's room at a pod bolt. Moved 10 back, and `params.check()` now tests it.

### Changed after the review

- **E-stop circuit:** a second 1 A fuse in the holding path, and the holding current now comes from behind the load switch. Then a low battery
  or a short in the cabled stop cannot bring the power back without START. Proposed, to be tested.
- **Cable opening in the upper plate:** 48 × 24 instead of 44 × 20, for an edge strip. The plate program drops two bolt-down
  holes beside it, (−100, ±40): they lay under the pod and were of no use. 28 of metal to the nearest hole left.
- **Load switch's space:** 4 further left, so the present UPS and a bigger battery both fit.

### Where the USB hub could go (proposed, no holes)

| | Under the base plate, in the middle | Where the rover's UPS is now |
| --- | --- | --- |
| Room for plugs | 40 or more on both long sides | 48 and 50, in one narrow place |
| Height above the floor | 38, about 35 with a dust cover | 96, protected |
| The bigger battery | keeps its place between the plates | must go under the base plate, about 21 above the floor |
| Cable from the pod to the hub | about 220 | about 100, not worked out |
| Against it | dust, and motor wires about 45 from the USB 3 cable | the battery is the lowest and least protected part |

Recommended: under the base plate. The robot's ground clearance stays 20 with both.

### What the owned wheels and motors change

Not redesigned here. The parts are 6.7 hex, and the motors look shorter than the 95 in the design.

| Affected | How |
| --- | --- |
| Wheel coupling | must be redrawn: 6.7 hex, not 12 |
| Track, now 280 | follows from the motor's length. Shorter motors allow a narrower robot |
| Tipping sideways, 250 g at full reach to the left | 0.55 g at 280, 0.43 g at 240, 0.35 g at 210 (estimated masses) |
| Wi-Fi mast | ends 1 inside the wheels' outer faces today. With a narrower track it would stick out |
| Parked arm, START | placed between or inside the wheels: check again |

So a shorter motor is no reason to make the track narrower. Keep 280 if the shaft and brackets allow it.

### Behind the plates

The Wi-Fi mast sticks out 26 behind the plates and the proposed e-stop 28. The dock is at the front, so docking is not
affected. Backing away from the dock is blind: see the rule in §8.8.

### Checks

- `params.check()`, 25 tests, `build.py`, `model.py`, `export_parts.py` and `webview.py` run.
- `check_pod.py` tests the new parts, the parked arm, its loads while braking, tipping on the rover and on the table, and
  119 screws. The full check passes: 0 failures, and the same three open
  points for the cable mock-up as in round 4.
- The program is about ten times faster now: 4.5 instead of 45 minutes on the round 4 files. This round's files take about 10,
  because the arm has more surfaces. Its output is identical to the old
  program's, on the round 4 files and on files with clashes planted on purpose.
- Not tested by the program: the leads behind the arm's base, the sound of the covered speaker, and the real arm.

### Still open

- **User:** e-stop circuit C14 with its rear place, the second button on a cable, and START. Decided: the button cuts the arm's power,
  and the robot gets the wrist camera as well as the Gemini 2.
- **Before cutting the upper plate:** the real arm on sheet 2 (item 11), and the e-stop decision.
- **Base plate, must be fixed before cutting:** the charge inlet leaves only 1.0 of metal to two motor-cable slots. Older than this
  round, and not changed here.
- The supply's voltage dip, the servos' cut-out, all masses, and the 0.15 m/s limit: measure on the real parts.
- Wi-Fi adapter: cannot be measured before 2 January 2027.

### Put in by the reviewer

- **Cable test:** [cable test](../pod/tests/cable-test.md) and two paper sheets at full size, `cable_test_sheets.pdf`. It replaces the
  mock-up described in rounds 1 and 4.
- **Wiring table:** `wiring.json` is the only place to edit. `scripts/wiring_csv.py` checks it and writes `wiring.csv`.
- **Cables in the 3D viewer:** `cad/cables.py`. They are pictures only: no part, STEP file or check uses them.
  Stripes mean that a route is not proven.
- **Camera cable:** the drawn route is 615, or 655 with the slack for the lid, against 720 estimated in round 4.
  A 1 m cable then leaves up to 345, but the three turns hold only 339. So measure the route first.

### Corrected or settled

| Topic | Now |
| --- | --- |
| Sound | the I²S amplifier in the pod, in both documents. `ARCHITECTURE.md` still said HDMI |
| Pod charging on the rover | through the pod's own jack only. The dock charges the rover's UPS (agreed by both) |
| Fuse at the pod UPS's battery output | one, 2 A slow, before the wire splits (agreed by both). Place on paper: above the BAT socket, holder at most 32 × 12 × 12 |
| Old text on a third camera, a lid shoe and a "head umbilical" | removed |

### Proposed, nothing wired or bought

- **E-stop circuit C, waiting for the user:** the button holds a relay and enables the load switch behind it, a
  START button is needed after every stop (`HARDWARE.md` §4.3). That the button cuts the arm too is decided. The old plan sent 15 A
  through a contact rated for 10 A, and for switching 0.5 A at 24 V DC.
- **Header supplies, BTS7960 logic supply, encoder supply, no hold-up capacitor:** `HARDWARE.md` §3.3, §5 and §7.2.

### Waiting for a look at the real parts

- The I²C voltage of the UPS, and the pin labels on the ESP32 board.

## Small edit — E-stop in the middle of the back

**Status: edited by mech, approved by integration (2026-12-29).** Only reserved spaces and two slots in the base plate changed. No pod part changed. Nothing is cut or bought.

**Decided by the user (2026-12-29):** one button for stop, start and emergency; no stop on a cable; the bigger battery.

| Topic | Now |
| --- | --- |
| Button | middle of the back, 90 above the floor, face at X −178 |
| Removed | the spaces for START, the load switch, and the cabled stop's socket and plug; the rover's UPS module |
| New spaces | two relays in sockets, one block of fuses, the battery |
| ESP32 | turned across the plate, its USB to the right. The motion sensor stays X forward |
| Right rear driver | back at (−95, −58), like the other three |
| Base plate | the two rear slots for the motor cables moved from Y ±8 to ±31, because the button's body would cover them |

**Still open**

- **The arm can touch the button there.** If the shoulder leans back to −70 at most, the arm stays 86 away, and 115 from a hand. That needs a printed stop as well as
  the servo's own limit: without power the servo holds nothing, and calibrating rewrites its limit. The user decides (§4.3).
- No button, relay, socket or fuse holder is chosen: all sizes are our own allowances.
- The rear motors' cables must pass a gap of 11 beside the button's body. Try it with the real cables and plugs before cutting.
- The mass table still counts the UPS module's 210. The battery is heavier and sits lower, so the tipping figures should not get worse. Update them when a pack is chosen.

## Round 11 — The arm: print files, order list, assembly

**Status: text and a small tool by integration, a candidate.** Nothing is ordered, printed or tried on a real servo.

**Decided by the user (2026-12-30):** the arm's parts are printed from files in PETG, the user buys the motors and builds the arm. No leader arm.

- Build order: pod, rover, arm last. The two display servos are bought first, the arm's six later in one order.
- The arm's 12 V lead on the table has its fuse from the first day, and comes with the arm. Every fuse of the rover is in place before its first power (`HARDWARE.md` §9.9).
- The first purchase for the pod is only the list in `POD_BUY_FIRST.md`, once both engineers have approved it.

| Topic | Result | Where |
| --- | --- | --- |
| Print files | the official SO-101 follower, one file with all 11 parts, two gauges first, the camera's mount. Our `so101_…` shapes are never printed | `ARM_ORDER.md` 2 |
| Our model against these files | the same shapes: 0.02 at most in length, 0.1 % in volume | `ARM_ORDER.md` 5 |
| "VERIFY" | sorted in three classes, with the wording for the model | `ARM_ORDER.md` 6 |
| Setting up the servos | `scripts/arm_servos.py`: test, number, our limits, first movement; with a test on a simulated bus | `ARM_ASSEMBLY.md` |
| Leads | adapter to servos 1 and 3, none between 2 and 3, from one ready-made set | `ARM_ASSEMBLY.md` 5 |

**For the user's review**

| What | Why | The alternative | Changing it later |
| --- | --- | --- | --- |
| Four walls and 20 % infill for the arm | PETG is softer than the maker's PLA+ | the maker's 15 % with thin walls: about 160 g lighter, but softer | hard: print again |
| **The arm carries less than planned: about 100 g close to the base** (table in `HARDWARE.md` §9.7), instead of 200 g. The program refuses every pose that loads a joint above 10 kg·cm, and keeps the gripper within 350 of the pan axis (it can reach 440) | our PETG arm weighs about 810 to 840 g instead of 667 g, and the old table counted only the best angle of the gripper. Stretched out, even empty, the shoulder needs about 12 kg·cm: 10 is its rating, 15 our limit | a higher torque limit: it presses harder on a caught hand. Or thinner walls: lighter, but softer | easy: numbers in the program. The built arm is weighed first |
| A stronger servo in the shoulder, Feetech STS3250 (**settled in round 13: not enough for the user, the arm is on hold**) | it would lift about 130 g up to 300 away | – | – |
| The pod's UPS feeds the first servo tests, through its 2 A fuse | nothing extra to buy, and it is the final wiring | a 12 V mains supply | easy |
| 10 A main fuse for the rover's first tests, then 20 A | a wiring fault then does less harm | 20 A at once | easy |
| `shoulder_stop` is printed together with the arm, before its test | the official files settle its shape, so one order is enough | print it after the arm is built | easy: a small part |
| The rover's upper plate is cut before the arm exists (**withdrawn in round 13: do not cut it**) | the arm was to be the SO-ARM101, and its files give the four holes | wait for the arm | hard: a new plate |
| `arm_adapter_box`, `arm_box_cover` and `arm_socket` wait for the bought parts in the hand | their sizes come from drawings and photos only | print now and risk a second print | easy |
