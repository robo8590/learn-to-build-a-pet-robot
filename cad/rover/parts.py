"""Printed parts between and under the rover's two plates. World coordinates.

Every holder stands on the base plate and is held by M3 screws from below, into
heat-set inserts: nothing above has to come off first. The front driver trays are
the only ones with motors below them, so their inserts lie beside the motors.
Sizes are in rover/params; none of the bought parts is measured (VERIFY).
"""

from __future__ import annotations

import math

import cadquery as cq

import rover.params as P
from common.shapes import V, box, build, cyl, cyl_x

TOP, UNDER = P.BASE_TOP_Z, P.BASE_Z


def inserts(points, z0: float = TOP, high: float = P.ROVER_BOSS[1]) -> tuple[list[cq.Shape], list[cq.Shape]]:
    """(add, cut): a boss with an insert hole from below at each point."""
    return ([cyl(P.ROVER_BOSS[0], z0, z0 + high, x, y) for x, y in points],
            [cyl(P.M3_INSERT_D, z0 - 1, z0 + P.M3_INSERT_DEPTH, x, y) for x, y in points])


def deck(x0, x1, y0, y1, wall: float = 2.0, high: float = P.ROVER_DECK_H) -> tuple[list[cq.Shape], list[cq.Shape]]:
    """Flat top on a rim, open below. Printed top face down."""
    z1 = TOP + high
    return ([box(x0, x1, y0, y1, TOP, z1)], [box(x0 + wall, x1 - wall, y0 + wall, y1 - wall, TOP - 1, z1 - P.ROVER_DECK_T)])


def on(body: tuple, points, cut=()) -> cq.Solid:
    """Hollow the body first, then put the bosses into it."""
    base = build(*body)
    add, holes = inserts(points)
    return build([base, *add], [*holes, *cut])


def slot(d: float, p, q, z0: float, z1: float) -> cq.Shape:
    """Slot of width d from p to q, both (x, y)."""
    long = math.dist(p, q)
    s = box(0, long, -d / 2, d / 2, z0, z1).fuse(cyl(d, z0, z1), cyl(d, z0, z1, long))
    return s.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))).translate(V(*p, 0))


def driver_centre(corner: str) -> tuple[float, float]:
    return P.LAYOUT_BTS_CENTRES[("FL", "FR", "RL", "RR").index(corner)]


def driver_tray(corner: str) -> cq.Solid:
    """The board lies with its heat sink on the closed top, on four nylon spacers.
    The slots take square boards (diagonal part) and long ones (straight part)."""
    cx, cy = driver_centre(corner)
    side = 1 if cy > 0 else -1
    hx, hy = P.LAYOUT_BTS_SIZE[0] / 2.0, P.LAYOUT_BTS_SIZE[1] / 2.0
    high = P.BTS_DECK_H[corner[0]]
    body = deck(cx - hx, cx + hx, cy - hy, cy + hy, high=high)
    points = P.DRIVER_SCREWS[corner[0]]
    tabs = []
    for x, y in points:
        if not cx - hx < x < cx + hx:                       # beside the motor: a tab outside the board
            r = P.ROVER_BOSS[0] / 2.0
            tabs.append(box(min(x - r, cx), max(x + r, cx), side * y - r, side * y + r, TOP + high - P.ROVER_DECK_T - 2.0, TOP + high))
    base = build([build(*body), *tabs])
    add, cut = inserts([(x, side * y) for x, y in points], high=max(high, P.ROVER_BOSS[1]))
    z0, z1 = TOP - 1, TOP + P.ROVER_BOSS[1] + 2
    a, b = (p / 2.0 for p in P.BTS_PITCH)
    across, y0, y1 = (p / 2.0 for p in P.BTS_PITCH_LONG)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for p, q in (((a, a), (b, b)), ((across, y0), (across, y1))):
                p, q = ((cx + sx * u, cy + sy * v) for u, v in (p, q))
                cut += [slot(P.M3_CLEAR_D, p, q, z0, z1), slot(P.BTS_HEAD_ROOM, p, q, z0, TOP + high - P.ROVER_DECK_T)]
            # the head room reaches the rim: open the rim there, or a film of it would stay
            r, under = P.BTS_HEAD_ROOM / 2.0, TOP + high - P.ROVER_DECK_T
            (px, py), (qx, qy) = ((cx + sx * u, cy + sy * v) for u, v in ((b, b), (across, y1)))
            cut += [box(*sorted((px, cx + sx * (hx + 1))), py - r, py + r, z0, under), box(qx - r, qx + r, *sorted((qy, cy + sy * (hy + 1))), z0, under)]
    return build([base, *add], cut)


