"""3D assembly of the chassis, built with CadQuery.

This is a *visual* model, not the manufacturing source. The DXF and the 1:1 PDF
template come from `build.py` and `params.py` with no dependencies; this file
exists so the plates, brackets, motors, wheels and standoffs can be looked at
together before anything is cut.

    .venv-cad/bin/python cad/model.py            # STEP + STL
    .venv-cad/bin/python cad/model.py --explode  # plus the exploded STEP

Outputs in cad/out/:
    assembly.step           full model, opens in any CAD package
    assembly.stl            mesh, opens in any slicer or viewer
    assembly_exploded.step  the same parts, pulled apart along their axes

For looking at the robot, `webview.py` builds the labelled browser viewer
from these same solids.
"""

from __future__ import annotations

import os
import sys

import cadquery as cq

import geometry as G
import params as P

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# Stand-in blocks so the assembly reads correctly. These are the real board
# footprints, not drawings of them.
PI5 = (85.0, 56.0, 1.6)
UPS = (93.0, 60.0, 28.0)

# Colours come from the part registry in params.py (PART_BY_ID) so the
# STEP tree, viewer and template legend always agree.
COL = {pid: p["color"] for pid, p in P.PART_BY_ID.items()}


def _corner(sx: int, sy: int) -> str:
    return P.corner_label(sx, sy)


# --------------------------------------------------------------------------
# primitives
# --------------------------------------------------------------------------
def _cyl(r: float, z0: float, h: float, x: float = 0.0, y: float = 0.0) -> cq.Solid:
    return cq.Solid.makeCylinder(r, h, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))


def _cyl_y(r: float, y0: float, h: float, x: float, z: float) -> cq.Solid:
    """Cylinder along +Y, used for motors, shafts, couplings and wheels."""
    return cq.Solid.makeCylinder(r, h, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def _cyl_x(r: float, x0: float, h: float, y: float, z: float) -> cq.Solid:
    """Cylinder along +X, used for the dock pogo pins (pointing forward)."""
    return cq.Solid.makeCylinder(r, h, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def _box(dx: float, dy: float, dz: float, x: float, y: float, z: float) -> cq.Solid:
    """Box with its lower corner at (x, y, z)."""
    return cq.Solid.makeBox(dx, dy, dz, cq.Vector(x, y, z))


def _stadium(
    cx: float, cy: float, length: float, width: float, angle: float, z0: float, h: float
) -> cq.Solid:
    r = width / 2.0
    half = max(length / 2.0 - r, 0.0)
    s = _box(2 * half if half > 0 else 2 * r, width, h, -half if half > 0 else -r, -r, z0)
    s = s.fuse(_cyl(r, z0, h, -half, 0.0)).fuse(_cyl(r, z0, h, half, 0.0))
    if angle:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), angle)
    return s.translate(cq.Vector(cx, cy, 0))


# --------------------------------------------------------------------------
# parts
# --------------------------------------------------------------------------
def plate(p: G.Plate, z0: float) -> cq.Solid:
    body = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .rect(p.length, p.width)
        .extrude(p.thickness)
        .edges("|Z")
        .fillet(p.corner_r)
    ).val()
    # One boolean, not sixty: OCCT accepts a compound as the cutting tool.
    cutters = [
        _cyl(h.d / 2.0, z0 - 1.0, p.thickness + 2.0, h.x, h.y) for h in p.holes
    ] + [
        _stadium(s.x, s.y, s.length, s.width, s.angle, z0 - 1.0, p.thickness + 2.0)
        for s in p.slots
    ]
    return body.cut(cq.Compound.makeCompound(cutters))


def bracket(sx: int, sy: int) -> list[tuple[str, cq.Solid, tuple]]:
    """37 mm L-bracket: horizontal foot under the plate, vertical face outboard."""
    x = sx * P.WHEELBASE / 2.0
    face_y = sy * P.BRACKET_FACE_Y
    # foot: bolted to the underside of the base plate, running inboard
    foot = _box(
        P.BRACKET_FOOT_W,
        P.BRACKET_FOOT_L,
        P.BRACKET_T,
        x - P.BRACKET_FOOT_W / 2.0,
        min(face_y - sy * P.BRACKET_T - sy * P.BRACKET_FOOT_L, face_y - sy * P.BRACKET_T),
        P.BASE_Z - P.BRACKET_T,
    )
    # vertical face, hanging down from the outboard edge of the foot
    face = _box(
        P.BRACKET_FOOT_W,
        P.BRACKET_T,
        P.BRACKET_FACE_H,
        x - P.BRACKET_FOOT_W / 2.0,
        min(face_y - sy * P.BRACKET_T, face_y),
        P.BASE_Z - P.BRACKET_FACE_H,
    )
    c = _corner(sx, sy)
    return [(f"bracket_{c}_foot", foot, COL["bracket"]),
            (f"bracket_{c}_face", face, COL["bracket"])]


