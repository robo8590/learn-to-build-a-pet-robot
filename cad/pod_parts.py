"""The pod's real printed parts, with every hole and seat, as CadQuery solids.

`model.py` places these in the robot, `export_parts.py` writes one STL and one
STEP per part, and `check_pod.py` checks fits, movement, cables and tool access.
All dimensions come from `params.py`.

Local frame of every function here: the pan axis is x = y = 0, z = 0 is the top
of the pod lid, +X points to the front. `to_world()` moves a part to the robot.
Shell, lid and boards are written in the pod frame (pod centre, z from its
underside) and moved by `from_pod()`.
"""

from __future__ import annotations

import math

import cadquery as cq

import params as P

V = cq.Vector


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> cq.Solid:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(d: float, z0: float, z1: float, x: float = 0.0, y: float = 0.0) -> cq.Solid:
    return cq.Solid.makeCylinder(d / 2.0, z1 - z0, V(x, y, z0), V(0, 0, 1))


def cyl_y(d: float, y0: float, y1: float, x: float, z: float) -> cq.Solid:
    lo, hi = min(y0, y1), max(y0, y1)
    return cq.Solid.makeCylinder(d / 2.0, hi - lo, V(x, lo, z), V(0, 1, 0))


def cyl_x(d: float, x0: float, x1: float, y: float, z: float) -> cq.Solid:
    return cq.Solid.makeCylinder(d / 2.0, x1 - x0, V(x0, y, z), V(1, 0, 0))


def prism_y(points: list[tuple[float, float]], y0: float, y1: float) -> cq.Solid:
    """Outline in X-Z, extruded along Y."""
    wire = cq.Wire.makePolygon([V(x, y0, z) for x, z in points], close=True)
    return cq.Solid.extrudeLinear(wire, [], V(0, y1 - y0, 0))


def prism_x(points: list[tuple[float, float]], x0: float, x1: float) -> cq.Solid:
    """Outline in Y-Z, extruded along X."""
    wire = cq.Wire.makePolygon([V(x0, y, z) for y, z in points], close=True)
    return cq.Solid.extrudeLinear(wire, [], V(x1 - x0, 0, 0))


def about_z(shape: cq.Shape, deg: float) -> cq.Shape:
    return shape.rotate(V(0, 0, 0), V(0, 0, 1), deg)


def build(add: list[cq.Shape], cut: list[cq.Shape] = ()) -> cq.Solid:
    """Fuse, cut, and insist on one valid solid."""
    out = add[0]
    if len(add) > 1:
        out = out.fuse(*add[1:])
    if cut:
        out = out.cut(*cut)
    out = out.clean()
    solids = out.Solids()
    if len(solids) != 1 or not solids[0].isValid():
        raise ValueError(f"expected one valid solid, got {len(solids)}")
    return solids[0]


def rounded(solid: cq.Shape, radius: float, *near: tuple[float, float, float]) -> cq.Shape:
    """Round the edge closest to each point."""
    edges = [min(solid.Edges(), key=lambda e: e.distance(cq.Vertex.makeVertex(*p))) for p in near]
    return solid.fillet(radius, edges)


def to_world(shape: cq.Shape) -> cq.Shape:
    return shape.translate(V(P.DISPLAY_MAST_X, 0, P.POD_BASE_TOP_Z))


def csk(mouth: float, hole: float, at: cq.Vector, into: cq.Vector) -> cq.Solid:
    """90 degree countersink with its mouth at `at`."""
    return cq.Solid.makeCone(mouth / 2.0, hole / 2.0, (mouth - hole) / 2.0, at, into)


def from_pod(shape: cq.Shape) -> cq.Shape:
    return shape.translate(V(P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X, 0, -P.POD_BASE_H))


def slab(length: float, width: float, r: float, z0: float, z1: float) -> cq.Solid:
    """Block centred on x = y = 0 with rounded upright corners."""
    return cq.Workplane("XY").box(length, width, z1 - z0).edges("|Z").fillet(r).val().translate(V(0, 0, (z0 + z1) / 2.0))


def bar(x0: float, y0: float, x1: float, y1: float, width: float, z0: float, z1: float) -> cq.Shape:
    """Straight rib from one point to another."""
    n = math.hypot(x1 - x0, y1 - y0)
    return (box(0, n, -width / 2.0, width / 2.0, z0, z1)
            .rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(y1 - y0, x1 - x0))).translate(V(x0, y0, 0)))


def flare(d: float, z: float, into: int, x: float, y: float) -> cq.Solid:
    """Chamfer cutter for a hole that opens on the print bed at height z."""
    c = P.BED_CHAMFER
    return cq.Solid.makeCone(d / 2.0 + c, d / 2.0, c, V(x, y, z), V(0, 0, into))


# --------------------------------------------------------------------------
# bought parts
# --------------------------------------------------------------------------
def servo(horns: tuple[bool, bool] = (True, True)) -> cq.Compound:
    """STS3215 with its shaft on +Z: body toward +X, z = 0 at the idler-side
    case face. `horns` = (driven, idler)."""
    a0, a1 = P.SERVO_BODY_A
    hv = P.SERVO_BODY_HALF_V
    u0, u1 = P.SERVO_BODY_U
    t0, t1, tv, tu = P.SERVO_TOP_BUMP
    b0, b1, bv, bu = P.SERVO_LOW_BUMP
    f0, f1, fv, fu = P.SERVO_LOW_FACE
    g0, g1, gv, gu = P.SERVO_TOP_FACE
    p0, p1 = P.SERVO_PLUG_A
    case = box(a0, a1, -hv, hv, u0, u1).fuse(
        box(t0, t1, -tv, tv, u1, tu), box(b0, b1, -bv, bv, bu, u0), box(f0, f1, -fv, fv, fu, u0),
        box(g0, g1, -gv, -tv, u1, gu), box(g0, g1, tv, gv, u1, gu))
    holes = [cyl(1.6, u0 - 1, u0 + P.SERVO_CASE_HOLE_DEPTH, a, s * P.SERVO_CASE_HOLES_V)
             for a in P.SERVO_CASE_HOLES_LOW_A for s in (-1, 1)]
    holes += [cyl(1.6, u1 - P.SERVO_CASE_HOLE_DEPTH, gu + 1, a, s * P.SERVO_CASE_HOLES_V)
              for a in P.SERVO_CASE_HOLES_TOP_A for s in (-1, 1)]
    holes.append(box(p0, p1, -P.SERVO_PLUG_HALF_V, P.SERVO_PLUG_HALF_V, u0 - 5, u0 + 6))
    centre = cyl(2.5, P.SERVO_HORN_U[1] - 6.5, P.SERVO_HORN_U[1] + 1)      # M3 centre screw
    bodies = [case.cut(*holes, centre)]
    bodies.append(cyl(P.SERVO_SHAFT_D, P.SERVO_SHAFT_LOW_U, u0))
    for wanted, (h0, h1) in zip(horns, (P.SERVO_HORN_U, P.SERVO_IDLER_U)):
        if wanted:
            horn = cyl(P.SERVO_HORN_D, h0, h1).cut(
                centre,
                *[cyl(2.5, h0 - 1, h1 + 1, x, y) for x, y in horn_holes()])
            bodies.append(horn)
    return cq.Compound.makeCompound([s for b in bodies for s in b.Solids()])


def horn_holes() -> list[tuple[float, float]]:
    r = P.SERVO_HORN_BC / 2.0
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
            for a in (45, 135, 225, 315)]


def pan_servo() -> cq.Compound:
    # The unused idler horn is left off, so the lead can pass under the shaft.
    return servo((True, False)).translate(V(0, 0, P.PAN_SERVO_Z))


def tilt_place(shape: cq.Shape) -> cq.Shape:
    """Servo frame -> mast: shaft along +Y, body pointing back."""
    plane = cq.Plane(origin=(P.DISPLAY_TILT_OFFSET_X, P.MAST_TILT_Y0, P.DISPLAY_TILT_OFFSET_Z),
                     xDir=(-1, 0, 0), normal=(0, 1, 0))
    return shape.moved(cq.Location(plane))


def tilt_servo() -> cq.Compound:
    return tilt_place(servo((True, True)))


def pan_bearings() -> list[cq.Solid]:
    bore, od, w = P.PAN_BEARING
    return [cyl(od, z, z + w).cut(cyl(bore, z - 1, z + w + 1))
            for z in (P.PAN_BEARING_LOW_Z, P.PAN_BEARING_TOP_Z)]


def dock_pins() -> list[cq.Solid]:
    return [cyl(d, P.DOCK_DOWEL_PROTRUDE - P.DOCK_DOWEL_LEN, P.DOCK_DOWEL_PROTRUDE, x, y)
            for d, (x, y) in zip(P.DOCK_DOWEL_D, P.DOCK_DOWEL_POS)]


# --------------------------------------------------------------------------
# bought parts inside the pod, with the features that matter for fit
# --------------------------------------------------------------------------
def rect_holes(centre: tuple[float, float], pitch: tuple[float, float]) -> list[tuple[float, float]]:
    return [(centre[0] + sx * pitch[0] / 2.0, centre[1] + sy * pitch[1] / 2.0) for sx in (-1, 1) for sy in (-1, 1)]


def pi_holes() -> list[tuple[float, float]]:
    """The Pi is turned round: its hole pattern sits at the front (SD card) end."""
    x1 = P.POD_PI5_LOCAL[0] + P.POD_PI5_SIZE[0] / 2.0
    return rect_holes((x1 - 3.5 - P.POD_PI5_HOLES[0] / 2.0, P.POD_PI5_LOCAL[1]), P.POD_PI5_HOLES)


def ups_holes() -> list[tuple[float, float]]:
    return rect_holes(P.POD_UPS_LOCAL, P.POD_UPS_HOLES)


def adapter_holes() -> list[tuple[float, float]]:
    return rect_holes(P.SERVO_ADAPTER_LOCAL, P.SERVO_ADAPTER_HOLES)


def speaker_holes() -> list[tuple[float, float]]:
    """(y, z) on the front wall."""
    return rect_holes((P.POD_SPEAKER_LOCAL[1], P.SPEAKER_Z + P.SPEAKER_W / 2.0), P.SPEAKER_HOLES)


def voice_holes() -> list[tuple[float, float]]:
    return rect_holes(P.VOICE_BOARD_LOCAL, P.VOICE_BOARD_HOLES)


