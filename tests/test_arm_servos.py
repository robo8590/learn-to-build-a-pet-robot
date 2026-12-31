"""scripts/arm_servos.py against a simulated bus: no servo and no LeRobot needed. And the wiring table."""

import copy
import csv
import json
import unittest
from types import SimpleNamespace as Cal

from scripts import arm_servos as A, wiring_csv


class Bus:
    default_baudrate = 1_000_000
    allowed = A.TEST_TORQUE

    def __init__(self, servos, stuck=False, hiccup=False):
        self.regs = {m: {"Present_Voltage": 121, "Present_Temperature": 25, "Present_Current": 20, "Firmware_Major_Version": 3,
                         "Firmware_Minor_Version": 10, "Present_Position": 700, "Torque_Limit": 1000, "Max_Torque_Limit": 1000,
                         "Max_Voltage_Limit": 140, "Min_Position_Limit": 0, "Max_Position_Limit": 4095} for m in servos}
        self.on, self.stuck, self.log = set(), stuck, []
        self.hiccup = hiccup                 # every command loses its first packet
        self.cut_at = None                   # (register or "setup", motor): the lead comes off there
        self.cut = False

    def line(self, what, motor, num_retry):
        if self.cut_at == (what, motor):
            self.cut = True
        if self.cut or (self.hiccup and num_retry < 1):
            raise ConnectionError("no answer")

    def ping(self, motor, num_retry=0):
        return 777 if motor in self.regs and not self.cut else None

    def read(self, name, motor, *, normalize=True, num_retry=0):
        self.line(name, motor, num_retry)
        value = self.regs[motor][name]
        return (value - 2047) * 360 / 4095 if normalize and name == "Present_Position" else value

    def write(self, name, motor, value, *, normalize=True, num_retry=0):
        self.line(name, motor, num_retry)
        self.log.append((name, motor, value))
        self.regs[motor][name] = value
        if name == "Goal_Position" and motor in self.on and not self.stuck:
            assert self.regs[motor]["Torque_Limit"] <= self.allowed, "moved without the low torque limit"
            low, high = (self.regs[motor][n] for n in ("Min_Position_Limit", "Max_Position_Limit"))
            self.regs[motor]["Present_Position"] = min(max(value, low), high)

    def enable_torque(self, motor=None, num_retry=0):
        self.line("on", motor, num_retry)
        assert self.regs[motor]["Goal_Position"] == self.regs[motor]["Present_Position"], "would jump"
        self.on.add(motor)

    def disable_torque(self, motor=None, num_retry=0):
        self.line("off", motor, num_retry)
        self.on -= {motor} if motor else set(self.regs)

    def setup_motor(self, motor, initial_baudrate, initial_id):
        old = f"servo{initial_id}"
        if self.cut_at == ("setup", old):
            self.cut = True
            raise ConnectionError("no answer")
        self.regs[motor] = self.regs.pop(old)
        if self.cut_at == ("setup", motor):              # the number is in, its answer is lost
            self.cut = True
            raise RuntimeError("does not answer")

    def plug_in_again(self):
        self.cut_at, self.cut, self.on = None, False, set()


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
        with self.assertRaisesRegex(A.Stop, "tell us before you send"):
            A.new_servo(bus, 3, quiet, quiet)
        self.assertEqual((list(bus.regs), bus.on), (["servo1"], set()))

    def test_old_angle_limits_are_not_called_a_broken_servo(self):
        bus = Bus(["servo1"])
        bus.regs["servo1"] |= {"Min_Position_Limit": 1764, "Max_Position_Limit": 2503}
        with self.assertRaisesRegex(A.Stop, "1764 to 2503.*not broken"):
            A.new_servo(bus, 7, quiet, quiet)
        self.assertEqual((list(bus.regs), bus.on), (["servo1"], set()))

    def test_the_current_is_shown_without_its_direction(self):
        for raw in (100, 0x8000 + 100, -100):
            bus, said = Bus(["servo1"]), []
            bus.regs["servo1"]["Present_Current"] = raw
            A.new_servo(bus, 8, said.append, quiet)
            self.assertTrue(any("at most 0.65 A" in line for line in said), said)

    def test_single_lost_packets_do_not_matter(self):
        bus = Bus(["servo1"], hiccup=True)
        A.new_servo(bus, 8, quiet, quiet)
        self.assertEqual({k: bus.regs["servo8"][k] for k in A.LIMITS[8]}, A.LIMITS[8])
        self.assertEqual(bus.on, set())

    def test_a_lead_that_comes_off_while_the_number_is_set(self):
        for where in (("setup", "servo1"), ("setup", "servo8"), ("off", "servo8"), ("Max_Torque_Limit", "servo8"),
                      ("Protection_Time", "servo8"), ("Lock", "servo8")):
            with self.subTest(where):
                bus, said = Bus(["servo1"]), []
                bus.cut_at = where
                with self.assertRaisesRegex(A.Stop, r"may now be number 1 or 8.*limits are NOT complete.*run `new 8` again"):
                    A.new_servo(bus, 8, said.append, quiet)
                self.assertFalse(any("PASS" in line for line in said))
                bus.plug_in_again()
                A.new_servo(bus, 8, quiet, quiet)
                self.assertEqual(list(bus.regs), ["servo8"])
                self.assertEqual({k: bus.regs["servo8"][k] for k in A.LIMITS[8]}, A.LIMITS[8])

    def test_a_lead_that_comes_off_while_it_moves_says_so(self):
        bus = Bus(["servo1"])
        bus.cut_at = ("Present_Current", "servo1")
        with self.assertRaisesRegex(A.Stop, "may still be holding. 12 V off now"):
            A.new_servo(bus, 8, quiet, quiet)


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

    def test_every_arm_command_survives_single_lost_packets(self):
        bus = Bus(A.ARM.values(), hiccup=True)
        bus.allowed = 500
        bus.regs["shoulder_lift"]["Present_Position"] = 1250
        A.limits(bus, self.calibration, quiet, quiet)
        bus.regs["gripper"]["Present_Position"] = 2000
        A.joint(bus, self.calibration, 6, quiet, quiet, quiet)
        self.assertEqual(bus.on, set())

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


