"""Pure-Python description of the chassis plates.

This module has no CAD dependency. It only says *where the holes are*, in
millimetres, so that the 1:1 paper template, the DXF and the STEP file are all
generated from one identical list of features. If a hole moves, it moves
everywhere.

Coordinate system: origin at the centre of the plate. X is forward, Y is left.
The plates are drawn as if you were looking down on them from above.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import rover.params as P


@dataclass(frozen=True)
class Hole:
    x: float
    y: float
    d: float
    note: str = ""

    def __str__(self) -> str:
        return f"Ø{self.d:g}  ({self.x:g}, {self.y:g})  {self.note}".rstrip()


@dataclass(frozen=True)
class Slot:
    """Stadium-shaped cut-out. `length` is tip to tip, so it is always >= width."""

    x: float
    y: float
    length: float
    width: float
    angle: float = 0.0  # degrees, 0 = along X
    note: str = ""

    def __str__(self) -> str:
        return (
            f"{self.length:g}×{self.width:g} slot at ({self.x:g}, {self.y:g})"
            f" @{self.angle:g}°  {self.note}"
        ).rstrip()


@dataclass
class Plate:
    name: str
    length: float  # X
    width: float  # Y
    thickness: float
    corner_r: float
    material: str
    holes: list = field(default_factory=list)
    slots: list = field(default_factory=list)

    def feature_count(self) -> int:
        return len(self.holes) + len(self.slots)


# --------------------------------------------------------------------------
# Shared feature groups
# --------------------------------------------------------------------------
def _standoffs() -> list[Hole]:
    """M3 clearance holes for the deck standoffs, in the four corners."""
    return [
        Hole(x, y, P.STANDOFF_HOLE_D, "standoff")
        for x, y in P.STANDOFF_POS
    ]


def _cable_pass() -> list[Hole]:
    """Deck-to-deck wire passes, deliberately off the grid and off the centreline."""
    return [
        Hole(x, y, P.CABLE_HOLE_D, "cable pass")
        for x, y in P.CABLE_HOLE_POS
    ]


def _grid(plate: Plate, x_vals, y_vals, skip_near: float = 18.0) -> None:
    """Bolt-down grid, minus anything that would land inside another feature."""
    blocked = [(h.x, h.y, h.d) for h in plate.holes]
    blocked += [(s.x, s.y, max(s.length, s.width)) for s in plate.slots]
    for x in x_vals:
        for y in y_vals:
            clash = any(
                (x - bx) ** 2 + (y - by) ** 2 < (skip_near + bd / 2) ** 2
                for bx, by, bd in blocked
            )
            if not clash:
                plate.holes.append(Hole(x, y, P.GRID_HOLE_D, "grid"))


# --------------------------------------------------------------------------
# Base plate: motors, battery, lower electronics
# --------------------------------------------------------------------------
def base_plate() -> Plate:
    p = Plate(
        name="base",
        length=P.PLATE_L,
        width=P.PLATE_W,
        thickness=P.PLATE_T,
        corner_r=P.CORNER_R,
        material=P.PLATE_MATERIAL,
    )

    # Four 37 mm L-brackets. The foot is bolted to the underside, so the motor
    # hangs below the plate. Slots along X, not holes: they let the axles be
    # squared up after assembly.
    for sx in (-1, 1):
        for sy in (-1, 1):
            fx = sx * P.WHEELBASE / 2.0
            fy = sy * P.BRACKET_FOOT_CY
            for dx in (-P.BRACKET_FOOT_HOLE_DX / 2.0, P.BRACKET_FOOT_HOLE_DX / 2.0):
                for dy in (-P.BRACKET_FOOT_HOLE_DY / 2.0, P.BRACKET_FOOT_HOLE_DY / 2.0):
                    p.slots.append(
                        Slot(
                            fx + dx,
                            fy + dy,
                            P.MOTOR_SLOT_L,
                            P.BRACKET_FOOT_HOLE_D,
                            0.0,
                            "motor bracket",
                        )
                    )

    # Motor cable + encoder pigtail exits at the inboard (encoder) end of the
    # motor and pops through the deck: at the front just inboard of it, at the rear
    # further out, beside the stop button's body.
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.slots.append(
                Slot(
                    sx * (P.WHEELBASE / 2.0) + sx * 0.0,
                    sy * P.MOTOR_WIRE_SLOT_Y[sx],
                    P.MOTOR_WIRE_SLOT[0],
                    P.MOTOR_WIRE_SLOT[1],
                    0.0,
                    "motor cable",
                )
            )

    p.holes.extend(_standoffs())
    p.holes.extend(_cable_pass())

    # The printed holders of rover/parts.py, all from below.
    for x, y, what in P.ROVER_HOLES:
        p.holes.append(Hole(x, y, P.M3_CLEAR_D, what))

    _grid(p, P.GRID_X, P.GRID_Y, skip_near=7.0)
    return p


# --------------------------------------------------------------------------
# Upper plate: pod (rear), SO-ARM101 (front left)
# --------------------------------------------------------------------------
def upper_plate() -> Plate:
    p = Plate(
        name="upper",
        length=P.UPPER_L,
        width=P.UPPER_W,
        thickness=P.UPPER_T,
        corner_r=P.CORNER_R,
        material=P.UPPER_MATERIAL,
    )

    for x, y in P.STANDOFF_POS:
        p.holes.append(Hole(x, y, P.STANDOFF_HOLE_D, "standoff"))

    for x, y in P.UPPER_CABLE_HOLE_POS:
        p.holes.append(Hole(x, y, P.CABLE_HOLE_D, "cable pass"))

    # The pod: four M4 bolts from below, and an opening under the one in its floor.
    for x, y in P.POD_BASE_BOLTS:
        p.holes.append(Hole(x, y, P.M4_CLEAR_D, "pod"))
    x0, x1, y0, y1 = P.POD_FLOOR_OPENING
    p.slots.append(Slot(P.POD_BASE_CENTRE_X + (x0 + x1) / 2.0, (y0 + y1) / 2.0, y1 - y0 + 16.0, x1 - x0 + 6.0, 90.0, "pod cables"))
    x, y, long, wide = P.CHARGE_LEAD_SLOT             # the pod's charging lead comes up here, behind the pod, under pod_charge_cap
    p.slots.append(Slot(x, y, long, wide, 0.0, "pod charging lead"))

    # The arm: four M4 screws from above into arm_nut_frame, which hangs on two
    # countersunk M3 (countersink by hand, from above).
    for x, y in P.ARM_DOCK_BOLTS:
        p.holes.append(Hole(x, y, P.M4_CLEAR_D, "arm"))
    for x, y in P.ARM_FRAME_SCREWS:
        p.holes.append(Hole(x, P.ARM_DOCK_Y + y, P.M3_CLEAR_D, "arm nut frame, countersink above"))

    _grid(p, P.UPPER_GRID_X, P.UPPER_GRID_Y)
    return p


def plates() -> list[Plate]:
    return [base_plate(), upper_plate()]


# --------------------------------------------------------------------------
# Self-check
# --------------------------------------------------------------------------
EDGE = 3.0          # least metal between a cut-out and the plate's edge, and between two cut-outs
SEAT = 0.05         # a hole may be so far from the part it belongs to: only rounding


def edge_room(p: Plate, f: Hole | Slot) -> float:
    """Metal between a cut-out and the plate's outline, round corners included."""
    ends, r = ends_of(f)
    out = []
    for x, y in ends:
        qx, qy = abs(x) - (p.length / 2.0 - p.corner_r), abs(y) - (p.width / 2.0 - p.corner_r)
        out.append(p.corner_r - math.hypot(max(qx, 0.0), max(qy, 0.0)) - min(max(qx, qy), 0.0) - r)
    return min(out)