def ring_at(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Points of the round microphone board, seen from above -> pod frame."""
    a = math.radians(P.MIC_ARRAY_TURN)
    return [(P.MIC_ARRAY_LOCAL[0] + x * math.cos(a) - y * math.sin(a), P.MIC_ARRAY_LOCAL[1] + x * math.sin(a) + y * math.cos(a)) for x, y in points]


def head_at(r: float, deg: float) -> tuple[float, float]:
    """A point of the microphone head: distance and angle from its middle -> pod frame."""
    x, y = P.MIC_ARRAY_LOCAL
    return x + r * math.cos(math.radians(deg)), y + r * math.sin(math.radians(deg))


def head_guides() -> list[tuple[float, float]]:
    x, y = P.MIC_ARRAY_LOCAL
    return [(x + dx, y + dy) for dx, dy in P.HEAD_GUIDE]


def head_screws() -> list[tuple[float, float]]:
    angles, r, _ = P.HEAD_SCREW
    return [head_at(r, a) for a in angles]


def head_slot(long: float, wide: float, z0: float, z1: float) -> cq.Shape:
    """Block round the ribbon's way through the head's nose and the lid."""
    x, y = P.MIC_ARRAY_LOCAL
    r = P.HEAD_SLOT[0]
    return about_z(box(r - wide / 2, r + wide / 2, -long / 2, long / 2, z0, z1), P.MIC_ARRAY_TURN).translate(V(x, y, 0))


def mast_place(shape: cq.Shape, back: bool = False) -> cq.Shape:
    """Mast frame (r = away from the pan axis, t = across, z) -> pod frame."""
    x, y = P.WIFI_MAST_XY
    deg = math.degrees(math.atan2(y, x - (P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X)))
    if back:
        return about_z(shape.translate(V(-x, -y, 0)), -deg)
    return about_z(shape, deg).translate(V(x, y, 0))


def mast_straight(shape: cq.Shape) -> cq.Shape:
    """A finished mast part back into the mast frame, for printing."""
    return mast_place(shape.translate(V(P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X, 0, P.POD_BASE_H)), back=True)


def lever_connectors() -> list[cq.Solid]:
    """Two, side by side in the rear left corner, wires up."""
    a, b, c = P.LEVER_SIZE
    z = P.POD_SHELL_T + 1.0                                    # on foam tape
    return [from_pod(box(x, x + a, P.LEVER_Y, P.LEVER_Y + b, z, z + c)) for x in P.LEVER_X]


def wire_joints() -> list[cq.Solid]:
    """Three 2-way lever connectors for open wire ends."""
    return [from_pod(box(*b)) for b in P.POD_JOINTS]


def pod_contents() -> dict[str, cq.Shape]:
    """Bought parts in and on the pod, in place. Sources: docs/POD_MEASUREMENTS.md."""
    t = P.POD_BOARD_T
    px1 = P.POD_PI5_LOCAL[0] + P.POD_PI5_SIZE[0] / 2.0
    px0 = px1 - P.POD_PI5_SIZE[0]
    py0 = P.POD_PI5_LOCAL[1] - P.POD_PI5_SIZE[1] / 2.0
    py1 = py0 + P.POD_PI5_SIZE[1]
    z0 = P.POD_PI5_Z
    top = z0 + t
    z1 = top + P.POD_PI5_SPACER
    holes = pi_holes()
    cl, cw, ch = P.POD_PI5_COOLER
    pi = build([box(px0, px1, py0, py1, z0, top),
                box(px1 - 80.0, px1 - 8.0, py0 + 1.0, py1 - 8.0, z0 - 2.0, z0),              # solder joints
                box(px1 - 13.0, px1 + 1.8, py1 - 35.6, py1 - 22.0, z0 - 1.5, z0),            # SD card slot
                box(px0 - 3, px0 + 14, py1 - 53.8, py1 - 40.2, top, top + 15.6),       # USB
                box(px0 - 3, px0 + 14, py1 - 35.9, py1 - 22.3, top, top + 15.6),       # USB
                box(px0 - 3, px0 + 18.3, py1 - 18.2, py1 - 2.2, top, top + 13.6),      # network
                box(px1 - 57.8, px1 - 7.0, py0 + 1.0, py0 + 6.2, top, top + 8.5),      # pin header
                box(px1 - 1.5 - cl, px1 - 1.5, py1 - 7.5 - cw, py1 - 7.5, top, top + ch)]
               + [box(px1 - x - 4.4, px1 - x + 4.4, py1 - 6, py1 + 1.4, top, top + 3.3) for x in (11.2, 25.8, 39.2)]
               + [cyl(5.0, P.POD_SHELL_T, z1, x, y) for x, y in holes],
               [cyl(2.1, 0, z1 + 1, x, y) for x, y in holes])
    m2 = build([box(px0, px1, py0 - 0.25, py1 + 0.25, z1, z1 + t),
                box(px0 - 3, px0 + 82, py1 - 29.3, py1 - 7.3, z1 + t, z1 + t + 5),       # SSD and its socket
                box(px1 - 21.0, px1 - 10.0, py0 + 7.0, py0 + 15.0, z1 + t, z1 + t + 7)],   # power socket
               [box(px1 - 58.0, px1 - 6.5, py0 - 1, py0 + 4.9, z1 - 1, z1 + t + 1)]        # open beside the pin header
               + [cyl(2.7, z1 - 1, z1 + t + 1, x, y) for x, y in holes]
               + [cyl(20.0, z1 - 1, z1 + t + 1, px1 - 42.5, py0 + 20.0)])                  # over the cooler's fan
    ux, uy = P.POD_UPS_LOCAL
    ul, uw, uh = P.POD_UPS_SIZE
    uz = P.POD_UPS_Z
    ups = build([box(ux - ul / 2, ux + ul / 2, uy - uw / 2, uy + uw / 2, uz, uz + t),
                 box(ux - 38.9, ux + 38.9, uy - uw / 2, uy + uw / 2, uz + t, uz + uh),
                 box(*P.UPS_HEADER, uz + t - 0.5, uz + t + 11.0)]
                + [box(ux - 45.5, ux - 39.9, uy + c - 4, uy + c + 4, uz + t, uz + t + 7) for c in P.UPS_SOCKET_DY.values()]
                + [cyl(5.0, uz + t, uz + t + P.POD_UPS_STANDOFF, x, y) for x, y in ups_holes()],
                [cyl(2.1, uz - 1, uz + t + P.POD_UPS_STANDOFF + 1, x, y) for x, y in ups_holes()])
    ax, ay = P.SERVO_ADAPTER_LOCAL
    al, aw, _ = P.SERVO_ADAPTER_SIZE
    az = P.SERVO_ADAPTER_Z
    fx = ax + al / 2                                           # power and USB-C edge
    adapter = build([box(ax - al / 2, fx, ay - aw / 2, ay + aw / 2, az, az + t),
                     box(fx - 13.5, fx + 0.5, ay - 15.8, ay - 6.4, az - 2, az + t + 11),   # barrel jack
                     box(fx - 6.2, fx + 0.6, ay - 4.2, ay + 3.8, az - 1.8, az + t + 8.4),  # screw terminal
                     box(fx - 6.7, fx + 0.8, ay + 6.3, ay + 15.9, az + t, az + t + 3.2),   # USB-C
                     box(fx - 32.0, fx - 30.9, ay + 9.0, ay + 15.2, az - 0.6, az + t + 9),     # UART pins
                     box(fx - 21.5, fx - 15.3, ay + 12.8, ay + 16.5, az - 0.6, az + t + 9)]    # its jumpers
                    + [box(fx - 32.7, fx - 27.8, ay + c - 5, ay + c + 5, az - 1.9, az + t + 5.9) for c in (-10.5, 1.5)],
                    [cyl(2.5, az - 3, az + t + 1, x, y) for x, y in adapter_holes()])
    boxes = P.pod_internal_boxes()
    out = {"pod_ups": ups, "nvme_ssd": m2, "pi5_board": pi, "servo_bus_adapter": adapter}
    x0, x1, y0, y1, z0, z1 = boxes["speaker_driver"]
    ft, back = P.SPEAKER_FLANGE
    corner = [box(xa, xb, *ys, *zs) for ys in ((y0 - 1, y0 + 9.3), (y1 - 9.3, y1 + 1))
              for zs in ((z0 - 1, z0 + 9.5), (z1 - 9.5, z1 + 1)) for xa, xb in ((x0 - 1, x1 - back - ft), (x1 - back, x1 + 1))]
    out["speaker_driver"] = build([box(x0, x1, y0, y1, z0, z1)],
                                  corner + [cyl_x(4.2, x0 - 1, x1 + 1, y, z) for y, z in speaker_holes()])
    (rx, ry), (od, inside, rt, thick) = P.MIC_ARRAY_LOCAL, P.MIC_ARRAY
    z1 = P.HEAD_BOARD_Z                                        # sound holes up, parts and ribbon socket down
    deep_, across = P.MIC_ARRAY_SOCKET_SIZE
    mid = P.MIC_ARRAY_SOCKET[0]
    socket = about_z(box(mid - deep_ / 2, mid + deep_ / 2, -across / 2, across / 2, z1 - thick, z1 - rt + 0.1), P.MIC_ARRAY_TURN).translate(V(rx, ry, 0))
    out["mic_array"] = build([cyl(od, z1 - rt, z1, rx, ry), socket],
                             [cyl(inside, z1 - 9, z1 + 1, rx, ry)] + [cyl(3.3, z1 - 9, z1 + 1, x, y) for x, y in ring_at(P.MIC_ARRAY_SCREWS)]
                             + [cyl(1.0, z1 - 9, z1 + 1, x, y) for x, y in ring_at(P.MIC_ARRAY_SOUND)])
    vx, vy = P.VOICE_BOARD_LOCAL                               # a plain block on the board: the places of its sockets are not measured
    vl, vw, vt, high, pins = P.VOICE_BOARD
    vz = P.VOICE_BOARD_Z
    out["voice_board"] = build([box(vx - vl / 2, vx + vl / 2, vy - vw / 2, vy + vw / 2, vz, vz + vt),
                                box(vx - vl / 2 + 8, vx + vl / 2 - 8, vy - vw / 2 + 0.5, vy + vw / 2 + 2.0, vz + vt, vz + high),
                                box(vx - vl / 2 + 9, vx + vl / 2 - 9, vy - vw / 2 + 0.5, vy + vw / 2 - 0.5, vz - pins, vz)],
                               [cyl(3.3, vz - 1, vz + vt + 1, x, y) for x, y in voice_holes()])
    out["pod_usb_hub"] = box(*boxes["pod_usb_hub"])
    out["pod_buck"] = box(*boxes["pod_buck"])
    a, w, h = P.WIFI_SIZE
    out["wifi_adapter"] = mast_place(box(-a / 2, a / 2, -w / 2, w / 2, P.WIFI_MAST_Z, P.WIFI_MAST_Z + h)).Solids()[0]
    return {name: from_pod(shape) for name, shape in out.items()}


# --------------------------------------------------------------------------
# printed parts: shell, lid, middle plate, inner cover, microphone head
# --------------------------------------------------------------------------
def pod_base_shell() -> cq.Solid:
    hx, hy = P.POD_BASE_L / 2.0, P.POD_BASE_W / 2.0
    t, top = P.POD_SHELL_T, P.POD_BASE_H - P.POD_LID_T
    r = P.POD_POST_D / 2.0
    add = [slab(2 * hx, 2 * hy, P.POD_CORNER_R, 0, top).cut(box(-hx + t, hx - t, -hy + t, hy - t, t, top + 1))]
    cut = []
    outside = slab(2 * hx, 2 * hy, P.POD_CORNER_R, 0, top)
    for x, y, side in P.POD_POSTS:
        sx, sy = math.copysign(1, x), (y > 0) - (y < 0)
        solid = [cyl(2 * r, 0, top, x, y), box(min(x, sx * hx), max(x, sx * hx), y - r, y + r, 0, top)]
        if sy:
            solid.append(box(x - r, x + r, min(y, sy * hy), max(y, sy * hy), 0, top))
        add += [part.intersect(outside) for part in solid]
        flats, tall = P.M4_NUT
        z = P.POD_NUT_Z
        back = flats / math.sqrt(3) + 0.2                      # nut corner points along x
        if side:
            cut += [cyl(P.M4_CLEAR_D, -1, P.POD_BOLT_ROOM_Z, x, y), flare(P.M4_CLEAR_D, 0, 1, x, y),
                    box(min(x - side * back, x + side * 20), max(x - side * back, x + side * 20), y - flats / 2, y + flats / 2, z, z + tall)]
        cut += [cyl(P.M3_INSERT_D, top - P.M3_INSERT_DEPTH, top + 1, x, y),
                cyl(P.M3_CLEAR_D, top - P.M3_INSERT_DEPTH - 3, top, x, y)]
    # board bosses
    big, slim = P.POD_BOSS_D, P.SERVO_ADAPTER_BOSS_D
    for holes, z, boss, d, depth in ((ups_holes(), P.POD_UPS_Z, big, P.M25_INSERT_D, P.M25_INSERT_DEPTH),
                                     (adapter_holes(), P.SERVO_ADAPTER_Z, slim, P.M2_PILOT_D, 5.0)):
        for x, y in holes:
            add.append(cyl(boss, 0, z, x, y))
            cut.append(cyl(d, z - depth, z + 1, x, y))
    # Pi: its standoffs stand on the floor, flat-head screws from below
    for x, y in pi_holes():
        cut += [cyl(P.M25_CLEAR_D, -1, t + 1, x, y), csk(P.M25_CSK_D, P.M25_CLEAR_D, V(x, y, 0), V(0, 0, 1))]
    # low walls on the floor: lever connectors, converter, fuse
    w, high = P.POD_CORRAL
    lx0, lx1 = P.LEVER_X[0], P.LEVER_X[1] + P.LEVER_SIZE[0]
    ly1 = P.LEVER_Y + P.LEVER_SIZE[1]
    fx0, fx1, fy0, _, _, _ = P.POD_FUSE_ROOM
    bx0, bx1, by0, by1, _, _ = P.pod_internal_boxes()["pod_buck"]
    g = 0.3
    add += [box(lx1 + g, lx1 + g + w, P.LEVER_Y, ly1, 1, t + high), box(lx0, lx1 + g + w, P.LEVER_Y - g - w, P.LEVER_Y - g, 1, t + high),
            box(lx0, lx1 + g + w, ly1 + g, ly1 + g + w, 1, t + high),
            box(fx1 + g, fx1 + g + w, fy0 - g - w, hy - 1, 1, t + high), box(fx0, fx1 + g + w, fy0 - g - w, fy0 - g, 1, t + high),
            box(bx0 - g - w, bx0 - g, by0 + 4, by1 - 4, 1, t + high - 2), box(bx1 + g, bx1 + g + w, by0 + 4, by1 - 4, 1, t + high - 2)]
    # and round the three small wire joints
    (jx0, _, jy0, _, _, _), (_, _, _, jy1, _, _), (qx0, qx1, qy0, _, _, _) = P.POD_JOINTS
    add += [box(jx0 - g - w, jx0 - g, jy0 - g - w, jy1 + g + w, 1, t + high),
            *(box(jx0 - g - w, hx - 1, y, y + w, 1, t + high) for y in (jy0 - g - w, jy1 + g)),
            box(qx0 + 2, qx1 + g + w, qy0 - g - w, qy0 - g, 1, t + high), box(qx1 + g, qx1 + g + w, qy0 - g - w, hy - 1, 1, t + high)]
    # post under the middle plate
    x, y, d = P.MID_POST
    z = P.MID_PLATE[0]
    add.append(cyl(d, 0, z, x, y))
    cut.append(cyl(P.M25_INSERT_D, z - P.M25_INSERT_DEPTH, z + 1, x, y))
    # inner cover: four bosses on the walls, 45 degrees underneath so they print without support
    r, z = P.INNER_BOSS_D / 2.0, P.INNER_COVER[0]
    low = z - P.M25_INSERT_DEPTH - 1.0
    for x, y, wall in P.INNER_SCREWS:
        far = {"left": hy, "right": hy, "front": hx}[wall] - 1.0
        s = -1 if wall == "right" else 1
        tip = (x if wall == "front" else s * y) - r
        flat = [(s * tip, z), (s * tip, low), (s * far, low - (far - tip)), (s * far, z)]
        add.append(prism_y(flat, y - r, y + r) if wall == "front" else prism_x(flat, x - r, x + r))
        cut.append(cyl(P.M25_INSERT_D, z - P.M25_INSERT_DEPTH, z + 1, x, y))
    # speaker: four pads on the front wall, sloped underneath so they print without support
    inner = hx - t
    face = inner - P.SPEAKER_GAP - P.SPEAKER_FLANGE[1]
    r = P.SPEAKER_PAD_D / 2.0
    for y, z in speaker_holes():
        low = max(z - r - (inner - face), 0.0)
        add.append(prism_y([(inner + 1, low), (inner, low), (face, z - r), (face, z + r), (inner + 1, z + r)], y - r, y + r))
        cut.append(cyl_x(P.M3_INSERT_D, face - 1, face + P.M3_INSERT_DEPTH, y, z))
    # USB hub holder: two pads above the speaker, made the same way
    face, r = inner - P.M3_HUB_PAD, P.SPEAKER_PAD_D / 2.0
    for y, z in P.HUB_PAD:
        add.append(prism_y([(inner + 1, z - r - P.M3_HUB_PAD - 1), (face, z - r), (face, z + r), (inner + 1, z + r)], y - r, y + r))
        cut.append(cyl_x(P.M3_INSERT_D, face - 1, face + P.M3_INSERT_DEPTH, y, z))
    # Wi-Fi mast: four inserts from outside, all in the right rear corner post
    for x, z in P.WIFI_SIDE_SCREW:
        cut.append(cyl_y(P.M3_INSERT_D, -hy - 1, -hy + P.M3_INSERT_DEPTH, x, z))
    for y, z in P.WIFI_REAR_SCREW:
        cut.append(cyl_x(P.M3_INSERT_D, -hx - 1, -hx + P.M3_INSERT_DEPTH, y, z))
    # charging jack in the rear wall, the cap's insert above it, switch in the left wall
    y, z, d = P.POD_JACK
    cut.append(cyl_x(d, -hx - 1, -hx + t + 1, y, z))
    size, extra = P.CHARGE_CAP_PAD
    z, r = P.CHARGE_CAP_SCREW_Z, size / 2.0
    add.append(prism_y([(-hx + 1, z + r), (-hx + t + extra, z + r), (-hx + t + extra, z - r), (-hx + 1, z - r - t - extra + 1)], y - r, y + r))
    cut.append(cyl_x(P.M3_INSERT_D, -hx - 1, -hx + P.M3_INSERT_DEPTH, y, z))
    x, z, d = P.POD_SWITCH
    cut.append(cyl_y(d, hy - t - 1, hy + 1, x, z))
    # air slots, speaker, cables
    sw, pitch = P.POD_WALL_SLOT
    for wall, first, count, z0, z1 in P.POD_VENTS:
        for i in range(count):
            c = first + i * pitch
            if wall == "front":
                cut.append(box(hx - t - 0.01, hx + 1, c - sw / 2, c + sw / 2, z0, z1))
            else:
                s = 1 if wall == "left" else -1
                cut.append(box(c - sw / 2, c + sw / 2, min(s * (hy - t - 0.01), s * (hy + 1)), max(s * (hy - t - 0.01), s * (hy + 1)), z0, z1))
    d, pitch, cols, rows = P.POD_SPEAKER_GRILLE
    _, _, _, _, z0, z1 = P.pod_internal_boxes()["speaker_driver"]
    for i in range(cols):
        for k in range(rows):
            cut.append(cyl_x(d, hx - t - 1, hx + 1, P.POD_SPEAKER_LOCAL[1] + (i - (cols - 1) / 2) * pitch,
                             (z0 + z1) / 2 + (k - (rows - 1) / 2) * pitch))
    x, wide, z0 = P.POD_WIFI_SLOT
    cut.append(box(x - wide / 2, x + wide / 2, -hy - 1, -hy + t + 0.01, z0, top + 1))
    x0, x1, y0, y1, _, _ = P.pod_keepouts()["cable drop"]
    cut.append(box(x0, x1, y0, y1, -1, t + 1))
    c = P.BED_CHAMFER
    cut.append(cq.Workplane("XY").rect(x1 - x0 + 2 * c, y1 - y0 + 2 * c).workplane(offset=c)
               .rect(x1 - x0, y1 - y0).loft(combine=True).val().translate(V((x0 + x1) / 2, (y0 + y1) / 2, 0)))
    return from_pod(build(add, cut)).Solids()[0]


def pod_base_lid() -> cq.Solid:
    hx, hy = P.POD_BASE_L / 2.0, P.POD_BASE_W / 2.0
    t, top = P.POD_LID_T, P.POD_BASE_H
    under = top - t
    ix, iy = hx - P.POD_SHELL_T - P.POD_LIP_GAP, hy - P.POD_SHELL_T - P.POD_LIP_GAP
    lt, ld = P.POD_LIP
    lip = box(-ix, ix, -iy, iy, under - ld, under + 1).cut(box(-ix + lt, ix - lt, -iy + lt, iy - lt, under - ld - 1, under + 2))
    rw, rd = P.POD_RIB
    ribs = [bar(*line, rw, under - rd, under + 1) for line in P.POD_LID_RIBS]
    # the lip and the ribs stop short of the posts and the Wi-Fi slot
    r = P.POD_POST_D / 2.0 + 0.6
    gaps = []
    for x, y, _ in P.POD_POSTS:
        sx, sy = math.copysign(1, x), (y > 0) - (y < 0)
        gaps.append(box(min(x - sx * r, sx * hx), max(x - sx * r, sx * hx),
                        *((-r, r) if not sy else (min(y - sy * r, sy * hy), max(y - sy * r, sy * hy))), under - 20, under))
    x, wide, _ = P.POD_WIFI_SLOT
    gaps.append(box(x - wide / 2 - 0.5, x + wide / 2 + 0.5, -hy, -hy + 10, under - 20, under))
    x0, x1, by = P.RIBBON_RIB                                  # room for the microphone ribbon on the inner cover
    gaps.append(box(x0, x1, 25.0, 34.0, under - 20, under - rd + by))
    frame = cq.Compound.makeCompound([lip] + ribs)
    add, cut = lid_dock(t)
    back = V(P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X, 0, top)
    plate = slab(2 * hx, 2 * hy, P.POD_CORNER_R, under, top)
    plate = plate.chamfer(P.POD_LID_EDGE, None, [e for e in plate.Edges() if e.BoundingBox().zmin > top - 0.01])
    body = [plate] + list(frame.cut(*gaps).Solids())
    cut = [c.translate(back) for c in cut]
    bosses = [a.translate(back) for a in add]
    cut.append(cyl(P.HEAD_CORD[2], P.POD_BASE_H - P.POD_LID_T - 1, P.POD_BASE_H + 1, *P.HEAD_CORD[:2]))
    d, low = P.HEAD_GUIDE_BOSS                                  # microphone head: two guide screws, and the ribbon's slot
    for x, y in head_guides():
        bosses.append(cyl(d, low, under + 1, x, y))
        cut.append(cyl(P.M3_INSERT_D, top - P.M3_INSERT_DEPTH, top + 1, x, y))
    cut.append(head_slot(*P.HEAD_SLOT[1:], under - 20, top + 1))
    for x, y in collar_screws():
        bosses.append(cyl(d, low, under + 1, x, y))
        cut.append(cyl(P.M3_INSERT_D, top - P.M3_INSERT_DEPTH, top + 1, x, y))
    for x, y, _ in P.POD_POSTS:
        cut += [cyl(P.M3_CLEAR_D, under - 1, top + 1, x, y),
                cq.Solid.makeCone(P.M3_CSK_D / 2 + 0.5, P.M3_CLEAR_D / 2, (P.M3_CSK_D - P.M3_CLEAR_D) / 2 + 0.5, V(x, y, top), V(0, 0, -1))]
    return from_pod(build(body + bosses, cut)).Solids()[0]


def collar_screws() -> list[tuple[float, float]]:
    x = P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X + P.DOCK_CABLE_SLOT_DX
    return [(x, s * P.POD_COLLAR_SCREW_Y) for s in (-1, 1)]


def pod_lid_collar() -> cq.Solid:
    """Closes the lid's slot round the sleeve. The slit lets every cable in from the side."""
    x0, x1, hy, t = P.POD_COLLAR
    od, bore, high, slit = P.POD_COLLAR_RING
    z, x = P.POD_BASE_H, collar_screws()[0][0] + P.POD_COLLAR_LEAN
    add = [slab(x1 - x0, 2 * hy, 3.0, z, z + t).translate(V((x0 + x1) / 2, 0, 0)), cyl(od, z, z + high, x, 0)]
    cut = [cyl(bore, z - 1, z + high + 1, x, 0), box(x0 - 1, x, -slit / 2, slit / 2, z - 1, z + high + 1),
           box(x + 4.0, x1 + 1, -3.2, 3.2, z - 1, z + 3.8)]             # the pan servo's lead leaves under it, straight into the tower
    for at, into in ((z, 1), (z + high, -1)):                  # no sharp edge against the sleeve
        cut.append(cq.Solid.makeCone(bore / 2 + 1.5, bore / 2, 1.5, V(x, 0, at), V(0, 0, into)))
    for sx, sy in collar_screws():
        cut += [cyl(P.M3_CLEAR_D, z - 1, z + t + 1, sx, sy), csk(P.M3_CSK_D, P.M3_CLEAR_D, V(sx, sy, z + t), V(0, 0, -1))]
    return from_pod(build(add, cut)).Solids()[0]


def pod_charge_cap() -> cq.Solid:
    """Over the angled adapter behind the pod. Open below, where the lead comes
    up through the upper plate; it stands on that plate."""
    out, wide, high, w = P.CHARGE_CAP
    x, y = -P.POD_BASE_L / 2.0, P.POD_JACK[0]
    z = P.CHARGE_CAP_SCREW_Z
    top = z + 5.0
    shell = box(x - out, x, y - wide / 2, y + wide / 2, 0.3, high)
    shell = shell.chamfer(3.0, None, [e for e in shell.Edges() if abs(e.Center().x - (x - out)) < 0.01 and e.Center().z > 1.0])
    add = [shell, box(x - 3.0, x, y - 7.0, y + 7.0, high - 1, top)]
    cut = [box(x - out + w, x + 1, y - wide / 2 + w, y + wide / 2 - w, -1, high - w), cyl_x(P.M3_CLEAR_D, x - 9, x + 1, y, z)]
    return from_pod(build(add, cut)).Solids()[0]


def ribbon_line() -> tuple[list[tuple[float, float, float]], int]:
    """The microphone ribbon's way as straight pieces, and its flat folds: out of
    the ring, down through the lid, flat on the inner cover, one 45 degree fold,
    through that cover's slot and back into the voice board. Pod frame."""
    x = P.VOICE_BOARD_LOCAL[0] + P.VOICE_BOARD_SOCKETS[1]
    y = P.VOICE_BOARD_LOCAL[1] - P.VOICE_BOARD[1] / 2.0
    flat = sum(P.INNER_COVER[:2])
    a = math.radians(P.MIC_ARRAY_TURN)
    bend = (x - P.MIC_ARRAY_LOCAL[0]) / math.cos(a)                 # where it meets the voice board's socket line
    z = P.HEAD_BOARD_Z - (P.MIC_ARRAY[2] + P.MIC_ARRAY[3]) / 2.0
    slot = (P.INNER_RIBBON[2] + P.INNER_RIBBON[3]) / 2.0
    start = P.MIC_ARRAY_SOCKET[0] + P.MIC_ARRAY_SOCKET_SIZE[0] / 2.0
    r = P.HEAD_SLOT[0]
    m = P.MIC_ARRAY_TURN
    return [(*head_at(start, m), z), (*head_at(r, m), z), (*head_at(r, m), flat), (*head_at(bend, m), flat), (x, slot, flat),
            (x, slot, P.INNER_COVER[0] - 5.0), (x, y - 4.0, P.VOICE_BOARD_Z + 3.0), (x, y, P.VOICE_BOARD_Z + 3.0)], 1


def pod_middle_plate() -> cq.Solid:
    """One flat print over the UPS and the cable tray: see params.py, MID_PLATE."""
    z0, t = P.MID_PLATE
    z1 = z0 + t
    add = [box(x0, x1, y0, y1, z0, z1) for x0, x1, y0, y1 in P.MID_OUTLINE]
    rx, ry, od, drum, high = P.POD_REEL
    fw, ft, angles = P.POD_REEL_FINGER
    add += [cyl(od, z0, z1, rx, ry), cyl(drum, z0, z1 + high, rx, ry).cut(cyl(drum - 5.0, z0 - 1, z1 + high + 1, rx, ry))]
    add += [about_z(box(od / 2 - ft, od / 2 - 0.2, -fw / 2, fw / 2, z0, z1 + high), a).translate(V(rx, ry, 0)) for a in angles]
    add += [cyl(P.MID_PAD_D, z0, P.VOICE_BOARD_Z, x, y) for x, y in voice_holes()]
    x0, x1, y0, y1, top = P.MID_LANES
    add.append(box(x0, x1, y1 - 1.2, y1, z0, top))
    x, wide, ya, yb = P.MID_CAMERA
    add += [box(x + s * (wide / 2 + 0.6) - 0.6, x + s * (wide / 2 + 0.6) + 0.6, ya, yb, z0, top) for s in (-1, 1)]
    rise = box(P.MID_RISER[0], P.MID_RISER[1], P.MID_RISER[2], P.MID_RISER[3], z0 - 1, z1 + 1)
    cut = [rise, cyl(drum - 5.0, z0 - 1, z1 + high + 1, rx, ry),
           box(rx - od / 2 - 1, rx - drum / 2 - 2.2, ry - 1.5, ry + 11.0, z0 - 1, z1 + 1),       # the camera's cable comes up here from the Pi
           box(rx - od, P.MID_HUB_NOTCH[0], ry - od, P.MID_HUB_NOTCH[1], z0 - 1, z1 + 1),
           *(box(x - P.INNER_BOSS_D / 2 - P.MID_BOSS_GAP, rx + od, ry - od, y + P.INNER_BOSS_D / 2 + P.MID_BOSS_GAP, z0 - 1, z1 + high + 1) for x, y, wall in P.INNER_SCREWS if wall == "right")]
    cut += [cyl(P.M25_CLEAR_D, z0 - 1, z1 + 1, x, y) for x, y in ups_holes() + [P.MID_POST[:2]]]
    cut += [cyl(P.M3_INSERT_D, P.VOICE_BOARD_Z - P.M3_INSERT_DEPTH, P.VOICE_BOARD_Z + 1, x, y) for x, y in voice_holes()]
    x, wide = P.MID_LANE_TIE
    cut += [box(x - wide / 2, x + wide / 2, y - 1.3, y + 1.3, z0 - 1, z1 + 1) for y in (P.MID_LANES[2] - 1.6, P.MID_LANES[3] + 1.6)]
    y = P.MID_LANE_Y[3]                                        # the tilt servo's lead comes up here, at the rear edge
    cut.append(box(P.MID_OUTLINE[0][0] - 1, P.MID_OUTLINE[0][0] + 4.0, y - 2.4, y + 2.4, z0 - 1, z1 + 1))
    return from_pod(build(add, cut)).Solids()[0]


def pod_inner_cover() -> cq.Solid:
    z0, t, gap = P.INNER_COVER
    hx, hy = P.POD_BASE_L / 2.0 - P.POD_SHELL_T - gap, P.POD_BASE_W / 2.0 - P.POD_SHELL_T - gap
    z1 = z0 + t
    r = P.POD_POST_D / 2.0 + gap
    cut = []
    for x, y, _ in P.POD_POSTS:
        sx, sy = math.copysign(1, x), (y > 0) - (y < 0)
        cut.append(box(*sorted((x - sx * r, sx * 99)), *((-r, r) if not sy else sorted((y - sy * r, sy * 99))), z0 - 1, z1 + 1))
    x1, half = P.INNER_CABLES
    cut += [box(-hx - 1, x1, -half, half, z0 - 1, z1 + 1), box(x1 - 1, *P.INNER_RIBBON[1:], z0 - 1, z1 + 1)]
    dx0, dx1, dy0, dy1 = P.INNER_DOOR
    step, deep_, _ = P.INNER_DOOR_LEDGE
    cut += [box(dx0, dx1, dy0, dy1, z1 - deep_, z1 + 1), box(dx0 + step, dx1 - step, dy0 + step, dy1 - step, z0 - 1, z1 + 1)]
    cut += [cyl(P.M25_CLEAR_D, z0 - 1, z1 + 1, x, y) for x, y, _ in P.INNER_SCREWS]
    way, _ = ribbon_line()                                     # groove: along the ribbon to its fold, then on to the slot
    wide, sunk = P.INNER_GROOVE
    (ax, ay, _), (bx, by, _), (_, sy, _) = way[2:5]
    m = math.radians(P.MIC_ARRAY_TURN)
    long = math.hypot(bx - ax, by - ay) + 4.0
    cut.append(about_z(box(-long, wide / 2, -wide / 2, wide / 2, z1 - sunk, z1 + 1), P.MIC_ARRAY_TURN).translate(V(bx, by, 0)))
    cut.append(box(bx - wide / 2, bx + wide / 2, sy, by + wide / 2, z1 - sunk, z1 + 1))
    return from_pod(build([box(-hx, hx, -hy, hy, z0, z1)], cut)).Solids()[0]


def pod_cover_door() -> cq.Solid:
    z0, t, _ = P.INNER_COVER
    x0, x1, y0, y1 = P.INNER_DOOR
    step, deep_, g = P.INNER_DOOR_LEDGE
    z1 = z0 + t
    s = step + g
    add = [box(x0 + g, x1 - g, y0 + g, y1 - g, z1 - deep_ + 0.05, z1), box(x0 + s, x1 - s, y0 + s, y1 - s, z0, z1)]
    return from_pod(build(add, [])).Solids()[0]


def head_outline(inset: float, z0: float, z1: float) -> cq.Shape:
    """The microphone head seen from above: a circle with a short nose over the
    ribbon, every line tangent to the next. `inset` = how far inside it."""
    ro, reach, half, rho = P.HEAD_OUTLINE
    cx, cy = reach - rho, half - rho
    th = math.atan2(cy, cx) + math.acos((ro - rho) / math.hypot(cx, cy))
    big, small = ro - inset, rho - inset
    n, m = (math.cos(th), math.sin(th)), (math.cos(th / 2), math.sin(th / 2))
    a, b = (big * n[0], big * n[1]), (cx + small * n[0], cy + small * n[1])
    c, e = (cx + small * m[0], cy + small * m[1]), (cx + small, cy)
    up, dn = (lambda p: V(p[0], p[1], z0)), (lambda p: V(p[0], -p[1], z0))
    arc, line = cq.Edge.makeThreePointArc, cq.Edge.makeLine
    edges = [arc(up(a), V(-big, 0, z0), dn(a)), line(dn(a), dn(b)), arc(dn(b), dn(c), dn(e)), line(dn(e), up(e)), arc(up(e), up(c), up(b)), line(up(b), up(a))]
    solid = cq.Solid.extrudeLinear(cq.Wire.assembleEdges(edges), [], V(0, 0, z1 - z0))
    return about_z(solid, P.MIC_ARRAY_TURN).translate(V(*P.MIC_ARRAY_LOCAL, 0))


def head_heights() -> tuple[float, float, float, float]:
    """Underside, inside floor, inside top, top."""
    z0 = P.POD_BASE_H + P.HEAD_GAP
    inside = P.HEAD_BOARD_Z + P.HEAD_FOAM_T
    return z0, z0 + P.HEAD_FLOOR_T, inside, inside + P.HEAD_TOP_T


def mic_head_top() -> cq.Solid:
    z0, floor, inside, top = head_heights()
    body = head_outline(0.0, z0, top)
    body = body.chamfer(P.POD_LID_EDGE, None, [e for e in body.Edges() if e.BoundingBox().zmin > top - 0.01])
    body = body.cut(head_outline(P.HEAD_WALL, z0 - 1, inside))
    boss = P.HEAD_SCREW[2]
    add = [body] + [cyl(boss, floor, inside + 0.5, *q) for q in head_screws()]
    add += [cyl(P.HEAD_PIN_D, P.HEAD_BOARD_Z - 2.7, inside + 0.5, *q) for q in ring_at(P.MIC_ARRAY_SCREWS)]
    cut = [cyl(P.M25_INSERT_D, floor - 1, floor + 5.0, *q) for q in head_screws()]
    mouth, sunk = P.MIC_HOLE_MOUTH
    for q in ring_at(P.MIC_ARRAY_SOUND):
        cut += [cyl(P.MIC_HOLE_D, inside - 1, top + 1, *q), cyl(P.MIC_MESH[0], inside - 1, inside + P.MIC_MESH[1], *q),
                cq.Solid.makeCone(mouth / 2, P.MIC_HOLE_D / 2, sunk, V(*q, top), V(0, 0, -1))]
    return from_pod(build(add, cut)).Solids()[0]


def mic_head_floor() -> cq.Solid:
    z0, floor, _, _ = head_heights()
    od, inner, thick = P.MIC_PAD
    low = P.HEAD_BOARD_Z - P.MIC_ARRAY[2] - thick              # top of the pillars; the soft pads lie on them
    pins = ring_at(P.MIC_ARRAY_SCREWS)
    add = [head_outline(P.HEAD_WALL + 0.2, z0, floor)] + [cyl(od, z0, low, *q) for q in pins]
    cut = [cyl(P.HEAD_GUIDE_HOLE, z0 - 1, floor + 1, *q) for q in head_guides()] + [cyl(P.HEAD_CORD[2], z0 - 1, floor + 1, *P.HEAD_CORD[:2])] + [head_slot(*P.HEAD_SLOT[1:], z0 - 1, floor + 1)]
    cut += [cyl(P.HEAD_PIN_D + 0.4, low - 1.2, low + 1, *q) for q in pins]
    for q in head_screws():
        cut += [cyl(P.M25_CLEAR_D, z0 - 1, floor + 1, *q), csk(P.M25_CSK_D + 0.2, P.M25_CLEAR_D, V(*q, z0), V(0, 0, 1))]
    return from_pod(build(add, cut)).Solids()[0]


def pod_hub_holder() -> cq.Solid:
    """Back plate on two pads of the front wall, with a shelf above the speaker.
    It goes round the pod's middle post."""
    shelf, plate, rear = P.HUB_HOLDER
    y0, y1 = P.HUB_HOLDER_Y
    x1 = P.POD_BASE_L / 2.0 - P.POD_SHELL_T - P.M3_HUB_PAD
    x0, z0, top = x1 - plate, P.POD_HUB_Z - shelf, P.HUB_HOLDER_TOP
    add = [box(x0, x1, y0, y1, z0, top), box(rear, x1, y0, y1, z0, z0 + shelf)]
    gx, gy = P.HUB_HOLDER_GAP
    cut = [box(gx, x1 + 1, -gy, gy, z0 - 1, top + 1)]
    for y, z in P.HUB_PAD:
        cut += [cyl_x(P.M3_CLEAR_D, x0 - 1, x1 + 1, y, z), csk(P.M3_CSK_D + 0.4, P.M3_CLEAR_D, V(x0, y, z), V(1, 0, 0))]
    for y in P.HUB_STRAP_Y:
        cut.append(box(*P.HUB_STRAP_SLOT, y - 5.5, y + 5.5, z0 - 1, z0 + shelf + 1))
    return from_pod(build(add, cut)).Solids()[0]


def pod_cable_tray() -> cq.Solid:
    """Trough for the spare HDMI cable, the power channel along its side, and
    flat arms to the four UPS standoffs. pod_middle_plate is its lid. Its top
    edge, middle rib and arms are level, so it prints upside down."""
    x0, x1, y0, y1, z0, z1 = P.POD_TRAY
    w, floor = P.POD_TRAY_WALL
    rx0, rx1 = P.POD_TRAY_RIB
    n0, n1, down = P.POD_TRAY_IN
    cx1, cy1, cz0, cw = P.POD_CHANNEL
    et, ew = P.POD_TRAY_EAR
    mid = (y0 + y1) / 2.0
    room = box(x0 + w, x1 - w, y0 + w, y1 - w, z0 + floor, z1 + 1).cut(box(rx0, rx1, mid - w / 2, mid + w / 2, z0, z1 + 2))
    # the shared wall reaches down to the channel's floor
    add = [box(x0, x1, y0, y1, z0, z1), box(x0, cx1, y1 - w, cy1, cz0, z1)]
    cut = [room, box(x0 - 1, cx1 + 1, y1, cy1 - cw, cz0 + cw, z1 + 1),
           box(x1 - w - 1, x1 + 1, n0, n1, z1 - down, z1 + 1),
           box(*P.POD_CHANNEL_DROP, y1, cy1 - cw, cz0 - 1, cz0 + cw + 1)]
    (ax0, ay0), (_, ay1), (ax1, _), _ = sorted(ups_holes())
    h = ew / 2.0
    lo, hi = z1 - et, z1
    add += [box(ax0 - h, ax0 + h, ay0 - h, ay1 + h, lo, hi), box(ax0 - h, x0 + 6.0, cy1 - cw, ay0 + h, lo, hi),          # rear arm, over the leads
            box(ax1 - h - 11.0, ax1 - h - 3.0, cy1 - cw, ay1 + h, lo, hi),                                               # front arm, beside the header
            box(ax1 - h - 11.0, ax1 + h, ay0 - h, ay0 + h, lo, hi), box(ax1 - h - 11.0, ax1 + h, ay1 - h, ay1 + h, lo, hi)]
    cut += [cyl(P.M25_CLEAR_D, lo - 1, hi + 1, x, y) for x, y in ups_holes()]
    return from_pod(build(add, cut)).Solids()[0]


def post_seat() -> tuple[list[cq.Solid], list[cq.Solid]]:
    """(add, cut) for the place where the mast's post bolts on, mast frame.
    The steel nuts slide in from the +t side."""
    z0, z1 = P.WIFI_FLANGE[1], P.WIFI_PAD_TOP
    face, t0, t1, p0, _ = P.WIFI_POST
    ct, reach, gap = P.WIFI_CHEEK
    mid = (t0 + t1) / 2.0
    flats, tall, skin = P.WIFI_NUT
    add = [box(face - 9.0, face, t0 - gap - ct, t1 + gap + ct, z0, z1),
           box(face - 1, face + reach, t0 - gap - ct, t0 - gap, z0, z1), box(face - 1, face + reach, t1 + gap, t1 + gap + ct, z0, z1),
           box(face - 1, face + reach, t0 - gap - 1, t1 + gap + 1, z0, p0 - 0.2)]               # the post stands on this
    cut = []
    for z in P.WIFI_POST_SCREW_Z:
        cut += [cyl_x(P.M3_CLEAR_D, face - 8.0, face + 1, mid, z),
                box(face - skin - tall, face - skin, mid - flats / math.sqrt(3) - 0.2, t1 + gap + ct + 1, z - flats / 2, z + flats / 2)]
    return add, cut


def wifi_mast_bracket() -> cq.Solid:
    """Round the pod's right rear corner; the post bolts to its end."""
    t, z0, z1 = P.WIFI_FLANGE
    hx, hy = P.POD_BASE_L / 2.0, P.POD_BASE_W / 2.0
    ex, ey = P.WIFI_FLANGE_END
    face, t0, t1, _, _ = P.WIFI_POST
    seat, nuts = post_seat()
    end = mast_place(cq.Vertex.makeVertex(face - 5.0, (t0 + t1) / 2.0, 0)).Center()
    add = [box(-hx - t, ex, -hy - t, -hy, z0, z1), box(-hx - t, -hx, -hy - t, ey, z0, z1),
           bar(-hx - 1.5, -hy - 1.5, end.x, end.y, P.WIFI_ARM_W, z0, z1)] + [mast_place(p) for p in seat]
    # gutter for the USB cable, from the slot in the pod's right wall to the post; 45 degrees underneath
    g0, g1, floor, top = P.WIFI_GUTTER
    w = 2.0
    far = -90.0
    out = [(g0 - 4.0, floor - w - (g1 - g0) - 4.0), (g1, floor - w), (g1, top), (g1 - w, top), (g1 - w, floor), (g0 + w, floor), (g0 + w, top), (g0, top), (g0 - 4.0, top - 4.0)]
    gutter = prism_x(out, far, face)
    outside = cq.Compound.makeCompound([box(-hx - 99, hx, -hy - 99, -hy, -1, 99)])
    add += [p for p in mast_place(gutter).intersect(outside).Solids()]
    x, wide, sz = P.POD_WIFI_SLOT
    cut = [box(-hx, hx, -hy, hy, z0 - 1, 99), box(x - wide / 2 - 1.0, x + wide / 2 + 1.0, -hy - 12.0, -hy + 1, sz - 1.0, 99),
           mast_place(prism_x([(g1 - w, floor), (g1 - w, top + 9), (g0 + w, top + 9), (g0 + w, floor)], far, face + 9.0))] + [mast_place(p) for p in nuts]
    for x, z in P.WIFI_SIDE_SCREW:
        cut += [cyl_y(P.M3_CLEAR_D, -hy - t - 1, -hy + 1, x, z), cyl_y(P.M3_HEAD_D + 0.8, -hy - t - 60, -hy - t, x, z)]
    for y, z in P.WIFI_REAR_SCREW:
        cut += [cyl_x(P.M3_CLEAR_D, -hx - t - 1, -hx + 1, y, z), cyl_x(P.M3_HEAD_D + 0.8, -hx - t - 60, -hx - t, y, z)]
    return from_pod(build(add, cut)).Solids()[0]


def wifi_mast_post() -> cq.Solid:
    """Post, plate and ledge for the adapter. Its whole -t side is flat: it lies
    on that side to print, so the layers run along the post."""
    face, t0, t1, z0, z1 = P.WIFI_POST
    pt, pw, p0, p1 = P.WIFI_PLATE
    lw, lh = P.WIFI_LIP
    lt, reach, open_w = P.WIFI_LEDGE
    front = -P.WIFI_SIZE[0] / 2.0 - 1.0                         # 1 of foam behind the adapter
    back, half = front - pt, pw / 2.0
    za = P.WIFI_MAST_Z
    slope = back - face
    add = [prism_y([(face, z0), (front, z0), (front, z1 + slope), (back, z1 + slope), (face, z1)], t0, t1),
           box(back, front, -half, half, p0, p1),
           box(front - 1, front + lh, -half, -half + lw, p0, p1),
           # the far lip is sloped underneath, as it prints
           cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(front - 1, half - lw - lh, p0), V(front, half - lw - lh, p0), V(front + lh, half - lw, p0),
                                                       V(front + lh, half, p0), V(front - 1, half, p0)], close=True), [], V(0, 0, p1 - p0))]
    add += [box(front - 1, front + 1 + reach, *sorted((s * open_w / 2.0, s * half)), za - lt, za) for s in (-1, 1)]
    cut = [box(front, front + 20, -P.WIFI_SIZE[1] / 2.0 - 0.3, P.WIFI_SIZE[1] / 2.0 + 0.3, za, p1 + 1)]       # the adapter's own room
    high, deep_in = P.WIFI_STRAP_NOTCH
    for z in P.WIFI_STRAP_Z:
        for s in (-1, 1):
            cut.append(box(face - 1, front + lh + 1, *sorted((s * (half - deep_in), s * (half + 1))), z - high / 2, z + high / 2))
    mid = (t0 + t1) / 2.0
    for z in P.WIFI_POST_SCREW_Z:
        cut += [cyl_x(P.M3_CLEAR_D, face - 1, front + 1, mid, z), cyl_x(P.M3_HEAD_D, front - P.WIFI_POST_HEAD, front + 1, mid, z)]
    # the cable's room in front of the post: the extension's socket stands in it, under the adapter
    r1, far, w, c0, c1 = P.WIFI_TUBE
    add += [box(front - 0.5, r1 + w, t0, far, c0, c1)]
    cut += [box(front, r1, t0 + w, far - w, c0 - 1, c1 + 1), box(front - w - 0.1, front + 0.1, t1 + P.WIFI_CHEEK[2] + P.WIFI_CHEEK[0] + 0.5, far - w, c0 - 1, P.WIFI_TUBE_IN)]
    add += [box(front - w, front, t1 - 1, far, c0, c1)]
    cut.append(cyl_x(P.M3_HEAD_D + 1.2, r1 - 1, r1 + w + 1, mid, P.WIFI_POST_SCREW_Z[1]))       # for the driver
    return from_pod(mast_place(build(add, cut))).Solids()[0]


