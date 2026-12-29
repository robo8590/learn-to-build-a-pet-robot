"""Checks the pod's solids: fits, movement, cables, screws and tool access.

    .venv-cad/bin/python cad/check_pod.py          # full, several processes
    .venv-cad/bin/python cad/check_pod.py --quick  # coarse sweep

`params.check()` compares sizes; this compares the solids themselves. It exits
with an error if anything that should pass does not. Overlaps in parts that a
later round redesigns are listed as known, so they cannot be forgotten.
"""

from __future__ import annotations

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

import model as M
import params as P
import pod_parts as R
import so101

V = cq.Vector
TOUCH = 0.01           # mm3: anything below this is contact, not overlap
MIN_GAP = 2.0          # mm: smallest gap allowed between parts that move past each other
MIN_ARM_GAP = 10.0     # mm: smallest gap allowed to the parked arm

PAN_FIXED = {"pod_base_shell", "pod_base_lid", "pan_tower", "pan_tray", "dock_pin_1", "dock_pin_2",
             "sts3215_servo_8_display_pan", "pan_bearing_1", "pan_bearing_2", "cable_bar_1"}
PAN_TURNS = {"pan_hub", "pan_spacer", "pan_coupler", "display_mast", "sts3215_servo_7_display_tilt",
             "cable_bar_2"}
TILTS = {"vesa_bracket", "display_housing_back", "display_housing", "display_lcd", "display_cable_cover",
         "display_ribbon_clamp", "display_lcd_screen", "display_top_rail", "display_camera_adapter",
         "depth_camera_display", "depth_camera_cable"}

POD_INSIDE = {"pod_ups", "nvme_ssd", "pi5_board", "servo_bus_adapter", "audio_amp", "speaker_driver",
              "mic_inmp441", "pod_buck", "pod_ups_cover", "pod_mic_cap", "pod_ribbon_tray",
              "pod_lever_connector_1", "pod_lever_connector_2"}
POD_OUTSIDE = {"pod_power_panel", "wifi_mast_bracket", "wifi_mast_post", "wifi_adapter"}
UNDER_PLATE = {"arm_nut_frame", "ups_module", "estop_switch", "start_button", "motor_relay", "load_switch"}

MAST = ("wifi_mast_bracket", "wifi_mast_post", "wifi_adapter")
MIN_MAST_GAP = 15.0    # mm: to the moving display, up to its stops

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
    return name.startswith(("so101_", "wrist_camera")) or (
        name.startswith("sts3215") and "display" not in name)


def boxes_touch(a: cq.Shape, b: cq.Shape, margin: float = 0.0) -> bool:
    p, q = a.BoundingBox(), b.BoundingBox()
    return (p.xmin <= q.xmax + margin and q.xmin <= p.xmax + margin
            and p.ymin <= q.ymax + margin and q.ymin <= p.ymax + margin
            and p.zmin <= q.zmax + margin and q.zmin <= p.zmax + margin)


