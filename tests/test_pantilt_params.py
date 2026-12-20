import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import params as P


class PanTiltParamsTests(unittest.TestCase):
    def test_check_has_no_failures(self):
        for line in P.check():
            self.assertNotIn("FAIL", line, line)

    def test_camera_is_on_case_top(self):
        self.assertGreater(P.PANTILT_TILT_AXIS_Z, P.CASE_TOP_Z)
        self.assertEqual(
            P.PANTILT_TILT_AXIS_Z - P.PANTILT_YOKE_PLATE_TOP_Z, 17.0)

    def test_down_tilt_clears_case_top(self):
        down = P.PANTILT_TILT_MECH_DOWN_DEG
        lowest = min(
            P.PANTILT_TILT_AXIS_Z + P._rot_xz(dx, dz, down)[1]
            for dx, dz in P.PANTILT_SWEEP_CORNERS.values())
        self.assertGreater(lowest, P.CASE_TOP_Z + 1.5)

    def test_tilt_torque_is_a_fraction_of_stall(self):
        torque = P.PANTILT_TILTING_MASS_G * P.PANTILT_TILTING_CG_DX / 10000.0
        self.assertLess(torque, P.MG90S_STALL_KGCM_6V / 4.0)

    def test_flange_fits_slim_case_top(self):
        self.assertLessEqual(
            P.PANTILT_FLANGE_L, P.CASE_FRONT_X - P.CASE_BACK_X)
        self.assertAlmostEqual(
            P.PANTILT_PAN_AXIS_X,
            (P.CASE_FRONT_X + P.CASE_BACK_X) / 2.0)

    def test_registry_covers_the_assembly(self):
        self.assertEqual(P.PART_BY_ID["pantilt_pedestal"]["process"], "print")
        for pid in ("camera_3", "mg90s_servo"):
            self.assertEqual(P.PART_BY_ID[pid]["process"], "bought")


if __name__ == "__main__":
    unittest.main()
