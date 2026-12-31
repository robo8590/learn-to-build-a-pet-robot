"""Bought parts in and on the pod, as simple solids: servos, bearings, pins, boards, connectors."""

from __future__ import annotations

import cadquery as cq

import pod.params as P
from common.shapes import V, about_z, box, build, cyl, cyl_x
from pod.parts.place import adapter_holes, from_pod, horn_holes, mast_place, pi_holes, ring_at, speaker_holes, tilt_place, ups_holes, voice_holes


def servo(horns: tuple[bool, bool] = (True, True)) -> cq.Compound:
    """STS3215 with its shaft on +Z: body toward +X, z = 0 at the idler-side
    case face. `horns` = (driven, idler)."""
    a0, a1 = P.SERVO_BODY_A
    hv = P.SERVO_BODY_HALF_V
    u0, u1 = P.SERVO_BODY_U
    t0, t1, tv, tu = P.SERVO_TOP_BUMP
    b0, b1, bv, bu = P.SERVO_LOW_BUMP
    f0, f1, fv, fu = P.SERVO_LOW_FACE
    g0, g1, gv, gu = P.SERVO_TOP_FACE
    p0, p1 = P.SERVO_PLUG_A
    case = box(a0, a1, -hv, hv, u0, u1).fuse(
        box(t0, t1, -tv, tv, u1, tu), box(b0, b1, -bv, bv, bu, u0), box(f0, f1, -fv, fv, fu, u0),
        box(g0, g1, -gv, -tv, u1, gu), box(g0, g1, tv, gv, u1, gu))
    holes = [cyl(1.6, u0 - 1, u0 + P.SERVO_CASE_HOLE_DEPTH, a, s * P.SERVO_CASE_HOLES_V)
             for a in P.SERVO_CASE_HOLES_LOW_A for s in (-1, 1)]
    holes += [cyl(1.6, u1 - P.SERVO_CASE_HOLE_DEPTH, gu + 1, a, s * P.SERVO_CASE_HOLES_V)
              for a in P.SERVO_CASE_HOLES_TOP_A for s in (-1, 1)]
    holes.append(box(p0, p1, -P.SERVO_PLUG_HALF_V, P.SERVO_PLUG_HALF_V, u0 - 5, u0 + 6))
    centre = cyl(2.5, P.SERVO_HORN_U[1] - 6.5, P.SERVO_HORN_U[1] + 1)      # M3 centre screw
    bodies = [case.cut(*holes, centre)]
    bodies.append(cyl(P.SERVO_SHAFT_D, P.SERVO_SHAFT_LOW_U, u0))
    for wanted, (h0, h1) in zip(horns, (P.SERVO_HORN_U, P.SERVO_IDLER_U)):
        if wanted:
            horn = cyl(P.SERVO_HORN_D, h0, h1).cut(
                centre,
                *[cyl(2.5, h0 - 1, h1 + 1, x, y) for x, y in horn_holes()])
            bodies.append(horn)
    return cq.Compound.makeCompound([s for b in bodies for s in b.Solids()])


def pan_servo() -> cq.Compound:
    # The unused idler horn is left off, so the lead can pass under the shaft.
    return servo((True, False)).translate(V(0, 0, P.PAN_SERVO_Z))


def tilt_servo() -> cq.Compound:
    return tilt_place(servo((True, True)))


def pan_bearings() -> list[cq.Solid]:
    bore, od, w = P.PAN_BEARING
    return [cyl(od, z, z + w).cut(cyl(bore, z - 1, z + w + 1))
            for z in (P.PAN_BEARING_LOW_Z, P.PAN_BEARING_TOP_Z)]


def dock_pins() -> list[cq.Solid]:
    return [cyl(d, P.DOCK_DOWEL_PROTRUDE - P.DOCK_DOWEL_LEN, P.DOCK_DOWEL_PROTRUDE, x, y)
            for d, (x, y) in zip(P.DOCK_DOWEL_D, P.DOCK_DOWEL_POS)]


def lever_connectors() -> list[cq.Solid]:
    """Two, side by side in the rear left corner, wires up."""
    a, b, c = P.LEVER_SIZE
    z = P.POD_SHELL_T + 1.0                                    # on foam tape
    return [from_pod(box(x, x + a, P.LEVER_Y, P.LEVER_Y + b, z, z + c)) for x in P.LEVER_X]


