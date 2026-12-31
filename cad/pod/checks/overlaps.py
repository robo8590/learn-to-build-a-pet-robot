"""No part of the pod in another one."""

from __future__ import annotations

import itertools

import cadquery as cq

from common.checks import TOUCH, boxes_touch, result


def overlapping(parts: dict[str, cq.Shape], pairs) -> int:
    """Reports every pair with a common volume. Returns how many neighbouring pairs have none."""
    clean = 0
    for a, b in pairs:
        if not boxes_touch(parts[a], parts[b]):
            continue
        vol = parts[a].intersect(parts[b]).Volume()
        if vol <= TOUCH:
            clean += 1
        else:
            result(False, f"{a} x {b} overlap {vol / 1000:.3f} cm3")
    return clean


def check_static(parts: dict[str, cq.Shape]) -> None:
    print("Overlaps, standing still (display ahead)")
    clean = overlapping(parts, itertools.combinations(parts, 2))
    result(True, f"{clean} neighbouring pairs do not overlap")
