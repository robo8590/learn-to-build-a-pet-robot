"""Checks the pod's solids: fits, movement, cables, screws and tool access.

    .venv-cad/bin/python cad/check_pod.py          # full, several processes
    .venv-cad/bin/python cad/check_pod.py --quick  # coarse sweep

`params.check()` compares sizes; this compares the solids themselves. It exits
with an error if anything that should pass does not. Overlaps in parts that a
later round redesigns are listed as known, so they cannot be forgotten.
"""

from __future__ import annotations

import collections
import contextlib
import copy
import io
import itertools
import math
import multiprocessing
import os
import sys

import cadquery as cq
import numpy as np
from scipy.optimize import minimize

import geometry as G
import model as M
import params as P
import plastic
import pod_parts as R
import so101

V = cq.Vector
TOUCH = 0.01           # mm3: anything below this is contact, not overlap
MIN_GAP = 2.0          # mm: smallest gap allowed between parts that move past each other
THIN_AREA = 3.0        # mm2: smaller thin spots, such as the web between two screw heads, are only counted
INSERT_ASIDE = 0.1     # mm: from an insert hole's axis to its screw's
MIN_ARM_GAP = 10.0     # mm: smallest gap allowed to the parked arm

PAN_FIXED = {"pod_base_shell", "pod_base_lid", "pan_tower", "pan_tray", "dock_pin_1", "dock_pin_2",
             "sts3215_servo_8_display_pan", "pan_bearing_1", "pan_bearing_2", "cable_bar_1"}
PAN_TURNS = {"pan_hub", "pan_spacer", "pan_coupler", "display_mast", "sts3215_servo_7_display_tilt",
             "cable_bar_2"}
TILTS = {"vesa_bracket", "display_housing_back", "display_housing", "display_lcd", "display_cable_cover",
         "display_lcd_screen", "display_top_rail", "display_camera_adapter",
         "depth_camera_display", "depth_camera_cable"}

POD_INSIDE = {"pod_ups", "nvme_ssd", "pi5_board", "servo_bus_adapter", "speaker_driver",
              "pod_buck", "pod_cable_tray", "pod_middle_plate", "voice_board",
              "pod_usb_hub", "pod_hub_holder", "pod_inner_cover", "pod_cover_door",
              "pod_lever_connector_1", "pod_lever_connector_2",
              "pod_wire_joint_1", "pod_wire_joint_2", "pod_wire_joint_3"}
MIC_HEAD = {"mic_head_top", "mic_head_floor", "mic_array"}
POD_ON_LID = MIC_HEAD | {"pod_lid_collar"}         # these move with the lid
POD_OUTSIDE = {"pod_charge_cap", "wifi_mast_bracket", "wifi_mast_post", "wifi_adapter"}
UNDER_PLATE = {"arm_nut_frame", "rover_battery", "estop_switch", "motor_relay_1", "motor_relay_2", "fuse_holder_1", "fuse_holder_2",
               "fuse_holder_3", "fuse_holder_4"}

MAST = ("wifi_mast_bracket", "wifi_mast_post", "wifi_adapter")
MIN_MAST_GAP = 15.0    # mm: to the moving display, up to its stops

# Order of assembly inside, as far as tools need it: what goes in after each step.
COVERS = {"pod_inner_cover", "pod_cover_door"}
ON_TOP = COVERS | {"voice_board", "pod_usb_hub"}
HUB_LATER = ON_TOP | {"pod_hub_holder"}                      # after pod_middle_plate is screwed down
LATER = HUB_LATER | {"pod_cable_tray", "pod_middle_plate"}   # after the servo adapter

KNOWN: dict[frozenset, str] = {}

failures: list[str] = []
open_points: list[str] = []      # not proved either way by these checks


def result(ok: bool, text: str) -> None:
    print(("  ok    " if ok else "  FAIL  ") + text)
    if not ok:
        failures.append(text)


def open_point(text: str) -> None:
    print("  OPEN  " + text)
    open_points.append(text)


def compound(shapes) -> cq.Compound:
    return cq.Compound.makeCompound([s for shape in shapes for s in shape.Solids()])


# --------------------------------------------------------------------------
# Speed. A distance between two groups is the least distance between any of
# their solids. Solids are taken nearest box first; a box always encloses its
# solid, so once the next boxes are further apart than the best distance found,
# no later pair can be nearer. Every distance that counts is still measured on
# the exact solids. The poses are shared out over several processes.
def boxed(shapes) -> list[tuple]:
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    out = []
    for shape in shapes:
        for one in (shape.Solids() or shape.Edges()):
            box = Bnd_Box()
            BRepBndLib.Add_s(one.wrapped, box, False)      # from the exact surfaces, never smaller than the solid
            b = box.Get()
            out.append((one, np.array(b[:3]), np.array(b[3:])))
    return out


def least(a: list[tuple], b: list[tuple], limit: float = 1e9) -> float:
    """Exact if it is below `limit`; otherwise some value that is not below it."""
    pairs = []
    for i, (_, lo, hi) in enumerate(a):
        for j, (_, lo2, hi2) in enumerate(b):
            pairs.append((float(np.linalg.norm(np.maximum(np.maximum(lo - hi2, lo2 - hi), 0.0))), i, j))
    best = 1e9
    for apart, i, j in sorted(pairs):
        if apart >= min(best, limit):
            break
        best = min(best, a[i][0].distance(b[j][0]))
    return best


_POOL = None
_STATE: dict = {}


def start_worker() -> None:
    parts = {name: solid for name, solid, _ in M.parts(0.0)}
    local = {n: s.translate(V(-P.DISPLAY_MAST_X, 0, -P.POD_BASE_TOP_Z)) for n, s in parts.items()}
    _STATE.update(parts=parts, local=local, cache={})


def kept(key, make):
    """Built once in each process."""
    if key not in _STATE["cache"]:
        _STATE["cache"][key] = make()
    return _STATE["cache"][key]


def shared(function, jobs: list) -> list:
    """Results in the order of `jobs`."""
    return _POOL.map(function, jobs, chunksize=1)


def nearest_box(a: list[tuple], b: list[tuple]) -> float:
    return min(float(np.linalg.norm(np.maximum(np.maximum(lo - hi2, lo2 - hi), 0.0))) for _, lo, hi in a for _, lo2, hi2 in b)


def lowest(bound, measure, poses: list) -> tuple[float, int]:
    """The least distance over all poses, and which pose has it (the first, if
    several are equal). `bound(pose)` never exceeds the distance; poses are taken
    in its order, and one that cannot beat the best so far is not measured."""
    low = shared(bound, poses)
    order = sorted(range(len(poses)), key=lambda i: low[i])
    found: dict[int, float] = {}
    best = 1e9
    size = _POOL._processes
    while order and low[order[0]] < best + 1e-6:
        now, order = order[:size], order[size:]
        for i, d in zip(now, shared(measure, [(poses[i], best + 1e-6) for i in now])):
            found[i] = d
            best = min(best, d)
    return min((d, i) for i, d in found.items())


def is_arm(name: str) -> bool:
    return name.startswith(("so101_", "wrist_camera", "arm_servo_")) and name != "arm_servo_adapter"


def boxes_touch(a: cq.Shape, b: cq.Shape, margin: float = 0.0) -> bool:
    p, q = a.BoundingBox(), b.BoundingBox()
    return (p.xmin <= q.xmax + margin and q.xmin <= p.xmax + margin
            and p.ymin <= q.ymax + margin and q.ymin <= p.ymax + margin
            and p.zmin <= q.zmax + margin and q.zmin <= p.zmax + margin)


# --------------------------------------------------------------------------
def check_static(parts: dict[str, cq.Shape]) -> None:
    print("Overlaps, standing still (display ahead, arm parked)")
    ours = PAN_FIXED | PAN_TURNS | TILTS | POD_INSIDE | POD_ON_LID | POD_OUTSIDE | UNDER_PLATE
    clean = 0
    for a, b in itertools.combinations(parts, 2):
        if not (a in ours or b in ours) or not boxes_touch(parts[a], parts[b]):
            continue
        vol = parts[a].intersect(parts[b]).Volume()
        if vol <= TOUCH:
            clean += 1
            continue
        known = KNOWN.get(frozenset((a, b)))
        if known:
            print(f"  known {a} x {b}: {vol / 1000:.2f} cm3, to fix in {known}")
        else:
            result(False, f"{a} x {b} overlap {vol / 1000:.3f} cm3")
    result(True, f"{clean} neighbouring pairs do not overlap")


def about_pan(shape: cq.Shape, deg: float) -> cq.Shape:
    x = P.DISPLAY_MAST_X
    return shape.rotate(V(x, 0, 0), V(x, 0, 1), deg)


def about_tilt(shape: cq.Shape, deg: float) -> cq.Shape:
    x, z = P.DISPLAY_TILT_AXIS_X, P.DISPLAY_TILT_AXIS_Z
    return shape.rotate(V(x, 0, z), V(x, 1, z), -deg)       # + looks up


def steps(lo: float, hi: float, step: float) -> list[float]:
    n = int(round((hi - lo) / step))
    return [lo + (hi - lo) * i / n for i in range(n + 1)]


STANDING = ("pod and tower", "parked arm", "rest of the rover")


def standing(name: str) -> list[tuple]:
    def names(n: str) -> bool:
        if name == "pod and tower":
            return n in PAN_FIXED
        return n not in PAN_FIXED | PAN_TURNS | TILTS and is_arm(n) == (name == "parked arm")
    return kept(name, lambda: boxed(s for n, s in _STATE["parts"].items() if names(n)))


def tilt_pose(t: float) -> tuple[float, float, float]:
    parts = _STATE["parts"]
    yoke = about_tilt(parts["vesa_bracket"], t)
    turning = compound(parts[n] for n in PAN_TURNS)
    return (yoke.intersect(turning).Volume(),
            least(boxed(about_tilt(parts[n], t) for n in TILTS if n != "vesa_bracket"), boxed([turning])),
            yoke.distance(parts["display_mast"]))


def pan_pose(p: float) -> tuple[float, float, float]:
    parts = _STATE["parts"]
    turning = about_pan(compound(parts[n] for n in PAN_TURNS), p)
    moved = boxed([turning])
    return (turning.intersect(compound(parts[n] for n in PAN_FIXED)).Volume(),
            least(moved, standing("parked arm")), least(moved, standing("rest of the rover")))


def moved_display(t: float, p: float) -> list[tuple]:
    return boxed(about_pan(about_tilt(_STATE["parts"][n], t), p) for n in TILTS)


def display_bound(pose: tuple) -> float:
    name, t, p = pose
    return nearest_box(moved_display(t, p), standing(name))


def display_gap(job: tuple) -> float:
    (name, t, p), limit = job
    return least(moved_display(t, p), standing(name), limit)