def wire_joints() -> list[cq.Solid]:
    """Three 2-way lever connectors for open wire ends."""
    return [from_pod(box(*b)) for b in P.POD_JOINTS]


def pod_contents() -> dict[str, cq.Shape]:
    """Bought parts in and on the pod, in place. Sources: docs/pod/details/measurements.md and vendor-data.md."""
    t = P.POD_BOARD_T
    px1 = P.POD_PI5_LOCAL[0] + P.POD_PI5_SIZE[0] / 2.0
    px0 = px1 - P.POD_PI5_SIZE[0]
    py0 = P.POD_PI5_LOCAL[1] - P.POD_PI5_SIZE[1] / 2.0
    py1 = py0 + P.POD_PI5_SIZE[1]
    z0 = P.POD_PI5_Z
    top = z0 + t
    z1 = top + P.POD_PI5_SPACER
    holes = pi_holes()
    cl, cw, ch = P.POD_PI5_COOLER
    pi = build([box(px0, px1, py0, py1, z0, top),
                box(px1 - 80.0, px1 - 8.0, py0 + 1.0, py1 - 8.0, z0 - 2.0, z0),              # solder joints
                box(px1 - 13.0, px1 + 1.8, py1 - 35.6, py1 - 22.0, z0 - 1.5, z0),            # SD card slot
                box(px0 - 3, px0 + 14, py1 - 53.8, py1 - 40.2, top, top + 15.6),       # USB
                box(px0 - 3, px0 + 14, py1 - 35.9, py1 - 22.3, top, top + 15.6),       # USB
                box(px0 - 3, px0 + 18.3, py1 - 18.2, py1 - 2.2, top, top + 13.6),      # network
                box(px1 - 57.8, px1 - 7.0, py0 + 1.0, py0 + 6.2, top, top + 8.5),      # pin header
                box(px1 - 1.5 - cl, px1 - 1.5, py1 - 7.5 - cw, py1 - 7.5, top, top + ch)]
               + [box(px1 - x - 4.4, px1 - x + 4.4, py1 - 6, py1 + 1.4, top, top + 3.3) for x in (11.2, 25.8, 39.2)]
               + [cyl(5.0, P.POD_SHELL_T, z1, x, y) for x, y in holes],
               [cyl(2.1, 0, z1 + 1, x, y) for x, y in holes])
    m2 = build([box(px0, px1, py0 - 0.25, py1 + 0.25, z1, z1 + t),
                box(px0 - 3, px0 + 82, py1 - 29.3, py1 - 7.3, z1 + t, z1 + t + 5),       # SSD and its socket
                box(px1 - 21.0, px1 - 10.0, py0 + 7.0, py0 + 15.0, z1 + t, z1 + t + 7)],   # power socket
               [box(px1 - 58.0, px1 - 6.5, py0 - 1, py0 + 4.9, z1 - 1, z1 + t + 1)]        # open beside the pin header
               + [cyl(2.7, z1 - 1, z1 + t + 1, x, y) for x, y in holes]
               + [cyl(20.0, z1 - 1, z1 + t + 1, px1 - 42.5, py0 + 20.0)])                  # over the cooler's fan
    ux, uy = P.POD_UPS_LOCAL
    ul, uw, uh = P.POD_UPS_SIZE
    uz = P.POD_UPS_Z
    ups = build([box(ux - ul / 2, ux + ul / 2, uy - uw / 2, uy + uw / 2, uz, uz + t),
                 box(ux - 38.9, ux + 38.9, uy - uw / 2, uy + uw / 2, uz + t, uz + uh),
                 box(*P.UPS_HEADER, uz + t - 0.5, uz + t + 11.0)]
                + [box(ux - 45.5, ux - 39.9, uy + c - 4, uy + c + 4, uz + t, uz + t + 7) for c in P.UPS_SOCKET_DY.values()]
                + [cyl(5.0, uz + t, uz + t + P.POD_UPS_STANDOFF, x, y) for x, y in ups_holes()],
                [cyl(2.1, uz - 1, uz + t + P.POD_UPS_STANDOFF + 1, x, y) for x, y in ups_holes()])
    ax, ay = P.SERVO_ADAPTER_LOCAL
    al, aw, _ = P.SERVO_ADAPTER_SIZE
    az = P.SERVO_ADAPTER_Z
    fx = ax + al / 2                                           # power and USB-C edge
    adapter = build([box(ax - al / 2, fx, ay - aw / 2, ay + aw / 2, az, az + t),
                     box(fx - 13.5, fx + 0.5, ay - 15.8, ay - 6.4, az - 2, az + t + 11),   # barrel jack
                     box(fx - 6.2, fx + 0.6, ay - 4.2, ay + 3.8, az - 1.8, az + t + 8.4),  # screw terminal
                     box(fx - 6.7, fx + 0.8, ay + 6.3, ay + 15.9, az + t, az + t + 3.2),   # USB-C
                     box(fx - 32.0, fx - 30.9, ay + 9.0, ay + 15.2, az - 0.6, az + t + 9),     # UART pins
                     box(fx - 21.5, fx - 15.3, ay + 12.8, ay + 16.5, az - 0.6, az + t + 9)]    # its jumpers
                    + [box(fx - 32.7, fx - 27.8, ay + c - 5, ay + c + 5, az - 1.9, az + t + 5.9) for c in (-10.5, 1.5)],
                    [cyl(2.5, az - 3, az + t + 1, x, y) for x, y in adapter_holes()])
    boxes = P.pod_internal_boxes()
    out = {"pod_ups": ups, "nvme_ssd": m2, "pi5_board": pi, "servo_bus_adapter": adapter}
    x0, x1, y0, y1, z0, z1 = boxes["speaker_driver"]
    ft, back = P.SPEAKER_FLANGE
    corner = [box(xa, xb, *ys, *zs) for ys in ((y0 - 1, y0 + 9.3), (y1 - 9.3, y1 + 1))
              for zs in ((z0 - 1, z0 + 9.5), (z1 - 9.5, z1 + 1)) for xa, xb in ((x0 - 1, x1 - back - ft), (x1 - back, x1 + 1))]
    out["speaker_driver"] = build([box(x0, x1, y0, y1, z0, z1)],
                                  corner + [cyl_x(4.2, x0 - 1, x1 + 1, y, z) for y, z in speaker_holes()])
    (rx, ry), (od, inside, rt, thick) = P.MIC_ARRAY_LOCAL, P.MIC_ARRAY
    z1 = P.HEAD_BOARD_Z                                        # sound holes up, parts and ribbon socket down
    deep_, across = P.MIC_ARRAY_SOCKET_SIZE
    mid = P.MIC_ARRAY_SOCKET[0]
    socket = about_z(box(mid - deep_ / 2, mid + deep_ / 2, -across / 2, across / 2, z1 - thick, z1 - rt + 0.1), P.MIC_ARRAY_TURN).translate(V(rx, ry, 0))
    out["mic_array"] = build([cyl(od, z1 - rt, z1, rx, ry), socket],
                             [cyl(inside, z1 - 9, z1 + 1, rx, ry)] + [cyl(3.3, z1 - 9, z1 + 1, x, y) for x, y in ring_at(P.MIC_ARRAY_SCREWS)]
                             + [cyl(1.0, z1 - 9, z1 + 1, x, y) for x, y in ring_at(P.MIC_ARRAY_SOUND)])
    vx, vy = P.VOICE_BOARD_LOCAL                               # a plain block on the board: the places of its sockets are not measured
    vl, vw, vt, high, pins = P.VOICE_BOARD
    vz = P.VOICE_BOARD_Z
    out["voice_board"] = build([box(vx - vl / 2, vx + vl / 2, vy - vw / 2, vy + vw / 2, vz, vz + vt),
                                box(vx - vl / 2 + 8, vx + vl / 2 - 8, vy - vw / 2 + 0.5, vy + vw / 2 + 2.0, vz + vt, vz + high),
                                box(vx - vl / 2 + 9, vx + vl / 2 - 9, vy - vw / 2 + 0.5, vy + vw / 2 - 0.5, vz - pins, vz)],
                               [cyl(3.3, vz - 1, vz + vt + 1, x, y) for x, y in voice_holes()])
    out["pod_usb_hub"] = box(*boxes["pod_usb_hub"])
    out["pod_buck"] = box(*boxes["pod_buck"])
    a, w, h = P.WIFI_SIZE
    out["wifi_adapter"] = mast_place(box(-a / 2, a / 2, -w / 2, w / 2, P.WIFI_MAST_Z, P.WIFI_MAST_Z + h)).Solids()[0]
    return {name: from_pod(shape) for name, shape in out.items()}