def battery_tray() -> cq.Solid:
    """Frame under the pack, with a rim and one strap across it."""
    x0, x1, y0, y1, z, _ = P.ROVER_PACK_ROOM
    w, h = P.PACK_RIM
    ear = P.PACK_STRAP
    add = [box(x0, x1 + w, y0 - w, y1, TOP, z), box(x1, x1 + w, y0 - w, y1, TOP, z + h), box(x0 + 10, x1 + w, y0 - w, y0, TOP, z + h),
           box(ear[1] + 6, x1 + w, y1, y1 + w, TOP, z + h),
           *(box(x0 - w, x0 + 1, s0, s1, TOP, z + h) for s0, s1 in ((y0 - w, y0 + 16), (y1 - 16, y1))),
           box(ear[0] - 3, ear[1] + 3, y0 - 7, y1 + 7, TOP, z)]
    r = P.ROVER_BOSS[0] / 2.0 - 0.5
    for x, y in P.PACK_SCREWS:
        add.append(box(x - r, x + r, min(y, 0) if y < 0 else 0, max(y, 0), TOP, z) if abs(y) > 20 else box(x1 - 5, x, y - r, y + r, TOP, z))
    cut = [box(ear[1] + 8, x1 - 10, y0 + 12, y1 - 12, TOP - 1, z + 1),
           *(box(ear[0], ear[1], y, y + 3, TOP - 1, z + 1) for y in (y0 - 4.0, y1 + 1.0)),
           box(ear[0] - 1, ear[1] + 1, y0 - 4.0, y1 + 4.0, TOP - 1, TOP + 1.6)]      # the strap's way under the tray
    pack = box(x0, x1, y0, y1, z, z + 60)
    b_add, b_cut = inserts(P.PACK_SCREWS)
    return build([*add, *b_add], [*cut, *b_cut, pack])


def esp32_tray() -> cq.Solid:
    x0, x1, y0, y1, _, _ = P.ESP32_ROOM
    ix0, ix1, iy0, iy1 = P.IMU_TAB
    body = build(*deck(x0, x1, y0, y1))
    tab = build(*deck(ix0, ix1, iy0, y0 + 4.0))
    z1 = TOP + P.ROVER_DECK_H
    w, h = P.ESP32_RIM
    add = [body, tab, box(x0, x0 + w, y0, y1, z1, z1 + h), box(x0, x1, y0, y0 + w, z1, z1 + h), box(x0, x1, y1 - w, y1, z1, z1 + h)]
    slots = [box(x, x + 13.0, y, y + 3.0, TOP - 1, z1 + 1) for x in P.ESP32_STRAP_X for y in (y0 + 6.0, y1 - 9.0)]
    b_add, b_cut = inserts(P.ESP32_SCREWS, high=P.ROVER_DECK_H)
    ix, iy = (ix0 + ix1) / 2.0, P.IMU_HOLES[1]
    cut = [cyl(P.M25_CLEAR_D, TOP - 1, z1 + 1, ix, iy + s * P.IMU_HOLES[0] / 2.0) for s in (-1, 1)]
    return build([*add, *b_add], [*slots, *b_cut, *cut])


