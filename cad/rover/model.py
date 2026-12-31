"""The rover as an assembly: plates, drive, holders and the bought parts between the plates, as blocks."""

from __future__ import annotations

import cadquery as cq

import rover.params as P
import rover.plates as G
import rover.parts as RP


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
    # its four holes, as the bracket's drawing has them; the plate has its own slots
    foot = foot.cut(cq.Compound.makeCompound([_cyl(P.BRACKET_FOOT_HOLE_D / 2.0, P.BASE_Z - P.BRACKET_T - 1.0, P.BRACKET_T + 2.0, hx, hy)
                                              for hx, hy in G.bracket_holes() if hx * sx > 0 and hy * sy > 0]))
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


def electronics(z_offset: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Block models of the boards on their trays, so clearances are visible."""
    def room(name: str, r: tuple, colour: str) -> tuple[str, cq.Solid, tuple]:
        return name, _box(r[1] - r[0], r[3] - r[2], r[5] - r[4], r[0], r[2], r[4] + z_offset), COL[colour]

    out = [room("esp32_carrier", (P.ESP32_ROOM[1] - 70.0, P.ESP32_ROOM[1], -P.LAYOUT_ESP32_SIZE[1] / 2 + 1.0, P.LAYOUT_ESP32_SIZE[1] / 2 - 1.0, *P.ESP32_ROOM[4:]), "esp32_carrier")]
    ix, iy = P.LAYOUT_IMU_POS
    iw, id_ = P.LAYOUT_IMU_SIZE
    z = P.BASE_TOP_Z + P.ROVER_DECK_H
    out.append(room("imu", (ix - iw / 2, ix + iw / 2, iy - id_ / 2, iy + id_ / 2, z, z + 3.0), "imu"))
    bw, bd, bh = *P.BTS_BOARD[:2], sum(P.BTS_STACK[:3])
    for bx, by in P.LAYOUT_BTS_CENTRES:
        out.append(room(f"bts7960_{_corner(1 if bx > 0 else -1, 1 if by > 0 else -1)}", (bx - bw / 2, bx + bw / 2, by - bd / 2, by + bd / 2, P.BASE_TOP_Z + P.BTS_DECK_H["F" if bx > 0 else "R"], P.BASE_TOP_Z + P.BTS_DECK_H["F" if bx > 0 else "R"] + bh), "bts7960"))
    return out


def rover_holders(z_offset: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """The printed parts of rover/parts.py, in place."""
    out = [(f"driver_tray_{c}", RP.driver_tray(c), COL["driver_tray_front" if c[0] == "F" else "driver_tray_rear"]) for c in ("FL", "FR", "RL", "RR")]
    out += [(n, make(), COL[n]) for n, make in RP.PRINTED.items() if not n.startswith("driver_tray")]
    return [(n, s if n in ("rover_hub_tray", "dock_bracket", "dock_cover") else s.translate(cq.Vector(0, 0, z_offset)), c) for n, s, c in out]


def operator_parts(upper_dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Battery, stop circuit, USB hub and charging: bought parts, as blocks."""
    def room(r: tuple) -> cq.Solid:
        return _box(r[1] - r[0], r[3] - r[2], r[5] - r[4], r[0], r[2], r[4])

    face, ey, ez, d = P.ESTOP_BUTTON
    px, pt = P.ESTOP_PANEL
    body = _fuse([room((px + pt, *P.ESTOP_ROOM[1:])), _cyl_x(P.ESTOP_HOLE_D / 2.0 - 0.1, px - 1.0, pt + 2.0, ey, ez), _cyl_x(d / 2.0, face, px - face, ey, ez)])
    x0, _x1, y0, y1, z0, z1 = P.FUSE_ROOM
    left = (P.FUSE_ROOM[0] + P.FUSE_ROOM[1] - P.FUSE_COUNT * P.FUSE_PITCH - P.FUSE_WALL) / 2.0 + P.FUSE_WALL
    sw, sh, sd, sl = P.RELAY_SOCKET
    out = [("rover_battery", room(P.ROVER_PACK_ROOM), COL["rover_battery"]), ("estop_switch", body, COL["estop_switch"]),
           ("rover_hub", room(P.HUB_ROOM), COL["rover_hub"])]
    ry = P.RELAY_RACK[2] + P.RELAY_WALL
    for i, r in enumerate(P.RELAY_ROOMS, 1):
        mid = (r[0] + r[1]) / 2.0
        out.append((f"motor_relay_{i}", _fuse([room((mid - sw / 2, mid + sw / 2, ry, ry + sd, r[4], r[4] + sh)), room((mid - 13, mid + 13, ry + sd, min(ry + sl, r[3]), r[4], r[4] + 26.0))]), COL["motor_relay"]))
    for i in range(P.FUSE_COUNT):
        x = left + i * P.FUSE_PITCH + 0.1
        out.append((f"fuse_holder_{i + 1}", room((x, x + 15.0, y0, y1, z0, z1)), COL["fuse_holder"]))
    for side, (x0, x1, y0, y1, z0, z1) in P.LEVER_ROOMS.items():
        n = 6
        for i in range(n):
            y = y0 + P.LEVER_RACK[0] + 0.1 + i * 8.45
            out.append((f"rover_lever_connector_{side}_{i + 1}", room((x0 + 0.2, x1 - 0.1 - 1.5, y, y + 8.4, z0 + 1.5, z1)), COL["rover_lever_connector"]))
    out = [(n, s if n == "rover_hub" else s.translate(cq.Vector(0, 0, upper_dz)), c) for n, s, c in out]
    pw, ph, pd = (q - 0.4 for q in P.CHARGE_PLUG)
    fo = P.DOCK_FACE_OUTER_X
    out.append(("charge_plug", room((fo - pd, fo, -pw / 2, pw / 2, P.CHARGE_PLUG_Z - ph / 2, P.CHARGE_PLUG_Z + ph / 2)), COL["charge_plug"]))
    sy, sz, sd, sl = P.FRONT_SOCKET
    out.append(("pod_front_socket", _cyl_x(sd / 2.0, fo - sl + 0.1, sl - 0.5, sy, sz).cut(_cyl_x(2.8, fo - 11.0, 12.0, sy, sz)), COL["pod_front_socket"]))
    return out


def frame_parts(explode: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Plates, standoffs and the drive."""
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
    return ps


def inner_parts(explode: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Boards, battery, stop circuit, charging and the printed parts that hold them."""
    dz = explode
    return [(name, solid.translate(cq.Vector(0, 0, dz)), color) for name, solid, color in electronics()] + operator_parts(dz) + rover_holders(dz)


def parts(explode: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    return frame_parts(explode) + inner_parts(explode)
