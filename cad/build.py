"""Render every manufacturing artefact for the chassis from params.py.

    python3 cad/build.py

Writes to cad/out/:
    sheet_1_base_plate.dxf      laser / waterjet cut, 1:1 mm
    sheet_2_upper_plate.dxf     laser cut, 1:1 mm
    template.pdf                4 sheets at 1:1, print to check fit by hand
    manifest.txt                cut list per plate, for the shop's quote
"""

from __future__ import annotations

import os

import dxfwrite
import geometry as G
import params as P
import template

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def plate_dxf(plate: G.Plate, path: str) -> None:
    """Flat part in the positive quadrant, 0,0 = lower-left corner of the stock."""
    d = dxfwrite.Drawing()
    x0, y0 = -plate.length / 2.0, -plate.width / 2.0
    d.rounded_rect(0.0, 0.0, plate.length, plate.width, plate.corner_r)
    for h in plate.holes:
        d.circle(h.x - x0, h.y - y0, h.d / 2.0)
    for s in plate.slots:
        d.slot(s.x - x0, s.y - y0, s.length, s.width, s.angle)
    d.save(path)


def manifest(plates: list[G.Plate]) -> str:
    lines = ["SPARKY chassis -- cut list", ""]
    lines += P.check()
    lines.append("")
    for p in plates:
        lines.append(f"== {p.name} plate  x1  ({p.material}, {p.thickness:g} mm)")
        lines.append(f"   stock {p.length:g} x {p.width:g} mm, corner R{p.corner_r:g}")
        groups: dict[tuple[str, str], int] = {}
        for h in p.holes:
            key = (f"hole Ø{h.d:g}", h.note)
            groups[key] = groups.get(key, 0) + 1
        for s in p.slots:
            key = (f"slot {s.length:g}x{s.width:g}", s.note)
            groups[key] = groups.get(key, 0) + 1
        for (shape, note), n in sorted(groups.items()):
            lines.append(f"   {n:3d} x  {shape:<18} {note}")
        lines.append("")
    lines.append("Hardware not on these plates:")
    lines.append("   4 x 37 mm L-bracket, 3 mm          holds the motors under the base plate")
    lines.append(f"   4 x M3 x {P.DECK_GAP:g} mm standoff         between the decks")
    lines.append("   8 x M3 x 8 screw                   bracket feet to base plate")
    lines.append("  16 x M3 x 8 screw + nut             motors to brackets, decks to adapters")
    lines.append("   4 x 6 mm-to-hex coupling           6 mm shaft to the 6.7 mm hex wheel bore")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    plates = G.plates()

    plate_dxf(plates[0], os.path.join(OUT, "sheet_1_base_plate.dxf"))
    plate_dxf(plates[1], os.path.join(OUT, "sheet_2_upper_plate.dxf"))
    template.build(os.path.join(OUT, "template.pdf"))

    with open(os.path.join(OUT, "manifest.txt"), "w") as fh:
        fh.write(manifest(plates))

    for name in sorted(os.listdir(OUT)):
        path = os.path.join(OUT, name)
        print(f"{os.path.getsize(path):8d}  {name}")


if __name__ == "__main__":
    main()
