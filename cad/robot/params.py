"""The numbers of all three together, for the overview and for checks that need
more than one part. No dimension of its own is set here.
"""

from __future__ import annotations

import arm.params
import pod.params
import rover.params
from pod.params import *
from arm.params import *
from rover.params import *

PARTS = rover.params.PARTS + pod.params.PARTS + arm.params.PARTS
PART_BY_ID = {**rover.params.PART_BY_ID, **pod.params.PART_BY_ID, **arm.params.PART_BY_ID}
MASS_EST = rover.params.ROVER_MASS_EST + pod.params.POD_MASS_EST              # without the arm

# Overall size including wheels, the display/camera, SO-ARM101 upright reach,
# and the charging bracket at the front.
SO101_UPRIGHT_TOP_Z = (SO101_SHOULDER_Z + SO101_UPPER_ARM_LEN
                       + SO101_LOWER_ARM_LEN + SO101_WRIST_LEN + SO101_GRIPPER_LEN)
OUTER_FRONT_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0,
                    DISPLAY_FRONT_X, DEPTH_CAM_FRONT_X, DOCK_FACE_OUTER_X)
OUTER_REAR_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0, -ESTOP_GUARD_X)     # the Wi-Fi mast ends 3 before the guards
OUTER_L = OUTER_FRONT_X + OUTER_REAR_X
OUTER_W = TRACK + WHEEL_WIDTH
OUTER_H = max(display_swept_top_z(), SO101_UPRIGHT_TOP_Z)


def check() -> list[str]:
    """The findings of the three parts, then those between them."""
    out = rover.params.check() + pod.params.check() + arm.params.check()
    # Both sides of each interface.
    for name, own, seen in (("the upper plate's top, for the pod", UPPER_TOP_Z, SEAT_Z), ("the upper plate's thickness, for the pod", UPPER_T, SEAT_T),
                            ("the upper plate's top, for the arm", UPPER_TOP_Z, ARM_SEAT_Z), ("the upper plate's thickness, for the arm", UPPER_T, ARM_SEAT_T)):
        if own != seen:
            out.append(f"  FAIL: {name}: the rover has {own:g}, interface.py says {seen:g}")
    out.append("the pod and the arm expect the rover's upper plate where it is")
    over = UPPER_Z - ESTOP_ROOM[5]
    out.append(f"stop button at Y={ESTOP_BUTTON[1]:g}, Z={ESTOP_BUTTON[2]:g}; the pod's cables have {over:g} to pass between its body and the upper plate")
    if over < CABLE_BUNDLE_D:
        out.append("  FAIL: the e-stop's body blocks the pod's cable opening")
    pod_x1 = POD_BASE_CENTRE_X + POD_BASE_L / 2.0
    # The arm's base stands on the upper plate, between the pod and the front edge.
    arm_x0, arm_x1 = ARM_PAN_X - SO101_BASE_REAR, ARM_PAN_X + SO101_BASE_FRONT
    out.append(f"arm base on the upper plate: X={arm_x0:g}..{arm_x1:g}, Y={ARM_DOCK_Y - SO101_BASE_W / 2.0:g}..{ARM_DOCK_Y + SO101_BASE_W / 2.0:g}, "
               f"{arm_x0 - pod_x1:g} ahead of the pod (VERIFY on the real arm)")
    if arm_x0 - pod_x1 < 20.0 or arm_x1 > UPPER_L / 2.0 or abs(ARM_DOCK_Y) + SO101_BASE_W / 2.0 > UPPER_W / 2.0:
        out.append("  FAIL: the arm's base does not fit between the pod and the plate's edges, with 20 for its leads")
    if any(UPPER_L / 2.0 - abs(x) < 10.0 or UPPER_W / 2.0 - abs(y) < 10.0 for x, y in ARM_DOCK_BOLTS):
        out.append("  FAIL: an arm bolt is less than 10 from the plate's edge")
    # The moving display over the arm's base: pan x tilt over the mechanical ranges.
    swept_min_z = DISPLAY_TILT_AXIS_Z + 1000.0
    turret_hit = False
    pan = -DISPLAY_PAN_MECH_DEG
    while pan <= DISPLAY_PAN_MECH_DEG:
        tilt = DISPLAY_TILT_MECH_DOWN_DEG
        while tilt <= DISPLAY_TILT_MECH_UP_DEG:
            for dx_mast, dy, dz in DISPLAY_SWEEP_CORNERS_3D.values():
                wx, wy, wz = display_sweep_point(dx_mast, dy, dz, pan, tilt)
                swept_min_z = min(swept_min_z, wz)
                # The arm's base, 5 larger all round. robot/check.py checks the parked arm.
                if (arm_x0 - 5.0 <= wx <= arm_x1 + 5.0 and abs(wy - ARM_DOCK_Y) <= SO101_BASE_W / 2.0 + 5.0
                        and wz < SO101_BASE_TOP_Z + 5.0):
                    turret_hit = True
            tilt += 5.0
        pan += 5.0
    out.append(
        f"SO-ARM101 on the upper plate, pan axis at X={ARM_PAN_X:g}, Y={ARM_DOCK_Y:g}, shoulder at (X={SO101_SHOULDER_X:g}, Z={SO101_SHOULDER_Z:g}); "
        f"the moving display stays above Z={swept_min_z:.1f}, the top of the arm's base is at Z={SO101_BASE_TOP_Z:g}"
    )
    if turret_hit:
        out.append("  FAIL: panning/tilting display sweep hits the arm turret/base zone")
    if swept_min_z < SO101_BASE_TOP_Z + 40.0:
        out.append("  FAIL: sweeping display gets too close to the deck-mounted arm base/turret zone")
    out.append(f"overall {OUTER_L:.0f} × {OUTER_W:.0f} × {OUTER_H:.0f} mm")
    return out
