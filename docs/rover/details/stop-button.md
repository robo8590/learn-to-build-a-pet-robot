# Rover: the stop button and its circuit

**Decided by the user: one button for stop, start and emergency, and it cuts the arm too.** The circuit is proposed. It replaces the main
switch, START, the load switch and circuit C. Buy and wire nothing yet.

```text
pack + ─ fuse 20 A ─┬─ relay 1 ─ relay 2 ─┬─ 4 x BTS7960
                    │                     ├─ arm (one 5 A fuse, on the arm)
                    │                     ├─ fuse 2 A ─ USB hub (ESP32, wrist camera, arm's servo adapter)
                    │                     └─ 33 kΩ ─ ESP32 pin 1 ─ 10 kΩ ─ pack −   (battery voltage)
                    └─ fuse 1 A ─┬─ button, contact 1 ─ coil of relay 1 ─ pack −
                                 └─ button, contact 2 ─ coil of relay 2 ─ pack −
```

**The wire that measures the battery** has only the 20 A fuse in front of it. So its 33 kΩ resistor sits with one leg **in the lever connector itself.** Then at most 0.4 mA can flow in the thin wire behind it, wherever it
touches. The 10 kΩ sits at the ESP32. 12.6 V becomes 2.9 V. Proposed; measure before pin 1 is connected.

**Press: both relays open. Twist or pull the button: everything on the rover comes on.** The Pi and the display run from the pod and do not notice.

| Checked on paper | Result |
| --- | --- |
| One relay welded, or one button contact stuck or bridged | the button still cuts |
| One coil or button wire loose | power goes off, or does not come on |
| Both relays welded | **the button fails** |
| Current through each button contact | 0.15 A, 0.30 A for both relays: 3.6 W while the rover is on |
| Drain when off | only the pack's own protection board |
| Peak at switch-on | 100 to 230 A for less than 1 ms (estimate). TE rates the relay for 40 A with a plain load, and gives nothing for this. **Test it** |

- **Why not the button alone:** a normal 22 mm contact block may carry 10 A, but is rated for switching only 0.5 A at 24 V DC with a coil or motor
  as load (Schneider ZBE102). So it switches the two coils.
- **Why not one big switch:** the Albright ED125 (125 A) is 62 wide with its bolts. It would close the way of the rear motor cables, and its maker says
  not to use it for regular switching.
- **Finding a welded relay:** the ESP32 has no power when the button is pressed, so it cannot see it. **Once a month, and after every blown fuse,** pull
  out one relay at a time, with the wheels lifted. The rover must go dead each time.
- **Relay, for example** TE V23134-B0052-X270 (order number 1-1414099-0): 12 V car type, 40 A at 14 V DC, coil 90 Ω with a resistor across it. It pulls
  in at 7.2 V or less at 23 °C, about 8.3 V with a coil at 60 °C (copper, our calculation), and releases at 1.6 V. A diode across the coil would slow
  it, and TE says that it shortens the contact's life.
- **The button:** one piece, or one whose contacts open when the contact block comes off its back. It stays pressed until it is twisted or pulled. Two
  normally closed contacts, marked as positive opening (IEC 60947-5-1, appendix K), that stand the coil's short spike of about 95 V.
- **The motors must not twitch at switch-on.** Motor power now arrives while the ESP32 is still starting. So one ESP32 pin switches the enable inputs
  of all four drivers, and 10 kΩ to ground keeps them off until the program runs ([wheels and control](drive.md)).
- **When the button is released, power returns at once.** Nothing may move by that alone: see the rule in [safety rules](safety.md).
  The ESP32 may stay awake through the hub while the button is pressed. So when the voltage behind the relays is gone, it switches the enable pin off and forgets every speed
  command. It drives again only after a new command that was given after the release.
- **The wheels roll on:** without power the motors do not brake. Measure the stopping distance at full speed.
- **Still to test:** pressing and releasing while the wheels are still turning. The motors work as generators then.

## Where the button is

- **E-stop: in the middle of the back, below the upper plate, facing back** (decided by the user, 2026-12-29).
  - Button face at `(−178, 0)`, its middle 90 above the floor, between the two rear drivers. The Wi-Fi mast stands at the right rear corner,
    its nearest part more than 100 from the button's middle.
  - **There the arm can touch the button.** It can lean back over the pod beside the display's tower, and down behind it. Closest distances
    found by a search over many poses, with the display in any position, a few mm on the safe side. Whether the arm can travel to that pose is not checked.

    | The shoulder may lean back to | Arm to the button | Arm to a hand 60 behind it |
    | --- | --- | --- |
    | −100, its full range | **4**, so count it as touching | 30 |
    | −85 | 33 | 63 |
    | −76, for a moment in a hard fall ([arm body](../../arm/body.md)) | 59 | 90 |
    | −70 | 86 | 115 |
    | −55 | 149 | 178 |
    | −100, button 60 to the right (earlier place) | 47 | 63 |

  - **Agreed by the user:** the shoulder leans back to −70 at most. Parking (16) and the furthest reach (75) stay far from that.
    **Not yet agreed:** −70 is where the arm first touches the stop. In a fall the soft rubber gives, and the arm may go on for a moment, to about −76 at most
    (the drawn block without any rubber, VERIFY). This is on the user's review list.
    On paper only places in the air within about 100 of the arm's turning axis are lost. It needs both of these:
    1. **A printed stop at the shoulder.** A candidate is drawn (`shoulder_stop`, test in [arm body](../../arm/body.md)). It must be fitted to the real arm. It is the only one that also works when the button cuts the
       power: the arm then falls, and a servo without power holds no limit. A wrong zero cannot defeat it either.
    2. **The angle limit inside the shoulder servo** (registers 9 and 11). By the memory table from Waveshare, it is kept after power-off if the
       lock, register 55, is 0 while it is written. VERIFY on the real servo that it refuses a target beyond the limit after a restart.
  - **Calibrating removes the servo's limit:** LeRobot's calibration sets the full range, then writes the range that the arm was moved through by hand. And its zero is the middle of that range,
    so the printed stop must be **off** while calibrating, or the zero moves by about 15°. A trained model needs the same zero. Calibrate on a table, put the stop back on, and
    then write our limits with `scripts/arm_servos.py limits`. **Without the stop the arm never stands on the rover with power.** Check the limits at every start of the arm's program.
  - Without the stop the arm **can come near a hand there**. Pressing the button cuts the arm's supply, and the arm then falls.
  - A limit in the robot's program helps, but does not count: the button is for when software fails.
  - The printed `estop_bracket` holds it, with two M3 from below at (−143, ±37.5). A guard on each side ends 1 behind the button's face, so a flat wall
    cannot press it. Between the guards are 96 for a palm. The button's body may be 50 × 60 × 38.
  - Not needed before the arm is fitted, but the decision is needed before anything is cut.

## What the button does to the arm

**Decided by the user: it cuts the arm too.**

| | Arm loses power | Arm keeps power |
| --- | --- | --- |
| Danger | it falls, and the gripper lets go: up to about 3.5 J with 250 g (our estimate) | it can go on pressing or pinching: about 30 N at 100 mm from a joint at stall (our estimate) |
| Someone is caught | the arm goes limp and can be moved by hand | they need the software to let go |
| If the software hangs | still stops | does not stop |

A fall is short and over quickly. An arm that keeps pushing is not, and a hung program is exactly when the
button is needed. The normal stop stays a software "hold", which does not drop anything. The button does
**not** stop the display's two servos or the Pi: they run from the pod's own UPS.

Parts of this circuit: [rover parts](../parts.md). What must be tried on the bench: [open items](../open.md).
