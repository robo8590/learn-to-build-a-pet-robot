"""Generate the 1:1 paper template (PDF) for the chassis plates.

Why a paper template: this is the cheapest possible check of a mechanical
design. Print at 100 %, put the real motor, bracket, wheel and lidar on top of
the print, and every wrong dimension shows up before anything is cut.

Sheets
  1  base plate, plan, 1:1    (plus adapter footprints from HARDWARE.md 9.10)
  2  upper plate, plan, 1:1   (riser, speaker baffle, e-stop)
  3  side elevation, 1:1      (X-Z: wheelbase, deck heights, clearance)
  4  front elevation, 1:1     (Y-Z: track, motor gap, wheel clearance)
  5  Z section, 1:1           (between-decks stack: UPS, Pi riser, lidar)
  6  parts legend             (names/dims/purpose mirroring params.PARTS;
                               NOT TO SCALE)

The elevations carry no dimension lines on purpose. They exist so you can hold
a real motor against the outline; the numbers live in the notes panel and in
cad/out/manifest.txt.
"""

from __future__ import annotations

import params as P
import geometry as G
from pdfwrite import Canvas

PAPER_W, PAPER_H = 420.0, 297.0
M = 10.0  # page margin

# Sheet furniture positions, shared by all six sheets.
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
    c.text(TITLE_X + TITLE_W - 2.5, TITLE_Y + 6.5, f"SHEET {number} / 6", 3.2, "end")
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
        lx, ex = tx - w, tx + 1.5
    else:
        lx, ex = tx, tx - 1.5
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
            ox + sx * P.WHEELBASE / 2,
            oy - sy * (P.TRACK / 2 + 20),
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

    # Robot UPS hanging under the upper deck at (30,0), projected down.
    # (The Pi/bucks no longer projected here: they ride in the display
    # case on the stand -- see sheet 2.)
    pcx, pcy = 30.0, 0.0
    footprint(pcx, pcy, 93.0, 60.0, C_UPS)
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
            "bucks/Pi now ride in the display case",
            "  on the stand (sheet 2)",
        ],
    )


