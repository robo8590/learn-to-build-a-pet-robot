"""Builds and checks the CAD of one part of the robot, or of all of it. See cad/README.md.

    python cad/make.py pod                      every step of the pod
    python cad/make.py pod check --quick        one step
    python cad/make.py pod export pan_tower     only these printed parts
    python cad/make.py all                      everything

`python` is .venv-cad/bin/python. The steps marked * run with any python from 3.9 on.
"""

from __future__ import annotations

import importlib
import sys

# part -> step -> (module, function), in the order they run
STEPS = {
    "pod": {"numbers": ("pod.params", "check"), "check": ("pod.check", "main"), "export": ("pod.files", "export"), "view": ("pod.files", "view"),
            "sheets": ("pod.cable_sheets", "sheets"), "pictures": ("pod.pictures", "pictures")},
    "rover": {"numbers": ("rover.params", "check"), "plates": ("rover.drawings", "plates"), "check": ("rover.check", "main"),
              "export": ("rover.files", "export"), "view": ("rover.files", "view")},
    "arm": {"numbers": ("arm.params", "check"), "check": ("arm.check", "main"), "view": ("arm.files", "view"),
            "export": ("arm.files", "export"), "package": ("arm.package", "main")},
    "robot": {"numbers": ("robot.params", "check"), "paper": ("robot.files", "paper"), "check": ("robot.check", "main"), "view": ("robot.files", "view"),
              "pictures": ("robot.pictures", "pictures")},
}
# These run only if you name them: they write into docs/, or belong to the arm, which is on hold.
ASKED = {("pod", "sheets"), ("pod", "pictures"), ("robot", "pictures"), ("arm", "export"), ("arm", "package")}
PLAIN = {"numbers", "plates", "paper"}


def usage() -> int:
    print(__doc__)
    for part, steps in STEPS.items():
        print(f"  {part:6s} " + ", ".join(s + ("*" if s in PLAIN else "") + (" (only if named)" if (part, s) in ASKED else "") for s in steps))
    return 2


def numbers(module) -> int:
    findings = module.check()
    if hasattr(module, "ROVER_HOLES"):                 # the plates' holes against the parts they carry
        findings = findings + importlib.import_module("rover.plates").lint()
    print("\n".join("  " + line.strip() for line in findings))
    bad = sum("FAIL" in line for line in findings)
    print(f"{bad} failure(s)")
    return 1 if bad else 0


def run(part: str, step: str, names: list[str], flags: set[str]) -> int:
    print(f"\n=== {part} {step}")
    try:
        module = importlib.import_module(STEPS[part][step][0])
    except ModuleNotFoundError as err:
        if err.name in ("cadquery", "numpy", "matplotlib", "vtk", "scipy", "OCP"):
            print(f"FAIL: this step needs {err.name}. Run it with .venv-cad/bin/python")
            return 1
        raise
    function = getattr(module, STEPS[part][step][1])
    if step == "numbers":
        return numbers(module)
    if step == "check":
        return function("--quick" in flags)
    if step == "view":
        return function("--explode" in flags)
    return function(names) if step == "export" else function()


def main(words: list[str]) -> int:
    flags = {w for w in words if w.startswith("--")}
    words = [w for w in words if not w.startswith("--")]
    if not words or words[0] not in (*STEPS, "all") or flags - {"--quick", "--explode"}:
        return usage()
    asked, names = words[1:], []
    if "export" in asked and words[0] != "all":        # what follows it are parts
        cut = asked.index("export") + 1
        asked, names = asked[:cut], asked[cut:]
    parts = list(STEPS) if words[0] == "all" else [words[0]]
    if any(all(s not in STEPS[p] for p in parts) for s in asked):
        return usage()
    done = []
    for part in parts:
        for step in STEPS[part]:
            if step in asked or (not asked and (part, step) not in ASKED):
                done.append((part, step, run(part, step, names, flags)))
    if len(done) > 1:
        print("\n" + "\n".join(f"{'ok  ' if code == 0 else 'FAIL'}  {part} {step}" for part, step, code in done))
    return 1 if any(code for _, _, code in done) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
