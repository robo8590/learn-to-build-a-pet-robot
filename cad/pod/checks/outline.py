"""The display's outside, and how far it reaches while it moves."""

from __future__ import annotations

import math

import numpy as np

import pod.params as P
import pod.model as M


def swept_outline() -> None:
    """How far the moving display reaches from the pan axis, for parts that
    stand beside the pod (the Wi-Fi mast at the right rear corner)."""
    print("Display's reach from the pan axis, at every pan and tilt up to the stops (heights above the lid)")
    points = np.array([(dx - P.DISPLAY_TILT_OFFSET_X, dy, dz) for dx, dy, dz in outline_points()])
    down, up = P.DISPLAY_TILT_STOP_DEG
    right, left = {}, {}
    for t in np.arange(down, up + 0.01, 1.0):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        x = P.DISPLAY_TILT_OFFSET_X + points[:, 0] * c - points[:, 2] * s
        z = P.DISPLAY_TILT_OFFSET_Z + points[:, 0] * s + points[:, 2] * c
        far = np.hypot(x, points[:, 1])
        turn_by = np.degrees(np.arctan2(points[:, 1], x))
        for a, r, h in zip(turn_by, far, z):
            band = int(h // 20) * 20
            # the corner lies between 215 and 255 degrees; pan reaches +/-stop
            for ends, lo, hi in ((right, -145.0, -105.0), (left, 105.0, 145.0)):
                if a - P.PAN_STOP_DEG <= hi and a + P.PAN_STOP_DEG >= lo:
                    ends[band] = max(ends.get(band, 0.0), r)
    for name, ends in (("right rear", right), ("left rear", left)):
        print(f"  note  {name}: " + ", ".join(f"{b}-{b + 20}: {ends[b]:.0f}" for b in sorted(ends)))


def outline_points(dense: bool = False, room: bool = False) -> list[tuple[float, float, float]]:
    """Points on the display's outside: ahead of the pan axis, across, above the
    tilt axis. `dense` also puts points along the edges and faces across; `room`
    adds the space kept free for any other camera."""
    front = P.DISPLAY_TILT_OFFSET_X + P.VESA_STANDOFF_DX + P.DISPLAY_HOUSING_DEPTH
    hw, hh = P.DISPLAY_HOUSING_W / 2.0, P.DISPLAY_HOUSING_H / 2.0
    boxes = [(front - P.DISPLAY_HOUSING_DEPTH, front, -hw, hw, -hh, hh),
             (front - P.BAY_D[1], front - P.BAY_D[0], hw, P.BAY_Y1, *P.BAY_U)]
    if room:
        d0, d1, w, h = P.CAMERA_ROOM
        boxes.append((front - d1, front - d0, -w, w, hh, hh + h))
    for n, s, _ in M.display_mast_parts():
        if n in ("display_top_rail", "display_camera_adapter", "depth_camera_display", "depth_camera_cable"):
            b = s.BoundingBox()
            boxes.append((b.xmin - P.DISPLAY_MAST_X, b.xmax - P.DISPLAY_MAST_X, b.ymin, b.ymax,
                          b.zmin - P.DISPLAY_TILT_AXIS_Z, b.zmax - P.DISPLAY_TILT_AXIS_Z))
    out = []
    for x0, x1, y0, y1, z0, z1 in boxes:
        zs = np.linspace(z0, z1, max(2, int((z1 - z0) / 4)))
        ys = np.linspace(y0, y1, max(2, int((y1 - y0) / 6))) if dense else (y0, y1)
        out += [(x, y, z) for x in (x0, x1) for y in ys for z in zs]
    return out
