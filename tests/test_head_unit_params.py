import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import geometry as G
import params as P


class DovetailMountTests(unittest.TestCase):
    def test_check_has_no_failures(self):
        for line in P.check():
            self.assertNotIn("FAIL", line, line)

    def test_fin_fits_groove_with_clearance(self):
        self.assertGreaterEqual(
            (P.MOUNT_GROOVE_W - P.MOUNT_FIN_W) / 2.0, 0.15)

    def test_case_bottom_sits_on_mount_stack(self):
        self.assertEqual(
            P.UPPER_TOP_Z + P.MOUNT_RECEIVER_H + P.MOUNT_SHOE_T,
            P.CASE_BOTTOM_Z)
        self.assertGreater(P.CASE_TOP_Z, P.LIDAR_Z)  # case crosses plane

    def test_receiver_bolts_to_deck_grid(self):
        # The receiver flange reaches the X=60/100 grid lines -- its
        # deck bolts land on existing upper-deck grid holes, no new
        # holes in the plate. The thumb knob goes through the shoe
        # into a nut block under the receiver, not into the deck.
        grid = {(x, y) for x in P.UPPER_GRID_X for y in P.UPPER_GRID_Y}
        for pos in ((60.0, 40.0), (60.0, -40.0), (100.0, 40.0), (100.0, -40.0)):
            self.assertIn(pos, grid)
        self.assertGreaterEqual(P.MOUNT_FLANGE_X0, 60.0)
        self.assertLessEqual(P.MOUNT_FLANGE_X0, 60.0)

    def test_registry_covers_mount(self):
        self.assertEqual(P.PART_BY_ID["head_mount_shoe"]["process"], "print")
        self.assertEqual(P.PART_BY_ID["head_mount_receiver"]["process"], "print")
        self.assertEqual(P.PART_BY_ID["carrier_plate"]["process"], "print")
        for pid in ("stand_plate", "head_rail", "pi5_riser"):
            self.assertNotIn(pid, P.PART_BY_ID)

    def test_plates_are_base_and_upper_only(self):
        self.assertEqual([p.name for p in G.plates()], ["base", "upper"])


if __name__ == "__main__":
    unittest.main()
