"""The microphone head on the lid, and the way of its ribbon. Printed."""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
from common.shapes import V, about_z, build, csk, cyl
from pod.parts.place import from_pod, head_at, head_guides, head_screws, head_slot, ring_at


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