def check_sweep(parts: dict[str, cq.Shape], quick: bool) -> None:
    pans = steps(-P.DISPLAY_PAN_MECH_DEG, P.DISPLAY_PAN_MECH_DEG, 55.0 if quick else 10.0)
    tilts = steps(P.DISPLAY_TILT_MECH_DOWN_DEG, P.DISPLAY_TILT_MECH_UP_DEG, 25.0 if quick else 5.0)
    # Up to the hard stops as well: a hand can push it there.
    to_stops = [P.DISPLAY_TILT_STOP_DEG[0] + 0.3] + tilts + [P.DISPLAY_TILT_STOP_DEG[1] - 0.3]
    print(f"Movement: pan {pans[0]:g}..{pans[-1]:g} in {len(pans)} steps, "
          f"tilt {tilts[0]:g}..{tilts[-1]:g} in {len(tilts)} steps, and at the tilt stops")
    display = compound(parts[n] for n in TILTS if n != "vesa_bracket")

    # Tilting parts against the mast and cradle. The yoke touches the horns by
    # design, so it is tested for overlap and the rest for distance.
    found = shared(tilt_pose, to_stops)
    over = max(f[0] for f in found)
    worst = min((f[1], t) for f, t in zip(found, to_stops))
    result(over <= TOUCH, f"yoke against mast, cradle and tilt servo: overlap {over:.3f} mm3")
    result(worst[0] >= MIN_GAP, f"display against mast and cradle: smallest gap {worst[0]:.1f} at tilt {worst[1]:g}")
    yoke_gap = min((f[2], t) for f, t in zip(found, to_stops) if t in tilts)
    result(yoke_gap[0] >= 1.0, f"yoke against mast alone: smallest gap {yoke_gap[0]:.1f} at tilt {yoke_gap[1]:g}")

    # Turning parts against everything that stands still. The bearings, the
    # tray's servo and the coupler touch by design: overlap there, distance elsewhere.
    found = shared(pan_pose, pans)
    over = max(f[0] for f in found)
    result(over <= TOUCH, f"hub, mast and cradle against tower, bearings, servo and lid: overlap {over:.3f} mm3")
    for i, name in ((1, "parked arm"), (2, "rest of the rover")):
        g = min((f[i], p) for f, p in zip(found, pans))
        result(g[0] >= MIN_ARM_GAP, f"hub, mast and cradle against {name}: smallest gap {g[0]:.1f} at pan {g[1]:g}")
    g = compound([parts["pan_tower"]]).distance(compound(s for n, s in parts.items() if is_arm(n)))
    result(g >= MIN_ARM_GAP, f"pan tower against parked arm: gap {g:.1f}")

    best = {}
    for name in STANDING:
        poses = [(name, t, p) for t in to_stops for p in pans]
        d, i = lowest(display_bound, display_gap, poses)
        best[name] = (d, poses[i][2], poses[i][1])
    for name, (d, p, t) in best.items():
        result(d >= MIN_ARM_GAP, f"display and yoke against {name}: smallest gap {d:.1f} at pan {p:g}, tilt {t:g}")

    # Hard stop: free just before PAN_STOP_DEG, touching just after, both ways.
    hub, tower = parts["pan_hub"], parts["pan_tower"]
    for s in (-1, 1):
        free = about_pan(hub, s * (P.PAN_STOP_DEG - 1)).intersect(tower).Volume()
        hit = about_pan(hub, s * (P.PAN_STOP_DEG + 1)).intersect(tower).Volume()
        result(free <= TOUCH < hit, f"pan stop meets the hub lug at {s * P.PAN_STOP_DEG:g} degrees (within 1)")
    yoke, mast = parts["vesa_bracket"], parts["display_mast"]
    for s, stop in zip((-1, 1), P.DISPLAY_TILT_STOP_DEG):
        free = about_tilt(yoke, stop - 0.5 * s).intersect(mast).Volume()
        hit = about_tilt(yoke, stop + 0.5 * s).intersect(mast).Volume()
        early = about_tilt(display, stop + 0.5 * s).distance(mast)
        result(free <= TOUCH < hit and early > 1.0,
               f"tilt stop meets the yoke at {stop:g} degrees (within 0.5); the display itself still has {early:.1f}")


# --------------------------------------------------------------------------
def check_display() -> None:
    """The display module on its own: assembly, plugs, HDMI length, weight."""
    print("Display housing: assembly, room for plugs, HDMI length, weight")
    front, back, cover = (R.PRINTED[n]() for n in ("display_housing", "display_housing_back", "display_cable_cover"))
    lcd = R.display_lcd()
    hit = max(lcd.translate(V(-d, 0, 0)).intersect(front).Volume() for d in (0, 1, 2, 3, 4, 6, 8, 11, 14, 17, 20, 25))
    result(hit <= TOUCH, "the display goes straight in from behind")
    gap = back.distance(lcd)
    result(gap >= 1.0, f"back against the display's parts: smallest gap {gap:.1f}")

    slack = (P.DISPLAY_HOLE_D - 2.5) / 2.0          # M2.5 screws in the ears
    for size, most, way in zip(P.DISPLAY_GLASS, P.DISPLAY_GLASS_MAX, ("wide", "high")):
        room = (size - most) / 2.0 + P.HOUSING_GLASS_GAP
        result(room + slack - P.DISPLAY_GLASS_OFF >= P.HOUSING_GLASS_SPARE,
               f"glass up to {most:g} {way}: {room:.1f} free per side, {room + slack - P.DISPLAY_GLASS_OFF:.2f} if it sits "
               f"{P.DISPLAY_GLASS_OFF:g} off centre and the ear screws take up {slack:.2f}")

    def hits(name: str, box: tuple, things: dict) -> None:
        room = R.dbox(*box)
        bad = [n for n, s in things.items() if room.intersect(s).Volume() > TOUCH]
        result(not bad, f"room for {name}" + (" -- hits " + ", ".join(bad) if bad else ""))

    closed = {"housing": front, "back": back, "cable cover": cover}
    mid_u = sum(P.DISPLAY_HDMI[2:4]) / 2.0
    mid_d = sum(P.DISPLAY_HDMI[4:6]) / 2.0
    w, t, reach = P.PLUG_HDMI
    y = P.DISPLAY_HDMI[1]
    hits(f"the HDMI plug, {w:g} x {t:g}, {reach:g} beyond its socket",
         (mid_d - t / 2, mid_d + t / 2, y, y + reach, mid_u - w / 2, mid_u + w / 2), closed)
    hits("the same plug on its way in, cable cover off",
         (mid_d - t / 2, mid_d + t / 2, y, y + 60, mid_u - w / 2, mid_u + w / 2), {"housing": front, "back": back})
    hits("the HDMI cable, up to 6.5 thick, leaving to the rear",
         (mid_d, P.BAY_D[1] - P.BAY_WALL, P.DISPLAY_HOUSING_W / 2.0 + 1.0, y + reach, mid_u - 3.3, mid_u + 3.3), closed)
    gap = P.BAY_D[1] - P.BAY_WALL - P.DISPLAY_HOUSING_DEPTH
    result(gap >= 6.5, f"cables leave the bay toward the middle through a {gap:g} gap behind the back")
    mid_hdmi, hdmi_reach = mid_d, reach
    w, t, reach = P.PLUG_USB
    mid_d = sum(P.DISPLAY_USB_SIZE[1:]) / 2.0
    for (u, _, y), name in zip(P.DISPLAY_USB, ("power", "touch")):
        hits(f"the {name} plug, {reach:g} beyond its socket",
             (mid_d - t / 2, mid_d + t / 2, y, y + reach, u - w / 2, u + w / 2), closed)
        hits(f"the {name} lead leaving to the rear",
             (mid_d, P.BAY_D[1] - P.BAY_WALL, P.DISPLAY_HOUSING_W / 2.0 + 1.0, y + reach, u - 3.0, u + 3.0), closed)
    # The HDMI cable's length, along the middle of the bundle.
    pieces = {
        "in the pod": P.hdmi_pod_length(),
        "up to the tower clamp": P.PAN_CLAMP_STRAP_Z[1],
        "pan loop": P.CABLE_PAN_LOOP,
        "mast clamp": P.MAST_CLAMP_STRAP[0],
        "tilt loop": P.CABLE_TILT_LOOP,
        # straight behind the display into the cable cover, up, and round into the plug
        "behind the display to the plug": 2.0 * (P.DISPLAY_HDMI[1] + hdmi_reach) - P.DISPLAY_HOUSING_W / 2.0 - P.SLEEVE_FREE_Y + abs(mid_u - P.BAY_SLEEVE[1]) + P.BAY_SLEEVE[0] - mid_hdmi,
    }
    total = sum(pieces.values())
    spare = P.HDMI_CABLE_LENGTH - total
    result(spare >= P.POD_LID_SLACK, f"HDMI cable: route about {total:.0f}, so {P.HDMI_CABLE_LENGTH:g} leaves {spare:.0f} spare, of which "
           f"{P.POD_LID_SLACK:g} are for opening the lid: " + ", ".join(f"{k} {v:.0f}" for k, v in pieces.items()))
    x0, x1, y0, y1, z0, z1 = P.POD_TRAY
    r = (y1 - y0) / 2.0 - P.POD_TRAY_WALL[0] - P.HDMI_CABLE_D / 2.0
    layers = int((z1 - z0 - P.POD_TRAY_WALL[1]) / P.HDMI_CABLE_D)
    turn = P.hdmi_spare_turn()
    need = (spare + 200.0) / turn                       # a 1000 cable
    result(r >= P.HDMI_CABLE_BEND and need <= layers - 1,
           f"its spare fits in the cable tray: turns of {turn:.0f} with bends of {r:.0f}; an 800 cable needs {spare / turn:.1f}, "
           f"a 1000 one {need:.1f}, one on the other, {layers} fit")

    # Weight, solid PETG at 1.27: the values in params.py must not be lower.
    grams = [(R.PRINTED[n](), 1.27 / 1000.0) for n in (
        "display_housing", "display_housing_back", "display_cable_cover", "vesa_bracket", "display_top_rail",
        "display_camera_adapter")]
    parts = {n: s.translate(V(-P.DISPLAY_MAST_X, 0, -P.POD_BASE_TOP_Z)) for n, s, _ in M.display_mast_parts()
             if n == "depth_camera_display"}
    loads = [(s.Volume() * k, s.Center()) for s, k in grams]
    printed = sum(m for m, _ in loads)
    loads += [(P.DISPLAY_LOAD_MASS_G, V(R.deep(P.DISPLAY_T / 2.0), 0, P.DISPLAY_TILT_OFFSET_Z)),
              (P.DEPTH_CAM_MASS_G, parts["depth_camera_display"].Center())]
    total = sum(m for m, _ in loads) + P.DISPLAY_TILTING_EXTRA_G
    dx = sum(m * c.x for m, c in loads) / (total - P.DISPLAY_TILTING_EXTRA_G) - P.DISPLAY_TILT_OFFSET_X
    dz = sum(m * c.z for m, c in loads) / (total - P.DISPLAY_TILTING_EXTRA_G) - P.DISPLAY_TILT_OFFSET_Z
    result(printed <= P.DISPLAY_TILTING_PRINT_MASS_G + 1 and dx <= P.DISPLAY_TILTING_CG_DX + 0.5 and dz <= P.DISPLAY_TILTING_CG_DZ + 0.5,
           f"tilting weight: printed {printed:.0f} g, all {total:.0f} g, {dx:.1f} ahead and {dz:.1f} above the tilt axis; "
           f"params.py uses {P.DISPLAY_TILTING_PRINT_MASS_G:g}, {P.DISPLAY_TILTING_MASS_G:g}, {P.DISPLAY_TILTING_CG_DX:g}, {P.DISPLAY_TILTING_CG_DZ:g}")
    worst = P.display_tilt_torque_worst_kgcm()
    result(worst <= P.STS3215_RATED_KGCM / 2.0, f"tilt load {worst:.2f} kg.cm, {100 * worst / P.STS3215_RATED_KGCM:.0f}% of the servo's rated torque")


def hole_walls(part: cq.Shape) -> float:
    """Least plastic between two round holes that do not share an axis."""
    holes: dict[tuple, list[cq.Face]] = {}
    for f in part.Faces():
        if f.geomType() not in ("CYLINDER", "CONE"):
            continue
        g = f._geomAdaptor()
        line = (g.Cylinder() if f.geomType() == "CYLINDER" else g.Cone()).Axis()
        p, d = line.Location(), line.Direction()
        at, way = np.array([p.X(), p.Y(), p.Z()]), np.array([d.X(), d.Y(), d.Z()])
        way = way * (1 if way[np.argmax(abs(way))] > 0 else -1)
        foot = at - way * at.dot(way)
        holes.setdefault(tuple(np.round([*foot, *way], 2) + 0.0), []).append(f)
    groups = list(holes.values())
    return min(a.distance(b) for i, one in enumerate(groups) for two in groups[i + 1:] for a in one for b in two)


def check_camera(parts: dict[str, cq.Shape]) -> None:
    """The camera on its bracket: fit, socket, cable, view, and the floor it cannot see."""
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
    # The floor ahead of the rover, seen by both depth lenses, pan 0, arm parked.
    import vtk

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
                dx, dz = P._rot_xz(x0 - P.DISPLAY_TILT_OFFSET_X, R.camera_mid(), deg)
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


