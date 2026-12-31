"""Pan and tilt: limits, the places that follow from them, how far the display reaches, what it weighs."""

from __future__ import annotations

import math

from pod.interface import DISPLAY_MAST_X, POD_BASE_BOTTOM_Z, POD_BASE_H
from pod.params.camera import *
from pod.params.display import BAY_D, BAY_U, BAY_Y1, DISPLAY_HOUSING_DEPTH, DISPLAY_HOUSING_H, DISPLAY_HOUSING_W, DISPLAY_LOAD_MASS_G, DISPLAY_T
from pod.params.mast import VESA_STANDOFF_DX

# Decoupled display mast on the pod lid (rear): ID8 pan servo at the mast
# base + ID7 tilt servo in the cradle. The arm never carries the display.
DISPLAY_TILT_OFFSET_X = 45.0               # tilt axis ahead of the pan axis
DISPLAY_TILT_OFFSET_Z = 170.0              # tilt axis above the pod lid (clears the parked arm on the rover)
DISPLAY_PAN_MECH_DEG = 110.0               # +/- mast pan mechanical limit (cable slack)
DISPLAY_PAN_SOFT_DEG = 90.0                # +/- commanded pan limit: face the user while talking
DISPLAY_TILT_MECH_DOWN_DEG = -30.0         # negative = looking down
DISPLAY_TILT_MECH_UP_DEG = 45.0            # positive = looking up
DISPLAY_TILT_STOP_DEG = (-33.5, 48.5)      # hard stops: vesa_bracket's plate meets two blocks on display_mast
DISPLAY_TILT_SOFT_DOWN_DEG = -25.0         # commanded limits, normal use
DISPLAY_TILT_ARM_DOWN_DEG = -30.0          # commanded limit for arm work only: the camera then sees more of the floor
DISPLAY_TILT_SOFT_UP_DEG = 40.0
DISPLAY_TILTING_PRINT_MASS_G = 264.0       # from the CAD, as solid PETG (the check compares): housing, back, covers, yoke, rail
DISPLAY_TILTING_EXTRA_G = 60.0             # VERIFY: allowance for plugs, inserts, screws and the moving ends of the cables
DISPLAY_TILTING_CG_DX = 37.0               # CG ahead of the tilt axis (the check compares)
DISPLAY_TILTING_CG_DZ = 18.0               # CG above the tilt axis (the camera)

TIP_MARGIN = 2.0                           # holding over tipping moment wanted for the pod with its display on a table
# Estimated masses and where they sit, on the rover: g, x, y, z (docs/pod/details/body.md, Weight).
# Prints are the CAD volumes at 1.27 g/cm3 (the pod's check compares). VERIFY the rest on a scale:
# "pod" has 70 for speaker, servo adapter, converter, fuse, connectors, inserts and screws; "display mast"
# has two servos of 55, two bearings of about 33 and screws; "Wi-Fi mast" has 50 for the adapter.
POD_MASS_EST = [
    ("Pi", 130.0, -22.0, -58.0, 150.0), ("camera and rail", 135.0, 31.0, 0.0, 459.0), ("Wi-Fi mast", 200.0, -147.0, -124.0, 227.0),
    ("display", 450.0, 35.0, 0.0, 372.0), ("display mast", 470.0, -40.0, 0.0, 275.0), ("pod", 700.0, -40.0, 1.0, 172.0),
    ("voice board and hub", 110.0, -20.0, 15.0, 183.0), ("microphone head", 50.0, -112.0, 84.0, 211.0), ("pod UPS", 210.0, -40.0, 47.0, 155.0)]
DISPLAY_TILTING_MASS_G = (DISPLAY_LOAD_MASS_G + DISPLAY_TILTING_PRINT_MASS_G
                          + DISPLAY_TILTING_EXTRA_G + DEPTH_CAM_MASS_G)
POD_BASE_TOP_Z = POD_BASE_BOTTOM_Z + POD_BASE_H  # 188.0

DISPLAY_TILT_AXIS_X = DISPLAY_MAST_X + DISPLAY_TILT_OFFSET_X
DISPLAY_TILT_AXIS_Z = POD_BASE_TOP_Z + DISPLAY_TILT_OFFSET_Z
DISPLAY_HOUSING_BACK_X = DISPLAY_TILT_AXIS_X + VESA_STANDOFF_DX
DISPLAY_HOUSING_FRONT_X = DISPLAY_HOUSING_BACK_X + DISPLAY_HOUSING_DEPTH
DISPLAY_FRONT_X = DISPLAY_HOUSING_FRONT_X
DISPLAY_BACK_X = DISPLAY_FRONT_X - DISPLAY_T
DISPLAY_CENTRE_Z = DISPLAY_TILT_AXIS_Z
DISPLAY_TOP_Z = DISPLAY_CENTRE_Z + DISPLAY_HOUSING_H / 2.0
DISPLAY_BOTTOM_Z = DISPLAY_CENTRE_Z - DISPLAY_HOUSING_H / 2.0
DEPTH_CAM_CENTRE_Z = DISPLAY_TOP_Z + DEPTH_CAM_MOUNT_H + DEPTH_CAM_BODY_H / 2.0
DEPTH_CAM_FRONT_X = DISPLAY_FRONT_X - DEPTH_CAM_FRONT_D
DEPTH_CAM_BODY_X = DEPTH_CAM_FRONT_X - DEPTH_CAM_BODY_D
DEPTH_CAM_TOP_Z = DISPLAY_TOP_Z + DEPTH_CAM_MOUNT_H + DEPTH_CAM_BODY_H