def motor(sx: int, sy: int) -> list[tuple[str, cq.Solid, tuple]]:
    x = sx * P.WHEELBASE / 2.0
    y_in = sy * P.MOTOR_INBOARD_Y
    y_face = sy * (P.BRACKET_FACE_Y - P.BRACKET_T)
    body = _cyl_y(P.MOTOR_DIA / 2.0, min(y_in, y_face), P.MOTOR_LEN, x, P.AXLE_Z)
    shaft_len = P.MOTOR_SHAFT_LEN + 2.0
    shaft = _cyl_y(
        P.MOTOR_SHAFT_DIA / 2.0, min(y_face, y_face + sy * shaft_len), shaft_len, x, P.AXLE_Z
    )
    c = _corner(sx, sy)
    return [(f"motor_{c}", body, COL["motor"]), (f"shaft_{c}", shaft, COL["shaft"])]


def wheel(sx: int, sy: int) -> list[tuple[str, cq.Solid, tuple]]:
    x = sx * P.WHEELBASE / 2.0
    y_in = sy * (P.TRACK / 2.0 - P.WHEEL_WIDTH / 2.0)
    y0 = min(y_in, y_in + sy * P.WHEEL_WIDTH)
    tyre = _cyl_y(P.WHEEL_R, y0, P.WHEEL_WIDTH, x, P.AXLE_Z)
    hub = _cyl_y(P.WHEEL_R * 0.42, y0 - 1.0, P.WHEEL_WIDTH + 2.0, x, P.AXLE_Z)
    c = _corner(sx, sy)
    return [(f"wheel_{c}", tyre, COL[f"wheel_{P.WHEEL_HAND[(sx, sy)]}"]),
            (f"hub_{c}", hub, COL["hub"])]


def coupling(sx: int, sy: int) -> tuple[str, cq.Solid, tuple]:
    x = sx * P.WHEELBASE / 2.0
    y0 = min(sy * P.BRACKET_FACE_Y, sy * (P.TRACK / 2.0 - P.WHEEL_WIDTH / 2.0))
    return (f"coupling_{_corner(sx, sy)}",
            _cyl_y(6.0, y0, P.COUPLING_LEN, x, P.AXLE_Z), COL["coupling"])


def lidar() -> list[tuple[str, cq.Solid, tuple]]:
    x, y = P.LIDAR_MAST_POS
    mast = _cyl(5.0, P.UPPER_TOP_Z, P.MAST_LEN, x, y)
    base = _box(60.0, 58.0, 8.0, x - 30.0, y - 29.0, P.LIDAR_Z - 8.0)
    drum = _cyl(25.0, P.LIDAR_Z, 30.0, x, y)
    return [
        ("lidar_mast", mast, COL["lidar_mast"]),
        ("lidar_baseplate", base, COL["lidar_baseplate"]),
        ("lidar_c1", drum, COL["lidar_c1"]),
    ]


def _fuse(solids: list[cq.Solid]) -> cq.Solid:
    out = solids[0]
    for s in solids[1:]:
        out = out.fuse(s)
    return out