# --------------------------------------------------------------------------
# lid interface: what the pan tower bolts to
# --------------------------------------------------------------------------
def lid_dock(lid_t: float) -> tuple[list[cq.Shape], list[cq.Shape]]:
    """(add, cut) for the pod lid: bosses under it, insert holes, pin holes
    and the cable slot."""
    add, cut = [], []
    bottom = -lid_t - P.DOCK_BOSS_DEPTH
    for x, y in P.DOCK_BOLT_POS + P.DOCK_DOWEL_POS:
        add.append(cyl(P.DOCK_BOSS_D, bottom, -lid_t / 2.0, x, y))
    for x, y in P.DOCK_BOLT_POS:
        cut.append(cyl(P.M3_INSERT_D, -P.M3_INSERT_DEPTH, 1, x, y))
        cut.append(cyl(P.M3_CLEAR_D, bottom + 1, 0, x, y))       # room for the screw end
        cut.append(flare(P.M3_INSERT_D, 0, -1, x, y))
    for d, (x, y) in zip(P.DOCK_DOWEL_D, P.DOCK_DOWEL_POS):
        cut.append(cyl(d, P.DOCK_DOWEL_PROTRUDE - P.DOCK_DOWEL_LEN, 1, x, y))
        cut.append(flare(d, 0, -1, x, y))
    sx, sy = P.DOCK_CABLE_SLOT
    cut.append(box(P.DOCK_CABLE_SLOT_DX - sx / 2, P.DOCK_CABLE_SLOT_DX + sx / 2,
                   -sy / 2, sy / 2, -lid_t - 1, 1))
    c = P.DOCK_CABLE_SLOT_EDGE
    for z, into in ((0.0, -c), (-lid_t, c)):
        cut.append(cq.Workplane("XY").rect(sx + 2 * c, sy + 2 * c).workplane(offset=into).rect(sx, sy)
                   .loft(combine=True).val().translate(V(P.DOCK_CABLE_SLOT_DX, 0, z)))
    return add, cut


