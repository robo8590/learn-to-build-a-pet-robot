import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import geometry as G
import params as P


class DisplayCaseTests(unittest.TestCase):
    def test_check_has_no_failures(self):
        for line in P.check():
            self.assertNotIn("FAIL", line, line)

    def test_panel_fits_inside_case(self):
        self.assertLess(P.DISPLAY_PANEL_W, P.CASE_W)
        self.assertLess(P.DISPLAY_PANEL_H, P.CASE_H)
        self.assertAlmostEqual(P.DISPLAY_FRONT_X, P.CASE_FRONT_X)

    def test_case_is_slim(self):
        # Slimmed from 62 mm once the audio HAT left the stack.
        self.assertEqual(P.CASE_FRONT_X - P.CASE_BACK_X, 48.0)
        self.assertLessEqual(P.PANTILT_FLANGE_L, P.CASE_FRONT_X - P.CASE_BACK_X)

    def test_pi_stack_fits_behind_panel(self):
        avail = P.DISPLAY_BACK_X - (P.CASE_BACK_X + P.CASE_WALL_T)
        self.assertGreaterEqual(avail, P.CASE_STACK_NEED)
        # No audio HAT in the stack any more: cooler reserve only.
        self.assertLessEqual(P.CASE_STACK_NEED, 36.0)

    def test_ups_and_pi_zones_do_not_overlap(self):
        ups_top = P.CASE_UPS_CENTRE_Z + 30.0
        pi_bottom = P.CASE_PI_CENTRE_Z - 28.0
        self.assertLessEqual(ups_top, pi_bottom)

    def test_carrier_replaces_riser(self):
        self.assertEqual(P.PART_BY_ID["carrier_plate"]["process"], "print")
        self.assertNotIn("pi5_riser", P.PART_BY_ID)
        # Everything electronic rides the carrier now.
        for pid in ("pca9685", "mic_inmp441", "speaker_driver"):
            self.assertEqual(P.PART_BY_ID[pid]["process"], "bought")
        self.assertEqual(P.PART_BY_ID["speaker_pod"]["qty"], "2")

    def test_registry_covers_case(self):
        self.assertEqual(P.PART_BY_ID["display_case"]["process"], "print")
        self.assertEqual(P.PART_BY_ID["display_case_back"]["qty"], "1")
        self.assertEqual(P.PART_BY_ID["head_ups"]["process"], "bought")
        for pid in ("display_frame", "head_tray", "head_socket",
                    "head_ups_pack", "stand_plate", "head_rail",
                    "speaker_baffle"):
            self.assertNotIn(pid, P.PART_BY_ID)

    def test_upper_deck_no_longer_carries_pi_or_camera(self):
        upper = G.upper_plate()
        notes = {h.note for h in upper.holes} | {s.note for s in upper.slots}
        self.assertNotIn("Pi riser", notes)
        self.assertNotIn("camera mast", notes)
        self.assertNotIn("pan-tilt servo window", notes)

    def test_no_stand_plate_geometry(self):
        self.assertFalse(hasattr(G, "stand_plate"))


if __name__ == "__main__":
    unittest.main()