class Wiring(unittest.TestCase):
    """scripts/wiring_csv.py, whose checks must also run under python -O."""

    def test_the_tables_have_no_problems_and_each_kind_is_found(self):
        good = wiring_csv.load()
        self.assertEqual(wiring_csv.problems(good), [])
        for change, words in ((lambda d: d["connections"][1].update(id=d["connections"][0]["id"]), "share this id"),
                              (lambda d: d["connections"][0].update(status="perhaps"), "unknown status"),
                              (lambda d: d["connections"][0].update(area="cellar"), "area cellar in the table of"),
                              (lambda d: d["connections"][0].update(sources=["nobody"]), "unknown source"),
                              (lambda d: d["conflicts"].append({"id": "C99", "rows": ["X99"]}), "unknown connection")):
            for part in wiring_csv.PARTS:
                bad = copy.deepcopy(good)
                change(bad[part])
                self.assertIn(words, " ".join(wiring_csv.problems(bad)))

    def test_an_id_counts_once_in_all_tables_together(self):
        bad = wiring_csv.load()
        bad["rover"]["connections"][0]["id"] = bad["pod"]["connections"][0]["id"]
        self.assertIn("share this id", " ".join(wiring_csv.problems(bad)))

    def test_each_csv_belongs_to_its_json(self):
        for part, data in wiring_csv.load().items():
            with (wiring_csv.PARTS[part] / "wiring.csv").open(newline="", encoding="utf-8") as fh:
                table = list(csv.DictReader(fh))
            self.assertEqual([r["id"] for r in table], [r["id"] for r in data["connections"]])
            for flat, row in zip(table, data["connections"]):
                self.assertEqual(flat, {k: "; ".join(v) if k == "sources" else v or "" for k, v in row.items()})


if __name__ == "__main__":
    unittest.main()
