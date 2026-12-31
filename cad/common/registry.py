"""The parts list: one entry for each part TYPE, the shared names of STEP, viewer,
paper sheets and lists.

An entry is (id, name, quantity, key sizes in mm, purpose, colour, verify, process,
material). `verify` marks sizes that are not measured on a real part. `process` is
what you must do to get the part: "laser" for the cut plates, "print" for anything
printed in PETG, "official" for a part of the SO-ARM101 (its maker's file, from
arm/package.py: our shape only encloses it, so never print ours), "bought" for the
rest. `material` is blank where the vendor decides it.
"""

from __future__ import annotations


def by_id(parts: list[tuple], on_hold: bool = False) -> dict[str, dict]:
    return {
        pid: {
            "id": pid, "name": name, "qty": qty, "dims": dims,
            "purpose": purpose, "color": color, "verify": verify,
            "process": process, "material": material, "on_hold": on_hold,
        }
        for pid, name, qty, dims, purpose, color, verify, process, material in parts
    }


def part_type(name: str, known: dict[str, dict]) -> str:
    """Name of a solid -> id in the parts list: motor_RR -> motor, wheel_FL_L -> wheel_L.
    Empty if it is not in the list."""
    if name in known:
        return name
    bits = {"driver_tray_F": "driver_tray_front", "driver_tray_R": "driver_tray_rear"}.get(name[:-1], name).split("_")
    for k in range(len(bits), 0, -1):
        if "_".join(bits[:k]) in known:
            return "_".join(bits[:k])
    return f"wheel_{bits[-1]}" if bits[0] == "wheel" else ""


def miscounted(names: list[str], known: dict[str, dict]) -> list[str]:
    """Lines with FAIL where the solids of a model and the parts list do not agree."""
    ids = [part_type(name, known) for name in names]
    bad = [f"FAIL: {name} is in the model, but not in the parts list" for name, pid in zip(names, ids) if not pid]
    for pid, part in known.items():
        n = ids.count(pid) / (2 if pid == "bracket" else 1)                 # foot and face
        want = 0 if pid.startswith("fit_test") else 2 if pid == "display_lcd" else int(part["qty"])          # its screen is a solid of its own
        if n != want:
            bad.append(f"FAIL: the model has {n:g} x {pid}, the parts list {want}")
    return bad


def legend(parts: list[tuple]) -> list[str]:
    """The parts list as text."""
    rows = []
    for pid, name, qty, dims, purpose, _color, verify, process, material in parts:
        spec = f"{dims}, {material}" if material else dims
        rows.append(f"   {pid:<16} x{qty:<7} {spec:<46} {name}; {purpose}{'  VERIFY' if verify else ''}  [{process}]")
    return rows


LEGEND_KEY = "   [laser] = cut from plate, [print] = PETG print, [official] = maker's file from arm/package.py, [bought] = vendor part"
