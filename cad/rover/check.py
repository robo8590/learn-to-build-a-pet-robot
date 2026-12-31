"""Checks on the rover's printed parts and reserved boxes, between and under the
plates. Bought parts are plain blocks (VERIFY).

    python cad/make.py rover check

The functions that take `parts` run here with the rover alone. robot/check.py runs
rooms(), drivers() and charging() once more with the pod and the arm on it.
"""

from __future__ import annotations

import itertools
import math

import cadquery as cq
import numpy as np

import rover.model as M
import rover.params as P
import rover.parts as RP
import rover.plates as G
from common import plastic
from common.checks import TOUCH, check_plastic, compound, ready, result, rod, summary
from common.shapes import box
from common.tubes import length
from rover.cables import charge_lead_line


def boxes_apart(a: cq.Shape, b: cq.Shape) -> bool:
    p, q = a.BoundingBox(), b.BoundingBox()
    return any(getattr(p, k + "min") >= getattr(q, k + "max") or getattr(q, k + "min") >= getattr(p, k + "max") for k in "xyz")


def hits(shape: cq.Shape, others: dict[str, cq.Shape], skip=()) -> list[str]:
    return [n for n, s in others.items() if n not in skip and not boxes_apart(shape, s) and shape.intersect(s).Volume() > TOUCH]


def lower(parts: dict[str, cq.Shape]) -> dict[str, cq.Shape]:
    """What is under the upper plate."""
    return {n: s for n, s in parts.items() if s.BoundingBox().zmin < P.UPPER_Z - 0.1 and not n.startswith("upper_plate")}


def between(parts: dict[str, cq.Shape]) -> None:
    low = lower(parts)
    drive = ("bracket", "motor_F", "motor_R", "shaft", "coupling", "hub_", "wheel")
    print("Parts between and under the plates")
    bad = [f"{a} and {b}" for a, b in itertools.combinations(low, 2)
           if not (a.startswith(drive) and b.startswith(drive)) and not boxes_apart(low[a], low[b]) and low[a].intersect(low[b]).Volume() > TOUCH]
    result(not bad, f"{len(low)} parts, none in another" + (": " + "; ".join(bad) if bad else ""))
    names = list(RP.PRINTED)
    solids = {n: RP.PRINTED[n]() for n in names}
    result(all(s.isValid() and len(s.Solids()) == 1 for s in solids.values()), f"{len(names)} printed parts are each one sound solid")
    top = max(s.BoundingBox().zmax for n, s in low.items() if not n.startswith(("standoff", "wheel")))
    result(top <= P.UPPER_Z - 5.0, f"the highest part between the plates leaves {P.UPPER_Z - top:.1f} to the upper plate")


def screws(parts: dict[str, cq.Shape]) -> None:
    low = lower(parts)
    print("Screws from below")
    hub = {"rover_hub", "rover_hub_tray"}
    for what in dict.fromkeys(h[2] for h in P.ROVER_HOLES):
        bad, count = [], 0
        for x, y, w in P.ROVER_HOLES:
            if w != what and not (what == "hub tray" and (x, y) in P.HUB_SCREWS):
                continue
            count += 1
            under = (x, y) in P.HUB_SCREWS
            seat = P.BASE_Z - (P.HUB_TRAY[1] if under else 0.0)
            tool = rod(6.0, (x, y, seat - 0.05), (0, 0, -1), 80.0)
            # The hub and its tray go on last, so they may be in the way of the others.
            bad += [f"({x:g}, {y:g}) driver hits {n}" for n in hits(tool, low, skip=() if under else hub)]
            thread = rod(3.3, (x, y, seat), (0, 0, 1), 10.0 if under else 6.0)
            bad += [f"({x:g}, {y:g}) thread hits {n}" for n in hits(thread, low)]
            # The insert's hole: free in the middle, and plastic all round it.
            hole = rod(P.M3_INSERT_D - 0.1, (x, y, P.BASE_TOP_Z), (0, 0, 1), P.M3_INSERT_DEPTH)
            bad += [f"({x:g}, {y:g}) insert hole is not above the plate's hole: {n}" for n in hits(hole, low)]
            room = rod(P.M3_INSERT_D + 2 * P.INSERT_WALL, (x, y, P.BASE_TOP_Z + 0.01), (0, 0, 1), P.M3_INSERT_DEPTH)
            full = max((plastic.ring(s, P.M3_INSERT_D, np.array([x, y, P.BASE_TOP_Z]), np.array([0.0, 0.0, 1.0]), P.M3_INSERT_DEPTH, P.INSERT_WALL)
                        for s in low.values() if not boxes_apart(room, s)), default=0.0)
            if full < 0.9:
                bad.append(f"({x:g}, {y:g}) has plastic round only {100 * full:.0f}% of its insert, {P.INSERT_WALL:g} thick")
        result(not bad, f"{what}: {count} screws" + (" -- " + "; ".join(bad) if bad else ""))
    bad = []
    for x, y in P.DOCK_COVER_SCREWS:
        bad += hits(rod(6.0, (x, y, P.DOCK_HOUSING[2] - 0.05), (0, 0, -1), 60.0), low)
    result(not bad, "dock_cover: 2 screws" + "".join(bad))

    feet = compound(s for n, s in low.items() if n.startswith("bracket"))
    stray = [q for q in G.bracket_holes() if rod(3.3, (*q, P.BASE_Z - 5.0), (0, 0, 1), 10.0).intersect(compound([low["base_plate"], feet])).Volume() > TOUCH]
    result(not stray, f"motor brackets: {len(G.bracket_holes())} screws pass the plate's slots and the brackets' own holes" + (f" -- not at {stray}" if stray else ""))
    stray = [q for q in P.STANDOFF_POS for z, t, n in ((P.BASE_Z, P.PLATE_T, "base_plate"), (P.UPPER_Z, P.UPPER_T, "upper_plate"))
             if rod(3.3, (*q, z - 1.0), (0, 0, 1), t + 2.0).intersect(parts[n]).Volume() > TOUCH]
    result(not stray, "deck standoffs: 8 screws pass both plates" + (f" -- not at {stray}" if stray else ""))


