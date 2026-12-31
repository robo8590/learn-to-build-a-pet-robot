"""The SO-ARM101 follower, for checks and pictures only: nothing here is printed.

`vendor/so101_outline.json` holds convex pieces that enclose the official
simulation meshes (source, commit and licence are in the file), with the joints
and masses of the official URDF. A gap measured to them is never too large.
The user does not own the arm yet, so compare it with the real one (VERIFY).

Joint angles are the official ones, in degrees. Seen from above, a positive
shoulder_pan turns the arm clockwise, to the robot's right.
"""

from __future__ import annotations

import itertools
import json
import math
import os

try:
    import numpy as np
except ImportError:             # build.py draws the arm with a plain python3: joint_points needs nothing else
    np = None

import params as P

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "so101_outline.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)

LIFT = 0.03            # the pieces are 0.02 larger than the part: keeps the base off the plate
SERVO = {"base_link": "arm_servo_1_pan", "shoulder_link": "arm_servo_2_shoulder", "upper_arm_link": "arm_servo_3_elbow",
         "lower_arm_link": "arm_servo_4_wrist_pitch", "wrist_link": "arm_servo_5_wrist_roll", "gripper_link": "arm_servo_6_gripper"}


def _turn(axis: list[float], deg: float) -> list[list[float]]:
    size = math.sqrt(sum(v * v for v in axis))
    x, y, z = (v / size for v in axis)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    d = 1.0 - c
    return [[c + d * x * x, d * x * y - s * z, d * x * z + s * y, 0.0], [d * x * y + s * z, c + d * y * y, d * y * z - s * x, 0.0],
            [d * x * z - s * y, d * y * z + s * x, c + d * z * z, 0.0], [0.0, 0.0, 0.0, 1.0]]


