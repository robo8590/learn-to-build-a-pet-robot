"""The cable bundle that crosses the pan and the tilt joint."""

from __future__ import annotations

import cadquery as cq
import numpy as np

import pod.params as P
from common.checks import MIN_GAP, V, STATE, boxed, compound, kept, least, lowest, nearest_box, result, rod, shared, steps
from pod.checks.groups import MIC_HEAD, PAN_TURNS, TILTS
from pod.model import from_pan_axis
from pod.checks.ropes import Rope, pan_ropes, sleeve_end, tilt_ropes


def tilted(t: float, without: tuple = ()) -> list[tuple]:
    return kept((t, without), lambda: boxed(about_local_tilt(STATE["local"][n], t) for n in TILTS if n not in without))


def loop_seen(pose: tuple) -> list[tuple]:
    """A pan loop's lines as seen from the mast."""
    p, _, lines = pose
    return boxed(cq.Edge.makeSpline([V(*q) for q in x[::2]]).rotate(V(0, 0, 0), V(0, 0, 1), -p) for x in lines)


def loop_bound(pose: tuple) -> float:
    return nearest_box(tilted(pose[1]), loop_seen(pose))


def loop_gap(job: tuple) -> float:
    pose, limit = job
    return least(tilted(pose[1]), loop_seen(pose), limit)


def cable_pan_pose(job: tuple) -> tuple[float, float, float]:
    p, rope = job
    local = STATE["local"]
    edge = rope.edge()
    seen = boxed([edge.rotate(V(0, 0, 0), V(0, 0, 1), -p)])       # as seen from the mast
    edge = boxed([edge])
    return (least(kept("local still", lambda: boxed(local[n] for n in ("pan_tower", "pod_base_lid", "cable_bar_1"))), edge),
            least(kept("local head", lambda: boxed(local[n] for n in (*MIC_HEAD, "wifi_adapter", "wifi_mast_post"))), edge),
            least(kept("local turning", lambda: boxed(local[n] for n in PAN_TURNS)), seen))


def cable_tilt_pose(job: tuple) -> tuple[float, float]:
    t, rope = job
    edge = boxed([rope.edge()])
    local = STATE["local"]
    return (least(tilted(t, ("vesa_bracket",)), edge),
            min(least(kept("local turning", lambda: boxed(local[n] for n in PAN_TURNS)), edge),
                least(boxed([about_local_tilt(local["vesa_bracket"], t)]), edge)))


def loop_pans(quick: bool) -> list[float]:
    return steps(-P.DISPLAY_PAN_MECH_DEG, P.DISPLAY_PAN_MECH_DEG, 55.0 if quick else 22.0)


def check_cables(parts: dict[str, cq.Shape], quick: bool) -> None:
    half = P.CABLE_BUNDLE_D / 2.0
    print(f"Cables, as one bundle {P.CABLE_BUNDLE_D:g} thick (settled shape, an estimate)")
    pans = loop_pans(quick)
    tilts = steps(P.DISPLAY_TILT_MECH_DOWN_DEG, P.DISPLAY_TILT_MECH_UP_DEG, 25.0 if quick else 15.0)
    tilts = [P.DISPLAY_TILT_STOP_DEG[0], *tilts, P.DISPLAY_TILT_STOP_DEG[1]]     # as far as a hand can push it
    local = from_pan_axis(parts)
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
        for name, d in zip(("tower and lid", "microphone head and Wi-Fi mast", "hub and mast"), gaps):
            nearest(low, name, d - half, f"pan {p:g}")
    poses = [(p, t, [r.x]) for p, r in ropes.items() for t in tilts]
    d, i = lowest(loop_bound, loop_gap, poses)
    nearest(low, "display", d - half, f"pan {poses[i][0]:g}, tilt {poses[i][1]:g}")
    result(stretch < 0.01, f"pan loop: {P.CABLE_PAN_LOOP:g} free length is enough at every pan angle (stretch {100 * stretch:.1f}%)")
    result(radius[0] >= P.CABLE_BEND_R, f"pan loop: smallest bend radius {radius[0]:.0f} at pan {radius[1]:g}, want {P.CABLE_BEND_R:g}")
    for name in ("display", "microphone head and Wi-Fi mast"):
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


def check_sleeve_end() -> None:
    half = P.CABLE_BUNDLE_D / 2.0
    a, b = sleeve_end()
    body = rod(P.CABLE_BUNDLE_D, tuple(a), (0, 1, 0), float(b[1] - a[1]))
    local = STATE["local"]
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
