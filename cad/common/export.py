"""Writes one STL and one STEP per finished printed part, lying as it prints, and the
print list for the print service.

Units are millimetres. "NOT READY" means a value the part depends on is still
unconfirmed: do not order it yet.
"""

from __future__ import annotations

import collections
import os
from dataclasses import dataclass, field

import cadquery as cq

STL_TOL = 0.05         # mm, largest distance between the mesh and the real surface
STL_ANGLE = 0.15       # radians
AXES = {"X": (1, 0, 0), "Y": (0, 1, 0)}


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


@dataclass
class Prints:
    """The printed parts of one part of the robot."""

    made: dict             # id -> function that makes the solid
    table: dict            # id -> face on the bed, turn, supports, what it waits for
    settings: dict         # id -> layer, walls, solid layers, infill
    known: dict            # the parts list by id
    findings: list         # of the numbers; a FAIL there stops the export
    small_parts: list      # lines about screws, inserts and other hardware
    on_hold: str = ""      # set: nothing here may be ordered
    straighten: dict = field(default_factory=dict)         # name of a turn -> function for a part that stands at an angle

    def on_bed(self, part_id: str) -> cq.Shape:
        solid = self.made[part_id]()
        turn = self.table[part_id][1]
        if turn:
            axis, angle = turn
            if axis in self.straighten:
                solid, axis = self.straighten[axis](solid), "X"
            solid = solid.rotate(cq.Vector(0, 0, 0), cq.Vector(*AXES[axis]), angle)
        b = solid.BoundingBox()
        return solid.translate(cq.Vector(-b.center.x, -b.center.y, -b.zmin))

    def refuse(self, wanted: list[str]) -> str:
        if not set(self.table) == set(self.settings) == set(self.made):
            return "FAIL: the print tables in the params and PRINTED in the parts list different parts"
        for part_id in {*wanted, *self.table}:
            if self.known.get(part_id, {}).get("process") == "official":
                return f"REFUSED: {part_id} is an official SO-ARM101 part, and our shape only encloses it. Print the maker's file: cad/arm/package.py"
            if part_id not in self.table:
                return f"FAIL: {part_id} is not a printed part of ours here"
        return ""

    def export(self, out: str, names: list[str]) -> int:
        """Files into `out`/parts. All parts also give `out`/PRINT_LIST.txt."""
        wanted = names or list(self.table)
        no = self.refuse(wanted)
        if no:
            print(no + "\n1 failure(s)")
            return 1
        folder, list_path = os.path.join(out, "parts"), os.path.join(out, "PRINT_LIST.txt")
        os.makedirs(folder, exist_ok=True)
        old = [os.path.join(folder, n) for n in os.listdir(folder) if n.endswith((".stl", ".step")) and (not names or os.path.splitext(n)[0] in names)]
        for path in old + ([] if names else [list_path]):              # files of an earlier run must not look valid
            if os.path.exists(path):
                os.remove(path)
        wrong = [line.strip() for line in self.findings if "FAIL" in line]
        if wrong:
            print("\n".join(wrong) + f"\n{len(wrong)} failure(s): nothing written")
            return 1
        bad, lines = 0, []
        for part_id in wanted:
            text, ok = self.one(folder, part_id)
            print("\n".join(text))
            lines += text
            bad += not ok
        lines += ["", *self.small_parts]
        print("\n" + "\n".join(self.small_parts))
        if not names and not bad:
            with open(list_path, "w", encoding="utf-8") as fh:
                fh.write("\n".join(["Millimetres, scale 100 %. One STL and one STEP for each part, lying as it prints.",
                                    self.on_hold or "NOT READY = do not order it yet: something it depends on is not measured.", "", *lines]) + "\n")
        print(f"Files in {folder}")
        print(f"{bad} failure(s)")
        return 1 if bad else 0

    def one(self, folder: str, part_id: str) -> tuple[list[str], bool]:
        face, _turn, supports, waits_for = self.table[part_id]
        entry = self.known[part_id]
        solid = self.on_bed(part_id)
        b = solid.BoundingBox()        # before meshing, which loosens it
        step, stl = (os.path.join(folder, part_id + end) for end in (".step", ".stl"))
        cq.exporters.export(cq.Workplane(obj=solid), step)
        cq.exporters.export(cq.Workplane(obj=solid), stl, tolerance=STL_TOL, angularTolerance=STL_ANGLE)
        back = cq.importers.importStep(step).val()
        leaks = open_edges(solid)
        same = abs(back.Volume() - solid.Volume()) < 1.0
        state = f"{self.on_hold}, NOT READY" if self.on_hold else "NOT READY" if waits_for else "ready"
        layer, walls, solid_layers, infill = self.settings[part_id]
        text = [f"{part_id}: {entry['qty']} x, {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f}, {solid.Volume() / 1000:.1f} cm3, {entry['material']}, {state}",
                f"    print: {face}; supports: {supports}",
                f"    settings: layer {layer:g}, {walls} walls, {solid_layers} solid layers top and bottom, {infill}% infill",
                *(f"    waits for: {item}" for item in waits_for)]
        ok = not leaks and same and solid.isValid()
        if not ok:
            text.append(f"    FAIL: {leaks} open mesh edges, STEP volume {'matches' if same else 'differs'}")
        return text, ok


def small_parts(screws: list, inserts: str, hardware: list) -> list[str]:
    return ["Screws: " + "; ".join(f"{n}x {size} {head} ({where})" for size, head, n, where in screws),
            f"Inserts: {inserts} heat-set",
            "Other hardware: " + "; ".join(f"{n}x {what} ({where})" for what, n, where in hardware)]
