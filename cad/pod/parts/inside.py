"""Printed parts inside the pod: middle plate, inner cover and its door, USB hub holder, cable tray."""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
from common.shapes import V, about_z, box, build, csk, cyl, cyl_x
from pod.parts.head import ribbon_line
from pod.parts.place import from_pod, ups_holes, voice_holes


def pod_middle_plate() -> cq.Solid:
    """One flat print over the UPS and the cable tray: see pod/params, MID_PLATE."""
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
