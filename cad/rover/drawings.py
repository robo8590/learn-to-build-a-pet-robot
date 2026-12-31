"""The two plates for the laser shop, from the numbers. Any python from 3.9 on, nothing to install.

Writes to cad/out/rover:
    sheet_1_base_plate_DO_NOT_CUT_ARM_ON_HOLD.dxf      1:1 mm
    sheet_2_upper_plate_DO_NOT_CUT_ARM_ON_HOLD.dxf     1:1 mm
    manifest.txt                cut list per plate, for the shop's quote, and the rover's parts

The files of the last run are deleted first. If a check of the numbers or of the plates
fails, nothing is written and the program ends with an error.
"""

from __future__ import annotations

import os

import rover.params as P
import rover.plates as G
from common import dxfwrite
from common.folders import clear, failed, folder, sizes
from common.registry import LEGEND_KEY, legend

HELD = P.PLATE_ON_HOLD.replace(",", "").replace(" ", "_")
SHEETS = {"base": f"sheet_1_base_plate_{HELD}.dxf", "upper": f"sheet_2_upper_plate_{HELD}.dxf"}
FILES = (*SHEETS.values(), "manifest.txt")

READ_FIRST = f"""THE ROVER: {P.PLATE_ON_HOLD}

Both plates wait for the arm, which is not chosen, and for parts that are not bought and
measured. manifest.txt and PRINT_LIST.txt say what each one waits for.

viewer.html        the rover in 3D, without the pod and the arm. Double-click it.
rover.step         the same for a CAD program.
sheet_1, sheet_2   the two plates for the laser shop, 1:1, only layer CUT is cut.
manifest.txt       cut list, screws and parts.
parts/             one STL and one STEP for each printed part, lying as it prints.
PRINT_LIST.txt     size, quantity, side down, supports, settings.

Make the files again: python cad/make.py rover
"""


def plate_dxf(plate: G.Plate, path: str) -> None:
    """Flat part in the positive quadrant, 0,0 = lower-left corner of the stock."""
    d = dxfwrite.Drawing()
    x0, y0 = -plate.length / 2.0, -plate.width / 2.0
    d.rounded_rect(0.0, 0.0, plate.length, plate.width, plate.corner_r)
    for h in plate.holes:
        d.circle(h.x - x0, h.y - y0, h.d / 2.0)
    for s in plate.slots:
        d.slot(s.x - x0, s.y - y0, s.length, s.width, s.angle)
    # for people, on a layer that is not cut
    d.text(0.0, plate.width + 6.0, 14.0, P.PLATE_ON_HOLD)
    d.text(0.0, plate.width + 26.0, 6.0, f"{plate.name} plate, {plate.material}, {plate.thickness:g} mm, layer CUT only")
    d.save(path)


def manifest(plates: list[G.Plate]) -> str:
    lines = ["SPARKY rover -- cut list", "", f"*** BOTH PLATES: {P.PLATE_ON_HOLD}. The pod's and the arm's parts are in out/robot/parts_list.txt. ***", ""]
    lines += P.check() + G.lint()
    lines.append("")
    for p in plates:
        lines.append(f"== {p.name} plate  x1  ({p.material}, {p.thickness:g} mm)  *** {P.PLATE_ON_HOLD} ***")
        lines += [f"   waits for {w}" for w in P.PLATE_WAITS[p.name]]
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
    # Fastener counts derived from the plate features above, so the manifest
    # cannot drift from the geometry. Motor-to-bracket screws are 4 per motor
    # (VERIFY thread/pitch against the sample motor flange on the bench).
    def count(note: str) -> int:
        return sum(
            1
            for p in plates
            for h in p.holes
            if h.note == note
        ) + sum(1 for s in plates[0].slots if s.note == note)

    foot_screws = count("motor bracket")          # one per bracket slot
    standoff_screws = 2 * count("standoff")       # one screw at each end
    lines.append("Hardware not on these plates:")
    lines.append("   4 x 37 mm L-bracket, 3 mm          holds the motors under the base plate")
    lines.append(f"   4 x M3 x {P.DECK_GAP:g} mm standoff         between the decks")
    lines.append(f"{foot_screws:3d} x M3 x 8 screw + nut        bracket feet to base plate (4 per bracket)")
    lines.append("  16 x M3 x 8 screw + nut        motors to brackets (4 per motor, VERIFY)")
    lines.append(f"{standoff_screws:3d} x M3 x 8 screw             deck standoffs (top and bottom)")
    lines.append("   4 x M4 x 16 thumb screw + nut  pod_base corner posts, from below, by hand")
    lines.append("   4 x 6 mm-to-hex coupling           6 mm shaft to the wheel hub")
    lines.append("   Rover, between and under the plates (docs/rover/details/stop-button.md; nothing bought yet, VERIFY all):")
    lines.append("   1 x stop button, 2 x relay in a socket, 4 x fuse holder, 12 x lever connector, 1 x 3S2P battery, 1 x USB hub, 1 x ESP32 expansion board")
    lines.append("   2 x charging socket in the printed dock bracket: one for the rover's pack, one above it that feeds the pod's jack through a lead under the upper plate")
    for size, head, n, where in P.ROVER_SCREWS:
        lines.append(f"{n:4d} x {size} {head}: {where}")
    lines.append(f"{P.ROVER_INSERTS_M3:4d} x M3 heat-set insert, in the rover's printed holders")
    for what, n, where in P.ROVER_HARDWARE:
        lines.append(f"{n:4d} x {what}: {where}")
    lines.append("Printed parts (PETG):")
    lines.append("   Chassis: 4x driver tray, battery, ESP32 and hub trays, relay, fuse and 2x lever connector racks, stop button bracket, dock bracket + cover")
    lines += ["", "Parts legend (names match the STEP tree, viewer and template sheet 6):", "   corner parts carry FL/FR/RL/RR; wheels also carry L/R hand", LEGEND_KEY]
    lines += legend(P.PARTS)
    lines.append("")
    return "\n".join(lines)


def plates() -> int:
    out = folder("rover", READ_FIRST)
    clear(out, FILES)
    if failed(P.check() + G.lint()):
        return 1
    both = G.plates()
    try:
        for p in both:
            plate_dxf(p, os.path.join(out, SHEETS[p.name]))
        with open(os.path.join(out, "manifest.txt"), "w", encoding="utf-8") as fh:
            fh.write(manifest(both))
    except BaseException:
        clear(out, FILES)               # half a set is not a set
        raise
    sizes(out, FILES)
    print(f"both plates: {P.PLATE_ON_HOLD}. The checks of the rover, the pod and the robot test the solids; run them too before anything is cut")
    return 0
