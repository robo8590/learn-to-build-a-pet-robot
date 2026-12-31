"""Checks between the pod, the rover and the arm: what stands on what, the moving
display against the parked arm and the rover, screws from one to the other, tipping.

    python cad/make.py robot check            everything
    python cad/make.py robot check --quick    fewer steps while moving

Each part by itself is checked by pod/check.py, rover/check.py and arm/check.py.
`make.py all check` runs all four.
"""

from __future__ import annotations

import itertools
import math

import cadquery as cq
import numpy as np
import vtk

import arm.model
import arm.parts as AP
import pod.model
import pod.parts as R
import robot.model as M
import robot.params as P
import rover.check
import rover.plates as G
from arm import so101
from common.checks import MIN_ARM_GAP, TOUCH, STATE, beside, boxed, compound, least, nut_prism, ready, result, rod, show, summary, workers
from common.shapes import box, cyl
from pod.checks.cables import loop_pans
from pod.checks.groups import MAST, MIC_HEAD, TILTS
from pod.checks.movement import against
from pod.checks.overlaps import overlapping
from pod.checks.ropes import pan_ropes
from pod.checks.screws import drive

BETWEEN = {"rover_battery", "estop_switch", "motor_relay_1", "motor_relay_2", "fuse_holder_1", "fuse_holder_2",
           "fuse_holder_3", "fuse_holder_4"}          # the high boxes between the plates


def load() -> dict:
    parts = {n: s for n, s, _ in M.parts()}
    return {"parts": parts, "pod": {n for n, _, _ in pod.model.parts()}, "arm": {n for n, _, _ in arm.model.parts()}}


def is_arm(name: str) -> bool:
    """The arm itself, not our parts for it."""
    return name.startswith(("so101_", "wrist_camera", "arm_servo_")) and name != "arm_servo_adapter"


def check_overlaps() -> None:
    parts, its = STATE["parts"], STATE["pod"]
    print("Overlaps between pod, rover and arm, standing still (display ahead, arm parked)")
    owner = {n: "pod" if n in its else "arm" if n in STATE["arm"] else "rover" for n in parts}
    clean = overlapping(parts, [(a, b) for a, b in itertools.combinations(parts, 2) if owner[a] != owner[b] or "arm_nut_frame" in (a, b)])
    result(True, f"{clean} neighbouring pairs do not overlap")


def check_pod_on_rover() -> None:
    """The pod on the plate: bolts, microphone head, Wi-Fi mast."""
    print("The pod on the rover")
    parts, its = STATE["parts"], STATE["pod"]
    # Rover bolts: room below the upper plate for the head and a spanner.
    near = compound(s for n, s in parts.items() if n != "upper_plate" and not n.startswith("pod_"))
    room = []
    for wx, wy in P.POD_BASE_BOLTS:
        head = cyl(16.0, P.UPPER_Z - 10.0, P.UPPER_Z, wx, wy)
        room.append(near.intersect(head).Volume())
    result(max(room) <= TOUCH, f"{len(room)} rover bolts: 16 across and 10 high is free below the upper plate, for a thumb screw's head")
    others = compound(s for n, s in parts.items() if n not in its)
    head = compound(parts[n] for n in MIC_HEAD)
    gap = head.distance(others)
    hit = max(head.translate(cq.Vector(0, 0, h)).intersect(others).Volume() for h in (0.5, 3.0, 8.0, 15.0, 30.0))
    result(gap >= 3.0 and hit <= TOUCH, f"microphone head to the rover and the arm: {gap:.1f}; it still lifts straight off")
    mast = compound(parts[n] for n in MAST)
    b = mast.BoundingBox()
    wheel = P.TRACK / 2.0 + P.WHEEL_WIDTH / 2.0
    result(-b.ymin <= wheel, f"Wi-Fi mast reaches y {b.ymin:.1f}; the wheels reach {-wheel:.1f}")
    print(f"  note  it reaches x {b.xmin:.0f}, {-P.PLATE_L / 2.0 - b.xmin:.0f} behind the plates")
    rest = compound(s for n, s in parts.items() if n not in its and not is_arm(n))
    result(rest.distance(mast) >= 5.0, f"mast to the rover: smallest gap {rest.distance(mast):.0f}")
    parked = compound(s for n, s in parts.items() if is_arm(n))
    result(parked.distance(mast) >= MIN_ARM_GAP, f"mast to the parked arm: {parked.distance(mast):.0f}")


def check_movement(parts: dict[str, cq.Shape], its: set[str], quick: bool) -> None:
    print("The moving display, on the rover")
    against(quick, {"parked arm": tuple(n for n in parts if is_arm(n)), "the rover": tuple(n for n in parts if n not in its and not is_arm(n))})
    g = parts["pan_tower"].distance(compound(s for n, s in parts.items() if is_arm(n)))
    result(g >= MIN_ARM_GAP, f"pan tower against parked arm: gap {g:.1f}")


