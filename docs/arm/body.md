# Arm (SO-ARM101): place, reach and load, on hold

**ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.**

Not owned. The parts and the assembly are in [arm parts](parts.md) and [arm assembly](assembly.md), both on hold. All shapes and masses come from the official files (commit `141aea7`). We compared them with the
files to print: the same shapes. So the sizes are settled; what still has to be measured or tested is sorted in [arm parts](parts.md).

## On the rover

The base stands on the upper plate, pan axis at `(122, 50)`. Four M4 × 25 screws go down through its own
holes and the plate, into nuts in `arm_nut_frame` under the plate. `ARM_DOCK_Y` in `cad/arm/interface.py` is the only number
that sets the 50.

- **Why to the left:** in the middle, the arm hides its own working area from the display camera.

| Arm's base, display tilt −30° | Depth sees the target | Colour sees it | Gripper is seen |
| --- | --- | --- | --- |
| In the middle | 30 % | 19 % | 41 % |
| 50 to the right | 53 % | 43 % | 62 % |
| **50 to the left** | **57 %** | **38 %** | **81 %** |
| 60 to the left | 56 % | 45 % | 88 % |

  Share of 272 calculated target places on the floor in front, each row with its best display pan. "Gripper is seen" means
  at least a tenth of it. 60 leaves no room at the plate's edge.
- **One fixed position is enough:** the figures for 50 to the left all belong to pan −20°, tilt −30°. 5° more or less pan
  costs at most 10 points. At tilt −25° they are clearly worse: 40, 19 and 54 % at the best pan.
- **What the camera does not see:** the gripper just above the floor. That is the wrist camera's job.
- **Tilt −30° changes no part.** It is only the servo's limit; the stops are at −33.5°.
- **After every refit** calibrate again where the camera is relative to the arm.

Shoulder joint at Z 251. `ARM_LEAD_TIES` and the other numbers: `cad/arm/params.py` and `cad/arm/interface.py` (`SO101_*`).

## What it can carry

Recalculated on 2026-12-31 for the arm as we print it (PETG, four walls, 20 % infill). VERIFY: weigh the built arm, then calculate again.

- **Weight: about 810 to 840 g** with servos and wrist camera, not the 667 g of the official simulation file. That file matches the maker's light print (PLA, 15 % infill). The CAD
  checks still use 667 g; we repeated them with the higher weight, and they pass.

| Gripper's distance from the pan axis | Gripper level to 45° down | Steeper, up to straight down |
| --- | --- | --- |
| 220 | 130 g | 90 g |
| 250 | 130 g | 20 g |
| 280 | 90 g | nothing |
| 300 | 60 g | nothing |
| 325 | 20 g | nothing |
| 350 | nothing | nothing |

- The table holds for every height between the rover's floor and the shoulder, and stays within the servo's rated 10 kg·cm. The angle is that of the line from the wrist's axis to the gripper's tip.
- **In plain words:** as designed, the arm picks up a pen, an empty paper or plastic cup or an empty drink can, from the floor or from a table, up to about 300 from the pan axis with the gripper
  at most 45° down, or up to 250 straight down. A phone or an apple (about 200 g) is too much to rely on, and a full can (about 350 g) is too heavy.
- **So plan for about 100 g, close to the base.** 200 g works only closer than about 180, with the gripper pointing down steeply. The 250 g in the tipping figures is a safety case, not a promise.
- "Nothing" also means: in some of these poses even the empty arm is over 10, for example 10.9 at 350 with the gripper 60° down.
- **Stretched out to 440, the shoulder needs about 12 kg·cm for the empty arm,** 16 with 100 g and 20 with 200 g.
- **Our limit of 50 % gives about 15 kg·cm** at 12 V while standing still, about 12.4 with the rover's battery at 9.9 V, and less the faster the joint turns. So the empty
  arm can just lift itself from full reach on the table supply, slowly. On a low battery it cannot be relied on.
- **What happens then:** the overload protection should not trip, because it starts at 80 %, above our limit. The arm stops or sags instead, and the servo gets hot. By Waveshare's table it may switch
  off at 70 °C, and then the arm drops. VERIFY.
- **Rule for our program, proposed:**
  1. It calculates the load on every joint from the pose and what the gripper holds (as `joint_loads` in `cad/arm/so101.py` does), and refuses every pose above **10 kg·cm**. A move that lowers the load is always allowed, or the arm could not come back from too far out. If it holds something of unknown weight, it counts 100 g.
  2. As a simple outer limit on top, the gripper stays within **350** of the pan axis. Further out only empty, on a table, for tests.
  3. The shoulder lifts at 10° per second at most. At 9.9 V about 11.3 kg·cm is then left; at 20° per second it would be only 10.2.