def pantilt_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Camera pan-tilt at neutral (pan 0, tilt level), HARDWARE.md 9.5.

    Visual model at the nominal MG90S / Camera Module 3 sizes in params.py
    (both VERIFY on samples). The pan servo body hangs through the deck
    window inside the pedestal skirt; modelled solids touch/overlap at
    the joints the way the shafts sit in the hubs elsewhere -- those are
    mates, not design gaps.
    """
    cx, cy = P.PANTILT_PAN_AXIS_X, 0.0  # pan axis at the slim case-top centre
    deck = P.CASE_TOP_Z                 # turret flange sits on the case
    flange_t = P.PANTILT_FLANGE_T
    f_l, f_w = P.PANTILT_FLANGE_L, P.PANTILT_FLANGE_W
    fx0, fy0 = cx - f_l / 2.0, cy - f_w / 2.0
    wzx, wzy = P.PANTILT_WELL_X / 2.0, P.PANTILT_WELL_Y / 2.0
    well_top = deck + P.PANTILT_WELL_TOP_DZ
    # --- turret pedestal: flange plate (strips around the servo body),
    # well walls up to the ear rails. The pan servo sits IN the well.
    pedestal = _fuse([
        _box(12.0, f_w, flange_t, fx0, fy0, deck),                    # west strip
        _box(12.0, f_w, flange_t, fx0 + f_l - 12.0, fy0, deck),       # east strip
        _box(f_l - 24.0, f_w / 2.0 - 8.0, flange_t, fx0 + 12.0,
             fy0 + f_w / 2.0 + 8.0, deck),                            # north strip
        _box(f_l - 24.0, f_w / 2.0 - 8.0, flange_t, fx0 + 12.0,
             fy0, deck),                                             # south strip
        _box(4.0, 2 * wzy, well_top - (deck + flange_t), cx + wzx - 4.0, cy - wzy, deck + flange_t),
        _box(4.0, 2 * wzy, well_top - (deck + flange_t), cx - wzx, cy - wzy, deck + flange_t),
        _box(2 * wzx - 8.0, 4.0, well_top - (deck + flange_t), cx - wzx + 4.0, cy + wzy - 4.0, deck + flange_t),
        _box(2 * wzx - 8.0, 4.0, well_top - (deck + flange_t), cx - wzx + 4.0, cy - wzy, deck + flange_t),
        _box(16.0, 18.0, 4.0, cx - 20.0, cy - 9.0, well_top - 5.0),    # ear rail W
        _box(16.0, 18.0, 4.0, cx + 4.0, cy - 9.0, well_top - 5.0),     # ear rail E
    ])
    # --- pan servo: body in the well on the case top, ears on the rails
    # at the well top, shaft + horn above the well rim.
    servo_pan = _fuse([
        _box(22.8, 12.2, 29.0, cx - 11.4, cy - 6.1, deck),
        _box(10.0, 12.2, 3.0, cx - 18.0, cy - 6.1, well_top - 1.0),   # ear W
        _box(10.0, 12.2, 3.0, cx + 8.0, cy - 6.1, well_top - 1.0),    # ear E
        _cyl(2.5, deck + 29.0, 4.0, cx, cy),                          # shaft stub
        _box(24.0, 12.0, 3.0, cx - 12.0, cy - 6.0, deck + 32.0),      # horn (top Z=320)
    ])
    # --- yoke (pan rotor): rear crossbar + side rails + cheeks, open bay.
    yb, yt = P.PANTILT_YOKE_PLATE_BOT_Z, P.PANTILT_YOKE_PLATE_TOP_Z
    yoke = _fuse([
        _box(20.0, 48.0, yt - yb, cx - 24.0, cy - 24.0, yb),          # crossbar
        _box(44.0, 8.0, yt - yb, cx - 24.0, cy + 16.0, yb),           # rail L
        _box(44.0, 8.0, yt - yb, cx - 24.0, cy - 24.0, yb),           # rail R
        _cyl(8.0, yt - 5.0, 5.0, cx, cy),                             # horn boss
        _box(28.0, 8.0, P.PANTILT_TILT_AXIS_Z + 6.0 - yt, cx - 8.0, cy + 16.0, yt),  # cheek L
        _box(28.0, 8.0, P.PANTILT_TILT_AXIS_Z + 6.0 - yt, cx - 8.0, cy - 24.0, yt),  # cheek R
        _cyl_y(7.0, cy + 16.0, 10.0, P.PANTILT_TILT_AXIS_X, P.PANTILT_TILT_AXIS_Z),
        _cyl_y(7.0, cy - 26.0, 10.0, P.PANTILT_TILT_AXIS_X, P.PANTILT_TILT_AXIS_Z),
    ])
    # --- tilt servo: body along Y from the right cheek, shaft + horn left.
    tx, tz = P.PANTILT_TILT_AXIS_X, P.PANTILT_TILT_AXIS_Z
    servo_tilt = _fuse([
        _box(22.8, 29.0, 12.2, tx - 11.4, cy - 20.0, tz - 6.1),
        _box(30.0, 2.0, 11.0, tx - 15.0, cy - 20.0, tz - 5.5),        # ear flange
        _cyl_y(2.5, cy + 9.0, 8.0, tx, tz),                           # shaft
        _box(32.0, 3.0, 4.0, tx - 16.0, cy + 11.0, tz - 2.0),         # horn
    ])
    # --- tilt arm: side plate to the tray back plate with board lips.
    bx = P.PANTILT_BOARD_X                       # board back face X = 141
    tray = _fuse([
        _box(P.PANTILT_TRAY_T, P.PANTILT_TRAY_W, P.PANTILT_TRAY_H,
             bx - 3.0, cy - P.PANTILT_TRAY_W / 2.0, tz - P.PANTILT_TRAY_H / 2.0),
        _box(21.0, P.PANTILT_ARM_T, 8.0, tx - 6.0, cy + 16.0, tz - 4.0),
        _box(2.5, P.PANTILT_TRAY_W, 2.0, bx, cy - 14.0, tz + 11.0),   # lip top
        _box(2.5, P.PANTILT_TRAY_W, 2.0, bx, cy - 14.0, tz - 13.0),   # lip bottom
        _box(2.5, 2.0, P.PANTILT_TRAY_H, bx, cy + 12.0, tz - 13.0),   # lip L
        _box(2.5, 2.0, P.PANTILT_TRAY_H, bx, cy - 14.0, tz - 13.0),   # lip R
    ])
    # --- camera: board in the tray pocket, housing + lens barrel ahead.
    camera = _fuse([
        _box(P.CAM_BOARD_T, P.CAM_BOARD_W, P.CAM_BOARD_H, bx,
             cy - P.CAM_BOARD_W / 2.0, tz - P.CAM_BOARD_H / 2.0),
        _box(P.CAM_LENS_HOUSE_D, 16.0, 16.0, bx + P.CAM_BOARD_T,
             cy - 8.0, tz - 8.0),
        _cyl_x(P.CAM_LENS_R, bx + P.CAM_BOARD_T + P.CAM_LENS_HOUSE_D,
               P.CAM_LENS_TIP_D, cy, tz),
    ])
    e = explode
    return [
        ("pantilt_pedestal", pedestal.translate(cq.Vector(0, 0, dz)), COL["pantilt_pedestal"]),
        ("mg90s_servo_pan", servo_pan.translate(cq.Vector(0, 0, dz + 0.25 * e)), COL["mg90s_servo"]),
        ("pantilt_yoke", yoke.translate(cq.Vector(0, 0, dz + 0.55 * e)), COL["pantilt_yoke"]),
        ("mg90s_servo_tilt", servo_tilt.translate(cq.Vector(0, -0.45 * e, dz + 0.55 * e)), COL["mg90s_servo"]),
        ("pantilt_tilt_arm", tray.translate(cq.Vector(0.5 * e, 0, dz + 0.55 * e)), COL["pantilt_tilt_arm"]),
        ("camera_3", camera.translate(cq.Vector(1.1 * e, 0, dz + 0.55 * e)), COL["camera_3"]),
    ]


def case_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Display case + everything inside it (HARDWARE.md 9.6/9.6.1).

    The printed shell is bezel + side/bottom/top walls forming an
    open-back box; the panel sits in the bezel window. Behind it
    (toward -X) hangs the PETG carrier frame: Pi 5 on standoff
    pillars with the NVMe pocket on the carrier's panel side, head
    UPS tray below the Pi, both bucks and the PCA9685 driver in
    pockets on the carrier rear face. The rear cover carries
    nothing. Speaker pods stand at the case-top corners, the mic
    pod hangs on the right wall. Cooler/cable volumes are reserves
    in params (CASE_STACK_NEED), not solids -- like the harness,
    they are space claims, checked in params.check()."""
    wz = P.DISPLAY_CENTRE_Z
    cz0, cz1 = P.CASE_BOTTOM_Z, P.CASE_TOP_Z
    wt = P.CASE_WALL_T
    shell = _fuse([
        _box(3.0, P.CASE_W, 21.5, P.CASE_FRONT_X - 3.0, -P.CASE_W / 2.0, wz + P.DISPLAY_ACTIVE_H / 2.0),  # bezel top
        _box(3.0, P.CASE_W, 21.5, P.CASE_FRONT_X - 3.0, -P.CASE_W / 2.0, cz0),                            # bezel bottom
        _box(3.0, 10.0, P.DISPLAY_ACTIVE_H, P.CASE_FRONT_X - 3.0, P.DISPLAY_ACTIVE_W / 2.0, wz - P.DISPLAY_ACTIVE_H / 2.0),
        _box(3.0, 10.0, P.DISPLAY_ACTIVE_H, P.CASE_FRONT_X - 3.0, -P.DISPLAY_ACTIVE_W / 2.0 - 10.0, wz - P.DISPLAY_ACTIVE_H / 2.0),
        _box(P.CASE_FRONT_X - 3.0 - P.CASE_BACK_X, wt, P.CASE_H, P.CASE_BACK_X, P.CASE_W / 2.0 - wt, cz0),   # wall L
        _box(P.CASE_FRONT_X - 3.0 - P.CASE_BACK_X, wt, P.CASE_H, P.CASE_BACK_X, -P.CASE_W / 2.0, cz0),      # wall R
        _box(P.CASE_FRONT_X - P.CASE_BACK_X, P.CASE_W, wt, P.CASE_BACK_X, -P.CASE_W / 2.0, cz0),            # bottom
        _box(P.CASE_FRONT_X - P.CASE_BACK_X, P.CASE_W, wt, P.CASE_BACK_X, -P.CASE_W / 2.0, cz1 - wt),       # top
    ])
    back = _box(wt, P.CASE_W, P.CASE_H, P.CASE_BACK_X, -P.CASE_W / 2.0, cz0)
    bx0, bx1 = P.DISPLAY_BACK_X, P.DISPLAY_FRONT_X
    body = _fuse([
        _box(bx1 - bx0, P.DISPLAY_BODY_W, P.DISPLAY_BODY_H, bx0,
             -P.DISPLAY_BODY_W / 2.0, wz - P.DISPLAY_BODY_H / 2.0),
        _box(bx1 - bx0, 14.0, 14.0, bx0, P.DISPLAY_PANEL_W / 2.0 - 14.0,
             wz + P.DISPLAY_PANEL_H / 2.0 - 14.0),
        _box(bx1 - bx0, 14.0, 14.0, bx0, -P.DISPLAY_PANEL_W / 2.0,
             wz + P.DISPLAY_PANEL_H / 2.0 - 14.0),
        _box(bx1 - bx0, 14.0, 14.0, bx0, P.DISPLAY_PANEL_W / 2.0 - 14.0,
             wz - P.DISPLAY_PANEL_H / 2.0),
        _box(bx1 - bx0, 14.0, 14.0, bx0, -P.DISPLAY_PANEL_W / 2.0,
             wz - P.DISPLAY_PANEL_H / 2.0),
        _box(5.0, 5.5, 16.0, bx0 + 1.0, -80.0, wz + 28.0),    # HDMI (inside case)
        _box(4.0, 4.5, 8.0, bx0 + 1.0, -79.0, wz + 8.0),     # Touch USB
        _box(4.0, 4.5, 8.0, bx0 + 1.0, -79.0, wz - 6.0),     # Power USB
        _box(4.0, 4.0, 8.0, bx0 + 1.0, -78.5, wz - 24.0),    # HP jack
        _box(4.0, 3.5, 16.0, bx0 + 1.0, -78.0, wz - 49.0),   # VGA mini-HDMI
        _box(3.5, 2.0, 58.0, bx0 + 2.0, P.DISPLAY_BODY_W / 2.0, wz - 29.0),  # buttons (slot in case wall, VERIFY)
        _box(5.0, 14.0, 4.0, bx0 + 1.0, -30.0, wz - P.DISPLAY_PANEL_H / 2.0),  # speaker header
    ])
    e = explode
    # --- carrier frame (PETG): perimeter rails + zone rail + Pi
    # standoff pillars + UPS tray lip. Visual stand-in for the
    # printed frame; pockets/tray walls are fused lips here.
    cx0 = P.CARRIER_REAR_X                      # 145: component face
    cz0 = P.CASE_BOTTOM_Z + 6.0                 # carrier bottom edge
    cz1 = cz0 + P.CARRIER_H                     # carrier top edge
    cy0 = -P.CARRIER_W / 2.0
    carrier = _fuse([
        _box(P.CARRIER_T, P.CARRIER_W, 12.0, cx0, cy0, cz1 - 12.0),       # top rail
        _box(P.CARRIER_T, P.CARRIER_W, 12.0, cx0, cy0, cz0),              # bottom rail
        _box(P.CARRIER_T, 12.0, P.CARRIER_H, cx0, cy0, cz0),              # side rail R
        _box(P.CARRIER_T, 12.0, P.CARRIER_H, cx0, P.CARRIER_W / 2.0 - 12.0, cz0),  # side rail L
        _box(P.CARRIER_T, P.CARRIER_W, 8.0, cx0, cy0,
             P.CASE_UPS_CENTRE_Z + 30.0),                                 # zone rail (UPS/Pi)
    ])
    for hy in (-1, 1):  # Pi standoff pillars on the Pi hole pattern
        for hz in (-1, 1):
            carrier = carrier.fuse(_box(
                cx0 - P.PI5_BOARD_X0, 8.0, 8.0, P.PI5_BOARD_X0,
                hy * P.PI5_HOLE_DX / 2.0 - 4.0,
                P.CASE_PI_CENTRE_Z + hz * P.PI5_HOLE_DY / 2.0 - 4.0))
    # UPS tray bottom lip (cells retainer is a strap, not modelled).
    carrier = carrier.fuse(_box(
        10.0, 100.0, 4.0, cx0 - 10.0, -50.0, P.CASE_UPS_CENTRE_Z - 32.0))
    nvme = _box(2.5, 80.0, 22.0, P.PI5_BOARD_X0 + 2.0, -40.0, P.CASE_PI_CENTRE_Z - 11.0)
    piboard = _box(1.6, 85.0, 56.0,
                   P.PI5_BOARD_X0 - 1.6, -42.5, P.CASE_PI_CENTRE_Z - 28.0)
    head_ups = _box(28.0, 93.0, 60.0, cx0 - 28.0, -46.5, P.CASE_UPS_CENTRE_Z - 30.0)
    bucks = [
        ("buck_6v", _box(P.BUCK_DEPTH_X, P.LAYOUT_BUCK_SIZE[1], P.LAYOUT_BUCK_SIZE[0],
                         cx0 - P.BUCK_DEPTH_X, P.CASE_BUCK_Y - P.LAYOUT_BUCK_SIZE[1] / 2.0,
                         P.CASE_UPS_CENTRE_Z - P.LAYOUT_BUCK_SIZE[0] / 2.0)),
        ("buck_5v1", _box(P.BUCK_DEPTH_X, P.LAYOUT_BUCK_SIZE[1], P.LAYOUT_BUCK_SIZE[0],
                          cx0 - P.BUCK_DEPTH_X, -P.CASE_BUCK_Y - P.LAYOUT_BUCK_SIZE[1] / 2.0,
                          P.CASE_UPS_CENTRE_Z - P.LAYOUT_BUCK_SIZE[0] / 2.0)),
    ]
    pca = _box(P.PCA9685_SIZE[2], P.PCA9685_SIZE[1], P.PCA9685_SIZE[0],
               cx0 - P.PCA9685_SIZE[2], P.PCA9685_Y - P.PCA9685_SIZE[1] / 2.0,
               P.CASE_PI_CENTRE_Z - P.PCA9685_SIZE[0] / 2.0)
    out: list[tuple[str, cq.Solid, tuple]] = [
        ("display_case", shell.translate(cq.Vector(0, 0, dz)), COL["display_case"]),
        ("display_case_back", back.translate(cq.Vector(-0.9 * e, 0, dz)), COL["display_case_back"]),
        ("display_lcd", body.translate(cq.Vector(0.9 * e, 0, dz)), COL["display_lcd"]),
    ]
    screen = _box(0.5, P.DISPLAY_ACTIVE_W, P.DISPLAY_ACTIVE_H, bx1,
                  -P.DISPLAY_ACTIVE_W / 2.0, wz - P.DISPLAY_ACTIVE_H / 2.0)
    out.append(("display_lcd_screen", screen.translate(cq.Vector(1.25 * e, 0, dz)),
                (0.35, 0.55, 0.75)))
    out.append(("carrier_plate", carrier.translate(cq.Vector(-0.35 * e, 0, dz)), COL["carrier_plate"]))
    out.append(("nvme_ssd", nvme.translate(cq.Vector(-0.22 * e, 0, dz)), COL["nvme_ssd"]))
    out.append(("pi5_board", piboard.translate(cq.Vector(-0.55 * e, 0, dz)), COL["pi5_board"]))
    out.append(("head_ups", head_ups.translate(cq.Vector(-0.5 * e, 0, dz)), COL["head_ups"]))
    out.append(("pca9685", pca.translate(cq.Vector(-0.65 * e, 0, dz)), COL["pca9685"]))
    for pid, solid in bucks:
        out.append((pid, solid.translate(cq.Vector(-0.8 * e, 0, dz)), COL[pid]))
    # --- speaker pods + drivers standing at the case-top corners,
    # faces forward (+X); clear of the pan-tilt sweep (params check).
    for side, sy in (("L", 1), ("R", -1)):
        yc = sy * P.SPEAKER_Y
        pod = _fuse([
            _box(P.SPEAKER_T + 8.0, P.SPEAKER_W + 6.0, 5.0,
                 P.SPEAKER_X - (P.SPEAKER_T + 8.0) / 2.0, yc - (P.SPEAKER_W + 6.0) / 2.0,
                 P.CASE_TOP_Z),
            _box(4.0, P.SPEAKER_W + 6.0, P.SPEAKER_L + 6.0,
                 P.SPEAKER_X - P.SPEAKER_T / 2.0 - 4.0, yc - (P.SPEAKER_W + 6.0) / 2.0,
                 P.CASE_TOP_Z),
        ])
        driver = _box(P.SPEAKER_T, P.SPEAKER_W, P.SPEAKER_L,
                      P.SPEAKER_X - P.SPEAKER_T / 2.0, yc - P.SPEAKER_W / 2.0,
                      P.CASE_TOP_Z + 5.0)
        out.append((f"speaker_pod_{side}",
                    pod.translate(cq.Vector(0, sy * 0.3 * e, dz)), COL["speaker_pod"]))
        out.append((f"speaker_driver_{side}",
                    driver.translate(cq.Vector(0.3 * e, sy * 0.3 * e, dz)), COL["speaker_driver"]))
    # --- mic pod + INMP441 module on the case RIGHT wall (-Y),
    # near the top front corner, port facing front-right.
    mic_z = P.CASE_TOP_Z - P.MIC_POD_Z_DZ
    mic_pod = _box(26.0, 8.0, 26.0, P.SPEAKER_X - 13.0, -P.CASE_W / 2.0 - 8.0, mic_z - 13.0)
    mic_mod = _box(P.MIC_MODULE[2], P.MIC_MODULE[1], P.MIC_MODULE[0],
                   P.SPEAKER_X - P.MIC_MODULE[2] / 2.0, -P.CASE_W / 2.0 - 4.0,
                   mic_z - P.MIC_MODULE[0] / 2.0)
    out.append(("mic_pod", mic_pod.translate(cq.Vector(0, -0.3 * e, dz)), COL["mic_pod"]))
    out.append(("mic_inmp441", mic_mod.translate(cq.Vector(0, -0.45 * e, dz)), COL["mic_inmp441"]))
    return out


