import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import geometry as G
import params as P


class TrackDockTests(unittest.TestCase):
    def test_check_has_no_failures(self):
        for line in P.check():
            self.assertNotIn("FAIL", line, line)

    def test_fin_fits_groove_with_clearance(self):
        self.assertGreaterEqual(
            P.TRACK_GROOVE_HALF - P.TRACK_FIN_HALF, 0.15)

    def test_thumb_screw_holes_exist_in_deck(self):
        deck = {(h.x, h.y) for h in G.upper_plate().holes}
        for pos in P.TRACK_THUMB_POS:
            self.assertIn(pos, deck, pos)

    def test_rail_bolt_line_exists_in_deck(self):
        deck = {(h.x, h.y) for h in G.upper_plate().holes}
        for bx in (-20.0, 20.0, 60.0, 100.0):
            for by in (P.TRACK_RAIL_Y, -P.TRACK_RAIL_Y):
                self.assertIn((bx, by), deck, (bx, by))

    def test_stand_stack_sits_on_case_bottom(self):
        self.assertEqual(P.STAND_PLATE_TOP_Z, P.CASE_BOTTOM_Z)
        self.assertGreater(P.CASE_TOP_Z, P.LIDAR_Z)  # case crosses plane

    def test_registry_covers_track(self):
        self.assertEqual(P.PART_BY_ID["head_rail"]["process"], "print")
        self.assertEqual(P.PART_BY_ID["head_rail"]["qty"], "2")
        self.assertEqual(P.PART_BY_ID["head_dock"]["qty"], "1 set")


if __name__ == "__main__":
    unittest.main()