def check_pan_loop(quick: bool) -> None:
    """The cables' pan loop against everything that is not the pod."""
    parts, its = STATE["parts"], STATE["pod"]
    local = pod.model.from_pan_axis({n: s for n, s in parts.items() if n not in its})
    groups = {"parked arm": boxed(s for n, s in local.items() if is_arm(n)), "the rover": boxed(s for n, s in local.items() if not is_arm(n))}
    ropes = pan_ropes(loop_pans(quick))
    for name, solids in groups.items():
        d, p = min((least(solids, boxed([rope.edge()])), p) for p, rope in ropes.items())
        d -= P.CABLE_BUNDLE_D / 2.0
        result(d >= MIN_ARM_GAP, f"pan loop against {name}: smallest gap {d:.1f} at pan {p:g}")


def floor_view() -> None:
    """The floor ahead of the rover, seen by both depth lenses, pan 0, arm parked."""
    print("The camera's view of the floor")
    parts = STATE["parts"]
    x0 = R.deep(P.DEPTH_CAM_FRONT_D)

    def tree(names: list[str]) -> vtk.vtkOBBTree:
        points, cells = vtk.vtkPoints(), vtk.vtkCellArray()
        for n in names:
            verts, faces = parts[n].tessellate(0.5, 0.4)
            first = points.GetNumberOfPoints()
            for v in verts:
                points.InsertNextPoint(v.x, v.y, v.z)
            for f in faces:
                cells.InsertNextCell(3)
                for i in f:
                    cells.InsertCellPoint(first + i)
        data = vtk.vtkPolyData()
        data.SetPoints(points)
        data.SetPolys(cells)
        t = vtk.vtkOBBTree()
        t.SetDataSet(data)
        t.BuildLocator()
        return t

    still = [n for n in parts if n not in TILTS]
    arm = [n for n in still if is_arm(n)]
    blockers = {"arm": tree(arm), "rest": tree([n for n in still if n not in arm])}
    a, b = (math.tan(math.radians(f / 2.0)) for f in P.DEPTH_CAM_FOV)
    nose = P.PLATE_L / 2.0
    side = P.OUTER_W / 2.0
    for deg in (0.0, -15.0, P.DISPLAY_TILT_MECH_DOWN_DEG):
        t = math.radians(deg)

        def look(fx: float, fy: float, with_arm: bool) -> str:
            for y in P.DEPTH_CAM_IR_Y:
                dx, dz = P.rot_xz(x0 - P.DISPLAY_TILT_OFFSET_X, R.camera_mid(), deg)
                eye = (P.DISPLAY_TILT_AXIS_X + dx, y, P.DISPLAY_TILT_AXIS_Z + dz)
                gx, gy, gz = fx - eye[0], fy - eye[1], -eye[2]
                ahead, up = gx * math.cos(t) + gz * math.sin(t), -gx * math.sin(t) + gz * math.cos(t)
                if ahead <= 0 or abs(gy / ahead) > a or abs(up / ahead) > b:
                    return "view"
                for n, tr in blockers.items():
                    if (n != "arm" or with_arm) and tr.IntersectWithLine(eye, (fx, fy, 1.0), None, None):
                        return n
            return ""

        def nearest(ys: list[float], with_arm: bool) -> float | None:
            bad = [x for x in range(0, 3001, 20) if any(look(nose + x, y, with_arm) for y in ys)]
            return None if bad and bad[-1] >= 3000 else (bad[-1] + 20 if bad else 0)

        full = [side * k / 4.0 for k in range(-4, 5)]
        free, armed = nearest(full, False), nearest(full, True)
        grid = [look(nose + x, y, True) for x in range(0, 2001, 40) for y in full]
        text = lambda v: "never" if v is None else f"from {v} on"
        print(f"  note  tilt {deg:g}: floor ahead of the plates, over the rover's whole width, is seen {text(free)}; with the parked arm {text(armed)}; "
              f"the arm hides {100 * grid.count('arm') / len(grid):.0f}% of the first 2000")


