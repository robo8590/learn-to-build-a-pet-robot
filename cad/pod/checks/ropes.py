"""A cable of fixed length that settles into its gentlest shape: the loops at both joints."""

from __future__ import annotations

import copy
import math

import cadquery as cq
import numpy as np
from scipy.optimize import minimize

import pod.params as P
import pod.parts as R
from common.checks import V


# --------------------------------------------------------------------------
class Rope:
    """A cable bundle of fixed length, clamped (position and direction) at both
    ends, that settles into its gentlest shape around round and box-shaped
    obstacles. A geometric estimate: gravity and the plugs are left out."""

    N = 41

    def __init__(self, a, a_dir, b, b_dir, length: float, start=None, bulge=(0, 0, 0)):
        self.h = h = length / (self.N - 1)
        a, b = np.array(a, float), np.array(b, float)
        self.ends = (np.array([a, a + h * np.array(a_dir, float)]),
                     np.array([b - h * np.array(b_dir, float), b]))
        if start is None:
            t = np.linspace(0, 1, self.N)[:, None]
            start = a + (b - a) * t + np.sin(math.pi * t) ** 2 * np.array(bulge, float)
        self.x = self._full(start[2:-2])

    def _full(self, inner: np.ndarray) -> np.ndarray:
        return np.vstack([self.ends[0], inner.reshape(-1, 3), self.ends[1]])

    def settle(self, depth) -> None:
        """`depth(x)` gives, per point, the vector that would push it out of
        the obstacles (zero outside them)."""
        h = self.h

        def energy(flat):
            x = self._full(flat)
            grad = np.zeros_like(x)
            bend = x[:-2] - 2 * x[1:-1] + x[2:]
            total = (bend ** 2).sum()
            grad[:-2] += 2 * bend
            grad[1:-1] -= 4 * bend
            grad[2:] += 2 * bend
            d = np.diff(x, axis=0)
            n = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
            total += 50.0 * ((n - h) ** 2).sum()
            pull = 100.0 * (n - h) * d / n
            grad[1:] += pull
            grad[:-1] -= pull
            out = depth(x)
            total += 5.0 * (out ** 2).sum()
            grad -= 10.0 * out
            return total, grad[2:-2].ravel()

        best = minimize(energy, self.x[2:-2].ravel(), jac=True, method="L-BFGS-B",
                        options={"maxiter": 4000, "maxfun": 6000, "maxcor": 30})
        self.x = self._full(best.x)

    def stretch(self) -> float:
        return float(np.linalg.norm(np.diff(self.x, axis=0), axis=1).sum() / (self.h * (self.N - 1)) - 1)

    def bend_radius(self) -> float:
        # over four segments, so one uneven point does not set the answer
        p, q, r = self.x[:-4], self.x[2:-2], self.x[4:]
        u, w, v = q - p, r - q, r - p
        area2 = np.linalg.norm(np.cross(u, w), axis=1)
        return float((np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1) * np.linalg.norm(v, axis=1)
                      / np.maximum(2 * area2, 1e-9)).min())

    def edge(self) -> cq.Edge:
        return cq.Edge.makeSpline([V(*p) for p in self.x[::2]])


def out_of_round(x: np.ndarray, r: float, z1: float) -> np.ndarray:
    """Way out of an upright cylinder on the pan axis: sideways or over the top."""
    out = np.zeros_like(x)
    d = np.maximum(np.hypot(x[:, 0], x[:, 1]), 1e-6)
    side, top = r - d, z1 - x[:, 2]
    inside = (side > 0) & (top > 0)
    aside = inside & (side <= top)
    out[aside, :2] = (side[aside] / d[aside])[:, None] * x[aside, :2]
    over = inside & (side > top)
    out[over, 2] = top[over]
    return out


def out_of_box(x: np.ndarray, lo, hi) -> np.ndarray:
    """Way out of a box, through its nearest face."""
    out = np.zeros_like(x)
    lo, hi = np.array(lo, float), np.array(hi, float)
    for i in np.nonzero(np.all((x > lo) & (x < hi), axis=1))[0]:
        gaps = np.concatenate([x[i] - lo, hi - x[i]])
        k = int(gaps.argmin())
        out[i, k % 3] = -gaps[k] if k < 3 else gaps[k]
    return out


