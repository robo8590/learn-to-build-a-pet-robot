"""ON HOLD. Printed parts for the SO-ARM101: the frame that holds its nuts under the plate, its own box for servo adapter and fuse, the
shoulder's stop, and the socket on the rover. The arm they touch is settled by its
official files. Box, cover and socket wait until the bought parts they hold are
measured (VERIFY); the stop is tested on the built arm.

Frame of adapter box and stop: the arm's pan axis is x = y = 0, z = 0 is the
underside of its base, +X points ahead, shoulder_pan = 0. The socket is in world
coordinates. `on_rover()` and `stop_on_rover()` move them to the robot.
"""

from __future__ import annotations

import math

import cadquery as cq

import arm.params as P
from common.shapes import V, box, build, csk, cyl, prism_y, slab


def on_rover(s: cq.Shape) -> cq.Shape:
    return s.translate(V(P.ARM_PAN_X, P.ARM_DOCK_Y, P.ARM_SEAT_Z))


def stop_on_rover(s: cq.Shape, pan: float) -> cq.Shape:
    """It turns with the shoulder; a positive angle is clockwise from above."""
    return on_rover(s.rotate(V(0, 0, 0), V(0, 0, 1), -pan))


def adapter_room() -> tuple[float, float, float, float]:
    """x0, x1, y0, y1 of the board: its power edge faces the rear, its servo sockets the front."""
    x0, _, _, y1 = P.ARM_BOX
    a, b, _ = P.SERVO_ADAPTER_SIZE
    x, y = x0 + P.ARM_BOX_WALL + P.ARM_BOX_REAR, y1 - P.ARM_BOX_WALL - P.ARM_BOX_LEADS
    return x, x + a, y - b, y


def adapter_holes() -> list[tuple[float, float]]:
    x0, x1, y0, y1 = adapter_room()
    u, v = P.SERVO_ADAPTER_HOLES[0] / 2.0, P.SERVO_ADAPTER_HOLES[1] / 2.0
    return [((x0 + x1) / 2 + s * u, (y0 + y1) / 2 + t * v) for s in (-1, 1) for t in (-1, 1)]


def fuse_y() -> tuple[float, float]:
    y0 = P.ARM_BOX[2] + P.ARM_BOX_WALL + 0.2
    return y0, y0 + P.FUSE_BODY[1]


def openings() -> dict[str, tuple[float, float]]:
    """In the rear wall, y0 and y1: the USB-C plug, and the 12 V lead beside the fuse."""
    end = adapter_room()[3]
    a, b = P.ARM_ADAPTER_SOCKETS[2]
    f0, f1 = fuse_y()
    return {"usb": (end - b - 0.5, end - a + 0.5), "12 V": (f0 + 3.0, f1 - 4.0)}


SERVO_OPENING = (-45.0, -36.0)             # x, in the wall towards the base, above the tongue


