"""Test the 12 V STS3215 servos, give them their numbers and write our limits.

Runs on a laptop with LeRobot 0.7.1 (`pip install 'lerobot[feetech]==0.7.1'`) and
a Waveshare Bus Servo Adapter (A), jumpers in position B. Not yet tried on a real
servo. The steps: docs/pod/details/servos.md for the pod's two, docs/arm/assembly.md for the arm.

ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.
Only `new 7`, `new 8` and `pod` are needed now. The display's own angles, its real zero and its movements need another program: not written yet.

    python scripts/arm_servos.py new 6 --port PORT        # ONE loose servo: test, centre, number 6
    python scripts/arm_servos.py pod --port PORT          # both pod servos together, after switching off and on
    python scripts/arm_servos.py angles --port PORT       # the built arm: its angles, until Ctrl-C
    python scripts/arm_servos.py limits --port PORT       # the built, calibrated arm: write our limits
    python scripts/arm_servos.py check --port PORT        # only read them
    python scripts/arm_servos.py joint 4 --port PORT      # first movement: one joint, 10 degrees to each side
"""

from __future__ import annotations

import argparse
import time

STEPS = 4096                    # per turn
MIDDLE = 2048
TEST_TORQUE = 150               # 15 %, for the test of a loose servo
TEST_SWING = 512                # 45 degrees to each side
VOLTS = (110, 130)              # in 0.1 V: the 12 V supply
MA_PER_STEP = 6.5               # register 69, Waveshare's table
RETRY = 3                       # one lost packet must not end a command
LOST = (ConnectionError, RuntimeError)          # what LeRobot raises when a servo no longer answers

POD = {7: "tilt", 8: "pan"}
ARM = {1: "shoulder_pan", 2: "shoulder_lift", 3: "elbow_flex", 4: "wrist_flex", 5: "wrist_roll", 6: "gripper"}
# docs/arm/limits.md (arm) and docs/pod/details/pan-tilt.md (pod: 7 tilt, 8 pan). 1000 = 100 %.
LIMITS = {
    1: {"Max_Torque_Limit": 400},
    2: {"Max_Torque_Limit": 500},
    3: {"Max_Torque_Limit": 500},
    4: {"Max_Torque_Limit": 300},
    5: {"Max_Torque_Limit": 300},
    6: {"Max_Torque_Limit": 250},
    7: {"Max_Torque_Limit": 300, "Protection_Current": 138, "Over_Current_Protection_Time": 50,
        "Overload_Torque": 25, "Protection_Time": 200, "Protective_Torque": 20},
    8: {"Max_Torque_Limit": 150, "Protection_Current": 77, "Over_Current_Protection_Time": 50,
        "Overload_Torque": 12, "Protection_Time": 200, "Protective_Torque": 5},
}
PAN_DEG = 90.0                  # to each side
SHOULDER_BACK_DEG = 65.0        # 5 before the printed stop


class Stop(Exception):
    """A reason to stop, in words for the user."""


def read(bus, name: str, motor: str) -> int:
    return bus.read(name, motor, normalize=False, num_retry=RETRY)


def write(bus, name: str, motor: str, value: int) -> None:
    bus.write(name, motor, value, normalize=False, num_retry=RETRY)


def limp(bus, motor: str | None = None) -> None:
    try:
        bus.disable_torque(motor, num_retry=RETRY)
    except LOST:
        raise Stop("The servo no longer answers, so it may still be holding. 12 V off now, hands away. "
                   "Then check its lead and the USB cable, and run the same command again.") from None


def current(bus, motor: str) -> int:
    """Without its direction: the servo puts that into bit 15 of register 69."""
    return abs(read(bus, "Present_Current", motor)) & 0x7FFF