def turn(points: np.ndarray, deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    out = points.copy()
    out[..., 0] = c * points[..., 0] - s * points[..., 1]
    out[..., 1] = s * points[..., 0] + c * points[..., 1]
    return out


def pan_ropes(pans: list[float]) -> dict[float, Rope]:
    """The loop from the lower clamp (on the tower) to the upper clamp (on the mast)."""
    half = P.CABLE_BUNDLE_D / 2.0
    foot = P.PAN_HUB_TOP_Z + P.MAST_FOOT_T
    dx, dz = R.mast_face_dir()
    end_x, end_z = R.mast_face_point(-P.MAST_CLAMP_STRAP[0] / 2.0, P.CABLE_BAR_T + half)
    corner = R.mast_face_point(0.0, 0.0)
    into = np.array([[dx, 0, dz], [0, 1, 0], [-dz, 0, dx]])     # mast frame -> (along the face, y, off the face)
    low = (P.PAN_CLAMP_X - P.CABLE_BAR_T - half, 0.0, P.PAN_CLAMP_STRAP_Z[1])
    out: dict[float, Rope] = {}
    start = None
    # Everything the loop can touch is the same on both sides, so -p mirrors p.
    for p in sorted({abs(q) for q in pans}):
        top = turn(np.array([end_x, 0.0, end_z]), p)
        rope = Rope(low, (0, 0, 1), top, turn(np.array([dx, 0.0, dz]), p), P.CABLE_PAN_LOOP, start, bulge=(-30, 0, 0))

        def depth(x, p=p):
            flat = (turn(x, -p) - (corner[0], 0, corner[1])) @ into.T
            mast = out_of_box(flat, ((foot - corner[1]) / dz, -P.MAST_POST_HALF_Y - half, -50),
                              (60, P.MAST_POST_HALF_Y + half, half)) @ into
            return (out_of_round(x, P.PAN_TOWER_D / 2.0 + half, P.PAN_TOWER_H + half)
                    + out_of_round(x, P.PAN_HUB_FLANGE_D / 2.0 + half, foot + half) + turn(mast, p))

        rope.settle(depth)
        start = rope.x
        out[p] = rope
        if p:
            out[-p] = other = copy.copy(rope)
            other.x = rope.x * (1, -1, 1)
    return out


def tilt_ropes(tilts: list[float]) -> dict[float, Rope]:
    """The loop from the upper clamp, round the cradle and the yoke's arm, to the
    straight piece behind the display that ends in its cable cover (mast frame)."""
    half = P.CABLE_BUNDLE_D / 2.0
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    back = ax - P.SERVO_BODY_A[1] - P.SERVO_FIT - P.MAST_CRADLE_WALL
    cheek = P.MAST_TILT_Y0 + P.SERVO_TOP_FACE[3] + P.SERVO_FIT + P.MAST_CRADLE_WALL
    arm = R.yoke_faces()[1] + P.YOKE_ARM_T
    tall = P.SERVO_BODY_HALF_V + P.SERVO_FIT + P.MAST_CRADLE_WALL
    d, u, _ = P.BAY_SLEEVE
    ex, ez = R.deep(d) - ax, u                                # it lies along the tilt axis there, so tilting only twists it
    out = {}
    start = None
    for t in tilts:
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        dx, dz = R.mast_face_dir()
        x0, z0 = R.mast_face_point(P.MAST_CLAMP_STRAP[0] / 2.0, P.CABLE_BAR_T + half)
        rope = Rope((x0, 0, z0), (dx, 0, dz),
                    (ax + ex * c - ez * s, P.SLEEVE_FREE_Y, az + ex * s + ez * c), (0, 1, 0), P.CABLE_TILT_LOOP, start,
                    bulge=(-10, 20, 10))

        def depth(x):
            return (out_of_box(x, (back - half, -40, az - tall - half),
                               (P.MAST_CRADLE_ROOF_X + half, cheek + half, az + tall + half))
                    + out_of_box(x, (ax - P.YOKE_ARM_R - half, -40, az - P.YOKE_ARM_R - half),
                                 (ax + 40, arm + half - 0.01, az + P.YOKE_ARM_R + half)))

        rope.settle(depth)
        start = rope.x.copy()
        out[t] = rope
    return out


def sleeve_end() -> np.ndarray:
    """The sleeve's last piece, display level: straight behind the display, into
    the inlet of display_cable_cover. It tilts with the display."""
    d, u, _ = P.BAY_SLEEVE
    return np.array([[R.deep(d), y, P.DISPLAY_TILT_OFFSET_Z + u] for y in (P.SLEEVE_FREE_Y, P.DISPLAY_HOUSING_W / 2.0 + 4.0)])