def arm_adapter_box() -> cq.Solid:
    """Beside the base's right wing. The tongue lies on the wing, held by one
    cable tie through its lattice; two felt pads carry the outer corners."""
    x0, x1, y0, y1 = P.ARM_BOX
    w, z0, top = P.ARM_BOX_WALL, P.ARM_BOX_FLOOR_Z, P.ARM_BOX_TOP
    floor, wing = z0 + w, P.SO101_WING_TOP
    bx0, bx1, by0, _ = adapter_room()
    f0, f1 = fuse_y()
    shell = box(x0, x1, y0, y1, z0, top).cut(box(x0 + w, x1 - w, y0 + w, y1 - w, floor, top + 1))
    tx0, tx1, ty = P.ARM_TONGUE
    outline = [(tx0, y1 - 0.5), *((x, y - 0.4) for x, y in P.ARM_WING_EDGE), (tx1, y1 - 0.5)]
    saddle = cq.Workplane("XY", origin=(0, 0, z0)).polyline(outline).close().extrude(wing - z0 + 0.5).val()
    sx, sy = P.SO101_BASE_HOLES[0]
    tongue = box(tx0, tx1, y1 - 0.5, ty, wing, wing + P.ARM_TONGUE_T).cut(cyl(2 * P.ARM_TONGUE_R, wing - 1, wing + 9, 0, 0), cyl(P.ARM_SCREW_ROOM, wing - 1, wing + 9, sx, sy))
    saddle = saddle.cut(*([box(tx0, tx1, y1, 0, wing, wing + 1)]))
    add = [shell, saddle, tongue, box(x0 + 1, x1 - 1, f1 + 0.2, f1 + 1.2, z0 + 1, 12.0)]                                    # rib between fuse and board
    long = P.FUSE_BODY[0] / 2.0 + 0.3
    add += [box(*sorted((P.ARM_FUSE_X + s * long, P.ARM_FUSE_X + s * (long + 1.6))), y0 + 1, f1 + 0.5, z0 + 1, floor + 3.0) for s in (-1, 1)]
    cut = []
    for x, y in P.ARM_BOX_POSTS:
        add.append(cyl(P.ARM_BOX_POST_D, z0 + 1, top, x, y))
        cut.append(cyl(P.M3_INSERT_D, top - P.M3_INSERT_DEPTH, top + 1, x, y))
    for x, y in adapter_holes():
        add.append(cyl(P.SERVO_ADAPTER_BOSS_D, z0 + 1, P.ARM_ADAPTER_Z, x, y))
        cut.append(cyl(P.M2_PILOT_D, P.ARM_ADAPTER_Z - 5.0, P.ARM_ADAPTER_Z + 1, x, y))
    for a, b in openings().values():
        cut.append(box(x0 - 1, x0 + w + 0.5, a, b, floor + 1.0, top + 1))
    cut.append(box(*SERVO_OPENING, y1 - w - 0.5, y1 + 1, wing + P.ARM_TONGUE_T, top + 1))
    tw, td = P.ARM_TIE_SLOT
    x, y, far, deg = P.ARM_TONGUE_TIE
    cut += [box(-1.6, 1.6, d - 0.9, d + 0.9, z0 - 1, wing + 9).rotate(V(0, 0, 0), V(0, 0, 1), deg).translate(V(x, y, 0)) for d in (0.0, -far)]
    for x, y, half, way in P.ARM_LEAD_TIES:
        for s in (-1, 1):
            u, v = (td, tw) if way == "x" else (tw, td)
            px, py = (x + s * half, y) if way == "x" else (x, y + s * half)
            cut.append(box(px - u / 2, px + u / 2, py - v / 2, py + v / 2, z0 - 1, floor + 1))
    return build(add, cut)