def mount_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Short dovetail shoe + chassis receiver (HARDWARE.md 9.6.1).

    The receiver (flange + two cheeks forming a centre groove + front
    stop) bolts to the deck grid at the front of the upper deck and
    holds the case at a fixed vertical angle. The case-bottom shoe
    (shoulder + centre fin) slides front-to-back into it; the stop
    sets the position and one thumb screw locks. The same shoe mates
    the table dock receiver later. No stand plate, no long rails.
    The umbilical cable itself is not modelled (like the harness);
    its deck socket block sits just behind the receiver and the head
    inlet on the case rear-bottom face."""
    out: list[tuple[str, cq.Solid, tuple]] = []
    deck = P.UPPER_TOP_Z
    recv_x0 = 150.0 - P.MOUNT_RECEIVER_L          # front flush with deck edge
    cheek_w = (P.MOUNT_RECEIVER_W - P.MOUNT_GROOVE_W) / 2.0
    receiver = _fuse([
        _box(150.0 - P.MOUNT_FLANGE_X0, P.MOUNT_RECEIVER_W, 3.0,
             P.MOUNT_FLANGE_X0, -P.MOUNT_RECEIVER_W / 2.0, deck),
        _box(P.MOUNT_RECEIVER_L, cheek_w, P.MOUNT_RECEIVER_H - 3.0,
             recv_x0, P.MOUNT_GROOVE_W / 2.0, deck + 3.0),
        _box(P.MOUNT_RECEIVER_L, cheek_w, P.MOUNT_RECEIVER_H - 3.0,
             recv_x0, -P.MOUNT_RECEIVER_W / 2.0, deck + 3.0),
        _box(6.0, P.MOUNT_RECEIVER_W, P.MOUNT_RECEIVER_H,
             150.0 - 6.0, -P.MOUNT_RECEIVER_W / 2.0, deck),  # front stop cap
    ])
    out.append(("head_mount_receiver",
                receiver.translate(cq.Vector(0, 0, dz)), COL["head_mount_receiver"]))
    shoe_x0 = P.CASE_BACK_X + 4.0                 # 114: under the slim case
    shoe = _fuse([
        _box(P.MOUNT_SHOE_L, P.MOUNT_SHOE_W, P.MOUNT_SHOE_T,
             shoe_x0, -P.MOUNT_SHOE_W / 2.0, P.CASE_BOTTOM_Z - P.MOUNT_SHOE_T),
        _box(P.MOUNT_SHOE_L - 12.0, P.MOUNT_FIN_W, P.MOUNT_FIN_DROP,
             shoe_x0 + 6.0, -P.MOUNT_FIN_W / 2.0,
             P.CASE_BOTTOM_Z - P.MOUNT_SHOE_T - P.MOUNT_FIN_DROP),
    ])
    out.append(("head_mount_shoe",
                shoe.translate(cq.Vector(0, 0, dz - 0.15 * explode)), COL["head_mount_shoe"]))
    lx, ly = P.MOUNT_LOCK_POS
    screw = _fuse([
        _cyl(9.0, P.CASE_BOTTOM_Z, 8.0, lx, ly),                       # thumb knob
        _cyl(1.5, deck + 3.0, P.CASE_BOTTOM_Z - deck - 2.0, lx, ly),   # shaft
    ])
    out.append(("head_dock_screw",
                screw.translate(cq.Vector(0, 0, dz + 0.3 * explode)), COL["head_dock"]))
    # Umbilical: deck socket block behind the receiver + head inlet
    # on the case rear-bottom face (GX12 pair, pinout in HARDWARE 9.6.1).
    deck_sock = _box(26.0, 28.0, 14.0, recv_x0 - 34.0, -14.0, deck)
    out.append(("head_dock_socketdeck", deck_sock.translate(cq.Vector(0, 0, dz)), COL["head_dock"]))
    inlet = _box(12.0, 20.0, 8.0, P.CASE_BACK_X - 12.0, -10.0, P.CASE_BOTTOM_Z + 2.0)
    out.append(("head_dock_inlet", inlet.translate(cq.Vector(0, 0, dz)), COL["head_dock"]))
    return out


def electronics(z_offset: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Block models of the boards, so clearances are visible.

    Positions/sizes are the paper layout in HARDWARE.md 9.10 (params.py
    LAYOUT_*); heights of the BTS7960 heatsink and bucks are VERIFY on the
    bench samples.
    """
    # Pi stack, NVMe, head UPS and bucks all moved into the display
    # case (case_parts). What remains here is the robot-side boards:
    # the robot UPS under the deck (centre (30,0), as before), ESP32,
    # IMU and motor drivers between the decks.
    cx, cy = 30.0, 0.0
    out = [
        (
            "ups_module",
            _box(UPS[0], UPS[1], UPS[2], cx - UPS[0] / 2, cy - UPS[1] / 2,
                 P.UPPER_Z - UPS[2] - 4.0 + z_offset),
            COL["ups_module"],
        ),
    ]
    # ESP32-S3 carrier on the base plate, rear centre; IMU rides on it.
    ex, ey = P.LAYOUT_ESP32_POS
    ew, ed = P.LAYOUT_ESP32_SIZE
    out.append((
        "esp32_carrier",
        _box(ew, ed, 12.0, ex - ew / 2, ey - ed / 2, P.BASE_TOP_Z + 6.0 + z_offset),
        COL["esp32_carrier"],
    ))
    ix, iy = P.LAYOUT_IMU_POS
    iw, id_ = P.LAYOUT_IMU_SIZE
    out.append((
        "imu",
        _box(iw, id_, 3.0, ix - iw / 2, iy - id_ / 2,
             P.BASE_TOP_Z + 6.0 + 12.0 + z_offset),
        COL["imu"],
    ))
    # One BTS7960 tray per corner, heatsink up.
    bw, bd = P.LAYOUT_BTS_SIZE
    for bx, by in P.LAYOUT_BTS_CENTRES:
        corner = _corner(1 if bx > 0 else -1, 1 if by > 0 else -1)
        out.append((
            f"bts7960_{corner}",
            _box(bw, bd, 35.0, bx - bw / 2, by - bd / 2, P.BASE_TOP_Z + 6.0 + z_offset),
            COL["bts7960"],
        ))
    return out