# --------------------------------------------------------------------------
# printed parts: fixed half
# --------------------------------------------------------------------------
def stop_post_deg() -> float:
    """Angle of each stop post from the front, so the hub lug (at the rear)
    touches it at PAN_STOP_DEG."""
    return 180.0 - P.PAN_STOP_DEG - 2.0 * P.PAN_STOP_HALF_DEG


def stop_wedge(r0: float, r1: float, z0: float, z1: float) -> cq.Solid:
    """Block with radial sides, so the lug and the post meet face to face."""
    t = math.tan(math.radians(P.PAN_STOP_HALF_DEG))
    wire = cq.Wire.makePolygon([V(r0, -r0 * t, z0), V(r1, -r1 * t, z0), V(r1, r1 * t, z0), V(r0, r0 * t, z0)],
                               close=True)
    return cq.Solid.extrudeLinear(wire, [], V(0, 0, z1 - z0))


def pan_tower() -> cq.Solid:
    f = P.PAN_FLANGE / 2.0
    od = P.PAN_TOWER_D
    seat = P.PAN_BEARING[1] + P.PAN_BEARING_SEAT_CLEAR
    z1, z2 = P.PAN_BEARING_LOW_Z, P.PAN_BEARING_TOP_Z
    zc0, zc1 = P.PAN_CLAMP_Z
    r0, r1 = P.PAN_STOP_R
    wall = P.PAN_POCKET_WALL

    add = [
        box(-f, f, -f, f, 0, P.PAN_FLANGE_T),
        rounded(cyl(od, 0, P.PAN_TOWER_H), P.EDGE_ROUND, (od / 2, 0, P.PAN_TOWER_H)),
        box(0, P.PAN_POCKET_X + wall, -P.PAN_POCKET_HALF_Y - wall, P.PAN_POCKET_HALF_Y + wall,
            0, P.PAN_POCKET_TOP_Z + wall),
        rounded(box(P.PAN_CLAMP_X, -20.0, -P.PAN_CLAMP_HALF_Y, P.PAN_CLAMP_HALF_Y, zc0, zc1),
                P.EDGE_ROUND, (P.PAN_CLAMP_X, 0, zc1)),
    ]
    for s in (-1, 1):
        add.append(about_z(stop_wedge(r0, r1, 0, P.PAN_STOP_TOP_Z), s * stop_post_deg()))

    cut = [
        cyl(P.PAN_CAVITY_D, -1, z1),
        cyl(seat, z1 - 1, z1 + P.PAN_BEARING[2]),
        cyl(P.PAN_BEARING_RIB_D, z1, z2 + 1),
        cyl(seat, z2, P.PAN_STOP_TOP_Z + 1),
        box(0, P.PAN_POCKET_X, -P.PAN_POCKET_HALF_Y, P.PAN_POCKET_HALF_Y, -1, P.PAN_POCKET_TOP_Z),
        box(-f - 1, 0, -P.PAN_LEAD_HALF_Y, P.PAN_LEAD_HALF_Y, -1, P.PAN_LEAD_TOP_Z),
        box(P.PAN_CLAMP_STRAP_X[0], P.PAN_CLAMP_STRAP_X[1], -f, f, *P.PAN_CLAMP_STRAP_Z),
    ]
    cut += [cyl(P.M3_CLEAR_D, -1, P.PAN_FLANGE_T + 1, x, y) for x, y in P.DOCK_BOLT_POS]
    cut += [cyl(d + P.DOCK_DOWEL_SLIP, -1, P.DOCK_DOWEL_HOLE_DEPTH, x, y)
            for d, (x, y) in zip(P.DOCK_DOWEL_D, P.DOCK_DOWEL_POS)]
    roof = P.PAN_TRAY_LUG_Z[1] + P.PAN_TRAY_SHIM
    half = P.PAN_TRAY_LUG_HALF_W + P.PAN_TRAY_LUG_GAP
    for x, y, a in tray_screws():
        add.append(cyl(2 * (half + P.PAN_TRAY_BOSS_WALL), 0, roof + P.M3_INSERT_DEPTH + 3, x, y))
        cut += [cyl(2 * half, -1, roof, x, y),
                about_z(box(15, P.PAN_TRAY_SCREW_R, -half, half, -1, roof), a),
                cyl(P.M3_INSERT_D, roof - 1, roof + P.M3_INSERT_DEPTH + 1, x, y)]
    return build(add, cut)


