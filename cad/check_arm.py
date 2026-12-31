"""Checks on the printed parts for the SO-ARM101. The arm's shapes enclose the
official files (so101.py), so a gap here is never too large. The user does not
own the arm yet: compare with the real one (VERIFY).

    python cad/check_arm.py
"""

from __future__ import annotations

import sys

import arm_parts as AP
import params as P
import pod_parts as R
import so101
from check_pod import TOUCH, check_plastic, compound, rod

AT = (0.0, 0.0, 0.0)
ZERO = dict.fromkeys(so101.limits(), 0.0)
BASE = ("so101_base", "arm_servo_1_pan")
failures: list[str] = []


def result(ok: bool, text: str) -> None:
    print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    if not ok:
        failures.append(text)


def arm(moving: bool, **pose) -> dict:
    return {n: s for n, s in so101.solids({**ZERO, **pose}, AT).items() if (n not in BASE) == moving}


def turned(s, pan: float):
    return s.rotate(R.V(0, 0, 0), R.V(0, 0, 1), -pan)


def main() -> int:
    box, cover, board, fuse, joint, stop = AP.arm_adapter_box(), AP.arm_box_cover(), AP.arm_servo_adapter(), AP.arm_fuse(), AP.arm_joint(), AP.shoulder_stop()
    stop_whole = compound([stop, AP.stop_pad()])
    mine = compound([box, cover, board, fuse, joint])
    base = compound(arm(False).values())
    top = max(s.BoundingBox().zmax for s in (box, cover, board, fuse))

    print("Adapter box, on the arm's base")
    result(all(a.intersect(b).Volume() < TOUCH for a in (box, cover) for b in (board, fuse, joint)) and box.intersect(cover).Volume() < TOUCH
           and board.distance(fuse) >= 1.0 and joint.distance(fuse) >= 1.0, "servo adapter, fuse holder, lever connector and cover fit")
    result(joint.distance(board) >= 1.5, f"lever connector to the adapter's parts: {joint.distance(board):.1f}")
    rooms = AP.plug_rooms()
    for name, room in rooms.items():
        hit = [n for n, s in (("box", box), ("cover", cover), ("fuse", fuse), ("lever connector", joint), ("adapter", board)) if room.intersect(s).Volume() > TOUCH]
        result(not hit, f"{name}: free" + (" -- hits " + ", ".join(hit) if hit else ""))
    x0, x1, y0, y1 = P.ARM_BOX
    jack = R.box(x0 + 5, AP.adapter_room()[0], AP.adapter_room()[3] - 14.0, AP.adapter_room()[3], P.ARM_ADAPTER_Z + 1, P.ARM_ADAPTER_Z + 13)
    shut = compound([box, cover])
    c = jack.Center()
    seen = [d for d in ((-1, 0, 0), (0, 0, 1), (0, 1, 0)) if shut.intersect(rod(3.0, (c.x, c.y, c.z), d, 60.0)).Volume() < TOUCH]
    result(not seen, "a 5.5 plug cannot reach the adapter's round jack")
    # The enclosing shape fills the corner where the box fits round the wing's edge, so only what lies above the wing counts here.
    above = R.box(-200, 200, -200, 200, P.SO101_WING_TOP + 0.4, 200)
    result(mine.translate(R.V(0, 0, 0.3)).intersect(base).intersect(above).Volume() < TOUCH, "it lies on the base's wing and is clear of the motor holder")
    print("  note  against the official STEP file, measured once: 0 overlap, and the cable tie has its way through the wing and under it")
    result(box.BoundingBox().zmin > 0.0, f"{box.BoundingBox().zmin:g} above the table: the base stands on its own feet")
    least, where = 99.0, 0
    for pan in range(-110, 111, 10):
        turning = arm(True, shoulder_pan=float(pan))
        gap = mine.distance(compound(s for n, s in turning.items() if n in ("so101_rotation_pitch", "arm_servo_2_shoulder")))
        if gap < least:
            least, where = gap, pan
    result(least >= 1.5, f"the turning shoulder clears it by {least:.1f} at pan {where}, over the full range")
    gap = mine.distance(compound(s for n, s in so101.solids(P.SO101_PARK, AT).items() if n not in BASE))
    result(gap >= 5.0, f"parked arm: {gap:.1f} away")
    for x, y in P.SO101_BASE_HOLES:
        tool = rod(7.0, (x, y, P.SO101_BASE_SEAT + 3.5), (0, 0, 1), 100.0)
        result(tool.intersect(mine).Volume() < TOUCH, f"base screw at {x:g}, {y:g}: head and key pass the box")
    clamp = compound([rod(18.0, (sx, sy, P.SO101_WING_TOP + 0.1), (0, 0, 1), 60.0) for sx, sy in P.SO101_BASE_HOLES[:2]])
    result(clamp.intersect(mine).Volume() < TOUCH, "table: a clamp's 18 wide pad fits on both rear corners of the base")
    placed = AP.on_rover(compound([mine, rooms["USB-C plug, 30"]]))
    edge = placed.BoundingBox()
    result(edge.xmax <= P.UPPER_L / 2.0 - 3 and edge.ymin >= -P.UPPER_W / 2.0 + 3, f"it stays on the upper plate: X {edge.xmin:.0f} to {edge.xmax:.0f}, Y {edge.ymin:.0f} to {edge.ymax:.0f}")
    (hx, hy), = P.UPPER_CABLE_HOLE_POS
    gap = AP.on_rover(box).distance(rod(P.CABLE_HOLE_D, (hx, hy, P.UPPER_TOP_Z), (0, 0, 1), 60.0))
    result(gap >= 2.0, f"the cable pass beside it is open from above, {gap:.1f} away")
    pod = P.POD_BASE_CENTRE_X + P.POD_BASE_L / 2.0
    result(AP.on_rover(box).BoundingBox().xmin - pod >= 15.0, f"{AP.on_rover(box).BoundingBox().xmin - pod:.1f} to the pod in front of it, height {top:.0f}")

    print("Arm's socket on the upper plate")
    sock = AP.arm_socket().translate(R.V(0, 0, P.UPPER_TOP_Z))
    result(sock.distance(placed) >= 1.0, f"socket to the adapter box and its plugs: {sock.distance(placed):.1f}")
    lane = R.box(P.ARM_SOCKET_XY[0] + P.ARM_SOCKET[0] / 2.0 + 0.1, P.ARM_SOCKET_XY[0] + 60.0, P.ARM_SOCKET_XY[1] + P.ARM_SOCKET_DY - 6.0, P.ARM_SOCKET_XY[1] + P.ARM_SOCKET_DY + 6.0,
                 P.UPPER_TOP_Z + 9.0, P.UPPER_TOP_Z + 18.0)
    result(lane.intersect(placed).Volume() < TOUCH, "the arm's plug goes in from the front, with 50 free there")
    import geometry as G
    result(any(abs(h.x - P.ARM_SOCKET_XY[0]) < 0.01 and abs(h.y - P.ARM_SOCKET_XY[1]) < 0.01 for h in G.upper_plate().holes), "its screw uses a hole of the upper plate's grid")

    print("Printed parts as solids")
    for n, make in AP.PRINTED.items():
        check_plastic(n, make(), result)

    print("Shoulder stop")
    shoulder = arm(True)
    holder = compound(s for n, s in shoulder.items() if n in ("so101_rotation_pitch", "arm_servo_2_shoulder"))
    print(f"  note  overlap with the enclosing shape of the shoulder: {stop.intersect(holder).Volume():.0f} mm3 (its rounded corners are not in that shape)")
    least = min(turned(stop, float(p)).distance(base) for p in range(-110, 111, 10))
    result(least >= 1.5, f"it turns with the shoulder and clears the base by {least:.1f}")

    def upper(lift: float):
        return compound(s for n, s in arm(True, shoulder_lift=lift).items() if n not in ("so101_rotation_pitch", "arm_servo_2_shoulder"))

    gap = stop_whole.distance(upper(P.SHOULDER_SOFT_MIN_DEG))
    result(gap >= 0.9, f"software limit {P.SHOULDER_SOFT_MIN_DEG:g}: {gap:.1f} free")
    touch = next(a for a in range(-60, -101, -1) if stop_whole.distance(upper(float(a))) < 0.02)
    result(P.STOP_AT_DEG <= touch <= P.SHOULDER_SOFT_MIN_DEG - 2.0, f"the upper arm meets it at {touch}")
    bare = next((a for a in range(-60, -101, -1) if stop.distance(upper(float(a))) < 0.02), None)
    result(bare is not None and bare >= -85, f"without the rubber it meets it at {bare}")
    least = min(stop_whole.distance(upper(float(a))) for a in range(-60, 101, 20))
    result(least >= 1.0, f"forward of that it is out of the way: {least:.1f}")
    print(f"\n{len(failures)} failure(s)")
    for f in failures:
        print("  " + f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
