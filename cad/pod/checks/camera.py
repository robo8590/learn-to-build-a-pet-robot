"""The camera on its bracket: fit, socket, cable, and nothing in its view."""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
import pod.parts as R
from common.checks import TOUCH, V, hole_walls, result


def check_camera() -> None:
    print("Camera on top of the display (sizes VERIFY)")
    rail, bracket, camera = R.PRINTED["display_top_rail"](), R.PRINTED["display_camera_adapter"](), R.depth_camera()
    for name, part in (("rail", rail), ("adapter", bracket)):
        wall = hole_walls(part)
        result(wall >= P.HOLE_WALL_MIN, f"plastic between any two holes in the camera {name}: {wall:.1f}, want {P.HOLE_WALL_MIN:g}")
    others = {n: R.PRINTED[n]() for n in ("display_housing", "display_housing_back", "display_cable_cover", "vesa_bracket")}
    hit = max(camera.translate(V(d, 0, 0)).intersect(bracket).Volume() for d in (0, 1, 3, 6, 10, 20))
    result(hit <= TOUCH, f"the camera slides on from the front: {camera.distance(bracket):.1f} to its posts before the screws are tight, "
                         f"{P.DEPTH_CAM_GAP:g} above the plate")
    cover = 2 * P.DEPTH_CAM_POST[0] / P.DEPTH_CAM_FINS[0]
    print(f"  note  the posts cover {100 * cover:.0f}% of the width of its cooling fins")
    # The cable is drawn at the +Y end; if the socket is at the other end, the camera is turned over.
    cable = R.camera_cable()
    solids = {"rail": rail, "adapter": bracket, "camera": camera, **others}
    bad = sorted(n for n, s in solids.items() if cable.intersect(s).Volume() > TOUCH)
    near = min((cable.distance(s), n) for n, s in solids.items() if n != "camera")
    dia, r, least = P.DEPTH_CAM_CABLE
    result(not bad, f"USB-C plug and its cable, bend {r:g}, down behind the housing: smallest gap {near[0]:.1f} at {near[1]}"
           + (" -- hits " + ", ".join(bad) if bad else ""))
    result(min(P.CABLE_BEND_R, r) >= least, f"bends planned for the camera's cable: {P.CABLE_BEND_R:g} at the joints, {r:g} at the camera; its own limit {least:g}")
    # Nothing that tilts with the camera may be in any lens's view.
    u = P.DISPLAY_TILT_OFFSET_Z + R.camera_mid()
    x0 = R.deep(P.DEPTH_CAM_FRONT_D)
    fixed_view = {**others, "rail": rail, "adapter": bracket, "cable": cable}
    for name, ys, fov in (("depth", P.DEPTH_CAM_IR_Y, P.DEPTH_CAM_FOV), ("colour", (P.DEPTH_CAM_RGB_Y,), P.DEPTH_CAM_RGB_FOV)):
        a, b = (math.tan(math.radians(f / 2.0)) for f in fov)
        seen = []
        for y in ys:
            far = 400.0
            cone = (cq.Workplane("YZ", origin=(x0 - 0.5, 0, 0)).center(y, u).rect(1.0, 1.0)
                    .workplane(offset=far).rect(2 * far * a, 2 * far * b).loft(ruled=True).val())
            seen += [n for n, s in fixed_view.items() if cone.intersect(s).Volume() > TOUCH]
        result(not seen, f"{name} view, {fov[0]:g} x {fov[1]:g} degrees: clear of the display, adapter and cable" + (" -- " + ", ".join(seen) if seen else ""))
