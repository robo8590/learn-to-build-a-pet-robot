"""The rover's printed parts, STEP and 3D viewer, in cad/out/rover. The plates are in rover/drawings.py."""

from __future__ import annotations

import os

import rover.model as M
import rover.params as P
import rover.parts as RP
import rover.plates as G
from common import assembly, viewer
from common.export import Prints, small_parts
from common.folders import clear, failed, folder
from rover.drawings import READ_FIRST

# Pairs that fit into one another by design: the viewer lists their gaps at the bottom.
MATES = {frozenset(pair) for pair in (
    ("shaft", "hub"), ("shaft", "wheel_L"), ("shaft", "wheel_R"), ("motor", "coupling"),)}
HOLD = {pid: P.PLATE_ON_HOLD for pid, p in P.PART_BY_ID.items() if p["process"] == "laser"}

PRINTS = Prints(RP.PRINTED, P.ROVER_PRINT, P.ROVER_PRINT_SETTINGS, P.PART_BY_ID, P.check() + G.lint(),
                small_parts(P.ROVER_SCREWS, f"{P.ROVER_INSERTS_M3}x M3", P.ROVER_HARDWARE))


def export(names: list[str]) -> int:
    return PRINTS.export(folder("rover", READ_FIRST), names)


def view(explode: bool = False) -> int:
    out, findings = folder("rover", READ_FIRST), P.check() + G.lint()
    clear(out, ("rover.step", "rover_exploded.step", "viewer.html"))
    if failed(findings):
        return 1
    assembly.save(os.path.join(out, "rover.step"), M.parts(), "rover")
    if explode:
        assembly.save(os.path.join(out, "rover_exploded.step"), M.parts(viewer.EXPLODE_SRC), "rover_exploded")
    viewer.build(os.path.join(out, "viewer.html"), "SPARKY rover, DO NOT CUT", M.parts, P.PART_BY_ID, MATES, [], findings, HOLD, ("base_plate", "upper_plate", "standoff"))
    return 0
