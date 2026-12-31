import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))

import robot.files
import robot.params as P
import rover.drawings
import rover.params
import rover.plates as G
from common import folders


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
                    "voice_board", "pod_usb_hub", "speaker_driver", "sts3215_servo", "arm_servo",
                    "pan_bearing", "dock_pin",
                    "depth_camera_display", "wrist_camera"):
            self.assertEqual(P.PART_BY_ID[pid]["process"], "bought")
        for removed in ("display_dock_plate", "lidar_mast", "lidar_baseplate", "lidar_c1",
                        "camera_mount", "camera_3", "depth_camera_mount",
                        "good_rgb_display", "display_camera_cover",
                        "pod_power_panel", "pod_ups_cover", "pod_voice_holder", "pod_mic_cover", "pod_short_standoff", "dock_pogo_pin",
                        "audio_amp", "mic_inmp441", "pod_mic_cap", "wrist_cam_stand"):
            self.assertNotIn(removed, P.PART_BY_ID)

    def test_the_arm_is_on_hold_everywhere(self):
        for pid in ("arm_servo", "wrist_camera", "wrist_camera_mount", "shoulder_stop", "arm_nut_frame", "so101_base"):
            self.assertIn(pid, P.ARM_PARTS)
        self.assertNotIn("sts3215_servo", P.ARM_PARTS)
        for pid in P.ARM_PARTS:
            self.assertNotIn(pid, {**P.POD_PRINT, **P.ROVER_PRINT})
        for pid, waits in P.ARM_PRINT.items():
            self.assertTrue(waits, pid)                 # none is ready to print
        for plate in G.plates():
            self.assertTrue(P.PLATE_WAITS[plate.name])

    def test_the_plates_holes_have_no_failures(self):
        self.assertFalse([line for line in G.lint() if "FAIL" in line])

    def test_nothing_is_written_when_a_check_fails(self):
        for part, make, numbers, files in (("rover", rover.drawings.plates, rover.params, rover.drawings.FILES),
                                           ("robot", robot.files.paper, robot.params, robot.files.PAPER)):
            with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()), mock.patch.object(folders, "OUT", out):
                self.assertEqual(make(), 0)
                path = os.path.join(out, part)
                self.assertEqual(sorted(os.listdir(path)), sorted((*files, "READ_FIRST.txt")))
                with mock.patch.object(numbers, "check", lambda: ["  FAIL  planted"]):
                    self.assertEqual(make(), 1)
                self.assertEqual(os.listdir(path), ["READ_FIRST.txt"])       # the good run's files are gone too

    def test_the_plates_file_names_say_do_not_cut(self):
        self.assertEqual(len(rover.drawings.SHEETS), 2)
        for name in rover.drawings.SHEETS.values():
            self.assertTrue(name.endswith("_DO_NOT_CUT_ARM_ON_HOLD.dxf"), name)

    def test_upper_deck_has_no_old_head_provisions(self):
        upper = G.upper_plate()
        notes = {h.note for h in upper.holes} | {s.note for s in upper.slots}
        self.assertNotIn("Pi riser", notes)
        self.assertNotIn("camera mast", notes)
        self.assertNotIn("pan-tilt servo window", notes)
        self.assertNotIn("lidar mast", notes)


if __name__ == "__main__":
    unittest.main()
