"""Writes one STL and one STEP per finished printed part, lying as it prints.

    .venv-cad/bin/python cad/export_parts.py             # -> cad/out/parts/
    .venv-cad/bin/python cad/export_parts.py pan_tower   # only these parts
    .venv-cad/bin/python cad/export_parts.py --arm       # the arm's parts, which are ON HOLD

Units are millimetres. A part is listed here once its round is done.
"settings" goes to the print service with
the files; the fit test pieces come first. "NOT READY" means a
value it depends on is still unconfirmed: do not order it yet. The arm is on
hold: its parts are left out, and old files of them are deleted, unless you ask
for them. If params.check() fails, nothing is written.

It refuses the so101_* parts and the wrist camera's mount: our shapes only enclose
them. The real files come from arm_package.py.
"""

from __future__ import annotations

import collections
import os
import sys

import cadquery as cq

import params as P
import arm_parts as AP
import pod_parts as R
import rover_parts as RP

ALL = {**R.PRINTED, **RP.PRINTED, **AP.PRINTED}
PRINT = {**P.POD_PRINT, **P.ROVER_PRINT, **P.ARM_PRINT}
SETTINGS = {**P.POD_PRINT_SETTINGS, **P.ROVER_PRINT_SETTINGS, **P.ARM_PRINT_SETTINGS}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "parts")
STL_TOL = 0.05         # mm, largest distance between the mesh and the real surface
STL_ANGLE = 0.15       # radians
AXES = {"X": (1, 0, 0), "Y": (0, 1, 0)}


def on_bed(part_id: str) -> cq.Shape:
    solid = ALL[part_id]()
    turn = PRINT[part_id][1]
    if turn:
        axis = turn[0]
        if axis == "mast":                 # stands at an angle on the pod: straighten it first
            solid, axis = R.mast_straight(solid), "X"
        solid = solid.rotate(cq.Vector(0, 0, 0), cq.Vector(*AXES[axis]), turn[1])
    b = solid.BoundingBox()
    return solid.translate(cq.Vector(-b.center.x, -b.center.y, -b.zmin))


def open_edges(solid: cq.Shape) -> int:
    """Mesh edges not shared by exactly two triangles; 0 means watertight."""
    points, triangles = solid.tessellate(STL_TOL, STL_ANGLE)
    ids = {}
    same = [ids.setdefault((round(p.x, 4), round(p.y, 4), round(p.z, 4)), i) for i, p in enumerate(points)]
    count = collections.Counter()
    for t in triangles:
        a, b, c = (same[i] for i in t)
        for e in ((a, b), (b, c), (c, a)):
            count[tuple(sorted(e))] += 1
    return sum(1 for n in count.values() if n != 2)


def main() -> int:
    if not set(PRINT) == set(SETTINGS) == set(ALL):
        print("FAIL: the print tables in params.py and PRINTED in pod_parts.py, rover_parts.py and arm_parts.py list different parts")
        print("1 failure(s)")
        return 1
    wanted = list(P.ARM_PRINT) if sys.argv[1:] == ["--arm"] else sys.argv[1:] or [n for n in PRINT if n not in P.ARM_PRINT]
    for part_id in {*wanted, *PRINT}:
        process = P.PART_BY_ID.get(part_id, {}).get("process")
        if process == "official":
            print(f"REFUSED: {part_id} is an official SO-ARM101 part, and our shape only encloses it. Print the maker's file: cad/arm_package.py")
            return 1
        if part_id not in PRINT:
            print(f"FAIL: {part_id} is not a printed part of ours")
            return 1
    os.makedirs(OUT, exist_ok=True)
    for part_id in wanted if sys.argv[1:] else ALL:            # files of an earlier run must not look valid
        for end in (".stl", ".step"):
            if os.path.exists(os.path.join(OUT, part_id + end)):
                os.remove(os.path.join(OUT, part_id + end))
    wrong = [line.strip() for line in P.check() if "FAIL" in line]
    if wrong:
        print("\n".join(wrong) + f"\n{len(wrong)} failure(s): nothing written")
        return 1
    bad = 0
    for part_id in wanted:
        face, _turn, supports, waits_for = PRINT[part_id]
        entry = P.PART_BY_ID[part_id]
        solid = on_bed(part_id)
        b = solid.BoundingBox()        # before meshing, which loosens it
        cq.exporters.export(cq.Workplane(obj=solid), os.path.join(OUT, f"{part_id}.step"))
        cq.exporters.export(cq.Workplane(obj=solid), os.path.join(OUT, f"{part_id}.stl"),
                            tolerance=STL_TOL, angularTolerance=STL_ANGLE)
        back = cq.importers.importStep(os.path.join(OUT, f"{part_id}.step")).val()
        leaks = open_edges(solid)
        same = abs(back.Volume() - solid.Volume()) < 1.0
        print(f"{part_id}: {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f}, {solid.Volume() / 1000:.1f} cm3, "
              f"{entry['material']}, {'ARM ON HOLD, NOT READY' if part_id in P.ARM_PRINT else 'NOT READY' if waits_for else 'ready'}")
        print(f"    print: {face}; supports: {supports}")
        layer, walls, solid_layers, infill = SETTINGS[part_id]
        print(f"    settings: layer {layer:g}, {walls} walls, {solid_layers} solid layers top and bottom, {infill}% infill")
        for item in waits_for:
            print(f"    waits for: {item}")
        if leaks or not same or not solid.isValid():
            bad += 1
            print(f"    FAIL: {leaks} open mesh edges, STEP volume {'matches' if same else 'differs'}")
    print("\nScrews: " + "; ".join(f"{n}x {size} {head} ({where})" for size, head, n, where in P.POD_SCREWS + P.ROVER_SCREWS))
    print(f"Inserts: {P.POD_INSERTS_M3 + P.ROVER_INSERTS_M3}x M3, {P.POD_INSERTS_M25}x M2.5 and {P.POD_INSERTS_M4}x M4 heat-set")
    print("Other hardware: " + "; ".join(f"{n}x {what} ({where})" for what, n, where in P.POD_HARDWARE + P.ROVER_HARDWARE))
    print(f"{P.ARM_ON_HOLD}. Not counted above: " + "; ".join(f"{n}x {size} {head} ({where})" for size, head, n, where in P.ARM_SCREWS)
          + f"; {P.ARM_INSERTS_M3}x M3 insert; " + "; ".join(f"{n}x {what} ({where})" for what, n, where in P.ARM_HARDWARE))
    print(f"Files in {OUT}")
    print(f"{bad} failure(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
