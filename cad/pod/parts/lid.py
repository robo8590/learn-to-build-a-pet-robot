"""The lid with the seat of the tower, and the collar round the cable sleeve. Printed."""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
from common.shapes import V, bar, box, build, csk, cyl, flare, slab
from pod.parts.place import from_pod, head_guides, head_slot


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
