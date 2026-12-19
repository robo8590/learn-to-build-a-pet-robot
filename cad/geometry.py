"""Pure-Python description of the chassis plates.

This module has no CAD dependency. It only says *where the holes are*, in
millimetres, so that the 1:1 paper template, the DXF and the STEP file are all
generated from one identical list of features. If a hole moves, it moves
everywhere.

Coordinate system: origin at the centre of the plate. X is forward, Y is left.
The plates are drawn as if you were looking down on them from above.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import params as P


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
    # motor and pops through the deck just inboard of it.
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.slots.append(
                Slot(
                    sx * (P.WHEELBASE / 2.0) + sx * 0.0,
                    sy * P.MOTOR_WIRE_SLOT_Y,
                    P.MOTOR_WIRE_SLOT[0],
                    P.MOTOR_WIRE_SLOT[1],
                    0.0,
                    "motor cable",
                )
            )

    p.holes.extend(_standoffs())
    p.holes.extend(_cable_pass())

    # Charge inlet (panel jack to the UPS charger input only -- never the
    # motor bus) and the two dock-bracket bolts at the front edge.
    p.holes.append(Hole(P.CHARGE_INLET_POS[0], P.CHARGE_INLET_POS[1],
                        P.CHARGE_INLET_D, "charge inlet"))
    for x, y in P.DOCK_BRACKET_POS:
        p.holes.append(Hole(x, y, P.GRID_HOLE_D, "dock bracket"))

    _grid(p, P.GRID_X, P.GRID_Y)
    return p


# --------------------------------------------------------------------------
# Upper plate: Pi 5, UPS module, lidar mast, camera mast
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

    for x, y in P.CABLE_HOLE_POS:
        p.holes.append(Hole(x, y, P.CABLE_HOLE_D, "cable pass"))

    # (Pi riser and camera-mast provisions lived here until the head
    # became a self-contained case -- Pi and pan-tilt moved into/on
    # the case, 9.6/9.6.1. Their holes and the servo window are gone;
    # the deck front is now the track rails + stand footprint.)

    # E-stop panel hole, rear-left of the upper deck.
    p.holes.append(Hole(P.ESTOP_POS[0], P.ESTOP_POS[1], P.ESTOP_HOLE_D, "e-stop"))

    # Lidar mast: four holes on a square, rear of the deck.
    lx, ly = P.LIDAR_MAST_POS
    for dx in (-P.MAST_HOLE_PITCH / 2.0, P.MAST_HOLE_PITCH / 2.0):
        for dy in (-P.MAST_HOLE_PITCH / 2.0, P.MAST_HOLE_PITCH / 2.0):
            p.holes.append(Hole(lx + dx, ly + dy, P.GRID_HOLE_D, "lidar mast"))

    _grid(p, P.UPPER_GRID_X, P.UPPER_GRID_Y)
    return p


def stand_plate() -> Plate:
    """Stand plate of the detachable companion head (HARDWARE.md
    9.6.1): the laser-cut base the display case bolts to, carrying the
    speaker baffle and the track runners underneath. Plate-local
    coordinates are robot X minus STAND_PLATE_CENTRE_X (stand centre
    at robot X=57.5 when docked). Holes are in robot coordinates in
    the H() calls below."""
    p = Plate(
        name="stand_plate",
        length=P.STAND_PLATE_L,
        width=P.STAND_PLATE_W,
        thickness=P.STAND_PLATE_T,
        corner_r=10.0,
        material=P.PLATE_MATERIAL,
    )
    ox = P.STAND_PLATE_CENTRE_X

    def H(x, y, note):
        p.holes.append(Hole(x - ox, y, P.GRID_HOLE_D, note))

    # Case feet (case bottom on stand top).
    for fx in (110.0, 145.0):
        for fy in (72.0, -72.0):
            H(fx, fy, "stand case")
    # Speaker baffle tabs.
    spx, spy = P.LAYOUT_SPEAKER_POS
    H(spx - 20.0, spy + 12.0, "stand speaker")
    H(spx + 20.0, spy + 12.0, "stand speaker")
    # Runner bolts (stand -> runner shoulders underneath).
    for rx in (-20.0, 50.0, 120.0):
        for ry in (P.TRACK_RAIL_Y, -P.TRACK_RAIL_Y):
            H(rx, ry, "stand runner")
    # Dock thumb screws (stand -> deck grid holes below).
    for bx, by in P.TRACK_THUMB_POS:
        H(bx, by, "stand dock")
    return p


def plates() -> list[Plate]:
    return [base_plate(), upper_plate()]


# --------------------------------------------------------------------------
# Self-check
# --------------------------------------------------------------------------
def lint() -> list[str]:
    """Complaints about the layout, independent of any CAD backend."""
    out: list[str] = []
    for p in plates() + [stand_plate()]:
        hl, hw = p.length / 2.0, p.width / 2.0
        for f in [*p.holes, *p.slots]:
            if isinstance(f, Hole):
                ex, ey = f.x + f.d / 2.0, f.y + f.d / 2.0
            else:
                half = f.length / 2.0 if f.angle == 0 else f.width / 2.0
                ex = abs(f.x) + half
                ey = abs(f.y) + (f.width / 2.0 if f.angle == 0 else f.length / 2.0)
            if ex > hl - 3.0 or ey > hw - 3.0:
                out.append(f"{p.name}: {f} is within 3 mm of the plate edge")
        out.append(
            f"{p.name}: {p.length:g} × {p.width:g} × {p.thickness:g} mm, "
            f"{p.material}, {p.feature_count()} features"
        )
    return out


if __name__ == "__main__":
    print("\n".join(lint()))
