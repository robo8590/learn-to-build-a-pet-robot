# Servo setup: number, limits and middle

For the pod's two display servos: **8 is pan, 7 is tilt.** The same steps would serve an arm's servos, 1 to 6 (on hold).

## Rules

1. 12 V servos only. Switch the UPS off before you plug or unplug any servo lead. USB may stay in.
2. No servo goes into a printed part before it has its number.
3. Never turn a shaft by force, and never while the servo holds.

**The commands were checked against LeRobot 0.7.1 without a real servo.** If one behaves differently: UPS off, and tell us.

## Prepare the laptop, once

A laptop with macOS, Linux or Windows; the MacBook is enough.

```bash
python3.12 -m venv ~/lerobot-env
source ~/lerobot-env/bin/activate        # again in every new window
pip install 'lerobot[feetech]==0.7.1'
lerobot-find-port                        # follow its text; it prints the adapter's port
```

Below, `PORT` is that name, for example `/dev/tty.usbmodem58760431551`. Run the `scripts/…` commands in the folder of this project.

## The servos' supply on the desk

```text
UPS, socket BAT   red ----[lever connector]----[fuse holder, 2 A slow]---- + screw   servo adapter
                  black --------------------------------------------------- - screw
```

The piece in front of the fuse has no protection. Keep it short, and never let the two wires touch.

1. The UPS stands in its plastic panels, so that nobody touches a cell. It is charged. **Switch off, no fuse in the holder, no servo connected.**
2. With the lead still out of the UPS: red into the lever connector, one wire of the fuse holder beside it. The holder's other wire to the adapter's screw **+**, black to **−**. Pull gently at each wire.
3. Both jumper caps of the adapter on **B** (USB). Its round socket stays empty for good.
4. Now plug the lead into BAT and switch on. Measure at the lever connector's test slot (red tip of the meter) against the **−** screw: **+11 to +12.6 V**. A minus sign means that the lead's colours are swapped: switch off, and exchange the wires.
5. Switch off, fuse in, cap on, switch on. Measure at the adapter: + and − as printed. Switch off.

**If the fuse blows, look for the reason. Never put a bigger one in.**

## Test both servos and give them their numbers

One servo at a time, lying free, no horn on it, fingers off the shaft:

1. UPS off. The first servo's lead into the adapter. USB cable into the laptop. UPS on.
2. This one becomes **pan, number 8**:

   ```bash
   python scripts/arm_servos.py new 8 --port PORT
   ```

   It reads the voltage, and stops if the servo's own limit is too low for 12 V. We don't know this limit from the maker: if it stops there although the label says 12 V, keep the servo and tell us.
   Then it turns the shaft slowly 45° to both sides with 15 % of the torque, leaves it **in its middle**, gives it the number 8 and writes the torque and current limits of [pan and tilt](pan-tilt.md).
3. `PASS`: write **8 PAN** on it. UPS off, servo out.
4. The second servo the same way with `new 7`. Write **7 TILT** on it.
5. UPS off. Now both servos into the adapter's two sockets. UPS on:

   ```bash
   python scripts/arm_servos.py pod --port PORT
   ```

   Two lines with `ok`: both have their own number, and the limits survived the restart.

**Pass:** even movement, no grinding, at most warm, two times `ok`. **Fail:** do what the message says; the table below lists what to check first. If the tool says that the connection dropped, the servo is not broken: check the leads and run the same command again.
Send a servo back only when it fails twice, and tell us before.

- **Don't turn the shafts afterwards.** In the robot, pan in its middle means display straight ahead, tilt in its middle means display upright.
- **The horn will not sit exactly straight:** its teeth allow only steps of about 14° (25 teeth, VERIFY), so it can be up to 7° off. That is no fault. Once the display is on, we set the real zero in the software, **before** any angle limit is used.
- **The tool has only run on a simulated servo so far.** If it does anything else than written here: UPS off, and tell us.
- **Later in the pod** the same adapter gets its caps on **A** and three wires to the Pi. The numbers and limits stay in the servos.
- **What the tool cannot do for the pod:** its commands `angles`, `limits`, `check` and `joint` are for the arm, which is on hold. Moving the finished display needs **another program that is not written yet** ([pan and tilt](pan-tilt.md)). The display's own angle limits come only when the display is built on, because only then its real zero is known.
- **The stall test** ([bench test](bench-test.md), step 2) comes later too: it needs that program and a lever that holds the horn.

## If it says `STOP`, or something is odd

| `STOP` or something odd | Do |
| --- | --- |
| No servo answers | UPS on, fuse in? Both caps on B? Other lead. Right port? Is a second servo connected with the same number? |
| "The connection dropped while the servo got its number" | it is not broken, but **its limits are not complete.** Don't build it in. Power off, check its lead and the USB cable, power on, run the same command again. It finds the servo under both numbers |
| "The connection failed", or "no longer answers" | power off at once: it may still be holding. Check the leads, then the same command again |
| "It has angle limits from an earlier use" | it is not broken. Keep it and tell us |
| It does not reach its goal | is the shaft free, no horn on it, the battery charged? Run the command once more. If it fails again, tell us before you send it back |
| It grinds, or gets hot | power off, and send it back |
| Two different firmware numbers | use six equal ones for the arm. Otherwise Feetech's own program on a Windows PC can update them |

The program also prints the firmware. For the pod's two it may differ. An arm needs six equal ones.
