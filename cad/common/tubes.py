"""Lines and tubes for drawing cables."""

from __future__ import annotations

import math

import numpy as np

SIDES = 10


def rounded(points, r: float) -> np.ndarray:
    """A line through `points` with its corners rounded, at most to radius r."""
    pts = [np.array(p, float) for p in points]
    pts = [p for i, p in enumerate(pts) if i == 0 or np.linalg.norm(p - pts[i - 1]) > 0.05]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u, v = u / lu, v / lv
        half = math.acos(float(np.clip(u.dot(v), -1, 1))) / 2.0
        if half > math.pi / 2 - 0.02:
            out.append(b)
            continue
        turn = math.pi - 2.0 * half
        cut = min(r * math.tan(turn / 2.0), (0.98 if a is pts[0] else 0.49) * lu, (0.98 if c is pts[-1] else 0.49) * lv)
        real = cut / math.tan(turn / 2.0)                      # the radius that really fits; a true arc, not a softer curve
        p, q = b + u * cut, b + v * cut
        mid = (u + v) / np.linalg.norm(u + v)
        o = b + mid * math.hypot(real, cut)
        e, f = (p - o) / real, -u                              # from p on, first in the old direction
        out += [o + real * (math.cos(w) * e + math.sin(w) * f) for w in np.linspace(0, turn, max(int(turn / 0.12), 4))]
    out.append(pts[-1])
    return np.array(out)


def length(line: np.ndarray) -> float:
    return float(np.linalg.norm(np.diff(line, axis=0), axis=1).sum())


def even(line: np.ndarray, step: float = 2.5) -> np.ndarray:
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    at = np.linspace(0, s[-1], max(int(s[-1] / step), 2) + 1)
    return np.stack([np.interp(at, s, line[:, i]) for i in range(3)], 1)


def frames(line: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Two directions across the line that do not spin along it."""
    t = np.gradient(line, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    n = np.cross(t[0], (0.0, 0.0, 1.0) if abs(t[0][2]) < 0.9 else (0.0, 1.0, 0.0))
    ns = []
    for d in t:
        n = n - d * n.dot(d)
        n = n / np.linalg.norm(n)
        ns.append(n)
    ns = np.array(ns)
    return ns, np.cross(t, ns)


def tube(line: np.ndarray, d: float) -> tuple[np.ndarray, np.ndarray]:
    line = even(line, min(2.5, 0.5 * d))                       # thin leads have tight bends
    n, b = frames(line)
    a = np.linspace(0, 2 * math.pi, SIDES, endpoint=False)
    v = (line[:, None] + d / 2.0 * (np.cos(a)[None, :, None] * n[:, None] + np.sin(a)[None, :, None] * b[:, None])).reshape(-1, 3)
    tri = []
    for i in range(len(line) - 1):
        for j in range(SIDES):
            p, q = i * SIDES + j, i * SIDES + (j + 1) % SIDES
            tri += [(p, q, p + SIDES), (q, q + SIDES, p + SIDES)]
    last = (len(line) - 1) * SIDES
    tri += [(0, j + 1, j) for j in range(1, SIDES - 1)] + [(last, last + j, last + j + 1) for j in range(1, SIDES - 1)]
    return v, np.array(tri)


def band(line: np.ndarray, across, wide: float, thick: float) -> tuple[np.ndarray, np.ndarray]:
    """A flat ribbon along `line`; `across` = its direction of width."""
    line = even(line, 1.5)
    t = np.gradient(line, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    w = np.array(across, float)
    n = np.cross(t, w)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    v = np.stack([line + w * a * wide / 2 + n * b * thick / 2 for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], 1).reshape(-1, 3)
    tri = []
    for k in range(len(line) - 1):
        for q in range(4):
            a, b = 4 * k + q, 4 * k + (q + 1) % 4
            tri += [(a, b, a + 4), (b, b + 4, a + 4)]
    m = 4 * (len(line) - 1)
    return v, np.array(tri + [(0, 1, 2), (0, 2, 3), (m, m + 2, m + 1), (m, m + 3, m + 2)])