def write_limits(bus, motor: str, values: dict[str, int]) -> None:
    """The torque must be off: only then does the servo store them."""
    for name, value in values.items():
        write(bus, name, motor, value)
    write(bus, "Torque_Limit", motor, values["Max_Torque_Limit"])    # the copy in use until the next start
    for name, value in values.items():
        if (found := read(bus, name, motor)) != value:
            raise Stop(f"{motor}: {name} is {found} instead of {value}. Do not use this servo yet.")
    write(bus, "Lock", motor, 1)


def move(bus, motor: str, goal: int, seconds: float = 8.0, sleep=time.sleep) -> int:
    """Go there slowly; returns the highest current seen, in steps."""
    write(bus, "Goal_Position", motor, goal)
    highest = 0
    for _ in range(int(seconds / 0.05)):
        sleep(0.05)
        highest = max(highest, current(bus, motor))
        if abs((here := read(bus, "Present_Position", motor)) - goal) < 30:
            return highest
    low, high = (read(bus, n, motor) for n in ("Min_Position_Limit", "Max_Position_Limit"))
    if low < high and not low <= goal <= high:
        raise Stop(f"The servo has angle limits from an earlier use, {low} to {high}, and they stop it before {goal}. It is not broken. Keep it and tell us.")
    raise Stop(f"The servo stands at {here} and did not reach {goal}. Is its shaft free, and the 12 V steady? Then run the command once more. "
               "If it stops again, tell us before you send the servo back.")


def new_servo(bus, number: int, say=print, sleep=time.sleep) -> None:
    """`bus` knows eight motors, "servo1" to "servo8", and is open without a check."""
    found = [i for i in range(1, 9) if bus.ping(f"servo{i}", num_retry=1) is not None]
    if not found:
        raise Stop("No servo answers. Check: 12 V on, jumpers at B, the 3-wire lead, the port. USB alone does not feed the servo.")
    if len(found) > 1:
        raise Stop(f"Servos {found} answer. Connect only one.")
    motor = f"servo{found[0]}"
    volts, warm = (read(bus, n, motor) for n in ("Present_Voltage", "Present_Temperature"))
    version = ".".join(str(read(bus, n, motor)) for n in ("Firmware_Major_Version", "Firmware_Minor_Version"))
    say(f"found as number {found[0]}, {volts / 10:.1f} V, {warm} degrees C, firmware {version}")
    if not VOLTS[0] <= volts <= VOLTS[1]:
        raise Stop("It should see 11 to 13 V. Check the supply. From the pod's UPS: charge it first.")
    if (highest_volts := read(bus, "Max_Voltage_Limit", motor)) < VOLTS[1] - 5:
        raise Stop(f"This servo allows only {highest_volts / 10:.1f} V. 12 V off now. Is it the 7.4 V type? If its label says 12 V, keep it and tell us.")

    limp(bus, motor)
    try:
        write(bus, "Torque_Limit", motor, TEST_TORQUE)
        if read(bus, "Torque_Limit", motor) != TEST_TORQUE:
            raise Stop("It does not take the torque limit, so it was not moved.")
        write(bus, "Acceleration", motor, 20)
        write(bus, "Goal_Velocity", motor, 400)
        write(bus, "Goal_Position", motor, read(bus, "Present_Position", motor))
        bus.enable_torque(motor, num_retry=RETRY)
        highest = max(move(bus, motor, goal, sleep=sleep) for goal in (MIDDLE, MIDDLE + TEST_SWING, MIDDLE - TEST_SWING, MIDDLE))
    finally:
        limp(bus, motor)
    say(f"moved to both sides and back to the middle, at most {highest * MA_PER_STEP / 1000:.2f} A")

    target = f"servo{number}"
    try:
        bus.setup_motor(target, initial_baudrate=bus.default_baudrate, initial_id=found[0])
        bus.disable_torque(target, num_retry=RETRY)
        write_limits(bus, target, LIMITS[number])
    except LOST:
        raise Stop(f"The connection dropped while the servo got its number. It may now be number {found[0]} or {number}, and its limits are NOT complete: "
                   f"do not build it in, do not write a number on it. 12 V off, check its lead and the USB cable, 12 V on. Then run `new {number}` again: "
                   "it finds the servo under both numbers.") from None
    say(f"PASS. It is number {number} now, with our limits. Write {number} on it, then switch the 12 V off.")


