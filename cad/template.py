"""Generate the 1:1 paper template (PDF) for the chassis plates.

Why a paper template: this is the cheapest possible check of a mechanical
design. Print at 100 %, put the real motor, bracket and wheel on top of
the print, and every wrong dimension shows up before anything is cut.

Sheets
  1  base plate, plan, 1:1    (plus adapter footprints from HARDWARE.md 9.10)
  2  upper plate, plan, 1:1   (dovetail receiver, case footprint, arm)
  3  side elevation, 1:1      (X-Z: wheelbase, deck heights, clearance)
  4  front elevation, 1:1     (Y-Z: track, motor gap, wheel clearance)
  5  Z section, 1:1           (between-decks stack: UPS, carrier, pod)
  6  parts legend             (names/dims/purpose mirroring params.PARTS;
                               NOT TO SCALE)
  7  overview, 1:3            (whole robot side+front: display/mast/arm that
                               exceed the 1:1 sheets' Z<240 range; do not
                               measure for fit — use sheets 1-6 for that)

The elevations carry no dimension lines on purpose. They exist so you can hold
a real motor against the outline; the numbers live in the notes panel and in
cad/out/manifest.txt.
"""

from __future__ import annotations

import params as P
import geometry as G
from pdfwrite import Canvas

PAPER_W, PAPER_H = 420.0, 297.0
TOTAL_SHEETS = 8
M = 10.0  # page margin

# Sheet furniture positions, shared by all sheets.
TITLE_W, TITLE_H = 130.0, 22.0
TITLE_X, TITLE_Y = PAPER_W - M - TITLE_W, PAPER_H - M - TITLE_H
CAL_W, CAL_H = 100.0, 18.0
CAL_X, CAL_Y = M, PAPER_H - M - CAL_H

# Footprint / adapter stroke colours (keys the labels on sheets 1-2 and the
# stack on sheet 5).
C_PROJ = (0.65, 0.20, 0.20)     # upper-deck parts projected onto sheet 1
C_UPS = (0.15, 0.35, 0.65)      # UPS module
C_ADAPTER = (0.15, 0.45, 0.25)  # printed adapters / trays / baffle
C_DRIVER = (0.45, 0.25, 0.60)   # BTS7960 trays and XL4015 bucks


def sheet(
    c: Canvas, number: int, title: str, compact: bool = False, scale: str = "1:1"
) -> None:
    scaled = scale == "1:1"
    if compact:
        # Elevations need every millimetre of height, so the header is one line.
        c.text(M, M + 3.0, f"SPARKY chassis  ·  {title}  ·  mm  ·  scale {scale}  ·  print at 100%", 3.0)
    else:
        c.text(M, M + 4.0, "SPARKY  chassis", 3.0)
        c.text(M, M + 10.5, title, 5.4)
        if scaled:
            c.text(M, M + 16.0, "DIMENSIONS IN MILLIMETRES   SCALE 1:1   PRINT AT 100 %, NEVER 'FIT TO PAGE'", 2.5)
        else:
            c.text(M, M + 16.0, f"DIMENSIONS IN MILLIMETRES   {scale}   REFERENCE SHEET", 2.5)

    if scaled:
        # calibration bar: measure this before trusting anything else on the sheet
        c.set_width(0.6)
        c.line(CAL_X, CAL_Y + CAL_H / 2, CAL_X + CAL_W, CAL_Y + CAL_H / 2)
        for xx in (CAL_X, CAL_X + CAL_W):
            c.line(xx, CAL_Y + CAL_H / 2 - 3.0, xx, CAL_Y + CAL_H / 2 + 3.0)
        c.set_width(0.35)
        c.text(CAL_X + CAL_W / 2, CAL_Y + 4.0, "this line is 100 mm long", 2.8, "middle")
        c.text(CAL_X + CAL_W / 2, CAL_Y + 14.5, "if it is not, the printer scaled the page", 2.5, "middle")

    # title block
    c.set_width(0.5)
    c.rect(TITLE_X, TITLE_Y, TITLE_W, TITLE_H)
    c.text(TITLE_X + 2.5, TITLE_Y + 6.5, "SPARKY", 6.5)
    c.text(TITLE_X + TITLE_W - 2.5, TITLE_Y + 6.5, f"SHEET {number} / {TOTAL_SHEETS}", 3.2, "end")
    c.text(TITLE_X + 2.5, TITLE_Y + 12.5, title, 3.0)
    c.text(
        TITLE_X + 2.5,
        TITLE_Y + 18.0,
        f"REV A  ·  units mm  ·  scale {scale}  ·  for fit check, not yet for manufacture",
        2.3,
    )
    c.set_width(0.35)


def notes(c: Canvas, x: float, y: float, lines: list[str], size: float = 2.6) -> None:
    c.set_width(0.5)
    c.line(x, y - 4.0, x + 78.0, y - 4.0)
    c.set_width(0.35)
    for i, line in enumerate(lines):
        c.text(x, y + i * 4.2, line, size)


def leader(
    c: Canvas,
    px: float,
    py: float,
    tx: float,
    ty: float,
    text: str,
    size: float = 2.6,
    anchor: str = "start",
) -> None:
    """Leader line from a feature point (px, py) to a text label at (tx, ty).

    The line stops at the text edge nearest the feature; the label baseline is
    at ty. Used on the elevations and the Z section so every label visibly
    belongs to one solid instead of floating in space.
    """
    w = len(text) * size * 0.52
    if anchor == "middle":
        lx, ex = tx - w / 2.0, tx
    elif anchor == "end":
        lx = tx - w
        # End the line at the text edge nearest the feature (never strike
        # through the text itself).
        ex = lx - 1.5 if px < lx else tx + 1.5
    else:
        lx = tx
        ex = tx + w + 1.5 if px > tx + w else tx - 1.5
    ey = ty - size * 0.35
    c.set_width(0.25)
    c.set_stroke(0.25, 0.25, 0.25)
    c.line(px, py, ex, ey)
    c.set_stroke(0.0, 0.0, 0.0)
    c.set_width(0.35)
    c.text(tx, ty, text, size, anchor)