def arm_box_cover() -> cq.Solid:
    """Nothing live can be touched under it: the adapter's round jack, which has
    no protection against reversed power, is out of reach."""
    x0, x1, y0, y1 = P.ARM_BOX
    w, z, t = P.ARM_BOX_WALL, P.ARM_BOX_TOP, P.ARM_BOX_COVER_T
    add = [box(x0, x1, y0, y1, z, z + t)]
    low = z - P.ARM_BOX_FLAP
    add += [box(x0 + 0.1, x0 + w, a + 0.3, b - 0.3, low, z + 0.5) for a, b in openings().values()]
    jx, jy = P.ARM_JOINT_XY
    rim, high = P.ARM_JOINT_WALL
    wide, _, deep = P.ARM_JOINT
    around = box(jx + 2.0, jx + deep + 0.3 + rim, jy - wide / 2 - 0.3 - rim, jy + wide / 2 + 0.3 + rim, z - high, z + 0.5)
    add.append(around.cut(box(jx, jx + deep + 0.3, jy - wide / 2 - 0.3, jy + wide / 2 + 0.3, z - high - 1, z)))
    long = P.FUSE_BODY[0] / 2.0 + 0.8
    f0, f1 = fuse_y()
    cut = [box(P.ARM_FUSE_X - long, P.ARM_FUSE_X + long, f0 - 0.6, f1 + 0.6, z - 1, z + t + 1)]
    for x, y in P.ARM_BOX_POSTS:
        cut += [cyl(P.M3_CLEAR_D, z - 1, z + t + 1, x, y), csk(P.M3_CSK_D, P.M3_CLEAR_D, V(x, y, z + t), V(0, 0, -1))]
    bx0, bx1, by0, by1 = adapter_room()
    wide, step = P.ARM_BOX_AIR
    first = jy + P.ARM_JOINT[0] / 2.0 + 0.3 + rim + 1.5                                                         # beside the lever connector
    n = int((by1 - first - wide) // step) + 1
    cut += [box(bx0 + 1, bx1 + 6, first + i * step, first + i * step + wide, z - 1, z + t + 1) for i in range(n)]
    return build(add, cut)


def arm_servo_adapter() -> cq.Solid:
    """Board with 2 of parts below it, and the highest parts on it."""
    x0, x1, y0, y1 = adapter_room()
    top = P.ARM_ADAPTER_Z + P.POD_BOARD_T
    return build([box(x0, x1, y0, y1, P.ARM_ADAPTER_Z, top)] + [box(x0 + c, x0 + d, y1 - b, y1 - a, top - 0.5, top + h) for a, b, c, d, h in P.ARM_ADAPTER_PARTS], [])


def arm_joint() -> cq.Solid:
    """Lever connector under the cover: the plus wire of the 12 V lead and the fuse holder's lead."""
    x, y = P.ARM_JOINT_XY
    wide, high, deep = P.ARM_JOINT
    top = P.ARM_BOX_TOP - P.ARM_JOINT_TAPE
    return box(x, x + deep, y - wide / 2, y + wide / 2, top - high, top)


def arm_fuse() -> cq.Solid:
    """Upright, its cap through the cover."""
    long, _, high = P.FUSE_BODY
    z = P.ARM_BOX_FLOOR_Z + P.ARM_BOX_WALL
    return box(P.ARM_FUSE_X - long / 2, P.ARM_FUSE_X + long / 2, *fuse_y(), z, z + high)


def plug_rooms() -> dict[str, cq.Solid]:
    """Free room: USB-C plug, wires of the screw terminal, servo plugs, servo leads."""
    x0, x1, y0, y1 = P.ARM_BOX
    bx0, bx1, by0, by1 = adapter_room()
    z, w = P.ARM_ADAPTER_Z, P.ARM_BOX_WALL
    (_, _), (t0, t1), (u0, u1) = P.ARM_ADAPTER_SOCKETS
    return {"USB-C plug, 30": box(bx0 - 30.0, bx0 - 0.9, by1 - u1, by1 - u0, z, z + 7.0),
            "terminal wires, 25": box(bx0 - 25.0, bx0 - 0.7, by1 - t1, by1 - t0, z, z + 12.0),
            "servo plugs, 15": box(bx1, bx1 + 15.0, by0 + 2, by1, z, z + 13.0),
            "wires of the lever connector": box(P.ARM_JOINT_XY[0] - 16.0, P.ARM_JOINT_XY[0], P.ARM_JOINT_XY[1] - 6.0, P.ARM_JOINT_XY[1] + 6.0, P.ARM_BOX_TOP - 8.4, P.ARM_BOX_TOP - 1.0),
            "servo leads": box(bx0 - 6, bx1 + 14.0, y1 - w - P.ARM_BOX_LEADS + 0.2, y1 - w - 0.1, z + 2, z + 10.0)}


def shoulder_stop() -> cq.Solid:
    """Block behind the shoulder's motor holder, on the turning part, so it goes
    round with the arm. The upper arm leans back onto the rubber on its top."""
    x0, x1, half = P.STOP_X[0], P.STOP_X[1], P.STOP_HALF_W
    z0 = P.STOP_Z0
    front, rear = P.STOP_TOP
    body = prism_y([(x0, z0), (x1, z0), (x1, front), (x0, rear)], -half, half)
    mid = P.STOP_GAP
    cut = [box(x0 - 1, x1 + 1, -mid[0], mid[0], mid[1], rear + 1)]                                            # the arm is open in the middle
    nx, ny, za, zb = P.STOP_CLIP_ROOM
    cut.append(box(nx, x1 + 1, ny, half + 1, za, zb))
    for y in (-1, 1):                                                                                         # the holder's rounded rear corners stay free
        cut.append(box(x1 - 0.4, x1 + 1, *sorted((y * 21.0, y * (half + 1))), z0 - 1, P.STOP_HOLDER_TOP + 0.5))
    w, d = P.STOP_TIE
    z = P.STOP_TIE_Z
    cut += [box(x0 - 1, x0 + d, -half - 1, half + 1, z - w / 2, z + w / 2),
            *(box(x0 - 1, x1 + 1, *sorted((s * (half - d), s * (half + 1))), z - w / 2, z + w / 2) for s in (-1, 1))]
    return build([body], cut)


def stop_pad() -> cq.Compound:
    """The rubber on top of the stop: bought sheet, cut to size."""
    x0, x1, half = P.STOP_X[0], P.STOP_X[1], P.STOP_HALF_W
    front, rear, t = *P.STOP_TOP, P.STOP_PAD_RISE
    return cq.Compound.makeCompound([prism_y([(x0, rear), (x1, front), (x1, front + t), (x0, rear + t)], *y)
                                     for y in ((-half, -P.STOP_GAP[0]), (P.STOP_GAP[0], half))])


def arm_socket() -> cq.Solid:
    """On the upper plate, beside the cable pass: holds the rover's 12 V plug for
    the arm. World x and y, z = 0 is the top of the plate."""
    x, y = P.ARM_SOCKET_XY
    long, w, h, wall = P.ARM_SOCKET
    z, screw, y = P.ARM_SOCKET_Z, y, y + P.ARM_SOCKET_DY
    body = box(x - long / 2, x + long / 2, y - w / 2 - wall, y + w / 2 + wall, 0, z + h)
    tw, td = P.ARM_TIE_SLOT
    return build([body], [box(x - long / 2 - 1, x + long / 2 + 1, y - w / 2, y + w / 2, z, z + h + 1),
                          cyl(P.M3_INSERT_D, -1, P.M3_INSERT_DEPTH, x, screw),
                          *(box(x + s * 6.0 - tw / 2, x + s * 6.0 + tw / 2, y - w / 2 - wall - 1, y + w / 2 + wall + 1, z - td, z + 0.01) for s in (-1, 1))])


def nut_pocket(x: float, y: float, z0: float, z1: float) -> cq.Solid:
    """Hexagonal hole for a M4 nut, two flats along x."""
    r = P.M4_NUT[0] / math.sqrt(3)
    wire = cq.Wire.makePolygon([V(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), z0)
                                for a in range(0, 360, 60)], close=True)
    return cq.Solid.extrudeLinear(wire, [], V(0, 0, z1 - z0))