def relay_rack() -> cq.Solid:
    """Two sockets side by side, each held by a cable tie; the relays pull out to the left."""
    x0, x1, y0, y1 = P.RELAY_RACK
    z1, w = TOP + P.ROVER_DECK_H, P.RELAY_WALL
    base = build(*deck(x0, x1, y0, y1))
    mid = (x0 + x1) / 2.0
    add = [base, *(box(x - w / 2, x + w / 2, y0, y1, z1 - 1, z1 + P.RELAY_WALL_H) for x in (x0 + w / 2, mid, x1 - w / 2)),
           box(x0, x1, y0, y0 + w, z1 - 1, z1 + 4.0)]                                # stops the socket when a relay is pushed in
    cut = []
    for a, b in ((x0 + w, mid - w / 2), (mid + w / 2, x1 - w)):
        cut += [box(s, s + 2.2, y0 + 20.0, y0 + 25.0, TOP - 1, z1 + 1) for s in (a + 0.4, b - 2.6)]
    b_add, b_cut = inserts(P.RELAY_SCREWS, high=P.ROVER_DECK_H)
    return build([*add, *b_add], [*cut, *b_cut])


def fuse_rack() -> cq.Solid:
    """Comb for four holders, caps up."""
    x0, x1, y0, y1, z0, _ = P.FUSE_ROOM
    n, pitch, w = P.FUSE_COUNT, P.FUSE_PITCH, P.FUSE_WALL
    r = P.ROVER_BOSS[0] / 2.0
    left = (x0 + x1 - n * pitch - w) / 2.0
    add = [box(left, left + n * pitch + w, y0, y1, TOP, z0)]
    add += [box(left + i * pitch, left + i * pitch + w, y0, y1, TOP, z0 + P.FUSE_COMB_H) for i in range(n + 1)]
    add += [box(x - r, x + r, min(y - r, y1 - 1), max(y + r, y0 + 1), TOP, z0) for x, y in P.FUSE_SCREWS]
    slots = [box(left + (i + 0.5) * pitch + w / 2 + s - 1.1, left + (i + 0.5) * pitch + w / 2 + s + 1.1, (y0 + y1) / 2 - 2.5, (y0 + y1) / 2 + 2.5, TOP - 1, z0 + 1)
             for i in range(n) for s in (-6.0, 6.0)]
    b_add, b_cut = inserts(P.FUSE_SCREWS)
    return build([*add, *b_add], [*slots, *b_cut])


def lever_rack(which: str) -> cq.Solid:
    """Trough for lever connectors standing on edge, wires to the front. To open a
    lever, lift the connector out."""
    x0, x1, y0, y1, z0, _ = P.LEVER_ROOMS[which]
    w, h = P.LEVER_RACK
    r = P.ROVER_BOSS[0] / 2.0
    add = [box(x0 - w, x1, y0, y1, TOP, z0), box(x0 - w, x0, y0, y1, TOP, z0 + h), box(x0 - w, x1, y0, y0 + w, TOP, z0 + h),
           box(x0 - w, x1, y1 - w, y1, TOP, z0 + h), box(x1 - 1.5, x1, y0, y1, TOP, z0 + 1.5)]
    add += [box(min(x, x0) - (r if x < x0 else 0), max(x, x1) + (r if x > x1 else 0), y - r, y + r, TOP, z0) for x, y in P.LEVER_SCREWS[which]]
    b_add, b_cut = inserts(P.LEVER_SCREWS[which])
    mid = (y0 + y1) / 2.0
    tie = [box(x0 - w - 1, x0 + 0.1, mid - 2.5, mid + 2.5, z0 + h - 6.0, z0 + h - 3.5), box(x1 - 5.0, x1 - 2.5, mid - 2.5, mid + 2.5, TOP - 1, z0 + 1)]   # one cable tie across
    return build([*add, *b_add], [*b_cut, *tie])


