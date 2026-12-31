"""The pan joint: tower, servo tray, spacer, coupler and hub. Printed."""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
from common.shapes import V, about_z, box, build, cyl, rounded
from pod.parts.place import horn_holes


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