def _times(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _frames(pose: dict[str, float], at: tuple[float, float, float]) -> dict[str, list[list[float]]]:
    out = {"base_link": [[1.0, 0.0, 0.0, at[0] - P.SO101_FILE_PAN_X], [0.0, 1.0, 0.0, at[1]],
                         [0.0, 0.0, 1.0, at[2] - P.SO101_FILE_BOTTOM_Z + LIFT], [0.0, 0.0, 0.0, 1.0]]}
    todo = list(DATA["joints"])
    while todo:
        for j in list(todo):
            if j["parent"] in out:
                place = _times(out[j["parent"]], j["place"])
                out[j["child"]] = _times(place, _turn(j["axis"], pose.get(j["name"], 0.0))) if j["limits"] else place
                todo.remove(j)
    return out


def links(pose: dict[str, float], at: tuple[float, float, float]) -> dict[str, np.ndarray]:
    """Link name -> 4x4 placement, with the pan axis over `at` and the underside at its height."""
    return {name: np.array(place) for name, place in _frames(pose, at).items()}


def deck() -> tuple[float, float, float]:
    return (P.ARM_PAN_X, P.ARM_DOCK_Y, P.UPPER_TOP_Z)


def limits() -> dict[str, tuple[float, float]]:
    return {j["name"]: tuple(j["limits"]) for j in DATA["joints"] if j["limits"]}


def joint_points(pose: dict[str, float], at: tuple[float, float, float]) -> list[tuple[float, float, float]]:
    """Shoulder, elbow, wrist and gripper tip."""
    f = _frames(pose, at)
    return [tuple(row[3] for row in f[n][:3]) for n in ("upper_arm_link", "lower_arm_link", "wrist_link", "gripper_frame_link")]


def centre_of_mass(pose: dict[str, float], at: tuple[float, float, float], load: float = 0.0) -> tuple[float, np.ndarray]:
    """(grams, point), with `load` grams at the gripper tip."""
    f = links(pose, at)
    items = [(m, (f[n] @ np.array([x, y, z, 1.0]))[:3]) for n, (m, x, y, z) in DATA["masses"].items()]
    items.append((load, f["gripper_frame_link"][:3, 3]))
    total = sum(m for m, _ in items)
    return total, sum(m * p for m, p in items) / total


def joint_loads(pose: dict[str, float], load: float = 0.0, push: tuple[float, float] = (0.0, 0.0)) -> dict[str, float]:
    """Static load on each servo in kg.cm; `push` = sideways acceleration in g, forward and left."""
    f = links(pose, (0.0, 0.0, 0.0))
    chain = ["shoulder_link", "upper_arm_link", "lower_arm_link", "wrist_link", "gripper_link"]
    where = {n: (chain.index(n) if n in chain else len(chain) - 1) for n in DATA["masses"] if n != "base_link"}
    pull = np.array([-push[0], -push[1], -1.0])
    out = {}
    for j in DATA["joints"]:
        if j["child"] in chain:
            i, here = chain.index(j["child"]), f[j["child"]]
            axis = here[:3, :3] @ np.array(j["axis"])
            weights = [(DATA["masses"][n][0], (f[n] @ np.array([*DATA["masses"][n][1:], 1.0]))[:3]) for n, k in where.items() if k >= i]
            weights.append((load, f["gripper_frame_link"][:3, 3]))
            out[j["name"]] = abs(sum(np.cross(p - here[:3, 3], pull * m) @ axis for m, p in weights)) / 1e4
    return out


def piece_faces(piece: dict) -> list[np.ndarray]:
    """Corners of each face, in order, in the link's frame. `reach` is how far the
    piece extends along each of the 26 directions to a cube's faces, edges and corners."""
    from scipy.optimize import linprog
    from scipy.spatial import HalfspaceIntersection

    ways = np.array([d for d in itertools.product((-1, 0, 1), repeat=3) if any(d)], float)
    ways /= np.linalg.norm(ways, axis=1)[:, None]
    reach = np.array(piece["reach"])
    middle = linprog([0, 0, 0, -1], A_ub=np.hstack([ways, np.ones((len(ways), 1))]), b_ub=reach,
                     bounds=[(None, None)] * 3 + [(0, None)]).x[:3]
    corners = HalfspaceIntersection(np.hstack([ways, -reach[:, None]]), middle).intersections
    keep: list[np.ndarray] = []
    for c in corners:
        if not any(np.linalg.norm(c - k) < 1e-4 for k in keep):
            keep.append(c)
    corners = np.array(keep)
    place = np.array(piece["frame"])
    out = []
    for way, far in zip(ways, reach):
        on = corners[np.abs(corners @ way - far) < 1e-4]
        if len(on) < 3:
            continue
        on = on - np.outer(on @ way - far, way)          # exactly flat
        mid = on.mean(0)
        u = on[0] - mid
        v = np.cross(way, u)
        on = on[np.argsort(np.arctan2((on - mid) @ v, (on - mid) @ u))]
        out.append(on @ place[:3, :3].T + place[:3, 3])
    return out


def solids(pose: dict[str, float], at: tuple[float, float, float]) -> dict:
    """Part id -> its pieces, as one shape."""
    import cadquery as cq
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing

    f = links(pose, at)
    out: dict[str, list] = {}
    for piece in DATA["pieces"]:
        place = f[piece["link"]]
        name = SERVO[piece["link"]] if piece["part"] == "servo" else {
            "camera_mount": "wrist_camera_mount", "camera": "wrist_camera"}.get(piece["part"], "so101_" + piece["part"])
        sew = BRepBuilderAPI_Sewing(0.001)
        for face in piece_faces(piece):
            wire = cq.Wire.makePolygon([cq.Vector(*(place[:3, :3] @ p + place[:3, 3])) for p in face], close=True)
            sew.Add(cq.Face.makeFromWires(wire).wrapped)
        sew.Perform()
        solid = cq.Solid.makeSolid(cq.Shape.cast(sew.SewedShape()))
        out.setdefault(name, []).append(solid)
    return {n: (s[0] if len(s) == 1 else cq.Compound.makeCompound(s)) for n, s in out.items()}