def tray_screws() -> list[tuple[float, float, float]]:
    r = P.PAN_TRAY_SCREW_R
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), a) for a in P.PAN_TRAY_SCREW_DEG]


def pan_tray() -> cq.Solid:
    gap = P.PAN_TRAY_GAP
    r = P.PAN_CAVITY_D / 2.0 - gap
    top = P.PAN_TRAY_TOP_Z
    under = top - P.PAN_TRAY_PLATE_T
    ch = P.PAN_TRAY_CHANNEL_HALF_Y
    hy = P.PAN_POCKET_HALF_Y - gap
    b0, b1, bv, _ = P.SERVO_LOW_BUMP
    p0, p1 = P.SERVO_PLUG_A
    pv = P.SERVO_PLUG_HALF_V
    add = [
        cyl(2 * r, P.PAN_TRAY_BOTTOM_Z, top),
        box(0, P.PAN_POCKET_X - gap, -hy, hy, under, top),
    ]
    cut = [
        box(-40, 40, -ch, ch, -1, under),                         # leads run here
        cyl(P.SERVO_HORN_D + 1.0, under - 1, top + 1),            # shaft end, and the idler horn if fitted
        box(0, p1, -7, 7, under - 1, top + 1),
        box(p0 - gap, p1 + gap, -pv - gap, pv + gap, under - 1, top + 1),
        box(p1, b1 + gap, -bv - gap, bv + gap, under - 1, top + 1),
    ]
    for a in P.SERVO_CASE_HOLES_LOW_A:
        for s in (-1, 1):
            cut.append(cyl(P.M2_CLEAR_D, under - 1, top + 1, a, s * P.SERVO_CASE_HOLES_V))
            cut.append(cyl(P.M2_HEAD_D, under - 1, top - P.PAN_TRAY_SEAT, a, s * P.SERVO_CASE_HOLES_V))
    w = P.PAN_TRAY_LUG_HALF_W
    for x, y, a in tray_screws():
        add += [cyl(2 * w, *P.PAN_TRAY_LUG_Z, x, y),
                about_z(box(20, P.PAN_TRAY_SCREW_R, -w, w, *P.PAN_TRAY_LUG_Z), a)]
        # below the lug: room for the washer and the screw head
        cut += [cyl(P.PAN_TRAY_SCREW_CLEAR_D, -1, 20, x, y),
                about_z(box(P.PAN_TRAY_SCREW_R - w, 40, -w, w, -1, P.PAN_TRAY_LUG_Z[0]), a)]
    return build(add, cut)


