"""The pictures of the pod in docs/pod/img. Each is about 1200 wide.

    python cad/make.py pod pictures
"""

from __future__ import annotations

import os

import numpy as np

import pod.cables
import pod.model as M
import pod.params as P
from common.pictures import DARK, Picture
from common.registry import part_type
from pod.checks.groups import COVERS, PAN_FIXED, PAN_TURNS, POD_INSIDE, TILTS

IMG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "docs", "pod", "img")
# text, part, side of the picture, and where on the part: from rear to front, from right to left (0 to 1)
LABELS = (("Raspberry Pi 5\nwith SSD", "nvme_ssd", "right", 0.45, 0.35), ("UPS with\nbatteries", "pod_ups", "left", 0.06, 0.8), ("voice board", "voice_board", "left", 0.5, 0.7),
          ("speaker", "speaker_driver", "left", 0.5, 0.85), ("USB hub", "pod_usb_hub", "right", 0.5, 0.25), ("servo adapter", "servo_bus_adapter", "right", 0.35, 0.35),
          ("converter\nfor the display", "pod_buck", "left", 0.5, 0.85))


def as_built(name: str, colour: tuple) -> tuple:
    """Printed parts look as they will be printed; bought ones keep the colour of the parts list."""
    if name in ("depth_camera_display", "wifi_adapter"):
        return 0.36, 0.37, 0.40
    return DARK if P.PART_BY_ID[part_type(name, P.PART_BY_ID)]["process"] == "print" else colour


def add_cables(picture: Picture, cables: list[dict], names: tuple = (), move=M.ALONE) -> None:
    for c in cables:
        if not names or c["id"] in names:
            for points, triangles in c["meshes"]:
                picture.mesh(points + np.array(move), triangles, c["colour"])


OUTSIDE = ("sleeve", "camera_usb3", "wifi_usb")


def on_top(solid, along: float, across: float) -> tuple:
    """A point on top of a part: 0 to 1 from its rear to its front, and from its right to its left."""
    b = solid.BoundingBox()
    return b.xmin + along * b.xlen, b.ymin + across * b.ylen, b.zmax


def pictures() -> int:
    solids, cables = {n: (s, as_built(n, c)) for n, s, c in M.alone()}, pod.cables.cables()

    for name, look_from in (("pod.png", (1.0, 0.62, 0.42)), ("pod_back.png", (-1.0, 0.75, 0.5))):
        picture = Picture(1200, 1200)
        for n, (solid, colour) in solids.items():
            if n not in POD_INSIDE:
                picture.solid(solid, colour)
        add_cables(picture, cables, OUTSIDE)
        picture.save(os.path.join(IMG, name), look_from)

    # Inside, from above: lid, tower, display and inner cover are off. The rear is at the bottom.
    known = {n: c for n, _, c in M.alone()}
    picture = Picture(1200, 670)
    for n in sorted(POD_INSIDE - COVERS | {"pod_base_shell"}):
        if P.PART_BY_ID[part_type(n, P.PART_BY_ID)]["process"] == "bought":
            picture.solid(solids[n][0], known[n])
        else:                                          # printed: the shell is solid, what lies over the boards is a shadow
            picture.solid(solids[n][0], (0.42, 0.43, 0.46), 1.0 if n == "pod_base_shell" else 0.22)
    add_cables(picture, cables, tuple(c["id"] for c in cables if c["id"] not in (*OUTSIDE, "hdmi", "display_power", "tilt_servo_lead", "pan_servo_lead", "voice_ribbon")))
    for text, n, side, along, across in LABELS:
        picture.label(text, on_top(solids[n][0], along, across), side)
    picture.save(os.path.join(IMG, "inside.png"), (-0.35, 0.0, 1.0), up=(1, 0, 0))

    # Pan and tilt, from behind: the display itself is a shadow.
    picture = Picture(1200, 1000)
    for n, (solid, colour) in solids.items():
        if n in PAN_FIXED | PAN_TURNS and n != "pod_base_shell":
            picture.solid(solid, known[n])
        elif n in TILTS:
            picture.solid(solid, known[n], 1.0 if n == "vesa_bracket" else 0.16)
    add_cables(picture, cables, ("sleeve",))
    picture.save(os.path.join(IMG, "joints.png"), (-1.0, 0.95, 0.35))
    return 0
