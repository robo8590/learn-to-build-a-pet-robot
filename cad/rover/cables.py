"""The way of the pod's charging lead through the rover."""

from __future__ import annotations

import math

import numpy as np

import rover.params as P
from common.tubes import even, rounded


def charge_lead_line() -> np.ndarray:
    """The pod's charging lead on the rover, world frame: from the socket in
    dock_bracket up under the upper plate, back, and up through its slot."""
    sy, sz, _, sl = P.FRONT_SOCKET
    x, y = P.CHARGE_LEAD_SLOT[:2]
    under = P.UPPER_Z - 5.5                          # held by clips: 2.5 free above and below it
    xd, yd, z = -111.0, 70.0, 105.0                  # between a motor driver and the stop button's bracket, down behind both, up into the slot
    pts = [(P.DOCK_FACE_OUTER_X - sl, sy, sz), (104, sy, sz), (104, sy, under), (xd, sy, under), (xd, yd, under), (xd, yd, z)]
    mx, my, r = (x + xd) / 2.0, (y + yd) / 2.0, math.hypot(x - xd, y - yd) / 2.0
    turn = [(mx + (xd - mx) * math.cos(w), my + (yd - my) * math.cos(w), z - r * math.sin(w)) for w in np.linspace(0, math.pi, 25)]
    return even(np.vstack([rounded(pts, 14), turn[1:], [(x, y, 112)]]), 3.0)