def ends_of(f: Hole | Slot) -> tuple[list[tuple[float, float]], float]:
    """A cut-out as a line between two points, and its radius."""
    if isinstance(f, Hole):
        return [(f.x, f.y)], f.d / 2.0
    half, a = max(f.length - f.width, 0.0) / 2.0, math.radians(f.angle)
    return [(f.x + s * half * math.cos(a), f.y + s * half * math.sin(a)) for s in (-1, 1)], f.width / 2.0


def metal_between(f: Hole | Slot, g: Hole | Slot) -> float:
    def near(q, line) -> float:
        (x0, y0), (x1, y1) = line[0], line[-1]
        dx, dy = x1 - x0, y1 - y0
        k = max(0.0, min(1.0, ((q[0] - x0) * dx + (q[1] - y0) * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
        return math.dist(q, (x0 + k * dx, y0 + k * dy))
    (a, r), (b, s) = ends_of(f), ends_of(g)                   # slots do not cross, so one end is always nearest
    return min([near(q, b) for q in a] + [near(q, a) for q in b]) - r - s


def bracket_holes() -> list[tuple[float, float]]:
    """The four holes in the foot of each L-bracket, from the bracket's own
    drawing and the place of its upright face. Not from the plate's slots."""
    foot = P.TRACK / 2.0 - P.WHEEL_WIDTH / 2.0 - P.COUPLING_LEN - P.BRACKET_T - P.BRACKET_FOOT_L / 2.0
    return [(sx * P.WHEELBASE / 2.0 + dx * P.BRACKET_FOOT_HOLE_DX / 2.0, sy * (foot + dy * P.BRACKET_FOOT_HOLE_DY / 2.0))
            for sx in (-1, 1) for sy in (-1, 1) for dx in (-1, 1) for dy in (-1, 1)]


def seats() -> list[tuple[str, str, str, list[tuple[float, float]], float]]:
    """(plate, note of its holes, part, where that part needs them, least width).
    The least width is the screw and 0.2 to 0.4 more; `widest()` gives the other limit."""
    arm = [(x, P.ARM_DOCK_Y + y) for x, y in P.ARM_FRAME_SCREWS]
    out = [("base", "motor bracket", "the L-brackets", bracket_holes(), 3.4), ("base", "standoff", "the deck standoffs", P.STANDOFF_POS, 3.2),
           ("upper", "standoff", "the deck standoffs", P.STANDOFF_POS, 3.2), ("upper", "pod", "the pod's bolts", P.POD_BASE_BOLTS, 4.3),
           ("upper", "arm", "the arm's bolts", P.ARM_DOCK_BOLTS, 4.3), ("upper", "arm nut frame, countersink above", "arm_nut_frame", arm, 3.2)]
    for what in dict.fromkeys(h[2] for h in P.ROVER_HOLES):
        out.append(("base", what, "rover/parts.py", [h[:2] for h in P.ROVER_HOLES if h[2] == what], 3.2))
    return out


def widest(least_width: float) -> float:
    """A wider hole leaves the screw's head less than 0.5 of metal all round (heads: M3 5.5, M4 7)."""
    return (7.0 if least_width > 4.0 else 5.5) - 1.0


def plug_play(s: Slot, plug: tuple[float, float]) -> float:
    """Room left on each side of a plug that goes through a slot with round ends, wide side along the slot."""
    r, half = s.width / 2.0, plug[0] / 2.0
    past = max(half - (s.length - s.width) / 2.0, 0.0)        # how far its corner reaches into the round end
    return r - math.hypot(past, plug[1] / 2.0)


def lint() -> list[str]:
    """What the plates need, independent of any CAD backend. A line with FAIL
    stops rover/drawings.py: no file for the shop is written."""
    out: list[str] = []
    both = {p.name: p for p in plates()}
    for p in both.values():
        cuts = [*p.holes, *p.slots]
        out.append(f"{p.name} plate: {p.length:g} × {p.width:g} × {p.thickness:g} mm, {p.material}, {p.feature_count()} features")
        near = min(cuts, key=lambda f: edge_room(p, f))
        out.append(f"  least metal to the edge {edge_room(p, near):.1f}, at {near}")
        out += [f"  FAIL: {p.name} plate: {f} is less than {EDGE:g} mm from the edge" for f in cuts if edge_room(p, f) < EDGE - 1e-6]
        thin = [(metal_between(f, g), f, g) for i, f in enumerate(cuts) for g in cuts[i + 1:]]
        out.append(f"  least metal between two cut-outs {min(t[0] for t in thin):.1f}")
        out += [f"  FAIL: {p.name} plate: only {m:.1f} mm between {f} and {g}" for m, f, g in thin if m < EDGE - 1e-6]
    for name, note, part, want, wide in seats():
        have = [f for f in [*both[name].holes, *both[name].slots] if f.note == note]
        lost = [q for q in want if not any(math.hypot(f.x - q[0], f.y - q[1]) <= SEAT and wide <= (f.d if isinstance(f, Hole) else f.width) <= widest(wide) for f in have)]
        if lost or len(have) != len(want):
            out.append(f"  FAIL: {name} plate, {note}: {len(have)} cut-outs, {len(want)} needed by {part}; none of the right width, {wide:g} to {widest(wide):g}, at "
                       + (", ".join(f"({x:g}, {y:g})" for x, y in lost) or "no place, there are too many"))
    play = min((plug_play(s, P.MOTOR_PLUG), s.length, s.width) for s in both["base"].slots if s.note == "motor cable")
    out.append(f"motor cable slots {play[1]:g} x {play[2]:g}: {play[0]:.1f} round a plug {P.MOTOR_PLUG[0]:g} x {P.MOTOR_PLUG[1]:g} (VERIFY)")
    if play[0] < 0.5:
        out.append("  FAIL: the motors' plugs do not pass their slots in the base plate")
    out.append(f"holes match the parts they carry: {len(seats())} groups compared")
    return out
