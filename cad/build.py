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
    mast_screws = count("lidar mast") + count("camera mast")
    lines.append("Hardware not on these plates:")
    lines.append("   4 x 37 mm L-bracket, 3 mm          holds the motors under the base plate")
    lines.append(f"   4 x M3 x {P.DECK_GAP:g} mm standoff         between the decks")
    lines.append(f"{foot_screws:3d} x M3 x 8 screw + nut        bracket feet to base plate (4 per bracket)")
    lines.append("  16 x M3 x 8 screw + nut        motors to brackets (4 per motor, VERIFY)")
    lines.append(f"{standoff_screws:3d} x M3 x 8 screw             deck standoffs (top and bottom)")
    lines.append(f"{mast_screws:3d} x M3 x 8 screw             lidar + camera mast bases")
    lines.append("   4 x M3 x 10 screw + insert     carrier plate to case shell bosses; "
                 "Pi uses M2.5 into carrier pillars")
    lines.append("   4 x 6 mm-to-hex coupling           6 mm shaft to the wheel hub")
    lines.append("   1 x e-stop switch (panel, Ø22)   upper plate rear-left, breaks the motor bus")
    lines.append("   1 x DC charge inlet (panel)      charger input only -- never the motor bus")
    dock_screws = count("dock bracket")
    lines.append(f"{dock_screws:3d} x M3 x 10 screw + nut    dock-bracket ears to base front edge (through-bolt)")
    lines.append("   1 x printed dock bracket         PETG wrap, INSULATING (carries no current); holds 2x pogo pins")
    lines.append("   2 x pogo pin (bought)            metal contacts only: dock plate -> pin -> wire -> charger input")
    lines.append("   1 x printed pantilt_pedestal     PETG flange on the slim case top; pan MG90S sits in the turret well")
    lines.append("   1 x printed pantilt_yoke         PETG pan rotor: open-bay plate + cheeks; tilt MG90S bolts in the cheeks")
    lines.append("   1 x printed pantilt_tilt_arm     PETG tray pocketing the Camera Module 3 board; side plate to the tilt horn")
    lines.append("   2 x MG90S servo (bought)         pan + tilt, off the fused 6 V rail, PCA9685 PWM from the Pi (VERIFY sample dims)")
    lines.append("   1 x PCA9685 servo driver (bought) 16ch I2C PWM on the carrier; Pi owns pan-tilt standalone")
    lines.append("   1 x Camera Module 3 (bought)     IMX708; CSI ribbon 300 mm 22->15 FFC with service loops (VERIFY length)")
    lines.append("   1 x printed display case + back  PETG slim shell + vented rear cover; carrier + panel inside")
    lines.append("   1 x carrier plate (printed)      PETG frame behind the panel: Pi/UPS/bucks/PCA9685 ride it")
    lines.append("   1 x 7in HDMI LCD (H) (bought)    Waveshare no-case panel in the bezel; HDMI + touch USB to the Pi, power via Power Only port, speakers on its 4-pin amp")
    lines.append("   cables                         HDMI (Pi micro-HDMI adapter incl.) + USB touch + fused 5.1 V power tap (2 A) + USB-C buck->Pi + I2C/module leads -- lengths VERIFY")
    lines.append("   2 x mini speaker 3W 8R (bought)  enclosed drivers in printed pods at the case-top corners, panel 4-pin amp")
    lines.append("   1 x INMP441 I2S mic module       standalone breakout in right-wall pod, 20 cm cable to Pi 40-pin (left channel)")
    lines.append("   1 x head UPS 3S (bought)         module + 3x18650 on the carrier; charges from the robot UPS when docked")
    lines.append("   1 x dovetail shoe + receiver     printed PETG: shoe under case, receiver bolted to deck grid; 1x thumb screw locks")
    lines.append("   1 x umbilical connector pair     locking 8-way (12 V charge x2, GND x2, USB D+/D-, dock-detect): deck socket <-> case inlet")
    lines.append("")
    lines.append("Printed adapters (PETG, bolt to the 20 mm grid -- see HARDWARE.md 9.10):")
    lines.append("   ESP32-S3 carrier + IMU, 4x BTS7960 trays, lidar mast, head")
    lines.append("   dovetail receiver (deck), under-deck nut block (lock screw);")
    lines.append("   in/on the companion head: display case + rear cover, carrier")
    lines.append("   plate, speaker pods, mic pod, dovetail shoe, pantilt parts")
    lines.append("")
    lines.append("Parts legend (names match the STEP tree, viewer and template sheet 6):")
    lines.append("   corner parts carry FL/FR/RL/RR; wheels also carry L/R hand")
    lines.append("   [laser] = cut from plate, [print] = PETG print, [bought] = vendor part")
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
