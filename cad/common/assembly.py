"""Solids with names and colours to a STEP file, and back to see that no name was lost."""

from __future__ import annotations

import os

import cadquery as cq


def assembly(ps: list[tuple[str, cq.Solid, tuple]], title: str) -> cq.Assembly:
    """Assembly whose child names ARE the part names (no numeric suffixes):
    the STEP tree reads wheel_FL_L / bts7960_FR / motor_RL directly."""
    names = [n for n, _, _ in ps]
    if len(names) != len(set(names)):
        dupes = sorted({n for n in names if names.count(n) > 1})
        raise ValueError(f"duplicate part names in assembly: {dupes}")
    a = cq.Assembly(name=title)
    for name, solid, color in ps:
        a.add(solid, name=name, color=cq.Color(*color))
    return a


# --------------------------------------------------------------------------
def verify_step_names(path: str, expected: set[str]) -> None:
    """Reload the exported STEP (cq.Assembly.load) and check every part name
    survived, so an importer shows wheel_FL_L / motor_RR / ... instead of
    anonymous solids."""
    loaded = cq.Assembly.load(path)
    got = {c.name for c in loaded.children}
    missing = expected - got
    if missing:
        raise RuntimeError(f"STEP lost part names on round-trip: {sorted(missing)}")
    print(f"STEP name check OK ({len(got)} parts)")


def save(path: str, ps: list[tuple[str, cq.Solid, tuple]], title: str) -> cq.Assembly:
    whole = assembly(ps, title)
    whole.export(path)
    verify_step_names(path, {n for n, _, _ in ps})
    print(f"{os.path.getsize(path):9d}  {path}")
    return whole
