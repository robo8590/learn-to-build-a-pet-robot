"""Which solids belong together: what stands, what pans, what tilts, what lies inside."""

from __future__ import annotations


PAN_FIXED = {"pod_base_shell", "pod_base_lid", "pan_tower", "pan_tray", "dock_pin_1", "dock_pin_2",
             "sts3215_servo_8_display_pan", "pan_bearing_1", "pan_bearing_2", "cable_bar_1"}
PAN_TURNS = {"pan_hub", "pan_spacer", "pan_coupler", "display_mast", "sts3215_servo_7_display_tilt",
             "cable_bar_2"}
TILTS = {"vesa_bracket", "display_housing_back", "display_housing", "display_lcd", "display_cable_cover",
         "display_lcd_screen", "display_top_rail", "display_camera_adapter",
         "depth_camera_display", "depth_camera_cable"}

POD_INSIDE = {"pod_ups", "nvme_ssd", "pi5_board", "servo_bus_adapter", "speaker_driver",
              "pod_buck", "pod_cable_tray", "pod_middle_plate", "voice_board",
              "pod_usb_hub", "pod_hub_holder", "pod_inner_cover", "pod_cover_door",
              "pod_lever_connector_1", "pod_lever_connector_2",
              "pod_wire_joint_1", "pod_wire_joint_2", "pod_wire_joint_3"}
MIC_HEAD = {"mic_head_top", "mic_head_floor", "mic_array"}
POD_ON_LID = MIC_HEAD | {"pod_lid_collar"}         # these move with the lid
POD_OUTSIDE = {"pod_charge_cap", "wifi_mast_bracket", "wifi_mast_post", "wifi_adapter"}

MAST = ("wifi_mast_bracket", "wifi_mast_post", "wifi_adapter")

# Order of assembly inside, as far as tools need it: what goes in after each step.
COVERS = {"pod_inner_cover", "pod_cover_door"}
ON_TOP = COVERS | {"voice_board", "pod_usb_hub"}
HUB_LATER = ON_TOP | {"pod_hub_holder"}                      # after pod_middle_plate is screwed down
LATER = HUB_LATER | {"pod_cable_tray", "pod_middle_plate"}   # after the servo adapter
