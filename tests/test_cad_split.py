"""The pod, the rover and the arm stay apart: who may import what, and both sides of each interface."""

import ast
import subprocess
import sys
import unittest
from pathlib import Path

CAD = Path(__file__).resolve().parent.parent / "cad"
sys.path.insert(0, str(CAD))

import arm.interface
import arm.params
import pod.interface
import pod.params
import robot.params
import rover.params

PARTS = ("pod", "rover", "arm", "robot")
MAY = {"common": set(), "pod": {"common"}, "rover": {"common", "pod.interface", "arm.interface"},
       "arm": {"common", "pod.files"},                      # pod.files: the pod's fit test goes into the arm's print package
       "robot": {"common", "pod", "rover", "arm"}}


def imported(path: Path) -> set[str]:
    out = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            out |= {node.module} | {f"{node.module}.{a.name}" for a in node.names if node.module in PARTS}
    return out


class SplitTests(unittest.TestCase):
    def test_nobody_imports_what_it_must_not(self):
        for folder, may in MAY.items():
            files = sorted((CAD / folder).rglob("*.py"))
            self.assertTrue(files, folder)
            for path in files:
                for name in imported(path):
                    top = name.split(".")[0]
                    if top == folder or top not in (*PARTS, "common") or name in PARTS and any(m.startswith(name + ".") for m in may):
                        continue
                    self.assertTrue(top in may or name in may, f"{path.relative_to(CAD)} imports {name}")

    def test_the_pods_numbers_load_without_rover_and_arm(self):
        code = ("import sys; sys.modules.update(rover=None, arm=None, robot=None); import pod.params as P; "
                "sys.exit(any('FAIL' in line for line in P.check()))")
        self.assertEqual(subprocess.run([sys.executable, "-B", "-c", code], cwd=CAD).returncode, 0)

    def test_both_sides_of_the_interfaces_agree(self):
        for seat in ((pod.interface.SEAT_Z, pod.interface.SEAT_T), (arm.interface.ARM_SEAT_Z, arm.interface.ARM_SEAT_T)):
            self.assertEqual(seat, (rover.params.UPPER_TOP_Z, rover.params.UPPER_T))
        self.assertEqual(pod.params.pod_keepouts()["cable drop"][:4], pod.interface.POD_FLOOR_OPENING)

    def test_no_name_has_two_values(self):
        """robot.params joins the three; a name set twice would hide one of them."""
        for a, b in ((pod, rover), (pod, arm), (rover, arm)):
            both = set(vars(a.params)) & set(vars(b.params)) - {"PARTS", "PART_BY_ID", "WALLS_MIN", "check"}
            for name in both:
                if name.isupper():
                    self.assertEqual(getattr(a.params, name), getattr(b.params, name), name)

    def test_every_part_belongs_to_one_list(self):
        ids = [row[0] for part in (pod, rover, arm) for row in part.params.PARTS]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), set(robot.params.PART_BY_ID))


if __name__ == "__main__":
    unittest.main()
