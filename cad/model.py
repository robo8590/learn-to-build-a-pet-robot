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
    cx, cy = P.CAMERA_MAST_POS          # pan axis (120, 0)
    deck = P.UPPER_TOP_Z                # 132
    flange_t = P.PANTILT_FLANGE_T
    f_l, f_w = P.PANTILT_FLANGE_L, P.PANTILT_FLANGE_W
    fx0, fy0 = cx - f_l / 2.0, cy - f_w / 2.0
    # --- pedestal: flange plate with the servo window, skirt below the
    # deck (west wall stops short: the servo wires exit there), ear
    # strips and the ribbon guide post (kept below the yoke plate sweep).
    wz = P.PANTILT_SKIRT_BOTTOM_Z
    pedestal = _fuse([
        _box(15.0, f_w, flange_t, fx0, fy0, deck),                    # west strip
        _box(15.0, f_w, flange_t, fx0 + f_l - 15.0, fy0, deck),       # east strip
        _box(f_l - 30.0, f_w / 2.0 - 8.0, flange_t, fx0 + 15.0,
             fy0 + f_w / 2.0 + 8.0, deck),                            # north strip
        _box(f_l - 30.0, f_w / 2.0 - 8.0, flange_t, fx0 + 15.0,
             fy0, deck),                                             # south strip
        _box(2.5, 18.0, deck - 116.0, cx - 15.0, cy - 9.0, 116.0),    # skirt W (wire gap below)
        _box(2.5, 18.0, deck - wz, cx + 12.5, cy - 9.0, wz),          # skirt E
        _box(25.0, 1.5, deck - wz, cx - 12.5, cy + 7.5, wz),          # skirt N
        _box(25.0, 1.5, deck - wz, cx - 12.5, cy - 9.0, wz),          # skirt S
        _box(4.0, 10.0, 4.0, cx - 27.0, cy - 5.0, deck + flange_t),   # ribbon guide post
    ])
    # --- pan servo: body in the skirt, ear tabs screwed down onto the
    # flange strips beside the window (no rails: the horn sweeps a Ø27
    # circle just above the ears and would hit any rail), shaft + horn.
    servo_pan = _fuse([
        _box(22.8, 12.2, 29.0, cx - 11.4, cy - 6.1, wz + 1.0),
        _box(10.0, 12.2, 1.5, cx - 18.0, cy - 6.1, deck + flange_t),  # ear W on strip
        _box(10.0, 12.2, 1.5, cx + 8.0, cy - 6.1, deck + flange_t),   # ear E on strip
        _cyl(2.5, deck + 2.0, 4.0, cx, cy),                           # shaft stub
        _box(24.0, 12.0, 3.0, cx - 12.0, cy - 6.0, deck + 6.0),       # horn (top Z=141)
    ])
    # --- yoke (pan rotor): rear crossbar + side rails + cheeks, open bay.
    yb, yt = P.PANTILT_YOKE_PLATE_BOT_Z, P.PANTILT_YOKE_PLATE_TOP_Z
    yoke = _fuse([
        _box(20.0, 48.0, yt - yb, cx - 24.0, cy - 24.0, yb),          # crossbar
        _box(44.0, 8.0, yt - yb, cx - 24.0, cy + 16.0, yb),           # rail L
        _box(44.0, 8.0, yt - yb, cx - 24.0, cy - 24.0, yb),           # rail R
        _cyl(8.0, yt - 5.0, 5.0, cx, cy),                             # horn boss
        _box(28.0, 8.0, 169.0 - yt, cx - 8.0, cy + 16.0, yt),         # cheek L
        _box(28.0, 8.0, 169.0 - yt, cx - 8.0, cy - 24.0, yt),         # cheek R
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


def electronics(z_offset: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Block models of the boards, so clearances are visible.

    Positions/sizes are the paper layout in HARDWARE.md 9.10 (params.py
    LAYOUT_*); heights of the BTS7960 heatsink and bucks are VERIFY on the
    bench samples.
    """
    cx, cy = P.PI5_POS
    pi_z = P.UPPER_TOP_Z + P.PI5_RISER_H + z_offset
    out = [
        # Printed riser: raises the Pi PI5_RISER_H; the M.2 adapter + SSD
        # live in the space beneath the board.
        (
            "pi5_riser",
            _box(P.PI5_RISER_L, P.PI5_RISER_W, P.PI5_RISER_H - 2.0,
                 cx - P.PI5_RISER_L / 2.0, cy - P.PI5_RISER_W / 2.0,
                 P.UPPER_TOP_Z + z_offset),
            COL["pi5_riser"],
        ),
        (
            "nvme_ssd",
            _box(80.0, 22.0, 2.5, cx - 40.0, cy - 11.0, pi_z - 3.0),
            COL["nvme_ssd"],
        ),
        (
            "pi5_board",
            _box(PI5[0], PI5[1], PI5[2], cx - PI5[0] / 2, cy - PI5[1] / 2, pi_z),
            COL["pi5_board"],
        ),
        # UPS module under the deck, in the gap between the plates, on a printed
        # adapter. The cell bay has to stay reachable from the side.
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
    # XL4015 bucks either side of centre: (0,-70) is 5.1 V, (0,+70) is 6 V.
    kw, kd = P.LAYOUT_BUCK_SIZE
    for (kx, ky), pid in zip(P.LAYOUT_BUCK_CENTRES, ("buck_5v1", "buck_6v")):
        out.append((
            pid,
            _box(kw, kd, 15.0, kx - kw / 2, ky - kd / 2, P.BASE_TOP_Z + 4.0 + z_offset),
            COL[pid],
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
    """Panel hardware on the plates: e-stop, speaker, charge inlet, dock."""
    ex, ey = P.ESTOP_POS
    sx_, sy_ = P.LAYOUT_SPEAKER_POS
    cx_, cy_ = P.CHARGE_INLET_POS
    return [
        ("estop_switch",
         _cyl(P.ESTOP_HOLE_D / 2.0, P.UPPER_TOP_Z + upper_dz, 8.0, ex, ey),
         COL["estop_switch"]),
        ("speaker_baffle",
         _cyl(P.LAYOUT_SPEAKER_D / 2.0, P.UPPER_TOP_Z + upper_dz, 3.0, sx_, sy_),
         COL["speaker_baffle"]),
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
