"""What must hold before any solid is built: sizes against each other."""

from __future__ import annotations

import itertools
import math

from common.sizes import *
from pod.interface import CHARGE_LEAD, CHARGE_LEAD_SLOT, POD_BASE_BOLTS, POD_BASE_CENTRE_X, POD_BASE_L, POD_BASE_W
from rover.params.frame import *
from rover.params.holders import *

WALLS_MIN = [                              # name, thickness, least
    ("the relay rack's wall", RELAY_WALL, 1.6),
    ("the fuse rack's wall", FUSE_WALL, 1.6), ("a rover holder's top", ROVER_DECK_T, 1.6), ("the plastic over an insert in a rover holder", ROVER_DECK_H - M3_INSERT_DEPTH, BTS_SKIN),
    ("the ring round an insert in a rover holder", (ROVER_BOSS[0] - M3_INSERT_D) / 2.0, INSERT_WALL)]


def check() -> list[str]:
    """The findings for the rover alone. A line with FAIL stops every later step."""
    out = []
    out.append(
        f"motor inboard end at Y={MOTOR_INBOARD_Y:.1f} mm, so the gap between "
        f"the left and right motors is {2 * MOTOR_INBOARD_Y:.1f} mm"
    )
    if MOTOR_INBOARD_Y < 2.0:
        out.append("  FAIL: motors collide on the centreline -- increase TRACK")
    out.append(
        f"bracket foot spans Y={BRACKET_FOOT_INNER_Y:.1f}..{BRACKET_FACE_Y:.1f} mm"
    )
    if BRACKET_FOOT_INNER_Y < -(PLATE_W / 2.0):
        out.append("  FAIL: bracket foot hangs off the plate")
    out.append(
        f"axle at Z={AXLE_Z:.1f} mm, base plate underside at Z={BASE_Z:.1f} mm, "
        f"upper deck top at Z={UPPER_TOP_Z:.1f} mm (camera-only; no lidar)"
    )
    bracket_bottom = BASE_Z - BRACKET_FACE_H
    out.append(
        f"ground clearance: {bracket_bottom:.1f} mm under the bracket faces "
        f"(lowest point), {AXLE_Z - MOTOR_DIA / 2.0:.1f} mm under the motors, "
        f"{BASE_Z:.1f} mm under the plate"
    )
    wheel_inner = TRACK / 2.0 - WHEEL_WIDTH / 2.0
    out.append(
        f"wheel inner face clears the plate edge by "
        f"{wheel_inner - PLATE_W / 2.0:.1f} mm"
    )
    if wheel_inner - PLATE_W / 2.0 < 3.0:
        out.append("  WARN: wheel nearly rubs the plate edge -- check WHEEL_WIDTH")
    shaft_tip = BRACKET_FACE_Y - BRACKET_T + MOTOR_SHAFT_LEN
    engage = shaft_tip - BRACKET_FACE_Y
    out.append(
        f"shaft engages the coupling by {engage:.1f} mm "
        f"(coupling spans Y={BRACKET_FACE_Y:.1f}..{wheel_inner:.1f})"
    )
    if engage < 12.0:
        out.append("  WARN: short shaft engagement in coupling -- check MOTOR_SHAFT_LEN")
    if any(abs(x - POD_BASE_CENTRE_X) < POD_BASE_L / 2.0 + 4.0 and abs(y) < POD_BASE_W / 2.0 for x, y in STANDOFF_POS):
        out.append("  FAIL: pod_base fouls corner deck standoffs")
    # Between the decks, two reserved or placed boxes must not share space.
    rooms = {"stop button": ESTOP_ROOM, "relay 1": RELAY_ROOMS[0], "relay 2": RELAY_ROOMS[1], "battery": ROVER_PACK_ROOM,
             "fuses": (FUSE_ROOM[0], FUSE_ROOM[1], FUSE_ROOM[2] - 15.0, FUSE_ROOM[3] + 15.0, BASE_TOP_Z, FUSE_ROOM[5] + FUSE_CAP),
             "ESP32": ESP32_ROOM, "ESP32's USB plug": ESP32_PLUG_ROOM}
    for side, (x0, x1, y0, y1, _z0, z1) in LEVER_ROOMS.items():
        rooms[f"lever connectors, {side}"] = (x0 - LEVER_RACK[0], x1 + LEVER_WIRES, y0, y1, BASE_TOP_Z, z1)
    for sx in (-1, 1):                                      # the motors' cables come up here, and need 15 above the plate
        for sy in (-1, 1):
            cx, cy = sx * WHEELBASE / 2.0, sy * MOTOR_WIRE_SLOT_Y[sx]
            rooms[f"motor cable {corner_label(sx, sy)}"] = (cx - MOTOR_WIRE_SLOT[0] / 2, cx + MOTOR_WIRE_SLOT[0] / 2, cy - MOTOR_WIRE_SLOT[1] / 2,
                                                            cy + MOTOR_WIRE_SLOT[1] / 2, BASE_TOP_Z, BASE_TOP_Z + 15.0)
    for i, (bx, by) in enumerate(LAYOUT_BTS_CENTRES):
        rooms[f"driver {i + 1}"] = (bx - LAYOUT_BTS_SIZE[0] / 2, bx + LAYOUT_BTS_SIZE[0] / 2, by - LAYOUT_BTS_SIZE[1] / 2, by + LAYOUT_BTS_SIZE[1] / 2,
                                    BASE_TOP_Z, BASE_TOP_Z + BTS_DECK_H['F' if bx > 0 else 'R'] + sum(BTS_STACK[:3]))
    for a, b in itertools.combinations(rooms, 2):
        p, q = rooms[a], rooms[b]
        if all(p[k] < q[k + 1] - 1e-6 and q[k] < p[k + 1] - 1e-6 for k in (0, 2, 4)):
            out.append(f"  FAIL: between the decks, {a} and {b} share space")
    for n, (x0, x1, y0, y1, _z0, z1) in rooms.items():
        for x, y in POD_BASE_BOLTS:
            if z1 > UPPER_Z - 10.0 and math.hypot(max(x0 - x, x - x1, 0.0), max(y0 - y, y - y1, 0.0)) < 8.0:
                out.append(f"  FAIL: {n} takes the spanner's room at the pod's bolt {x:g}, {y:g}")
    # The upper plate's thumb screws: a free lane from the side to each of them.
    for x, y in POD_BASE_BOLTS:
        lane = (x - 11.0, x + 9.0, min(y, math.copysign(UPPER_W / 2.0, y)), max(y, math.copysign(UPPER_W / 2.0, y)), 97.0, UPPER_Z)
        for n, q in rooms.items():
            if n != "fuses" and all(lane[k] < q[k + 1] - 1e-6 and q[k] < lane[k + 1] - 1e-6 for k in (0, 2, 4)):
                out.append(f"  FAIL: {n} stands in the way to the pod's thumb screw at {x:g}, {y:g}")
    if ESTOP_BUTTON[0] >= ESTOP_PANEL[0] or ESTOP_GUARD_X >= ESTOP_PANEL[0]:
        out.append("  FAIL: the stop button's face does not stand behind its panel")
    out.append(f"charging at the front: the rover's plug at Z={CHARGE_PLUG_Z:g}, the pod's socket at Z={FRONT_SOCKET[1]:g}, both at Y=0, faces at X={DOCK_FACE_OUTER_X:g}")
    if FRONT_SOCKET[1] - FRONT_SOCKET[2] / 2.0 - (CHARGE_PLUG_Z + CHARGE_PLUG[1] / 2.0) < 12.0:
        out.append("  FAIL: less than 12 between the rover's plug and the pod's socket: a hand cannot hold one while the other is in")
    out.append(
        "mecanum X-config: FL=L, FR=R, RL=R, RR=L -- see templates"
    )
    # Prints: walls that carry or that a hand meets, and the holes the inserts melt into.
    for name, wall, least in WALLS_MIN:
        if wall < least - 1e-6:
            out.append(f"  FAIL: {name} is {wall:g} thick, at least {least:g} wanted")
    for size, hole, (lo, hi) in INSERT_HOLES:
        if not lo <= hole <= hi:
            out.append(f"  FAIL: the hole for a {size} heat-set insert is {hole:g}, usual are {lo:g} to {hi:g}")
    # The pod's charging lead comes up through its slot in the upper plate, plug first.
    long, wide = CHARGE_LEAD_SLOT[2:]
    out.append(f"slot for the pod's charging lead: {long:g} x {wide:g}; the lead is {CHARGE_LEAD[0]:g} thick and its plug {CHARGE_LEAD[1]:g} across (VERIFY)")
    if wide < max(CHARGE_LEAD) + 2.0 or long < max(CHARGE_LEAD) + 2.0:
        out.append("  FAIL: the slot for the pod's charging lead is too narrow for the lead or its plug, with 1 free all round")
    out.append(f"mecanum k = {K_MECANUM:.0f} mm")
    return out
