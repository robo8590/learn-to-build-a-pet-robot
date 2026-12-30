"""Render every manufacturing artefact for the chassis from params.py.

    python3 cad/build.py

Writes to cad/out/:
    sheet_1_base_plate.dxf      laser / waterjet cut, 1:1 mm
    sheet_2_upper_plate.dxf     laser cut, 1:1 mm
    template.pdf                6 sheets: 5 at 1:1 + parts legend, print to check fit by hand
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
    lines.append("   4 x M4 x 25 socket + nut       SO-ARM101 base, from above; the nuts lie in arm_nut_frame under the plate")
    lines.append("   2 x M3 x 8 flat                arm_nut_frame to the upper plate, countersunk by hand from above")
    for size, head, n, where in P.ARM_SCREWS:
        lines.append(f"{n:4d} x {size} {head}: {where}")
    for what, n, where in P.ARM_HARDWARE:
        lines.append(f"{n:4d} x {what}: {where}")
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
    lines.append("   1 x SO-ARM101 printed link set   Base_SO101 (deck-mounted), standard Rotation_Pitch, upper/lower/wrist/gripper")
    lines.append("   8 x 12V STS3215 C018 servo       6x SO-ARM101 joints (1:345) + display pan (ID8) + display_tilt (ID7) on mast; display pair from the pod UPS, arm from its own 12 V supply")
    lines.append("   1 x Bus Servo Adapter (A)        Waveshare UART/USB TTL adapter in pod_base (9-12.6 V direct from 3S)")
    lines.append("   1 x printed display mast module  PETG tower, servo tray, hub, spacer, coupler and mast on the pod lid (servo IDs 8/7)")
    lines.append("   2 x 6808-2RS ball bearing        40x52x7, in the pan tower: they carry the display, the servo only turns it")
    lines.append("   2 x steel pin (6x12 and 5x12)    in the pod lid: the tower fits only one way")
    lines.append("   1 x VESA 75x75 tilt bracket      printed PETG yoke on both servo horns + 4x M4 screws/inserts carrying display_housing")
    lines.append("   1 x display housing + back       printed PETG bezel + VESA back for 7in LCD, cable cover, camera rail and adapter")
    lines.append("   1 x depth and colour camera      Orbbec Gemini 2 (to buy, VERIFY), on rail + adapter on top of the display; USB 3; the only obstacle sensor")
    lines.append("   1 x wrist RGB camera (bought)    32x32 USB board on the SO-ARM101 gripper, in the official hex-nut mount (VERIFY model)")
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
    lines.append("   VESA 75x75 bracket, display housing + VESA back + cable cover, camera rail + adapter, arm nut frame")
    lines.append("Official SO-ARM101 files (PETG), from cad/arm_package.py: the arm and the wrist camera's mount. Never print our so101_* shapes.")
    lines.append("")
    lines.append("Parts legend (names match the STEP tree, viewer and template sheet 6):")
    lines.append("   corner parts carry FL/FR/RL/RR; wheels also carry L/R hand")
    lines.append("   [laser] = cut from plate, [print] = PETG print, [official] = maker's file from arm_package.py, [bought] = vendor part")
    for pid, name, qty, dims, purpose, _color, verify, process, material in P.PARTS:
        v = "  VERIFY" if verify else ""
        spec = f"{dims}, {material}" if material else dims
        lines.append(f"   {pid:<16} x{qty:<7} {spec:<46} {name}; {purpose}{v}"
                     f"  [{process}]")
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
