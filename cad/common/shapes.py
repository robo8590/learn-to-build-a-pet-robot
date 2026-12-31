"""Small building blocks for CadQuery solids. Sizes in millimetres, two ends of a range rather than a middle.
"""

from __future__ import annotations

import math

import cadquery as cq

from common.sizes import BED_CHAMFER


V = cq.Vector


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> cq.Solid:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(d: float, z0: float, z1: float, x: float = 0.0, y: float = 0.0) -> cq.Solid:
    return cq.Solid.makeCylinder(d / 2.0, z1 - z0, V(x, y, z0), V(0, 0, 1))


def cyl_y(d: float, y0: float, y1: float, x: float, z: float) -> cq.Solid:
    lo, hi = min(y0, y1), max(y0, y1)
    return cq.Solid.makeCylinder(d / 2.0, hi - lo, V(x, lo, z), V(0, 1, 0))


def cyl_x(d: float, x0: float, x1: float, y: float, z: float) -> cq.Solid:
    return cq.Solid.makeCylinder(d / 2.0, x1 - x0, V(x0, y, z), V(1, 0, 0))


def prism_y(points: list[tuple[float, float]], y0: float, y1: float) -> cq.Solid:
    """Outline in X-Z, extruded along Y."""
    wire = cq.Wire.makePolygon([V(x, y0, z) for x, z in points], close=True)
    return cq.Solid.extrudeLinear(wire, [], V(0, y1 - y0, 0))


def prism_x(points: list[tuple[float, float]], x0: float, x1: float) -> cq.Solid:
    """Outline in Y-Z, extruded along X."""
    wire = cq.Wire.makePolygon([V(x0, y, z) for y, z in points], close=True)
    return cq.Solid.extrudeLinear(wire, [], V(x1 - x0, 0, 0))


def about_z(shape: cq.Shape, deg: float) -> cq.Shape:
    return shape.rotate(V(0, 0, 0), V(0, 0, 1), deg)


def build(add: list[cq.Shape], cut: list[cq.Shape] = ()) -> cq.Solid:
    """Fuse, cut, and insist on one valid solid."""
    out = add[0]
    if len(add) > 1:
        out = out.fuse(*add[1:])
    if cut:
        out = out.cut(*cut)
    out = out.clean()
    solids = out.Solids()
    if len(solids) != 1 or not solids[0].isValid():
        raise ValueError(f"expected one valid solid, got {len(solids)}")
    return solids[0]


def rounded(solid: cq.Shape, radius: float, *near: tuple[float, float, float]) -> cq.Shape:
    """Round the edge closest to each point."""
    edges = [min(solid.Edges(), key=lambda e: e.distance(cq.Vertex.makeVertex(*p))) for p in near]
    return solid.fillet(radius, edges)


def csk(mouth: float, hole: float, at: cq.Vector, into: cq.Vector) -> cq.Solid:
    """90 degree countersink with its mouth at `at`."""
    return cq.Solid.makeCone(mouth / 2.0, hole / 2.0, (mouth - hole) / 2.0, at, into)


def slab(length: float, width: float, r: float, z0: float, z1: float) -> cq.Solid:
    """Block centred on x = y = 0 with rounded upright corners."""
    return cq.Workplane("XY").box(length, width, z1 - z0).edges("|Z").fillet(r).val().translate(V(0, 0, (z0 + z1) / 2.0))


def bar(x0: float, y0: float, x1: float, y1: float, width: float, z0: float, z1: float) -> cq.Shape:
    """Straight rib from one point to another."""
    n = math.hypot(x1 - x0, y1 - y0)
    return (box(0, n, -width / 2.0, width / 2.0, z0, z1)
            .rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(y1 - y0, x1 - x0))).translate(V(x0, y0, 0)))


def flare(d: float, z: float, into: int, x: float, y: float) -> cq.Solid:
    """Chamfer cutter for a hole that opens on the print bed at height z."""
    c = BED_CHAMFER
    return cq.Solid.makeCone(d / 2.0 + c, d / 2.0, c, V(x, y, z), V(0, 0, into))
