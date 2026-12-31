"""The display while it pans and tilts, up to its stops.

against() is also used by robot/check.py, for the rover and the parked arm.
"""

from __future__ import annotations

import cadquery as cq

import pod.params as P
from common.checks import MIN_ARM_GAP, MIN_GAP, TOUCH, V, STATE, boxed, compound, kept, least, lowest, nearest_box, result, shared, steps
from pod.checks.groups import PAN_FIXED, PAN_TURNS, TILTS


CARRIES = "pod and tower"          # touches what turns by design; only the display keeps its distance


def about_pan(shape: cq.Shape, deg: float) -> cq.Shape:
    x = P.DISPLAY_MAST_X
    return shape.rotate(V(x, 0, 0), V(x, 0, 1), deg)


def about_tilt(shape: cq.Shape, deg: float) -> cq.Shape:
    x, z = P.DISPLAY_TILT_AXIS_X, P.DISPLAY_TILT_AXIS_Z
    return shape.rotate(V(x, 0, z), V(x, 1, z), -deg)       # + looks up


def standing(names: tuple) -> list[tuple]:
    return kept(names, lambda: boxed(STATE["parts"][n] for n in names))


def tilt_pose(t: float) -> tuple[float, float, float]:
    parts = STATE["parts"]
    yoke = about_tilt(parts["vesa_bracket"], t)
    turning = compound(parts[n] for n in PAN_TURNS)
    return (yoke.intersect(turning).Volume(),
            least(boxed(about_tilt(parts[n], t) for n in TILTS if n != "vesa_bracket"), boxed([turning])),
            yoke.distance(parts["display_mast"]))


def pan_pose(job: tuple) -> list[float]:
    """Overlap with what carries it, then the distance to each group of parts."""
    p, groups = job
    parts = STATE["parts"]
    turning = about_pan(compound(parts[n] for n in PAN_TURNS), p)
    moved = boxed([turning])
    return [turning.intersect(compound(parts[n] for n in PAN_FIXED)).Volume(), *(least(moved, standing(names)) for names in groups)]


def moved_display(t: float, p: float) -> list[tuple]:
    return boxed(about_pan(about_tilt(STATE["parts"][n], t), p) for n in TILTS)


def display_bound(pose: tuple) -> float:
    names, t, p = pose
    return nearest_box(moved_display(t, p), standing(names))


def display_gap(job: tuple) -> float:
    (names, t, p), limit = job
    return least(moved_display(t, p), standing(names), limit)


def poses(quick: bool) -> tuple[list[float], list[float], list[float]]:
    """Pan angles, tilt angles, and those with the hard stops as well: a hand can push it there."""
    pans = steps(-P.DISPLAY_PAN_MECH_DEG, P.DISPLAY_PAN_MECH_DEG, 55.0 if quick else 10.0)
    tilts = steps(P.DISPLAY_TILT_MECH_DOWN_DEG, P.DISPLAY_TILT_MECH_UP_DEG, 25.0 if quick else 5.0)
    return pans, tilts, [P.DISPLAY_TILT_STOP_DEG[0] + 0.3] + tilts + [P.DISPLAY_TILT_STOP_DEG[1] - 0.3]


def against(quick: bool, groups: dict[str, tuple]) -> float:
    """All that turns and tilts against each group of standing parts. Returns the
    overlap of what turns with what carries it."""
    pans, _, to_stops = poses(quick)
    found = shared(pan_pose, [(p, [names for name, names in groups.items() if name != CARRIES]) for p in pans])
    for i, name in enumerate([name for name in groups if name != CARRIES]):
        g = min((f[i + 1], p) for f, p in zip(found, pans))
        result(g[0] >= MIN_ARM_GAP, f"hub, mast and cradle against {name}: smallest gap {g[0]:.1f} at pan {g[1]:g}")
    for name, names in groups.items():
        all_poses = [(names, t, p) for t in to_stops for p in pans]
        d, i = lowest(display_bound, display_gap, all_poses)
        _, t, p = all_poses[i]
        result(d >= MIN_ARM_GAP, f"display and yoke against {name}: smallest gap {d:.1f} at pan {p:g}, tilt {t:g}")
    return max(f[0] for f in found)


def check_movement(parts: dict[str, cq.Shape], quick: bool) -> None:
    pans, tilts, to_stops = poses(quick)
    print(f"Movement: pan {pans[0]:g}..{pans[-1]:g} in {len(pans)} steps, "
          f"tilt {tilts[0]:g}..{tilts[-1]:g} in {len(tilts)} steps, and at the tilt stops")
    display = compound(parts[n] for n in TILTS if n != "vesa_bracket")

    # Tilting parts against the mast and cradle. The yoke touches the horns by
    # design, so it is tested for overlap and the rest for distance.
    found = shared(tilt_pose, to_stops)
    over = max(f[0] for f in found)
    worst = min((f[1], t) for f, t in zip(found, to_stops))
    result(over <= TOUCH, f"yoke against mast, cradle and tilt servo: overlap {over:.3f} mm3")
    result(worst[0] >= MIN_GAP, f"display against mast and cradle: smallest gap {worst[0]:.1f} at tilt {worst[1]:g}")
    yoke_gap = min((f[2], t) for f, t in zip(found, to_stops) if t in tilts)
    result(yoke_gap[0] >= 1.0, f"yoke against mast alone: smallest gap {yoke_gap[0]:.1f} at tilt {yoke_gap[1]:g}")

    # Turning parts against everything that stands still. The bearings, the
    # tray's servo and the coupler touch by design: overlap there, distance elsewhere.
    over = against(quick, {CARRIES: tuple(sorted(PAN_FIXED)), "rest of the pod": tuple(n for n in parts if n not in PAN_FIXED | PAN_TURNS | TILTS)})
    result(over <= TOUCH, f"hub, mast and cradle against tower, bearings, servo and lid: overlap {over:.3f} mm3")

    # Hard stop: free just before PAN_STOP_DEG, touching just after, both ways.
    hub, tower = parts["pan_hub"], parts["pan_tower"]
    for s in (-1, 1):
        free = about_pan(hub, s * (P.PAN_STOP_DEG - 1)).intersect(tower).Volume()
        hit = about_pan(hub, s * (P.PAN_STOP_DEG + 1)).intersect(tower).Volume()
        result(free <= TOUCH < hit, f"pan stop meets the hub lug at {s * P.PAN_STOP_DEG:g} degrees (within 1)")
    yoke, mast = parts["vesa_bracket"], parts["display_mast"]
    for s, stop in zip((-1, 1), P.DISPLAY_TILT_STOP_DEG):
        free = about_tilt(yoke, stop - 0.5 * s).intersect(mast).Volume()
        hit = about_tilt(yoke, stop + 0.5 * s).intersect(mast).Volume()
        early = about_tilt(display, stop + 0.5 * s).distance(mast)
        result(free <= TOUCH < hit and early > 1.0,
               f"tilt stop meets the yoke at {stop:g} degrees (within 0.5); the display itself still has {early:.1f}")
