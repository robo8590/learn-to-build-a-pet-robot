"""The pod's shell, and the cap over the plug of its charging lead. Printed."""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
from common.shapes import V, box, build, csk, cyl, cyl_x, cyl_y, flare, prism_x, prism_y, slab
from pod.parts.place import adapter_holes, from_pod, pi_holes, speaker_holes, ups_holes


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
