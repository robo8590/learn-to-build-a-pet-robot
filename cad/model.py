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

# Stand-in blocks so the assembly reads correctly.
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


def _fuse(solids: list[cq.Solid]) -> cq.Solid:
    out = solids[0]
    for s in solids[1:]:
        out = out.fuse(s)
    return out


def pod_base_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Printable pod_base stand (160 x 184 x 56 mm) housing Pi 5, UPS 3S,
    1x speaker, INMP441 mic, Bus Servo Adapter (A), and audio amp.

    Sits on the rover upper_plate (Z=132..188) bolted to POD_BASE_BOLTS,
    or standalone on a desk. No buck converters: UPS 3S directly feeds 5V/5A
    to Pi+LCD and 12V 3S to the STS3215 C018 servo bus.
    """
    cx = P.POD_BASE_CENTRE_X
    wt = P.POD_BASE_WALL_T
    L, W, H = P.POD_BASE_L, P.POD_BASE_W, P.POD_BASE_H
    x0, y0, z0 = cx - L / 2.0, -W / 2.0, P.POD_BASE_BOTTOM_Z
    lid_z0 = z0 + H - wt

    # Open-top shell (bottom plate + 4 perimeter walls + 4 rover-docking tabs).
    floor = _box(L, W, wt, x0, y0, z0)
    wall_f = _box(wt, W, H - wt, x0 + L - wt, y0, z0 + wt)
    wall_b = _box(wt, W, H - wt, x0, y0, z0 + wt)
    wall_l = _box(L - 2 * wt, wt, H - wt, x0 + wt, y0 + W - wt, z0 + wt)
    wall_r = _box(L - 2 * wt, wt, H - wt, x0 + wt, y0, z0 + wt)
    shell = _fuse([floor, wall_f, wall_b, wall_l, wall_r])
    for bx, by in P.POD_BASE_BOLTS:
        tab = _box(16.0, 14.0, wt, bx - 8.0, by - 7.0, z0)
        shell = shell.fuse(tab)

    # Cut front speaker grille slot + mic port + rear Pi port window.
    sx, sy = P.POD_SPEAKER_LOCAL
    mx, my = P.POD_MIC_LOCAL
    px, py = P.POD_PI5_LOCAL
    cutters = [
        _box(wt + 2.0, P.SPEAKER_L - 10.0, P.SPEAKER_T - 4.0,
             x0 + L - wt - 1.0, sy - (P.SPEAKER_L - 10.0) / 2.0, z0 + wt + 2.0),
        _cyl_x(5.0, x0 + L - wt - 1.0, wt + 2.0, my, z0 + wt + 23.0),
        _box(wt + 2.0, P.POD_PI5_SIZE[1] - 6.0, 18.0,
             x0 - 1.0, py - (P.POD_PI5_SIZE[1] - 6.0) / 2.0, z0 + wt + 4.0),
    ]
    shell = shell.cut(cq.Compound.makeCompound(cutters))

    # Top lid with central cable pass-through under the display mast, the
    # SHARED universal dock pattern (bolt inserts + dowels centred on
    # DISPLAY_MAST_X — display and arm modules dock here, time-shared),
    # and the flush dock connector panel at the pattern's +X side.
    lid = _box(L, W, wt, x0, y0, lid_z0)
    lid = lid.cut(_cyl(12.0, lid_z0 - 1.0, wt + 2.0, P.DISPLAY_MAST_X, 0.0))
    for ix, iy in P.ARM_DOCK_LID_INSERT_POS:
        lid = lid.fuse(_cyl(5.0, lid_z0 + wt, 2.0, ix, iy))
    for ix, iy in P.ARM_DOCK_LID_DOWEL_POS:
        lid = lid.fuse(_cyl(3.0, lid_z0 + wt, 2.0, ix, iy))
    lid = lid.fuse(_box(P.DOCK_CONNECTOR_DX1 - P.DOCK_CONNECTOR_DX0, 40.0, 4.0,
                        P.DISPLAY_MAST_X + P.DOCK_CONNECTOR_DX0, -20.0, lid_z0 + wt))

    # Internal components (placed inside cavity at z_in = z0 + wt).
    z_in = z0 + wt
    ux, uy = P.POD_UPS_LOCAL
    uw, ud, uh = P.POD_UPS_SIZE
    pod_ups = _box(uw, ud, uh, cx + ux - uw / 2.0, uy - ud / 2.0, z_in)

    pw, pd, ph = P.POD_PI5_SIZE
    nvme = _box(80.0, 22.0, 2.5, cx + px - 40.0, py - 11.0, z_in + 1.0)
    pi5 = _box(pw, pd, 1.6, cx + px - pw / 2.0, py - pd / 2.0, z_in + 4.5)
    # Cooler represented fused onto Pi for clean envelope, leaving NVMe distinct.
    pi5 = pi5.fuse(_box(64.0, 48.0, 16.0, cx + px - 32.0, py - 24.0, z_in + 6.1))

    ax, ay = P.SERVO_ADAPTER_LOCAL
    aw, ad, ah = P.SERVO_ADAPTER_SIZE
    servo_adapter = _box(aw, ad, ah, cx + ax - aw / 2.0, ay - ad / 2.0, z_in)

    ampx, ampy = P.AUDIO_AMP_LOCAL
    ampw, ampd, amph = P.AUDIO_AMP_SIZE
    audio_amp = _box(ampw, ampd, amph, cx + ampx - ampw / 2.0, ampy - ampd / 2.0, z_in)

    speaker = _box(P.SPEAKER_W, P.SPEAKER_L, P.SPEAKER_T,
                   cx + sx - P.SPEAKER_W / 2.0, sy - P.SPEAKER_L / 2.0, z_in)
    mic = _box(P.MIC_MODULE[2], P.MIC_MODULE[1], P.MIC_MODULE[0],
               cx + mx - P.MIC_MODULE[2] / 2.0, my - P.MIC_MODULE[1] / 2.0, z_in + 14.0)

    e = explode
    return [
        ("pod_base_shell", shell.translate(cq.Vector(0, 0, dz)), COL["pod_base_shell"]),
        ("pod_base_lid", lid.translate(cq.Vector(0, 0, dz + 0.45 * e)), COL["pod_base_lid"]),
        ("pod_ups", pod_ups.translate(cq.Vector(0, -0.25 * e, dz + 0.15 * e)), COL["pod_ups"]),
        ("nvme_ssd", nvme.translate(cq.Vector(0, 0.25 * e, dz + 0.10 * e)), COL["nvme_ssd"]),
        ("pi5_board", pi5.translate(cq.Vector(0, 0.25 * e, dz + 0.22 * e)), COL["pi5_board"]),
        ("servo_bus_adapter", servo_adapter.translate(cq.Vector(0, 0, dz + 0.18 * e)), COL["servo_bus_adapter"]),
        ("audio_amp", audio_amp.translate(cq.Vector(0, 0, dz + 0.18 * e)), COL["audio_amp"]),
        ("speaker_driver", speaker.translate(cq.Vector(0.25 * e, -0.15 * e, dz + 0.15 * e)), COL["speaker_driver"]),
        ("mic_inmp441", mic.translate(cq.Vector(0.30 * e, 0.15 * e, dz + 0.15 * e)), COL["mic_inmp441"]),
    ]


def _sts3215_box(cx: float, cy: float, cz: float, axis: str = "Z") -> cq.Solid:
    """Visual block for a 12V STS3215 C018 servo (45.2 x 24.7 x 35.0 mm)."""
    L, W, H = P.STS3215_BODY
    if axis == "Z":
        return _box(L, W, H, cx - L / 2.0, cy - W / 2.0, cz - H / 2.0)
    if axis == "Y":
        return _box(L, H, W, cx - L / 2.0, cy - H / 2.0, cz - W / 2.0)
    return _box(H, W, L, cx - H / 2.0, cy - W / 2.0, cz - L / 2.0)


def _link_bar(p0: tuple[float, float, float], p1: tuple[float, float, float],
              width: float = 28.0, thick: float = 22.0) -> cq.Solid:
    """Structural link beam connecting two 3D joint centres in the XZ plane."""
    import math
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dz = x1 - x0, z1 - z0
    length = math.hypot(dx, dz)
    ang = math.degrees(math.atan2(dx, dz))  # angle from +Z toward +X
    bar = _box(thick, width, length, -thick / 2.0, -width / 2.0, 0.0)
    bar = bar.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ang)
    return bar.translate(cq.Vector(x0, (y0 + y1) / 2.0, z0))


def so101_arm_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """6-DOF SO-ARM101 follower, deck-mounted in front of the pod.

    Standard Rotation_Pitch turret (the display lives on its own mast now).
    The modelled pose is the PARKED fold: elbow back over the pod, forearm
    forward, whole arm below the decoupled display's bottom edge.
    """
    import math

    ax = P.SO101_BASE_X
    z_base0 = P.SO101_BASE_BOTTOM_Z
    z_base1 = P.SO101_BASE_TOP_Z
    e = explode

    # 1. Dock plate (fused under the base; same universal pattern mates the
    #    deck dock shown here or the shared pod-lid dock in table mode) +
    #    SO-ARM101 Base (base_so101_v2 + base_motor_holder_so101_v1)
    base = _fuse([
        _box(P.ARM_DOCK_PLATE_L, P.ARM_DOCK_PLATE_W, P.DOCK_PLATE_T,
             P.ARM_DOCK_DECK_X + P.ARM_DOCK_PLATE_DX, -P.ARM_DOCK_PLATE_W / 2.0, z_base0),
        _box(P.SO101_BASE_L, P.SO101_BASE_W, 8.0, ax - P.SO101_BASE_L / 2.0, -P.SO101_BASE_W / 2.0,
             z_base0 + P.DOCK_PLATE_T),
        _cyl(38.0, z_base0 + P.DOCK_PLATE_T + 8.0, P.SO101_BASE_H - P.DOCK_PLATE_T - 8.0, ax, 0.0),
    ])
    servo_pan = _sts3215_box(ax, 0.0, z_base1 - 24.0, "Z")

    # 2. Standard Rotation_Pitch turret: pan rotor + shoulder-lift cheeks
    #    around (SO101_SHOULDER_X, SO101_SHOULDER_Z). No display cradle.
    sx, sz = P.SO101_SHOULDER_X, P.SO101_SHOULDER_Z
    rot_pitch = _fuse([
        _cyl(34.0, z_base1, 14.0, ax, 0.0),
        _box(48.0, 44.0, 46.0, ax - 28.0, -22.0, z_base1 + 14.0),
    ])
    servo_shoulder = _sts3215_box(sx, 0.0, sz, "Y")

    # 3. Upper arm, Lower arm, Wrist, Gripper (parked fold, below display)
    a1 = math.radians(P.SO101_PARK_A1_DEG)  # upper arm folds back (-X) over the pod
    elbow = (sx + P.SO101_UPPER_ARM_LEN * math.sin(a1),
             0.0,
             sz + P.SO101_UPPER_ARM_LEN * math.cos(a1))
    a2 = math.radians(P.SO101_PARK_A2_DEG)  # lower arm folds forward, roughly horizontal
    wrist = (elbow[0] + P.SO101_LOWER_ARM_LEN * math.sin(a2),
             0.0,
             elbow[2] + P.SO101_LOWER_ARM_LEN * math.cos(a2))
    wrist_tip = (wrist[0] + P.SO101_WRIST_LEN, 0.0, wrist[2])

    upper_arm = _fuse([
        _link_bar((sx, 0.0, sz), elbow, width=30.0, thick=24.0),
        _cyl_y(16.0, -16.0, 32.0, sx, sz),
    ])
    servo_elbow = _sts3215_box(elbow[0], 0.0, elbow[2], "Y")

    lower_arm = _fuse([
        _link_bar(elbow, wrist, width=28.0, thick=22.0),
        _cyl_y(15.0, -15.0, 30.0, elbow[0], elbow[2]),
    ])
    servo_wrist_pitch = _sts3215_box(wrist[0], 0.0, wrist[2], "Y")

    wrist_link = _box(P.SO101_WRIST_LEN, 28.0, 26.0, wrist[0], -14.0, wrist[2] - 13.0)
    servo_wrist_roll = _sts3215_box(wrist[0] + 32.0, 0.0, wrist[2], "X")

    # Wrist RGB camera saddle + module on top of the wrist link, lens +X
    wrist_cam_mount = _box(P.WRIST_CAM_MOUNT_D, P.WRIST_CAM_MOUNT_W, P.WRIST_CAM_MOUNT_H,
                           wrist[0] + 12.0, -P.WRIST_CAM_MOUNT_W / 2.0, wrist[2] + 13.0)
    wrist_camera = _fuse([
        _box(P.WRIST_CAM_BODY_D, P.WRIST_CAM_BODY_W, P.WRIST_CAM_BODY_H,
             wrist[0] + 15.0, -P.WRIST_CAM_BODY_W / 2.0, wrist[2] + 13.0 + P.WRIST_CAM_MOUNT_H),
        _cyl_x(P.WRIST_CAM_LENS_R, wrist[0] + 15.0 + P.WRIST_CAM_BODY_D, P.WRIST_CAM_LENS_D,
               0.0, wrist[2] + 13.0 + P.WRIST_CAM_MOUNT_H + P.WRIST_CAM_BODY_H / 2.0),
    ])

    gx = wrist_tip[0]
    gz = wrist_tip[2]
    gripper = _fuse([
        _box(22.0, 30.0, 28.0, gx, -15.0, gz - 14.0),
        _box(P.SO101_GRIPPER_LEN - 22.0, 8.0, 12.0, gx + 22.0, 7.0, gz - 6.0),
        _box(P.SO101_GRIPPER_LEN - 22.0, 8.0, 12.0, gx + 22.0, -15.0, gz - 6.0),
    ])
    servo_gripper = _sts3215_box(gx + 10.0, 0.0, gz + 8.0, "Z")

    return [
        ("so101_base", base.translate(cq.Vector(0, 0, dz + 0.50 * e)), COL["so101_base"]),
        ("sts3215_servo_1_pan", servo_pan.translate(cq.Vector(0, 0, dz + 0.60 * e)), COL["sts3215_servo"]),
        ("so101_rotation_pitch", rot_pitch.translate(cq.Vector(0, 0, dz + 0.80 * e)), COL["so101_rotation_pitch"]),
        ("sts3215_servo_2_shoulder", servo_shoulder.translate(cq.Vector(0, 0, dz + 0.90 * e)), COL["sts3215_servo"]),
        ("so101_upper_arm", upper_arm.translate(cq.Vector(-0.15 * e, 0, dz + 1.00 * e)), COL["so101_upper_arm"]),
        ("sts3215_servo_3_elbow", servo_elbow.translate(cq.Vector(-0.15 * e, 0, dz + 1.10 * e)), COL["sts3215_servo"]),
        ("so101_lower_arm", lower_arm.translate(cq.Vector(0.10 * e, 0, dz + 1.15 * e)), COL["so101_lower_arm"]),
        ("sts3215_servo_4_wrist_pitch", servo_wrist_pitch.translate(cq.Vector(0.15 * e, 0, dz + 1.25 * e)), COL["sts3215_servo"]),
        ("so101_wrist", wrist_link.translate(cq.Vector(0.35 * e, 0, dz + 1.25 * e)), COL["so101_wrist"]),
        ("sts3215_servo_5_wrist_roll", servo_wrist_roll.translate(cq.Vector(0.45 * e, 0, dz + 1.25 * e)), COL["sts3215_servo"]),
        ("wrist_camera_mount", wrist_cam_mount.translate(cq.Vector(0.35 * e, 0, dz + 1.25 * e)), COL["wrist_camera_mount"]),
        ("wrist_camera", wrist_camera.translate(cq.Vector(0.45 * e, 0, dz + 1.25 * e)), COL["wrist_camera"]),
        ("so101_gripper", gripper.translate(cq.Vector(0.65 * e, 0, dz + 1.25 * e)), COL["so101_gripper"]),
        ("sts3215_servo_6_gripper", servo_gripper.translate(cq.Vector(0.70 * e, 0, dz + 1.30 * e)), COL["sts3215_servo"]),
    ]


def display_mast_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Decoupled display module on the pod-lid dock: flange, ID8 pan servo,
    rotating mast post, ID7 tilt servo, VESA bracket, display, top rail
    with RGB-D + good RGB cameras."""
    e = explode
    tx, tz = P.DISPLAY_TILT_AXIS_X, P.DISPLAY_TILT_AXIS_Z
    hx0, hx1 = P.DISPLAY_HOUSING_BACK_X, P.DISPLAY_HOUSING_FRONT_X
    wt = P.DISPLAY_HOUSING_WALL_T
    hw, hh = P.DISPLAY_HOUSING_W, P.DISPLAY_HOUSING_H
    wz = P.DISPLAY_CENTRE_Z
    mx = P.DISPLAY_MAST_X
    z_lid = P.POD_BASE_TOP_Z

    # 0a. Standard module dock plate (104x104, same as the arm module's)
    #     on the lid + puck + connector block on the plate's +X area
    #     (blind-mate 12 V / servo-bus / dock-ID pins live in the block).
    dock_plate = _fuse([
        _box(P.DISPLAY_DOCK_PLATE_L, P.DISPLAY_DOCK_PLATE_W, P.DOCK_PLATE_T,
             mx + P.DISPLAY_DOCK_PLATE_DX, -P.DISPLAY_DOCK_PLATE_W / 2.0, z_lid),
        _cyl(34.0, z_lid + P.DOCK_PLATE_T, 6.0, mx, 0.0),
        _box(P.DOCK_CONNECTOR_DX1 - P.DOCK_CONNECTOR_DX0, 40.0, 6.0,
             mx + P.DOCK_CONNECTOR_DX0, -20.0, z_lid + P.DOCK_PLATE_T),
    ])
    # ID8 pan servo (Z axis) on the flange; its top carries the rotating post.
    servo_disp_pan = _sts3215_box(mx, 0.0, z_lid + 10.0 + 17.5, "Z")
    z_post0 = z_lid + 10.0 + 35.0

    # 0b. Rotating mast: post + front extension to the tilt cradle cheeks
    #     around (tx, tz); the ID7 tilt servo lives in the cradle.
    mast = _fuse([
        _box(24.0, 32.0, tz - z_post0, mx - 12.0, -16.0, z_post0),
        _box(tx - mx + 24.0, 32.0, 14.0, mx + 10.0, -16.0, tz - 46.0),
        _box(22.0, 32.0, 60.0, tx - 14.0, -16.0, tz - 46.0),
        _box(36.0, 6.0, 32.0, tx - 18.0, 12.0, tz - 16.0),
        _box(36.0, 6.0, 32.0, tx - 18.0, -18.0, tz - 16.0),
    ])
    servo_disp_tilt = _sts3215_box(tx, -4.0, tz, "Y").fuse(
        _cyl_y(8.0, 13.0, 7.0, tx, tz)  # horn boss toward display VESA bracket
    )

    # 1. VESA 75x75 tilt bracket: side arm from tilt servo horn -> VESA flange plate
    vesa = _fuse([
        _box(P.VESA_STANDOFF_DX, 8.0, 20.0, tx - 4.0, 14.0, tz - 10.0),
        _box(P.VESA_BRACKET_T, P.VESA_BRACKET_W, P.VESA_BRACKET_H,
             hx0 - P.VESA_BRACKET_T, -P.VESA_BRACKET_W / 2.0, tz - P.VESA_BRACKET_H / 2.0),
    ])

    # 2. Slim display housing rear cover with 4x VESA 75x75 M4 boss pads
    back = _box(wt, hw, hh, hx0, -hw / 2.0, P.DISPLAY_BOTTOM_Z)
    for vy in (-P.VESA_PITCH / 2.0, P.VESA_PITCH / 2.0):
        for vz in (-P.VESA_PITCH / 2.0, P.VESA_PITCH / 2.0):
            back = back.fuse(_cyl_x(5.0, hx0 - 1.5, wt + 2.0, vy, tz + vz))

    # 3. Slim display housing front bezel + side walls
    shell = _fuse([
        _box(3.0, hw, 21.5, hx1 - 3.0, -hw / 2.0, wz + P.DISPLAY_ACTIVE_H / 2.0),
        _box(3.0, hw, 21.5, hx1 - 3.0, -hw / 2.0, P.DISPLAY_BOTTOM_Z),
        _box(3.0, 10.0, P.DISPLAY_ACTIVE_H, hx1 - 3.0, P.DISPLAY_ACTIVE_W / 2.0, wz - P.DISPLAY_ACTIVE_H / 2.0),
        _box(3.0, 10.0, P.DISPLAY_ACTIVE_H, hx1 - 3.0, -P.DISPLAY_ACTIVE_W / 2.0 - 10.0, wz - P.DISPLAY_ACTIVE_H / 2.0),
        _box(P.DISPLAY_HOUSING_DEPTH - wt - 3.0, wt, hh, hx0 + wt, hw / 2.0 - wt, P.DISPLAY_BOTTOM_Z),
        _box(P.DISPLAY_HOUSING_DEPTH - wt - 3.0, wt, hh, hx0 + wt, -hw / 2.0, P.DISPLAY_BOTTOM_Z),
        _box(P.DISPLAY_HOUSING_DEPTH - wt, hw, wt, hx0 + wt, -hw / 2.0, P.DISPLAY_BOTTOM_Z),
        _box(P.DISPLAY_HOUSING_DEPTH - wt, hw, wt, hx0 + wt, -hw / 2.0, P.DISPLAY_TOP_Z - wt),
    ])

    # 4. Waveshare 7inch HDMI LCD (H) + active screen face
    bx0, bx1 = P.DISPLAY_BACK_X, P.DISPLAY_FRONT_X
    lcd = _fuse([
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
    ])
    screen = _box(0.5, P.DISPLAY_ACTIVE_W, P.DISPLAY_ACTIVE_H, bx1,
                  -P.DISPLAY_ACTIVE_W / 2.0, wz - P.DISPLAY_ACTIVE_H / 2.0)

    # 5. Top rail across the display top carrying both cameras (shoe mounts):
    #    RGB-D depth body left (Y=-36), good RGB body right (Y=+52).
    top_rail = _box(P.DEPTH_CAM_MOUNT_DEPTH, P.DEPTH_CAM_MOUNT_W, P.DEPTH_CAM_MOUNT_H,
                    hx0 - 4.0, -P.DEPTH_CAM_MOUNT_W / 2.0, P.DISPLAY_TOP_Z)
    depth_cam = _fuse([
        _box(P.DEPTH_CAM_BODY_D, P.DEPTH_CAM_BODY_W, P.DEPTH_CAM_BODY_H,
             P.DEPTH_CAM_BODY_X, P.DEPTH_CAM_Y - P.DEPTH_CAM_BODY_W / 2.0,
             P.DEPTH_CAM_CENTRE_Z - P.DEPTH_CAM_BODY_H / 2.0),
        _cyl_x(P.DEPTH_CAM_LENS_R, P.DEPTH_CAM_BODY_X + P.DEPTH_CAM_BODY_D,
               P.DEPTH_CAM_LENS_D, P.DEPTH_CAM_Y - 28.0, P.DEPTH_CAM_CENTRE_Z),
        _cyl_x(P.DEPTH_CAM_LENS_R, P.DEPTH_CAM_BODY_X + P.DEPTH_CAM_BODY_D,
               P.DEPTH_CAM_LENS_D, P.DEPTH_CAM_Y + 28.0, P.DEPTH_CAM_CENTRE_Z),
    ])
    good_rgb = _fuse([
        _box(P.GOOD_RGB_BODY_D, P.GOOD_RGB_BODY_W, P.GOOD_RGB_BODY_H,
             P.GOOD_RGB_BODY_X, P.GOOD_RGB_Y - P.GOOD_RGB_BODY_W / 2.0,
             P.GOOD_RGB_CENTRE_Z - P.GOOD_RGB_BODY_H / 2.0),
        _cyl_x(P.GOOD_RGB_LENS_R, P.GOOD_RGB_BODY_X + P.GOOD_RGB_BODY_D,
               P.GOOD_RGB_LENS_D, P.GOOD_RGB_Y, P.GOOD_RGB_CENTRE_Z),
    ])

    return [
        ("display_dock_plate", dock_plate.translate(cq.Vector(-0.20 * e, 0, dz + 0.60 * e)), COL["display_dock_plate"]),
        ("sts3215_servo_8_display_pan", servo_disp_pan.translate(cq.Vector(0, 0, dz + 0.70 * e)), COL["sts3215_servo"]),
        ("display_mast", mast.translate(cq.Vector(-0.20 * e, 0, dz + 0.80 * e)), COL["display_mast"]),
        ("sts3215_servo_7_display_tilt", servo_disp_tilt.translate(cq.Vector(0.35 * e, 0, dz + 0.80 * e)), COL["sts3215_servo"]),
        ("vesa_bracket", vesa.translate(cq.Vector(0.55 * e, 0, dz + 0.80 * e)), COL["vesa_bracket"]),
        ("display_housing_back", back.translate(cq.Vector(0.75 * e, 0, dz + 0.80 * e)), COL["display_housing_back"]),
        ("display_housing", shell.translate(cq.Vector(0.95 * e, 0, dz + 0.80 * e)), COL["display_housing"]),
        ("display_lcd", lcd.translate(cq.Vector(1.15 * e, 0, dz + 0.80 * e)), COL["display_lcd"]),
        ("display_lcd_screen", screen.translate(cq.Vector(1.30 * e, 0, dz + 0.80 * e)), (0.35, 0.55, 0.75)),
        ("display_top_rail", top_rail.translate(cq.Vector(0.95 * e, 0, dz + 1.05 * e)), COL["display_top_rail"]),
        ("depth_camera_display", depth_cam.translate(cq.Vector(1.25 * e, 0, dz + 1.05 * e)), COL["depth_camera_display"]),
        ("good_rgb_display", good_rgb.translate(cq.Vector(1.25 * e, 0, dz + 1.05 * e)), COL["good_rgb_display"]),
    ]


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

    ps.extend(pod_base_parts(explode, dz))
    ps.extend(so101_arm_parts(explode, dz))
    ps.extend(display_mast_parts(explode, dz))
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
