"""The printed parts as solids: plastic round holes, thinnest places, inserts under their screws."""

from __future__ import annotations

import collections

import numpy as np

import pod.params as P
import pod.parts as R
from common.checks import INSERT_ASIDE, check_plastic, result
from pod.checks.screws import screws


def check_prints() -> None:
    print("Printed parts as solids: plastic round the inserts, thinnest places, inserts in line with their screws")
    lines = [(np.array(at, float), np.array(out, float) / np.linalg.norm(out), d) for _, at, out, _, d, *_ in screws()]
    off = P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X
    lines += [(np.array([x + off, y, 0.0]), np.array([0.0, 0.0, 1.0]), 3) for x, y in R.head_guides()]       # the set screws that guide the microphone head
    engraved = (P.DISPLAY_HOUSING_FRONT_X - P.DISPLAY_MAST_X - P.DISPLAY_HOUSING_DEPTH, P.BACK_LABEL_SIZE[1])        # the rear face of the housing's back
    count: collections.Counter = collections.Counter()
    astray = []
    for name, make in R.PRINTED.items():
        holes = check_plastic(name, make(), engraved if name == "display_housing_back" else None)
        if name.startswith("fit_test"):
            continue
        for size, _d, at, way, _long in holes:
            count[size] += 1
            aside = min((float(np.linalg.norm(np.cross(at - q, w))) for q, w, d in lines if f"M{d:g}" == size and abs(way.dot(w)) > 0.999), default=99.0)
            if aside > INSERT_ASIDE:
                astray.append(f"{name} at {tuple(at.round(1).tolist())}: {aside:.2f}")
    result(not astray, f"{sum(count.values())} insert holes in line with their screws" + (" -- " + "; ".join(astray) if astray else ""))
    want = {"M3": P.POD_INSERTS_M3, "M2.5": P.POD_INSERTS_M25, "M4": P.POD_INSERTS_M4}
    result(dict(count) == want, f"insert list in pod/params/prints.py matches the parts: {dict(count)}, listed {want}")