def check_arm() -> None:
    """The arm on the rover: bolts, parked pose, loads, tipping."""
    parts = STATE["parts"]
    print("SO-ARM101 (official files, not owned yet: VERIFY)")
    plate, frame, pod = parts["upper_plate"], parts["arm_nut_frame"], parts["pod_base_shell"]
    hits = 0.0
    for x, y in P.POD_BASE_BOLTS:
        hits = max(hits, rod(4.0, (x, y, P.UPPER_Z - 3.0), (0, 0, 1), P.UPPER_T + 12.0).intersect(compound([plate, pod])).Volume())
    for x, y in P.ARM_DOCK_BOLTS:
        hits = max(hits, rod(4.0, (x, y, P.UPPER_TOP_Z), (0, 0, -1), 25.0 - P.SO101_BASE_SEAT).intersect(compound([plate, frame])).Volume(),
                   nut_prism(P.UPPER_Z - 3.2, 3.2, x, y).intersect(compound([plate, frame])).Volume())
    for x, y in P.ARM_FRAME_SCREWS:
        hits = max(hits, rod(3.0, (x, P.ARM_DOCK_Y + y, P.UPPER_TOP_Z), (0, 0, -1), P.UPPER_T).intersect(plate).Volume())
    result(hits <= TOUCH, "bolts of the pod, the arm and arm_nut_frame pass the plate; the arm's nuts lie against the metal")
    below = [parts[n] for n in parts if n in BETWEEN or n.startswith("bts7960")]
    ends = [rod(4.0, (x, y, P.UPPER_TOP_Z), (0, 0, -1), 25.0 - P.SO101_BASE_SEAT) for x, y in P.ARM_DOCK_BOLTS]
    gap = min(compound([frame] + ends).distance(s) for s in below)
    result(gap >= 3.0, f"nut frame and bolt ends to the boxes between the decks: {gap:.1f}")
    x0, x1, y0, y1 = P.POD_FLOOR_OPENING
    drop = box(x0 + P.POD_BASE_CENTRE_X, x1 + P.POD_BASE_CENTRE_X, y0, y1, P.UPPER_Z - 1, P.UPPER_TOP_Z + 1)
    result(drop.intersect(plate).Volume() <= TOUCH, "the opening in the pod's floor is open through the plate as well")
    lead = parts["so101_base"].distance(pod)
    result(lead >= 15.0, f"room for the arm's leads between its base and the pod: {lead:.0f}")

    pose, lim = P.SO101_PARK, so101.limits()
    spare = min(min(a - lim[n][0], lim[n][1] - a) for n, a in pose.items() if n != "gripper")
    result(spare >= 3.0, f"parked: every joint at least {spare:.0f} degrees inside its limits")
    still = so101.joint_loads(pose)
    g = P.ARM_BRAKE_G
    braked = {n: max(so101.joint_loads(pose, 0.0, d)[n] for d in ((g, 0), (-g, 0), (0, g), (0, -g))) for n in still}
    result(max(braked.values()) <= P.STS3215_RATED_KGCM / 2.0,
           f"parked: most loaded servo holds {max(still.values()):.1f} kg.cm, {max(braked.values()):.1f} while braking with {g:g} g "
           f"(rated {P.STS3215_RATED_KGCM:g})")
    arm = compound(s for n, s in parts.items() if is_arm(n))
    b = arm.BoundingBox()
    wheel = P.TRACK / 2.0 + P.WHEEL_WIDTH / 2.0
    result(max(-b.ymin, b.ymax) <= wheel and b.xmax <= P.DOCK_FACE_OUTER_X,
           f"parked: x up to {b.xmax:.0f}, y {b.ymin:.0f}..{b.ymax:.0f}, inside the wheels and behind the charging bracket; top {b.zmax:.0f}")
    out, wide, high = P.SO101_PARK_ROOM
    mx, mz, wall = P.POD_SWITCH[0] + P.POD_BASE_CENTRE_X, P.POD_SWITCH[1] + P.POD_BASE_BOTTOM_Z, P.POD_BASE_W / 2.0
    hand = box(mx - wide / 2, mx + wide / 2, wall, wall + out, mz - high / 2, mz + high / 2)
    result(arm.distance(hand) > 0.0, f"parked: a hand's room, {out:g} out from the pod's switch, is free; the arm is {arm.distance(hand):.0f} further")
    face, sy, sz, d = P.ESTOP_BUTTON
    hand = box(face - 60, face, sy - 50, sy + 50, sz - 40, sz + 40)
    print(f"  note  parked arm to a hand at the e-stop: {arm.distance(hand):.0f}")

    def rover(arm_pose: dict, load: float) -> tuple[float, float, float]:
        """(tips sideways, tips forward) in g, and the height of the centre of mass."""
        m, c = so101.centre_of_mass(arm_pose, so101.deck(), load)
        items = [(q[1], np.array(q[2:])) for q in P.MASS_EST] + [(m, c)]
        total = sum(q for q, _ in items)
        x, y, z = sum(q * p for q, p in items) / total
        return (P.TRACK / 2.0 - abs(y)) / z, (P.WHEELBASE / 2.0 - x) / z, z

    side, ahead, _ = rover(pose, 0.0)
    print(f"  note  rover with the arm parked (estimated masses): tips at {side:.2f} g sideways, {ahead:.2f} g when braking")
    # Not at the furthest reach: a little higher is worse, because the centre of mass rises too.
    far = [rover({"shoulder_pan": p, "shoulder_lift": q, "elbow_flex": -75.0, "wrist_flex": -4.0}, 250.0)
           for p in (-110, -100, -90, -80, -45, 0, 45, 80, 90, 100, 110) for q in range(30, 100, 3)]
    side, ahead = min(t[0] for t in far), min(t[1] for t in far)
    result(min(side, ahead) >= 0.25, f"rover standing, 250 g held far out (estimated masses): would tip at {side:.2f} g sideways, {ahead:.2f} g forward")