- **If it does hang far out:** draw the elbow in first (that needs only about 6 kg·cm), then lift the shoulder.
- **The limit stays at 50 %.** 65 % would carry the empty arm, but it would press on a caught hand with about 19 N instead of 15, 100 mm from the joint. It changes nothing in a fall, because
  then the power is off.
- **Test on the built arm:** empty, gripper level at 350 (about 9 kg·cm), hold for 5 minutes. Pass, proposed: servo 2 stays below 60 °C (register 63) and does not sag.

**Finding: a stronger servo in the shoulder is not enough either** (user, 2026-12-31). We looked at the Feetech STS3250: same size, plug and voltage as the STS3215, 74.5 g, 16 kg·cm rated and 50 at a stall. With it
in the shoulder the arm would lift about 130 g up to 300 from the pan axis at every angle of the gripper, with a second one in the elbow 120 to 200 g there. A full can (350 g) stays out of reach. It would need a torque
limit of 40 %, so it presses on a caught hand with about 20 N instead of 15 at 100 mm from the shoulder, and it takes four M2 machine screws, not the self-tapping ones. Calculated, never tried.
Sources: [Feetech's specification](https://evelta.com/content/datasheets/501-STS3250.pdf), [Robonine's test](https://robonine.com/feetech-sts3250-smart-actuator-evaluation-of-accuracy-torque-and-backlash/).

## Parked, and its leads

**Parked:** `SO101_PARK` in `cad/arm/params.py`. Folded, turned 87° to the left, everything within the wheels and behind the
dock bracket, top at 379. It keeps about 24 to the moving display and 16 to the pod. At the charge jack and the power switch a hand has
100 free.

**Leads.** The servo leads leave the base through two windows at its rear, into a gap of 21 (16 at the motor holder) in front of
the pod, and turn right into the arm's box. Tie them down at once, or they rub on the speaker's grille. VERIFY that a servo plug and its bend fit in the gap.
The three leads of the arm go down through the round pass at `(52, −50)`: both USB leads on through the hole below it to the rover's hub, the 12 V lead to the lever connectors at the right.
`arm_socket`, a printed clip on the upper plate, holds the rover's XT30. The arm's plug goes in from the front.

- **Speaker:** the arm's base stands about 21 in front of it. Try the sound with a 111 × 72 box there.

## On a table

For tests and training. Never on the pod (decided by the user, 2026-12-29). The arm is clamped to the table like a normal SO101. It brings its own servo adapter, its 12 V
lead from a mains supply on a switched socket strip, and the wrist camera ([arm power](power.md)).

- **First tests:** servo adapter and wrist camera plug into a laptop.
- **Training with both cameras:** the user stands the pod opposite the arm, so that the Gemini 2 on the display sees it. No stand and no mount. Servo adapter and wrist camera then
  plug into the pod's Pi ([pod wiring](../pod/details/wiring.md)).
- **From there the camera sees the arm from another side than on the rover.** So data for the rover's final model should be recorded with the arm on the rover.
- **Keep the pod out of the arm's reach:** 600 or more from the arm's pan axis, proposed; the arm reaches 440. Then it may also charge while the arm works ([safety rules](../rover/details/safety.md)).
- **After every setup** calibrate again where the camera is relative to the arm.
- **Not proven:** Orbbec lists tested ARM computers, and we found no Pi 5 among them. Test the Gemini 2 on the Pi 5 while it can still be returned.
- **Which arm profile to load:** the arm's adapter shows up on USB. Whether it stands on the rover or on a table follows from the ESP32: it answers only on the rover.
- **It comes off the rover** as one unit, with wrist camera, servo adapter and fuse: four M4 bolts, two USB plugs and its 12 V plug.

## Wrist camera

A 32 × 32 USB camera board (UVC), for example InnoMaker U20CAM, in the arm's official "Hex-Nut 32x32 UVC" mount on the gripper. 640 × 480 at 30 fps, compressed (MJPEG).
Set the focus by hand, then fix it with a drop of glue. Its own USB cable runs along the arm with a free loop at every joint: about 700
to the base (estimate), so 1.5 m on the rover, and 2 m or an extension on a table. Nothing may hang into the jaw.