def check_mast(parts: dict[str, cq.Shape], quick: bool) -> None:
    """The Wi-Fi mast: distance to everything that moves, reach, load, tipping."""
    print("Wi-Fi mast")
    mast = compound(parts[n] for n in MAST)
    boxes = outline_points(dense=True, room=True)
    down, up = P.DISPLAY_TILT_STOP_DEG
    pans = np.arange(-P.PAN_STOP_DEG, P.PAN_STOP_DEG + 0.1, 4.0 if quick else 1.0)
    # Mast as boxes in its own frame, a little larger than the parts.
    r0, t0, t1, z0, z1 = P.WIFI_POST
    a, w, h = P.WIFI_SIZE
    pt, pw, p0, p1 = P.WIFI_PLATE
    back = -a / 2.0 - 1.0 - pt
    solids = {"post": (r0, back + pt, t0, t1, z0, z1 + 12.0), "plate": (back, back + pt + 1.0 + P.WIFI_LIP[1], -pw / 2, pw / 2, p0, p1),
              "cable's room": (r0, P.WIFI_TUBE[0] + P.WIFI_TUBE[2], t0, P.WIFI_TUBE[1], P.WIFI_TUBE[3], P.WIFI_TUBE[4]),
              "adapter": (-a / 2, a / 2, -w / 2, w / 2, P.WIFI_MAST_Z, P.WIFI_MAST_Z + h)}
    ax = P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X
    c = np.array(P.WIFI_MAST_XY) - (ax, 0.0)
    out = c / np.hypot(*c)
    side = np.array([-out[1], out[0]])
    q = np.array(boxes)
    best = {n: (1e9, 0.0, 0.0) for n in solids}
    for t in np.arange(down, up + 0.01, 4.0 if quick else 1.0):
        cs, sn = math.cos(math.radians(t)), math.sin(math.radians(t))
        dx = q[:, 0] - P.DISPLAY_TILT_OFFSET_X
        x = P.DISPLAY_TILT_OFFSET_X + dx * cs - q[:, 2] * sn
        z = P.POD_BASE_H + P.DISPLAY_TILT_OFFSET_Z + dx * sn + q[:, 2] * cs
        for p in pans:
            cp, sp = math.cos(math.radians(p)), math.sin(math.radians(p))
            xy = np.stack([x * cp - q[:, 1] * sp, x * sp + q[:, 1] * cp], 1) - c
            r, s = xy @ out, xy @ side
            for n, (a0, a1, b0, b1, c0, c1) in solids.items():
                far = np.maximum(np.maximum(a0 - r, r - a1), 0) ** 2 + np.maximum(np.maximum(b0 - s, s - b1), 0) ** 2 \
                    + np.maximum(np.maximum(c0 - z, z - c1), 0) ** 2
                d = math.sqrt(far.min())
                if d < best[n][0]:
                    best[n] = (d, t, p)
    for n, (d, t, p) in best.items():
        result(d >= MIN_MAST_GAP, f"moving display to the {n}: smallest gap {d:.1f} at tilt {t:.0f}, pan {p:.0f}; want {MIN_MAST_GAP:g}")
    b = mast.BoundingBox()
    wheel = P.TRACK / 2.0 + P.WHEEL_WIDTH / 2.0
    result(-b.ymin <= wheel, f"mast reaches y {b.ymin:.1f}; the wheels reach {-wheel:.1f}")
    print(f"  note  it reaches x {b.xmin:.0f}, {-P.PLATE_L / 2.0 - b.xmin:.0f} behind the plates")
    rover = compound(s for n, s in parts.items() if n not in PAN_FIXED | PAN_TURNS | TILTS | POD_INSIDE | POD_ON_LID | POD_OUTSIDE and not is_arm(n))
    result(rover.distance(mast) >= 5.0, f"mast to the rover: smallest gap {rover.distance(mast):.0f}")
    arm = compound(s for n, s in parts.items() if is_arm(n))
    result(arm.distance(mast) >= MIN_ARM_GAP, f"mast to the parked arm: {arm.distance(mast):.0f}")
    # The post on its bracket, and the nuts.
    def straight(shape: cq.Shape) -> cq.Shape:
        return R.mast_straight(shape).Solids()[0]
    post = straight(R.PRINTED["wifi_mast_post"]())
    bracket = straight(R.PRINTED["wifi_mast_bracket"]())
    result(bracket.intersect(post).Volume() <= TOUCH, f"the post fits its bracket: overlap {bracket.intersect(post).Volume():.3f} mm3")
    face, t0, t1, _, _ = P.WIFI_POST
    x, mid = face - P.WIFI_NUT[2] - P.WIFI_NUT[1] + 0.2, (t0 + t1) / 2.0
    ok = True
    for z in P.WIFI_POST_SCREW_Z:
        for away in (0.0, 5.0, 10.0, 20.0):
            r = 5.5 / math.sqrt(3)
            wire = cq.Wire.makePolygon([V(x, mid + away + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in range(0, 360, 60)], close=True)
            nut = cq.Solid.extrudeLinear(wire, [], V(2.4, 0, 0))
            ok = ok and nut.intersect(bracket).Volume() <= TOUCH
    result(ok, "steel M3 nuts slide in from the side")


def check_arm(parts: dict[str, cq.Shape]) -> None:
    """The arm on the rover: bolts, parked pose, loads, tipping."""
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
    below = [parts[n] for n in parts if n in UNDER_PLATE - {"arm_nut_frame"} or n.startswith("bts7960")]
    ends = [rod(4.0, (x, y, P.UPPER_TOP_Z), (0, 0, -1), 25.0 - P.SO101_BASE_SEAT) for x, y in P.ARM_DOCK_BOLTS]
    gap = min(compound([frame] + ends).distance(s) for s in below)
    result(gap >= 3.0, f"nut frame and bolt ends to the boxes between the decks: {gap:.1f}")
    x0, x1, y0, y1, _, _ = P.pod_keepouts()["cable drop"]
    drop = R.box(x0 + P.POD_BASE_CENTRE_X, x1 + P.POD_BASE_CENTRE_X, y0, y1, P.UPPER_Z - 1, P.UPPER_TOP_Z + 1)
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
    hand = R.box(mx - wide / 2, mx + wide / 2, wall, wall + out, mz - high / 2, mz + high / 2)
    result(arm.distance(hand) > 0.0, f"parked: a hand's room, {out:g} out from the pod's switch, is free; the arm is {arm.distance(hand):.0f} further")
    face, sy, sz, d = P.ESTOP_BUTTON
    hand = R.box(face - 60, face, sy - 50, sy + 50, sz - 40, sz + 40)
    print(f"  note  parked arm to a hand at the e-stop: {arm.distance(hand):.0f}")

    def rover(arm_pose: dict, load: float) -> tuple[float, float, float]:
        """(tips sideways, tips forward) in g, and the height of the centre of mass."""
        m, c = so101.centre_of_mass(arm_pose, so101.deck(), load)
        items = [(q[1], np.array(q[2:])) for q in P.ROVER_MASS_EST] + [(m, c)]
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


def check_table() -> None:
    """The pod with its display, alone on a table: how far from tipping, at any pan."""
    print("Pod and display on a table (estimated masses, no foot)")
    fixed, turning = ("Pi", "Wi-Fi mast", "pod", "pod UPS", "voice board and hub", "microphone head"), ("camera and rail", "display", "display mast")
    mass = {n: (m, np.array([x - P.POD_BASE_CENTRE_X, y, z - P.POD_BASE_BOTTOM_Z])) for n, m, x, y, z in P.ROVER_MASS_EST}
    prints = {"pod": ("pod_base_shell", "pod_base_lid", "pod_middle_plate", "pod_inner_cover", "pod_cover_door", "pod_lid_collar", "pod_charge_cap", "pod_hub_holder",
                      "pod_cable_tray"), "display mast": ("pan_tower", "pan_tray", "pan_hub", "pan_spacer", "pan_coupler", "display_mast"), "Wi-Fi mast": ("wifi_mast_bracket", "wifi_mast_post")}
    for name, ids in prints.items():
        solid = sum(R.PRINTED[n]().Volume() for n in ids) * 1.27e-3
        result(0.0 <= mass[name][0] - solid <= 190.0, f"estimated mass of the {name}, {mass[name][0]:.0f} g, against its prints as solid PETG, {solid:.0f} g: {mass[name][0] - solid:.0f} for what is bought")
    axis = np.array([P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X, 0.0, 0.0])
    edges = ((np.array([1.0, 0, 0]), P.POD_BASE_L / 2.0, "front"), (np.array([-1.0, 0, 0]), P.POD_BASE_L / 2.0, "rear"),
             (np.array([0, 1.0, 0]), P.POD_BASE_W / 2.0, "left"), (np.array([0, -1.0, 0]), P.POD_BASE_W / 2.0, "right"))
    push_z = P.POD_BASE_H + P.DISPLAY_TOP_Z - P.POD_BASE_TOP_Z
    grams = sum(mass[n][0] for n in fixed + turning)
    worst = []
    for a in np.arange(-P.PAN_STOP_DEG, P.PAN_STOP_DEG + 1, 4.0):
        co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        turn = np.array([[co, -si, 0], [si, co, 0], [0, 0, 1.0]])
        items = [mass[n] for n in fixed] + [(mass[n][0], axis + turn @ (mass[n][1] - axis)) for n in turning]
        cg = sum(m * r for m, r in items) / grams
        for d, edge, name in edges:
            arms = [m * (edge - r @ d) for m, r in items]
            tip = -sum(v for v in arms if v < 0)
            worst.append((sum(v for v in arms if v > 0) / tip if tip > 0 else 99.0, edge - cg @ d, cg[2], a, name))
    ratio = min(worst)
    near = min(worst, key=lambda w: w[1])
    push = grams * 9.81e-3 * near[1] / push_z
    result(ratio[0] >= P.TIP_MARGIN, f"about {grams:.0f} g; holds at least {ratio[0]:.1f} times the tipping moment, any pan (worst: over the {ratio[4]} edge, pan {ratio[3]:.0f})")
    print(f"  note  centre of mass at least {near[1]:.0f} inside the {near[4]} edge, {near[2]:.0f} high: tips when tilted {math.degrees(math.atan2(near[1], near[2])):.0f} degrees, "
          f"or with a push of {push:.1f} N at the top of the display")


def back_edge() -> float:
    """Depth of the VESA bosses inside the back: the lowest things there."""
    return R.back_depth() - P.VESA_BOSS[1]


def swept_outline() -> None:
    """How far the moving display reaches from the pan axis, for parts that
    stand beside the pod (the Wi-Fi mast at the right rear corner)."""
    print("Display's reach from the pan axis, at every pan and tilt up to the stops (heights above the lid)")
    points = np.array([(dx - P.DISPLAY_TILT_OFFSET_X, dy, dz) for dx, dy, dz in outline_points()])
    down, up = P.DISPLAY_TILT_STOP_DEG
    right, left = {}, {}
    for t in np.arange(down, up + 0.01, 1.0):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        x = P.DISPLAY_TILT_OFFSET_X + points[:, 0] * c - points[:, 2] * s
        z = P.DISPLAY_TILT_OFFSET_Z + points[:, 0] * s + points[:, 2] * c
        far = np.hypot(x, points[:, 1])
        turn_by = np.degrees(np.arctan2(points[:, 1], x))
        for a, r, h in zip(turn_by, far, z):
            band = int(h // 20) * 20
            # the corner lies between 215 and 255 degrees; pan reaches +/-stop
            for ends, lo, hi in ((right, -145.0, -105.0), (left, 105.0, 145.0)):
                if a - P.PAN_STOP_DEG <= hi and a + P.PAN_STOP_DEG >= lo:
                    ends[band] = max(ends.get(band, 0.0), r)
    for name, ends in (("right rear", right), ("left rear", left)):
        print(f"  note  {name}: " + ", ".join(f"{b}-{b + 20}: {ends[b]:.0f}" for b in sorted(ends)))


def outline_points(dense: bool = False, room: bool = False) -> list[tuple[float, float, float]]:
    """Points on the display's outside: ahead of the pan axis, across, above the
    tilt axis. `dense` also puts points along the edges and faces across; `room`
    adds the space kept free for any other camera."""
    front = P.DISPLAY_TILT_OFFSET_X + P.VESA_STANDOFF_DX + P.DISPLAY_HOUSING_DEPTH
    hw, hh = P.DISPLAY_HOUSING_W / 2.0, P.DISPLAY_HOUSING_H / 2.0
    boxes = [(front - P.DISPLAY_HOUSING_DEPTH, front, -hw, hw, -hh, hh),
             (front - P.BAY_D[1], front - P.BAY_D[0], hw, P.BAY_Y1, *P.BAY_U)]
    if room:
        d0, d1, w, h = P.CAMERA_ROOM
        boxes.append((front - d1, front - d0, -w, w, hh, hh + h))
    for n, s, _ in M.display_mast_parts():
        if n in ("display_top_rail", "display_camera_adapter", "depth_camera_display", "depth_camera_cable"):
            b = s.BoundingBox()
            boxes.append((b.xmin - P.DISPLAY_MAST_X, b.xmax - P.DISPLAY_MAST_X, b.ymin, b.ymax,
                          b.zmin - P.DISPLAY_TILT_AXIS_Z, b.zmax - P.DISPLAY_TILT_AXIS_Z))
    out = []
    for x0, x1, y0, y1, z0, z1 in boxes:
        zs = np.linspace(z0, z1, max(2, int((z1 - z0) / 4)))
        ys = np.linspace(y0, y1, max(2, int((y1 - y0) / 6))) if dense else (y0, y1)
        out += [(x, y, z) for x in (x0, x1) for y in ys for z in zs]
    return out


# --------------------------------------------------------------------------
def nut_prism(z0: float, height: float, x: float, y: float) -> cq.Solid:
    """M4 nut, one corner pointing along x."""
    r = 7.0 / math.sqrt(3)
    wire = cq.Wire.makePolygon([V(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), z0)
                                for a in range(0, 360, 60)], close=True)
    return cq.Solid.extrudeLinear(wire, [], V(0, 0, height))


def check_head(local: dict[str, cq.Shape]) -> None:
    """The microphone head: holes open, quiet places, soft mounting, ribbon."""
    top, off = P.POD_BASE_H, P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X
    head, floor, ring, lid = (local[n] for n in ("mic_head_top", "mic_head_floor", "mic_array", "pod_base_lid"))
    holes = R.ring_at(P.MIC_ARRAY_SOUND)
    _, _, inside, up = R.head_heights()
    blocked = [h for h in holes if head.intersect(R.from_pod(R.cyl(1.0, inside - 5, up + 1, *h))).Volume() > TOUCH]
    result(not blocked, "4 sound holes are open: " + ", ".join(f"({x:.1f}, {y:.1f})" for x, y in holes) + " in the pod's frame")
    at = [cq.Vertex.makeVertex(x + off, y, up - top) for x, y in holes]
    far = {n: min(v.distance(local[n]) for v in at) for n in ("speaker_driver", "nvme_ssd", "wifi_adapter", "sts3215_servo_8_display_pan", "sts3215_servo_7_display_tilt")}
    print("  note  nearest sound hole to: " + ", ".join(f"{n} {d:.0f}" for n, d in far.items()))
    result(far["speaker_driver"] >= 80.0 and far["sts3215_servo_8_display_pan"] >= 50.0, "the holes are at least 80 from the speaker and 50 from the pan servo")
    gap = min(head.distance(lid), floor.distance(lid))
    result(gap >= 2.0, f"the head's plastic to the lid: {gap:.1f}, only tape, rubber and foam between them")
    gap = min(ring.distance(head), ring.distance(floor))
    result(0.1 <= gap, f"the round board in the head: {gap:.2f} to the plastic, held between foam rings and soft pads")
    x, y = P.HEAD_CORD[:2]
    pins = [R.from_pod(R.cyl(3.0, top - 7.0, top + 5.0, *q)) for q in R.head_guides()]
    result(min(p.distance(s) for p in pins for s in (floor, ring, head)) >= 0.9, f"the two guide screws do not touch the head: {min(p.distance(s) for p in pins for s in (floor, ring, head)):.1f}")
    tape = R.from_pod(R.box(*P.HEAD_TAPE, top + 0.05, top + P.HEAD_GAP - 0.05))
    result(tape.intersect(compound(pins)).Volume() < TOUCH and abs(R.from_pod(R.box(*P.HEAD_TAPE, top - 1.0, top)).intersect(lid).Volume() - (P.HEAD_TAPE[1] - P.HEAD_TAPE[0]) * (P.HEAD_TAPE[3] - P.HEAD_TAPE[2])) < 1.0,
           "the square of hook-and-loop tape lies on flat lid, clear of screws, slot and cord")
    knots = R.from_pod(R.cyl(4.0, top - P.POD_LID_T - 3.0, top - P.POD_LID_T - 0.1, x, y)), R.from_pod(R.cyl(4.0, top + P.HEAD_GAP + P.HEAD_FLOOR_T + 0.1, top + P.HEAD_GAP + P.HEAD_FLOOR_T + 3.0, x, y))
    got = [n for k in knots for n, s in local.items() if s.intersect(k).Volume() > TOUCH]
    result(not got, "room for both knots of the head's cord" + (" -- " + ", ".join(got) if got else ""))
    others = [s for n, s in local.items() if n not in MIC_HEAD | {"pod_base_lid"}]
    near = compound([head, floor]).distance(compound(others))
    result(near >= 3.0, f"the head to everything else on the robot: {near:.1f}")
    whole = compound([head, floor, ring])
    hit = max(whole.translate(V(0, 0, h)).intersect(compound([lid] + others)).Volume() for h in (0.5, 3.0, 8.0, 15.0, 30.0))
    result(hit <= TOUCH, "the head lifts straight off its two guide screws, display straight ahead")
    # Ribbon: flat on the inner cover, one fold, down through the cover's slot, back into the board.
    line, folds = R.ribbon_line()
    long = sum(float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(line, line[1:])) + 8.0
    result(long + 10.0 <= P.MIC_RIBBON, f"ribbon to the voice board: {long:.0f} used with its plugs, {folds} flat fold; {P.MIC_RIBBON:g} long")
    slot = np.array(line[-4])
    top_z = P.POD_BASE_H - P.POD_LID_T
    hinge, lift = np.array([-P.POD_BASE_L / 2.0, 0.0, top_z]), 12.0
    out = np.array([*R.head_at(P.HEAD_SLOT[0], P.MIC_ARRAY_TURN), top_z]) - hinge
    need = 0.0
    for a in range(0, 91, 10):
        co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = hinge + (0, 0, lift) + np.array([co * out[0] - si * out[2], out[1], si * out[0] + co * out[2]])
        need = max(need, float(np.linalg.norm(p - slot)))
    free = P.MIC_RIBBON - long + sum(float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(line[1:-3], line[2:-3]))
    result(P.HEAD_CORD[3] + 10.0 <= P.MIC_RIBBON - long, f"the head's cord, {P.HEAD_CORD[3]:g}, is shorter than the ribbon's spare, {P.MIC_RIBBON - long:.0f}")
    vents = [math.dist((*h, up), (P.POD_VENTS[2][1] - P.POD_WALL_SLOT[0] / 2.0, P.POD_BASE_W / 2.0, P.POD_VENTS[2][4])) for h in holes]
    result(min(vents) >= 70.0, f"nearest air slot of the left wall to a sound hole: {min(vents):.0f}")
    result(need <= free, f"opening the lid with the ribbon still plugged in: {need:.0f} straight from the inner cover to the lid's slot, {free:.0f} there")


def check_inside(parts: dict[str, cq.Shape]) -> None:
    """Room inside the pod, the lid's fit, and its nuts and cables."""
    print("Inside the pod")
    local = {n: s.translate(V(-P.DISPLAY_MAST_X, 0, -P.POD_BASE_TOP_Z)) for n, s in parts.items()}
    shell, lid = local["pod_base_shell"], local["pod_base_lid"]
    inside = {n: local[n] for n in POD_INSIDE}
    hung = {n: local[n] for n in POD_ON_LID}
    owner = {"usb plugs": {"pi5_board"}, "usb-c plug": {"pi5_board"}, "hdmi plug": {"pi5_board"},
             "pin header plugs": {"pi5_board"}, "pin header wires": {"pi5_board"}, "sd card": {"pi5_board"},
             "ups leads": {"pod_ups"}, "ups header plug and wires": {"pod_ups"},
             "adapter power wires": {"servo_bus_adapter"},
             "servo plugs": {"servo_bus_adapter"}, "voice board, USB plug": {"voice_board"},
             "voice board, wires and ribbon": {"voice_board"}, **{n: {"pod_usb_hub"} for n in ("hub, side plug", "hub, end plug", "hub, own cable and power plug")},
             "display converter leads": {"pod_buck"}}
    bad = []
    keep = {n: R.from_pod(R.box(*b)) for n, b in P.pod_keepouts().items()}
    for name, room in keep.items():
        for other, solid in {"shell": shell, "lid": lid, **inside, **hung}.items():
            if other not in owner.get(name, ()) and room.intersect(solid).Volume() > TOUCH:
                bad.append(f"{name} hits {other}")
    result(not bad, f"{len(keep)} plug, lead and cable spaces are free" + (" -- " + "; ".join(bad) if bad else ""))
    tall = max(solid.BoundingBox().zmax for solid in inside.values())
    gap = min((lid.distance(solid), n) for n, solid in inside.items())
    result(gap[0] >= 1.0, f"lid, ribs and bosses above the inner cover: smallest gap {gap[0]:.1f} at {gap[1]}, the cover {P.POD_BASE_H + tall:.1f} high")

    # Air for the Pi's cooler: in at the front, above its boards; out at the right, below them.
    def openings(wall: str) -> tuple[float, float, float]:
        rows = [v for v in P.POD_VENTS if v[0] == wall]
        behind = P.HUB_HOLDER_Y if wall == "front" else (0.0, 0.0)       # pod_hub_holder's plate stands close behind some of them
        low = P.POD_HUB_Z - P.HUB_HOLDER[0]
        area = sum(P.POD_WALL_SLOT[0] * ((min(z1, low) if behind[0] < c0 + i * P.POD_WALL_SLOT[1] < behind[1] else z1) - z0) for _, c0, n, z0, z1 in rows for i in range(n))
        return area, min(v[3] for v in rows), max(v[4] for v in rows)
    fan = math.pi * 10.0 ** 2                                  # the hole over the fan in the M.2 board
    (a_in, in0, _), (a_out, _, out1) = openings("front"), openings("right")
    board = P.POD_PI5_Z + P.POD_BOARD_T + P.POD_PI5_SPACER
    result(a_in >= fan and a_out >= fan, f"cooler: {a_in / 100:.1f} cm2 open for cool air, free of the hub's holder, {a_out / 100:.1f} for warm air; the hole over the fan is {fan / 100:.1f}")
    result(in0 >= board and out1 <= board + P.POD_BOARD_T + 1.0, f"cool air comes in above the M.2 board (from {in0:g}), warm air leaves below it (up to {out1:g}, board at {board:g}), through another wall")
    px1 = P.POD_PI5_LOCAL[0] + P.POD_PI5_SIZE[0] / 2.0
    fx, fy = px1 - 42.5, P.POD_PI5_LOCAL[1] - P.POD_PI5_SIZE[1] / 2.0 + 20.0
    way = R.from_pod(R.cyl(20.0, inside["nvme_ssd"].BoundingBox().zmax + P.POD_BASE_H, 200, fx, fy))
    above = min(way.intersect(s).BoundingBox().zmin for n, s in inside.items() if n != "nvme_ssd" and way.intersect(s).Volume() > TOUCH) + P.POD_BASE_H
    result(above - board - P.POD_BOARD_T >= 15.0, f"free height above the fan's hole, up to the inner cover: {above - board - P.POD_BOARD_T:.1f}")
    lane = [R.from_pod(R.box(fx + 11.0, P.POD_BASE_L / 2.0 - P.POD_SHELL_T - 0.5, c - 2.0, c + 2.0, board + P.POD_BOARD_T + 8.0, 41.0)) for c in
            (P.POD_VENTS[0][1] + i * P.POD_WALL_SLOT[1] for i in range(P.POD_VENTS[0][2]))]
    free = sum(1 for b in lane if all(b.intersect(s).Volume() <= TOUCH for s in inside.values()))
    result(free >= 3, f"a straight way under the USB hub from {free} of {len(lane)} front slots to the fan")
    # Every part lifts straight out, in the written order (HARDWARE.md 9.6); screws, straps and plugs are off by then.
    order = [("pod_inner_cover", "pod_cover_door"), ("voice_board",), ("pod_usb_hub",), ("pod_hub_holder",), ("pod_middle_plate",), ("pod_cable_tray",), ("pod_ups",), ("nvme_ssd", "pi5_board"), ("servo_bus_adapter",), ("pod_buck",)]
    left, caught = {"pod_base_shell": shell, **inside}, []
    for names in order:
        out = [left.pop(n) for n in names]
        still_in = [(n, s, s.BoundingBox()) for n, s in left.items()]
        for h in (1.0, 3.0, 6.0, 10.0, 15.0, 22.0, 30.0, 40.0, 55.0):
            for part in (s.translate(V(0, 0, h)) for s in out):
                b = part.BoundingBox()
                caught += [f"{names[0]} meets {n} at {h:g} up" for n, s, c in still_in if b.xmin < c.xmax and b.xmax > c.xmin and b.ymin < c.ymax and b.ymax > c.ymin and b.zmin < c.zmax and part.intersect(s).Volume() > TOUCH]
    result(not caught, f"{len(order)} groups lift straight out of the pod one after another, the inner cover first" + (" -- " + "; ".join(caught[:6]) if caught else ""))
    # The inner cover: lies on its bosses, comes off past the cables, keeps the ribbon's slot open.
    cover, door = inside["pod_inner_cover"], inside["pod_cover_door"]
    rest = compound([shell] + [s for n, s in inside.items() if n not in ("pod_inner_cover", "pod_cover_door")])
    hit = max(compound([cover, door]).translate(V(0, 0, h)).intersect(rest).Volume() for h in (0.0, 1.0, 5.0, 12.0))
    result(hit <= TOUCH, f"inner cover and its door lift straight out; {cover.distance(compound([s for n, s in inside.items() if n not in ('pod_inner_cover', 'pod_cover_door', 'pod_hub_holder')])):.1f} above the boards")
    hit = max(door.translate(V(0, 0, h)).intersect(cover).Volume() for h in (0.0, 0.5, 2.0, 6.0))
    result(hit <= TOUCH, "the door lifts out of the inner cover by itself")
    cells = R.from_pod(R.box(P.POD_UPS_LOCAL[0] - 38.9, P.POD_UPS_LOCAL[0] + 38.9, P.POD_UPS_LOCAL[1] - 30, P.POD_UPS_LOCAL[1] + 30, 0, 99))
    x0, x1, y0, y1 = P.INNER_DOOR
    result(R.from_pod(R.box(x0, x1, y0, y1, 0, 99)).intersect(cells).Volume() <= TOUCH, "with the door open the bare cells stay out of reach, under pod_middle_plate and the cover")
    check_head(local)

    # Lid fit. It rests on the walls, so measure the part below the wall tops.
    top = -P.POD_LID_T
    low = lid.intersect(R.box(-200, 200, -200, 200, -40, top - 0.05))
    gap = low.distance(shell)
    result(abs(gap - P.POD_LIP_GAP) < 0.05, f"lid lip to shell: gap {gap:.2f}, wanted {P.POD_LIP_GAP:g}")
    module = compound([lid, local["dock_pin_1"], local["dock_pin_2"], hung["pod_lid_collar"]])          # the head is pulled off first
    still = compound([shell] + list(inside.values()) + [local[n] for n in POD_OUTSIDE])
    lift = 12.0
    hit = max(module.translate(V(0, 0, h)).intersect(still).Volume() for h in (0.5, 3.0, 6.0, lift))
    x = -P.POD_BASE_L / 2.0 + P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X
    for a in (10, 25, 45, 70, 90):
        tipped = module.translate(V(0, 0, lift)).rotate(V(x, 0, top + lift), V(x, 1, top + lift), -a)
        hit = max(hit, tipped.intersect(still).Volume())
    result(hit <= TOUCH, f"lid lifts {lift:g} straight up, then tips back 90 degrees over the rear wall, past the Wi-Fi mast")
    # Distance a cable must follow when the lid is tipped back: it leaves the run and the slot.
    sx, off = P.DOCK_CABLE_SLOT_DX, P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X
    run = np.array([P.MID_LANES[0] - off, 0.0, P.POD_CABLE_RUN_Z - P.POD_BASE_H])
    slot = np.array([sx, 0.0, 0.0])
    c = np.array([x, 0.0, top + lift])
    rel = slot + (0, 0, lift) - c
    ends = [c + np.array([math.cos(b) * rel[0] - math.sin(b) * rel[2], 0, math.sin(b) * rel[0] + math.cos(b) * rel[2]])
            for b in (math.radians(a) for a in range(0, 91, 10))]
    more = max(np.linalg.norm(e - run) for e in ends) - np.linalg.norm(slot - run)
    result(more + 5.0 <= P.POD_LID_SLACK, f"tipping the lid back pulls {more:.0f} of cable; {P.POD_LID_SLACK:g} spare is stored")

    # Nuts: slide in from the inside, then sit over the bolt.
    ok, z = True, P.POD_NUT_Z + 0.2
    corners = [post for post in P.POD_POSTS if post[2]]
    for px, py, side in corners:
        for far in (0.0, 4.0, 8.0, 12.0):
            nut = R.from_pod(nut_prism(z, 3.2, px + side * far, py))
            ok = ok and nut.intersect(shell).Volume() <= TOUCH
    result(ok, f"{len(corners)} M4 nuts slide into their posts")

    # The four cables to the display: side by side on pod_middle_plate, then up through the slot.
    half = P.CABLE_BUNDLE_D / 2.0
    cx = P.DOCK_CABLE_SLOT_DX          # the middle of the slot
    z = P.POD_CABLE_RUN_Z - P.POD_BASE_H
    thick = {"camera": P.DEPTH_CAM_CABLE[0] + 0.1, "HDMI": P.HDMI_CABLE_D, "display power": 3.6, "tilt servo": 3.2}
    lanes = dict(zip(thick, P.MID_LANE_Y))
    names = list(thick)
    apart = min(abs(lanes[a] - lanes[b]) - (thick[a] + thick[b]) / 2.0 for a, b in zip(names, names[1:]))
    room = min((P.MID_CAMERA[1] - thick["camera"]) / 2, P.MID_LANES[3] - 1.2 - lanes["tilt servo"] - thick["tilt servo"] / 2)
    result(min(apart, room) >= 0.0, f"one channel for the four cables on pod_middle_plate: {apart:.1f} between them, {room:.1f} to its walls")
    worst, gap = 1e9, 1e9
    solids = compound([s for n, s in inside.items() if n != "pod_middle_plate"] + [shell, lid, hung["pod_lid_collar"]])
    for n in names:
        a, b = (P.MID_LANES[0] - off - 2.0, lanes[n], z), (cx, lanes[n] * 0.25, -P.POD_CABLE_STRAIGHT + 2.0)
        r = min(abs(cx - a[0]), b[2] - z)
        rope = Rope(a, (-1, 0, 0), b, (0, 0, 1), abs(cx - a[0]) + (b[2] - z) - (2 - math.pi / 2) * r + 0.5)
        rope.settle(np.zeros_like)
        worst, gap = min(worst, rope.bend_radius()), min(gap, solids.distance(rope.edge()) - thick[n] / 2.0)
    least_bend = P.DEPTH_CAM_CABLE[2]
    result(worst >= least_bend, f"the four cables turn up into the slot: smallest bend radius {worst:.0f}; the thickest one's limit is {least_bend:g}")
    result(gap >= 0.0, f"on that way they pass the lid, the inner cover and the boards: smallest gap {gap:.1f}")

    # Rover bolts: room below the upper plate for the head and a spanner.
    near = compound(s for n, s in parts.items() if n != "upper_plate" and not n.startswith("pod_"))
    room = []
    for wx, wy in P.POD_BASE_BOLTS:
        head = R.cyl(16.0, P.UPPER_Z - 10.0, P.UPPER_Z, wx, wy)
        room.append(near.intersect(head).Volume())
    result(max(room) <= TOUCH, f"{len(room)} rover bolts: 16 across and 10 high is free below the upper plate, for a thumb screw's head")


# --------------------------------------------------------------------------
class Rope:
    """A cable bundle of fixed length, clamped (position and direction) at both
    ends, that settles into its gentlest shape around round and box-shaped
    obstacles. A geometric estimate: gravity and the plugs are left out."""

    N = 41

    def __init__(self, a, a_dir, b, b_dir, length: float, start=None, bulge=(0, 0, 0)):
        self.h = h = length / (self.N - 1)
        a, b = np.array(a, float), np.array(b, float)
        self.ends = (np.array([a, a + h * np.array(a_dir, float)]),
                     np.array([b - h * np.array(b_dir, float), b]))
        if start is None:
            t = np.linspace(0, 1, self.N)[:, None]
            start = a + (b - a) * t + np.sin(math.pi * t) ** 2 * np.array(bulge, float)
        self.x = self._full(start[2:-2])

    def _full(self, inner: np.ndarray) -> np.ndarray:
        return np.vstack([self.ends[0], inner.reshape(-1, 3), self.ends[1]])

    def settle(self, depth) -> None:
        """`depth(x)` gives, per point, the vector that would push it out of
        the obstacles (zero outside them)."""
        h = self.h

        def energy(flat):
            x = self._full(flat)
            grad = np.zeros_like(x)
            bend = x[:-2] - 2 * x[1:-1] + x[2:]
            total = (bend ** 2).sum()
            grad[:-2] += 2 * bend
            grad[1:-1] -= 4 * bend
            grad[2:] += 2 * bend
            d = np.diff(x, axis=0)
            n = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
            total += 50.0 * ((n - h) ** 2).sum()
            pull = 100.0 * (n - h) * d / n
            grad[1:] += pull
            grad[:-1] -= pull
            out = depth(x)
            total += 5.0 * (out ** 2).sum()
            grad -= 10.0 * out
            return total, grad[2:-2].ravel()

        best = minimize(energy, self.x[2:-2].ravel(), jac=True, method="L-BFGS-B",
                        options={"maxiter": 4000, "maxfun": 6000, "maxcor": 30})
        self.x = self._full(best.x)

    def stretch(self) -> float:
        return float(np.linalg.norm(np.diff(self.x, axis=0), axis=1).sum() / (self.h * (self.N - 1)) - 1)

    def bend_radius(self) -> float:
        # over four segments, so one uneven point does not set the answer
        p, q, r = self.x[:-4], self.x[2:-2], self.x[4:]
        u, w, v = q - p, r - q, r - p
        area2 = np.linalg.norm(np.cross(u, w), axis=1)
        return float((np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1) * np.linalg.norm(v, axis=1)
                      / np.maximum(2 * area2, 1e-9)).min())

    def edge(self) -> cq.Edge:
        return cq.Edge.makeSpline([V(*p) for p in self.x[::2]])


