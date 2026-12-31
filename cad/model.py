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
import arm_parts as AP
import pod_parts as R
import rover_parts as RP

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# Stand-in blocks so the assembly reads correctly.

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


def pod_base_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """The pod on the rover's upper plate: printed parts from
    pod_parts.py, and the bought parts in and on it."""
    e = explode
    # part id: direction it moves in the exploded view
    apart = {
        "pod_base_shell": (0, 0, 0), "pod_base_lid": (0, 0, 0.62), "pod_charge_cap": (-0.35, 0.1, 0), "pod_lid_collar": (-0.25, 0, 0.75),
        "pod_ups": (0, 0.25, 0.10), "nvme_ssd": (0, -0.25, 0.20), "pi5_board": (0, -0.25, 0.10), "servo_bus_adapter": (0, 0, 0.12),
        "speaker_driver": (0.25, 0.15, 0.12), "pod_buck": (0.1, 0.25, 0.10), "pod_cable_tray": (0, 0, 0.22), "pod_middle_plate": (0, 0, 0.31),
        "voice_board": (0, 0.05, 0.40), "pod_hub_holder": (0.30, 0, 0.30), "pod_usb_hub": (0.30, 0, 0.40), "pod_inner_cover": (0, 0, 0.50), "pod_cover_door": (0, 0, 0.55),
        "mic_head_floor": (-0.25, 0.25, 0.70), "mic_array": (-0.25, 0.25, 0.77), "mic_head_top": (-0.25, 0.25, 0.85),
        "wifi_mast_bracket": (-0.15, -0.15, 0), "wifi_mast_post": (-0.25, -0.25, 0), "wifi_adapter": (-0.35, -0.35, 0),
    }
    solids = {name: R.PRINTED[name]() for name in apart if name in R.PRINTED}
    solids.update(R.pod_contents())
    return [(name, R.to_world(solids[name]).translate(cq.Vector(dx * e, dy * e, dz + up * e)), COL[name])
            for name, (dx, dy, up) in apart.items()] + [
        (f"pod_lever_connector_{i + 1}", R.to_world(s).translate(cq.Vector(0, 0.25 * e, dz + 0.10 * e)), COL["pod_lever_connector"])
        for i, s in enumerate(R.lever_connectors())] + [
        (f"pod_wire_joint_{i + 1}", R.to_world(s).translate(cq.Vector(0, 0.25 * e if i == 2 else -0.1 * e, dz + 0.10 * e)), COL["pod_wire_joint"])
        for i, s in enumerate(R.wire_joints())]


def so101_arm_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Shape, tuple]]:
    """SO-ARM101 follower on the upper plate, parked (params.SO101_PARK).
    Enclosing shapes of the official files: see so101.py."""
    import so101

    lift = {"so101_base": 0.5, "arm_servo_1_pan": 0.6, "so101_rotation_pitch": 0.8, "arm_servo_2_shoulder": 0.9,
            "so101_upper_arm": 1.0, "arm_servo_3_elbow": 1.1, "so101_lower_arm": 1.15}
    out = []
    for name, shape in so101.solids(P.SO101_PARK, so101.deck()).items():
        colour = COL["arm_servo"] if name.startswith("arm_servo") else COL[name]
        out.append((name, shape.translate(cq.Vector(0, 0, dz + lift.get(name, 1.25) * explode)), colour))
    frame = R.PRINTED["arm_nut_frame"]().translate(cq.Vector(0, 0, P.UPPER_Z + dz - 0.2 * explode))
    out.append(("arm_nut_frame", frame, COL["arm_nut_frame"]))
    for name, shape, up in (("arm_adapter_box", AP.on_rover(AP.arm_adapter_box()), 0.5), ("arm_servo_adapter", AP.on_rover(AP.arm_servo_adapter()), 0.7),
                            ("arm_fuse_holder", AP.on_rover(AP.arm_fuse()), 0.6), ("arm_box_cover", AP.on_rover(AP.arm_box_cover()), 0.9), ("arm_lever_connector", AP.on_rover(AP.arm_joint()), 0.8),
                            ("shoulder_stop", AP.stop_on_rover(AP.shoulder_stop(), P.SO101_PARK["shoulder_pan"]), 0.8),
                            ("shoulder_stop_rubber", AP.stop_on_rover(AP.stop_pad(), P.SO101_PARK["shoulder_pan"]), 0.8),
                            ("arm_socket", AP.arm_socket().translate(cq.Vector(0, 0, P.UPPER_TOP_Z)), 0.2)):
        out.append((name, shape.translate(cq.Vector(0, 0, dz + up * explode)), COL[name]))
    return out


