"""What must hold before any solid is built: sizes against each other."""

from __future__ import annotations

from common.sizes import *
from pod.interface import *
from pod.params.cables import *
from pod.params.display import *
from pod.params.head import *
from pod.params.lid import *
from pod.params.mast import *
from pod.params.movement import *
from pod.params.rooms import *
from pod.params.shell import *
from pod.params.tower import *

WALLS_MIN = [                              # name, thickness, least
    ("the pod's wall and floor", POD_SHELL_T, 2.4), ("the pod's lid", POD_LID_T, 3.0), ("the microphone head's wall", HEAD_WALL, 1.6),
    ("the display housing's back", DISPLAY_HOUSING_WALL_T, 2.4), ("the display cable cover's wall", BAY_WALL, 1.6), ("the cradle of the tilt servo", MAST_CRADLE_WALL, 3.0),
    ("the bearing housing", PAN_POCKET_WALL, 3.0), ("the cable tray's wall", POD_TRAY_WALL[0], 1.2)]


def check() -> list[str]:
    """The findings for the pod alone. A line with FAIL stops every later step."""
    out = []
    # Pod base internal cavity check: every component must fit inside the
    # inner cavity and not collide with any sibling.
    cav_x = POD_BASE_L / 2.0 - POD_SHELL_T
    cav_y = POD_BASE_W / 2.0 - POD_SHELL_T
    cav_z0, cav_z1 = POD_SHELL_T, POD_BASE_H - POD_LID_T
    boxes = {**pod_internal_boxes(), **pod_keepouts()}
    for name, (x0, x1, y0, y1, z0, z1) in boxes.items():
        if name == "cable drop":         # goes through the floor by design
            z0 = cav_z0
        if x0 < -cav_x or x1 > cav_x or y0 < -cav_y or y1 > cav_y or z0 < cav_z0 or z1 > cav_z1:
            out.append(f"  FAIL: pod_base {name} escapes inner cavity")
    # A plug may enter the box of the board it belongs to, nothing else.
    own = {"usb plugs": "pi5_board", "usb-c plug": "pi5_board", "hdmi plug": "pi5_board",
           "pin header plugs": "pi5_board", "pin header wires": "pi5_board", "sd card": "pi5_board", "ups leads": "pod_ups",
           "ups header plug and wires": "pod_ups", "adapter power wires": "servo_bus_adapter", "servo plugs": "servo_bus_adapter",
           "voice board, USB plug": "voice_board", "voice board, wires and ribbon": "voice_board", "hub, side plug": "pod_usb_hub",
           "hub, end plug": "pod_usb_hub", "hub, own cable and power plug": "pod_usb_hub", "display converter leads": "pod_buck"}
    names = list(boxes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if own.get(b) == a:
                continue
            p, q = boxes[a], boxes[b]
            if all(p[k] < q[k + 1] - 1e-6 and q[k] < p[k + 1] - 1e-6 for k in (0, 2, 4)):
                out.append(f"  FAIL: pod_base {a} overlaps {b}")
    straight = POD_BASE_H - POD_CABLE_STRAIGHT - POD_CABLE_RUN_Z
    out.append(f"cables under the lid slot: {straight:g} mm to turn up in, bend radius {CABLE_BEND_R:g} wanted")
    if straight < CABLE_BEND_R:
        out.append("  FAIL: the cable run is too high to turn up into the lid slot")
    pod_x0 = POD_BASE_CENTRE_X - POD_BASE_L / 2.0
    pod_x1 = POD_BASE_CENTRE_X + POD_BASE_L / 2.0
    pod_y = POD_BASE_W / 2.0
    out.append(
        f"pod_base: {POD_BASE_L:g}×{POD_BASE_W:g}×{POD_BASE_H:g} mm PETG at "
        f"X={pod_x0:g}..{pod_x1:g}, Y=±{pod_y:g}, Z={POD_BASE_BOTTOM_Z:g}..{POD_BASE_TOP_Z:g} "
        f"(Pi 5, UPS 3S direct 5V/3S, 1x speaker, voice board, USB hub, Bus Servo Adapter)"
    )
    # 3D sweep: pan (mast Z axis) x tilt (Y axis) over the mechanical ranges;
    # corners must clear the pod lid. robot/params.py does the same for the arm.
    swept_top = display_swept_top_z()
    min_z_over_pod = POD_BASE_TOP_Z + 1000.0
    swept_min_z = DISPLAY_TILT_AXIS_Z + 1000.0
    pan = -DISPLAY_PAN_MECH_DEG
    while pan <= DISPLAY_PAN_MECH_DEG:
        tilt = DISPLAY_TILT_MECH_DOWN_DEG
        while tilt <= DISPLAY_TILT_MECH_UP_DEG:
            for dx_mast, dy, dz in DISPLAY_SWEEP_CORNERS_3D.values():
                wx, wy, wz = display_sweep_point(dx_mast, dy, dz, pan, tilt)
                swept_min_z = min(swept_min_z, wz)
                if (pod_x0 - 5.0 <= wx <= pod_x1 + 5.0
                        and abs(wy) <= pod_y + 5.0):
                    min_z_over_pod = min(min_z_over_pod, wz - POD_BASE_TOP_Z)
            tilt += 5.0
        pan += 5.0
    # The tower's bolt pattern must fit the lid (its centre is the pan axis).
    if not (pod_x0 <= DISPLAY_MAST_X - PAN_FLANGE / 2.0
            and DISPLAY_MAST_X + PAN_FLANGE / 2.0 <= pod_x1):
        out.append("  FAIL: pan tower flange overhangs the pod lid")
    slot_x0 = DOCK_CABLE_SLOT_DX - DOCK_CABLE_SLOT[0] / 2.0
    slot_x1 = DOCK_CABLE_SLOT_DX + DOCK_CABLE_SLOT[0] / 2.0
    if slot_x1 > -PAN_FLANGE / 2.0:
        out.append("  FAIL: lid cable slot is covered by the tower flange")
    if DISPLAY_MAST_X + slot_x0 < pod_x0 + POD_SHELL_T + 2.0:
        out.append("  FAIL: lid cable slot runs into the pod's rear wall")
    if PAN_STOP_DEG <= DISPLAY_PAN_MECH_DEG:
        out.append("  FAIL: pan stop is inside the pan range")
    for dx, dy in DOCK_BOLT_POS + DOCK_DOWEL_POS:
        wx, wy = DISPLAY_MAST_X + dx, dy
        if not (pod_x0 + 2.0 <= wx <= pod_x1 - 2.0 and abs(wy) <= pod_y - 2.0):
            out.append("  FAIL: the tower's bolts or pins lie outside the pod lid")
    torque = display_tilt_torque_worst_kgcm()
    out.append(
        f"display mast at X={DISPLAY_MAST_X:g} on the pod's lid: ID8 pan +/-{DISPLAY_PAN_SOFT_DEG:g}° "
        f"soft, ID7 tilt at (X={DISPLAY_TILT_AXIS_X:g}, Z={DISPLAY_TILT_AXIS_Z:g}), tilt "
        f"{DISPLAY_TILT_MECH_DOWN_DEG:g}..+{DISPLAY_TILT_MECH_UP_DEG:g}° mech"
    )
    out.append(
        f"VESA {VESA_PITCH:g}×{VESA_PITCH:g} display + camera: "
        f"housing {DISPLAY_HOUSING_W:g}×{DISPLAY_HOUSING_H:g}×{DISPLAY_HOUSING_DEPTH:g} "
        f"at X={DISPLAY_HOUSING_BACK_X:g}..{DISPLAY_HOUSING_FRONT_X:g}, "
        f"Z={DISPLAY_BOTTOM_Z:g}..{DISPLAY_TOP_Z:g}, camera top Z={DEPTH_CAM_TOP_Z:g} "
        f"(swept top Z={swept_top:.1f}); "
        f"pan x tilt sweep clears pod lid by {min_z_over_pod:.1f} mm, "
        f"swept bottom Z={swept_min_z:.1f}"
    )
    if min_z_over_pod < 10.0:
        out.append("  FAIL: panning/tilting display gets too close to pod_base top")
    out.append(
        f"display tilt torque {torque:.2f} kg·cm worst case "
        f"({DISPLAY_TILTING_MASS_G:g} g, {DISPLAY_TILTING_CG_DX:g} mm ahead and "
        f"{DISPLAY_TILTING_CG_DZ:g} mm above the tilt axis, VERIFY) vs "
        f"12V STS3215 C018 rated {STS3215_RATED_KGCM:g} and stall {STS3215_STALL_KGCM_12V:g} kg·cm"
    )
    if DISPLAY_LOAD_MASS_G < DISPLAY_MASS_G:
        out.append("  FAIL: the loads are computed with less than the display weighs")
    if torque > STS3215_RATED_KGCM / 2.0:
        out.append("  FAIL: display tilt load exceeds half of the STS3215's rated torque")
    if not (DISPLAY_TILT_STOP_DEG[0] < DISPLAY_TILT_MECH_DOWN_DEG and DISPLAY_TILT_MECH_UP_DEG < DISPLAY_TILT_STOP_DEG[1]):
        out.append("  FAIL: a tilt stop is inside the tilt range")
    # Prints: walls that carry or that a hand meets, and the holes the inserts melt into.
    for name, wall, least in WALLS_MIN:
        if wall < least - 1e-6:
            out.append(f"  FAIL: {name} is {wall:g} thick, at least {least:g} wanted")
    for size, hole, (lo, hi) in INSERT_HOLES:
        if not lo <= hole <= hi:
            out.append(f"  FAIL: the hole for a {size} heat-set insert is {hole:g}, usual are {lo:g} to {hi:g}")
    if pod_keepouts()["cable drop"][:4] != POD_FLOOR_OPENING:
        out.append("  FAIL: the room for cables below the lid's slot is not the opening in pod/interface.py")
    return out