# --------------------------------------------------------------------------
# Sheet 1 -- base plate plan
# --------------------------------------------------------------------------
def sheet_base(c: Canvas) -> None:
    p = G.base_plate()
    ox, oy = 160.0, 146.0
    sheet(c, 1, "BASE PLATE  -  MOTORS AND BATTERY")

    c.set_width(0.7)
    c.rounded_rect(ox - p.length / 2, oy - p.width / 2, p.length, p.width, p.corner_r)
    c.set_width(0.35)

    # wheel centre lines; the wheels themselves are outboard of this plate.
    # Each is labelled with its corner and mecanum hand (X-configuration):
    # page top = robot left, page bottom = robot right, page right = front.
    for sx in (-1, 1):
        c.centreline(ox + sx * P.WHEELBASE / 2, oy - P.TRACK / 2 - 10, ox + sx * P.WHEELBASE / 2, oy + P.TRACK / 2 + 10)
    c.set_width(0.5)
    for (sx, sy), hand in P.WHEEL_HAND.items():
        c.text(
            ox + sx * P.WHEELBASE / 2 + 10.0,
            oy - sy * (P.PLATE_W / 2.0 - 10.0),
            f"{P.WHEEL_LABEL[(sx, sy)]} = {hand}",
            3.4,
            "middle",
        )
    c.set_width(0.35)

    # bracket feet sit under the plate, so they are drawn dashed
    c.set_dash((2.0, 1.5))
    c.set_stroke(0.4, 0.4, 0.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.rect(
                ox + sx * P.WHEELBASE / 2 - P.BRACKET_FOOT_W / 2,
                oy - sy * P.BRACKET_FOOT_CY - P.BRACKET_FOOT_L / 2,
                P.BRACKET_FOOT_W,
                P.BRACKET_FOOT_L,
            )
    c.set_dash(None)
    c.set_stroke(0.0, 0.0, 0.0)

    for h in p.holes:
        c.circle(ox + h.x, oy - h.y, h.d / 2)
    for s in p.slots:
        c.slot(ox + s.x, oy - s.y, s.length, s.width, -s.angle)

    # dimensions, kept inside the plate so nothing collides with the notes
    c.dim_h(ox - p.length / 2, ox + p.length / 2, oy - p.width / 2 + 8, f"{p.length:g}")
    c.dim_h(
        ox - P.WHEELBASE / 2,
        ox + P.WHEELBASE / 2,
        oy + p.width / 2 - 9,
        f"wheelbase {P.WHEELBASE:g}",
    )
    c.dim_v(ox + p.length / 2 + 6, oy - p.width / 2, oy + p.width / 2, f"{p.width:g}")

    # Adapter footprints from HARDWARE.md 9.10. Everything bolts to the
    # existing 20 mm grid through a printed adapter; lay the real boards on
    # these outlines before cutting anything.
    def footprint(cx: float, cy: float, w: float, h: float, colour: tuple) -> None:
        c.set_dash((1.5, 2.0))
        c.set_stroke(*colour)
        c.rect(ox + cx - w / 2.0, oy - cy - h / 2.0, w, h)
        c.set_dash(None)
        c.set_stroke(0.0, 0.0, 0.0)

    # Robot UPS hanging under the upper deck, projected down.
    # (The Pi/UPS/bucks no longer projected here: they ride the carrier
    # inside the display case -- see sheets 2/5.)
    pcx, pcy = P.LAYOUT_UPS[:2]
    footprint(pcx, pcy, *P.LAYOUT_UPS[2:4], C_UPS)
    c.set_stroke(*C_UPS)
    c.text(ox + pcx, oy - pcy + 24.0, "ups_module 93x60 (under upper deck)", 2.2, "middle")
    c.set_stroke(0.0, 0.0, 0.0)

    # ESP32-S3 carrier on the base plate, rear centre; IMU sits on it.
    ex, ey = P.LAYOUT_ESP32_POS
    ew, ed = P.LAYOUT_ESP32_SIZE
    footprint(ex, ey, ew, ed, C_ADAPTER)
    c.set_stroke(*C_ADAPTER)
    c.text(ox + ex, oy - ey - 2.0, f"esp32_carrier {ew:g}x{ed:g}", 2.1, "middle")
    c.text(ox + ex, oy - ey + 2.6, "ESP32-S3 + IMU", 2.0, "middle")
    ixx, iyy = P.LAYOUT_IMU_POS
    iw, ih = P.LAYOUT_IMU_SIZE
    footprint(ixx, iyy, iw, ih, C_ADAPTER)
    c.set_stroke(*C_ADAPTER)
    c.text(ox + ixx, oy - iyy - 0.4, "IMU", 1.9, "middle")
    c.set_stroke(0.0, 0.0, 0.0)

    # Four BTS7960 trays, one per motor corner, heatsink up.
    bw, bd = P.LAYOUT_BTS_SIZE
    for bx, by in P.LAYOUT_BTS_CENTRES:
        corner = P.corner_label(1 if bx > 0 else -1, 1 if by > 0 else -1)
        footprint(bx, by, bw, bd, C_DRIVER)
        c.set_stroke(*C_DRIVER)
        c.text(ox + bx, oy - by - 1.6, f"bts7960_{corner}", 2.3, "middle")
        c.text(ox + bx, oy - by + 3.0, f"tray {bw:g}x{bd:g}", 2.1, "middle")
    c.set_stroke(0.0, 0.0, 0.0)

    notes(
        c,
        328.0,
        50.0,
        [
            "BASE PLATE  x1",
            f"material   {P.PLATE_MATERIAL}",
            f"size       {p.length:g} x {p.width:g}, R{p.corner_r:g}",
            f"thickness  {p.thickness:g}",
            "",
            "CUT LIST",
            "  16  slot 8 x 3.5   motor brackets",
            "   4  slot 22 x 10   motor cables",
            "   4  hole 3.4       deck standoffs",
            "   2  hole 24        deck cable pass",
            "   1  hole 12        charge inlet (front centre)",
            "   2  hole 3.4       dock bracket ears (PETG)",
            f"  {sum(1 for h in p.holes if h.note == 'grid'):2d}  hole 3.4       bolt-down grid",
            "",
            "HOW TO CHECK THIS SHEET",
            "1. print it, then measure the",
            "   100 mm bar at the bottom left",
            "2. lay a 37 mm L-bracket on one",
            "   group of four slots: all four",
            "   screws must pass through",
            "3. the four dashed rectangles",
            "   are the bracket feet, which",
            "   bolt to the UNDERSIDE",
            "4. the wheel centre lines must",
            "   land on the real wheel flange",
            "5. MECANUM HANDS (X-config):",
            "   FL=L  FR=R  RL=R  RR=L",
            "   lay each real wheel on its",
            "   label and check the rollers",
            "   match before mounting",
            "",
            "ADAPTER FOOTPRINTS (dashed)",
            "purple: bts7960_FL/FR/RL/RR trays 56x44",
            "blue: ups_module 93x60 projected",
            "  from under the upper deck",
            "green: ESP32-S3 carrier + IMU",
            "Pi/UPS/speaker/mic/adapter live in",
            "  pod_base on upper deck (sheets 2/5)",
        ],
    )


# --------------------------------------------------------------------------
# Sheet 2 -- upper plate plan
# --------------------------------------------------------------------------
def sheet_upper(c: Canvas) -> None:
    p = G.upper_plate()
    ox, oy = 160.0, 146.0
    sheet(c, 2, "UPPER PLATE  -  POD BASE STAND, SO-ARM101")

    c.set_width(0.7)
    c.rounded_rect(ox - p.length / 2, oy - p.width / 2, p.length, p.width, p.corner_r)
    c.set_width(0.35)

    # component footprints, so real boards can be laid on the print
    c.set_dash((1.5, 2.0))
    pcx, pcy = P.LAYOUT_UPS[:2]      # robot UPS centre (hangs under this deck)

    # UPS that hangs beneath the upper deck (robot UPS, stays on robot)
    c.set_stroke(*C_UPS)
    c.rect(ox + pcx - 46.5, oy - pcy - 30.0, 93.0, 60.0)
    c.text(ox + pcx, oy - pcy + 23.5, "ups_module 93x60x28 (hangs under this deck)", 2.3, "middle")

    # Redesigned pod_base footprint + internal components + SO-ARM101 base + VESA display
    c.set_stroke(*C_ADAPTER)
    pb_x0 = P.POD_BASE_CENTRE_X - P.POD_BASE_L / 2.0
    c.rect(ox + pb_x0, oy - P.POD_BASE_W / 2.0, P.POD_BASE_L, P.POD_BASE_W)
    c.text(ox + P.POD_BASE_CENTRE_X, oy - P.POD_BASE_W / 2.0 - 4.0,
           f"pod_base {P.POD_BASE_L:g}x{P.POD_BASE_W:g}x{P.POD_BASE_H:g} (4x M4 from below)", 2.0, "middle")

    # Internal pod_base footprints (dashed); label only where the name fits
    # inside its own rectangle (the 4 mm-wide mic box would overflow).
    for name, (x0, x1, y0, y1, _z0, _z1) in P.pod_internal_boxes().items():
        c.set_stroke(*C_DRIVER if "adapter" in name or "amp" in name else C_UPS)
        c.rect(ox + P.POD_BASE_CENTRE_X + x0, oy - y1, x1 - x0, y1 - y0)
        if x1 - x0 >= len(name) * 1.8 * 0.52 + 2.0:
            c.text(ox + P.POD_BASE_CENTRE_X + (x0 + x1) / 2.0, oy - (y0 + y1) / 2.0,
                   name, 1.8, "middle")

    # SO-ARM101 base + VESA display housing (plan projection above pod_base)
    c.set_stroke(*C_ADAPTER)
    c.rect(ox + P.SO101_BASE_X - P.SO101_BASE_L / 2.0, oy - P.ARM_DOCK_Y - P.SO101_BASE_W / 2.0,
           P.SO101_BASE_L, P.SO101_BASE_W)
    c.text(ox + P.SO101_BASE_X, oy - P.ARM_DOCK_Y - 4.0, "so101_base (4x M4 from above)", 2.0, "middle")
    c.text(ox + P.SO101_BASE_X, oy - P.ARM_DOCK_Y, "outline: VERIFY on the real arm", 1.8, "middle")
    c.rect(ox + P.DISPLAY_HOUSING_BACK_X, oy - P.DISPLAY_HOUSING_W / 2.0,
           P.DISPLAY_HOUSING_DEPTH, P.DISPLAY_HOUSING_W)
    c.text(ox + P.DISPLAY_HOUSING_BACK_X, oy + P.DISPLAY_HOUSING_W / 2.0 + 9.0,
           "display_housing (VESA 75x75, mast-mounted)", 2.0)

    c.set_stroke(0.0, 0.0, 0.0)
    c.set_dash(None)

    leader(c, ox + P.ARM_FRAME_SCREWS[0][0] - 1.5, oy - P.ARM_DOCK_Y - P.ARM_FRAME_SCREWS[0][1] + 1.5,
           ox + 72.0, oy + 58.0, "2x countersink M3 from above, by hand", 2.0)

    for h in p.holes:
        c.circle(ox + h.x, oy - h.y, h.d / 2)
    for s in p.slots:
        c.slot(ox + s.x, oy - s.y, s.length, s.width, -s.angle)

    c.dim_h(ox - p.length / 2, ox + p.length / 2, oy - p.width / 2 + 8, f"{p.length:g}")
    c.dim_v(ox + p.length / 2 + 6, oy - p.width / 2, oy + p.width / 2, f"{p.width:g}")

    notes(
        c,
        328.0,
        50.0,
        [
            "UPPER PLATE  x1",
            f"material   {P.UPPER_MATERIAL}",
            f"size       {p.length:g} x {p.width:g}, R{p.corner_r:g}",
            f"thickness  {p.thickness:g}",
            "",
            "CUT LIST",
            "   4  hole 3.4   deck standoffs",
            f"   1  hole {P.CABLE_HOLE_D:g}    cable pass",
            "   4  hole 4.5   pod, M4 from below",
            "   4  hole 4.5   arm, M4 from above",
            "   2  hole 3.4   arm nut frame, countersunk",
            "   1  slot 48x24 pod cables, edge strip",
            f"  {sum(1 for h in p.holes if h.note == 'grid'):2d}  hole 3.4   bolt-down grid",
            "DO NOT CUT YET: arm not measured, e-stop",
            "and START not decided (no holes here).",
            "",
            "POD BASE STAND (sheets 2/3/5):",
            f"  {P.POD_BASE_L:g}x{P.POD_BASE_W:g}x{P.POD_BASE_H:g} mm PETG enclosure",
            "  Contains: Pi 5 + NVMe, UPS 3S",
            "  (direct 5V/5A + 12V 3S, no bucks),",
            "  1x speaker + amp, INMP441 mic,",
            "  Waveshare Bus Servo Adapter (A).",
            "",
            "SO-ARM101 + DISPLAY (decoupled):",
            f"  SO-ARM101 in front of the pod, pan axis",
            f"  X {P.ARM_PAN_X:g}, Y {P.ARM_DOCK_Y:g} (left).",
            "  Display on its own mast on the",
            "  pod lid (rear): 7th 12V STS3215",
            "  tilt + VESA 75x75 7\" display,",
            "  RGB-D camera on top; wrist RGB",
            "  camera on the arm. (No lidar.)",
        ],
    )


# --------------------------------------------------------------------------
# Elevations
# --------------------------------------------------------------------------
FLOOR_Y = 252.0


def _parked_points() -> tuple[tuple[float, float], ...]:
    """(shoulder, elbow, wrist, gripper tip) XZ of the parked arm fold,
    from the same pose as model.so101_arm_parts(), seen from the side."""
    import so101

    return tuple((p[0], p[2]) for p in so101.joint_points(P.SO101_PARK, so101.deck()))


def _parked_front_y(i: int) -> float:
    """Y of point i of _parked_points(), for the front view."""
    import so101

    return float(so101.joint_points(P.SO101_PARK, so101.deck())[i][1])


def _elev_frame(c: Canvas, number: int, title: str) -> None:
    sheet(c, number, title, compact=True)
    c.set_width(0.8)
    c.line(20.0, FLOOR_Y, PAPER_W - 20.0, FLOOR_Y)
    c.set_width(0.35)
    c.text(PAPER_W - 24.0, FLOOR_Y - 3.0, "floor", 2.6, "end")


def sheet_side(c: Canvas) -> None:
    _elev_frame(c, 3, "SIDE ELEVATION  -  DECK HEIGHTS AND CLEARANCE")
    ox = 180.0

    def X(x: float) -> float:
        return ox + x

    def Z(z: float) -> float:
        return FLOOR_Y - z

    def box(x: float, z: float, w: float, h: float) -> None:
        """Rectangle spanning z .. z+h (z is the lower edge, in model space)."""
        c.rect(x, Z(z + h), w, h)

    c.set_width(0.7)
    for sx in (-1, 1):
        c.circle(X(sx * P.WHEELBASE / 2), Z(P.AXLE_Z), P.WHEEL_R)
    c.set_width(0.35)

    # motors project as a 37 mm circle on the axle
    for sx in (-1, 1):
        c.circle(X(sx * P.WHEELBASE / 2), Z(P.AXLE_Z), P.MOTOR_DIA / 2)
        # bracket foot, bolted under the base plate
        box(X(sx * P.WHEELBASE / 2) - P.BRACKET_FOOT_W / 2, P.BASE_Z - P.BRACKET_T, P.BRACKET_FOOT_W, P.BRACKET_T)

    box(X(-P.PLATE_L / 2), P.BASE_Z, P.PLATE_L, P.PLATE_T)
    box(X(-P.UPPER_L / 2), P.UPPER_Z, P.UPPER_L, P.UPPER_T)

    # pod_base + deck-mounted SO-ARM101 base (this A3 sheet shows 1:1 up to
    # Z=240; the mast display + depth camera above are listed in the notes).
    pb_x0 = P.POD_BASE_CENTRE_X - P.POD_BASE_L / 2.0
    box(X(pb_x0), P.POD_BASE_BOTTOM_Z, P.POD_BASE_L, P.POD_BASE_H)
    box(X(P.SO101_BASE_X - P.SO101_BASE_L / 2.0), P.SO101_BASE_BOTTOM_Z,
        P.SO101_BASE_L, min(P.SO101_BASE_H, 240.0 - P.SO101_BASE_BOTTOM_Z))
    # Turret + parked arm rise above this sheet's top edge — see sheet 7.
    c.text(X(P.SO101_BASE_X), 30.0, "turret + parked arm above — see sheet 7", 2.2, "middle")
    c.text(X(P.POD_BASE_CENTRE_X + 20), 32.0,
           f"display mast + RGB-D camera above (max Z={P.OUTER_H:.0f})", 2.4, "middle")
    c.centreline(X(-P.OUTER_L / 2), Z(P.AXLE_Z), X(P.OUTER_L / 2), Z(P.AXLE_Z))

    # leader labels, each anchored to the solid it names
    leader(
        c,
        X(P.WHEELBASE / 2) + 30.6,
        Z(P.AXLE_Z) - 25.7,
        X(P.WHEELBASE / 2) + 46,
        Z(P.WHEEL_DIA) - 6,
        f"wheel Ø{P.WHEEL_DIA:g} × {P.WHEEL_WIDTH:g}, hex {P.WHEEL_BORE_HEX:g}",
        2.6,
    )
    leader(
        c,
        X(pb_x0 + P.POD_BASE_L),
        Z(P.POD_BASE_BOTTOM_Z + P.POD_BASE_H / 2.0),
        X(pb_x0 + P.POD_BASE_L) + 22,
        Z(P.POD_BASE_BOTTOM_Z + P.POD_BASE_H / 2.0) - 8,
        f"pod_base {P.POD_BASE_L:g}x{P.POD_BASE_W:g}x{P.POD_BASE_H:g}",
        2.5,
    )
    leader(
        c,
        X(P.DISPLAY_HOUSING_FRONT_X),
        Z(238.0),
        X(P.DISPLAY_HOUSING_FRONT_X) + 18,
        20.0,
        f"VESA 75x75 display Z={P.DISPLAY_BOTTOM_Z:g}..{P.DISPLAY_TOP_Z:g} (above sheet)",
        2.5,
    )
    leader(
        c,
        150.0,
        Z(P.BASE_Z),
        128.0,
        Z(P.BASE_Z) + 15,
        f"base_plate {P.PLATE_L:g}×{P.PLATE_W:g}×{P.PLATE_T:g} (Z {P.BASE_Z:g}-{P.BASE_TOP_Z:g})",
        2.6,
    )
    leader(
        c,
        X(P.UPPER_L / 2),
        Z(P.UPPER_Z + P.UPPER_T / 2),
        X(P.UPPER_L / 2) + 7,
        242.0,
        f"upper_plate {P.UPPER_L:g}×{P.UPPER_W:g}×{P.UPPER_T:g} (Z {P.UPPER_Z:g}-{P.UPPER_TOP_Z:g})",
        2.6,
    )

    notes(
        c,
        332.0,
        44.0,
        [
            "MEASURE THESE ON THE REAL PARTS",
            "",
            f"deck underside above floor    {P.BASE_Z:g}",
            f"axle height                   {P.AXLE_Z:g}",
            f"bracket face bottom           {P.BASE_Z - P.BRACKET_FACE_H:g}   <- lowest point",
            f"motor bottom above floor      {P.AXLE_Z - P.MOTOR_DIA / 2:g}",
            f"upper deck top                {P.UPPER_TOP_Z:g}",
            f"pod_base stand                {P.POD_BASE_BOTTOM_Z:g}..{P.POD_BASE_TOP_Z:g}",
            f"SO-ARM101 base (deck)         {P.SO101_BASE_BOTTOM_Z:g}..{P.SO101_BASE_TOP_Z:g}",
            f"display tilt axis             Z={P.DISPLAY_TILT_AXIS_Z:g}",
            f"VESA display housing          {P.DISPLAY_BOTTOM_Z:g}..{P.DISPLAY_TOP_Z:g}",
            f"RGB-D camera (on display)     Z={P.DEPTH_CAM_CENTRE_Z:g} (swept {P.display_swept_top_z():.0f})",
            f"SO-ARM101 upright top         {P.SO101_UPRIGHT_TOP_Z:.0f}  (above this sheet)",
            f"wheelbase                     {P.WHEELBASE:g}",
            "",
            "The 20 mm under the bracket faces",
            "decides whether the robot climbs a",
            "rug or a door threshold. Measure a",
            "real rug and real parts before cutting.",
            "",
            "The wheels are outboard of the plate",
            "edge, so the overlap drawn here is",
            "only a projection: nothing touches.",
        ],
    )


def sheet_front(c: Canvas) -> None:
    _elev_frame(c, 4, "FRONT ELEVATION  -  TRACK AND MOTOR GAP")
    ox = 200.0

    def Y(y: float) -> float:
        return ox - y  # page right = robot right

    def Z(z: float) -> float:
        return FLOOR_Y - z

    def box(y: float, z: float, w: float, h: float) -> None:
        """Rectangle spanning y .. y+w in model space."""
        c.rect(min(Y(y), Y(y + w)), Z(z + h), abs(w), h)

    tw = P.TRACK / 2
    for sy in (-1, 1):
        box(sy * tw - P.WHEEL_WIDTH / 2 * sy, 0.0, sy * P.WHEEL_WIDTH, P.WHEEL_DIA)
        c.centreline(Y(sy * tw) - 4, Z(P.AXLE_Z), Y(sy * tw) + 4, Z(P.AXLE_Z))
        # coupling between the hex wheel bore and the 6 mm shaft
        box(sy * P.BRACKET_FACE_Y, P.AXLE_Z - 6.0, sy * P.COUPLING_LEN, 12.0)
        # bracket vertical face
        box(sy * (P.BRACKET_FACE_Y - P.BRACKET_T), P.BASE_Z - P.BRACKET_FACE_H, sy * P.BRACKET_T, P.BRACKET_FACE_H)
        # motor body
        box(
            sy * P.MOTOR_INBOARD_Y,
            P.AXLE_Z - P.MOTOR_DIA / 2,
            sy * (P.BRACKET_FACE_Y - P.BRACKET_T - P.MOTOR_INBOARD_Y),
            P.MOTOR_DIA,
        )

    box(P.PLATE_W / 2, P.BASE_Z, -P.PLATE_W, P.PLATE_T)
    box(P.UPPER_W / 2, P.UPPER_Z, -P.UPPER_W, P.UPPER_T)

    # Pod + deck-mounted arm, front view (cropped at the sheet top, Z=240;
    # full display/arm heights are on the sheet 7 overview).
    box(-P.POD_BASE_W / 2, P.POD_BASE_BOTTOM_Z, P.POD_BASE_W, P.POD_BASE_H)
    box(P.ARM_DOCK_Y + P.SO101_BASE_W / 2, P.SO101_BASE_BOTTOM_Z, -P.SO101_BASE_W,
        min(P.SO101_BASE_TOP_Z, 240.0) - P.SO101_BASE_BOTTOM_Z)
    c.text(ox, 36.0, "pod + arm base (turret cropped at Z=240) — see sheet 7", 2.2, "middle")

    c.dim_h(Y(P.OUTER_W / 2), Y(-P.OUTER_W / 2), FLOOR_Y - 94.0, f"overall width {P.OUTER_W:g}")
    c.dim_h(Y(tw), Y(-tw), FLOOR_Y - 84.0, f"track {P.TRACK:g} (wheel planes)")

    # leader labels (left wheel, below the right coupling, under the motor)
    leader(
        c,
        Y(tw) - P.WHEEL_WIDTH / 2.0,
        Z(P.WHEEL_DIA) + 18.0,
        38.0,
        Z(P.WHEEL_DIA) + 18.0,
        f"wheel Ø{P.WHEEL_DIA:g} × {P.WHEEL_WIDTH:g}",
        2.6,
        "end",
    )
    leader(
        c,
        Y(-P.BRACKET_FACE_Y - P.COUPLING_LEN / 2.0),
        Z(P.AXLE_Z - 6.0),
        304.0,
        Z(P.AXLE_Z - 6.0) + 14.0,
        f"coupling {P.COUPLING_LEN:g} mm",
        2.0,
    )
    leader(
        c,
        Y(P.MOTOR_INBOARD_Y + 20.0),
        Z(P.AXLE_Z - P.MOTOR_DIA / 2.0),
        105.0,
        Z(P.AXLE_Z - P.MOTOR_DIA / 2.0) + 13.0,
        f"motor Ø{P.MOTOR_DIA:g} × {P.MOTOR_LEN:g} (VERIFY)",
        2.3,
    )

    # Front-wheel hands (X-config): robot-left front is L, robot-right is R.
    for sy in (-1, 1):
        c.text(
            Y(sy * tw),
            Z(P.WHEEL_DIA) + 10.0,
            f"{P.WHEEL_LABEL[(1, sy)]} = {P.WHEEL_HAND[(1, sy)]}",
            3.2,
            "middle",
        )

    notes(
        c,
        30.0,
        44.0,
        [
            "MEASURE THESE ON THE REAL PARTS",
            "",
            f"track, wheel plane to plane  {P.TRACK:g}",
            f"motor body length            {P.MOTOR_LEN:g}   VERIFY",
            f"coupling length              {P.COUPLING_LEN:g}   (hshop 12x18)",
            f"wheel width                  {P.WHEEL_WIDTH:g}   (hshop drawing)",
            f"gap between the two motors   {2 * P.MOTOR_INBOARD_Y:g}",
            "",
            "MECANUM HANDS (X-configuration):",
            "FL=L  FR=R  RL=R  RR=L",
            "Swapping any side makes the robot",
            "spin instead of strafe. Check the",
            "real wheel for its L/R mark and",
            "roller angle before mounting.",
            "",
            "The coupling adapts the 6 mm shaft",
            "to the wheel hub: without it the",
            "wheel does not drive at all, it",
            "just spins free.",
        ],
    )


# --------------------------------------------------------------------------
# Sheet 5 -- Z section: between-decks stack
# --------------------------------------------------------------------------
def sheet_stack(c: Canvas) -> None:
    _elev_frame(c, 5, "Z SECTION  -  BETWEEN-DECKS STACK")
    ox = 170.0

    def X(x: float) -> float:
        return ox + x

    def Z(z: float) -> float:
        return FLOOR_Y - z

    def mrect(x: float, z: float, w: float, h: float) -> None:
        """Rectangle from model-space x, z (lower-left) and size w, h."""
        c.rect(X(x), Z(z + h), w, h)

    # plates
    c.set_width(0.55)
    mrect(-P.PLATE_L / 2.0, P.BASE_Z, P.PLATE_L, P.PLATE_T)
    mrect(-P.UPPER_L / 2.0, P.UPPER_Z, P.UPPER_L, P.UPPER_T)
    c.set_width(0.35)

    # deck standoffs at the corners (behind the section plane)
    c.set_dash((1.5, 2.0))
    c.set_stroke(0.4, 0.4, 0.4)
    for x, _y in P.STANDOFF_POS:
        mrect(x - 2.5, P.BASE_TOP_Z, 5.0, P.DECK_GAP)
    c.set_dash(None)
    c.set_stroke(0.0, 0.0, 0.0)

    # ESP32-S3 carrier on a 6 mm printed mount + IMU on top (rear centre)
    c.set_dash((1.5, 2.0))
    c.set_stroke(*C_ADAPTER)
    ex, _ey = P.LAYOUT_ESP32_POS
    ew, _ed = P.LAYOUT_ESP32_SIZE
    mrect(ex - ew / 2.0, P.BASE_TOP_Z, ew, 6.0)
    mrect(ex - ew / 2.0, P.BASE_TOP_Z + 6.0, ew, 12.0)
    ixx, _iyy = P.LAYOUT_IMU_POS
    iw, _ih = P.LAYOUT_IMU_SIZE
    c.set_stroke(*C_UPS)
    mrect(ixx - iw / 2.0, P.BASE_TOP_Z + 18.0, iw, 3.0)
    c.set_dash(None)
    c.set_stroke(*C_ADAPTER)
    c.text(ox + ex, Z(P.BASE_TOP_Z + 16.0), "esp32_carrier + imu", 2.0, "middle")
    c.text(ox + ex, Z(P.BASE_TOP_Z + 10.0), "Z 75-90", 1.9, "middle")

    # UPS module hanging 4 mm below the upper deck (fits the 60 mm gap)
    ub_w, ub_h = 93.0, 28.0
    ups_cx = P.LAYOUT_UPS[0]
    ups_z = P.UPPER_Z - ub_h - 4.0
    c.set_stroke(*C_UPS)
    mrect(ups_cx - ub_w / 2.0, ups_z, ub_w, ub_h)
    c.text(X(ups_cx), Z(ups_z + ub_h / 2.0) - 1.5, "ups_module 93×60×28", 2.3, "middle")
    c.text(
        X(ups_cx),
        Z(ups_z + ub_h / 2.0) + 3.0,
        f"Z {ups_z:g}-{ups_z + ub_h:g}  (3S cells)",
        2.1,
        "middle",
    )

    # Redesigned pod_base (rear) + deck-mounted SO-ARM101 base in front of it;
    # the decoupled display mast + RGB-D camera are above this sheet's range.
    pb_x0 = P.POD_BASE_CENTRE_X - P.POD_BASE_L / 2.0
    c.set_stroke(*C_ADAPTER)
    mrect(pb_x0, P.POD_BASE_BOTTOM_Z, P.POD_BASE_L, P.POD_BASE_H)
    c.set_stroke(*C_UPS)
    ux = P.POD_BASE_CENTRE_X + P.POD_UPS_LOCAL[0]
    mrect(ux - P.POD_UPS_SIZE[0] / 2.0, P.POD_BASE_BOTTOM_Z + P.POD_UPS_Z,
          P.POD_UPS_SIZE[0], P.POD_UPS_SIZE[2])
    c.set_stroke(*C_ADAPTER)
    px = P.POD_BASE_CENTRE_X + P.POD_PI5_LOCAL[0]
    mrect(px - P.POD_PI5_SIZE[0] / 2.0, P.POD_BASE_BOTTOM_Z + P.POD_PI5_Z,
          P.POD_PI5_SIZE[0], P.POD_PI5_SIZE[2])
    c.set_stroke(*C_DRIVER)
    sx_p = P.POD_BASE_CENTRE_X + P.POD_SPEAKER_LOCAL[0]
    mrect(sx_p - P.SPEAKER_T / 2.0, P.POD_BASE_BOTTOM_Z + P.POD_SHELL_T,
          P.SPEAKER_T, P.SPEAKER_W)
    c.set_stroke(*C_ADAPTER)
    mrect(P.SO101_BASE_X - P.SO101_BASE_L / 2.0, P.SO101_BASE_BOTTOM_Z,
          P.SO101_BASE_L, P.SO101_BASE_H)
    c.set_stroke(0.0, 0.0, 0.0)
    c.text(X(P.POD_BASE_CENTRE_X), Z(P.POD_BASE_TOP_Z) + 8.0,
           "pod_base (Pi5, UPS 3S, speaker, mic, adapter)", 2.0, "middle")
    c.text(X(P.SO101_BASE_X), Z(208.0),
           "so101 base (deck) + turret above", 2.0, "middle")

    # leader labels for every block in the stack
    leader(c, X(P.POD_BASE_CENTRE_X + P.POD_PI5_LOCAL[0]), Z(P.POD_BASE_BOTTOM_Z + 22.0),
           305.0, Z(178.0),
           "pi5_board + nvme + cooler inside pod_base", 2.4, "end")
    leader(c, X(P.POD_BASE_CENTRE_X + P.POD_UPS_LOCAL[0]), Z(P.POD_BASE_BOTTOM_Z + 14.0),
           305.0, Z(146.0),
           "pod_ups 3S (direct 5V/5A + 12V 3S, no bucks)", 2.4, "end")
    leader(c, X(110.0), Z(P.UPPER_Z), 252.0, Z(P.UPPER_Z) + 34.0,
           f"upper_plate {P.UPPER_L:g}×{P.UPPER_W:g}×{P.UPPER_T:g} (Z {P.UPPER_Z:g}-{P.UPPER_TOP_Z:g})", 2.6)
    leader(c, 100.0, Z(P.BASE_Z), 110.0, Z(P.BASE_Z) + 20.0,
           f"base_plate {P.PLATE_L:g}×{P.PLATE_W:g}×{P.PLATE_T:g} (Z {P.BASE_Z:g}-{P.BASE_TOP_Z:g})", 2.6)
    leader(c, X(140.0) - 2.5, Z(P.BASE_TOP_Z + P.DECK_GAP * 0.75), 300.0,
           Z(80.0),
           f"standoff M3×{P.DECK_GAP:g} (Z {P.BASE_TOP_Z:g}-{P.UPPER_Z:g})", 2.4, "end")
    leader(c, X(P.DISPLAY_HOUSING_FRONT_X), Z(238.0),
           X(P.DISPLAY_HOUSING_FRONT_X) + 16.0, 24.0,
           f"mast display Z={P.DISPLAY_BOTTOM_Z:g}..{P.DISPLAY_TOP_Z:g}, RGB-D top Z={P.DEPTH_CAM_TOP_Z:g} (above)",
           2.4)

    notes(
        c,
        332.0,
        44.0,
        [
            "HEIGHTS ABOVE FLOOR (Z)",
            "",
            f"base plate underside      {P.BASE_Z:g}",
            f"base plate top            {P.BASE_TOP_Z:g}",
            f"robot UPS (under deck)    {ups_z:g} - {ups_z + ub_h:g}",
            f"upper plate               {P.UPPER_Z:g} - {P.UPPER_TOP_Z:g}",
            f"pod_base stand            {P.POD_BASE_BOTTOM_Z:g} - {P.POD_BASE_TOP_Z:g}",
            f"SO-ARM101 base (deck)     {P.SO101_BASE_BOTTOM_Z:g} - {P.SO101_BASE_TOP_Z:g}",
            f"display tilt axis (mast)  {P.DISPLAY_TILT_AXIS_Z:g}",
            f"VESA display housing      {P.DISPLAY_BOTTOM_Z:g} - {P.DISPLAY_TOP_Z:g}",
            f"RGB-D camera centre       {P.DEPTH_CAM_CENTRE_Z:g}",
            f"display+depth swept top   {P.display_swept_top_z():.0f}  (above this sheet)",
            f"SO-ARM101 upright top     {P.SO101_UPRIGHT_TOP_Z:.0f}  (above this sheet)",
            "",
            "BETWEEN-DECKS GAP",
            f"{P.DECK_GAP:g} mm clear between the two",
            f"plates ({P.BASE_TOP_Z:g} to {P.UPPER_Z:g}).",
            "",
            "POD BASE & POWER",
            "pod_base holds Pi 5 + NVMe,",
            "UPS Module 3S, 1x speaker,",
            "INMP441 mic, Bus Servo Adapter",
            "and compact audio amp.",
            "No buck converters: UPS 3S",
            "supplies 5V/5A to Pi+LCD and",
            "12V 3S to 7x STS3215 C018.",
            "",
            "Camera-only navigation: RGB-D",
            "camera on the display, RGB wrist",
            "camera on the arm. No lidar,",
            "",
            "See sheet 1 for base plate",
            "and sheet 2 for pod_base plan.",
        ],
    )


# --------------------------------------------------------------------------
# Sheet 6 -- parts legend (NOT TO SCALE)
# --------------------------------------------------------------------------
def sheet_legend(c: Canvas) -> None:
    sheet(c, 6, "PARTS LEGEND  -  NAMES, DIMENSIONS, MATERIAL, PURPOSE",
          scale="NOT TO SCALE")

    c.text(
        M,
        30.0,
        "Names match the STEP tree in cq-editor (assembly.step), viewer.html and manifest.txt. "
        "Corner parts add _FL/_FR/_RL/_RR (brackets also _foot/_face; wheels also _L/_R); "
        "standoffs use coordinates.",
        2.6,
    )
    c.set_width(0.4)
    c.line(M, 34.0, PAPER_W - M, 34.0)
    c.set_width(0.35)

    col_swatch, col_id, col_qty, col_name, col_dims, col_purpose, col_verify = (
        14.0, 30.0, 72.0, 92.0, 158.0, 274.0, 386.0,
    )
    hdr_y = 39.0
    for x, label in (
        (col_id, "ID / STEP NAME"),
        (col_qty, "QTY"),
        (col_name, "PART"),
        (col_dims, "DIMENSIONS / MATERIAL"),
        (col_purpose, "PURPOSE"),
        (col_verify, "CHECK"),
    ):
        c.text(x, hdr_y, label, 2.6)
    c.set_width(0.25)
    c.set_stroke(0.3, 0.3, 0.3)
    c.line(M, hdr_y + 3.4, PAPER_W - M, hdr_y + 3.4)
    c.set_stroke(0.0, 0.0, 0.0)
    c.set_width(0.35)

    # Long dims/purpose strings (e.g. the dock bracket's) must wrap inside
    # their column instead of running into the next one -- the VERIFY column
    # sits at a fixed x, and a 100+ character purpose needs ~170 mm at
    # 3 mm type, far more than the 112 mm available. Widths use pdfwrite's
    # 0.52 em/char estimate at the 2.5 mm font size actually drawn.
    import textwrap

    char_w = 2.5 * 0.52
    dims_max = int((col_purpose - col_dims - 3.0) / char_w)
    purpose_max = int((col_verify - col_purpose - 3.0) / char_w)

    def wrap(s: str, width: int) -> list[str]:
        return textwrap.wrap(
            s, width=width, break_long_words=False, break_on_hyphens=False
        ) or [""]

    # Row budget: ~41 part types must leave room for the footnotes above the
    # title block (foot_y + 8.5 < TITLE_Y); tighten before adding rows.
    row_y = 43.0
    row_h = 4.2
    line_h = 2.6
    for pid, name, qty, dims, purpose, color, verify, _process, material in P.PARTS:
        # colour swatch (registry colour used in the STEP model and renders)
        c.set_fill(*color)
        c.fill_rect(col_swatch - 4.0, row_y - 4.0, 9.0, 5.2)
        c.set_fill(0.0, 0.0, 0.0)
        c.set_stroke(0.35, 0.35, 0.35)
        c.rect(col_swatch - 4.0, row_y - 4.0, 9.0, 5.2)
        c.set_stroke(0.0, 0.0, 0.0)

        c.text(col_id, row_y, pid, 3.2)
        c.text(col_qty, row_y, f"×{qty}", 3.2)
        c.text(col_name, row_y, name, 3.2)
        dims_lines = wrap(
            f"{dims}, {material}" if material else dims, dims_max
        )
        purpose_lines = wrap(purpose, purpose_max)
        for i, line in enumerate(dims_lines):
            c.text(col_dims, row_y + i * line_h, line, 2.5)
        for i, line in enumerate(purpose_lines):
            c.text(col_purpose, row_y + i * line_h, line, 2.5)
        if verify:
            c.set_fill(0.75, 0.10, 0.10)
            c.text(col_verify, row_y, "VERIFY", 3.0)
            c.set_fill(0.0, 0.0, 0.0)
        # Taller row when a cell wrapped, so the next row (or the footnote
        # block below) can never be printed on top of the wrapped line.
        row_y += max(row_h, max(len(dims_lines), len(purpose_lines)) * line_h + 1.8)

    foot_y = row_y + 3.0
    c.text(
        M,
        foot_y,
        "VERIFY = dimension not yet measured on a real sample. Colour swatches match the 3D model and PNG legends.",
        2.5,
    )
    c.text(
        M,
        foot_y + 4.5,
        "The 3D assembly and renders live in cad/out/ (assembly.step opens in cq-editor; wheel hands FL=L, FR=R, RL=R, RR=L).",
        2.5,
    )


# --------------------------------------------------------------------------
# Sheet 7 -- scaled overview (1:3): whole robot side + front elevations,
# including the display/mast/arm heights that exceed the 1:1 sheets.
# --------------------------------------------------------------------------
def sheet_overview(c: Canvas) -> None:
    sheet(c, 7, "OVERVIEW  -  SIDE + FRONT (DISPLAY, MAST, ARM)", scale="1:3")
    S = 1.0 / 3.0
    FY = 262.0  # floor line y (page mm)

    def SZ(z: float) -> float:
        return FY - z * S

    # ---- side view (left): page x = 78 + modelX/3, model X -170..+180
    def SX(x: float) -> float:
        return 78.0 + x * S

    def sbox(x: float, z: float, w: float, h: float) -> None:
        c.rect(SX(x), SZ(z + h), w * S, h * S)

    c.set_width(0.5)
    c.line(15.0, FY, 145.0, FY)
    c.text(143.0, FY - 3.0, "floor", 2.0, "end")
    for sx in (-1, 1):
        c.circle(SX(sx * P.WHEELBASE / 2), SZ(P.AXLE_Z), P.WHEEL_R * S)
    sbox(-P.PLATE_L / 2, P.BASE_Z, P.PLATE_L, P.PLATE_T)
    sbox(-P.UPPER_L / 2, P.UPPER_Z, P.UPPER_L, P.UPPER_T)
    pb_x0 = P.POD_BASE_CENTRE_X - P.POD_BASE_L / 2.0
    sbox(pb_x0, P.POD_BASE_BOTTOM_Z, P.POD_BASE_L, P.POD_BASE_H)
    # arm base + turret
    sbox(P.SO101_BASE_X - P.SO101_BASE_L / 2, P.SO101_BASE_BOTTOM_Z, P.SO101_BASE_L, P.SO101_BASE_H)
    sbox(P.ARM_PAN_X - 26.0, P.SO101_BASE_TOP_Z, 57.0, 57.0)
    # pan tower + hub + post + tilt cradle
    lid = P.POD_BASE_TOP_Z
    sbox(P.DISPLAY_MAST_X - P.PAN_FLANGE / 2.0, lid, P.PAN_FLANGE, P.PAN_FLANGE_T)
    sbox(P.DISPLAY_MAST_X - P.PAN_TOWER_D / 2.0, lid, P.PAN_TOWER_D, P.PAN_TOWER_H)
    sbox(P.DISPLAY_MAST_X - P.PAN_HUB_FLANGE_D / 2.0, lid + P.PAN_TOWER_H,
         P.PAN_HUB_FLANGE_D, P.PAN_HUB_TOP_Z + P.MAST_FOOT_T - P.PAN_TOWER_H)
    post = [(P.DISPLAY_MAST_X + x, lid + z) for x, z in P.MAST_POST_XZ]
    for (xa, za), (xb, zb) in zip(post, post[1:] + post[:1]):
        c.line(SX(xa), SZ(za), SX(xb), SZ(zb))
    half = P.SERVO_BODY_HALF_V + P.MAST_CRADLE_WALL
    sbox(P.DISPLAY_TILT_AXIS_X - P.SERVO_BODY_A[1] - P.MAST_CRADLE_WALL, P.DISPLAY_TILT_AXIS_Z - half,
         P.SERVO_BODY_A[1] - P.SERVO_BODY_A[0] + P.MAST_CRADLE_WALL, 2.0 * half)
    # display + camera
    sbox(P.DISPLAY_HOUSING_BACK_X, P.DISPLAY_BOTTOM_Z, P.DISPLAY_HOUSING_DEPTH, P.DISPLAY_HOUSING_H)
    sbox(P.DEPTH_CAM_BODY_X - 5.0, P.DISPLAY_TOP_Z, 32.0, P.RAIL_PLATE[2] + P.DEPTH_CAM_PLATE[1])
    sbox(P.DEPTH_CAM_BODY_X, P.DEPTH_CAM_CENTRE_Z - P.DEPTH_CAM_BODY_H / 2,
         P.DEPTH_CAM_BODY_D, P.DEPTH_CAM_BODY_H)
    # parked arm (solid) + upright ghost (dashed)
    (psx, psz), pelb, pwri, ptip = _parked_points()
    c.set_width(0.9)
    c.line(SX(psx), SZ(psz), SX(pelb[0]), SZ(pelb[1]))
    c.line(SX(pelb[0]), SZ(pelb[1]), SX(pwri[0]), SZ(pwri[1]))
    c.line(SX(pwri[0]), SZ(pwri[1]), SX(ptip[0]), SZ(ptip[1]))
    c.circle(SX(pelb[0]), SZ(pelb[1]), 15.0 * S)
    c.circle(SX(pwri[0]), SZ(pwri[1]), 12.0 * S)
    c.set_dash((3.0, 2.0))
    c.set_width(0.35)
    up_elb = (psx, psz + P.SO101_UPPER_ARM_LEN)
    up_wri = (psx, psz + P.SO101_UPPER_ARM_LEN + P.SO101_LOWER_ARM_LEN)
    c.line(SX(psx), SZ(psz), SX(up_elb[0]), SZ(up_elb[1]))
    c.line(SX(up_elb[0]), SZ(up_elb[1]), SX(up_wri[0]), SZ(up_wri[1]))
    c.line(SX(up_wri[0]), SZ(up_wri[1]), SX(up_wri[0]), SZ(P.SO101_UPRIGHT_TOP_Z))
    c.set_dash(None)
    c.text(SX(ptip[0]) + 7.0, SZ(ptip[1]) + 8.0, "parked arm", 2.0, "end")
    c.text(SX(psx) - 3.0, SZ(P.SO101_UPRIGHT_TOP_Z) + 2.0,
           f"upright Z={P.SO101_UPRIGHT_TOP_Z:.0f}", 2.0, "end")
    c.text(SX(P.DISPLAY_MAST_X) - 14.0, SZ(300.0), "display mast", 2.0, "end")
    c.text(78.0, FY + 11.0, "SIDE (+X front = right)", 2.2, "middle")

    # overall-height dimension between the views
    c.set_width(0.35)
    c.line(168.0, FY, 168.0, SZ(P.SO101_UPRIGHT_TOP_Z))
    c.line(165.0, FY, 171.0, FY)
    c.line(165.0, SZ(P.SO101_UPRIGHT_TOP_Z), 171.0, SZ(P.SO101_UPRIGHT_TOP_Z))
    c.text(164.0, (FY + SZ(P.SO101_UPRIGHT_TOP_Z)) / 2.0,
           f"overall height {P.OUTER_H:.0f}", 2.2, "middle", rotation=-90.0)

    # ---- front view (right): page x = 232 - modelY/3 (left = page left)
    def YF(y: float) -> float:
        return 232.0 - y * S

    def fbox(y: float, z: float, w: float, h: float) -> None:
        c.rect(min(YF(y), YF(y + w)), SZ(z + h), abs(w) * S, h * S)

    c.line(175.0, FY, 290.0, FY)
    c.text(287.0, FY - 3.0, "floor", 2.0)
    for sy in (-1, 1):
        fbox(sy * P.TRACK / 2 - P.WHEEL_WIDTH / 2, 0.0, P.WHEEL_WIDTH, P.WHEEL_DIA)
    fbox(P.PLATE_W / 2, P.BASE_Z, -P.PLATE_W, P.PLATE_T)
    fbox(P.UPPER_W / 2, P.UPPER_Z, -P.UPPER_W, P.UPPER_T)
    fbox(-P.POD_BASE_W / 2, P.POD_BASE_BOTTOM_Z, P.POD_BASE_W, P.POD_BASE_H)
    fbox(P.ARM_DOCK_Y - P.SO101_BASE_W / 2, P.SO101_BASE_BOTTOM_Z, P.SO101_BASE_W, P.SO101_BASE_H)
    fbox(P.ARM_DOCK_Y - 13.0, P.SO101_BASE_TOP_Z, 57.0, 57.0)
    fbox(-P.PAN_FLANGE / 2, P.POD_BASE_TOP_Z, P.PAN_FLANGE, P.PAN_FLANGE_T)
    fbox(-P.PAN_TOWER_D / 2, P.POD_BASE_TOP_Z, P.PAN_TOWER_D, P.PAN_TOWER_H)
    fbox(-P.MAST_POST_HALF_Y, P.POD_BASE_TOP_Z + P.PAN_TOWER_H, 2 * P.MAST_POST_HALF_Y,
         P.DISPLAY_TILT_OFFSET_Z - P.PAN_TOWER_H)
    _ps2, _pelb2, _pwri2, _ptip2 = _parked_points()
    fbox(_parked_front_y(2) - 14.0, _pwri2[1] - 11.0, 28.0, 22.0)
    c.circle(YF(_parked_front_y(1)), SZ(_pelb2[1]), 15.0 * S)
    fbox(-P.DISPLAY_HOUSING_W / 2, P.DISPLAY_BOTTOM_Z, P.DISPLAY_HOUSING_W, P.DISPLAY_HOUSING_H)
    fbox(-P.DEPTH_CAM_MOUNT_W / 2, P.DISPLAY_TOP_Z, P.DEPTH_CAM_MOUNT_W, P.RAIL_PLATE[2])
    fbox(P.DEPTH_CAM_Y - P.DEPTH_CAM_BODY_W / 2, P.DEPTH_CAM_CENTRE_Z - P.DEPTH_CAM_BODY_H / 2,
         P.DEPTH_CAM_BODY_W, P.DEPTH_CAM_BODY_H)
    c.text(232.0, FY + 11.0, "FRONT (robot left = page left)", 2.2, "middle")

    notes(
        c,
        296.0,
        44.0,
        [
            "OVERVIEW ONLY - SCALE 1:3",
            "DO NOT MEASURE FOR FIT;",
            "use sheets 1-6 at 1:1.",
            "",
            "Whole robot incl. parts that",
            "exceed the 1:1 sheets (Z>240):",
            f" display housing Z {P.DISPLAY_BOTTOM_Z:g}..{P.DISPLAY_TOP_Z:g}",
            f" depth camera top {P.DEPTH_CAM_TOP_Z:g}",
            f" arm upright top {P.SO101_UPRIGHT_TOP_Z:.0f}",
            f" pan +/-{P.DISPLAY_PAN_SOFT_DEG:g} soft, tilt {P.DISPLAY_TILT_SOFT_DOWN_DEG:g}..+{P.DISPLAY_TILT_SOFT_UP_DEG:g}",
            "",
            "Arm drawn parked (solid) +",
            "upright ghost (dashed).",
            f"On the pod lid (table mode)",
            f"the shoulder is {P.ARM_DOCK_LID_SHOULDER_Z - P.SO101_SHOULDER_Z:.0f} higher.",
            "",
            f"Arm parks with its base turned {abs(P.SO101_PARK['shoulder_pan']):g} deg.",
            "Docks: display module (pod lid),",
            "arm module (deck OR shared lid dock),",
            "camera rail (HARDWARE 9.11).",
        ],
        2.4,
    )


# --------------------------------------------------------------------------
def sheet_table(c: Canvas) -> None:
    """Drilling template for the table foot, seen from above. The plate is larger
    than the paper, so its edges are given by the centre lines."""
    sheet(c, 8, "TABLE FOOT  -  DRILLING TEMPLATE")
    ox, oy = 160.0, 146.0            # the pod's middle
    a, b, t = P.TABLE_PLATE
    c.set_dash((1.5, 2.0))
    c.set_stroke(*C_ADAPTER)
    c.rounded_rect(ox - P.POD_BASE_L / 2, oy - P.POD_BASE_W / 2, P.POD_BASE_L, P.POD_BASE_W, P.POD_CORNER_R)
    c.text(ox, oy - P.POD_BASE_W / 2 + 12.0, "pod, seen from above; front is right", 2.6, "middle")
    c.set_dash(None)
    c.set_stroke(0.0, 0.0, 0.0)
    mid = ox + P.TABLE_PLATE_AHEAD
    c.centreline(mid, oy - 112.0, mid, oy + 100.0)
    c.centreline(ox - 128.0, oy, ox + 150.0, oy)
    c.text(mid + 2.0, oy + 98.0, "middle of the plate", 2.4)
    for x, y, _ in P.POD_POSTS:
        c.circle(ox + x, oy - y, P.M4_CLEAR_D / 2)
        c.line(ox + x - 5.0, oy - y, ox + x + 5.0, oy - y)
        c.line(ox + x, oy - y - 5.0, ox + x, oy - y + 5.0)
    foot = a / 2 - P.TABLE_FEET_IN
    notes(c, 328.0, 50.0, [
        "TABLE FOOT  x1, not part of the rover",
        f"plywood    {a:g} x {b:g} x {t:g}",
        "",
        "1. check the 100 mm bar",
        "2. draw both centre lines on the plate",
        "3. tape this sheet on them",
        f"4. drill 5 holes {P.M4_CLEAR_D:g}, straight through",
        "5. rubber feet below, each",
        f"   {P.TABLE_FEET_IN:g} from both edges ({foot:g} from",
        "   the centre lines); higher than the",
        "   bolt heads",
        "6. 5x M4x25 with washers from below",
        "   into the pod's posts, snug only",
        "",
        "LIMITS: HARDWARE.md 9.7",
    ])


def build(path: str) -> None:
    c = Canvas(PAPER_W, PAPER_H)
    for fn in (sheet_base, sheet_upper, sheet_side, sheet_front, sheet_stack, sheet_legend, sheet_overview, sheet_table):
        fn(c)
        c.add_page()
    c.save(path)


if __name__ == "__main__":
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "out/template.pdf"
    build(out)
    print("wrote", out)
