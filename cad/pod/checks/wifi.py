"""The Wi-Fi mast: distance to everything that moves, and how its post comes off."""

from __future__ import annotations

import math

import cadquery as cq
import numpy as np

import pod.params as P
import pod.parts as R
from common.checks import TOUCH, V, result
from pod.checks.outline import outline_points

MIN_MAST_GAP = 15.0    # mm: to the moving display, up to its stops


def check_mast(quick: bool) -> None:
    print("Wi-Fi mast")
    boxes = outline_points(dense=True, room=True)
    down, up = P.DISPLAY_TILT_STOP_DEG
    pans = np.arange(-P.PAN_STOP_DEG, P.PAN_STOP_DEG + 0.1, 4.0 if quick else 1.0)
    # Mast as boxes in its own frame, a little larger than the parts.
    r0, t0, t1, z0, z1 = P.WIFI_POST
    a, w, h = P.WIFI_SIZE
    pt, pw, p0, p1 = P.WIFI_PLATE
    back = -a / 2.0 - 1.0 - pt
    solids = {"post": (r0, back + pt, t0, t1, z0, z1 + 12.0), "plate": (back, back + pt + 1.0 + P.WIFI_LIP[1], -pw / 2, pw / 2, p0, p1),
              "cable's room": (r0, P.WIFI_TUBE[0] + P.WIFI_TUBE[2], t0, P.WIFI_TUBE[1], P.WIFI_TUBE[3], P.WIFI_TUBE[4]),
              "adapter": (-a / 2, a / 2, -w / 2, w / 2, P.WIFI_MAST_Z, P.WIFI_MAST_Z + h)}
    ax = P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X
    c = np.array(P.WIFI_MAST_XY) - (ax, 0.0)
    out = c / np.hypot(*c)
    side = np.array([-out[1], out[0]])
    q = np.array(boxes)
    best = {n: (1e9, 0.0, 0.0) for n in solids}
    for t in np.arange(down, up + 0.01, 4.0 if quick else 1.0):
        cs, sn = math.cos(math.radians(t)), math.sin(math.radians(t))
        dx = q[:, 0] - P.DISPLAY_TILT_OFFSET_X
        x = P.DISPLAY_TILT_OFFSET_X + dx * cs - q[:, 2] * sn
        z = P.POD_BASE_H + P.DISPLAY_TILT_OFFSET_Z + dx * sn + q[:, 2] * cs
        for p in pans:
            cp, sp = math.cos(math.radians(p)), math.sin(math.radians(p))
            xy = np.stack([x * cp - q[:, 1] * sp, x * sp + q[:, 1] * cp], 1) - c
            r, s = xy @ out, xy @ side
            for n, (a0, a1, b0, b1, c0, c1) in solids.items():
                far = np.maximum(np.maximum(a0 - r, r - a1), 0) ** 2 + np.maximum(np.maximum(b0 - s, s - b1), 0) ** 2 \
                    + np.maximum(np.maximum(c0 - z, z - c1), 0) ** 2
                d = math.sqrt(far.min())
                if d < best[n][0]:
                    best[n] = (d, t, p)
    for n, (d, t, p) in best.items():
        result(d >= MIN_MAST_GAP, f"moving display to the {n}: smallest gap {d:.1f} at tilt {t:.0f}, pan {p:.0f}; want {MIN_MAST_GAP:g}")
    # The post on its bracket, and the nuts.
    def straight(shape: cq.Shape) -> cq.Shape:
        return R.mast_straight(shape).Solids()[0]
    post = straight(R.PRINTED["wifi_mast_post"]())
    bracket = straight(R.PRINTED["wifi_mast_bracket"]())
    result(bracket.intersect(post).Volume() <= TOUCH, f"the post fits its bracket: overlap {bracket.intersect(post).Volume():.3f} mm3")
    face, t0, t1, _, _ = P.WIFI_POST
    x, mid = face - P.WIFI_NUT[2] - P.WIFI_NUT[1] + 0.2, (t0 + t1) / 2.0
    ok = True
    for z in P.WIFI_POST_SCREW_Z:
        for away in (0.0, 5.0, 10.0, 20.0):
            r = 5.5 / math.sqrt(3)
            wire = cq.Wire.makePolygon([V(x, mid + away + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in range(0, 360, 60)], close=True)
            nut = cq.Solid.extrudeLinear(wire, [], V(2.4, 0, 0))
            ok = ok and nut.intersect(bracket).Volume() <= TOUCH
    result(ok, "steel M3 nuts slide in from the side")