def _dock_parts() -> list[tuple[str, cq.Solid, tuple]]:
    """Dock bracket + pogo pins (HARDWARE.md section 10).

    The bracket is one printed PETG wrap: two bolt ears lying on the base
    plate top over the (135, +/-25) holes, joined by a front face hanging
    just clear of the plate's front edge. The gap between the ears leaves
    the charge inlet at (125, 0) exposed. The ears/front face are fused
    here into the single `dock_bracket` solid of the STEP tree.

    PETG insulates -- the bracket carries no current. The metal pogo pins
    are separate bought solids passing through the front face; their wire
    tails (not modelled, like every other wire) run to the fused charger
    input only.
    """
    ear_front_x = P.DOCK_FACE_OUTER_X
    ear_dx = ear_front_x - P.DOCK_BRACKET_REAR_X
    bracket = None
    for _bx, by in P.DOCK_BRACKET_POS:
        ear = _box(
            ear_dx, P.DOCK_EAR_W, P.DOCK_TOP_T,
            P.DOCK_BRACKET_REAR_X, by - P.DOCK_EAR_W / 2.0, P.BASE_TOP_Z,
        )
        bracket = ear if bracket is None else bracket.fuse(ear)
    face_h = (P.BASE_TOP_Z + P.DOCK_TOP_T) - P.DOCK_FACE_BOTTOM_Z
    face = _box(
        P.DOCK_FACE_T, P.DOCK_FACE_W, face_h,
        P.DOCK_FACE_INNER_X, -P.DOCK_FACE_W / 2.0, P.DOCK_FACE_BOTTOM_Z,
    )
    bracket = bracket.fuse(face)
    out: list[tuple[str, cq.Solid, tuple]] = [
        ("dock_bracket", bracket, COL["dock_bracket"]),
    ]
    # Pin tails start just behind the front face; tips protrude past it.
    tail_x = P.DOCK_FACE_INNER_X - 2.0
    for side, sy in (("left", 1), ("right", -1)):
        y = sy * P.DOCK_PIN_PITCH / 2.0
        pin = _cyl_x(
            P.DOCK_PIN_D / 2.0, tail_x, P.DOCK_PIN_TIP_X - tail_x,
            y, P.DOCK_PIN_Z,
        )
        out.append((f"dock_pogo_pin_{side}", pin, COL["dock_pogo_pin"]))
    return out


