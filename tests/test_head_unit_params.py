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
             "audio_amp", "speaker_driver", "mic_inmp441", "pod_buck"},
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
        # New 4.5 holes (round 5): on the plate, and at least 3 of metal to every hole there now.
        upper = G.upper_plate()
        self.assertEqual(len(P.POD_BASE_BOLTS), 4)
        for x, y in P.POD_BASE_BOLTS:
            self.assertLessEqual(abs(x), upper.length / 2.0 - 8.0)
            self.assertLessEqual(abs(y), upper.width / 2.0 - 8.0)
            for h in upper.holes:
                metal = math.hypot(h.x - x, h.y - y) - (h.d + P.M4_CLEAR_D) / 2.0
                self.assertGreaterEqual(metal, 3.0, (x, y, h.x, h.y))

    def test_cable_slot_and_run(self):
        # The cables hang straight below the lid, so nothing may stand under the slot.
        boxes = P.pod_internal_boxes()
        x0, x1, y0, y1, _z0, _z1 = P.pod_keepouts()["cable drop"]
        self.assertAlmostEqual(x0 + P.POD_BASE_CENTRE_X, P.DISPLAY_MAST_X + P.DOCK_CABLE_SLOT_DX - P.DOCK_CABLE_SLOT[0] / 2.0)
        for name, (bx0, bx1, by0, by1, _bz0, _bz1) in boxes.items():
            self.assertFalse(bx0 < x1 and bx1 > x0 and by0 < y1 and by1 > y0, name)
        self.assertGreaterEqual(P.POD_BASE_H - P.DOCK_BOSS_DEPTH - P.POD_CABLE_RUN_Z, P.CABLE_BEND_R)

    def test_pod_posts_clear_the_cable_slot(self):
        x0, x1, y0, y1, _z0, _z1 = P.pod_keepouts()["cable drop"]
        r = P.POD_POST_D / 2.0
        for x, y, _side in P.POD_POSTS:
            self.assertFalse(x - r < x1 and x + r > x0 and y - r < y1 and y + r > y0, (x, y))

    def test_lidar_removed_camera_only(self):
        self.assertFalse(hasattr(P, "LIDAR_MAST_POS"))
        self.assertFalse(hasattr(P, "display_wedge_half_deg"))

    def test_estop_clear_of_relocated_pod(self):
        # E-stop bezel (~32 mm across) must sit fully outside the pod footprint.
        pod_x0 = P.POD_BASE_CENTRE_X - P.POD_BASE_L / 2.0
        pod_x1 = P.POD_BASE_CENTRE_X + P.POD_BASE_L / 2.0
        pod_y = P.POD_BASE_W / 2.0
        ex, ey = P.ESTOP_POS
        inside = (pod_x0 - 16.0 <= ex <= pod_x1 + 16.0) and abs(ey) <= pod_y + 16.0
        self.assertFalse(inside)

    def test_arm_dock_patterns_fit_both_hosts(self):
        # Universal pattern: shared lid dock centre == pan axis.
        self.assertEqual(P.ARM_DOCK_LID_X, P.DISPLAY_MAST_X + 17.0)
        # Neither module may cover the lid cable slot, and both must cover
        # every bolt and pin.
        slot_front = P.DOCK_CABLE_SLOT_DX + P.DOCK_CABLE_SLOT[0] / 2.0
        for x0, x1, half_w in (
                (-P.PAN_FLANGE / 2.0, P.PAN_FLANGE / 2.0, P.PAN_FLANGE / 2.0),
                (P.ARM_DOCK_PLATE_DX, P.ARM_DOCK_PLATE_DX + P.ARM_DOCK_PLATE_L,
                 P.ARM_DOCK_PLATE_W / 2.0)):
            self.assertGreater(x0, slot_front)
            for dx, dy in P.DOCK_BOLT_POS + P.DOCK_DOWEL_POS:
                self.assertTrue(x0 + 3.0 <= dx <= x1 - 3.0, (dx, dy))
                self.assertLessEqual(abs(dy) + 3.0, half_w)
        # Two pin sizes: a module cannot go on backwards.
        self.assertNotEqual(*P.DOCK_DOWEL_D)
        pod_x0 = P.POD_BASE_CENTRE_X - P.POD_BASE_L / 2.0
        pod_x1 = P.POD_BASE_CENTRE_X + P.POD_BASE_L / 2.0
        pod_y = P.POD_BASE_W / 2.0
        # Pattern bolts/dowels (world, on the lid) inside the lid footprint.
        for ix, iy in P.ARM_DOCK_LID_INSERT_POS + P.ARM_DOCK_LID_DOWEL_POS:
            self.assertTrue(pod_x0 + 2.0 <= ix <= pod_x1 - 2.0, (ix, iy))
            self.assertLessEqual(abs(iy), pod_y - 2.0, (ix, iy))
        # Deck dock plate spans (pattern-based): clear of pod front, on plate.
        deck_x0 = P.ARM_DOCK_DECK_X + P.ARM_DOCK_PLATE_DX
        deck_x1 = deck_x0 + P.ARM_DOCK_PLATE_L
        self.assertGreaterEqual(deck_x0, pod_x1)
        self.assertLessEqual(deck_x1, P.UPPER_L / 2.0)
        # Arm plate on the shared lid dock (table mode): fits the lid.
        lid_x0 = P.DISPLAY_MAST_X + P.ARM_DOCK_PLATE_DX
        lid_x1 = lid_x0 + P.ARM_DOCK_PLATE_L
        self.assertGreaterEqual(lid_x0, pod_x0)
        self.assertLessEqual(lid_x1, pod_x1)

    def test_arm_lid_dock_park_fold_clears_lid(self):
        import math

        sx, sz = P.ARM_DOCK_LID_SHOULDER_X, P.ARM_DOCK_LID_SHOULDER_Z
        a1 = math.radians(P.SO101_PARK_LID_A1_DEG)
        a2 = math.radians(P.SO101_PARK_LID_A2_DEG)
        elb = (sx + P.SO101_UPPER_ARM_LEN * math.sin(a1),
               sz + P.SO101_UPPER_ARM_LEN * math.cos(a1))
        wri = (elb[0] + P.SO101_LOWER_ARM_LEN * math.sin(a2),
               elb[1] + P.SO101_LOWER_ARM_LEN * math.cos(a2))
        self.assertGreater(min(elb[1], wri[1]), P.POD_BASE_TOP_Z + 10.0)
        self.assertGreaterEqual(wri[0], P.POD_BASE_CENTRE_X - P.POD_BASE_L / 2.0 - 5.0)

    def test_plates_are_base_and_upper_only(self):
        self.assertEqual([p.name for p in G.plates()], ["base", "upper"])


if __name__ == "__main__":
    unittest.main()
