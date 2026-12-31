"""Render every manufacturing artefact for the chassis from params.py.

    python3 cad/build.py            any python from 3.9 on, nothing to install

Writes to cad/out/:
    sheet_1_base_plate_DO_NOT_CUT_ARM_ON_HOLD.dxf      1:1 mm
    sheet_2_upper_plate_DO_NOT_CUT_ARM_ON_HOLD.dxf     1:1 mm
    template.pdf                7 sheets: 5 at 1:1, parts legend (6a, 6b, ...), overview; print to check fit by hand
    manifest.txt                cut list per plate, for the shop's quote

The files of the last run are deleted first. If a check in params.py or
geometry.py fails, nothing is written and the program ends with an error.
"""

from __future__ import annotations

import os
import sys

import dxfwrite
import geometry as G
import params as P
import template

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
HELD = P.PLATE_ON_HOLD.replace(",", "").replace(" ", "_")
SHEETS = {"base": f"sheet_1_base_plate_{HELD}.dxf", "upper": f"sheet_2_upper_plate_{HELD}.dxf"}
OLD = ("sheet_1_base_plate.dxf", "sheet_2_upper_plate.dxf")             # names of earlier versions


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
    lines = ["SPARKY chassis -- cut list", "", f"*** BOTH PLATES: {P.PLATE_ON_HOLD}. The arm's own parts are at the end of this file. ***", ""]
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
    lines.append("   Rover, between and under the plates (HARDWARE.md 4.3; nothing bought yet, VERIFY all):")
    lines.append("   1 x stop button, 2 x relay in a socket, 4 x fuse holder, 12 x lever connector, 1 x 3S2P battery, 1 x USB hub, 1 x ESP32 expansion board")
    lines.append("   2 x charging socket in the printed dock bracket: one for the rover's pack, one above it that feeds the pod's jack through a lead under the upper plate")
    for size, head, n, where in P.ROVER_SCREWS:
        lines.append(f"{n:4d} x {size} {head}: {where}")
    lines.append(f"{P.ROVER_INSERTS_M3:4d} x M3 heat-set insert, in the rover's printed holders")
    for what, n, where in P.ROVER_HARDWARE:
        lines.append(f"{n:4d} x {what}: {where}")
    lines.append("   1 x pod_base shell + lid         printed PETG stand + middle plate, inner cover with its door, hub holder, cable tray, sleeve collar, charging cap: houses Pi 5, UPS 3S, 1x speaker, voice board, USB hub, bus adapter")
    lines.append("   2 x 12V STS3215 C018 servo       for the display only: pan (ID8) and tilt (ID7), on the pod's UPS. The arm's six are not in this number")
    lines.append("   1 x Bus Servo Adapter (A)        Waveshare UART/USB TTL adapter in pod_base (9-12.6 V direct from 3S)")
    lines.append("   1 x printed display mast module  PETG tower, servo tray, hub, spacer, coupler and mast on the pod lid (servo IDs 8/7)")
    lines.append("   2 x 6808-2RS ball bearing        40x52x7, in the pan tower: they carry the display, the servo only turns it")
    lines.append("   2 x steel pin (6x12 and 5x12)    in the pod lid: the tower fits only one way")
    lines.append("   1 x VESA 75x75 tilt bracket      printed PETG yoke on both servo horns + 4x M4 screws/inserts carrying display_housing")
    lines.append("   1 x display housing + back       printed PETG bezel + VESA back for 7in LCD, cable cover, camera rail and adapter")
    lines.append("   1 x depth and colour camera      Orbbec Gemini 2 (to buy, VERIFY), on rail + adapter on top of the display; USB 3; the only obstacle sensor")
    lines.append("   1 x 7in HDMI LCD (H) (bought)    Waveshare no-case panel in display_housing; HDMI to the Pi, 5V from its own converter in pod_base; its touch socket stays empty")
    lines.append("   1 x 5 V converter (to buy)       small, fixed output, for the display; UPS battery output in")
    lines.append("   1 x USB Wi-Fi CF-922AC (bought)  strapped to a mast at the pod's right rear corner; the post comes off with two screws")
    lines.append("   1 x mini speaker 3W 8R (bought)  1x enclosed driver in pod_base front bay, played by the voice board")
    lines.append("   1 x voice board (to buy)         reSpeaker Flex XVF3800, circular version: main board above the UPS, round microphone board in its own small head on the lid's left rear corner")
    lines.append("   1 x small USB hub (to buy)       in pod_base: voice board and Wi-Fi adapter to one USB 2 socket of the Pi")
    lines.append("   1 x pod UPS 3S (bought)          module + 3x18650 in pod_base: 5V/5A to the Pi, battery output (2 A at most) to the 2 display servos and the display's converter")
    lines.append("")
    lines.append("Printed parts (PETG):")
    lines.append("   Chassis: 4x driver tray, battery, ESP32 and hub trays, relay, fuse and 2x lever connector racks, stop button bracket, dock bracket + cover;")
    lines.append("   Head pod: pod_base shell + lid + middle plate + inner cover + door + hub holder + cable tray + sleeve collar + charging cap, microphone head in two parts, Wi-Fi mast bracket + post, pan tower/tray/hub/spacer/coupler, 2x cable bar, display mast,")
    lines.append("   VESA 75x75 bracket, display housing + VESA back + cable cover, camera rail + adapter")
    lines.append("")
    lines.append("Parts legend (names match the STEP tree, viewer and template sheet 6; the arm's parts follow below):")
    lines.append("   corner parts carry FL/FR/RL/RR; wheels also carry L/R hand")
    lines.append("   [laser] = cut from plate, [print] = PETG print, [official] = maker's file from arm_package.py, [bought] = vendor part")
    def legend(held: bool) -> list[str]:
        rows = []
        for pid, name, qty, dims, purpose, _color, verify, process, material in P.PARTS:
            if (pid in P.ARM_PARTS) == held:
                spec = f"{dims}, {material}" if material else dims
                rows.append(f"   {pid:<16} x{qty:<7} {spec:<46} {name}; {purpose}{'  VERIFY' if verify else ''}  [{process}]")
        return rows

    lines += legend(False)
    lines.append("")
    lines.append(f"================ {P.ARM_ON_HOLD} ================")
    lines.append("Which arm, and which servos, is open. This block only records what the model shows today. Nothing here is counted above.")
    lines.append("   1 x arm, printed from its maker's files (cad/arm_package.py), with six servos of its own, ID1 to ID6. Never print our so101_* shapes.")
    lines.append("   1 x wrist RGB camera             32x32 USB board, in the official hex-nut mount; not bought")
    for size, head, n, where in P.ARM_SCREWS:
        lines.append(f"{n:4d} x {size} {head}: {where}")
    lines.append(f"{P.ARM_INSERTS_M3:4d} x M3 heat-set insert, in the arm's printed parts")
    for what, n, where in P.ARM_HARDWARE:
        lines.append(f"{n:4d} x {what}: {where}")
    lines += legend(True)
    lines.append("")
    return "\n".join(lines)