def prints() -> None:
    print("Printed parts as solids")
    for n, make in RP.PRINTED.items():
        check_plastic(n, make(), (P.DOCK_FACE_OUTER_X, P.FRONT_LABEL[2]) if n == "dock_bracket" else None)


def rooms(parts: dict[str, cq.Shape]) -> None:
    low = lower(parts)
    print("Room for hands and plugs")
    for x, y in P.POD_BASE_BOLTS:
        s = 1 if y > 0 else -1
        lane = box(x - 11.0, x + 9.0, *sorted((y - s * 9.0, s * P.UPPER_W / 2.0)), 106.5, P.UPPER_Z - 0.1)
        got = hits(lane, low)
        result(not got, f"thumb screw at {x:g}, {y:g}: a free lane from the side, 20 wide and {P.UPPER_Z - 106.5:g} high" + (" -- " + ", ".join(got) if got else ""))
    x0, x1, y0, _y1, z0, z1 = P.HUB_ROOM
    got = hits(box(x0, x1, y0 - P.HUB_PLUGS, y0 - P.HUB_TRAY[0], z0 + 2.0, z1), low)
    result(not got, f"rover hub: {P.HUB_PLUGS:g} for its plugs" + (" -- " + ", ".join(got) if got else ""))
    result(z0 - P.HUB_TRAY[0] >= 20.0, f"lowest printed part: {z0 - P.HUB_TRAY[0]:g} above the floor")
    x0, x1, y0, y1, _, z1 = P.FUSE_ROOM
    got = hits(box(x0, x1, y0, y1, z1, min(z1 + P.FUSE_CAP, P.UPPER_Z) - 0.1), low)
    result(not got and z1 + P.FUSE_CAP <= P.UPPER_Z, f"fuse caps: {P.FUSE_CAP:g} free above them" + (" -- " + ", ".join(got) if got else ""))
    got = hits(box(*P.ESP32_PLUG_ROOM), low)
    result(not got, "ESP32's USB plug has its room" + (" -- " + ", ".join(got) if got else ""))
    for side, (x0, x1, y0, y1, z0, z1) in P.LEVER_ROOMS.items():
        got = hits(box(x1, x1 + P.LEVER_WIRES, y0, y1, z0 + 8.0, z1), low)
        result(not got, f"lever connectors {side}: {P.LEVER_WIRES:g} for their wires" + (" -- " + ", ".join(got) if got else ""))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * P.WHEELBASE / 2.0, sy * P.MOTOR_WIRE_SLOT_Y[sx]
            w, d = P.MOTOR_WIRE_SLOT
            got = hits(box(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, P.BASE_Z, P.BASE_TOP_Z + 4.0), low, skip=("base_plate",))
            result(not got, f"motor cable slot {P.corner_label(sx, sy)} is open" + (" -- " + ", ".join(got) if got else ""))
    for x, y in P.CABLE_HOLE_POS:
        got = hits(rod(P.CABLE_HOLE_D, (x, y, P.BASE_Z - 3), (0, 0, 1), 20.0), low, skip=("base_plate",))
        result(not got, f"cable hole at {x:g}, {y:g} is open" + (" -- " + ", ".join(got) if got else ""))

    face, _, z, d = P.ESTOP_BUTTON
    x, half = P.ESTOP_GUARD_X, P.ESTOP_BRACKET[0]
    inside = 2.0 * (half - P.ESTOP_BRACKET[3])
    got = hits(box(x - 60.0, face - 0.1, -inside / 2.0 + 0.1, inside / 2.0 - 0.1, z - d / 2.0, z + d / 2.0), parts)
    result(not got and x < face and inside >= 90.0, f"stop button: {inside:g} between the guards for a palm, and a wall stops {face - x:g} before the button" + (" -- " + ", ".join(got) if got else ""))


