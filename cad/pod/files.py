"""The pod's files in cad/out/pod: STL and STEP of each printed part with the print
list, the whole pod as STEP, and its 3D viewer. In the pod's own frame: x and y from its
centre, z from its underside, front at +X.
"""

from __future__ import annotations

import os

import pod.cables
import pod.model as M
import pod.params as P
import pod.parts as R
from common import assembly, viewer
from common.export import Prints, small_parts
from common.folders import clear, failed, folder

READ_FIRST = """THE POD: display on its pan and tilt, camera, microphones, computer, battery.

viewer.html        the pod in 3D. Double-click it; click a part or a cable to read about it.
pod.step           the same for a CAD program.
parts/             one STL and one STEP for each printed part, lying as it prints.
PRINT_LIST.txt     size, quantity, side down, supports, settings, and what each part still waits for.

Nothing here is ordered yet. A part marked NOT READY waits for something that must be
measured first. fit_test_block and fit_test_ring are printed first: they test the print
service. Millimetres, scale 100 %, everything in PETG.
Make the files again: python cad/make.py pod
"""

# Pairs that fit into one another by design: the viewer lists their gaps at the bottom.
MATES = {frozenset(pair) for pair in (
    ("pod_base_shell", "pi5_board"), ("pod_base_shell", "nvme_ssd"), ("pod_base_shell", "pod_ups"), ("pod_base_shell", "servo_bus_adapter"),
    ("pod_base_shell", "speaker_driver"), ("pod_base_shell", "pod_base_lid"), ("mic_head_top", "mic_head_floor"), ("mic_head_floor", "mic_array"),
    ("mic_head_top", "mic_array"), ("mic_head_floor", "pod_base_lid"), ("pod_base_lid", "pod_lid_collar"), ("pod_base_shell", "pod_charge_cap"),
    ("pod_base_shell", "pod_inner_cover"), ("pod_inner_cover", "pod_cover_door"), ("pod_inner_cover", "pod_hub_holder"), ("nvme_ssd", "pi5_board"),
    ("pod_ups", "pod_cable_tray"), ("pod_middle_plate", "pod_cable_tray"), ("pod_middle_plate", "voice_board"), ("pod_middle_plate", "pod_base_shell"),
    ("pod_base_shell", "pod_buck"), ("pod_base_shell", "pod_hub_holder"), ("pod_usb_hub", "pod_hub_holder"), ("pod_base_shell", "wifi_mast_bracket"),
    ("wifi_mast_bracket", "wifi_mast_post"), ("wifi_mast_post", "wifi_adapter"), ("pod_base_shell", "pod_lever_connector"),
    ("pod_base_shell", "pod_wire_joint"), ("sts3215_servo", "vesa_bracket"), ("vesa_bracket", "display_housing_back"),
    ("display_housing_back", "display_housing"), ("display_housing", "display_lcd"), ("display_lcd", "display_lcd"),
    ("display_housing", "display_cable_cover"), ("display_housing_back", "display_cable_cover"), ("display_housing", "display_top_rail"),
    ("display_top_rail", "display_camera_adapter"), ("display_camera_adapter", "depth_camera_display"), ("depth_camera_display", "depth_camera_cable"),
    ("pan_tower", "pod_base_lid"), ("pan_tower", "pan_bearing"), ("pan_tower", "pan_tray"), ("pan_tower", "dock_pin"), ("pod_base_lid", "dock_pin"),
    ("pan_tray", "sts3215_servo"), ("pan_coupler", "sts3215_servo"), ("pan_coupler", "pan_bearing"), ("pan_coupler", "pan_hub"),
    ("pan_spacer", "pan_bearing"), ("pan_spacer", "pan_hub"), ("pan_hub", "pan_bearing"), ("pan_hub", "display_mast"), ("cable_bar", "pan_tower"),
    ("cable_bar", "display_mast"), ("display_mast", "sts3215_servo"),)}

PRINTS = Prints(R.PRINTED, P.POD_PRINT, P.POD_PRINT_SETTINGS, P.PART_BY_ID, P.check(),
                small_parts(P.POD_SCREWS, f"{P.POD_INSERTS_M3}x M3, {P.POD_INSERTS_M25}x M2.5 and {P.POD_INSERTS_M4}x M4", P.POD_HARDWARE),
                straighten={"mast": R.mast_straight})


def export(names: list[str]) -> int:
    return PRINTS.export(folder("pod", READ_FIRST), names)


def view(explode: bool = False) -> int:
    out, findings = folder("pod", READ_FIRST), P.check()
    clear(out, ("pod.step", "pod_exploded.step", "viewer.html"))
    if failed(findings):
        return 1
    assembly.save(os.path.join(out, "pod.step"), M.alone(), "pod")
    if explode:
        assembly.save(os.path.join(out, "pod_exploded.step"), M.alone(viewer.EXPLODE_SRC), "pod_exploded")
    cables = pod.cables.cables()
    for c in cables:
        c["meshes"] = [(v + M.ALONE, t) for v, t in c["meshes"]]
    viewer.build(os.path.join(out, "viewer.html"), "SPARKY pod", M.alone, P.PART_BY_ID, MATES, cables, findings, {}, ("pod_base_lid",),
                 "The two cables to the rover are in the viewer of the whole robot.")
    return 0