def rover_hub_tray() -> cq.Solid:
    """Open box under the base plate, plugs to the right. Two of its flanges reach past the plugs."""
    x0, x1, y0, y1, z0, z1 = P.HUB_ROOM
    w, f = P.HUB_TRAY
    add = [box(x0 - w, x1 + w, y0, y1 + w, z0 - w, z0), box(x0 - w, x1 + w, y1, y1 + w, z0 - w, z1), box(x0 - w, x1 + w, y0 - w, y0 + 0.5, z0 - w, z0), box(x0 - w, x1 + w, y0 - w, y0, z0 - w, z0 + 2.0)]
    r = P.ROVER_BOSS[0] / 2.0
    for s, x in ((-1, x0), (1, x1)):
        pts = [p for p in P.HUB_SCREWS if p[0] * s > 0]
        ya, yb = min(p[1] for p in pts) - r, max(p[1] for p in pts) + r
        far = max(abs(p[0]) for p in pts) + r
        a, b = sorted((x, x + s * w))
        add += [box(a, b, y0, y1 + w, z0 - w, UNDER), box(min(a, s * far), max(b, s * far), ya, yb, UNDER - f, UNDER)]
        add.append(box(a, b, min(ya, y0), y0 + 1, UNDER - 9.0, UNDER))
    cut = [cyl(P.M3_CLEAR_D, UNDER - f - 1, UNDER + 1, x, y) for x, y in P.HUB_SCREWS]
    cut += [box(x, x + 10.0, y0 + 8, y1 - 6, z0 - w - 1, z0 + 1) for x in range(int(x0) + 8, int(x1) - 14, 16)]
    return build(add, cut)


def estop_bracket() -> cq.Solid:
    """Upright panel for the button, two feet beside the button's body, and a
    guard on each side so that a wall cannot press it."""
    face, _y, z, _d = P.ESTOP_BUTTON
    x0, t = P.ESTOP_PANEL
    half, foot_x, inner, g = P.ESTOP_BRACKET
    z1 = z + P.ESTOP_PANEL_UP
    add = [box(x0, x0 + t, -half, half, TOP, z1)]
    for s in (-1, 1):
        for near, rear in ((inner, x0), (half - g, P.ESTOP_GUARD_X)):
            ya, yb = sorted((s * near, s * (near + g)))
            web = [V(rear, ya, TOP), V(foot_x, ya, TOP), V(foot_x, ya, TOP + 8), V(x0 + t, ya, z1), V(rear, ya, z1)]
            add.append(cq.Solid.extrudeLinear(cq.Wire.makePolygon(web, close=True), [], V(0, yb - ya, 0)))
        ya, yb = sorted((s * inner, s * half))
        add.append(box(x0, foot_x, ya, yb, TOP, TOP + P.ROVER_BOSS[1]))
    b_cut = inserts(P.ESTOP_SCREWS)[1]
    return build(add, [cyl_x(P.ESTOP_HOLE_D, x0 - 1, x0 + t + 1, 0.0, z), *b_cut])


def straight_letter(letter: cq.Solid, x: float, sunk: float) -> cq.Solid:
    """The same letter with short straight edges in place of the font's curves
    (at most 0.02 off), cut `sunk` deep behind the face at x: the curves left
    tiny gaps in the mesh for the printer."""
    front = max(letter.Faces(), key=lambda f: f.Center().x)

    def outline(wire: cq.Wire) -> cq.Wire:
        runs = [[e.positionAt(k / n) for k in range(n + 1)] for e in wire for n in [1 if e.geomType() == "LINE" else 8]]
        if min((runs[0][0] - q).Length for q in (runs[1][0], runs[1][-1])) < 1e-6:
            runs[0].reverse()
        pts = runs[0][:-1]
        for before, run in zip(runs, runs[1:]):                # each edge starts where the one before it ends
            if (run[-1] - before[-1]).Length < (run[0] - before[-1]).Length:
                run.reverse()
            pts += run[:-1]
        return cq.Wire.makePolygon([V(x, p.y, p.z) for p in pts], close=True)
    return cq.Solid.extrudeLinear(outline(front.outerWire()), [outline(w) for w in front.innerWires()], V(-sunk, 0, 0))