def out_of_round(x: np.ndarray, r: float, z1: float) -> np.ndarray:
    """Way out of an upright cylinder on the pan axis: sideways or over the top."""
    out = np.zeros_like(x)
    d = np.maximum(np.hypot(x[:, 0], x[:, 1]), 1e-6)
    side, top = r - d, z1 - x[:, 2]
    inside = (side > 0) & (top > 0)
    aside = inside & (side <= top)
    out[aside, :2] = (side[aside] / d[aside])[:, None] * x[aside, :2]
    over = inside & (side > top)
    out[over, 2] = top[over]
    return out


def out_of_box(x: np.ndarray, lo, hi) -> np.ndarray:
    """Way out of a box, through its nearest face."""
    out = np.zeros_like(x)
    lo, hi = np.array(lo, float), np.array(hi, float)
    for i in np.nonzero(np.all((x > lo) & (x < hi), axis=1))[0]:
        gaps = np.concatenate([x[i] - lo, hi - x[i]])
        k = int(gaps.argmin())
        out[i, k % 3] = -gaps[k] if k < 3 else gaps[k]
    return out


def turn(points: np.ndarray, deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    out = points.copy()
    out[..., 0] = c * points[..., 0] - s * points[..., 1]
    out[..., 1] = s * points[..., 0] + c * points[..., 1]
    return out


def pan_ropes(pans: list[float]) -> dict[float, Rope]:
    """The loop from the lower clamp (on the tower) to the upper clamp (on the mast)."""
    half = P.CABLE_BUNDLE_D / 2.0
    foot = P.PAN_HUB_TOP_Z + P.MAST_FOOT_T
    dx, dz = R.mast_face_dir()
    end_x, end_z = R.mast_face_point(-P.MAST_CLAMP_STRAP[0] / 2.0, P.CABLE_BAR_T + half)
    corner = R.mast_face_point(0.0, 0.0)
    into = np.array([[dx, 0, dz], [0, 1, 0], [-dz, 0, dx]])     # mast frame -> (along the face, y, off the face)
    low = (P.PAN_CLAMP_X - P.CABLE_BAR_T - half, 0.0, P.PAN_CLAMP_STRAP_Z[1])
    out: dict[float, Rope] = {}
    start = None
    # Everything the loop can touch is the same on both sides, so -p mirrors p.
    for p in sorted({abs(q) for q in pans}):
        top = turn(np.array([end_x, 0.0, end_z]), p)
        rope = Rope(low, (0, 0, 1), top, turn(np.array([dx, 0.0, dz]), p), P.CABLE_PAN_LOOP, start, bulge=(-30, 0, 0))

        def depth(x, p=p):
            flat = (turn(x, -p) - (corner[0], 0, corner[1])) @ into.T
            mast = out_of_box(flat, ((foot - corner[1]) / dz, -P.MAST_POST_HALF_Y - half, -50),
                              (60, P.MAST_POST_HALF_Y + half, half)) @ into
            return (out_of_round(x, P.PAN_TOWER_D / 2.0 + half, P.PAN_TOWER_H + half)
                    + out_of_round(x, P.PAN_HUB_FLANGE_D / 2.0 + half, foot + half) + turn(mast, p))

        rope.settle(depth)
        start = rope.x
        out[p] = rope
        if p:
            out[-p] = other = copy.copy(rope)
            other.x = rope.x * (1, -1, 1)
    return out


def tilt_ropes(tilts: list[float]) -> dict[float, Rope]:
    """The loop from the upper clamp, round the cradle and the yoke's arm, to the
    straight piece behind the display that ends in its cable cover (mast frame)."""
    half = P.CABLE_BUNDLE_D / 2.0
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    back = ax - P.SERVO_BODY_A[1] - P.SERVO_FIT - P.MAST_CRADLE_WALL
    cheek = P.MAST_TILT_Y0 + P.SERVO_TOP_FACE[3] + P.SERVO_FIT + P.MAST_CRADLE_WALL
    arm = R.yoke_faces()[1] + P.YOKE_ARM_T
    tall = P.SERVO_BODY_HALF_V + P.SERVO_FIT + P.MAST_CRADLE_WALL
    d, u, _ = P.BAY_SLEEVE
    ex, ez = R.deep(d) - ax, u                                # it lies along the tilt axis there, so tilting only twists it
    out = {}
    start = None
    for t in tilts:
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        dx, dz = R.mast_face_dir()
        x0, z0 = R.mast_face_point(P.MAST_CLAMP_STRAP[0] / 2.0, P.CABLE_BAR_T + half)
        rope = Rope((x0, 0, z0), (dx, 0, dz),
                    (ax + ex * c - ez * s, P.SLEEVE_FREE_Y, az + ex * s + ez * c), (0, 1, 0), P.CABLE_TILT_LOOP, start,
                    bulge=(-10, 20, 10))

        def depth(x):
            return (out_of_box(x, (back - half, -40, az - tall - half),
                               (P.MAST_CRADLE_ROOF_X + half, cheek + half, az + tall + half))
                    + out_of_box(x, (ax - P.YOKE_ARM_R - half, -40, az - P.YOKE_ARM_R - half),
                                 (ax + 40, arm + half - 0.01, az + P.YOKE_ARM_R + half)))

        rope.settle(depth)
        start = rope.x.copy()
        out[t] = rope
    return out


def tilted(t: float, without: tuple = ()) -> list[tuple]:
    return kept((t, without), lambda: boxed(about_local_tilt(_STATE["local"][n], t) for n in TILTS if n not in without))


def loop_seen(pose: tuple) -> list[tuple]:
    """A pan loop's lines as seen from the mast."""
    p, _, lines = pose
    return boxed(cq.Edge.makeSpline([V(*q) for q in x[::2]]).rotate(V(0, 0, 0), V(0, 0, 1), -p) for x in lines)


def loop_bound(pose: tuple) -> float:
    return nearest_box(tilted(pose[1]), loop_seen(pose))


def loop_gap(job: tuple) -> float:
    pose, limit = job
    return least(tilted(pose[1]), loop_seen(pose), limit)


def cable_pan_pose(job: tuple) -> tuple:
    p, rope = job
    local = _STATE["local"]
    edge = rope.edge()
    seen = boxed([edge.rotate(V(0, 0, 0), V(0, 0, 1), -p)])       # as seen from the mast
    edge = boxed([edge])
    return (least(kept("local arm", lambda: boxed(s for n, s in local.items() if is_arm(n))), edge),
            least(kept("local still", lambda: boxed(local[n] for n in ("pan_tower", "pod_base_lid", "cable_bar_1"))), edge),
            least(kept("local head", lambda: boxed(local[n] for n in (*MIC_HEAD, "wifi_adapter", "wifi_mast_post"))), edge),
            least(kept("local turning", lambda: boxed(local[n] for n in PAN_TURNS)), seen))


def cable_tilt_pose(job: tuple) -> tuple[float, float]:
    t, rope = job
    edge = boxed([rope.edge()])
    local = _STATE["local"]
    return (least(tilted(t, ("vesa_bracket",)), edge),
            min(least(kept("local turning", lambda: boxed(local[n] for n in PAN_TURNS)), edge),
                least(boxed([about_local_tilt(local["vesa_bracket"], t)]), edge)))


def check_cables(parts: dict[str, cq.Shape], quick: bool) -> None:
    half = P.CABLE_BUNDLE_D / 2.0
    print(f"Cables, as one bundle {P.CABLE_BUNDLE_D:g} thick (settled shape, an estimate)")
    pans = steps(-P.DISPLAY_PAN_MECH_DEG, P.DISPLAY_PAN_MECH_DEG, 55.0 if quick else 22.0)
    tilts = steps(P.DISPLAY_TILT_MECH_DOWN_DEG, P.DISPLAY_TILT_MECH_UP_DEG, 25.0 if quick else 15.0)
    tilts = [P.DISPLAY_TILT_STOP_DEG[0], *tilts, P.DISPLAY_TILT_STOP_DEG[1]]     # as far as a hand can push it
    local = {n: s.translate(V(-P.DISPLAY_MAST_X, 0, -P.POD_BASE_TOP_Z)) for n, s in parts.items()}
    still = compound([local["pan_tower"], local["pod_base_lid"], local["cable_bar_1"]])
    collar = local["pod_lid_collar"]

    def nearest(store: dict, key: str, gap: float, where: str) -> None:
        if key not in store or gap < store[key][0]:
            store[key] = (gap, where)

    low: dict[str, tuple[float, str]] = {}
    radius, stretch, behind = (1e9, 0.0), 0.0, 0.0
    ropes = pan_ropes(pans)
    for (p, rope), gaps in zip(ropes.items(), shared(cable_pan_pose, list(ropes.items()))):
        radius = min(radius, (rope.bend_radius(), p))
        stretch = max(stretch, rope.stretch())
        behind = max(behind, -float(rope.x[:, 0].min()) + half)
        for name, d in zip(("parked arm", "tower and lid", "microphone head and Wi-Fi mast", "hub and mast"), gaps):
            nearest(low, name, d - half, f"pan {p:g}")
    poses = [(p, t, [r.x]) for p, r in ropes.items() for t in tilts]
    d, i = lowest(loop_bound, loop_gap, poses)
    nearest(low, "display", d - half, f"pan {poses[i][0]:g}, tilt {poses[i][1]:g}")
    result(stretch < 0.01, f"pan loop: {P.CABLE_PAN_LOOP:g} free length is enough at every pan angle (stretch {100 * stretch:.1f}%)")
    result(radius[0] >= P.CABLE_BEND_R, f"pan loop: smallest bend radius {radius[0]:.0f} at pan {radius[1]:g}, want {P.CABLE_BEND_R:g}")
    for name in ("display", "parked arm", "microphone head and Wi-Fi mast"):
        result(low[name][0] >= MIN_GAP, f"pan loop against {name}: smallest gap {low[name][0]:.1f} at {low[name][1]}")
    for name in ("tower and lid", "hub and mast"):
        result(low[name][0] >= -1.0, f"pan loop may rest on {name}: {low[name][0]:.1f} at {low[name][1]}")
    # Below the lower clamp: up from under the lid, through the slot.
    a, b = np.array([P.DOCK_CABLE_SLOT_DX, 0, -P.POD_CABLE_STRAIGHT]), np.array([P.PAN_CLAMP_X - P.CABLE_BAR_T - half, 0, P.PAN_CLAMP_STRAP_Z[0]])
    riser = Rope(a, (0, 0, 1), b, (0, 0, 1), float(np.linalg.norm(b - a)) * 1.015)
    riser.settle(np.zeros_like)
    result(riser.bend_radius() >= P.CABLE_BEND_R,
           f"slot to lower clamp: smallest bend radius {riser.bend_radius():.0f}, want {P.CABLE_BEND_R:g}")
    gap = still.distance(riser.edge()) - half
    result(gap >= -0.5, f"slot to lower clamp may touch the slot edge: {gap:.1f}")
    gap = collar.distance(riser.edge()) - half
    result(gap >= -0.5, f"the sleeve in the lid's collar: {gap:.1f} to its rim; it may lie on it")
    rear = P.POD_BASE_L / 2.0 + (P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X)
    where = "inside" if behind <= rear else "beyond"
    print(f"  note  the loop's outermost point is {abs(rear - behind):.0f} {where} the pod's rear edge")

    low, radius, stretch = {}, (1e9, 0.0), 0.0
    ropes = tilt_ropes(tilts)
    for (t, rope), gaps in zip(ropes.items(), shared(cable_tilt_pose, list(ropes.items()))):
        radius = min(radius, (rope.bend_radius(), t))
        stretch = max(stretch, rope.stretch())
        for name, d in zip(("display", "mast, servo and yoke"), gaps):
            nearest(low, name, d - half, f"tilt {t:g}")
    result(stretch < 0.01, f"tilt loop: {P.CABLE_TILT_LOOP:g} free length is enough at every tilt angle (stretch {100 * stretch:.1f}%)")
    result(radius[0] >= P.CABLE_BEND_R, f"tilt loop: smallest bend radius {radius[0]:.0f} at tilt {radius[1]:g}, want {P.CABLE_BEND_R:g}")
    result(low["display"][0] >= MIN_GAP, f"tilt loop against display: smallest gap {low['display'][0]:.1f} at {low['display'][1]}")
    result(low["mast, servo and yoke"][0] >= -1.0,
           f"tilt loop may rest on mast, servo and yoke: {low['mast, servo and yoke'][0]:.1f} at {low['mast, servo and yoke'][1]}")


def sleeve_end() -> np.ndarray:
    """The sleeve's last piece, display level: straight behind the display, into
    the inlet of display_cable_cover. It tilts with the display."""
    d, u, _ = P.BAY_SLEEVE
    return np.array([[R.deep(d), y, P.DISPLAY_TILT_OFFSET_Z + u] for y in (P.SLEEVE_FREE_Y, P.DISPLAY_HOUSING_W / 2.0 + 4.0)])


def check_sleeve_end() -> None:
    half = P.CABLE_BUNDLE_D / 2.0
    a, b = sleeve_end()
    body = rod(P.CABLE_BUNDLE_D, tuple(a), (0, 1, 0), float(b[1] - a[1]))
    local = _STATE["local"]
    gap = min((local[n].distance(body), n) for n in ("display_housing", "display_housing_back", "display_cable_cover", "vesa_bracket", "depth_camera_cable"))
    result(gap[0] >= 0.5, f"the sleeve's straight end, {b[1] - a[1]:.0f} long, goes into the cable cover: smallest gap {gap[0]:.1f}, {gap[1]}")
    turning = compound(local[n] for n in PAN_TURNS)
    least_gap = min((turning.distance(about_local_tilt(body, t)), t) for t in np.arange(P.DISPLAY_TILT_STOP_DEG[0], P.DISPLAY_TILT_STOP_DEG[1] + 0.1, 5.0))
    result(least_gap[0] >= MIN_GAP, f"it tilts clear of the mast and the servo: smallest gap {least_gap[0]:.1f} at tilt {least_gap[1]:.0f}")
    camera = 2.0 * (P.DEPTH_CAM_CABLE[0] + P.HDMI_CABLE_D + 3.6 + 3.2) / 4.0 + 1.0
    print(f"  note  the four cables' mean pair is {camera:.1f} thick with a sleeve; {P.CABLE_BUNDLE_D:g} is planned (mock-up)")


def about_local_tilt(shape: cq.Shape, deg: float) -> cq.Shape:
    x, z = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    return shape.rotate(V(x, 0, z), V(x, 1, z), -deg)


# --------------------------------------------------------------------------
def rod(d: float, start: tuple[float, float, float], direction: tuple[float, float, float],
        length: float) -> cq.Solid:
    return cq.Solid.makeCylinder(d / 2.0, length, V(*start), V(*direction))


def screws() -> list[tuple]:
    """(group, head seat, direction out of the head, thread length under the
    head, thread d, head d, head height, driver d, parts present)."""
    out = []
    up, down = (0, 0, 1), (0, 0, -1)
    fixed = ["pan_tower", "pan_tray", "pan_servo", "bearings"]
    turning = ["pan_hub", "pan_spacer", "pan_coupler"]
    upper = ["display_mast", "tilt_servo"]
    everything = fixed + turning + upper + ["vesa_bracket"]
    panel = ["display_housing", "display_housing_back", "display_lcd", "display_cable_cover"]
    for x, y in P.DOCK_BOLT_POS:
        out.append(("tower to lid", (x, y, P.PAN_FLANGE_T), up, 12, 3, 5.5, 3, 10.0, everything + ["pod_base_lid"]))
    for x, y, _ in R.tray_screws():
        # head height includes a 0.5 washer; it must also stay above the lid
        out.append(("tray to tower", (x, y, P.PAN_TRAY_LUG_Z[0]), down, 9.5, 3, 7.0, 3.5, 5.0, fixed + turning))
    out.append(("pan horn centre screw", (0, 0, P.PAN_HORN_TOP_Z), up, 6, 3, P.SERVO_CENTRE_HEAD_D, 3, 5.0,
                fixed + turning))
    out.append(("tilt horn centre screw", (P.DISPLAY_TILT_OFFSET_X, R.yoke_faces()[1], P.DISPLAY_TILT_OFFSET_Z),
                (0, 1, 0), 6, 3, P.SERVO_CENTRE_HEAD_D, 3, 5.0, upper + ["vesa_bracket"]))
    for x, y in R.coupler_screws():
        out.append(("coupler to hub", (x, y, P.PAN_HORN_TOP_Z), down, 10, 3, 0, 0, 4.0,
                    ["pan_tower", "bearings", "pan_hub", "pan_spacer"]))
    for x, y in R.horn_holes():
        out.append(("coupler to servo horn", (x, y, P.PAN_BEARING_LOW_Z - P.PAN_COUPLER_CBORE), up, 6, 3, 5.5, 3, 5.5,
                    fixed + turning))
    for x, y in P.MAST_BOLT_POS:
        out.append(("mast to hub", (x, y, P.PAN_HUB_TOP_Z + P.MAST_FOOT_T), up, 10, 3, 5.5, 3, 6.0,
                    fixed + turning + upper + ["vesa_bracket"]))
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    for y_in, s in zip(R.yoke_faces(), (-1, 1)):
        for hx, hz in R.horn_holes():
            out.append(("yoke to horns", (ax + hx, y_in + s * R.yoke_seat(s), az + hz), (0, s, 0), 6, 3, 5.5, 3, 5.5,
                        everything))
    for a in P.SERVO_CASE_HOLES_LOW_A:
        for s in (-1, 1):
            out.append(("tray to pan servo", (a, s * P.SERVO_CASE_HOLES_V, P.PAN_TRAY_TOP_Z - P.PAN_TRAY_SEAT), down,
                        6, 2, 4.0, 1.6, 4.0, ["pan_tray", "pan_servo"]))
    y_i = P.MAST_TILT_Y0 + P.SERVO_LOW_FACE[3] - P.SERVO_FIT - P.MAST_CRADLE_SEAT
    y_d = P.MAST_TILT_Y0 + P.SERVO_TOP_FACE[3] + P.SERVO_FIT + P.MAST_CRADLE_SEAT
    for s in (-1, 1):
        z = az + s * P.SERVO_CASE_HOLES_V
        out.append(("cradle to tilt servo", (ax - P.SERVO_CASE_HOLES_LOW_A[1], y_i, z), (0, -1, 0),
                    6, 2, 4.0, 1.6, 4.0, upper))
        out.append(("cradle to tilt servo", (ax - P.SERVO_CASE_HOLES_TOP_A[1], y_d, z), (0, 1, 0),
                    6, 2, 4.0, 1.6, 4.0, upper))
    # The pod. Frame: pan axis, lid top.
    off = P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X
    boards = sorted(POD_INSIDE)
    for x, y, _ in P.POD_POSTS:
        out.append(("lid to shell", (x + off, y, 0), up, 10, 3, 0, 0, 6.0, everything + ["pod_base_lid", "pod_base_shell", "pod_lid_collar"] + boards))
        if y:
            out.append(("shell to rover", (x + off, y, -P.POD_BASE_H - P.UPPER_T), down, 15, 4, 0, 0, 0,          # 16, less the spring washer
                        ["pod_base_shell"] + boards))
    out.append(("charging cap to the rear wall", (-P.POD_BASE_L / 2.0 - 3.0 + off, P.POD_JACK[0], P.CHARGE_CAP_SCREW_Z - P.POD_BASE_H), (-1, 0, 0),
                8, 3, 5.5, 3, 5.5, ["pod_base_shell", "pod_charge_cap", *MIC_HEAD] + boards))
    flange = P.POD_SPEAKER_LOCAL[0] + P.SPEAKER_T / 2.0 - sum(P.SPEAKER_FLANGE)
    for y, z in R.speaker_holes():       # goes in first: only the shell and the speaker are there
        out.append(("speaker to front wall", (flange + off, y, z - P.POD_BASE_H), (-1, 0, 0), 6, 3, 5.5, 3, 5.5,
                    ["pod_base_shell", "speaker_driver"]))
    plate = P.POD_BASE_L / 2.0 - P.POD_SHELL_T - P.M3_HUB_PAD - P.HUB_HOLDER[1]
    for y, z in P.HUB_PAD:               # after the Pi, which cannot pass its shelf; countersunk
        out.append(("USB hub holder to front wall", (plate + off, y, z - P.POD_BASE_H), (-1, 0, 0), 8, 3, 0, 0, 5.5,
                    ["pod_base_shell", "speaker_driver", "pod_hub_holder"] + [n for n in boards if n not in LATER]))
    for x, y in R.head_screws():         # on the bench, the head upside down
        out.append(("microphone head's floor to its top", (x + off, y, P.HEAD_GAP), down, 6, 2.5, 0, 0, 5.0, sorted(MIC_HEAD)))
    for x, y in R.collar_screws():
        out.append(("sleeve collar to the lid", (x + off, y, P.POD_COLLAR[3]), up, 8, 3, 0, 0, 6.0, ["pod_base_lid", "pod_lid_collar", "pod_inner_cover", "pan_tower"]))
    for x, y, _ in P.INNER_SCREWS:
        out.append(("inner cover to the shell", (x + off, y, P.INNER_COVER[0] + P.INNER_COVER[1] - P.POD_BASE_H), up, 6, 2.5, 5.0, 2.1, 5.0, ["pod_base_shell"] + boards))
    for x, y in R.voice_holes():
        out.append(("voice board to the middle plate", (x + off, y, P.VOICE_BOARD_Z + P.VOICE_BOARD[2] - P.POD_BASE_H), up, 6, 3, 5.5, 3, 5.5,
                    ["pod_base_shell"] + [n for n in boards if n not in COVERS]))
    corner = ["pod_base_shell", "wifi_mast_bracket", "wifi_mast_post", "wifi_adapter"] + boards
    ft = P.WIFI_FLANGE[0]
    for x, z in P.WIFI_SIDE_SCREW:
        out.append(("Wi-Fi bracket to the shell", (x + off, -P.POD_BASE_W / 2.0 - ft, z - P.POD_BASE_H), (0, -1, 0), 10, 3, 5.5, 3, 5.5, corner))
    for y, z in P.WIFI_REAR_SCREW:
        out.append(("Wi-Fi bracket to the shell", (-P.POD_BASE_L / 2.0 - ft + off, y, z - P.POD_BASE_H), (-1, 0, 0), 10, 3, 5.5, 3, 5.5, corner))
    face, t0, t1, _, _ = P.WIFI_POST
    x0, y0 = P.WIFI_MAST_XY
    n = math.hypot(x0 + off, y0)
    away = ((x0 + off) / n, y0 / n, 0.0)
    head = -P.WIFI_SIZE[0] / 2.0 - 1.0 - P.WIFI_POST_HEAD
    for z in P.WIFI_POST_SCREW_Z:
        at = R.from_pod(R.mast_place(cq.Vertex.makeVertex(head, (t0 + t1) / 2.0, z))).Center().toTuple()
        out.append(("Wi-Fi post to its bracket", at, away, 16, 3, 5.5, 3, 5.5, corner))
    for x, y in R.pi_holes():            # the standoffs' own thread is above, so the screw may not go past them
        out.append(("Pi standoffs to shell", (x + off, y, -P.POD_BASE_H), down, 6, 2.5, 0, 0, 5.0, ["pod_base_shell"] + boards))
    for group, holes, z, length, d, head_d, head_h in (
            ("middle plate and cable tray to the UPS standoffs", R.ups_holes(), sum(P.MID_PLATE), 8, 2.5, 5.0, 2.1),
            ("middle plate to its post", [P.MID_POST[:2]], sum(P.MID_PLATE), 6, 2.5, 5.0, 2.1),
            ("servo adapter to shell", R.adapter_holes(), P.SERVO_ADAPTER_Z + P.POD_BOARD_T, 6, 2, 4.0, 1.6)):
        for x, y in holes:
            out.append((group, (x + off, y, z - P.POD_BASE_H), up, length, d, head_d, head_h, 5.0,
                        ["pod_base_shell"] + [n for n in boards if n not in (LATER if group == "servo adapter to shell" else HUB_LATER)]))
    x_plate = ax + P.VESA_STANDOFF_DX - P.VESA_BRACKET_T
    for sy in (-1, 1):
        for sz in (-1, 1):
            out.append(("yoke to display", (x_plate, sy * P.VESA_PITCH / 2, az + sz * P.VESA_PITCH / 2), (-1, 0, 0),
                        10, 4, 7.0, 4, 8.0, upper + ["vesa_bracket"] + panel))
    # The display module, on the bench. d = depth behind the glass front.
    seat_d = P.DISPLAY_EAR_D + P.DISPLAY_BOARD_T
    for y, u in R.ear_holes():
        out.append(("display to its housing", (R.deep(seat_d), y, az + u), (-1, 0, 0), 5, 2.5, 5.0, 2.1, 5.0,
                    ["display_housing", "display_lcd"]))
    for y, u in P.HOUSING_BACK_SCREW:
        out.append(("back to display housing", (R.deep(P.DISPLAY_HOUSING_DEPTH), y, az + u), (-1, 0, 0), 10, 3, 0, 0, 6.0,
                    panel[:-1]))
    low = az + P.DISPLAY_HOUSING_H / 2.0 + P.RAIL_PLATE[2]
    face = ["display_housing", "display_housing_back", "display_lcd", "display_top_rail"]
    for y in P.HOUSING_RAIL_Y:
        out.append(("camera rail to display housing", (R.deep(P.HOUSING_RAIL_D), y, low - P.RAIL_HEAD), up, 10, 3, 5.5, 3, 5.5, face))
    ys, ds = P.RAIL_INSERT
    for y in ys:
        for d in ds:
            out.append(("camera adapter to its rail", (R.deep(d), y, low + P.DEPTH_CAM_PLATE[1]), up, 8, 3, 0, 0, 6.0, face + ["display_camera_adapter"]))
    rear = P.DEPTH_CAM_FRONT_D + P.DEPTH_CAM_BODY_D + P.DEPTH_CAM_POST[1] + P.DEPTH_CAM_POST[2]
    for s in (-1, 1):
        out.append(("camera adapter to the camera", (R.deep(rear), P.DEPTH_CAM_Y + s * P.DEPTH_CAM_HOLES / 2.0, az + R.camera_mid()), (-1, 0, 0),
                    8, 3, 5.5, 3, 5.5, panel + ["display_top_rail", "display_camera_adapter", "depth_camera_display", "depth_camera_cable"]))
    for u in P.BAY_SCREW_U:              # these can be opened with the display in place
        out.append(("cable cover to display housing", (R.deep(P.BAY_HEAD_D), P.BAY_SCREW_Y, az + u), (-1, 0, 0), 8, 3, 5.5, 3, 5.5,
                    upper + ["vesa_bracket"] + panel))
    # Round 5. The arm's base is known only as an enclosing shape, so its own holes are not tested here.
    dx, dz = -P.DISPLAY_MAST_X, -P.UPPER_TOP_Z - P.POD_BASE_H
    for x, y in P.ARM_DOCK_BOLTS:
        out.append(("arm to the rover's plate", (x + dx, y, P.UPPER_TOP_Z + P.SO101_BASE_SEAT + dz), up, 25, 4, 7.0, 4, 0,
                    ["upper_plate", "arm_nut_frame_placed", "pod_base_shell", "pod_base_lid"]))
    for x, y in P.ARM_FRAME_SCREWS:
        out.append(("arm nut frame to the plate", (x + dx, P.ARM_DOCK_Y + y, P.UPPER_TOP_Z + dz), up, 8, 3, 6.0, 0.1, 4.0,
                    ["upper_plate", "arm_nut_frame_placed", "pod_base_shell"]))
    return out


def check_screws() -> None:
    print("Screws: head room, thread room and a straight path for the driver")
    solids = {n: make() for n, make in R.PRINTED.items()}
    solids["pan_servo"], solids["tilt_servo"] = R.pan_servo(), R.tilt_servo()
    solids["bearings"] = compound(R.pan_bearings())
    solids["display_lcd"] = R.display_lcd()
    solids.update(R.pod_contents())
    solids.update({f"pod_lever_connector_{i + 1}": s for i, s in enumerate(R.lever_connectors())})
    solids.update({f"pod_wire_joint_{i + 1}": s for i, s in enumerate(R.wire_joints())})
    solids["depth_camera_display"], solids["depth_camera_cable"] = R.depth_camera(), R.camera_cable()
    to_pan = V(-P.DISPLAY_MAST_X, 0, -P.UPPER_TOP_Z - P.POD_BASE_H)
    solids["upper_plate"] = _STATE["parts"]["upper_plate"].translate(to_pan)
    solids["arm_nut_frame_placed"] = _STATE["parts"]["arm_nut_frame"].translate(to_pan)
    groups: dict[str, list[str]] = {}
    for group, seat, out, length, d, head_d, head_h, driver, present in screws():
        bad = groups.setdefault(group, [])
        start = tuple(p + 0.02 * o for p, o in zip(seat, out))
        path = [rod(driver, tuple(p + (head_h + 0.05) * o for p, o in zip(seat, out)), out,
                    120.0 if group.startswith(("speaker", "USB hub")) else 150.0)] if driver else []       # the pod is 154 long inside
        if head_d:
            path.append(rod(head_d, start, out, head_h))
        for name in present:
            for shape in path:
                if solids[name].intersect(shape).Volume() > TOUCH:
                    bad.append(f"head or driver hits {name}")
        # The whole thread, 0.3 wider than the screw, must pass every printed hole: a hole
        # that is a little out of place shows. Servos, the camera and the boards' standoffs have
        # threads, so only their core must be free, and M2 screws cut their own thread into the shell's bosses.
        inward = tuple(-o for o in out)
        core, wide = rod(1.5 if d == 2 else d - 0.6, seat, inward, length), rod(d + (0.2 if d == 2 else 0.3), seat, inward, length)
        for name in present:
            cuts_in = name.endswith("servo") or name in ("depth_camera_display", "pi5_board", "pod_ups") or (d == 2 and name == "pod_base_shell")
            vol = solids[name].intersect(core if cuts_in else wide).Volume()
            if vol > (0.2 if name.endswith("servo") else TOUCH):
                bad.append(f"thread hits {name} ({vol:.2f} mm3)")
    result(P.PAN_TRAY_LUG_Z[0] - 3.5 >= 0.3, "tray screw heads stay above the lid")
    for group, bad in groups.items():
        count = sum(1 for s in screws() if s[0] == group)
        result(not bad, f"{group}: {count} screws" + (" -- " + "; ".join(sorted(set(bad))) if bad else ""))
    result(sum(s[2] for s in P.POD_SCREWS + P.ARM_SCREWS[:2]) == len(screws()),
           f"screw list in params.py matches, with the arm's bolts and nut frame: {len(screws())} screws in {len(groups)} places")


def label_face(name: str, x: float) -> bool:
    """Between the engraved letters of display_housing_back and dock_bracket the plastic is narrow on purpose."""
    faces = {"display_housing_back": (P.DISPLAY_HOUSING_FRONT_X - P.DISPLAY_MAST_X - P.DISPLAY_HOUSING_DEPTH, P.BACK_LABEL_SIZE[1]),
             "dock_bracket": (P.DOCK_FACE_OUTER_X, P.FRONT_LABEL[2])}
    return name in faces and abs(x - faces[name][0]) <= faces[name][1] + 0.05


def check_plastic(name: str, part: cq.Shape, say) -> list[tuple]:
    """The ring round each insert, and the thinnest place. Returns the insert holes."""
    holes = plastic.insert_holes(part)
    full = min((plastic.ring(part, d, at, way, long, P.INSERT_WALL) for _, d, at, way, long in holes), default=1.0)
    thin = [q for q in plastic.thin_places(part, P.PLASTIC_MIN - 0.01) if not label_face(name, q[2][0])]
    big = [q for q in thin if q[1] >= THIN_AREA]
    text = f"{name}: " + (f"{len(holes)} insert holes, {100 * full:.0f}% of a ring {P.INSERT_WALL:g} thick round the worst; " if holes else "")
    say(full >= 0.9 and not big, text + (f"nothing thinner than {P.PLASTIC_MIN:g}" if not big else
        "TOO THIN: " + "; ".join(f"{t:.2f} over {a:.0f} mm2 at {at}" for t, a, at in big[:4]))
        + (f" (but {sum(q[1] for q in thin):.0f} mm2 in small spots)" if thin and not big else ""))
    return holes


def check_prints() -> None:
    print("Printed parts as solids: plastic round the inserts, thinnest places, inserts in line with their screws")
    lines = [(np.array(at, float), np.array(out, float) / np.linalg.norm(out), d) for _, at, out, _, d, *_ in screws()]
    off = P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X
    lines += [(np.array([x + off, y, 0.0]), np.array([0.0, 0.0, 1.0]), 3) for x, y in R.head_guides()]       # the set screws that guide the microphone head
    count: collections.Counter = collections.Counter()
    astray = []
    for name, make in R.PRINTED.items():
        holes = check_plastic(name, make(), result)
        if name.startswith("fit_test") or name == "arm_nut_frame":          # the frame has its own frame of reference: check_static
            continue
        for size, _d, at, way, _long in holes:
            count[size] += 1
            aside = min((float(np.linalg.norm(np.cross(at - q, w))) for q, w, d in lines if f"M{d:g}" == size and abs(way.dot(w)) > 0.999), default=99.0)
            if aside > INSERT_ASIDE:
                astray.append(f"{name} at {tuple(at.round(1).tolist())}: {aside:.2f}")
    result(not astray, f"{sum(count.values())} insert holes in line with their screws" + (" -- " + "; ".join(astray) if astray else ""))
    want = {"M3": P.POD_INSERTS_M3, "M2.5": P.POD_INSERTS_M25, "M4": P.POD_INSERTS_M4}
    result(dict(count) == want, f"insert list in params.py matches the parts: {dict(count)}, listed {want}")


def plain_checks(names: list[str]) -> list[str]:
    """What must hold before the solids mean anything: params.py, the plates' holes, and one solid for each part of the list."""
    bad = [line.strip() for line in P.check() + G.lint() if "FAIL" in line]
    found: collections.Counter = collections.Counter()
    for name in names:
        bits = {"driver_tray_F": "driver_tray_front", "driver_tray_R": "driver_tray_rear"}.get(name[:-1], name).split("_")
        ids = ["_".join(bits[:k]) for k in range(len(bits), 0, -1)]
        found[f"wheel_{bits[-1]}" if bits[0] == "wheel" else next((i for i in ids if i in P.PART_BY_ID), name)] += 1
    for pid, part in P.PART_BY_ID.items():
        n = found[pid] / (2 if pid == "bracket" else 1)                     # foot and face
        want = 0 if pid.startswith("fit_test") else 2 if pid == "display_lcd" else int(part["qty"])          # its screen is a solid of its own
        if n != want:
            bad.append(f"FAIL: the model has {n:g} x {pid}, the parts list {want}")
    return bad


SECTIONS = {
    "check_static": lambda quick: check_static(_STATE["parts"]),
    "check_inside": lambda quick: check_inside(_STATE["parts"]),
    "check_display": lambda quick: check_display(),
    "check_camera": lambda quick: check_camera(_STATE["parts"]),
    "check_mast": lambda quick: check_mast(_STATE["parts"], quick),
    "swept_outline": lambda quick: swept_outline(),
    "check_screws": lambda quick: check_screws(),
    "check_sleeve_end": lambda quick: check_sleeve_end(),
    "check_arm": lambda quick: check_arm(_STATE["parts"]),
    "check_table": lambda quick: check_table(),
    "check_prints": lambda quick: check_prints(),
}


def section(name: str, quick: bool) -> tuple[str, list[str], list[str]]:
    """One whole check in another process: its text, failures and open points."""
    failures.clear()
    open_points.clear()
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        SECTIONS[name](quick)
    return text.getvalue(), list(failures), list(open_points)


def main() -> int:
    global _POOL
    quick = "--quick" in sys.argv
    bad = [line.strip() for line in P.check() + G.lint() if "FAIL" in line]
    parts = {} if bad else {name: solid for name, solid, _ in M.parts(0.0)}
    bad = bad or plain_checks(list(parts))
    if bad:
        print("\n".join(bad) + f"\n{len(bad)} failure(s) in params.py, the plates or the parts list: the solids are not checked")
        return 1
    with multiprocessing.get_context("spawn").Pool(max(1, (os.cpu_count() or 2) - 1), start_worker) as _POOL:
        # The checks without poses run beside the others; they are printed in order.
        apart = {n: _POOL.apply_async(section, (n, quick)) for n in SECTIONS}

        def show(name: str) -> None:
            text, bad, still_open = apart[name].get()
            print(text, end="")
            failures.extend(bad)
            open_points.extend(still_open)

        for name in ("check_static", "check_inside", "check_display", "check_camera"):
            show(name)
        check_sweep(parts, quick)
        show("check_mast")
        show("check_arm")
        show("check_table")
        show("swept_outline")
        check_cables(parts, quick)
        show("check_sleeve_end")
        show("check_screws")
        show("check_prints")
    print(f"\n{len(open_points)} open point(s), for the cable mock-up")
    for point in open_points:
        print("  " + point)
    print(f"{len(failures)} failure(s)")
    for f in failures:
        print("  " + f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