# --------------------------------------------------------------------------
# Sheet 2 -- upper plate plan
# --------------------------------------------------------------------------
def sheet_upper(c: Canvas) -> None:
    p = G.upper_plate()
    ox, oy = 160.0, 146.0
    sheet(c, 2, "UPPER PLATE  -  LIDAR, TRACK DOCK")

    c.set_width(0.7)
    c.rounded_rect(ox - p.length / 2, oy - p.width / 2, p.length, p.width, p.corner_r)
    c.set_width(0.35)

    # component footprints, so real boards can be laid on the print
    c.set_dash((1.5, 2.0))
    pcx, pcy = 30.0, 0.0  # robot UPS centre (hangs under this deck)

    # UPS that hangs beneath the upper deck (robot UPS, stays on robot)
    c.set_stroke(*C_UPS)
    c.rect(ox + pcx - 46.5, oy - pcy - 30.0, 93.0, 60.0)
    c.text(ox + pcx, oy - pcy + 23.5, "ups_module 93x60x28 (hangs under this deck)", 2.3, "middle")

    # speaker baffle on the stand top, front-left of the case
    spx, spy = P.LAYOUT_SPEAKER_POS
    c.set_stroke(*C_ADAPTER)
    c.circle(ox + spx, oy - spy, P.LAYOUT_SPEAKER_D / 2.0)
    c.text(ox + spx, oy - spy - 1.2, f"speaker_baffle \u00d8{P.LAYOUT_SPEAKER_D:g}", 2.2, "middle")
    c.text(ox + spx, oy - spy + 3.6, "3 W 8 ohm driver", 2.0, "middle")

    # companion stand plate outline (DXF sheet_3) -- the case, baffle
    # and runners all bolt to it; it slides on the deck rails below
    c.set_stroke(*C_UPS)
    c.set_dash((3.0, 2.0))
    c.rect(ox - 40.0, oy - P.STAND_PLATE_W / 2.0, P.STAND_PLATE_L, P.STAND_PLATE_W)
    c.set_dash(None)
    c.text(ox + P.STAND_PLATE_CENTRE_X, oy - P.STAND_PLATE_W / 2.0 - 4.0,
           "stand_plate 195x210 (sheet_3 DXF)", 2.2, "middle")
    c.set_stroke(0.0, 0.0, 0.0)

    # track rails on the deck at Y=+/-80 (groove centreline) + the
    # display case plan footprint at the front (case stands vertical,
    # sheets 3/5); the pan-tilt turret sits on the case top
    c.set_stroke(*C_ADAPTER)
    for _sy in (1, -1):
        _by = _sy * P.TRACK_RAIL_Y
        c.rect(ox + P.TRACK_RAIL_X0, oy - _by - 9.0,
               P.TRACK_RAIL_X1 - P.TRACK_RAIL_X0, 18.0)
        c.text(ox + 40.0, oy - _by - 13.0, "head_rail (groove)", 2.0, "middle")
    c.rect(ox + P.CASE_BACK_X, oy - P.CASE_W / 2.0,
           P.CASE_FRONT_X - P.CASE_BACK_X, P.CASE_W)
    c.text(ox + (P.CASE_BACK_X + P.CASE_FRONT_X) / 2.0, oy - 24.0,
           "display_case (vertical, sheets 3/5)", 2.0, "middle")
    _ptx = P.PANTILT_PAN_AXIS_X
    c.rect(ox + _ptx - P.PANTILT_FLANGE_L / 2.0, oy - P.PANTILT_FLANGE_W / 2.0,
           P.PANTILT_FLANGE_L, P.PANTILT_FLANGE_W)
    c.text(ox + _ptx, oy - 1.2, "pantilt turret on case top", 2.0, "middle")

    c.set_stroke(0.0, 0.0, 0.0)
    c.set_dash(None)

    # mast labels
    c.set_stroke(0.0, 0.0, 0.0)
    c.text(ox + P.LIDAR_MAST_POS[0], oy + 30, "lidar mast", 2.4, "middle")
    c.text(ox + P.PANTILT_PAN_AXIS_X, oy - 34, "pan-tilt turret (on case)", 2.4, "middle")

    # e-stop panel hole, rear-left: leader from the Ø22 cut hole
    esx, esy = P.ESTOP_POS
    leader(
        c,
        ox + esx + 7.8,
        oy - esy - 7.8,
        ox + esx + 16.0,
        oy - esy - 15.0,
        f"estop_switch Ø{P.ESTOP_HOLE_D:g} (NC motor bus)",
        2.3,
    )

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
            "   2  hole 24    deck cable pass",
            "   1  hole 22    e-stop (rear-left)",
            "   4  hole 3.4   lidar mast",
            f"  {sum(1 for h in p.holes if h.note == 'grid'):2d}  hole 3.4   bolt-down grid",
            "",
            "The lidar mast pattern is 4 holes on",
            f"a {P.MAST_HOLE_PITCH:g} mm square at the rear.",
            "Everything else on this deck is the",
            "track dock: two rails at Y=+/-80 bolt",
            "to grid holes; the stand slides in",
            "from above/rear and locks with two",
            "thumb screws at (60,0) and (-20,0).",
            "",
            "The Pi, display and pan-tilt no longer",
            "live on this plate -- they are inside",
            "the display case on the stand (9.6.1).",
            "Put the real UPS module on this sheet:",
            "it hangs beneath, clear of the standoffs.",
            "Lay a rail on the Y=+/-80 grid holes",
            "before cutting anything.",
            "",
            "FOOTPRINTS (dashed)",
            "green: speaker_baffle Ø58 on stand",
            "  driver hole printed, VERIFY",
            "green: head_rail x2 at Y=+/-80",
            "  bolted to grid; stand slides in",
            "blue: stand_plate 195x210 (DXF sheet_3)",
            "  case + baffle + runners ride it",
            "green: display_case footprint (vertical)",
            "  Pi/UPS/bucks inside it, turret on top",
            "blue: ups_module 93x60x28 (under deck)",
            "red: estop_switch Ø22",
        ],
    )


