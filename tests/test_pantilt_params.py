import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import robot.params as P


class SO101DisplayPanTiltTests(unittest.TestCase):
    def test_check_has_no_failures(self):
        for line in P.check():
            self.assertNotIn("FAIL", line, line)

    def test_depth_camera_is_on_top_of_display(self):
        self.assertGreater(P.DEPTH_CAM_CENTRE_Z, P.DISPLAY_TOP_Z)
        self.assertEqual(
            P.DEPTH_CAM_CENTRE_Z,
            P.DISPLAY_TOP_Z + P.DEPTH_CAM_MOUNT_H + P.DEPTH_CAM_BODY_H / 2.0,
        )

    def test_pan_tilt_sweep_clears_pod_and_arm_zones(self):
        # Display is decoupled on its mast behind/above the deck-mounted arm:
        # over the full pan x tilt range every swept corner stays above the
        # pod lid, clear of the arm turret box and the arm base box.
        pod_x0 = P.POD_BASE_CENTRE_X - P.POD_BASE_L / 2.0
        pod_x1 = P.POD_BASE_CENTRE_X + P.POD_BASE_L / 2.0
        pan = -P.DISPLAY_PAN_MECH_DEG
        while pan <= P.DISPLAY_PAN_MECH_DEG:
            tilt = P.DISPLAY_TILT_MECH_DOWN_DEG
            while tilt <= P.DISPLAY_TILT_MECH_UP_DEG:
                for name, (dx, dy, dz) in P.DISPLAY_SWEEP_CORNERS_3D.items():
                    wx, wy, wz = P.display_sweep_point(dx, dy, dz, pan, tilt)
                    if pod_x0 - 5.0 <= wx <= pod_x1 + 5.0 and abs(wy) <= P.POD_BASE_W / 2.0 + 5.0:
                        self.assertGreater(wz, P.POD_BASE_TOP_Z + 10.0, (pan, tilt, name))
                    self.assertFalse(
                        60.0 <= wx <= 120.0 and abs(wy) <= 30.0 and wz < 275.0,
                        (pan, tilt, name, wx, wy, wz))
                    self.assertFalse(
                        40.0 <= wx <= 150.0 and abs(wy) <= 55.0 and wz < 205.0,
                        (pan, tilt, name, wx, wy, wz))
                tilt += 5.0
            pan += 5.0

    def test_tilt_torque_within_12v_sts3215_c018_margin(self):
        # The camera height counts: looking down is worse than level.
        torque = P.display_tilt_torque_worst_kgcm()
        self.assertGreater(torque, P.display_tilt_torque_kgcm(0.0))
        self.assertLess(torque, P.STS3215_RATED_KGCM / 2.0)

    def test_tilting_mass_uses_every_part(self):
        self.assertGreaterEqual(
            P.DISPLAY_TILTING_MASS_G,
            P.DISPLAY_MASS_G + P.DEPTH_CAM_MASS_G)

    def test_pan_stop_is_just_past_the_range(self):
        self.assertGreater(P.PAN_STOP_DEG, P.DISPLAY_PAN_MECH_DEG)
        self.assertLess(P.PAN_STOP_DEG, P.DISPLAY_PAN_MECH_DEG + 5.0)

    def test_pan_bearing_shoulders_follow_the_bearing_maker(self):
        bore, od, _width = P.PAN_BEARING
        self.assertEqual(P.PAN_BEARING_SHOULDER_D, bore + 2.0)
        self.assertLessEqual(P.PAN_BEARING_RIB_D, od - 2.0)
        self.assertGreater(P.PAN_CAVITY_D, od + P.PAN_BEARING_SEAT_CLEAR)

    def test_the_display_has_two_servos_and_the_arm_six_of_its_own(self):
        self.assertEqual(P.PART_BY_ID["sts3215_servo"]["qty"], "2")
        self.assertEqual(P.PART_BY_ID["arm_servo"]["qty"], "6")
        for pid in ("so101_base", "so101_rotation_pitch", "so101_upper_arm",
                    "so101_lower_arm", "so101_wrist", "so101_gripper"):
            self.assertEqual(P.PART_BY_ID[pid]["process"], "official")

    def test_official_parts_are_never_in_our_print_tables(self):
        ours = {**P.POD_PRINT, **P.ROVER_PRINT, **P.ARM_PRINT}
        for pid, part in P.PART_BY_ID.items():
            if part["process"] == "official":
                self.assertNotIn(pid, ours)
                self.assertEqual(part["material"], "PETG")


if __name__ == "__main__":
    unittest.main()
