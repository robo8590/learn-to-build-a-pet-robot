# Pod: how the display turns and tilts

Two servos move the display with its camera. **The program that moves them is not written yet.** Until it exists the display stays limp and leans on its stop. Everything that program needs is on this page. Setting up the servos on the desk: [servo setup](servos.md).

![Pan and tilt, the display see-through](../img/joints.png)

## Angles

| | Pan, ID 8, in `pan_tower` | Tilt, ID 7, in the mast's cradle |
| --- | --- | --- |
| Commanded | ±90° | −25° to +40°, and −30° for arm work |
| Cables free to | ±110° | −30° to +45° |
| Printed stop | ±112° | −33.5° and +48.5° |

- **Tilt stops:** blocks on `display_mast` stop the yoke, also with the power off. Set the servo limits to −30° and +45° so it never pushes against them.
- **Two fixed display positions:** driving is pan 0, tilt −15°. Arm work is pan −20° (to the right, away from the
  arm), tilt −30° ([arm body](../../arm/body.md)). The model must always see the same view, so do not use other positions for these two.

- **Real zero:** the horns' teeth allow only steps, so the display is a little off after building. The program sets the real zero once the display is on, **before** any angle limit is used.

## Mechanics

- **Display on its own mast.** The Waveshare 7-inch display stands on its own printed mast, screwed to the pod's lid at `X=−45`,
  and stays there: an **ID8 pan servo**
  in the tower turns it `±90°` soft (`±110°` mech) to face the user
  while talking, and an **ID7 tilt servo** in the cradle tilts it
  independently. Neither motion moves the arm, and the arm's parked fold
  stays below the display's bottom edge (`Z=306`) so the screen remains
  visible.
- **Mast servos.** The mast's cradle (tilt axis `45 mm` ahead of the
  pan axis and `170 mm` above `pod_base` top, i.e. `Z=372`) holds the
  tilt servo (`sts3215_servo_7_display_tilt`, horizontal Y-axis shaft);
  both its horns bolt to the printed **VESA 75×75 mm** yoke
  (`vesa_bracket`), which attaches via 4× M4 screws to brass inserts on
  the back of `display_housing`. The pan servo
  (`sts3215_servo_8_display_pan`, vertical Z shaft) sits in `pan_tower`
  and only turns `pan_hub`; two ball bearings carry the weight. Cables
  run in a loop behind the tower and mast (no continuous rotation).
  All of them, the thin round HDMI cable too, run as one bundle of about 11
  over the clamp bars (`cable_bar`), in a black sleeve that ends in `display_cable_cover`. The camera's cable may stay visible behind the display (decided by the user). Free lengths: 130 while turning, 128
  while tilting. A mock-up with the real cables comes before the clamps are final.
- **Clearances & torque.** Over the full pan × tilt sweep, the display +
  top cameras clear `pod_base` top by about **90 mm** and keep about 24 mm to the parked arm. The
  swept bottom stays at `Z≈292` (arm base top `Z=204`). Worst-case static tilt load (`~819 g` with a 100 g camera, looking
  down 30° ≈ `3.4 kg·cm`, with the display counted at 397 g) is **~34 %** of the 12 V
  STS3215 C018's rated `10 kg·cm`. Pan gravity torque is ~0 (vertical axis).
- **Control:** the pod's own Waveshare Bus Servo Adapter (A), on the Pi's UART ([pod wiring](wiring.md)). An arm has its own adapter, on USB.

Numbers: `cad/pod/params/` (`display.py`, `mast.py`, `tower.py`, `movement.py`). `.venv-cad/bin/python cad/make.py pod numbers` sweeps display and camera over pan ±110° and tilt −30° to +45°.

## Limits inside the servos

| Servo | Needs at most | Torque limit | At a stall, at most about |
| --- | --- | --- | --- |
| Tilt, ID 7 | 3.4 kg·cm (above: worst case) | 30 %, about 9 kg·cm | 0.8 A |
| Pan, ID 8 | friction only | 15 %, about 4.5 kg·cm | 0.4 A |

- **The limit is stored in the servo itself,** so it also holds without our program, or when the program has a fault. The torque switch is off at every start, so the servos are limp then.

| Register (Waveshare's table) | Factory | Tilt, ID 7 | Pan, ID 8 | What it does |
| --- | --- | --- | --- | --- |
| 16, maximum torque | 1000 = 100 % | **300** | **150** | the main limit. Copied to register 48 at every start |
| 28, protection current, steps of 6.5 mA | 511 | **138** = 0.9 A | **77** = 0.5 A | second barrier, if a program raises register 48 again |
| 38, time for it, steps of 10 ms | 200 = 2 s | 50 = 0.5 s | 50 = 0.5 s | |
| 36, overload torque | 80 % | 25 % | 12 % | at 80 % the servo would never notice a stall, because its limit is lower |
| 35, time for it, steps of 10 ms | 200 = 2 s | 200 | 200 | |
| 34, torque after an overload | 20 % | 20 %, about 6 kg·cm: still holds the display | 5 % | |

- **How to write them:** register 55 (lock) to 0, write, then 55 to 1. Switch the servo off and on, and read all of them back.
- **Pan at 15 % is only a start value.** Bending the cables may take 2 to 5 kg·cm at 110° (estimate). Once all cables are in, turn to both ends and read the load.
  If it needs more than half of the limit, set 25 % and do the sum for the 2 A fuse again.
- **Calculated, not proven:** the stall current counts as falling in step with the torque limit. It probably falls faster, so the real value should be lower.
  VERIFY too whether registers 34 and 36 count in percent of the full torque or of our limit.
- **Acceleration,** register 41: 0 means as fast as possible. The program must set a gentle value before the first movement.

`scripts/arm_servos.py new 7` and `new 8` write these registers. Source: [servo registers](https://docs.waveshare.com/Memory_Map_Explanation/ST_Servo_Memory_Map_Explanation).

## Start sequence

1. The push switch turns on the display, the hub, the voice board and the Pi. The servos get power but stay limp.
2. When the Pi runs, the program checks the registers above, reads both angles, and makes them the targets.
3. Torque on for tilt. After one second, torque on for pan. Then move, one after the other, with a gentle start.
4. During loud speech, move only one servo at a time.

The rule for every start: releasing a button, or power coming back in any way, moves nothing ([safety rules](../../rover/details/safety.md)).

**The display's own rule for driving:** the robot must not drive while the display is turned away from the way ahead ([display and camera](display.md)).
