"""Generate the 1:1 paper template (PDF) for the chassis plates.

Why a paper template: this is the cheapest possible check of a mechanical
design. Print at 100 %, put the real motor, bracket, wheel and lidar on top of
the print, and every wrong dimension shows up before anything is cut.

Sheets
  1  base plate, plan, 1:1
  2  upper plate, plan, 1:1
  3  side elevation, 1:1   (X-Z: wheelbase, deck heights, ground clearance)
  4  front elevation, 1:1  (Y-Z: track, motor gap, wheel clearance)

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

# Sheet furniture positions, shared by all four sheets.
TITLE_W, TITLE_H = 130.0, 22.0
TITLE_X, TITLE_Y = PAPER_W - M - TITLE_W, PAPER_H - M - TITLE_H
CAL_W, CAL_H = 100.0, 18.0
CAL_X, CAL_Y = M, PAPER_H - M - CAL_H


def sheet(c: Canvas, number: int, title: str, compact: bool = False) -> None:
    if compact:
        # Elevations need every millimetre of height, so the header is one line.
        c.text(M, M + 3.0, f"SPARKY chassis  ·  {title}  ·  mm  ·  scale 1:1  ·  print at 100%", 3.0)
    else:
        c.text(M, M + 4.0, "SPARKY  chassis", 3.0)
        c.text(M, M + 10.5, title, 5.4)
        c.text(M, M + 16.0, "DIMENSIONS IN MILLIMETRES   SCALE 1:1   PRINT AT 100 %, NEVER 'FIT TO PAGE'", 2.5)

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
    c.text(TITLE_X + TITLE_W - 2.5, TITLE_Y + 6.5, f"SHEET {number} / 4", 3.2, "end")
    c.text(TITLE_X + 2.5, TITLE_Y + 12.5, title, 3.0)
    c.text(TITLE_X + 2.5, TITLE_Y + 18.0, "REV A  ·  units mm  ·  scale 1:1  ·  for fit check, not yet for manufacture", 2.3)
    c.set_width(0.35)


def notes(c: Canvas, x: float, y: float, lines: list[str], size: float = 2.6) -> None:
    c.set_width(0.5)
    c.line(x, y - 4.0, x + 78.0, y - 4.0)
    c.set_width(0.35)
    for i, line in enumerate(lines):
        c.text(x, y + i * 4.2, line, size)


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
    # page top = robot right, page bottom = robot left, page right = front.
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

    # Pi 5 footprint for reference: it lives on the upper deck
    c.set_dash((1.5, 2.0))
    c.set_stroke(0.65, 0.2, 0.2)
    c.rect(ox - 42.5, oy - 28, 85.0, 56.0)
    c.set_dash(None)
    c.set_stroke(0.0, 0.0, 0.0)
    c.text(ox, oy + 34, "Pi 5 footprint (goes on the upper deck)", 2.3, "middle")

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
            "   2  hole 3.4       dock bracket (front edge)",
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
        ],
    )


# --------------------------------------------------------------------------
# Sheet 2 -- upper plate plan
# --------------------------------------------------------------------------
def sheet_upper(c: Canvas) -> None:
    p = G.upper_plate()
    ox, oy = 160.0, 146.0
    sheet(c, 2, "UPPER PLATE  -  PI 5, UPS, LIDAR MAST")

    c.set_width(0.7)
    c.rounded_rect(ox - p.length / 2, oy - p.width / 2, p.length, p.width, p.corner_r)
    c.set_width(0.35)

    # component footprints, so real boards can be laid on the print
    c.set_dash((1.5, 2.0))
    c.set_stroke(0.65, 0.2, 0.2)
    pcx, pcy = P.PI5_POS
    c.rect(ox + pcx - 42.5, oy - pcy - 28, 85.0, 56.0)
    c.text(ox + pcx, oy - pcy - 24, "Pi 5  85 x 56", 2.4, "middle")
    c.set_stroke(0.15, 0.35, 0.65)
    c.rect(ox + pcx - 46.5, oy - pcy - 30.0, 93.0, 60.0)
    c.text(ox + pcx, oy - pcy + 33.5, "UPS module 3S  93 x 60, stacks under the Pi (provisional)", 2.4, "middle")
    c.text(ox + P.LIDAR_MAST_POS[0], oy + 30, "lidar mast", 2.4, "middle")
    c.text(ox + P.CAMERA_MAST_POS[0], oy + 30, "camera mast", 2.4, "middle")
    c.set_stroke(0.0, 0.0, 0.0)
    c.set_dash(None)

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
            "   4  hole 3.4   Pi riser (printed adapter)",
            "   1  hole 22    e-stop (rear-left)",
            "   4  hole 3.4   lidar mast",
            "   4  hole 3.4   camera mast",
            f"  {sum(1 for h in p.holes if h.note == 'grid'):2d}  hole 3.4   bolt-down grid",
            "",
            "Both mast patterns are 4 holes on",
            f"a {P.MAST_HOLE_PITCH:g} mm square: lidar at the",
            "rear, camera at the front.",
            "",
            f"The Pi sits on a printed riser {P.PI5_RISER_H:g} mm",
            "tall (NVMe + PCIe adapter under the board);",
            "its M2.5 holes are in the riser, not here.",
            "",
            "Put the real Pi 5 and UPS on this",
            "sheet: they must clear the deck",
            "standoffs at the four corners",
            "before you cut anything.",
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
    c.centreline(
        X(P.LIDAR_MAST_POS[0]), Z(P.LIDAR_Z + 30), X(P.LIDAR_MAST_POS[0]), Z(P.LIDAR_Z - 40)
    )
    c.centreline(X(-P.OUTER_L / 2), Z(P.AXLE_Z), X(P.OUTER_L / 2), Z(P.AXLE_Z))

    # short leaders
    c.text(X(P.LIDAR_MAST_POS[0]) + 36, Z(P.LIDAR_Z + 15), "lidar, scan plane at 200", 2.6)
    c.text(X(P.WHEELBASE / 2) + 46, Z(P.AXLE_Z + P.WHEEL_R) - 2, "wheel Ø80", 2.6)
    c.text(X(-P.PLATE_L / 2) - 3, Z(P.BASE_Z) - 2, "base plate", 2.6, "end")
    c.text(X(P.UPPER_L / 2) + 3, Z(P.UPPER_TOP_Z) + 2, "upper deck", 2.6)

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

    c.text(38.0, Z(P.WHEEL_DIA) + 18.0, "wheel", 2.6, "end")
    c.text(38.0, Z(P.AXLE_Z) - 2.0, "coupling", 2.6, "end")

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
def build(path: str) -> None:
    c = Canvas(PAPER_W, PAPER_H)
    for fn in (sheet_base, sheet_upper, sheet_side, sheet_front):
        fn(c)
        c.add_page()
    c.save(path)


if __name__ == "__main__":
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "out/template.pdf"
    build(out)
    print("wrote", out)
