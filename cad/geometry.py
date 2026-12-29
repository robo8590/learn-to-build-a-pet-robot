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
    # motor and pops through the deck: at the front just inboard of it, at the rear
    # further out, beside the e-stop's body.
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

    # Charge inlet (panel jack to the UPS charger input only -- never the
    # motor bus) and the two dock-bracket bolts at the front edge.
    p.holes.append(Hole(P.CHARGE_INLET_POS[0], P.CHARGE_INLET_POS[1],
                        P.CHARGE_INLET_D, "charge inlet"))
    for x, y in P.DOCK_BRACKET_POS:
        p.holes.append(Hole(x, y, P.GRID_HOLE_D, "dock bracket"))

    _grid(p, P.GRID_X, P.GRID_Y)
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
    x0, x1, y0, y1, _, _ = P.pod_keepouts()["cable drop"]
    p.slots.append(Slot(P.POD_BASE_CENTRE_X + (x0 + x1) / 2.0, (y0 + y1) / 2.0, y1 - y0 + 16.0, x1 - x0 + 6.0, 90.0, "pod cables"))

    # The arm: four M4 screws from above into arm_nut_frame, which hangs on two
    # countersunk M3 (countersink by hand, from above).
    for x, y in P.ARM_DOCK_BOLTS:
        p.holes.append(Hole(x, y, P.M4_CLEAR_D, "arm"))
    for x, y in P.ARM_FRAME_SCREWS:
        p.holes.append(Hole(x, P.ARM_DOCK_Y + y, P.M3_CLEAR_D, "arm nut frame, countersink above"))

    # The e-stop has no holes yet: no button is chosen.
    _grid(p, P.UPPER_GRID_X, P.UPPER_GRID_Y)
    return p


def plates() -> list[Plate]:
    return [base_plate(), upper_plate()]


# --------------------------------------------------------------------------
# Self-check
# --------------------------------------------------------------------------
def lint() -> list[str]:
    """Complaints about the layout, independent of any CAD backend."""
    out: list[str] = []
    for p in plates():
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
