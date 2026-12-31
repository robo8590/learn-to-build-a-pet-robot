"""Pictures of the whole robot in cad/out/robot; the first is also docs/img/robot.png.

    python cad/make.py robot pictures
"""

from __future__ import annotations

import os
import shutil

import arm.model
import pod.cables
import pod.model
import robot.model as M
from common.folders import folder
from common.pictures import Picture
from pod.checks.groups import POD_INSIDE
from pod.pictures import OUTSIDE, add_cables, as_built
from robot.files import READ_FIRST

IMG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "docs", "img")


VIEWS = (("robot.png", (1.0, -0.75, 0.42)), ("robot_back.png", (-1.0, 0.75, 0.5)), ("robot_side.png", (0.0, -1.0, 0.12)))


def pictures() -> int:
    ours, held = {n for n, _, _ in pod.model.parts()}, {n for n, _, _ in arm.model.parts()}
    solids, cables = M.parts(), pod.cables.cables()
    out = folder("robot", READ_FIRST)
    for file, look_from in VIEWS:
        picture = Picture(1200, 1200)
        for name, solid, colour in solids:
            if name in held:
                picture.solid(solid, (0.45, 0.62, 0.85), 0.22, edges=False)           # on hold: only a shadow of it
            elif name not in POD_INSIDE:
                picture.solid(solid, as_built(name, colour) if name in ours else colour)
        add_cables(picture, cables, OUTSIDE, (0.0, 0.0, 0.0))
        picture.save(os.path.join(out, file), look_from)
    os.makedirs(IMG, exist_ok=True)
    shutil.copyfile(os.path.join(out, "robot.png"), os.path.join(IMG, "robot.png"))
    return 0
