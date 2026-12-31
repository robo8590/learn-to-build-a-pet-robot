# Arm SO-ARM101: assembly, on hold

**ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.**

A record, for somebody who builds this arm later. Parts and files: [arm parts](parts.md).

**The commands were checked against LeRobot 0.7.1 without a real servo.** If one behaves differently, stop and tell us.

**Films that show every step:** [LeRobot's guide](https://huggingface.co/docs/lerobot/so101) (follower only) and [Robonine](https://robonine.com/docs/so-arm101/follower/), which uses the same 12 V servos. Where they differ from this page, this page counts: we lead the wires another way.

## Rules

1. **12 V only for this arm.** Never the 5 V supply of a Pi, never 19 V of a laptop.
2. **Switch the 12 V off at the socket strip before you plug or unplug any lead.** USB may stay in.
3. **No servo goes into a printed part before it has its number.** Later you cannot reach its plug alone.
4. The first time, the arm lies on the table, one hand is at the switch, and nobody has fingers in it.
5. Never turn a joint by force, and never while the servo holds.
6. Tighten screws in plastic gently: stop when the head touches.

**Tools:** cross-head screwdrivers 0 and 1, small flat screwdriver, side cutter, meter, labels. No soldering. A laptop with macOS, Linux or Windows; the MacBook is enough.

## 1. The 12 V side, once

Everything unplugged:

1. Push the XT30 adapter onto the supply's round plug. Heat shrink over both, so that they never come apart: this plug also fits sockets it must not go into.
2. Measure: supply on, about 12 V at the XT30. Note which contact is +. Supply off.
3. Lead with the XT30 plug: its + wire into a lever connector, the fuse holder's wire beside it, 5 A fuse in. The fuse holder's other wire goes to the servo adapter's screw terminal **+**, the lead's minus wire to **−**.
4. Both jumper caps of the adapter on **B**: that is USB.
5. Plug the XT30 together, switch on, and measure at the terminal: about 12 V, + at +. Off again. **Never use the adapter's round socket.** It has no protection against a wrong plug.

The laptop, and numbering each servo (here 1 to 6): [servo setup](../pod/details/servos.md). For the arm the 12 V comes from the switched socket strip.

| Number | Joint | | Number | Joint |
| --- | --- | --- | --- | --- |
| 1 | turning at the base | | 4 | wrist up and down |
| 2 | shoulder | | 5 | turning of the wrist |
| 3 | elbow | | 6 | gripper |

**It passes if** the program says so, it runs evenly without grinding, and stays cool. The number stays in the servo without power. Don't turn the shaft afterwards: it stands in the middle, and that helps while building. **Note the firmware it prints:** all six must have the same.

## 2. Clean the prints and try the fits

Remove all supports with the small screwdriver, also in the slots. Then try a servo in every place before you use a screw. It should slide in by hand. If a place is tight, scrape the plastic; don't press on the servo.

## 3. Build it

**No power during this section.**

**At every joint the same:**

- **Driven horn** (with teeth): push it on without turning the shaft, then M3 × 6 in its middle. **Second horn:** only slide it on at the other side; it has no screw in the middle, so hold it until the arm part is on.
- **Plug the servo's lead in before the servo goes into its place.** Later you cannot reach it.
- **Set the next arm part on in the middle of its way:** it must be able to turn about equally far to both sides. If not, take it off and turn it by a quarter.
- M2 × 6 holds the servo, M3 × 6 the arm part on its horns.

| Step | Servo | Put together | Screws |
| --- | --- | --- | --- |
| 1 | **1** | Leads into servo 1: the 300 one (to the adapter) and a short one (to servo 2). Horns on. Servo into `Base`. `Base_motor_holder` over it. `Rotation_Pitch` onto the horns. Then set in `Motor_holder_Base` for the shoulder | M2: 4 + 2. M3: 1 + 8 |
| 2 | **2** | Short lead from servo 1 in. Horns on. Servo from above into the shoulder. `Upper_arm` onto the horns | M2: 4. M3: 1 + 8 |
| 3 | **3** | The **900** lead in (to the adapter) and a short one (to servo 4). Horns on. Servo into the end of `Upper_arm`. `Under_arm` onto the horns | M2: 4. M3: 1 + 8 |
| 4 | **4** | Short lead from servo 3 in, and one to servo 5. Horns on. `Motor_holder_Wrist` over the servo, both into the end of `Under_arm` | M2: 4. M3: 1 |
| 5 | **5** | Short lead from servo 4 in, and one to servo 6. Servo into `Wrist_Roll_Pitch`. **Only the driven horn.** Then the wrist onto the horns of servo 4 | M2: 2. M3: 1 + 8 |
| 6 | **6** | `Wrist_Roll_Follower` onto the horn of servo 5. **Now push two M3 nuts into its two slots, for the camera.** Lead from servo 5 into servo 6. Servo in, both horns on. `Moving_Jaw` onto the horns | M2: 4. M3: 4 + 1 + 8 |
| 7 | – | Camera's mount onto the gripper, camera onto it (or later) | 2 × M3 × 8, M2: 4 |

Together 24 M2 × 6 for the servos and 50 M3 × 6.

## 4. Lead the wires

```text
adapter, socket 1 --300-- servo 1 --150-- servo 2
adapter, socket 2 --900-- servo 3 --150-- servo 4 --150-- servo 5 --150-- servo 6
```

- **There is no lead between servo 2 and servo 3.** The films show one. We use two leads from the adapter, because one plug should not carry the current of all six servos.
- **The 900 lead** runs through the base and along the shoulder and upper arm. Leave a loose loop at the base and at the shoulder. Roll up the rest beside the base and tie it there.
- Move every joint by hand to both ends. No lead may get tight, caught or into the jaw. Only then pull the cable ties tight and cut them.
- Camera's cable: the same way, its own loop at every joint.
- The adapter sits on the official plate, which slides into the slot at the back of the base; two cable ties through its holes hold it. It moves into our own box when that is printed.
- Clamp the base to the table with two screw clamps. The arm reaches 440: keep that free.

## 5. First power, and the calibration

**The arm lies on the table. The printed shoulder stop is not on yet.**

1. Look once more: XT30, fuse, + at +, both caps on B, no lead between 2 and 3.
2. 12 V on. **The arm must stay limp.** If a joint holds or moves: off, and tell us.
3. Now it learns where its middle is:

   ```bash
   lerobot-calibrate --robot.type=so101_follower --robot.port=PORT --robot.id=sparky
   ```

   **Hands off while it starts:** for a moment it switches the servos on, then off again. It draws the pose it wants: every joint in the middle of its way. Hold the arm like that and press Enter. Then move every joint **except the turning of the wrist** slowly from end to end, once each, and press Enter.
4. Look at the result, and stop it with Ctrl-C:

   ```bash
   python scripts/arm_servos.py angles --port PORT
   ```

   In the middle pose the first four joints show roughly 0. The shoulder leaned back shows about 100, plus or minus.
5. Keep a copy of the file whose name the calibration printed.

**Why without the stop:** LeRobot's zero is the middle between both ends. With the stop on, the shoulder's zero would be about 15° off, and models trained in simulation would miss. So take the stop off before every new calibration.

## 6. Our limits

They sit in the servos themselves, so they also hold when a program has a fault.

```bash
python scripts/arm_servos.py limits --port PORT
```

It asks you to lean the upper arm back once, writes the limits of [arm limits](limits.md) and shows them:

| Joint | Torque | Angle |
| --- | --- | --- |
| 1 base | 40 % | 90° to both sides |
| 2 shoulder | 50 % | back to 65° |
| 3 elbow | 50 % | as calibrated |
| 4 and 5 wrist | 30 % | as calibrated |
| 6 gripper | 25 % | as calibrated |

**LeRobot's own commands change some of them back.** Each one sets the gripper to 50 %. Each one also sees that our angle limits differ from its file and asks what to do: press Enter, and it writes its own. So after **every** LeRobot command, run `limits` again. `check` instead of `limits` only looks. Our robot program will have to do this by itself; it does not exist yet.

LeRobot also sets the highest acceleration at every start. The arm then starts very suddenly: keep well away.

## 7. First movement and tests

One joint after the other, the arm lying or held, one hand at the switch:

```bash
python scripts/arm_servos.py joint 6 --port PORT
```

It moves only this joint, 10° to each side, slowly, and lets go. Go on with 5, 4, 3, 1, and 2 last. For 2, hold the upper arm.

| Test | Passes if |
| --- | --- |
| Each joint moves | it is the right joint, even and quiet |
| Switch off while a joint holds | limp within 1 s. If not, tell us: then it needs another switch |
| After 10 minutes of small movements | servos warm at most; the 900 lead and all plugs not hot |
| Every screw | still tight. Check again after the first hour of use |

**Then measure for us:** weight of the arm with its camera (we expect 810 to 840 g); adapter, fuse holder, lever connector and XT30 with a caliper; how far each joint turns with its cables on. This releases our own parts ([arm parts](parts.md)). The shoulder stop has its own test ([arm limits](limits.md)). Lifting and the rover come only after that.
