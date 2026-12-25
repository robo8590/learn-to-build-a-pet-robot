import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import params as P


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
        torque = P.DISPLAY_TILTING_MASS_G * P.DISPLAY_TILTING_CG_DX / 10000.0
        self.assertLess(torque, P.STS3215_STALL_KGCM_12V / 4.0)

    def test_eight_12v_sts3215_servos_incl_display_pan_tilt(self):
        self.assertEqual(P.PART_BY_ID["sts3215_servo"]["qty"], "8")
        for pid in ("so101_base", "so101_rotation_pitch", "so101_upper_arm",
                    "so101_lower_arm", "so101_wrist", "so101_gripper"):
            self.assertEqual(P.PART_BY_ID[pid]["process"], "print")


if __name__ == "__main__":
    unittest.main()
