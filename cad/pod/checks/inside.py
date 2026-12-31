"""Inside the pod: room for plugs and air, the order of taking it apart, the lid, nuts and cables."""

from __future__ import annotations

import math

import cadquery as cq
import numpy as np

import pod.params as P
import pod.parts as R
from common.checks import TOUCH, V, compound, nut_prism, result
from pod.checks.groups import POD_INSIDE, POD_ON_LID, POD_OUTSIDE
from pod.checks.head import check_head
from pod.model import from_pan_axis
from pod.checks.ropes import Rope


def check_openings(local: dict[str, cq.Shape]) -> None:
    """What was bought, or will be, passes the wall it goes through, and a rim holds it there."""
    hx, hy, t = P.POD_BASE_L / 2.0, P.POD_BASE_W / 2.0, P.POD_SHELL_T
    shell, lid, cover, floor = (local[n] for n in ("pod_base_shell", "pod_base_lid", "pod_inner_cover", "mic_head_floor"))
    jy, jz, _ = P.POD_JACK
    kx, kz, _ = P.POD_SWITCH
    for name, (body, rim), way in (("charging jack", P.POD_JACK_BODY, lambda d: R.cyl_x(d, -hx, -hx + t, jy, jz)),
                                   ("push switch", P.POD_SWITCH_BODY, lambda d: R.cyl_y(d, hy - t, hy, kx, kz))):
        free = R.from_pod(way(body)).intersect(shell).Volume() <= TOUCH
        ledge = R.from_pod(way(rim).cut(way(rim - 1.0)))
        held = shell.intersect(ledge).Volume() / ledge.Volume()
        result(free and held >= 0.99, f"{name}: its body, {body:g}, passes the wall, and its rim, {rim:g}, lies on {100 * held:.0f}% of a ring 0.5 wide")
    x = P.POD_WIFI_SLOT[0]
    wire = R.from_pod(R.cyl_y(P.WIFI_CABLE_D, -hy, -hy + t, x, P.POD_WIFI_SLOT[2] + P.WIFI_CABLE_D / 2.0 + 0.1))
    result(wire.intersect(shell).Volume() <= TOUCH, f"Wi-Fi cable: {P.WIFI_CABLE_D:g} thick, passes the right wall")
    width, thick, slot = P.MIC_RIBBON_W, P.MIC_RIBBON_T, (P.INNER_RIBBON[2] + P.INNER_RIBBON[3]) / 2.0
    x, under = P.VOICE_BOARD_LOCAL[0] + P.VOICE_BOARD_SOCKETS[1], P.INNER_COVER[0]
    down = R.from_pod(R.head_slot(width, thick, P.POD_BASE_H - P.POD_LID_T, P.POD_BASE_H + P.HEAD_GAP + P.HEAD_FLOOR_T))
    through = R.from_pod(R.box(x - width / 2.0, x + width / 2.0, slot - thick / 2.0, slot + thick / 2.0, under, under + P.INNER_COVER[1]))
    stuck = [n for n, room, part in (("the head's floor", down, floor), ("the lid", down, lid), ("the inner cover", through, cover)) if room.intersect(part).Volume() > TOUCH]
    result(not stuck, f"microphone ribbon, {width:g} wide: passes the head's floor, the lid and the inner cover" + (" -- not " + ", ".join(stuck) if stuck else ""))


def check_inside(parts: dict[str, cq.Shape]) -> None:
    """Room inside the pod, the lid's fit, and its nuts and cables."""
    print("Inside the pod")
    local = from_pan_axis(parts)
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

    check_openings(local)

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
    # Every part lifts straight out, in the written order (docs/pod/details/body.md, Taking it apart); screws, straps and plugs are off by then.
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