def display_mast_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Display module on the pod-lid dock: pan tower with two bearings and the
    ID8 pan servo, hub, mast, ID7 tilt servo, VESA yoke, display, and
    the camera on its rail and adapter. The parts to print come from pod_parts.py."""
    e = explode

    # 1. Pan/tilt parts: (name, solid, explode offset x, explode offset z)
    low_bearing, top_bearing = R.pan_bearings()
    pins = R.dock_pins()
    low_bar, top_bar = R.cable_bars()
    joint = [
        ("dock_pin_1", pins[0], 0.0, 0.50, "dock_pin"),
        ("dock_pin_2", pins[1], 0.0, 0.50, "dock_pin"),
        ("pan_tray", R.pan_tray(), 0.0, 0.62, "pan_tray"),
        ("sts3215_servo_8_display_pan", R.pan_servo(), 0.0, 0.75, "sts3215_servo"),
        ("pan_tower", R.pan_tower(), 0.0, 1.35, "pan_tower"),
        ("cable_bar_1", low_bar, -0.40, 1.35, "cable_bar"),
        ("pan_coupler", R.pan_coupler(), 0.0, 1.75, "pan_coupler"),
        ("pan_bearing_1", low_bearing, 0.0, 1.85, "pan_bearing"),
        ("pan_spacer", R.pan_spacer(), 0.0, 1.95, "pan_spacer"),
        ("pan_bearing_2", top_bearing, 0.0, 2.05, "pan_bearing"),
        ("pan_hub", R.pan_hub(), 0.0, 2.20, "pan_hub"),
        ("display_mast", R.display_mast(), -0.10, 2.45, "display_mast"),
        ("cable_bar_2", top_bar, -0.50, 2.45, "cable_bar"),
        ("sts3215_servo_7_display_tilt", R.tilt_servo(), 0.40, 2.45, "sts3215_servo"),
        ("vesa_bracket", R.vesa_bracket(), 0.75, 2.45, "vesa_bracket"),
    ]

    # 2. Display: housing, back, clamp, cable cover and the bought LCD
    face = [
        ("display_housing_back", R.display_housing_back(), 1.00, "display_housing_back"),
        ("display_cable_cover", R.display_cable_cover(), 1.00, "display_cable_cover"),
        ("display_lcd", R.display_lcd(), 1.25, "display_lcd"),
        ("display_housing", R.display_housing(), 1.50, "display_housing"),
    ]
    screen = _box(0.2, P.DISPLAY_ACTIVE_W, P.DISPLAY_ACTIVE_H, P.DISPLAY_FRONT_X,
                  -P.DISPLAY_ACTIVE_W / 2.0, P.DISPLAY_CENTRE_Z + P.DISPLAY_GLASS_U - P.DISPLAY_ACTIVE_H / 2.0)

    # 3. The camera on its rail and adapter.
    top = [
        ("display_top_rail", R.to_world(R.display_top_rail()), 1.25),
        ("display_camera_adapter", R.to_world(R.display_camera_adapter()), 1.40),
        ("depth_camera_display", R.to_world(R.depth_camera()), 1.55),
        ("depth_camera_cable", R.to_world(R.camera_cable()), 1.55),
    ]

    return [
        (name, R.to_world(solid).translate(cq.Vector(ex * e, 0, dz + ez * e)), COL[pid])
        for name, solid, ex, ez, pid in joint
    ] + [
        (name, R.to_world(solid).translate(cq.Vector(ex * e, 0.6 * e * (name == "display_cable_cover"), dz + 2.45 * e)), COL[pid])
        for name, solid, ex, pid in face
    ] + [
        ("display_lcd_screen", screen.translate(cq.Vector(1.25 * e, 0, dz + 2.45 * e)), (0.35, 0.55, 0.75)),
    ] + [
        (name, solid.translate(cq.Vector(ex * e, 0, dz + (2.70 + 0.2 * (name != "display_top_rail")) * e)), COL[name])
        for name, solid, ex in top
    ]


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
    """The printed parts of rover_parts.py, in place."""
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
    ps.extend(rover_holders(dz))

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
