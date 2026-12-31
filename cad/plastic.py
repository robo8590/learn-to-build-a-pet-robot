"""Measures finished printed parts: the plastic round every insert, and the
thinnest place anywhere. check_pod.py, check_rover.py and check_arm.py use it.
"""

from __future__ import annotations

import collections
import math

import cadquery as cq
import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface

import params as P

SIZES = {round(d, 3): name for name, d, _ in P.INSERT_HOLES}


def insert_holes(part: cq.Shape) -> list[tuple[str, float, np.ndarray, np.ndarray, float]]:
    """Every hole of an insert's size: (insert, diameter, one end, direction, length)."""
    found: dict[tuple, list] = {}
    for f in part.Faces():
        if f.geomType() != "CYLINDER" or f.wrapped.Orientation().name != "TopAbs_REVERSED":
            continue
        g = BRepAdaptor_Surface(f.wrapped).Cylinder()
        d = round(2.0 * g.Radius(), 3)
        if d not in SIZES:
            continue
        p, w = g.Axis().Location(), g.Axis().Direction()
        at, way = np.array([p.X(), p.Y(), p.Z()]), np.array([w.X(), w.Y(), w.Z()])
        way = way * (1 if way[np.argmax(abs(way))] > 0 else -1)
        foot = at - way * at.dot(way)
        ends = [np.array(v.toTuple()).dot(way) for e in f.Edges() for v in (e.positionAt(k / 8.0) for k in range(9))]
        found.setdefault((d, *(np.round([*foot, *way], 2) + 0.0)), []).append((foot, way, min(ends), max(ends)))
    out = []
    for (d, *_), faces in found.items():
        foot, way = faces[0][:2]
        lo, hi = min(q[2] for q in faces), max(q[3] for q in faces)
        out.append((SIZES[d], d, foot + way * lo, way, hi - lo))
    return out


def ring(part: cq.Shape, d: float, at: np.ndarray, way: np.ndarray, long: float, wall: float) -> float:
    """How much of a ring `wall` thick round the hole is plastic, 0 to 1."""
    a, w = cq.Vector(*(at + way * 0.3)), cq.Vector(*way)
    full = cq.Solid.makeCylinder(d / 2.0 + wall, long - 0.6, a, w).cut(cq.Solid.makeCylinder(d / 2.0 + 0.02, long, a, w))
    return part.intersect(full).Volume() / full.Volume()


def thin_places(part: cq.Shape, least: float) -> list[tuple[float, float, tuple[float, float, float]]]:
    """Places where two parallel faces are closer than `least`: (thickness, mm2, middle)."""
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray

    points, tris = part.tessellate(0.05, 0.2)
    pts, tri = np.array([p.toTuple() for p in points]), np.array(tris)
    a, b, c = pts[tri[:, 0]], pts[tri[:, 1]], pts[tri[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2.0
    ok = area > 1e-6
    tri, a, b, c, area, n = tri[ok], a[ok], b[ok], c[ok], area[ok], n[ok] / (2.0 * area[ok])[:, None]
    data = vtk.vtkPolyData()
    vp, cells = vtk.vtkPoints(), vtk.vtkCellArray()
    vp.SetData(numpy_to_vtk(pts, deep=True))
    cells.SetCells(len(tri), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(tri), 1), 3), tri]).astype(np.int64).ravel(), deep=True))
    data.SetPoints(vp)
    data.SetPolys(cells)
    tree = vtk.vtkOBBTree()
    tree.SetDataSet(data)
    tree.BuildLocator()
    # about one ray per mm2 on small faces, fewer on large ones; the same places every time
    rng = np.random.default_rng(1)
    count = np.minimum(np.ceil(area), 400).astype(int)
    k = np.repeat(np.arange(len(tri)), count)
    u = rng.random((len(k), 2))
    over = u.sum(1) > 1
    u[over] = 1 - u[over]
    start = a[k] + u[:, :1] * (b[k] - a[k]) + u[:, 1:] * (c[k] - a[k])
    share = (area / count)[k]
    hit_at, hit_on = vtk.vtkPoints(), vtk.vtkIdList()
    spots: dict[tuple, list] = collections.defaultdict(list)
    for p, i, mm2 in zip(start, k, share):
        hit_at.Reset()
        hit_on.Reset()
        tree.IntersectWithLine(p - n[i] * 0.005, p - n[i] * least, hit_at, hit_on)
        for j in range(hit_at.GetNumberOfPoints()):
            if n[hit_on.GetId(j)].dot(n[i]) < -0.95:
                spots[tuple(np.round(p / 6.0).astype(int))].append((math.dist(hit_at.GetPoint(j), p), mm2, *p))
                break
    out = []
    for q in spots.values():
        v = np.array(q)
        out.append((float(np.median(v[:, 0])), float(v[:, 1].sum()), tuple(np.round(v[:, 2:].mean(0), 1).tolist())))
    return sorted(out, key=lambda s: -s[1])