def check_pod(bus, say=print) -> bool:
    """Reads only. The two answer together, so they have different numbers, and after a
    restart the values come from the servo's lasting memory."""
    good = True
    for number, name in POD.items():
        motor = f"servo{number}"
        if bus.ping(motor, num_retry=1) is None:
            raise Stop(f"Number {number} ({name}) does not answer.")
        wrong = {n: found for n, value in LIMITS[number].items() if (found := read(bus, n, motor)) != value}
        if (used := read(bus, "Torque_Limit", motor)) != LIMITS[number]["Max_Torque_Limit"]:
            wrong["Torque_Limit"] = used
        good = good and not wrong
        volts, position = (read(bus, n, motor) for n in ("Present_Voltage", "Present_Position"))
        say(f"{number} {name:5} {volts / 10:.1f} V   {(position - MIDDLE) * 360 / STEPS:+.0f} degrees from its middle   {'ok' if not wrong else f'WRONG: {wrong}'}")
    return good


def middle(calibration) -> float:
    """LeRobot's 0 degrees: the middle of the range recorded at the calibration."""
    return (calibration.range_min + calibration.range_max) / 2


def to_steps(degrees: float) -> float:
    return degrees * (STEPS - 1) / 360


def angle_limits(calibration: dict, back: int) -> dict[str, tuple[int, int]]:
    """Lowest and highest position of each joint. `back` is -1 or 1: the sign of the
    shoulder's angle when the arm leans backwards."""
    out = {m: (c.range_min, c.range_max) for m, c in calibration.items()}
    pan, lift = calibration["shoulder_pan"], calibration["shoulder_lift"]
    out["shoulder_pan"] = (max(pan.range_min, round(middle(pan) - to_steps(PAN_DEG))), min(pan.range_max, round(middle(pan) + to_steps(PAN_DEG))))
    end = round(middle(lift) + back * to_steps(SHOULDER_BACK_DEG))
    out["shoulder_lift"] = (max(end, lift.range_min), lift.range_max) if back < 0 else (lift.range_min, min(end, lift.range_max))
    return out


def shoulder_side(degrees: float) -> int:
    if abs(degrees) < 50:
        raise Stop(f"The shoulder shows {degrees:.0f} degrees. Leaned back it should be about 70, or 100 without the printed stop, "
                   "plus or minus. Calibrate again, without the stop.")
    return -1 if degrees < 0 else 1


def limits(bus, calibration: dict, ask=input, say=print) -> None:
    """The torque goes off first: the arm must lie or be held."""
    ask("The arm goes limp now. Hold it, then press Enter.")
    limp(bus)
    ask("Lean the upper arm all the way back by hand, to its stop. Hold it there and press Enter.")
    back = shoulder_side(bus.read("Present_Position", "shoulder_lift", num_retry=RETRY))
    ends = angle_limits(calibration, back)
    for number, motor in ARM.items():
        low, high = ends[motor]
        write_limits(bus, motor, LIMITS[number] | {"Min_Position_Limit": low, "Max_Position_Limit": high})
    say("Our limits are in all six servos. The torque is still off.")
    check(bus, calibration, say)


def check(bus, calibration: dict, say=print) -> bool:
    good = True
    allowed = [angle_limits(calibration, side) for side in (-1, 1)]
    for number, motor in ARM.items():
        torque = read(bus, "Max_Torque_Limit", motor)
        ends = tuple(read(bus, n, motor) for n in ("Min_Position_Limit", "Max_Position_Limit"))
        ok = torque <= LIMITS[number]["Max_Torque_Limit"] and ends in [a[motor] for a in allowed]
        good = good and ok
        degrees = [round((e - middle(calibration[motor])) * 360 / (STEPS - 1)) for e in ends]
        say(f"{number} {motor:14} torque {torque / 10:.0f} %   {degrees[0]} to {degrees[1]} degrees   {'ok' if ok else 'NOT OURS: run limits'}")
    return good


