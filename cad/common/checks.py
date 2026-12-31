"""What every check shares: printing a result, distances between groups of solids
measured by several processes, and the plastic round holes and inserts.
"""

from __future__ import annotations

import contextlib
import io
import math
import multiprocessing
import os

import cadquery as cq
import numpy as np

from common import plastic
from common.registry import miscounted
from common.sizes import INSERT_DEEPER, INSERT_LONG, INSERT_WALL, PLASTIC_MIN


V = cq.Vector
TOUCH = 0.01           # mm3: anything below this is contact, not overlap
MIN_GAP = 2.0          # mm: smallest gap allowed between parts that move past each other
THIN_AREA = 3.0        # mm2: smaller thin spots, such as the web between two screw heads, are only counted
INSERT_ASIDE = 0.1     # mm: from an insert hole's axis to its screw's
MIN_ARM_GAP = 10.0     # mm: smallest gap allowed to the parked arm

failures: list[str] = []
open_points: list[str] = []      # not proved either way by these checks


def result(ok: bool, text: str) -> None:
    print(("  ok    " if ok else "  FAIL  ") + text)
    if not ok:
        failures.append(text)


def open_point(text: str) -> None:
    print("  OPEN  " + text)
    open_points.append(text)


def compound(shapes) -> cq.Compound:
    return cq.Compound.makeCompound([s for shape in shapes for s in shape.Solids()])


# --------------------------------------------------------------------------
# Speed. A distance between two groups is the least distance between any of
# their solids. Solids are taken nearest box first; a box always encloses its
# solid, so once the next boxes are further apart than the best distance found,
# no later pair can be nearer. Every distance that counts is still measured on
# the exact solids. The poses are shared out over several processes.
def boxed(shapes) -> list[tuple]:
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    out = []
    for shape in shapes:
        for one in (shape.Solids() or shape.Edges()):
            box = Bnd_Box()
            BRepBndLib.Add_s(one.wrapped, box, False)      # from the exact surfaces, never smaller than the solid
            b = box.Get()
            out.append((one, np.array(b[:3]), np.array(b[3:])))
    return out


def least(a: list[tuple], b: list[tuple], limit: float = 1e9) -> float:
    """Exact if it is below `limit`; otherwise some value that is not below it."""
    pairs = []
    for i, (_, lo, hi) in enumerate(a):
        for j, (_, lo2, hi2) in enumerate(b):
            pairs.append((float(np.linalg.norm(np.maximum(np.maximum(lo - hi2, lo2 - hi), 0.0))), i, j))
    best = 1e9
    for apart, i, j in sorted(pairs):
        if apart >= min(best, limit):
            break
        best = min(best, a[i][0].distance(b[j][0]))
    return best


_POOL = None
STATE: dict = {}


def start_worker(load) -> None:
    """`load()` gives what the checks in this process need, such as the parts."""
    STATE.update(load(), cache={})


@contextlib.contextmanager
def workers(load):
    global _POOL
    with multiprocessing.get_context("spawn").Pool(max(1, (os.cpu_count() or 2) - 1), start_worker, (load,)) as _POOL:
        yield


def section(function, args: tuple) -> tuple[str, list[str], list[str]]:
    """One whole check in another process: its text, failures and open points."""
    failures.clear()
    open_points.clear()
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        function(*args)
    return text.getvalue(), list(failures), list(open_points)


def beside(function, *args):
    """Starts a check that runs beside the others; show() prints it in its turn."""
    return _POOL.apply_async(section, (function, args))


def show(job) -> None:
    text, bad, still_open = job.get()
    print(text, end="")
    failures.extend(bad)
    open_points.extend(still_open)


def ready(findings: list[str], names: list[str], known: dict[str, dict]) -> bool:
    """What must hold before the solids mean anything: the numbers, and one solid for each part of the list."""
    failures.clear()
    open_points.clear()
    bad = [line.strip() for line in findings if "FAIL" in line] or miscounted(names, known)
    if bad:
        print("\n".join(bad) + f"\n{len(bad)} failure(s) in the numbers, the plates or the parts list: the solids are not checked")
    return not bad


def summary() -> int:
    if open_points:
        print(f"\n{len(open_points)} open point(s), for the cable mock-up")
        for point in open_points:
            print("  " + point)
    print(f"\n{len(failures)} failure(s)")
    for f in failures:
        print("  " + f)
    return 1 if failures else 0


def kept(key, make):
    """Built once in each process."""
    if key not in STATE["cache"]:
        STATE["cache"][key] = make()
    return STATE["cache"][key]


def shared(function, jobs: list) -> list:
    """Results in the order of `jobs`."""
    return _POOL.map(function, jobs, chunksize=1)