# --------------------------------------------------------------------------
# Elevations
# --------------------------------------------------------------------------
FLOOR_Y = 252.0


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

    # lidar on its mast
    box(X(P.LIDAR_MAST_POS[0]) - 4, P.UPPER_TOP_Z, 8, P.MAST_LEN)
    box(X(P.LIDAR_MAST_POS[0]) - 30, P.LIDAR_Z, 60, 30)

    # companion head profile: track rail + stand plate on the deck,
    # display case rising from the stand. The case, turret and camera
    # continue above the page (robot is 364 mm tall; this A3 sheet
    # shows 1:1 only to Z=240) -- break line, heights in the notes.
    box(X(P.TRACK_RAIL_X0), P.UPPER_TOP_Z, 175.0, 10.0)          # rail+cheeks (top Z=142)
    box(X(-40.0), P.STAND_PLATE_Z, P.STAND_PLATE_L, P.STAND_PLATE_T)  # stand plate
    box(X(P.CASE_BACK_X), P.CASE_BOTTOM_Z, P.CASE_FRONT_X - P.CASE_BACK_X, 85.0)
    c.line(X(P.CASE_BACK_X) - 4, Z(240.0), X(P.CASE_BACK_X) + 16, Z(232.0))
    c.line(X(P.CASE_FRONT_X) - 16, Z(240.0), X(P.CASE_FRONT_X) + 4, Z(232.0))
    c.text(X(P.CASE_BACK_X) + 31, Z(246.0), "case + turret + camera above (top Z=364)", 2.4, "middle")
    c.centreline(
        X(P.PANTILT_TILT_AXIS_X), Z(238.0),
        X(P.PANTILT_TILT_AXIS_X), Z(200.0),
    )
    c.centreline(
        X(P.LIDAR_MAST_POS[0]), Z(P.LIDAR_Z + 30), X(P.LIDAR_MAST_POS[0]), Z(P.LIDAR_Z - 40)
    )
    c.centreline(X(-P.OUTER_L / 2), Z(P.AXLE_Z), X(P.OUTER_L / 2), Z(P.AXLE_Z))

    # leader labels, each anchored to the solid it names
    leader(
        c,
        X(P.LIDAR_MAST_POS[0]) + 30,
        Z(P.LIDAR_Z + 15),
        X(P.LIDAR_MAST_POS[0]) + 40,
        Z(P.LIDAR_Z + 18),
        f"lidar_c1 Ø50, scan plane Z={P.LIDAR_Z:g}",
        2.6,
    )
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
        X(P.CASE_FRONT_X),
        Z(238.0),
        X(P.CASE_FRONT_X) + 34,
        Z(238.0) - 14,
        f"display_case {P.CASE_W:g}x{P.CASE_H:g} on stand, top Z={P.CASE_TOP_Z:g}",
        2.6,
    )
    leader(
        c,
        X(P.TRACK_RAIL_X1),
        Z(P.UPPER_TOP_Z + 5),
        X(P.TRACK_RAIL_X1) + 30,
        Z(P.UPPER_TOP_Z) - 16,
        "head_rail groove (stand slides in, sheets 2/5)",
        2.6,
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
        Z(P.UPPER_TOP_Z) - 10,
        f"upper_plate {P.UPPER_L:g}×{P.UPPER_W:g}×{P.UPPER_T:g} (Z {P.UPPER_Z:g}-{P.UPPER_TOP_Z:g})",
        2.6,
    )

    notes(
        c,
        130.0,
        44.0,
        [
            "MEASURE THESE ON THE REAL PARTS",
            "",
            f"deck underside above floor    {P.BASE_Z:g}",
            f"axle height                   {P.AXLE_Z:g}",
            f"bracket face bottom           {P.BASE_Z - P.BRACKET_FACE_H:g}   <- lowest point",
            f"motor bottom above floor      {P.AXLE_Z - P.MOTOR_DIA / 2:g}",
            f"upper deck top                {P.UPPER_TOP_Z:g}",
            f"lidar scan plane              {P.LIDAR_Z:g}",
            f"stand plate top               {P.STAND_PLATE_TOP_Z:g}",
            f"display case                  {P.CASE_BOTTOM_Z:g}..{P.CASE_TOP_Z:g}",
            f"camera tilt axis (case top)   {P.PANTILT_TILT_AXIS_Z:g}",
            f"camera swept top              {P.pantilt_swept_top_z():.0f}  (above this sheet)",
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
    ups_cx = 30.0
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

    # lidar on its mast; scan plane at Z=200
    lx = P.LIDAR_MAST_POS[0]
    c.set_stroke(0.0, 0.0, 0.0)
    mrect(lx - 5.0, P.UPPER_TOP_Z, 10.0, P.MAST_LEN)
    mrect(lx - 30.0, P.LIDAR_Z - 8.0, 60.0, 8.0)
    mrect(lx - 25.0, P.LIDAR_Z, 50.0, 30.0)
    c.set_dash((6.0, 2.0))
    c.set_stroke(0.6, 0.2, 0.2)
    c.line(X(-P.PLATE_L / 2.0), Z(P.LIDAR_Z), X(P.PLATE_L / 2.0), Z(P.LIDAR_Z))
    c.set_dash(None)
    c.set_stroke(0.0, 0.0, 0.0)
    c.text(X(P.PLATE_L / 2.0) - 4.0, Z(P.LIDAR_Z) - 4.0, f"scan plane Z={P.LIDAR_Z:g}", 2.4, "end")

    # Display case interior on the centreline: panel in the bezel at
    # the front, Pi riser/board vertical behind it (NVMe in the cavity),
    # head UPS below the Pi. The case continues above Z=240 (break);
    # the pan-tilt turret sits on its top at Z=285 (notes carry heights).
    c.set_stroke(*C_ADAPTER)
    mrect(P.CASE_BACK_X, P.CASE_BOTTOM_Z, P.CASE_FRONT_X - P.CASE_BACK_X, 87.0)
    c.set_stroke(*C_PROJ)
    mrect(P.DISPLAY_BACK_X, P.DISPLAY_BOTTOM_Z, P.DISPLAY_T + 0.5, P.DISPLAY_PANEL_H)
    c.set_stroke(*C_ADAPTER)
    mrect(P.PI5_BOARD_BACK_X, P.CASE_PI_CENTRE_Z - P.PI5_RISER_W / 2.0,
          12.0, 24.0)
    mrect(P.PI5_BOARD_BACK_X - 1.6, P.CASE_PI_CENTRE_Z - 28.0, 1.6, 24.0)
    c.set_stroke(*C_UPS)
    mrect(P.DISPLAY_BACK_X - 32.0, P.CASE_UPS_CENTRE_Z - 30.0, 28.0, 60.0)
    c.set_stroke(0.0, 0.0, 0.0)
    c.text(X(P.CASE_BACK_X + 31), Z(238.0) - 4.0, "display_case (break above Z=240)", 2.0, "middle")
    c.text(X(P.DISPLAY_BACK_X - 16), Z(P.CASE_PI_CENTRE_Z), "pi5 vertical", 1.9, "middle")

    # stand plate + track rail profile on the deck (centreline section:
    # rails stand at Y=+/-80, behind the plane, shown projected)
    c.set_stroke(*C_UPS)
    mrect(-40.0, P.STAND_PLATE_Z, P.STAND_PLATE_L, P.STAND_PLATE_T)
    c.set_stroke(0.0, 0.0, 0.0)
    c.text(X(P.STAND_PLATE_CENTRE_X), Z(P.STAND_PLATE_Z) - 4.0, "stand_plate", 2.0, "middle")

    # leader labels for every block in the stack
    leader(c, X(lx) + 25.0, Z(P.LIDAR_Z + 15.0), X(lx) + 35.0, Z(P.LIDAR_Z + 18.0),
           f"lidar_c1 Ø50, scan plane Z={P.LIDAR_Z:g}", 2.6)
    leader(c, X(lx) + 5.0, Z(P.LIDAR_Z - 30.0), X(lx) + 20.0, Z(P.LIDAR_Z - 28.0),
           f"lidar_mast Ø10 × {P.MAST_LEN:g} (Z {P.UPPER_TOP_Z:g}-{P.LIDAR_Z:g})", 2.6)
    leader(c, X(P.PI5_BOARD_BACK_X), Z(P.CASE_PI_CENTRE_Z),
           300.0, Z(P.CASE_PI_CENTRE_Z) + 18.0,
           f"pi5_board vertical in case (centre Z={P.CASE_PI_CENTRE_Z:g})", 2.4, "end")
    leader(c, X(P.DISPLAY_BACK_X - 32.0), Z(P.CASE_UPS_CENTRE_Z),
           300.0, Z(P.CASE_UPS_CENTRE_Z) + 14.0,
           f"head_ups in case (centre Z={P.CASE_UPS_CENTRE_Z:g})", 2.4, "end")
    leader(c, X(110.0), Z(P.UPPER_Z), 252.0, Z(P.UPPER_Z) + 34.0,
           f"upper_plate {P.UPPER_L:g}×{P.UPPER_W:g}×{P.UPPER_T:g} (Z {P.UPPER_Z:g}-{P.UPPER_TOP_Z:g})", 2.6)
    leader(c, 100.0, Z(P.BASE_Z), 110.0, Z(P.BASE_Z) + 20.0,
           f"base_plate {P.PLATE_L:g}×{P.PLATE_W:g}×{P.PLATE_T:g} (Z {P.BASE_Z:g}-{P.BASE_TOP_Z:g})", 2.6)
    leader(c, X(140.0) - 2.5, Z(P.BASE_TOP_Z + P.DECK_GAP * 0.75), 300.0,
           Z(80.0),
           f"standoff M3×{P.DECK_GAP:g} (Z {P.BASE_TOP_Z:g}-{P.UPPER_Z:g})", 2.4, "end")
    leader(c, X(P.CASE_FRONT_X), Z(238.0), 330.0,
           Z(238.0) - 16.0,
           f"camera turret on case top Z={P.CASE_TOP_Z:g} (axis Z={P.PANTILT_TILT_AXIS_Z:g}, "
           f"swept top {P.pantilt_swept_top_z():.0f})", 2.4, "end")
    leader(c, X(P.DISPLAY_FRONT_X), Z(P.DISPLAY_CENTRE_Z), 330.0,
           Z(P.DISPLAY_CENTRE_Z) + 36.0,
           f"display_lcd panel in case (centre Z={P.DISPLAY_CENTRE_Z:g})",
           2.4, "end")

    notes(
        c,
        332.0,
        44.0,
        [
            "HEIGHTS ABOVE FLOOR (Z)",
            "",
            f"base plate underside      {P.BASE_Z:g}",
            f"base plate top            {P.BASE_TOP_Z:g}",
            f"UPS module                {ups_z:g} - {ups_z + ub_h:g}",
            f"upper plate               {P.UPPER_Z:g} - {P.UPPER_TOP_Z:g}",
            f"stand plate (docked)      {P.STAND_PLATE_Z:g} - {P.STAND_PLATE_TOP_Z:g}",
            f"display case                {P.CASE_BOTTOM_Z:g} - {P.CASE_TOP_Z:g}",
            f"Pi centre (in case)         {P.CASE_PI_CENTRE_Z:g}",
            f"head UPS centre (in case)   {P.CASE_UPS_CENTRE_Z:g}",
            f"lidar scan plane          {P.LIDAR_Z:g}",
            f"lidar drum top            {P.LIDAR_Z + 30.0:g}",
            f"camera tilt axis          {P.PANTILT_TILT_AXIS_Z:g}",
            f"camera swept top (max)    {P.pantilt_swept_top_z():.0f}  (above this sheet)",
            "",
            "BETWEEN-DECKS GAP",
            f"{P.DECK_GAP:g} mm clear between the two",
            f"plates ({P.BASE_TOP_Z:g} to {P.UPPER_Z:g}).",
            "",
            "UPS hangs 4 mm below the",
            "upper deck and is 28 tall:",
            "reach it from the side to",
            "swap cells.",
            "",
            "ESP32 carrier and drivers",
            "bolt to the base plate grid",
            "and stay below Z 110.",
            "",
            "Pi stands vertical behind the",
            "panel on its riser; NVMe + PCIe",
            "adapter live in the riser cavity",
            "toward the panel. Cooler + HAT",
            "fill the rest of the case depth",
            f"(stack need {P.CASE_STACK_NEED:g} mm, VERIFY).",
            "",
            "See sheet 1 for base plate",
            "adapter footprints and",
            "sheet 2 for the upper deck.",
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

    # Row budget: 39 part types must leave room for the footnotes on the
    # A3 sheet (foot_y + 8.5 < PAPER_H); tighten before adding rows.
    row_y = 43.0
    row_h = 5.0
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
        row_y += max(row_h, max(len(dims_lines), len(purpose_lines)) * line_h + 3.0)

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
def build(path: str) -> None:
    c = Canvas(PAPER_W, PAPER_H)
    for fn in (sheet_base, sheet_upper, sheet_side, sheet_front, sheet_stack, sheet_legend):
        fn(c)
        c.add_page()
    c.save(path)


if __name__ == "__main__":
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "out/template.pdf"
    build(out)
    print("wrote", out)
