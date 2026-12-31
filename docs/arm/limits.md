# Arm (SO-ARM101): limits, start and shoulder stop, on hold

**ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.**

## Limits inside the servos, proposed

They hold when our program fails, but not without power. Write each one with the servo alone on the bus, and check all of them at every start.

| Joint | Torque limit (register 16) | Angle |
| --- | --- | --- |
| 1 pan | 40 % | ±90 |
| 2 shoulder | 50 %, that is 15 kg·cm and about 1.5 A at 12 V | −65 at the back, 5 before the printed stop ([stop button](../rover/details/stop-button.md)) |
| 3 elbow | 50 % | as calibrated |
| 4 wrist flex, 5 wrist roll | 30 % | as calibrated |
| 6 gripper | 25 %, about 0.7 A | as calibrated |

- These are starting values from our estimates. VERIFY on the real arm.
- **`scripts/arm_servos.py` writes and checks them** (tried on a simulated bus only). First calibrate **without** the shoulder stop: LeRobot's zero is the middle of the recorded range, and the stop would shift it by about 15°.
- **LeRobot compares the angle limits with its calibration file at every start.** They differ now, so its own commands ask, and Enter puts its limits back. Our program must call
  `connect(calibrate=False)`, and then write and check ours.
- **LeRobot also sets the acceleration to its maximum** (254, register 41) at every connect, for smooth following of a leader arm. Our program sets a gentle value again.
- **LeRobot writes its own gripper limits at every connect** (torque 50 %, protection current 250, overload 25 %; `configure()` in `so_follower.py`). So our program writes ours again
  after that, and reads them back.

## Start, with the torque off

The rule: [safety rules](../rover/details/safety.md).

1. Power returns. The servos must be limp. VERIFY on ours.
2. The program reads all six angles. If one cannot be read, it stops here.
3. It writes these angles as the targets.
4. LeRobot connects. Its `configure()` switches the torque **on** at its end, so step 3 must come before it, or the arm may jump to an old target.
5. It writes our limits again and checks them.

**First test of this:** the arm lying on the table, a hand at the switch, one joint after the other.

## Testing the shoulder stop

`shoulder_stop` is a candidate until the real arm is here. It stands behind the shoulder's motor holder, turns with it, and is held by two cable ties. On top are 4 of soft
rubber. The arm first touches at about −70. In a fall the rubber gives way, and the arm may swing on for a moment, to about −76 at most in the drawing. There it still stays 59 from the stop button ([stop button](../rover/details/stop-button.md)). If the stop breaks, nothing keeps the arm off the button. By our estimate a falling arm brings up to 1.6 J with 250 g in the gripper and 0.75 J without; gear friction will take some of it. It lands close to the shoulder's axis, so the force is high, and
the arm's own printed shoulder may break first. So:

1. No load. Lean the arm back by hand until it touches. Measure the angle: about −70.
2. Torque off, let it fall from 5° before the stop, then from 10°, 20° and upright. Look for cracks after each fall, at the stop and at the shoulder.
3. Only then with a weight. Keep hands and the pod away.
