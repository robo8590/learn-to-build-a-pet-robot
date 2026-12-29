import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import geometry as G
import params as P


class PodBaseTests(unittest.TestCase):
    def test_check_has_no_failures(self):
        for line in P.check():
            self.assertNotIn("FAIL", line, line)

    def test_pod_base_internals_fit_and_do_not_overlap(self):
        cav_x = P.POD_BASE_L / 2.0 - P.POD_SHELL_T
        cav_y = P.POD_BASE_W / 2.0 - P.POD_SHELL_T
        cav_z0 = P.POD_SHELL_T
        cav_z1 = P.POD_BASE_H - P.POD_LID_T
        boxes = P.pod_internal_boxes()
        self.assertEqual(
            set(boxes),
            {"pod_ups", "pi5_board", "servo_bus_adapter",
             "speaker_driver", "pod_buck", "mic_array", "voice_board", "pod_usb_hub"},
        )
        for name, (x0, x1, y0, y1, z0, z1) in boxes.items():
            self.assertGreaterEqual(x0, -cav_x, name)
            self.assertLessEqual(x1, cav_x, name)
            self.assertGreaterEqual(y0, -cav_y, name)
            self.assertLessEqual(y1, cav_y, name)
            self.assertGreaterEqual(z0, cav_z0, name)
            self.assertLessEqual(z1, cav_z1, name)
        names = list(boxes)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                ax0, ax1, ay0, ay1, az0, az1 = boxes[names[i]]
                bx0, bx1, by0, by1, bz0, bz1 = boxes[names[j]]
                overlap = (
                    ax0 < bx1 and ax1 > bx0
                    and ay0 < by1 and ay1 > by0
                    and az0 < bz1 and az1 > bz0
                )
                self.assertFalse(overlap, f"{names[i]} overlaps {names[j]}")

    def test_pod_base_bolts_fit_the_upper_plate(self):
        # On the plate, really drilled, and at least 3 of metal to every other hole.
        upper = G.upper_plate()
        self.assertEqual(len(P.POD_BASE_BOLTS), 4)
        for x, y in P.POD_BASE_BOLTS:
            self.assertLessEqual(abs(x), upper.length / 2.0 - 8.0)
            self.assertLessEqual(abs(y), upper.width / 2.0 - 8.0)
            self.assertIn((x, y, P.M4_CLEAR_D), [(h.x, h.y, h.d) for h in upper.holes])
            for h in upper.holes:
                if (h.x, h.y) == (x, y):
                    continue
                metal = math.hypot(h.x - x, h.y - y) - (h.d + P.M4_CLEAR_D) / 2.0
                self.assertGreaterEqual(metal, 3.0, (x, y, h.x, h.y))

    def test_arm_bolts_fit_the_upper_plate(self):
        upper = G.upper_plate()
        self.assertEqual(len(P.ARM_DOCK_BOLTS), 4)
        spots = [(h.x, h.y, h.d) for h in upper.holes]
        for x, y in P.ARM_DOCK_BOLTS:
            self.assertIn((x, y, P.M4_CLEAR_D), spots)
            for hx, hy, d in spots:
                if (hx, hy) != (x, y):
                    self.assertGreaterEqual(math.hypot(hx - x, hy - y) - (d + P.M4_CLEAR_D) / 2.0, 3.0, (x, y, hx, hy))

    def test_cable_slot_and_run(self):
        # The cables hang straight below the lid, so nothing may stand under the slot.
        boxes = P.pod_internal_boxes()
        x0, x1, y0, y1, _z0, _z1 = P.pod_keepouts()["cable drop"]
        self.assertAlmostEqual(x0 + P.POD_BASE_CENTRE_X, P.DISPLAY_MAST_X + P.DOCK_CABLE_SLOT_DX - P.DOCK_CABLE_SLOT[0] / 2.0)
        for key in ("cable drop", "cables to the lid slot"):
            kx0, kx1, ky0, ky1, kz0, kz1 = P.pod_keepouts()[key]
            for name, (bx0, bx1, by0, by1, bz0, bz1) in boxes.items():
                self.assertFalse(bx0 < kx1 and bx1 > kx0 and by0 < ky1 and by1 > ky0 and bz0 < kz1 and bz1 > kz0, (key, name))
        self.assertGreaterEqual(P.POD_BASE_H - P.POD_CABLE_STRAIGHT - P.POD_CABLE_RUN_Z, P.CABLE_BEND_R)

    def test_pod_posts_clear_the_cable_slot(self):
        x0, x1, y0, y1, _z0, _z1 = P.pod_keepouts()["cable drop"]
        r = P.POD_POST_D / 2.0
        for x, y, _side in P.POD_POSTS:
            self.assertFalse(x - r < x1 and x + r > x0 and y - r < y1 and y + r > y0, (x, y))

    def test_lidar_removed_camera_only(self):
        self.assertFalse(hasattr(P, "LIDAR_MAST_POS"))
        self.assertFalse(hasattr(P, "display_wedge_half_deg"))

    def test_every_rover_holder_has_its_holes(self):
        base = G.base_plate()
        spots = {(h.x, h.y) for h in base.holes}
        self.assertEqual(len(P.ROVER_HOLES), len({h[:2] for h in P.ROVER_HOLES}))
        for x, y, what in P.ROVER_HOLES:
            self.assertIn((x, y), spots, what)
        # The charging plug sits in the printed bracket, not in the plate.
        self.assertFalse([h for h in base.holes if h.d == 12.0])
        self.assertFalse([line for line in P.check() if "FAIL" in line])

    def test_tower_seat_and_arm_base_fit(self):
        # The tower may not cover the lid cable slot, and must cover every bolt and pin.
        slot_front = P.DOCK_CABLE_SLOT_DX + P.DOCK_CABLE_SLOT[0] / 2.0
        half = P.PAN_FLANGE / 2.0
        self.assertGreater(-half, slot_front)
        for dx, dy in P.DOCK_BOLT_POS + P.DOCK_DOWEL_POS:
            self.assertLessEqual(max(abs(dx), abs(dy)) + 3.0, half)
        # Two pin sizes: the tower cannot go on backwards.
        self.assertNotEqual(*P.DOCK_DOWEL_D)
        pod_x0 = P.POD_BASE_CENTRE_X - P.POD_BASE_L / 2.0
        pod_x1 = P.POD_BASE_CENTRE_X + P.POD_BASE_L / 2.0
        pod_y = P.POD_BASE_W / 2.0
        # Pattern bolts/dowels (world, on the lid) inside the lid footprint.
        for ix, iy in [(P.DISPLAY_MAST_X + dx, dy) for dx, dy in P.DOCK_BOLT_POS + P.DOCK_DOWEL_POS]:
            self.assertTrue(pod_x0 + 2.0 <= ix <= pod_x1 - 2.0, (ix, iy))
            self.assertLessEqual(abs(iy), pod_y - 2.0, (ix, iy))
        # On the rover the base stands straight on the plate: ahead of the pod, inside the plate.
        self.assertGreaterEqual(P.ARM_PAN_X - P.SO101_BASE_REAR, pod_x1 + 20.0)
        self.assertLessEqual(P.ARM_PAN_X + P.SO101_BASE_FRONT, P.UPPER_L / 2.0)
        self.assertLessEqual(abs(P.ARM_DOCK_Y) + P.SO101_BASE_W / 2.0, P.UPPER_W / 2.0)

    def test_plates_are_base_and_upper_only(self):
        self.assertEqual([p.name for p in G.plates()], ["base", "upper"])


if __name__ == "__main__":
    unittest.main()
