"""ON HOLD. The arm's STEP and 3D viewer, and our printed parts for it, in cad/out/arm.
The maker's files to print come from arm/package.py.
"""

from __future__ import annotations

import os

import arm.model as M
import arm.params as P
import arm.parts as AP
from common import assembly, viewer
from common.export import Prints, small_parts
from common.folders import clear, failed, folder

READ_FIRST = f"""THE ARM: {P.ARM_ON_HOLD}
DO NOT PRINT, DO NOT ORDER

The user has not chosen the arm and its servos. What is here shows the SO-ARM101 as it
was planned, and is kept as a record.

viewer.html        the arm in 3D, parked, where it would stand on the rover.
arm.step           the same for a CAD program. The so101_* shapes only enclose the real parts: never print them.
parts/             only if somebody asked for them: our own printed parts.
print_package/     only if somebody asked for it: the maker's files and ours.
"""

# Pairs that fit into one another by design: the viewer lists their gaps at the bottom.
MATES = {frozenset(pair) for pair in (
    ("so101_base", "arm_servo"), ("so101_rotation_pitch", "arm_servo"), ("so101_upper_arm", "arm_servo"), ("so101_lower_arm", "arm_servo"),
    ("so101_wrist", "arm_servo"), ("so101_gripper", "arm_servo"), ("so101_upper_arm", "so101_rotation_pitch"), ("so101_lower_arm", "so101_upper_arm"),
    ("so101_wrist", "so101_lower_arm"), ("so101_gripper", "so101_wrist"), ("so101_gripper", "wrist_camera_mount"),
    ("wrist_camera_mount", "wrist_camera"),)}
HOLD = dict.fromkeys(P.PART_BY_ID, P.ARM_ON_HOLD)

PRINTS = Prints(AP.PRINTED, P.ARM_PRINT, P.ARM_PRINT_SETTINGS, P.PART_BY_ID, P.check(),
                small_parts(P.ARM_SCREWS, f"{P.ARM_INSERTS_M3}x M3", P.ARM_HARDWARE), on_hold=P.ARM_ON_HOLD)


def export(names: list[str]) -> int:
    return PRINTS.export(folder("arm", READ_FIRST), names)


def view(explode: bool = False) -> int:
    out, findings = folder("arm", READ_FIRST), P.check()
    clear(out, ("arm.step", "arm_exploded.step", "viewer.html"))
    if failed(findings):
        return 1
    assembly.save(os.path.join(out, "arm.step"), M.parts(), "arm")
    if explode:
        assembly.save(os.path.join(out, "arm_exploded.step"), M.parts(viewer.EXPLODE_SRC), "arm_exploded")
    viewer.build(os.path.join(out, "viewer.html"), "SPARKY arm, ON HOLD", M.parts, P.PART_BY_ID, MATES, [], findings, HOLD, ())
    return 0