def pan_spacer() -> cq.Solid:
    z0 = P.PAN_BEARING_LOW_Z + P.PAN_BEARING[2]
    z1 = z0 + P.PAN_BEARING_GAP
    e = P.PAN_SPACER_END_H
    slope = (P.PAN_SPACER_MID_D - P.PAN_BEARING_SHOULDER_D) / 2.0       # 45 degrees
    r0, r1 = P.PAN_BEARING_SHOULDER_D / 2.0, P.PAN_SPACER_MID_D / 2.0
    return build([cyl(P.PAN_BEARING_SHOULDER_D, z0, z1),
                  cq.Solid.makeCone(r0, r1, slope, V(0, 0, z0 + e)),
                  cyl(P.PAN_SPACER_MID_D, z0 + e + slope, z1 - e - slope),
                  cq.Solid.makeCone(r1, r0, slope, V(0, 0, z1 - e - slope))],
                 [cyl(P.PAN_BEARING[0] + P.PAN_JOURNAL_CLEAR, z0 - 1, z1 + 1)])


# --------------------------------------------------------------------------
# printed parts: panning half
# --------------------------------------------------------------------------
def coupler_screws() -> list[tuple[float, float]]:
    r = P.PAN_COUPLER_SCREW_R
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (0, 120, 240)]


def pan_coupler() -> cq.Solid:
    z0, z1 = P.PAN_HORN_TOP_Z, P.PAN_BEARING_LOW_Z
    cut = [cyl(P.PAN_COUPLER_BORE_D, z0 - 1, z1 + 1),
           cyl(P.SERVO_HORN_BC - P.M3_HEAD_D + 0.6, z1 - P.PAN_COUPLER_CBORE, z1 + 1)]      # opens into the four counterbores: only 0.2 would stay between them
    for x, y in horn_holes():
        cut.append(cyl(P.M3_CLEAR_D, z0 - 1, z1 + 1, x, y))
        cut.append(cyl(P.M3_HEAD_D, z1 - P.PAN_COUPLER_CBORE, z1 + 1, x, y))
    depth = (P.M3_CSK_D - P.M3_CLEAR_D) / 2.0
    for x, y in coupler_screws():
        cut.append(cyl(P.M3_CLEAR_D, z0 - 1, z1 + 1, x, y))
        cut.append(cq.Solid.makeCone(P.M3_CSK_D / 2.0, P.M3_CLEAR_D / 2.0, depth, V(x, y, z0)))
    return build([cyl(P.PAN_BEARING_SHOULDER_D, z0, z1)], cut)


def pan_hub() -> cq.Solid:
    z0 = P.PAN_BEARING_LOW_Z + P.PAN_HUB_CLAMP_GAP
    zc = P.PAN_TOWER_H
    zf = zc + P.PAN_HUB_COLLAR_H
    z1 = P.PAN_HUB_TOP_Z
    add = [
        cyl(P.PAN_BEARING[0] - P.PAN_JOURNAL_CLEAR, z0, zf),
        cyl(P.PAN_BEARING_SHOULDER_D, zc, zf),
        cyl(P.PAN_HUB_FLANGE_D, zf, z1),
        # cables can rub on the lug, so its outer edges are round
        about_z(rounded(stop_wedge(20.0, P.PAN_HUB_LUG_R, zf, z1), P.EDGE_ROUND_SMALL,
                        (P.PAN_HUB_LUG_R, 0, zf), (P.PAN_HUB_LUG_R, 0, z1),
                        *[(P.PAN_HUB_LUG_R, s * P.PAN_HUB_LUG_R * math.tan(math.radians(P.PAN_STOP_HALF_DEG)),
                           (zf + z1) / 2) for s in (-1, 1)]), 180.0),
    ]
    cut = [cyl(P.PAN_HUB_BORE_D, z0 - 1, z1 + 1)]
    cut += [cyl(P.M3_INSERT_D, z0 - 1, z0 + P.M3_INSERT_DEPTH + 1, x, y) for x, y in coupler_screws()]
    # through holes: nothing pushes down onto the bearing when the inserts go in
    cut += [cyl(P.M3_INSERT_D, zf - 1, z1 + 1, x, y) for x, y in P.MAST_BOLT_POS]
    return build(add, cut)


def mast_face_dir() -> tuple[float, float]:
    """Unit vector (x, z) up the mast's rear cable face."""
    (x0, z0), (x1, z1) = P.MAST_CABLE_FACE
    n = math.hypot(x1 - x0, z1 - z0)
    return (x1 - x0) / n, (z1 - z0) / n


def mast_face_point(along: float, off: float) -> tuple[float, float]:
    """(x, z) at `along` the face from the clamp's middle and `off` its surface."""
    dx, dz = mast_face_dir()
    (x0, z0), _ = P.MAST_CABLE_FACE
    s = (P.MAST_CLAMP_Z - z0) / dz + along
    return x0 + dx * s - dz * off, z0 + dz * s + dx * off


def display_mast() -> cq.Solid:
    z0 = P.PAN_HUB_TOP_Z
    zf = z0 + P.MAST_FOOT_T
    hy = P.MAST_POST_HALF_Y
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    fit, wall = P.SERVO_FIT, P.MAST_CRADLE_WALL
    hv = P.SERVO_BODY_HALF_V
    y_idler = P.MAST_TILT_Y0
    y_driven = y_idler + P.SERVO_TOP_FACE[3]
    x_in = ax - P.SERVO_BODY_A[1] - fit            # inner face of the back wall
    x_back = x_in - wall
    z_lo, z_hi = az - hv - fit, az + hv + fit      # inside of the cradle
    y_lo, y_hi = y_idler + P.SERVO_LOW_FACE[3] - fit, y_driven + fit
    t0, t1, tv, tu = P.SERVO_TOP_BUMP
    xr, xf, xi = P.MAST_CRADLE_ROOF_X, P.MAST_CRADLE_FLOOR_X, P.MAST_CRADLE_IDLER_X
    zb = z_lo - wall

    add = [
        rounded(cyl(P.PAN_HUB_FLANGE_D, z0, zf), P.EDGE_ROUND, (P.PAN_HUB_FLANGE_D / 2, 0, zf)),
        rounded(prism_y(P.MAST_POST_XZ, -hy, hy), P.EDGE_ROUND, *[(x, 0, z) for x, z in P.MAST_CABLE_FACE]),
        # cradle: back wall, roof, two cheeks, floor
        box(x_back, x_in, y_lo - wall, y_hi + wall, zb, z_hi + wall),
        box(x_back, xr, y_lo - wall, y_hi + wall, z_hi, z_hi + wall),
        box(x_back, xi, y_lo - wall, y_lo, zb, z_hi + wall),
        box(x_back, xr, y_hi, y_hi + wall, zb, z_hi + wall),
        box(x_back, xf, y_lo + 1.0, y_hi - 1.0, zb, z_lo),
        box(x_back, xi, y_lo - wall, y_hi + wall, zb, z_lo),
        box(x_back, xr, y_lo, y_hi + wall, zb, z_lo),
        # 45 degree gussets under the cradle, so it prints without supports
        *[prism_x([(0, zb + 1), (y, zb + 1), (y, zb), (s * hy, zb - (abs(y) - hy)), (0, zb - (abs(y) - hy))],
                  x_back, x1)
          for s, y, x1 in ((-1, y_lo - wall, xi), (1, y_hi + wall, xr),
                           (-1, y_lo + 1.0, xf - 6.0), (1, y_hi - 1.0, xf - 6.0))],
    ]

    cut = [
        # the servo's raised area slides in from the front
        box(ax - t1 - fit, xr + 1, y_hi - 1, y_idler + tu + fit, az - tv - fit, az + tv + fit),
        prism_y([mast_face_point(s, -t) for s, t in (
            (-P.MAST_CLAMP_STRAP[0] / 2, P.MAST_CLAMP_STRAP_IN),
            (P.MAST_CLAMP_STRAP[0] / 2, P.MAST_CLAMP_STRAP_IN),
            (P.MAST_CLAMP_STRAP[0] / 2, P.MAST_CLAMP_STRAP_IN + P.MAST_CLAMP_STRAP[1]),
            (-P.MAST_CLAMP_STRAP[0] / 2, P.MAST_CLAMP_STRAP_IN + P.MAST_CLAMP_STRAP[1]))], -20, 20),
    ]
    for x, y in P.MAST_BOLT_POS:
        cut.append(cyl(P.M3_CLEAR_D, z0 - 1, zf + 1, x, y))
    seat = P.MAST_CRADLE_SEAT
    for s in (-1, 1):
        z = az + s * P.SERVO_CASE_HOLES_V
        xl, xt = ax - P.SERVO_CASE_HOLES_LOW_A[1], ax - P.SERVO_CASE_HOLES_TOP_A[1]
        cut += [cyl_y(P.M2_CLEAR_D, y_lo - 10, y_lo + 1, xl, z),
                cyl_y(P.M2_HEAD_D, y_lo - 10, y_lo - seat, xl, z),
                cyl_y(P.M2_CLEAR_D, y_hi - 1, y_hi + 10, xt, z),
                cyl_y(P.M2_HEAD_D, y_hi + seat, y_hi + 10, xt, z)]
    # tilt stops
    down, up = P.DISPLAY_TILT_STOP_DEG
    a, b = (plate_point(up, h) for h in P.MAST_STOP_UP)
    roof = z_hi + wall - 1.0
    add += [prism_y([(x_back + 1.0, roof), (xr, roof), a, b, (b[0] - 7.0, b[1])], *ys) for ys in P.MAST_STOP_UP_Y]
    a, b = (plate_point(down, h) for h in P.MAST_STOP_DOWN)
    xp = P.MAST_POST_XZ[1][0]
    add.append(prism_y([(xp, a[1]), a, b, (xp, b[1] - (b[0] - xp))], -hy, hy))
    mast = build(add, cut)
    return rounded(mast, P.EDGE_ROUND, (x_back, 0, z_hi + wall), (xr, 0, z_hi + wall)).Solids()[0]


