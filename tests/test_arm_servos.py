"""scripts/arm_servos.py against a simulated bus: no servo and no LeRobot needed."""

import unittest
from types import SimpleNamespace as Cal

from scripts import arm_servos as A


class Bus:
    default_baudrate = 1_000_000
    allowed = A.TEST_TORQUE

    def __init__(self, servos, stuck=False):
        self.regs = {m: {"Present_Voltage": 121, "Present_Temperature": 25, "Present_Current": 20, "Firmware_Major_Version": 3,
                         "Firmware_Minor_Version": 10, "Present_Position": 700, "Torque_Limit": 1000, "Max_Torque_Limit": 1000,
                         "Max_Voltage_Limit": 140} for m in servos}
        self.on, self.stuck, self.log = set(), stuck, []

    def ping(self, motor, num_retry=0):
        return 777 if motor in self.regs else None

    def read(self, name, motor, *, normalize=True):
        value = self.regs[motor][name]
        return (value - 2047) * 360 / 4095 if normalize and name == "Present_Position" else value

    def write(self, name, motor, value, *, normalize=True):
        self.log.append((name, motor, value))
        self.regs[motor][name] = value
        if name == "Goal_Position" and motor in self.on and not self.stuck:
            assert self.regs[motor]["Torque_Limit"] <= self.allowed, "moved without the low torque limit"
            self.regs[motor]["Present_Position"] = value

    def enable_torque(self, motor=None):
        assert self.regs[motor]["Goal_Position"] == self.regs[motor]["Present_Position"], "would jump"
        self.on.add(motor)

    def disable_torque(self, motor=None):
        self.on -= {motor} if motor else set(self.regs)

    def setup_motor(self, motor, initial_baudrate, initial_id):
        self.regs[motor] = self.regs.pop(f"servo{initial_id}")


def quiet(*_):
    pass


class NewServo(unittest.TestCase):
    def test_gets_its_number_and_limits_and_ends_limp_in_the_middle(self):
        for number in A.LIMITS:
            bus = Bus(["servo1"])
            A.new_servo(bus, number, quiet, quiet)
            regs = bus.regs[f"servo{number}"]
            self.assertEqual(list(bus.regs), [f"servo{number}"])
            self.assertEqual({k: regs[k] for k in A.LIMITS[number]}, A.LIMITS[number])
            self.assertEqual((regs["Present_Position"], regs["Lock"], bus.on), (A.MIDDLE, 1, set()))

    def test_refuses_none_two_and_a_wrong_voltage(self):
        low = Bus(["servo1"])
        low.regs["servo1"]["Present_Voltage"] = 50
        small = Bus(["servo1"])
        small.regs["servo1"]["Max_Voltage_Limit"] = 80                # a 7.4 V servo
        for bus in (Bus([]), Bus(["servo1", "servo4"]), low, small):
            with self.assertRaises(A.Stop):
                A.new_servo(bus, 3, quiet, quiet)
            self.assertEqual(bus.log, [])

    def test_a_stuck_servo_ends_limp_and_keeps_its_number(self):
        bus = Bus(["servo1"], stuck=True)
        with self.assertRaises(A.Stop):
            A.new_servo(bus, 3, quiet, quiet)
        self.assertEqual((list(bus.regs), bus.on), (["servo1"], set()))


class PodServos(unittest.TestCase):
    def test_both_are_checked_together_and_a_lost_limit_shows(self):
        bus = Bus([])
        for number in A.POD:
            one = Bus(["servo1"])
            A.new_servo(one, number, quiet, quiet)
            bus.regs |= one.regs
        self.assertTrue(A.check_pod(bus, quiet))
        bus.regs["servo7"]["Torque_Limit"] = 1000
        self.assertFalse(A.check_pod(bus, quiet))
        del bus.regs["servo8"]
        with self.assertRaises(A.Stop):
            A.check_pod(bus, quiet)


class ArmLimits(unittest.TestCase):
    calibration = {m: Cal(range_min=900, range_max=3194) for m in A.ARM.values()}

    def test_shoulder_and_pan_ends(self):
        ends = A.angle_limits(self.calibration, -1)
        self.assertEqual(ends["elbow_flex"], (900, 3194))
        self.assertEqual(ends["shoulder_pan"], (1023, 3071))
        self.assertEqual(ends["shoulder_lift"], (1308, 3194))
        self.assertEqual(A.angle_limits(self.calibration, 1)["shoulder_lift"], (900, 2786))

    def test_written_limits_pass_the_check_and_lerobots_do_not(self):
        bus = Bus(A.ARM.values())
        bus.regs["shoulder_lift"]["Present_Position"] = 1250          # leaned back: -70 degrees
        A.limits(bus, self.calibration, quiet, quiet)
        self.assertTrue(A.check(bus, self.calibration, quiet))
        self.assertEqual(bus.on, set())
        bus.regs["gripper"]["Max_Torque_Limit"] = 500                 # what LeRobot writes at every connect
        self.assertFalse(A.check(bus, self.calibration, quiet))

    def test_a_shoulder_that_is_not_leaned_back_stops_it(self):
        bus = Bus(A.ARM.values())
        bus.regs["shoulder_lift"]["Present_Position"] = 2047
        with self.assertRaises(A.Stop):
            A.limits(bus, self.calibration, quiet, quiet)
        self.assertEqual(bus.log, [])

    def test_one_joint_moves_only_with_our_limits_in_and_ends_limp(self):
        bus = Bus(A.ARM.values())
        bus.allowed = 500
        bus.regs["shoulder_lift"]["Present_Position"] = 1250
        for m in A.ARM.values():
            bus.regs[m] |= {"Min_Position_Limit": 900, "Max_Position_Limit": 3194}
        with self.assertRaises(A.Stop):
            A.joint(bus, self.calibration, 3, quiet, quiet, quiet)
        A.limits(bus, self.calibration, quiet, quiet)
        with self.assertRaises(A.Stop):                                # at 700, outside its range
            A.joint(bus, self.calibration, 3, quiet, quiet, quiet)
        bus.regs["elbow_flex"]["Present_Position"] = 2000
        bus.log.clear()
        A.joint(bus, self.calibration, 3, quiet, quiet, quiet)
        self.assertEqual(({m for _, m, _ in bus.log}, bus.on), ({"elbow_flex"}, set()))
        self.assertEqual(bus.regs["elbow_flex"]["Present_Position"], 2000)


if __name__ == "__main__":
    unittest.main()