# Display-sweep corners in pan/tilt space: (dx from mast axis, dy, dz from
# tilt axis). Housing dy=+-88.5, cable bay dy=116, camera rail dy=+-66, camera dy=+-45.
# Used by display_sweep_point() over pan x tilt.
DISPLAY_SWEEP_CORNERS_3D: dict[str, tuple[float, float, float]] = {}
for _dx in (DISPLAY_HOUSING_BACK_X - DISPLAY_MAST_X, DISPLAY_HOUSING_FRONT_X - DISPLAY_MAST_X):
    for _dy in (-DISPLAY_HOUSING_W / 2.0, DISPLAY_HOUSING_W / 2.0):
        for _dz in (-DISPLAY_HOUSING_H / 2.0, DISPLAY_HOUSING_H / 2.0):
            DISPLAY_SWEEP_CORNERS_3D[f"housing_{_dx:g}_{_dy:g}_{_dz:g}"] = (_dx, _dy, _dz)
for _dx in BAY_D:
    for _dz in BAY_U:
        DISPLAY_SWEEP_CORNERS_3D[f"bay_{_dx:g}_{_dz:g}"] = (DISPLAY_FRONT_X - _dx - DISPLAY_MAST_X, BAY_Y1, _dz)
for _dy in (-DEPTH_CAM_MOUNT_W / 2.0, DEPTH_CAM_MOUNT_W / 2.0):
    DISPLAY_SWEEP_CORNERS_3D[f"rail_top_{_dy:g}"] = (
        DISPLAY_FRONT_X - RAIL_PLATE[0] - DISPLAY_MAST_X, _dy,
        DISPLAY_TOP_Z + RAIL_PLATE[2] - DISPLAY_TILT_AXIS_Z)
for _dx in (DEPTH_CAM_BODY_X - DEPTH_CAM_POST[1] - DEPTH_CAM_POST[2] - DISPLAY_MAST_X, DEPTH_CAM_FRONT_X - DISPLAY_MAST_X):
    for _dy in (DEPTH_CAM_Y - DEPTH_CAM_BODY_W / 2.0, DEPTH_CAM_Y + DEPTH_CAM_BODY_W / 2.0):
        for _dz in (DISPLAY_TOP_Z - DISPLAY_TILT_AXIS_Z, DEPTH_CAM_TOP_Z - DISPLAY_TILT_AXIS_Z):
            DISPLAY_SWEEP_CORNERS_3D[f"depthcam_{_dx:g}_{_dy:g}_{_dz:g}"] = (_dx, _dy, _dz)
del _dx, _dy, _dz


def rot_xz(dx: float, dz: float, deg: float) -> tuple[float, float]:
    """Rotate (dx, dz) about the tilt (Y) axis; +deg looks up."""
    t = math.radians(deg)
    return (dx * math.cos(t) - dz * math.sin(t),
            dx * math.sin(t) + dz * math.cos(t))


def display_sweep_point(dx_mast: float, dy: float, dz: float,
                        pan_deg: float, tilt_deg: float) -> tuple[float, float, float]:
    """World (x, y, z) of a display corner (given rel. mast axis / tilt axis)
    after tilt about the Y axis, then pan about the mast Z axis.
    +tilt looks up; +pan rotates the display face toward -Y (clockwise
    seen from above) — sign only matters for sweep clearance symmetry."""
    rx, rz = rot_xz(dx_mast - DISPLAY_TILT_OFFSET_X, dz, tilt_deg)
    dx2 = rx + DISPLAY_TILT_OFFSET_X
    p = math.radians(pan_deg)
    return (DISPLAY_MAST_X + dx2 * math.cos(p) - dy * math.sin(p),
            dx2 * math.sin(p) + dy * math.cos(p),
            DISPLAY_TILT_AXIS_Z + rz)


def display_tilt_torque_kgcm(tilt_deg: float) -> float:
    """Gravity torque on the tilt servo; the camera height matters as well."""
    dx, _dz = rot_xz(DISPLAY_TILTING_CG_DX, DISPLAY_TILTING_CG_DZ, tilt_deg)
    return DISPLAY_TILTING_MASS_G * dx / 10000.0


def display_tilt_torque_worst_kgcm() -> float:
    lo, hi = int(DISPLAY_TILT_MECH_DOWN_DEG), int(DISPLAY_TILT_MECH_UP_DEG)
    return max(abs(display_tilt_torque_kgcm(d)) for d in range(lo, hi + 1))


def display_swept_top_z() -> float:
    """Highest point of the display + top cameras over tilt (pan keeps Z)."""
    top = DISPLAY_TILT_AXIS_Z
    deg = DISPLAY_TILT_MECH_DOWN_DEG
    while deg <= DISPLAY_TILT_MECH_UP_DEG:
        for dx_mast, _dy, dz in DISPLAY_SWEEP_CORNERS_3D.values():
            top = max(top, display_sweep_point(dx_mast, _dy, dz, 0.0, deg)[2])
        deg += 1.0
    return top
