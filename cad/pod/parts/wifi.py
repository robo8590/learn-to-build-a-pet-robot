"""The Wi-Fi mast: the bracket that stays on the pod, and the post that comes off. Printed."""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
from common.shapes import V, bar, box, build, cyl_x, cyl_y, prism_x, prism_y
from pod.parts.place import from_pod, mast_place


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