def operator_parts(upper_dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Panel hardware on the plates: e-stop, charge inlet, dock.
    (Speakers/mic now live in the head case -- see case_parts.)"""
    ex, ey = P.ESTOP_POS
    cx_, cy_ = P.CHARGE_INLET_POS
    return [
        ("estop_switch",
         _cyl(P.ESTOP_HOLE_D / 2.0, P.UPPER_TOP_Z + upper_dz, 8.0, ex, ey),
         COL["estop_switch"]),
        ("charge_inlet",
         _cyl(P.CHARGE_INLET_D / 2.0, P.BASE_TOP_Z, 6.0, cx_, cy_),
         COL["charge_inlet"]),
    ] + _dock_parts()


def parts(explode: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Every solid in the assembly, in the order you would build it."""
    base, upper = G.plates()
    dz = explode
    out = explode * 0.9

    ps: list[tuple[str, cq.Solid, tuple]] = [
        ("base_plate", plate(base, P.BASE_Z), COL["base_plate"]),
        ("upper_plate", plate(upper, P.UPPER_Z + dz), COL["upper_plate"]),
    ]

    for x, y in P.STANDOFF_POS:
        ps.append(
            (
                f"standoff_{x:+.0f}_{y:+.0f}",
                _cyl(2.5, P.BASE_TOP_Z + dz, P.DECK_GAP, x, y),
                COL["standoff"],
            )
        )

    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.extend(bracket(sx, sy))
            ps.extend(motor(sx, sy))
            ps.append(coupling(sx, sy))
            # Wheels carry their mecanum hand in the name (wheel_FL_L) so
            # the STEP file itself encodes the X-configuration.
            hand = P.WHEEL_HAND[(sx, sy)]
            for name, solid, color in wheel(sx, sy):
                if name.startswith("wheel_"):
                    name = f"{name}_{hand}"
                ps.append((name, solid.translate(cq.Vector(0, sy * out, 0)), color))

    for name, solid, color in lidar():
        ps.append((name, solid.translate(cq.Vector(0, 0, dz)), color))
    ps.extend(pantilt_parts(explode, dz))
    ps.extend(case_parts(explode, dz))
    ps.extend(mount_parts(explode, dz))
    for name, solid, color in electronics():
        ps.append((name, solid.translate(cq.Vector(0, 0, dz)), color))
    ps.extend(operator_parts(dz))

    return ps


def assembly(ps: list[tuple[str, cq.Solid, tuple]]) -> cq.Assembly:
    """Assembly whose child names ARE the part names (no numeric suffixes):
    the STEP tree reads wheel_FL_L / bts7960_FR / motor_RL directly."""
    names = [n for n, _, _ in ps]
    if len(names) != len(set(names)):
        dupes = sorted({n for n in names if names.count(n) > 1})
        raise ValueError(f"duplicate part names in assembly: {dupes}")
    a = cq.Assembly(name="chassis")
    for name, solid, color in ps:
        a.add(solid, name=name, color=cq.Color(*color))
    return a


# --------------------------------------------------------------------------
def verify_step_names(path: str, expected: set[str]) -> None:
    """Reload the exported STEP (cq.Assembly.load) and check every part name
    survived, so an importer shows wheel_FL_L / motor_RR / ... instead of
    anonymous solids."""
    loaded = cq.Assembly.load(path)
    got = {c.name for c in loaded.children}
    missing = expected - got
    if missing:
        raise RuntimeError(f"STEP lost part names on round-trip: {sorted(missing)}")
    print(f"STEP name check OK ({len(got)} parts)")


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    explode = 90.0 if "--explode" in sys.argv else 0.0

    ps = parts(0.0)
    assy = assembly(ps)
    step_path = os.path.join(OUT, "assembly.step")
    assy.save(step_path)
    verify_step_names(step_path, {n for n, _, _ in ps})
    cq.exporters.export(assy.toCompound(), os.path.join(OUT, "assembly.stl"))

    if explode:
        assembly(parts(explode)).save(os.path.join(OUT, "assembly_exploded.step"))

    for name in sorted(os.listdir(OUT)):
        path = os.path.join(OUT, name)
        print(f"{os.path.getsize(path):9d}  {name}")


if __name__ == "__main__":
    main()