def check_arm_place() -> None:
    """The arm's box and socket on the upper plate, and its screws."""
    print("The arm's own parts on the upper plate")
    parts, rooms = STATE["parts"], AP.plug_rooms()
    adapter = AP.on_rover(AP.arm_adapter_box())
    top = max(s.BoundingBox().zmax for s in (AP.arm_adapter_box(), AP.arm_box_cover(), AP.arm_servo_adapter(), AP.arm_fuse()))
    placed = AP.on_rover(compound([AP.arm_adapter_box(), AP.arm_box_cover(), AP.arm_servo_adapter(), AP.arm_fuse(), AP.arm_joint(), rooms["USB-C plug, 30"]]))
    edge = placed.BoundingBox()
    result(edge.xmax <= P.UPPER_L / 2.0 - 3 and edge.ymin >= -P.UPPER_W / 2.0 + 3, f"it stays on the upper plate: X {edge.xmin:.0f} to {edge.xmax:.0f}, Y {edge.ymin:.0f} to {edge.ymax:.0f}")
    (hx, hy), = P.UPPER_CABLE_HOLE_POS
    gap = adapter.distance(rod(P.CABLE_HOLE_D, (hx, hy, P.UPPER_TOP_Z), (0, 0, 1), 60.0))
    result(gap >= 2.0, f"the cable pass beside it is open from above, {gap:.1f} away")
    pod = P.POD_BASE_CENTRE_X + P.POD_BASE_L / 2.0
    result(adapter.BoundingBox().xmin - pod >= 15.0, f"{adapter.BoundingBox().xmin - pod:.1f} to the pod in front of it, height {top:.0f}")
    result(any(abs(h.x - P.ARM_SOCKET_XY[0]) < 0.01 and abs(h.y - P.ARM_SOCKET_XY[1]) < 0.01 for h in G.upper_plate().holes), "the socket's screw uses a hole of the upper plate's grid")
    for c in ("FL", "FR", "RL", "RR"):
        bolts = [rod(4.0, (x, y, P.UPPER_TOP_Z), (0, 0, -1), 25.0 - P.SO101_BASE_SEAT) for x, y in P.ARM_DOCK_BOLTS]
        gap = min(s.distance(parts[f"bts7960_{c}"]) for s in [parts["arm_nut_frame"], *bolts])
        result(gap >= 3.0, f"motor driver {c}: {gap:.1f} to the arm's nut frame and bolts")
    # The arm's base is known only as an enclosing shape, so its own holes are not tested here.
    screws = [("arm to the rover's plate", (x, y, P.UPPER_TOP_Z + P.SO101_BASE_SEAT), (0, 0, 1), 25, 4, 7.0, 4, 0,
               ["upper_plate", "arm_nut_frame", "pod_base_shell", "pod_base_lid"]) for x, y in P.ARM_DOCK_BOLTS]
    screws += [("arm nut frame to the plate", (x, P.ARM_DOCK_Y + y, P.UPPER_TOP_Z), (0, 0, 1), 8, 3, 6.0, 0.1, 4.0,
                ["upper_plate", "arm_nut_frame", "pod_base_shell"]) for x, y in P.ARM_FRAME_SCREWS]
    places = drive(screws, parts)
    result(sum(s[2] for s in P.ARM_SCREWS[:places]) == len(screws), f"the first {places} lines of the arm's screw list match: {len(screws)} screws")


def rover_again() -> None:
    parts = STATE["parts"]
    print("The rover's rooms once more, now with the pod and the arm on it")
    rover.check.rooms(parts)
    rover.check.drivers(parts)
    rover.check.charging(parts)


def main(quick: bool = False) -> int:
    findings = P.check() + G.lint()
    bad = any("FAIL" in line for line in findings)
    state = {"parts": {}} if bad else load()
    if not ready(findings, list(state["parts"]), P.PART_BY_ID):
        return 1
    with workers(load):
        jobs = [beside(check_overlaps), beside(check_pod_on_rover), beside(check_pan_loop, quick), beside(floor_view), beside(check_arm),
                beside(check_arm_place), beside(rover_again)]
        show(jobs[0])
        show(jobs[1])
        check_movement(state["parts"], state["pod"], quick)
        for job in jobs[2:]:
            show(job)
    return summary()