def dock_bracket() -> cq.Solid:
    """Over the plate's front edge: ears on top, block in front with the pod's
    charging socket above, and a housing under the plate for the rover's
    charging plug. Open below."""
    fi, fo, z = P.DOCK_FACE_INNER_X, P.DOCK_FACE_OUTER_X, P.CHARGE_PLUG_Z
    half, zb, zt = P.DOCK_FACE_W / 2.0, P.DOCK_FACE_BOTTOM_Z, TOP + P.DOCK_TOP_T
    add = [box(fi, fo, -half, half, zb, zt)]
    for _x, y in P.DOCK_BRACKET_POS:
        add.append(box(P.DOCK_BRACKET_REAR_X, fo, y - P.DOCK_EAR_W / 2, y + P.DOCK_EAR_W / 2, TOP, zt))
    rear, hw, floor, wall = P.DOCK_HOUSING
    lid = floor + P.DOCK_COVER_T
    add.append(box(rear, fi + 1, -hw, hw, lid, UNDER))
    for x, y in P.DOCK_COVER_SCREWS:
        add.append(box(x - 5, fi + 1, min(y - 4.5, 0) if y < 0 else hw - 1, -hw + 1 if y < 0 else y + 4.5, lid, UNDER))
    pw, ph, pd = P.CHARGE_PLUG
    cut = [cyl(P.M3_INSERT_D, TOP - 1, TOP + P.M3_INSERT_DEPTH, x, y) for x, y in P.DOCK_BRACKET_POS]
    cut += [cyl(P.M3_INSERT_D, lid - 1, lid + P.M3_INSERT_DEPTH, x, y) for x, y in P.DOCK_COVER_SCREWS]
    cut.append(box(fo - pd, fo + 1, -pw / 2, pw / 2, z - ph / 2, z + ph / 2))                                  # the plug pushes in from the front
    wx0, wx1, slit = P.DOCK_TIE_WALL
    cut += [box(a, b, -w / 2, w / 2, lid - 1, z + ph / 2 - 1.0)                                                 # its wires; the edge behind it is its stop
            for a, b, w in ((wx1, fo - pd + 1, pw - 3.0), (wx0 - 1, wx1 + 1, slit), (rear - 1, wx0, pw - 3.0))]
    cut.append(box(rear + wall, wx0, -hw + 2.0, hw - 2.0, lid - 1, UNDER - 2.0))                                # room to bend its wires
    # the pod's charging socket: pushed in from the front, its lead laid in from above, a cable tie round it behind
    sy, sz, sd, sl = P.FRONT_SOCKET
    half, top, wall, slit = P.FRONT_SOCKET_BLOCK
    x0 = fo - sl - wall
    add += [box(x0, fo, sy - half, sy + half, sz - sd / 2 - 3.0, top), box(fi, fo, sy - half, sy + half, zt - 1, top)]
    cut += [cyl_x(sd + 0.4, x0 + wall, fo + 1, sy, sz), box(x0 - 1, x0 + wall + 1, sy - slit / 2, sy + slit / 2, sz - slit / 2, top + 1)]
    text, high, sunk = P.FRONT_LABEL
    face = cq.Plane((fo, 0, (sz - sd / 2 + z + ph / 2) / 2.0), (0, 1, 0), (1, 0, 0))
    cut += [straight_letter(s, fo, sunk) for s in cq.Workplane(face).text(text, high, -sunk, combine=False, kind="bold").val().Solids()]
    return build(add, cut)


def dock_cover() -> cq.Solid:
    rear, hw, floor, _ = P.DOCK_HOUSING
    fi = P.DOCK_FACE_INNER_X
    add = [box(rear, fi - 0.3, -hw, hw, floor, floor + P.DOCK_COVER_T)]
    for x, y in P.DOCK_COVER_SCREWS:
        add.append(box(x - 5, fi - 0.3, min(y - 4.5, 0), max(y + 4.5, 0), floor, floor + P.DOCK_COVER_T))
    return build(add, [cyl(P.M3_CLEAR_D, floor - 1, floor + 5, x, y) for x, y in P.DOCK_COVER_SCREWS])


PRINTED = {
    "driver_tray_front": lambda: driver_tray("FL"),
    "driver_tray_rear": lambda: driver_tray("RL"),
    "battery_tray": battery_tray,
    "esp32_tray": esp32_tray,
    "relay_rack": relay_rack,
    "fuse_rack": fuse_rack,
    "lever_rack_left": lambda: lever_rack("left"),
    "lever_rack_right": lambda: lever_rack("right"),
    "rover_hub_tray": rover_hub_tray,
    "estop_bracket": estop_bracket,
    "dock_bracket": dock_bracket,
    "dock_cover": dock_cover,
}
