import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import geometry as G
import params as P


class DisplayHousingTests(unittest.TestCase):
    def test_check_has_no_failures(self):
        for line in P.check():
            self.assertNotIn("FAIL", line, line)

    def test_panel_fits_inside_slim_housing(self):
        self.assertLess(P.DISPLAY_PANEL_W, P.DISPLAY_HOUSING_W)
        self.assertLess(P.DISPLAY_PANEL_H, P.DISPLAY_HOUSING_H)
        self.assertAlmostEqual(P.DISPLAY_FRONT_X, P.DISPLAY_HOUSING_FRONT_X)
        # Slimmed once Pi/UPS/audio moved to pod_base.
        self.assertLessEqual(P.DISPLAY_HOUSING_DEPTH, 24.0)

    def test_vesa_75x75_fits_housing_rear(self):
        self.assertEqual(P.VESA_PITCH, 75.0)
        self.assertLess(P.VESA_BRACKET_W, P.DISPLAY_HOUSING_W)
        self.assertLess(P.VESA_BRACKET_H, P.DISPLAY_HOUSING_H)

    def test_pod_base_uses_single_speaker_and_no_bucks(self):
        self.assertEqual(P.PART_BY_ID["speaker_driver"]["qty"], "1")
        for removed in ("buck_5v1", "buck_6v", "pca9685", "mg90s_servo",
                        "carrier_plate", "display_case", "head_mount_shoe"):
            self.assertNotIn(removed, P.PART_BY_ID)

    def test_registry_covers_display_and_pod_base(self):
        for pid in ("pod_base_shell", "pod_base_lid", "pod_middle_plate", "pod_inner_cover", "pod_cover_door",
                    "pod_lid_collar", "pod_charge_cap", "mic_head_top", "mic_head_floor", "vesa_bracket",
                    "display_housing", "display_housing_back", "display_mast",
                    "pan_tower", "pan_tray", "pan_hub", "pan_spacer", "pan_coupler", "cable_bar",
                    "display_top_rail", "display_camera_adapter"):
            self.assertEqual(P.PART_BY_ID[pid]["process"], "print")
        self.assertEqual(P.PART_BY_ID["wrist_camera_mount"]["process"], "official")
        for pid in ("pod_ups", "servo_bus_adapter", "mic_array",
                    "voice_board", "pod_usb_hub", "speaker_driver", "sts3215_servo",
                    "pan_bearing", "dock_pin",
                    "depth_camera_display", "wrist_camera"):
            self.assertEqual(P.PART_BY_ID[pid]["process"], "bought")
        for removed in ("display_dock_plate", "lidar_mast", "lidar_baseplate", "lidar_c1",
                        "camera_mount", "camera_3", "depth_camera_mount",
                        "good_rgb_display", "display_camera_cover",
                        "pod_power_panel", "pod_ups_cover", "pod_voice_holder", "pod_mic_cover", "pod_short_standoff", "dock_pogo_pin",
                        "audio_amp", "mic_inmp441", "pod_mic_cap", "wrist_cam_stand"):
            self.assertNotIn(removed, P.PART_BY_ID)

    def test_upper_deck_has_no_old_head_provisions(self):
        upper = G.upper_plate()
        notes = {h.note for h in upper.holes} | {s.note for s in upper.slots}
        self.assertNotIn("Pi riser", notes)
        self.assertNotIn("camera mast", notes)
        self.assertNotIn("pan-tilt servo window", notes)
        self.assertNotIn("lidar mast", notes)


if __name__ == "__main__":
    unittest.main()
