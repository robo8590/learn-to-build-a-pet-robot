"""Checks on the pod's solids: fit, movement, cables, tool access, printability.

    python cad/make.py pod check            everything
    python cad/make.py pod check --quick    fewer steps while moving

The pod is checked by itself. What it needs from the rover is in pod/interface.py; the
rover's plates and the parked arm come in with `make.py robot check`.
"""

from __future__ import annotations

import pod.model as M
import pod.params as P
from common.checks import STATE, beside, ready, show, summary, workers
from pod.checks.cables import check_cables, check_sleeve_end
from pod.checks.camera import check_camera
from pod.checks.display import check_display
from pod.checks.inside import check_inside
from pod.checks.movement import check_movement
from pod.checks.outline import swept_outline
from pod.checks.overlaps import check_static
from pod.checks.prints import check_prints
from pod.checks.screws import check_screws
from pod.checks.table import check_table
from pod.checks.wifi import check_mast


def load() -> dict:
    parts = {name: solid for name, solid, _ in M.parts()}
    return {"parts": parts, "local": M.from_pan_axis(parts)}


def static() -> None:
    check_static(STATE["parts"])
    check_inside(STATE["parts"])


def main(quick: bool = False) -> int:
    findings = P.check()
    bad = any("FAIL" in line for line in findings)
    parts = {} if bad else {name: solid for name, solid, _ in M.parts()}
    if not ready(findings, list(parts), P.PART_BY_ID):
        return 1
    with workers(load):
        # The checks without poses run beside the others; they are printed in order.
        jobs = {f: beside(f, *args) for f, args in ((static, ()), (check_display, ()), (check_camera, ()), (check_mast, (quick,)), (check_table, ()),
                                                    (swept_outline, ()), (check_sleeve_end, ()), (check_screws, ()), (check_prints, ()))}
        for check in (static, check_display, check_camera):
            show(jobs[check])
        check_movement(parts, quick)
        for check in (check_mast, check_table, swept_outline):
            show(jobs[check])
        check_cables(parts, quick)
        for check in (check_sleeve_end, check_screws, check_prints):
            show(jobs[check])
    return summary()