def nearest_box(a: list[tuple], b: list[tuple]) -> float:
    return min(float(np.linalg.norm(np.maximum(np.maximum(lo - hi2, lo2 - hi), 0.0))) for _, lo, hi in a for _, lo2, hi2 in b)


def lowest(bound, measure, poses: list) -> tuple[float, int]:
    """The least distance over all poses, and which pose has it (the first, if
    several are equal). `bound(pose)` never exceeds the distance; poses are taken
    in its order, and one that cannot beat the best so far is not measured."""
    low = shared(bound, poses)
    order = sorted(range(len(poses)), key=lambda i: low[i])
    found: dict[int, float] = {}
    best = 1e9
    size = _POOL._processes
    while order and low[order[0]] < best + 1e-6:
        now, order = order[:size], order[size:]
        for i, d in zip(now, shared(measure, [(poses[i], best + 1e-6) for i in now])):
            found[i] = d
            best = min(best, d)
    return min((d, i) for i, d in found.items())


def boxes_touch(a: cq.Shape, b: cq.Shape, margin: float = 0.0) -> bool:
    p, q = a.BoundingBox(), b.BoundingBox()
    return (p.xmin <= q.xmax + margin and q.xmin <= p.xmax + margin
            and p.ymin <= q.ymax + margin and q.ymin <= p.ymax + margin
            and p.zmin <= q.zmax + margin and q.zmin <= p.zmax + margin)


def steps(lo: float, hi: float, step: float) -> list[float]:
    n = int(round((hi - lo) / step))
    return [lo + (hi - lo) * i / n for i in range(n + 1)]


def hole_walls(part: cq.Shape) -> float:
    """Least plastic between two round holes that do not share an axis."""
    holes: dict[tuple, list[cq.Face]] = {}
    for f in part.Faces():
        if f.geomType() not in ("CYLINDER", "CONE"):
            continue
        g = f._geomAdaptor()
        line = (g.Cylinder() if f.geomType() == "CYLINDER" else g.Cone()).Axis()
        p, d = line.Location(), line.Direction()
        at, way = np.array([p.X(), p.Y(), p.Z()]), np.array([d.X(), d.Y(), d.Z()])
        way = way * (1 if way[np.argmax(abs(way))] > 0 else -1)
        foot = at - way * at.dot(way)
        holes.setdefault(tuple(np.round([*foot, *way], 2) + 0.0), []).append(f)
    groups = list(holes.values())
    return min(a.distance(b) for i, one in enumerate(groups) for two in groups[i + 1:] for a in one for b in two)


# --------------------------------------------------------------------------
def nut_prism(z0: float, height: float, x: float, y: float) -> cq.Solid:
    """M4 nut, one corner pointing along x."""
    r = 7.0 / math.sqrt(3)
    wire = cq.Wire.makePolygon([V(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), z0)
                                for a in range(0, 360, 60)], close=True)
    return cq.Solid.extrudeLinear(wire, [], V(0, 0, height))


# --------------------------------------------------------------------------
def rod(d: float, start: tuple[float, float, float], direction: tuple[float, float, float],
        length: float) -> cq.Solid:
    return cq.Solid.makeCylinder(d / 2.0, length, V(*start), V(*direction))


def check_plastic(name: str, part: cq.Shape, letters: tuple[float, float] | None = None) -> list[tuple]:
    """The ring round each insert, its hole's depth, and the thinnest place. Returns the insert holes.
    `letters` = x of an engraved face and its depth: between letters the plastic is narrow on purpose."""
    holes = plastic.insert_holes(part)
    full = min((plastic.ring(part, d, at, way, long, INSERT_WALL) for _, d, at, way, long in holes), default=1.0)
    shallow = [f"{size} hole only {long:.1f} deep at {tuple(at.round(1).tolist())}" for size, _, at, _, long in holes if long < INSERT_LONG[size] + INSERT_DEEPER - 0.01]
    thin = [q for q in plastic.thin_places(part, PLASTIC_MIN - 0.01) if not (letters and abs(q[2][0] - letters[0]) <= letters[1] + 0.05)]
    big = [q for q in thin if q[1] >= THIN_AREA]
    text = f"{name}: " + (f"{len(holes)} insert holes, {100 * full:.0f}% of a ring {INSERT_WALL:g} thick round the worst, "
                        + ("; ".join(shallow) if shallow else "all deep enough") + "; " if holes else "")
    result(full >= 0.9 and not shallow and not big, text + (f"nothing thinner than {PLASTIC_MIN:g}" if not big else
        "TOO THIN: " + "; ".join(f"{t:.2f} over {a:.0f} mm2 at {at}" for t, a, at in big[:4]))
        + (f" (but {sum(q[1] for q in thin):.0f} mm2 in small spots)" if thin and not big else ""))
    return holes