# --------------------------------------------------------------------------
def check_static(parts: dict[str, cq.Shape]) -> None:
    print("Overlaps, standing still (display ahead, arm parked)")
    ours = PAN_FIXED | PAN_TURNS | TILTS | POD_INSIDE | POD_OUTSIDE | UNDER_PLATE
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
    """The display module on its own: assembly, plugs, ribbon, weight."""
    print("Display housing: assembly, room for plugs and the ribbon, weight")
    front, back, cover, clamp = (R.PRINTED[n]() for n in (
        "display_housing", "display_housing_back", "display_cable_cover", "display_ribbon_clamp"))
    lcd = R.display_lcd()
    hit = max(lcd.translate(V(-d, 0, 0)).intersect(front).Volume() for d in (0, 1, 2, 3, 4, 6, 8, 11, 14, 17, 20, 25))
    result(hit <= TOUCH, "the display goes straight in from behind")
    gap = min(back.distance(lcd), clamp.distance(lcd))
    result(gap >= 1.0, f"back and ribbon clamp against the display's parts: smallest gap {gap:.1f}")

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
    y = y_socket = P.DISPLAY_HDMI[1]
    mid_hdmi = mid_d
    hits(f"a round HDMI cable's plug, {w:g} x {t:g}, {reach:g} beyond its socket",
         (mid_d - t / 2, mid_d + t / 2, y, y + reach, mid_u - w / 2, mid_u + w / 2), closed)
    hits("the same plug on its way in, cable cover off",
         (mid_d - t / 2, mid_d + t / 2, y, y + 60, mid_u - w / 2, mid_u + w / 2), {"housing": front, "back": back})
    hits("a round HDMI cable, 6.5 thick, leaving to the rear",
         (mid_d, P.BAY_D[1] - P.BAY_WALL, P.DISPLAY_HOUSING_W / 2.0 + 1.0, y + reach, mid_u - 3.3, mid_u + 3.3), closed)
    gap = P.BAY_D[1] - P.BAY_WALL - P.DISPLAY_HOUSING_DEPTH
    result(gap >= 6.5, f"cables leave the bay toward the middle through a {gap:g} gap behind the back")
    w, t, reach = P.PLUG_USB
    mid_d = sum(P.DISPLAY_USB_SIZE[1:]) / 2.0
    for (u, _, y), name in zip(P.DISPLAY_USB, ("power", "touch")):
        hits(f"the {name} plug, {reach:g} beyond its socket",
             (mid_d - t / 2, mid_d + t / 2, y, y + reach, u - w / 2, u + w / 2), closed)
        hits(f"the {name} lead leaving to the rear",
             (mid_d, P.BAY_D[1] - P.BAY_WALL, P.DISPLAY_HOUSING_W / 2.0 + 1.0, y + reach, u - 3.0, u + 3.0), closed)
    # The flat ribbon: from its fold at the middle to the bay, a fold down, a fold
    # back, then into a straight end piece.
    half = P.RIBBON_W / 2.0
    w, t, long, inside = P.HDMI_END
    y_end = y_socket + long - inside                    # the ribbon leaves the end piece here
    y_out = y_end + P.RIBBON_END_STIFF + P.RIBBON_W     # outer edge of the ribbon where it runs down
    end_box = (mid_hdmi - t / 2, mid_hdmi + t / 2, y_socket + 0.1, y_end, mid_u - w / 2, mid_u + w / 2)
    hits(f"a straight HDMI end piece for the ribbon, {w:g} x {t:g} x {long:g}", end_box, closed)
    everything = dict(closed, display=lcd, clamp=clamp)
    everything["end piece"] = R.dbox(*end_box)
    hits("the ribbon inside, from the fold at the middle to the fold in the bay",
         (*P.RIBBON_LANE_D, -half, y_out, P.RIBBON_LANE_U - half, P.RIBBON_LANE_U + half), everything)
    lane0 = min(P.RIBBON_LANE_D[0], mid_hdmi - 0.5)
    hits("the ribbon in the bay, down to the end piece",
         (lane0, P.RIBBON_LANE_D[1], y_end + 0.1, y_out, mid_u - half, P.RIBBON_LANE_U + half), everything)
    result(P.BAY_Y1 - P.BAY_WALL - y_out >= 0.5, f"last fold to the cable cover: {P.BAY_Y1 - P.BAY_WALL - y_out:.1f}")
    result(P.RIBBON_LANE_U - half > mid_u + w / 2, "the ribbon passes above the end piece")

    # Its length, along the middle line.
    keep = P.pod_keepouts()["ribbon run"]
    y_down = y_out - half
    pieces = {
        "in the pod": P.pod_ribbon_length(),
        "up to the tower clamp": P.POD_BASE_H - keep[4] + P.PAN_CLAMP_STRAP_Z[1],
        "pan loop": P.RIBBON_PAN_LOOP,
        "mast clamp": P.MAST_CLAMP_STRAP[0],
        "tilt loop": P.RIBBON_TILT_LOOP,
        "yoke to the first fold": R.deep(back_edge()) - (P.DISPLAY_TILT_OFFSET_X + P.VESA_STANDOFF_DX - P.VESA_BRACKET_T)
        + P.RIBBON_LANE_U - P.YOKE_RIBBON_Z,
        "inside the housing": y_down,
        "down and back to the end piece": P.RIBBON_LANE_U - mid_u + y_down - y_end,
    }
    total = sum(pieces.values())
    spare = P.RIBBON_LENGTH - total
    result(spare >= P.POD_LID_SLACK, f"HDMI ribbon: route about {total:.0f}, so {P.RIBBON_LENGTH:g} leaves {spare:.0f} spare, of which "
           f"{P.POD_LID_SLACK:g} are for opening the lid: " + ", ".join(f"{k} {v:.0f}" for k, v in pieces.items()))
    # Spare in the pod: a flat S, one leg forward and one back more than the straight run.
    run, r = keep[1] - keep[0], P.RIBBON_BEND_MIN
    holds = 2 * run - 4 * r + 2 * math.pi * r
    result(holds >= spare and keep[5] - keep[4] >= 2 * r + 1.0,
           f"its spare fits in the ribbon tray: a flat S with bends of {r:g} holds {holds:.0f}")
    lo, hi = R.ribbon_slot()
    result(P.RIBBON_SLOT_R >= P.RIBBON_BEND_MIN, f"standing bend at the slot {P.RIBBON_SLOT_R:g}, slot {hi - lo:.1f} high")

    # Weight, solid PETG at 1.27: the values in params.py must not be lower.
    grams = [(R.PRINTED[n](), 1.27 / 1000.0) for n in (
        "display_housing", "display_housing_back", "display_cable_cover", "display_ribbon_clamp", "vesa_bracket", "display_top_rail",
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
    rover = compound(s for n, s in parts.items() if n not in PAN_FIXED | PAN_TURNS | TILTS | POD_INSIDE | POD_OUTSIDE and not is_arm(n))
    result(rover.distance(mast) >= 5.0, f"mast to the rover: smallest gap {rover.distance(mast):.0f}")
    arm = compound(s for n, s in parts.items() if is_arm(n))
    result(arm.distance(mast) >= MIN_ARM_GAP, f"mast to the parked arm: {arm.distance(mast):.0f}")
    # The same post in the table foot, and the nuts of both.
    def straight(shape: cq.Shape) -> cq.Shape:
        return R.mast_straight(shape).Solids()[0]
    foot, post = R.PRINTED["wifi_table_foot"](), straight(R.PRINTED["wifi_mast_post"]())
    bracket = straight(R.PRINTED["wifi_mast_bracket"]())
    result(foot.intersect(post).Volume() <= TOUCH, f"the post fits the table foot: overlap {foot.intersect(post).Volume():.3f} mm3")
    face, t0, t1, _, _ = P.WIFI_POST
    x, mid = face - P.WIFI_NUT[2] - P.WIFI_NUT[1] + 0.2, (t0 + t1) / 2.0
    ok = True
    for z in P.WIFI_POST_SCREW_Z:
        for away in (0.0, 5.0, 10.0, 20.0):
            r = 5.5 / math.sqrt(3)
            wire = cq.Wire.makePolygon([V(x, mid + away + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in range(0, 360, 60)], close=True)
            nut = cq.Solid.extrudeLinear(wire, [], V(2.4, 0, 0))
            ok = ok and max(nut.intersect(s).Volume() for s in (foot, bracket)) <= TOUCH
    result(ok, "steel M3 nuts slide in from the side, bracket and foot")
    grams = [(foot.Volume() * 1.27e-3 * 0.6, foot.Center()), (post.Volume() * 1.27e-3 * 0.8, post.Center()),
             (50.0, V(0, 0, P.WIFI_MAST_Z + P.WIFI_SIZE[2] / 2.0))]
    high = P.WIFI_MAST_Z + P.WIFI_SIZE[2] - P.WIFI_FLANGE[1] + P.WIFI_FOOT[4]

    def tips(more: list) -> float:
        total = sum(m for m, _ in grams + more)
        cx, cy = (sum(m * getattr(c, k) for m, c in grams + more) / total for k in ("x", "y"))
        return total * 9.81e-3 * min(cx - P.WIFI_FOOT[0], P.WIFI_FOOT[1] - cx, cy - P.WIFI_FOOT[2], P.WIFI_FOOT[3] - cy) / high

    print(f"  note  on the table foot: about {sum(m for m, _ in grams):.0f} g, tips with {tips([]):.1f} N at the adapter's top, so it needs a clamp or tape; "
          f"a 500 g weight on the plate in front of the post makes it only {tips([(500.0, V(22.0, -10.0, 0))]):.1f}")
    # Arm on the lid instead of the display: angle and distance from its pan axis.
    base = np.array([P.ARM_DOCK_LID_X - P.POD_BASE_CENTRE_X, 0.0])
    pts = [np.array([v.X - P.POD_BASE_CENTRE_X, v.Y]) - base for v in mast.Vertices() if v.Z > P.POD_BASE_TOP_Z]
    ang = [math.degrees(math.atan2(v[1], v[0])) for v in pts]
    near = min(np.hypot(*v) for v in pts)
    print(f"  note  arm on the lid: the mast is {near:.0f} or more from its pan axis, between {min(ang):.0f} and {max(ang):.0f} degrees; "
          f"its pan limit is +/-{P.SO101_PAN_SOFT_DEG:g} (soft)")


def check_arm(parts: dict[str, cq.Shape]) -> None:
    """The arm on the rover and on the table: bolts, parked pose, loads, tipping."""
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
    low = compound(s for n, s in parts.items() if n not in POD_INSIDE and s.BoundingBox().zmin < P.UPPER_Z)
    gap = min(low.distance(R.box(*b)) for b in (P.ESTOP_SOCKET_ROOM, P.ESTOP_PLUG_ROOM))
    result(gap > 0.5, f"space for the cabled stop's socket and plug under the base plate is free: smallest gap {gap:.1f}")
    x0, x1, y0, y1, z0, z1 = P.HUB_ROOM
    gap = min(low.distance(R.box(x0, x1, y0 - P.HUB_PLUGS, y1 + P.HUB_PLUGS, z0, z1)), low.distance(R.box(*P.HUB_ROOM)))
    result(gap > 0.5, f"space for the USB hub and its plugs under the base plate is free: smallest gap {gap:.1f}, {z0:.0f} above the floor")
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
    result(max(-b.ymin, b.ymax) <= wheel and b.xmax <= P.DOCK_PIN_TIP_X,
           f"parked: x up to {b.xmax:.0f}, y {b.ymin:.0f}..{b.ymax:.0f}, inside the wheels and behind the dock pins; top {b.zmax:.0f}")
    out, wide, high = P.SO101_PARK_ROOM
    px = [P.POD_PANEL_JACK[0], P.POD_PANEL_SWITCH[0]]
    pz = [P.POD_PANEL_JACK[1], P.POD_PANEL_SWITCH[1]]
    mx, mz, wall = sum(px) / 2 + P.POD_BASE_CENTRE_X, sum(pz) / 2 + P.POD_BASE_BOTTOM_Z, P.POD_BASE_W / 2.0
    hand = R.box(mx - wide / 2, mx + wide / 2, wall, wall + out, mz - high / 2, mz + high / 2)
    result(arm.distance(hand) > 0.0, f"parked: a hand's room, {out:g} out from the charge jack and the switch, is free; the arm is {arm.distance(hand):.0f} further")
    sx, face, sz, _ = P.START_BUTTON
    hand = R.box(sx - 50, sx + 50, face - 60, face, sz - 40, sz + 40)
    print(f"  note  parked arm to a hand at START: {arm.distance(hand):.0f}")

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

    # Table mode, about the rubber feet.
    a, b_, t = P.TABLE_PLATE
    feet = (P.TABLE_PLATE_AHEAD - a / 2 + P.TABLE_FEET_IN, P.TABLE_PLATE_AHEAD + a / 2 - P.TABLE_FEET_IN, -b_ / 2 + P.TABLE_FEET_IN, b_ / 2 - P.TABLE_FEET_IN)
    grams = a * b_ * t * P.TABLE_PLATE_KGM3 * 1e-6
    adapter = R.PRINTED["arm_lid_adapter"]()
    on_pod = P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X

    def table(load: float, with_plate: bool = True) -> float:
        edges = feet if with_plate else (-P.POD_BASE_L / 2, P.POD_BASE_L / 2, -P.POD_BASE_W / 2, P.POD_BASE_W / 2)
        worst = 99.0
        for p in range(-110, 111, 5):
            m, c = so101.centre_of_mass({**P.SO101_STRETCH, "shoulder_pan": p}, (P.ARM_DOCK_LID_X - P.POD_BASE_CENTRE_X, 0.0, 0.0), load)
            items = [(P.TABLE_POD_G, 0.0, 0.0), (adapter.Volume() * 1.27e-3, adapter.Center().x + on_pod, 0.0), (m, c[0], c[1])]
            items += [(grams, P.TABLE_PLATE_AHEAD, 0.0)] if with_plate else []
            for i, sign, edge in ((1, -1, edges[0]), (1, 1, edges[1]), (2, -1, edges[2]), (2, 1, edges[3])):
                arms = [q[0] * sign * (edge - q[i]) for q in items]
                tip = -sum(v for v in arms if v < 0)
                if tip > 0:
                    worst = min(worst, sum(v for v in arms if v > 0) / tip)
        return worst

    result(table(250.0) >= P.TIP_MARGIN, f"table, plate {a:g} x {b_:g}, {grams:.0f} g, about its feet: holds {table(250.0):.1f} times the tipping moment with 250 g "
           f"at full reach, {table(500.0):.1f} with 500 g; without the plate {table(250.0, False):.1f}, so it would fall")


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


def check_inside(parts: dict[str, cq.Shape]) -> None:
    """Room inside the pod, the lid's fit, and its nuts and cables."""
    print("Inside the pod")
    local = {n: s.translate(V(-P.DISPLAY_MAST_X, 0, -P.POD_BASE_TOP_Z)) for n, s in parts.items()}
    shell, lid = local["pod_base_shell"], local["pod_base_lid"]
    inside = {n: local[n] for n in POD_INSIDE}
    owner = {"usb and network plugs": {"pi5_board"}, "usb-c plug": {"pi5_board"}, "hdmi plug": {"pi5_board"},
             "pin header plugs": {"pi5_board"}, "pin header wires": {"pi5_board"}, "sd card": {"pi5_board"},
             "ups leads": {"pod_ups"}, "ups header plug and wires": {"pod_ups"},
             "adapter power wires": {"servo_bus_adapter"},
             "servo plugs": {"servo_bus_adapter"}, "amp wires": {"audio_amp"}, "microphone wires": {"mic_inmp441"}}
    bad = []
    keep = {n: R.from_pod(R.box(*b)) for n, b in P.pod_keepouts().items()}
    for name, room in keep.items():
        for other, solid in {"shell": shell, "lid": lid, **inside}.items():
            if other not in owner.get(name, ()) and room.intersect(solid).Volume() > TOUCH:
                bad.append(f"{name} hits {other}")
    result(not bad, f"{len(keep)} plug, lead and cable spaces are free" + (" -- " + "; ".join(bad) if bad else ""))
    tall = max(solid.BoundingBox().zmax for solid in inside.values())
    gap = min((lid.distance(solid), n) for n, solid in inside.items())
    result(gap[0] >= 1.5, f"lid, ribs and bosses above the boards: smallest gap {gap[0]:.1f} at {gap[1]}, tallest board {P.POD_BASE_H + tall:.1f} high")

    # Lid fit. It rests on the walls, so measure the part below the wall tops.
    top = -P.POD_LID_T
    low = lid.intersect(R.box(-200, 200, -200, 200, -40, top - 0.05))
    gap = low.distance(shell)
    result(abs(gap - P.POD_LIP_GAP) < 0.05, f"lid lip to shell: gap {gap:.2f}, wanted {P.POD_LIP_GAP:g}")
    module = compound([lid, local["dock_pin_1"], local["dock_pin_2"]])
    still = compound([shell] + list(inside.values()) + [local[n] for n in POD_OUTSIDE])
    lift = 12.0
    hit = max(module.translate(V(0, 0, h)).intersect(still).Volume() for h in (0.5, 3.0, 6.0, lift))
    x = -P.POD_BASE_L / 2.0 + P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X
    for a in (10, 25, 45, 70, 90):
        tipped = module.translate(V(0, 0, lift)).rotate(V(x, 0, top + lift), V(x, 1, top + lift), -a)
        hit = max(hit, tipped.intersect(still).Volume())
    result(hit <= TOUCH, f"lid lifts {lift:g} straight up, then tips back 90 degrees over the rear wall, past the Wi-Fi mast")
    # Distance a cable must follow when the lid is tipped back: it leaves the run and the slot.
    sx = P.DOCK_CABLE_SLOT_DX
    run = np.array([sx, -P.DOCK_CABLE_SLOT[1] / 2.0, P.POD_CABLE_RUN_Z - P.POD_BASE_H])
    slot = np.array([sx, 0.0, 0.0])
    c = np.array([x, 0.0, top + lift])
    rel = slot + (0, 0, lift) - c
    ends = [c + np.array([math.cos(b) * rel[0] - math.sin(b) * rel[2], 0, math.sin(b) * rel[0] + math.cos(b) * rel[2]])
            for b in (math.radians(a) for a in range(0, 91, 10))]
    more = max(np.linalg.norm(e - run) for e in ends) - np.linalg.norm(slot - run)
    result(more + 5.0 <= P.POD_LID_SLACK, f"tipping the lid back pulls {more:.0f} of cable; {P.POD_LID_SLACK:g} spare is stored")

    # Nuts: slide in from the inside, then sit over the bolt.
    ok, z = True, P.POD_NUT_Z + 0.2
    for px, py, side in P.POD_POSTS:
        for far in (0.0, 4.0, 8.0, 12.0):
            nut = R.from_pod(nut_prism(z, 3.2, px + side * far, py))
            ok = ok and nut.intersect(shell).Volume() <= TOUCH
    result(ok, f"{len(P.POD_POSTS)} M4 nuts slide into their posts")

    # Round cables: level from the USB plugs, then up through the slot.
    half = P.CABLE_BUNDLE_D / 2.0
    cx = sx - P.DOCK_CABLE_SLOT[0] / 2.0 + half
    a = (cx, -36.0, P.POD_CABLE_RUN_Z - P.POD_BASE_H)
    b = (cx, 0.0, -P.DOCK_BOSS_DEPTH)
    r = min(abs(a[1]), b[2] - a[2])
    rope = Rope(a, (0, 1, 0), b, (0, 0, 1), abs(a[1]) + (b[2] - a[2]) - (2 - math.pi / 2) * r)
    rope.settle(np.zeros_like)
    result(rope.bend_radius() >= P.CABLE_BEND_R - 0.5,
           f"round cables turning up into the slot: smallest bend radius {rope.bend_radius():.0f}, want {P.CABLE_BEND_R:g}")
    gap = compound([shell, lid] + list(inside.values())).distance(rope.edge()) - half
    result(gap >= 0.0, f"round cables under the lid: smallest gap {gap:.1f}")

    # Rover bolts: room below the upper plate for the head and a spanner.
    near = compound(s for n, s in parts.items() if n != "upper_plate" and not n.startswith("pod_"))
    room = []
    for wx, wy in P.POD_BASE_BOLTS:
        head = R.cyl(16.0, P.UPPER_Z - 10.0, P.UPPER_Z, wx, wy)
        room.append(near.intersect(head).Volume())
    result(max(room) <= TOUCH, f"{len(room)} rover bolts: 10 free below the upper plate for head and spanner")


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
    """The loop from the upper clamp, round the cradle, to the strap on the
    outside of the yoke arm beside the tilt axis (mast frame)."""
    half = P.CABLE_BUNDLE_D / 2.0
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    back = ax - P.SERVO_BODY_A[1] - P.SERVO_FIT - P.MAST_CRADLE_WALL
    cheek = P.MAST_TILT_Y0 + P.SERVO_TOP_FACE[3] + P.SERVO_FIT + P.MAST_CRADLE_WALL
    arm = R.yoke_faces()[1] + P.YOKE_ARM_T
    tall = P.SERVO_BODY_HALF_V + P.SERVO_FIT + P.MAST_CRADLE_WALL
    reach = P.SERVO_HORN_D / 2.0 + 0.4                       # strap sits between horn and plate
    out = {}
    start = None
    for t in tilts:
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        dx, dz = R.mast_face_dir()
        x0, z0 = R.mast_face_point(P.MAST_CLAMP_STRAP[0] / 2.0, P.CABLE_BAR_T + half)
        rope = Rope((x0, 0, z0), (dx, 0, dz),
                    (ax + reach * c, arm + half, az + reach * s), (c, 0, s), P.CABLE_TILT_LOOP, start,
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


class Ribbon:
    """A flat ribbon: two edges that cannot stretch, tied together, so it bends
    across its thin side, twists, and resists bending in its own plane."""

    N = 41

    def __init__(self, a, a_dir, a_wide, b, b_dir, b_wide, length: float, start=None, bulge=(0, 0, 0)):
        w = P.RIBBON_W / 2.0
        self.h = h = length / (self.N - 1)
        a, a_dir, a_wide, b, b_dir, b_wide = (np.array(v, float) for v in (a, a_dir, a_wide, b, b_dir, b_wide))
        self.ends = (np.stack([[p - w * a_wide, p + w * a_wide] for p in (a, a + h * a_dir)]),
                     np.stack([[p - w * b_wide, p + w * b_wide] for p in (b - h * b_dir, b)]))
        if start is None:
            t = np.linspace(0, 1, self.N)[:, None]
            mid = a + (b - a) * t + np.sin(math.pi * t) ** 2 * np.array(bulge, float)
            wide = a_wide + (b_wide - a_wide) * t
            wide /= np.linalg.norm(wide, axis=1, keepdims=True)
            start = np.stack([mid - w * wide, mid + w * wide], 1)
        self.x = self._full(start[2:-2])

    def _full(self, inner):
        return np.concatenate([self.ends[0], inner.reshape(-1, 2, 3), self.ends[1]])

    def settle(self, depth) -> float:
        h, w, stiff = self.h, P.RIBBON_W, 2000.0
        diagonal = math.hypot(h, w)

        def energy(flat):
            x = self._full(flat)
            grad = np.zeros_like(x)
            bend = x[:-2] - 2 * x[1:-1] + x[2:]
            total = (bend ** 2).sum()
            grad[:-2] += 2 * bend
            grad[1:-1] -= 4 * bend
            grad[2:] += 2 * bend
            for p, q, rest in ((np.s_[:-1], np.s_[1:], h), (np.s_[:, 0], np.s_[:, 1], w),
                               (np.s_[:-1, 0], np.s_[1:, 1], diagonal), (np.s_[:-1, 1], np.s_[1:, 0], diagonal)):
                d = x[q] - x[p]
                n = np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9)
                total += stiff * ((n - rest) ** 2).sum()
                pull = 2 * stiff * (n - rest) * d / n
                grad[q] += pull
                grad[p] -= pull
            out = depth(x.reshape(-1, 3)).reshape(x.shape)
            total += 20.0 * (out ** 2).sum()
            grad -= 40.0 * out
            return total, grad[2:-2].ravel()

        best = minimize(energy, self.x[2:-2].ravel(), jac=True, method="L-BFGS-B",
                        options={"maxiter": 15000, "maxfun": 20000, "maxcor": 40})
        self.x = self._full(best.x)
        return float(best.fun)

    def strain(self) -> float:
        return float(np.abs(np.linalg.norm(np.diff(self.x, axis=0), axis=2) / self.h - 1).max())

    def bend_radius(self) -> float:
        middle = copy.copy(self)
        middle.x = self.x.mean(axis=1)
        return Rope.bend_radius(middle)

    def edges_from(self) -> list[np.ndarray]:
        return [self.x[:, 0], self.x[:, 1], self.x.mean(axis=1)]

    def edges(self) -> cq.Compound:
        return cq.Compound.makeCompound([cq.Edge.makeSpline([V(*p) for p in line[::2]])
                                         for line in (self.x[:, 0], self.x[:, 1], self.x.mean(axis=1))])


def pan_ribbons(pans: list[float]) -> dict[float, Ribbon]:
    thin = P.RIBBON_T / 2.0
    foot = P.PAN_HUB_TOP_Z + P.MAST_FOOT_T
    dx, dz = R.mast_face_dir()
    end_x, end_z = R.mast_face_point(-P.MAST_CLAMP_STRAP[0] / 2.0, thin)
    corner = R.mast_face_point(0.0, 0.0)
    into = np.array([[dx, 0, dz], [0, 1, 0], [-dz, 0, dx]])
    out: dict[float, Ribbon] = {}
    warm = None
    for p in sorted({abs(q) for q in pans}):
        def depth(x, p=p):
            flat = (turn(x, -p) - (corner[0], 0, corner[1])) @ into.T
            mast = out_of_box(flat, ((foot - corner[1]) / dz, -P.MAST_POST_HALF_Y, -50),
                              (60, P.MAST_POST_HALF_Y, thin)) @ into
            # the lug turns with the mast; a full ring that size is the safe side
            return (out_of_round(x, P.PAN_TOWER_D / 2.0 + thin, P.PAN_TOWER_H + thin)
                    + out_of_round(x, P.PAN_HUB_LUG_R + thin, P.PAN_HUB_TOP_Z + thin) + turn(mast, p))

        # Several starts, keeping the gentlest shape: one start alone can end in a false fold.
        tries = []
        for start, bulge in ((warm, 0), (None, -15), (None, -25), (None, -40)):
            if start is None and not bulge:
                continue
            r = Ribbon((P.PAN_CLAMP_X - thin, 0, P.PAN_CLAMP_STRAP_Z[1]), (0, 0, 1), (0, 1, 0),
                       turn(np.array([end_x, 0.0, end_z]), p), turn(np.array([dx, 0.0, dz]), p),
                       turn(np.array([0.0, 1.0, 0.0]), p), P.RIBBON_PAN_LOOP, start, (bulge, 0, 0))
            tries.append((r.settle(depth), r))
        best = min(tries, key=lambda t: t[0])[1]
        warm = best.x
        out[p] = best
        if p:
            out[-p] = other = copy.copy(best)
            other.x = best.x[:, ::-1] * (1, -1, 1)
    return out


def tilt_ribbons(tilts: list[float]) -> dict[float, Rope]:
    """Middle line of the ribbon from the mast clamp, over the cradle roof, to
    the yoke's top notch. It stays in the plane Y = 0: only easy-way bending."""
    thin = P.RIBBON_T / 2.0
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    back = ax - P.SERVO_BODY_A[1] - P.SERVO_FIT - P.MAST_CRADLE_WALL - thin
    top = az + P.SERVO_BODY_HALF_V + P.SERVO_FIT + P.MAST_CRADLE_WALL + thin
    dx, dz = R.mast_face_dir()
    x0, z0 = R.mast_face_point(P.MAST_CLAMP_STRAP[0] / 2.0, thin)
    reach, up = P.VESA_STANDOFF_DX - P.VESA_BRACKET_T, P.YOKE_RIBBON_Z

    def depth(x):
        out = np.zeros_like(x)
        for i, (px, _, pz) in enumerate(x):
            if px > back and px < P.MAST_CRADLE_ROOF_X + thin and pz < top:
                if px - back < top - pz and pz < top - 6:
                    out[i, 0] = back - px
                else:
                    out[i, 2] = top - pz
        return out

    ropes = {}
    for t in tilts:
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        tries = []
        for bulge in ((-35, 0, 45), (-20, 0, 35), (-45, 0, 30)):
            r = Rope((x0, 0, z0), (dx, 0, dz), (ax + reach * c - up * s, 0, az + reach * s + up * c), (c, 0, s),
                     P.RIBBON_TILT_LOOP, None, bulge)
            r.settle(depth)
            bend = r.x[:-2] - 2 * r.x[1:-1] + r.x[2:]
            tries.append(((bend ** 2).sum() + 50 * abs(r.stretch()), r))
        ropes[t] = min(tries, key=lambda q: q[0])[1]
    return ropes


def ribbon_report(name: str, radius: tuple[float, float], stretch: float, where: str) -> None:
    result(stretch < 0.01, f"{name}: free length is enough at every angle (stretch {100 * stretch:.1f}%)")
    result(radius[0] >= P.RIBBON_BEND_MIN,
           f"{name}: smallest bend radius {radius[0]:.1f} at {where} {radius[1]:g}, own limit {P.RIBBON_BEND_MIN:g}")
    if radius[0] < P.RIBBON_BEND_GOAL:
        open_point(f"{name}: bends to {radius[0]:.1f}, below our goal of {P.RIBBON_BEND_GOAL:g} for moving bends; the mock-up must decide")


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


def ribbon_pan_pose(job: tuple) -> tuple[float, ...]:
    p, ribbon = job
    local = _STATE["local"]
    lines = ribbon.edges()
    seen = lines.rotate(V(0, 0, 0), V(0, 0, 1), -p)
    return (local["pan_tower"].distance(lines), local["pan_hub"].distance(seen), local["display_mast"].distance(seen),
            )


def ribbon_tilt_pose(job: tuple) -> tuple[float, ...]:
    t, rope, round_one = job
    local = _STATE["local"]
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
    # on through the plate, to the back of the display
    x = np.vstack([rope.x[::2], rope.x[-1] + (P.VESA_BRACKET_T - 0.5) * np.array([c, 0, s])])
    w = P.RIBBON_W / 2.0
    lines = cq.Compound.makeCompound([cq.Edge.makeSpline([V(p[0], y, p[2]) for p in x]) for y in (-w, 0, w)])
    return (local["display_mast"].distance(lines), about_local_tilt(local["vesa_bracket"], t).distance(lines),
            least(tilted(t, ("vesa_bracket", "display_housing_back")), boxed([lines])), round_one.edge().distance(lines))


def check_ribbon(parts: dict[str, cq.Shape], quick: bool) -> None:
    print(f"Flat HDMI ribbon {P.RIBBON_W:g} x {P.RIBBON_T:g} (settled shape, an estimate)")
    pans = steps(-P.DISPLAY_PAN_MECH_DEG, P.DISPLAY_PAN_MECH_DEG, 55.0 if quick else 22.0)
    tilts = steps(P.DISPLAY_TILT_MECH_DOWN_DEG, P.DISPLAY_TILT_MECH_UP_DEG, 25.0 if quick else 15.0)
    tilts = [P.DISPLAY_TILT_STOP_DEG[0], *tilts, P.DISPLAY_TILT_STOP_DEG[1]]     # as far as a hand can push it
    thin = P.RIBBON_T / 2.0

    radius, strain = (1e9, 0.0), 0.0
    low = {n: (1e9, 0.0) for n in ("pan_tower", "pan_hub", "display_mast", "display")}
    ribbons = pan_ribbons(pans)
    for p, ribbon in ribbons.items():
        radius = min(radius, (ribbon.bend_radius(), p))
        strain = max(strain, ribbon.strain())
    for p, gaps in zip(ribbons, shared(ribbon_pan_pose, list(ribbons.items()))):
        for n, d in zip(("pan_tower", "pan_hub", "display_mast"), gaps):
            low[n] = min(low[n], (d - thin, p))
    poses = [(p, t, ribbons[p].edges_from()) for p in sorted(ribbons) for t in tilts]
    d, i = lowest(loop_bound, loop_gap, poses)
    low["display"] = (d - thin, poses[i][0])
    ribbon_report("ribbon pan loop", radius, strain, "pan")
    result(low["display"][0] >= MIN_GAP, f"ribbon pan loop against display: smallest gap {low['display'][0]:.1f} at pan {low['display'][1]:g}")
    for n, label in (("pan_tower", "tower (rounded rim)"), ("pan_hub", "hub and its lug (rounded)"), ("display_mast", "mast")):
        result(low[n][0] >= -0.5, f"ribbon pan loop may rest on {label}: {low[n][0]:.1f} at pan {low[n][1]:g}")

    radius, stretch = (1e9, 0.0), 0.0
    low = {n: (1e9, 0.0) for n in ("mast", "yoke", "display", "round")}
    rounds = tilt_ropes(tilts)
    ropes = tilt_ribbons(tilts)
    for (t, rope), gaps in zip(ropes.items(), shared(ribbon_tilt_pose, [(t, r, rounds[t]) for t, r in ropes.items()])):
        radius = min(radius, (rope.bend_radius(), t))
        stretch = max(stretch, rope.stretch())
        for key, d, less in zip(("mast", "yoke", "display", "round"), gaps, (thin, thin, thin, P.CABLE_BUNDLE_D / 2.0 + thin)):
            low[key] = min(low[key], (d - less, t))
    ribbon_report("ribbon tilt loop", radius, stretch, "tilt")
    result(low["yoke"][0] >= MIN_GAP, f"ribbon in the yoke notch: smallest gap {low['yoke'][0]:.1f} at tilt {low['yoke'][1]:g}")
    result(low["mast"][0] >= -0.5, f"ribbon may rest on the mast and cradle roof (rounded): {low['mast'][0]:.1f} at tilt {low['mast'][1]:g}")
    result(low["display"][0] >= MIN_GAP, f"ribbon tilt loop against display: smallest gap {low['display'][0]:.1f} at tilt {low['display'][1]:g}")
    # The two loops are settled one at a time, so they can end in the same place.
    half = P.CABLE_BUNDLE_D / 2.0
    bundles = pan_ropes(pans)
    both = min((bundles[p].edge().distance(ribbon.edges()) - half - thin, p) for p, ribbon in ribbons.items())
    for name, (gap, angle) in (("pan", both), ("tilt", low["round"])):
        if gap < 0:
            thin_bundle = P.DEPTH_CAM_CABLE[0] * (1 + math.sqrt(2))        # four cables, each as thick as the camera's
            left = -gap - (P.CABLE_BUNDLE_D - thin_bundle) / 2.0
            print(f"  note  {name} loop: with the flat ribbon the bundle is four cables, at most {thin_bundle:.0f} thick, not {P.CABLE_BUNDLE_D:g}; "
                  f"that leaves about {left:.1f} of overlap")
            open_point(f"ribbon and round cables want the same space in the {name} loop: {-gap:.1f} overlap at {name} {angle:g}; "
                       "test the mock-up with every cable fitted")
        else:
            result(True, f"ribbon and round cables stay apart in the {name} loop: {gap:.1f} at {name} {angle:g}")


def cable_pan_pose(job: tuple) -> tuple:
    p, rope = job
    local = _STATE["local"]
    edge = rope.edge()
    seen = boxed([edge.rotate(V(0, 0, 0), V(0, 0, 1), -p)])       # as seen from the mast
    edge = boxed([edge])
    return (least(kept("local arm", lambda: boxed(s for n, s in local.items() if is_arm(n))), edge),
            least(kept("local still", lambda: boxed(local[n] for n in ("pan_tower", "pod_base_lid", "cable_bar_1"))), edge),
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
        for name, d in zip(("parked arm", "tower and lid", "hub and mast"), gaps):
            nearest(low, name, d - half, f"pan {p:g}")
    poses = [(p, t, [r.x]) for p, r in ropes.items() for t in tilts]
    d, i = lowest(loop_bound, loop_gap, poses)
    nearest(low, "display", d - half, f"pan {poses[i][0]:g}, tilt {poses[i][1]:g}")
    result(stretch < 0.01, f"pan loop: {P.CABLE_PAN_LOOP:g} free length is enough at every pan angle (stretch {100 * stretch:.1f}%)")
    result(radius[0] >= P.CABLE_BEND_R, f"pan loop: smallest bend radius {radius[0]:.0f} at pan {radius[1]:g}, want {P.CABLE_BEND_R:g}")
    for name in ("display", "parked arm"):
        result(low[name][0] >= MIN_GAP, f"pan loop against {name}: smallest gap {low[name][0]:.1f} at {low[name][1]}")
    for name in ("tower and lid", "hub and mast"):
        result(low[name][0] >= -1.0, f"pan loop may rest on {name}: {low[name][0]:.1f} at {low[name][1]}")
    # Below the lower clamp: up from under the lid, through the slot.
    sx = P.DOCK_CABLE_SLOT_DX - P.DOCK_CABLE_SLOT[0] / 2.0 + half
    a, b = np.array([sx, 0, -P.DOCK_BOSS_DEPTH]), np.array([P.PAN_CLAMP_X - P.CABLE_BAR_T - half, 0, P.PAN_CLAMP_STRAP_Z[0]])
    riser = Rope(a, (0, 0, 1), b, (0, 0, 1), float(np.linalg.norm(b - a)) * 1.015)
    riser.settle(np.zeros_like)
    result(riser.bend_radius() >= P.CABLE_BEND_R,
           f"slot to lower clamp: smallest bend radius {riser.bend_radius():.0f}, want {P.CABLE_BEND_R:g}")
    gap = still.distance(riser.edge()) - half
    result(gap >= -0.5, f"slot to lower clamp may touch the slot edge: {gap:.1f}")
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
    panel = ["display_housing", "display_housing_back", "display_lcd", "display_ribbon_clamp", "display_cable_cover"]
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
        out.append(("lid to shell", (x + off, y, 0), up, 10, 3, 0, 0, 6.0, everything + ["pod_base_lid", "pod_base_shell"] + boards))
        if y:
            out.append(("shell to rover", (x + off, y, -P.POD_BASE_H - P.UPPER_T), down, 12, 4, 0, 0, 0,
                        ["pod_base_shell"] + boards))
    for x, z in P.POD_PANEL_SCREW:
        out.append(("power panel to shell", (x + off, P.POD_BASE_W / 2.0 + P.POD_PANEL_T, z - P.POD_BASE_H), (0, 1, 0),
                    8, 3, 5.5, 3, 5.5, ["pod_base_shell", "pod_power_panel"] + boards))
    flange = P.POD_SPEAKER_LOCAL[0] + P.SPEAKER_T / 2.0 - sum(P.SPEAKER_FLANGE)
    for y, z in R.speaker_holes():       # goes in first: only the shell and the speaker are there
        out.append(("speaker to front wall", (flange + off, y, z - P.POD_BASE_H), (-1, 0, 0), 6, 3, 5.5, 3, 5.5,
                    ["pod_base_shell", "speaker_driver"]))
    cap = P.POD_BASE_L / 2.0 - P.POD_SHELL_T - P.MIC_RING[2] - P.MIC_CAP_T
    for y, z in R.mic_screws():          # before the boards as well
        out.append(("microphone cap to shell", (cap + off, y, z - P.POD_BASE_H), (-1, 0, 0), 6, 2, 4.0, 1.6, 4.0,
                    ["pod_base_shell", "mic_inmp441", "pod_mic_cap"]))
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
            ("UPS cover to standoffs", [h for h in R.ups_holes() if h not in R.tray_ears()],
             P.POD_UPS_Z + P.POD_BOARD_T + P.POD_UPS_STANDOFF + P.POD_UPS_COVER_T, 6, 2.5, 5.0, 2.1),
            ("ribbon tray and UPS cover to standoffs", R.tray_ears(), P.POD_TRAY[4] - 2.3, 10, 2.5, 5.0, 2.1),
            ("servo adapter to shell", R.adapter_holes(), P.SERVO_ADAPTER_Z + P.POD_BOARD_T, 6, 2, 4.0, 1.6)):
        for x, y in holes:
            out.append((group, (x + off, y, z - P.POD_BASE_H), up, length, d, head_d, head_h, 5.0, ["pod_base_shell"] + boards))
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
    y, u = P.RIBBON_CLAMP_SCREW
    for s in (-1, 1):
        out.append(("ribbon clamp to back", (R.deep(R.back_depth() - P.RIBBON_PAD[2] - P.RIBBON_CLAMP[3]), s * y, az + u), (1, 0, 0),
                    6, 2, 4.0, 1.6, 4.0, ["display_housing_back", "display_ribbon_clamp"]))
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
    for x, y in P.DOCK_BOLT_POS:
        out.append(("arm adapter to the lid", (x, y, P.PAN_FLANGE_T), up, 12, 3, 5.5, 3, 5.5, ["arm_lid_adapter", "pod_base_lid"]))
    for x, y, _ in P.POD_POSTS:
        out.append(("table plate to the shell", (x + off, y, -P.POD_BASE_H - P.TABLE_PLATE[2] - 1.0), down, 25, 4, 0, 0, 0,
                    ["pod_base_shell"] + boards))
    a, half = math.radians(P.STAND_TILT_DEG), sum(P.WRIST_CAM_HOLES) / 4.0
    fwd = P.WRIST_CAM_BACK + P.WRIST_CAM_BOARD[2]
    for y in (-half, half):
        for z in (-half, half):
            out.append(("wrist camera to its stand", (-6.0 + fwd * math.cos(a) + z * math.sin(a), y, P.STAND_LENS_Z - fwd * math.sin(a) + z * math.cos(a)),
                        (math.cos(a), 0, -math.sin(a)), 20, 2, 4.0, 1.6, 4.0, ["wrist_cam_stand"]))
    return out


def check_screws() -> None:
    print("Screws: head room, thread room and a straight path for the driver")
    solids = {n: make() for n, make in R.PRINTED.items()}
    solids["pan_servo"], solids["tilt_servo"] = R.pan_servo(), R.tilt_servo()
    solids["bearings"] = compound(R.pan_bearings())
    solids["display_lcd"] = R.display_lcd()
    solids.update(R.pod_contents())
    solids.update({f"pod_lever_connector_{i + 1}": s for i, s in enumerate(R.lever_connectors())})
    solids["depth_camera_display"], solids["depth_camera_cable"] = R.depth_camera(), R.camera_cable()
    to_pan = V(-P.DISPLAY_MAST_X, 0, -P.UPPER_TOP_Z - P.POD_BASE_H)
    solids["upper_plate"] = _STATE["parts"]["upper_plate"].translate(to_pan)
    solids["arm_nut_frame_placed"] = _STATE["parts"]["arm_nut_frame"].translate(to_pan)
    groups: dict[str, list[str]] = {}
    for group, seat, out, length, d, head_d, head_h, driver, present in screws():
        bad = groups.setdefault(group, [])
        start = tuple(p + 0.02 * o for p, o in zip(seat, out))
        path = [rod(driver, tuple(p + (head_h + 0.05) * o for p, o in zip(seat, out)), out,
                    120.0 if group.startswith(("speaker", "microphone")) else 150.0)] if driver else []       # the pod is 154 long inside
        if head_d:
            path.append(rod(head_d, start, out, head_h))
        for name in present:
            for shape in path:
                if solids[name].intersect(shape).Volume() > TOUCH:
                    bad.append(f"head or driver hits {name}")
        # Threads may enter an insert hole or a servo hole; the clearance core must be free.
        core = rod(1.5 if d == 2 else d - 0.6, seat, tuple(-o for o in out), length)
        for name in present:
            vol = solids[name].intersect(core).Volume()
            if vol > (0.2 if name.endswith("servo") else TOUCH):
                bad.append(f"thread hits {name} ({vol:.2f} mm3)")
    result(P.PAN_TRAY_LUG_Z[0] - 3.5 >= 0.3, "tray screw heads stay above the lid")
    for group, bad in groups.items():
        count = sum(1 for s in screws() if s[0] == group)
        result(not bad, f"{group}: {count} screws" + (" -- " + "; ".join(sorted(set(bad))) if bad else ""))
    result(sum(s[2] for s in P.POD_SCREWS) == len(screws()),
           f"screw list in params.py matches: {len(screws())} screws in {len(groups)} places")


SECTIONS = {
    "check_static": lambda quick: check_static(_STATE["parts"]),
    "check_inside": lambda quick: check_inside(_STATE["parts"]),
    "check_display": lambda quick: check_display(),
    "check_camera": lambda quick: check_camera(_STATE["parts"]),
    "check_mast": lambda quick: check_mast(_STATE["parts"], quick),
    "swept_outline": lambda quick: swept_outline(),
    "check_screws": lambda quick: check_screws(),
    "check_arm": lambda quick: check_arm(_STATE["parts"]),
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
    parts = {name: solid for name, solid, _ in M.parts(0.0)}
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
        show("swept_outline")
        check_cables(parts, quick)
        check_ribbon(parts, quick)
        show("check_screws")
    print(f"\n{len(open_points)} open point(s), for the cable mock-up")
    for point in open_points:
        print("  " + point)
    print(f"{len(failures)} failure(s)")
    for f in failures:
        print("  " + f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