def joint(bus, calibration: dict, number: int, ask=input, say=print, sleep=time.sleep) -> None:
    """Moves one joint a little; the other five stay limp."""
    if not check(bus, calibration, say):
        raise Stop("Run limits before the arm moves.")
    motor = ARM[number]
    ask(f"Arm lying on the table, nobody's fingers in it, one hand at the switch. Enter moves only {motor}.")
    limp(bus)
    here = read(bus, "Present_Position", motor)
    low, high = (read(bus, n, motor) for n in ("Min_Position_Limit", "Max_Position_Limit"))
    swing = round(to_steps(10))
    if not low + swing <= here <= high - swing:
        raise Stop(f"{motor} is too close to the end of its range. Move it by hand towards the middle.")
    write(bus, "Acceleration", motor, 10)
    write(bus, "Goal_Velocity", motor, 200)
    write(bus, "Goal_Position", motor, here)
    try:
        bus.enable_torque(motor, num_retry=RETRY)
        highest = max(move(bus, motor, goal, sleep=sleep) for goal in (here + swing, here - swing, here))
    finally:
        limp(bus, motor)
    say(f"{motor} moved, at most {highest * MA_PER_STEP / 1000:.2f} A, and is limp again.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("new", "pod", "angles", "limits", "check", "joint"))
    parser.add_argument("number", nargs="?", type=int, choices=range(1, 9), help="for new and joint: 1 to 6 arm, 7 tilt, 8 pan")
    parser.add_argument("--port", required=True, help="lerobot-find-port shows it")
    parser.add_argument("--id", default="sparky", help="the --robot.id used for lerobot-calibrate")
    args = parser.parse_args()
    if (args.command in ("new", "joint")) != (args.number is not None):
        parser.error("`new` and `joint` need a number, the others take none")
    if args.command == "joint" and args.number not in ARM:
        parser.error("joint moves the arm: 1 to 6")

    if args.command in ("new", "pod"):
        from lerobot.motors import Motor, MotorNormMode
        from lerobot.motors.feetech import FeetechMotorsBus

        bus = FeetechMotorsBus(args.port, {f"servo{i}": Motor(i, "sts3215", MotorNormMode.DEGREES) for i in range(1, 9)})
        bus.connect(handshake=False)
        try:
            if args.command == "new":
                new_servo(bus, args.number)
            elif not check_pod(bus):
                raise Stop("Set that servo up again, alone, with `new`.")
        finally:
            bus.disconnect(disable_torque=False)
        return

    from lerobot.robots.so_follower import SO101Follower, SO101FollowerConfig

    # Only its bus is used. Its connect() would switch the torque on.
    arm = SO101Follower(SO101FollowerConfig(port=args.port, id=args.id))
    if not arm.calibration:
        raise Stop(f"No calibration at {arm.calibration_fpath}. Run lerobot-calibrate with --robot.id={args.id} first.")
    arm.bus.connect()
    try:
        if args.command == "limits":
            limits(arm.bus, arm.calibration)
        elif args.command == "joint":
            joint(arm.bus, arm.calibration, args.number)
        elif args.command == "check":
            if not check(arm.bus, arm.calibration):
                raise Stop("Run limits before the arm moves.")
        else:
            while True:
                print("  ".join(f"{m} {v:6.1f}" for m, v in arm.bus.sync_read("Present_Position", num_retry=RETRY).items()), end="\r")
                time.sleep(0.2)
    finally:
        arm.bus.disconnect(disable_torque=False)


if __name__ == "__main__":
    try:
        main()
    except Stop as reason:
        raise SystemExit(f"STOP: {reason}") from None
    except LOST as reason:
        raise SystemExit(f"STOP: The connection failed. 12 V off, check the port, the leads and the USB cable, then run the same command again.\n({reason})") from None
    except KeyboardInterrupt:
        print()