def plate_point(tilt: float, height: float) -> tuple[float, float]:
    """(x, z) of a point on the back of vesa_bracket's plate, tilted; `height`
    is measured on the plate, from the tilt axis."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    dx = P.VESA_STANDOFF_DX - P.VESA_BRACKET_T
    return (P.DISPLAY_TILT_OFFSET_X + dx * c - height * s, P.DISPLAY_TILT_OFFSET_Z + dx * s + height * c)


def cable_bar() -> cq.Solid:
    """Own frame: x along the cable, y across, z = 0 on the clamp face."""
    t, hw = P.CABLE_BAR_T, P.CABLE_BAR_W / 2.0
    hl = P.CABLE_BAR_STRAP_L / 2.0
    el, ew = P.CABLE_BAR_EAR
    end = hl + el
    bar = build([box(-end, end, -hw, hw, 0, t)]
                + [box(min(s * hl, s * end), max(s * hl, s * end), -hw - ew, hw + ew, 0, t) for s in (-1, 1)])
    # the bundle leaves over the two upper end edges
    return rounded(bar, P.EDGE_ROUND, (end, 0, t), (-end, 0, t)).Solids()[0]


def cable_bars() -> list[cq.Solid]:
    """The bars in place: tower clamp, mast clamp."""
    bar = cable_bar()
    dx, dz = mast_face_dir()
    x, z = mast_face_point(0.0, 0.0)
    low = cq.Plane(origin=(P.PAN_CLAMP_X, 0, sum(P.PAN_CLAMP_STRAP_Z) / 2.0), xDir=(0, 0, 1), normal=(-1, 0, 0))
    top = cq.Plane(origin=(x, 0, z), xDir=(dx, 0, dz), normal=(-dz, 0, dx))
    return [bar.moved(cq.Location(p)) for p in (low, top)]


# --------------------------------------------------------------------------
# printed part: tilting yoke
# --------------------------------------------------------------------------
def yoke_faces() -> tuple[float, float]:
    """Y of the inner faces of the two arms (idler side, driven side)."""
    return (P.MAST_TILT_Y0 + P.SERVO_IDLER_U[0] - P.YOKE_IDLER_GAP,
            P.MAST_TILT_Y0 + P.SERVO_HORN_U[1])


def yoke_seat(side: int) -> float:
    return P.YOKE_SEAT if side > 0 else P.YOKE_SEAT_IDLER


def vesa_bracket() -> cq.Solid:
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    x1 = ax + P.VESA_STANDOFF_DX
    x0 = x1 - P.VESA_BRACKET_T
    hw, hh = P.VESA_BRACKET_W / 2.0, P.VESA_BRACKET_H / 2.0
    r, t, g = P.YOKE_ARM_R, P.YOKE_ARM_T, P.YOKE_GUSSET
    gh, gd = P.YOKE_GROOVE
    y_i, y_d = yoke_faces()
    add = [box(x0, x1, -hw, hw, az - hh, az + hh)]
    cut = []
    for y_in, s in ((y_i, -1), (y_d, 1)):
        y_out = y_in + s * t
        lo, hi = min(y_in, y_out), max(y_in, y_out)
        add += [box(ax, x0 + 1, lo, hi, az - r, az + r), cyl_y(2 * r, lo, hi, ax, az)]
        if s < 0:
            cut.append(box(ax - r - 1, ax + gh / 2, y_in - gd, y_in, az - gh / 2, az + gh / 2))
        else:
            cut.append(cyl_y(P.YOKE_CENTRE_HOLE_D, lo - 1, hi + 1, ax, az))
        for hx, hz in horn_holes():
            cut.append(cyl_y(P.M3_CLEAR_D, lo - 1, hi + 1, ax + hx, az + hz))
            cut.append(cyl_y(P.M3_HEAD_D, y_in + s * yoke_seat(s), y_out + s, ax + hx, az + hz))
    # gussets on the idler side and above/below the driven arm (its outer face
    # stays flat, because the cables are strapped to it)
    y_o = y_i - t
    add.append(cq.Solid.extrudeLinear(
        cq.Wire.makePolygon([V(x0, y_o, az - r), V(x0 - g, y_o, az - r), V(x0, y_o - g, az - r)],
                            close=True), [], V(0, 0, 2 * r)))
    for s in (-1, 1):
        add.append(prism_y([(x0, az + s * r), (x0 - g, az + s * r), (x0, az + s * (r + g))],
                           y_d, y_d + t))
    cut.append(box(x0 - 1, x1 + 1, P.YOKE_NOTCH_Y, hw + 1, az - P.YOKE_NOTCH_HALF_Z, az + P.YOKE_NOTCH_HALF_Z))
    for sy in (-1, 1):
        for sz in (-1, 1):
            cut.append(cyl_x(P.VESA_HOLE_D, x0 - 1, x1 + 1, sy * P.VESA_PITCH / 2, az + sz * P.VESA_PITCH / 2))
    return build(add, cut)


# --------------------------------------------------------------------------
# display: housing, back, cable cover. d = depth behind the glass
# front, u = height from the tilt axis.
# --------------------------------------------------------------------------
def deep(d: float) -> float:
    """x of a depth behind the glass front."""
    return P.DISPLAY_TILT_OFFSET_X + P.VESA_STANDOFF_DX + P.DISPLAY_HOUSING_DEPTH - d


def dbox(d0: float, d1: float, y0: float, y1: float, u0: float, u1: float) -> cq.Solid:
    z = P.DISPLAY_TILT_OFFSET_Z
    return box(deep(d1), deep(d0), y0, y1, z + u0, z + u1)


def dcyl(dia: float, d0: float, d1: float, y: float, u: float) -> cq.Solid:
    return cyl_x(dia, deep(d1), deep(d0), y, P.DISPLAY_TILT_OFFSET_Z + u)


def dslab(d0: float, d1: float, inset: float) -> cq.Solid:
    """The housing's outline, `inset` smaller all round."""
    w, h = P.DISPLAY_HOUSING_W - 2 * inset, P.DISPLAY_HOUSING_H - 2 * inset
    return (cq.Workplane("YZ").box(w, h, d1 - d0).edges("|X").fillet(P.HOUSING_CORNER_R - inset).val()
            .translate(V(deep((d0 + d1) / 2.0), 0, P.DISPLAY_TILT_OFFSET_Z)))


def dcsk(y: float, u: float) -> cq.Solid:
    """M3 countersink in the outer face of the back."""
    return csk(P.M3_CSK_D, P.M3_CLEAR_D, V(deep(P.DISPLAY_HOUSING_DEPTH), y, P.DISPLAY_TILT_OFFSET_Z + u), V(1, 0, 0))


def ear_holes() -> list[tuple[float, float]]:
    return rect_holes((0.0, 0.0), (P.DISPLAY_HOLE_PITCH_Y, P.DISPLAY_HOLE_PITCH_Z))


def back_depth() -> float:
    """Depth of the inner face of the back."""
    return P.DISPLAY_HOUSING_DEPTH - P.DISPLAY_HOUSING_WALL_T


def display_lcd() -> cq.Solid:
    """The bought display, from the vendor's STEP model."""
    gw, gh, gt = P.DISPLAY_GLASS
    hw, hh = P.DISPLAY_PANEL_W / 2.0, P.DISPLAY_PANEL_H / 2.0
    bh, ew = P.DISPLAY_BODY_H / 2.0, P.DISPLAY_EAR_W
    d0 = P.DISPLAY_EAR_D
    d1 = d0 + P.DISPLAY_BOARD_T
    y0, y1, u0, u1, h0, h1 = P.DISPLAY_HDMI
    add = [dbox(0, gt, -gw / 2, gw / 2, P.DISPLAY_GLASS_U - gh / 2, P.DISPLAY_GLASS_U + gh / 2),
           dbox(gt - 0.5, d0 + 0.5, -gw / 2 + 5, gw / 2 - 5, -bh + 8, bh - 5),
           dbox(d0, d1, -hw, hw, -bh, bh),
           dbox(d1 - 0.5, h1, y0, y1, u0, u1)]
    add += [dbox(d0, d1, min(s * (hw - ew), s * hw), max(s * (hw - ew), s * hw), -hh, hh) for s in (-1, 1)]
    w, u_d0, u_d1 = P.DISPLAY_USB_SIZE
    bw, bl, bd = P.DISPLAY_BUTTON
    add += [dbox(u_d0 - 0.5, u_d1, ya, yb, u - w / 2, u + w / 2) for u, ya, yb in P.DISPLAY_USB]
    add += [dbox(d1 - 0.5, bd, -hw, -hw + bw, u - bl / 2, u + bl / 2) for u in P.DISPLAY_BUTTON_U]
    add += [dbox(d1 - 0.5, d, *yu) for *yu, d in P.DISPLAY_BACK_PARTS]
    return build(add, [dcyl(P.DISPLAY_HOLE_D, 0, 20, y, u) for y, u in ear_holes()])


def display_housing() -> cq.Solid:
    """Bezel and side walls. The glass is level with the bezel."""
    t, inner = P.DISPLAY_HOUSING_WALL_T, back_depth()
    hw, hh = P.DISPLAY_HOUSING_W / 2.0, P.DISPLAY_HOUSING_H / 2.0
    gw, gh, _ = P.DISPLAY_GLASS
    g = P.HOUSING_GLASS_GAP
    add = [dslab(0, inner, 0).cut(dslab(t, inner + 1, t))]
    cut = [dbox(-1, t + 1, -gw / 2 - g, gw / 2 + g, P.DISPLAY_GLASS_U - gh / 2 - g, P.DISPLAY_GLASS_U + gh / 2 + g)]
    keep = dslab(0, inner, 0)                       # bosses may not stand outside
    seat = P.DISPLAY_EAR_D - P.HOUSING_EAR_SHIM
    for y, u in ear_holes():
        add.append(dcyl(P.HOUSING_EAR_BOSS_D, 1, seat, y, u).intersect(keep))
        cut.append(dcyl(P.M25_INSERT_D, P.HOUSING_EAR_SKIN, seat + 1, y, u))
    for y, u in P.HOUSING_BACK_SCREW:
        r, s = P.HOUSING_BACK_BOSS_D / 2.0, math.copysign(1, u)
        add += [dcyl(2 * r, 1, inner, y, u), dbox(1, inner, y - r, y + r, min(u, s * (hh - 1)), max(u, s * (hh - 1)))]
        cut += [dcyl(P.M3_INSERT_D, inner - P.M3_INSERT_DEPTH, inner + 1, y, u),
                dcyl(P.M3_CLEAR_D, inner - P.M3_INSERT_DEPTH - 3, inner, y, u)]
    w, last = P.HOUSING_RAIL_BOSS
    z = P.DISPLAY_TILT_OFFSET_Z
    for y in P.HOUSING_RAIL_Y:
        add.append(dbox(1, last, y - w / 2, y + w / 2, hh - P.M3_INSERT_DEPTH - 1.0, hh - 1))
        cut.append(cyl(P.M3_INSERT_D, z + hh - P.M3_INSERT_DEPTH, z + hh + 1, deep(P.HOUSING_RAIL_D), y))
    u0, u1, first = P.HOUSING_SIDE_NOTCH
    cut.append(dbox(first, inner + 1, hw - t - 1, hw + 1, u0, u1))
    w, d0, d1 = P.HOUSING_BUTTON_HOLE
    cut += [dbox(d0, d1, -hw - 1, -hw + t + 1, u - w / 2, u + w / 2) for u in P.DISPLAY_BUTTON_U]
    cut += [dbox(*P.HOUSING_VENT_D, y - P.HOUSING_VENT[0] / 2, y + P.HOUSING_VENT[0] / 2, -hh - 1, -hh + t + 1)
            for y in P.HOUSING_VENT_Y]
    # two lugs for the cable cover, sloped toward the front so they print without support
    r, y = P.BAY_LUG_HALF, P.BAY_SCREW_Y
    top, out = P.DISPLAY_HOUSING_DEPTH, y + r
    d_out = top - P.M3_INSERT_DEPTH - 2.5           # front end of the lug at its outer side
    for u in P.BAY_SCREW_U:
        side = [(d_out - (out - (hw - t)), hw - t), (d_out, out), (top, out), (top, hw + P.BAY_GAP),
                (inner, hw + P.BAY_GAP), (inner, hw - t)]
        add.append(cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(deep(d), yy, z + u - r) for d, yy in side], close=True),
                                          [], V(0, 0, 2 * r)))
        cut.append(dcyl(P.M3_INSERT_D, top - P.M3_INSERT_DEPTH, top + 1, y, u))
    front = build(add, cut)
    edges = [(deep(0), y, z + u) for y, u in ((hw, 0), (-hw, 0), (0, hh), (0, -hh), (hw - 1.46, hh - 1.46), (-hw + 1.46, hh - 1.46),
                                               (hw - 1.46, -hh + 1.46), (-hw + 1.46, -hh + 1.46))]
    pick = [min(front.Edges(), key=lambda e: e.distance(cq.Vertex.makeVertex(*p))) for p in edges]
    return front.chamfer(P.EDGE_ROUND_SMALL, None, pick).Solids()[0]


def display_housing_back() -> cq.Solid:
    top, inner = P.DISPLAY_HOUSING_DEPTH, back_depth()
    boss_d, boss_h = P.VESA_BOSS
    rw, rh = P.BACK_RIB
    half = P.VESA_PITCH / 2.0
    z = P.DISPLAY_TILT_OFFSET_Z
    add = [dslab(inner, top, 0)]
    for y in (-half, half):
        add.append(dbox(inner - rh, inner + 0.5, y - rw / 2, y + rw / 2, -P.BACK_RIB_U, P.BACK_RIB_U))
        for u in (-half, half):
            add.append(dcyl(boss_d, inner - boss_h, inner + 0.5, y, u))
    add += [dbox(inner - rh, inner + 0.5, -P.BACK_RIB_Y, P.BACK_RIB_Y, u - rw / 2, u + rw / 2) for u in (-half, half)]
    cut = [dcyl(P.VESA_HOLE_D, 0, top + 1, y, u) for y in (-half, half) for u in (-half, half)]
    cut += [dcyl(P.VESA_INSERT_D, 0, top - P.VESA_INSERT_SKIN, y, u) for y in (-half, half) for u in (-half, half)]
    for y, u in P.HOUSING_BACK_SCREW:
        cut += [dcyl(P.M3_CLEAR_D, 0, top + 1, y, u), dcsk(y, u)]
    vw = P.BACK_VENT_W / 2.0
    cut += [dbox(0, top + 1, s * y - vw, s * y + vw, *us) for s in (-1, 1) for y in P.BACK_VENT_Y for us in P.BACK_VENT_U]
    size, sunk = P.BACK_LABEL_SIZE
    for text, u in P.BACK_LABELS:                   # read from behind
        face = cq.Plane((deep(top), P.BACK_LABEL_Y, z + u), (0, -1, 0), (-1, 0, 0))
        cut += cq.Workplane(face).text(text, size, -sunk, combine=False, kind="bold").val().Solids()
    at, edge, high, wide = P.BACK_TIE
    cut += [dbox(0, top + 1, y - wide / 2, y + wide / 2, min(s * edge, s * (edge + high)), max(s * edge, s * (edge + high)))
            for y in at for s in (-1, 1)]
    return build(add, cut)