def drivers(parts: dict[str, cq.Shape]) -> None:
    low = lower(parts)
    print("Motor drivers, heat sink down (sizes estimated, VERIFY)")
    sink, _, _, bend = P.BTS_STACK
    for c in ("FL", "FR", "RL", "RR"):
        b = parts[f"bts7960_{c}"].BoundingBox()
        floor = min(b.zmin - (P.BASE_TOP_Z + P.M3_INSERT_DEPTH) if c[0] == "R" else P.ROVER_DECK_T, P.ROVER_DECK_T)
        metal = compound(s for n, s in low.items() if n.startswith(("standoff", "bracket", "base_plate", "motor_", "estop_switch")))
        air = box(b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmin + sink).distance(metal)
        result(floor >= P.BTS_SKIN and air >= 3.0, f"{c}: {floor:.1f} of plastic under the heat sink, {air:.1f} to bare metal")
        long, wide = P.BTS_HEADER_ROOM
        x0 = b.xmax - long if c[0] == "F" else b.xmin
        wires = box(x0, x0 + long, b.center.y - wide / 2, b.center.y + wide / 2, b.zmax, b.zmax + bend)
        near = min((wires.distance(s), n) for n, s in parts.items() if n in ("upper_plate", "arm_nut_frame"))
        result(near[0] >= 1.5, f"{c}: its plugs bend at Z {b.zmax + bend:.1f}, {near[0]:.1f} under {near[1]}; parts end at {b.zmax:.1f}")


def charging(parts: dict[str, cq.Shape]) -> None:
    print("Charging at the front")
    metal = compound(s for n, s in parts.items() if n in ("base_plate", "upper_plate") or n.startswith(("motor_F", "bracket_F")))
    for n in ("charge_plug", "pod_front_socket"):
        gap = parts[n].distance(metal)
        result(gap >= 3.0, f"{n} to the metal of the robot: {gap:.1f}, with printed plastic between")
    face, (sy, sz, sd, _) = P.DOCK_FACE_OUTER_X, P.FRONT_SOCKET
    apart = sz - sd / 2.0 - P.CHARGE_PLUG_Z - P.CHARGE_PLUG[1] / 2.0
    result(apart >= 12.0, f"between the two sockets: {apart:.1f}")
    ahead = box(face + 0.1, face + 40.0, -P.DOCK_FACE_W / 2.0, P.DOCK_FACE_W / 2.0, P.CHARGE_PLUG_Z - 9.0, sz + 9.0)
    got = hits(ahead, parts)
    result(not got, f"40 free in front of both, {P.DOCK_FACE_W:g} wide" + (" -- " + ", ".join(got) if got else ""))
    line = charge_lead_line()
    edge = cq.Edge.makeSpline([cq.Vector(*p) for p in np.vstack([line[:-2:3], line[-1:]])])
    half = P.CHARGE_LEAD[0] / 2.0
    near = min((s.distance(edge) - half, n) for n, s in parts.items() if n not in ("dock_bracket", "pod_front_socket", "pod_charge_cap", "pod_base_shell", "upper_plate"))
    result(near[0] >= 2.0, f"the pod's charging lead under the upper plate, {P.CHARGE_LEAD[0]:g} thick: smallest gap {near[0]:.1f}, {near[1]}; {length(np.array(line)):.0f} long between its plugs")
    x, y = P.CHARGE_LEAD_SLOT[:2]
    side = parts["upper_plate"].distance(edge) - half
    plug = parts["upper_plate"].distance(rod(P.CHARGE_LEAD[1], (x, y, P.UPPER_Z - 5.0), (0, 0, 1), P.UPPER_T + 10.0))
    result(min(side, plug) >= 1.0, f"its slot in the upper plate: {side:.1f} beside the lead, {plug:.1f} beside its plug, {P.CHARGE_LEAD[1]:g} across")
    hot = min(parts[n].distance(edge) - half for n in parts if n.startswith("bts7960"))
    result(hot >= 4.9, f"it stays away from the motor drivers' heat sinks: {hot:.1f}")
    under = [p for p in line if p[2] < P.UPPER_Z and math.dist(p[:2], P.CHARGE_LEAD_SLOT[:2]) > 14.0]
    clear = P.UPPER_Z - max(p[2] for p in under) - half
    result(clear >= 2.0, f"it hangs {clear:.1f} below the upper plate, with clips that are at least so thick")


def plates() -> None:
    print("Plates")
    for p in G.plates():
        cuts = [*p.holes, *p.slots]
        edge = min(G.edge_room(p, f) for f in cuts)
        least = min(G.metal_between(f, g) for f, g in itertools.combinations(cuts, 2))
        result(min(edge, least) >= G.EDGE, f"{p.name} plate: least metal to the edge {edge:.1f}, between two cut-outs {least:.1f}; its holes match the parts they carry")


def main(quick: bool = False) -> int:
    findings = P.check() + G.lint()
    bad = any("FAIL" in line for line in findings)
    parts = {} if bad else {n: s for n, s, _ in M.parts()}
    if not ready(findings, list(parts), P.PART_BY_ID):
        return 1
    between(parts)
    screws(parts)
    prints()
    rooms(parts)
    drivers(parts)
    charging(parts)
    plates()
    return summary()