def clear() -> None:
    """Delete what an earlier run wrote: old files must not look valid."""
    for name in (*SHEETS.values(), *OLD, "template.pdf", "manifest.txt"):
        path = os.path.join(OUT, name)
        if os.path.exists(path):
            os.remove(path)


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    clear()
    bad = [line.strip() for line in P.check() + G.lint() if "FAIL" in line]
    if bad:
        print("\n".join(bad))
        print(f"{len(bad)} failure(s): nothing written, and the files of the last run are deleted")
        return 1
    plates = G.plates()
    try:
        for p in plates:
            plate_dxf(p, os.path.join(OUT, SHEETS[p.name]))
        template.build(os.path.join(OUT, "template.pdf"))
        with open(os.path.join(OUT, "manifest.txt"), "w", encoding="utf-8") as fh:
            fh.write(manifest(plates))
    except BaseException:
        clear()                         # half a set is not a set
        raise

    for name in (*SHEETS.values(), "template.pdf", "manifest.txt"):
        print(f"{os.path.getsize(os.path.join(OUT, name)):8d}  {name}")
    print(f"both plates: {P.PLATE_ON_HOLD}. check_rover.py and check_pod.py test the solids; run them too before anything is cut")
    return 0


if __name__ == "__main__":
    sys.exit(main())