def display_cable_cover() -> cq.Solid:
    """Cap over the plugs on the +Y side."""
    u0, u1 = P.BAY_U
    d0, d1 = P.BAY_D
    t, y0, y1 = P.BAY_WALL, P.DISPLAY_HOUSING_W / 2.0 + P.BAY_GAP, P.BAY_Y1
    top = P.DISPLAY_HOUSING_DEPTH + P.BAY_GAP
    z = P.DISPLAY_TILT_OFFSET_Z
    add = [dbox(d0, d1, y0, y1, u0, u1).cut(dbox(d0 + t, d1 - t, y0 - 1, y1 - t, u0 + t, u1 - t))]
    cut = []
    r = P.BAY_LUG_HALF + 0.5
    for u, end in zip(P.BAY_SCREW_U, (u0, u1)):
        add.append(dbox(top, d1, y0, y1, min(u - r, u + r, end), max(u - r, u + r, end)))
        cut += [dcyl(P.M3_CLEAR_D, top - 1, d1 + 1, P.BAY_SCREW_Y, u), dcyl(P.M3_HEAD_D + 0.6, P.BAY_HEAD_D, d1 + 1, P.BAY_SCREW_Y, u)]
    d, u, bore = P.BAY_SLEEVE                       # the sleeve goes straight in here, over the back's edge
    half, last, y2 = P.BAY_INLET
    low = top + 0.6
    pts = [(low, y0), (last, y0), (last, y2), (d1 - 2.0, y2 + last - d1 + 2.0), (low, y2 + last - d1 + 2.0)]
    wire = cq.Wire.makePolygon([V(deep(a), b, z + u - half) for a, b in pts], close=True)
    inlet = cq.Solid.extrudeLinear(wire, [], V(0, 0, 2 * half))
    outer = [e for e in inlet.Edges() if abs(e.Center().x - deep(last)) < 0.01 and e.BoundingBox().ylen > 1.0]
    add.append(inlet.fillet(4.0, outer))
    cut += [cyl_y(bore, y0 - 1, y2 - 1.0, deep(d), z + u), dbox(low - 1, d1 - t, y0 - 1, y1 - t, P.BAY_SCREW_U[0] + P.M3_HEAD_D / 2.0 + 1.3, u + half + 0.1)]      # inside the cover the inlet has no walls: the cables turn freely. 1 stays beside the screw head
    cap = build(add, cut)
    mid = (d0 + d1) / 2.0                           # 45 degrees round the face on the print bed
    edges = [(deep(d0), y1, z + 25.0), (deep(d1), y1, z + 25.0), (deep(mid), y1, z + u0), (deep(mid), y1, z + u1)]
    pick = [min(cap.Edges(), key=lambda e: e.distance(cq.Vertex.makeVertex(*p))) for p in edges]
    return cap.chamfer(P.EDGE_ROUND_SMALL, None, pick).Solids()[0]


# --------------------------------------------------------------------------
# camera on top of the display: rail, adapter, camera, cable
# --------------------------------------------------------------------------
def cam_u(h: float) -> float:
    """Height above the housing's top edge -> u."""
    return P.DISPLAY_HOUSING_H / 2.0 + h


def camera_mid() -> float:
    """u of the camera's middle: its lenses, screws and socket."""
    return cam_u(P.DEPTH_CAM_MOUNT_H + P.DEPTH_CAM_BODY_H / 2.0)


def depth_camera() -> cq.Solid:
    """Orbbec Gemini 2, upright; its USB-C socket is in the +Y end."""
    w, h, d = P.DEPTH_CAM_BODY_W, P.DEPTH_CAM_BODY_H, P.DEPTH_CAM_BODY_D
    fin_w, fin_d = P.DEPTH_CAM_FINS
    u, y, front = camera_mid(), P.DEPTH_CAM_Y, P.DEPTH_CAM_FRONT_D
    rear, mid = front + d, d - fin_d
    straight = w / 2.0 - h / 2.0
    add = [dbox(front, front + mid, y - straight, y + straight, u - h / 2, u + h / 2)]
    add += [dcyl(h, front, front + mid, y + s * straight, u) for s in (-1, 1)]
    add.append(dbox(front + mid - 0.5, rear, y - fin_w / 2, y + fin_w / 2, u - h / 2, u + h / 2))
    cut = [dcyl(2.5, rear - 4.0, rear + 1, y + s * P.DEPTH_CAM_HOLES / 2.0, u) for s in (-1, 1)]
    cut += [dcyl(e, front - 1, front + 0.5, y + a, u) for a, e in ((P.DEPTH_CAM_IR_Y[0], 14.0), (P.DEPTH_CAM_IR_Y[1], 14.0), (P.DEPTH_CAM_RGB_Y, 9.0))]
    a, back = P.DEPTH_CAM_USB
    cut.append(dbox(rear - back - 1.7, rear - back + 1.7, y + a - 6.0, y + a + 1.0, u - 4.6, u + 4.6))
    return build(add, cut)


def camera_cable() -> cq.Solid:
    """Plug in the camera, a quarter bend, then the cable down behind the housing's back."""
    high, thick, long = P.DEPTH_CAM_USB_PLUG
    dia, r, _ = P.DEPTH_CAM_CABLE
    a, back = P.DEPTH_CAM_USB
    d = P.DEPTH_CAM_FRONT_D + P.DEPTH_CAM_BODY_D - back
    y, u = P.DEPTH_CAM_Y + a, camera_mid()
    x, z = deep(d), P.DISPLAY_TILT_OFFSET_Z + u
    path = cq.Workplane("YZ", origin=(x, 0, 0)).moveTo(y + long - 1.0, z).lineTo(y + long, z).radiusArc((y + long + r, z - r), r).lineTo(y + long + r, z - r - 60.0)
    cable = cq.Workplane("XZ", origin=(x, y + long - 1.0, z)).circle(dia / 2.0).sweep(path).val()
    return build([dbox(d - thick / 2, d + thick / 2, y + 0.3, y + long, u - high / 2, u + high / 2), cable])


def display_top_rail() -> cq.Solid:
    """Plate on the housing's top edge, the same for every camera."""
    d0, d1, t, half = P.RAIL_PLATE
    u = cam_u(0)
    z = P.DISPLAY_TILT_OFFSET_Z + u
    cut = []
    for y in P.HOUSING_RAIL_Y:
        x = deep(P.HOUSING_RAIL_D)
        cut += [cyl(P.M3_CLEAR_D, z - 1, z + t + 1, x, y), cyl(P.M3_HEAD_D, z + t - P.RAIL_HEAD, z + t + 1, x, y)]
    ys, ds = P.RAIL_INSERT
    cut += [cyl(P.M3_INSERT_D, z + t - P.M3_INSERT_DEPTH, z + t + 1, deep(d), y) for y in ys for d in ds]
    return build([dbox(d0, d1, -half, half, u, u + t)], cut)


def display_camera_adapter() -> cq.Solid:
    """For the Gemini 2: a plate on the rail, and two narrow posts that take
    the camera by its rear face and leave its cooling fins open."""
    d0, d1, low, _ = P.RAIL_PLATE
    half, t = P.DEPTH_CAM_PLATE
    u = cam_u(low)
    z = P.DISPLAY_TILT_OFFSET_Z + u
    w, gap, thick, above = P.DEPTH_CAM_POST
    p0 = P.DEPTH_CAM_FRONT_D + P.DEPTH_CAM_BODY_D + gap
    mid = camera_mid()
    add, cut = [dbox(d0, d1, -half, half, u, u + t)], []
    for s in (-1, 1):
        y = P.DEPTH_CAM_Y + s * P.DEPTH_CAM_HOLES / 2.0
        add += [dbox(d1 - 1, p0 + thick, y - w / 2, y + w / 2, u, u + t), dbox(p0, p0 + thick, y - w / 2, y + w / 2, u, mid + above)]
        cut.append(dcyl(P.M3_CLEAR_D, p0 - 1, p0 + thick + 1, y, mid))
    ys, ds = P.RAIL_INSERT
    for y in ys:
        for d in ds:
            cut += [cyl(P.M3_CLEAR_D, z - 1, z + t + 1, deep(d), y), csk(P.M3_CSK_D, P.M3_CLEAR_D, V(deep(d), y, z + t), V(0, 0, -1))]
    return build(add, cut)


# --------------------------------------------------------------------------
# fit test: small pieces with the pod's own hole and seat sizes
# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# Arm and wrist camera
# --------------------------------------------------------------------------
def nut_pocket(x: float, y: float, z0: float, z1: float) -> cq.Solid:
    """Hexagonal hole for a M4 nut, two flats along x."""
    r = P.M4_NUT[0] / math.sqrt(3)
    wire = cq.Wire.makePolygon([V(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), z0)
                                for a in range(0, 360, 60)], close=True)
    return cq.Solid.extrudeLinear(wire, [], V(0, 0, z1 - z0))


def arm_nut_frame() -> cq.Solid:
    """Under the upper plate. World x and y; z = 0 is the plate's underside. The
    pockets are open to the plate, so each nut is pulled against the metal."""
    x0, x1 = P.ARM_FRAME_X
    half, t = P.ARM_FRAME_RAIL_W / 2.0, P.ARM_FRAME_T
    cy = P.ARM_DOCK_Y
    mid = max(abs(y) for _, y in P.SO101_BASE_HOLES)
    add = [slab(x1 - x0, 2 * half, 4.0, -t, 0).translate(V((x0 + x1) / 2.0, cy + s * (mid - 1.75), 0)) for s in (-1, 1)]
    add.append(box(*P.ARM_FRAME_RIB, cy - mid, cy + mid, -t, 0))
    cut = []
    for x, y in P.ARM_FRAME_SCREWS:
        d, deep_ = P.ARM_FRAME_BOSS
        add.append(cyl(d, -deep_, 0, x, cy + y))
        cut += [cyl(P.M3_INSERT_D, -P.M3_INSERT_DEPTH, 1, x, cy + y), cyl(P.M3_CLEAR_D, -deep_ - 1, 0, x, cy + y)]
    for x, y in P.ARM_DOCK_BOLTS:
        cut += [nut_pocket(x, y, -P.M4_NUT[1], 1), cyl(P.M4_CLEAR_D, -t - 1, 0, x, y)]
    return build(add, cut)


def fit_test_block() -> cq.Solid:
    """Bearing seat; then, from -Y to +Y: inserts M3, M3, M2.5, M2.5, M4;
    screw holes M2, M2, M3, and the two pin holes; an M4 nut pocket in the side, and an
    M3 insert in the end face, across the layers like those of the Wi-Fi mast."""
    h = P.FIT_BLOCK_H
    add = [cyl(P.PAN_TOWER_D, 0, h), box(0, 58, -P.PAN_TOWER_D / 2.0, P.PAN_TOWER_D / 2.0, 0, h)]
    cut = [cyl(P.PAN_BEARING[1] + P.PAN_BEARING_SEAT_CLEAR, h - P.PAN_BEARING[2], h + 1), cyl(P.PAN_BEARING_RIB_D, -1, h)]
    inserts = [(P.M3_INSERT_D, P.M3_INSERT_DEPTH)] * 2 + [(P.M25_INSERT_D, P.M25_INSERT_DEPTH)] * 2 + [
        (P.VESA_INSERT_D, P.DISPLAY_HOUSING_WALL_T + P.VESA_BOSS[1] - P.VESA_INSERT_SKIN)]
    holes = [(P.M2_PILOT_D, 5.0)] * 2 + [(P.M3_CLEAR_D, h + 1)] + [
        (d + P.DOCK_DOWEL_SLIP, P.DOCK_DOWEL_HOLE_DEPTH) for d in P.DOCK_DOWEL_D]
    for x, row in ((38.0, inserts), (50.0, holes)):
        for i, (d, depth) in enumerate(row):
            cut.append(cyl(d, h - depth, h + 1, x, -24.0 + 12.0 * i))
    flats, tall = P.M4_NUT
    cut.append(cyl_x(P.M3_INSERT_D, 58.0 - P.M3_INSERT_DEPTH, 59.0, 6.0, h / 2.0))      # lies on its side, for the pull test
    cut += [box(50.0 - flats / 2, 50.0 + flats / 2, -40.0, -21.0, 3.0, 3.0 + tall), cyl(P.M4_CLEAR_D, -1, 7.5, 50.0, -25.0)]
    return build(add, cut)


def fit_test_ring() -> cq.Solid:
    """The hub's journal: it must slide into a 6808-2RS bearing by hand."""
    return build([cyl(P.PAN_BEARING[0] - P.PAN_JOURNAL_CLEAR, 0, 10.0)], [cyl(30.0, -1, 11)])


# --------------------------------------------------------------------------
PRINTED = {
    "pod_base_shell": pod_base_shell,
    "pod_base_lid": pod_base_lid,
    "pod_middle_plate": pod_middle_plate,
    "pod_inner_cover": pod_inner_cover,
    "pod_cover_door": pod_cover_door,
    "pod_lid_collar": pod_lid_collar,
    "pod_charge_cap": pod_charge_cap,
    "mic_head_top": mic_head_top,
    "mic_head_floor": mic_head_floor,
    "pod_hub_holder": pod_hub_holder,
    "pod_cable_tray": pod_cable_tray,
    "wifi_mast_bracket": wifi_mast_bracket,
    "wifi_mast_post": wifi_mast_post,
    "pan_tower": pan_tower,
    "pan_tray": pan_tray,
    "pan_hub": pan_hub,
    "pan_spacer": pan_spacer,
    "pan_coupler": pan_coupler,
    "display_mast": display_mast,
    "cable_bar": cable_bar,
    "vesa_bracket": vesa_bracket,
    "display_housing": display_housing,
    "display_housing_back": display_housing_back,
    "display_cable_cover": display_cable_cover,
    "display_top_rail": display_top_rail,
    "display_camera_adapter": display_camera_adapter,
    "arm_nut_frame": arm_nut_frame,
    "fit_test_block": fit_test_block,
    "fit_test_ring": fit_test_ring,
}
