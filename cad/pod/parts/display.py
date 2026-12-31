"""The display panel, its housing, back and cable cover. d = depth behind the glass front, u = height from the tilt axis."""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
from common.shapes import V, box, build, csk, cyl, cyl_x, cyl_y
from pod.parts.place import rect_holes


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