def arm_nut_frame() -> cq.Solid:
    """Under the upper plate. World x and y; z = 0 is the plate's underside. The
    pockets are open to the plate, so each nut is pulled against the metal."""
    x0, x1 = P.ARM_FRAME_X
    half, t = P.ARM_FRAME_RAIL_W / 2.0, P.ARM_FRAME_T
    cy = P.ARM_DOCK_Y
    mid = max(abs(y) for _, y in P.SO101_BASE_HOLES)
    add = [slab(x1 - x0, 2 * half, 4.0, -t, 0).translate(V((x0 + x1) / 2.0, cy + s * (mid - 1.75), 0)) for s in (-1, 1)]
    add.append(box(*P.ARM_FRAME_RIB, cy - mid, cy + mid, -t, 0))
    cut = []
    for x, y in P.ARM_FRAME_SCREWS:
        d, deep_ = P.ARM_FRAME_BOSS
        add.append(cyl(d, -deep_, 0, x, cy + y))
        cut += [cyl(P.M3_INSERT_D, -P.M3_INSERT_DEPTH, 1, x, cy + y), cyl(P.M3_CLEAR_D, -deep_ - 1, 0, x, cy + y)]
    for x, y in P.ARM_DOCK_BOLTS:
        cut += [nut_pocket(x, y, -P.M4_NUT[1], 1), cyl(P.M4_CLEAR_D, -t - 1, 0, x, y)]
    return build(add, cut)


PRINTED = {
    "arm_nut_frame": arm_nut_frame,
    "arm_adapter_box": arm_adapter_box,
    "arm_box_cover": arm_box_cover,
    "arm_socket": arm_socket,
    "shoulder_stop": shoulder_stop,
}
