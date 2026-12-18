import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import geometry as G
import params as P


class PanTiltParamsTests(unittest.TestCase):
    def test_check_has_no_failures(self):
        for line in P.check():
            self.assertNotIn("FAIL", line, line)

    def test_head_stays_below_lidar_plane(self):
        self.assertLess(P.pantilt_swept_top_z(), P.LIDAR_Z - 3.0)

    def test_tilt_torque_is_a_fraction_of_stall(self):
        torque = P.PANTILT_TILTING_MASS_G * P.PANTILT_TILTING_CG_DX / 10000.0
        self.assertLess(torque, P.MG90S_STALL_KGCM_6V / 4.0)

    def test_registry_covers_the_assembly(self):
        for pid in ("pantilt_pedestal", "pantilt_yoke", "pantilt_tilt_arm"):
            self.assertEqual(P.PART_BY_ID[pid]["process"], "print")
        for pid in ("camera_3", "mg90s_servo"):
            self.assertEqual(P.PART_BY_ID[pid]["process"], "bought")

    def test_upper_plate_has_window_and_mast_holes(self):
        upper = G.upper_plate()
        windows = [s for s in upper.slots if s.note == "pan-tilt servo window"]
        self.assertEqual(len(windows), 1)
        self.assertEqual(windows[0].length, P.PANTILT_WINDOW_L)
        masts = [h for h in upper.holes if h.note == "camera mast"]
        self.assertEqual(len(masts), 4)


if __name__ == "__main__":
    unittest.main()
