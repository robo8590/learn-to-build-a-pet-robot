"""Pictures of the pod's cables for the 3D viewer. Never a printed or cut part.

webview.py draws these; model.py, build.py, export_parts.py and check_pod.py do
not read them. The two moving loops are the settled shapes from check_pod.py.
Everything else is a line through known points, drawn by hand: only the parts
named under "checked" in each entry were tested against other parts.

State of a cable: "decided", "unproven" (drawn with stripes) or "not yet" (not
to be built yet, drawn with stripes and see-through). `wires` are ids in docs/wiring.json.
"""

from __future__ import annotations

import math

import cadquery as cq
import numpy as np

import check_pod as C
import params as P
import pod_parts as R

STATES = ("decided", "unproven", "not yet")
OFF = P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X          # pod frame -> pan frame
SIDES = 10


def pod(*p) -> np.ndarray:
    """Pod frame point -> pan frame (pan axis, lid top)."""
    return np.array([p[0] + OFF, p[1], p[2] - P.POD_BASE_H], float)


def rounded(points, r: float) -> np.ndarray:
    """A line through `points` with its corners rounded, at most to radius r."""
    pts = [np.array(p, float) for p in points]
    pts = [p for i, p in enumerate(pts) if i == 0 or np.linalg.norm(p - pts[i - 1]) > 0.05]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u, v = u / lu, v / lv
        half = math.acos(float(np.clip(u.dot(v), -1, 1))) / 2.0
        if half > math.pi / 2 - 0.02:
            out.append(b)
            continue
        turn = math.pi - 2.0 * half
        cut = min(r * math.tan(turn / 2.0), (0.98 if a is pts[0] else 0.49) * lu, (0.98 if c is pts[-1] else 0.49) * lv)
        real = cut / math.tan(turn / 2.0)                      # the radius that really fits; a true arc, not a softer curve
        p, q = b + u * cut, b + v * cut
        mid = (u + v) / np.linalg.norm(u + v)
        o = b + mid * math.hypot(real, cut)
        e, f = (p - o) / real, -u                              # from p on, first in the old direction
        out += [o + real * (math.cos(w) * e + math.sin(w) * f) for w in np.linspace(0, turn, max(int(turn / 0.12), 4))]
    out.append(pts[-1])
    return np.array(out)


def length(line: np.ndarray) -> float:
    return float(np.linalg.norm(np.diff(line, axis=0), axis=1).sum())


def even(line: np.ndarray, step: float = 2.5) -> np.ndarray:
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    at = np.linspace(0, s[-1], max(int(s[-1] / step), 2) + 1)
    return np.stack([np.interp(at, s, line[:, i]) for i in range(3)], 1)


def frames(line: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Two directions across the line that do not spin along it."""
    t = np.gradient(line, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    n = np.cross(t[0], (0.0, 0.0, 1.0) if abs(t[0][2]) < 0.9 else (0.0, 1.0, 0.0))
    ns = []
    for d in t:
        n = n - d * n.dot(d)
        n = n / np.linalg.norm(n)
        ns.append(n)
    ns = np.array(ns)
    return ns, np.cross(t, ns)


def tube(line: np.ndarray, d: float) -> tuple[np.ndarray, np.ndarray]:
    line = even(line, min(2.5, 0.5 * d))                       # thin leads have tight bends
    n, b = frames(line)
    a = np.linspace(0, 2 * math.pi, SIDES, endpoint=False)
    v = (line[:, None] + d / 2.0 * (np.cos(a)[None, :, None] * n[:, None] + np.sin(a)[None, :, None] * b[:, None])).reshape(-1, 3)
    tri = []
    for i in range(len(line) - 1):
        for j in range(SIDES):
            p, q = i * SIDES + j, i * SIDES + (j + 1) % SIDES
            tri += [(p, q, p + SIDES), (q, q + SIDES, p + SIDES)]
    last = (len(line) - 1) * SIDES
    tri += [(0, j + 1, j) for j in range(1, SIDES - 1)] + [(last, last + j, last + j + 1) for j in range(1, SIDES - 1)]
    return v, np.array(tri)


def band(line: np.ndarray, across, wide: float, thick: float) -> tuple[np.ndarray, np.ndarray]:
    """A flat ribbon along `line`; `across` = its direction of width."""
    line = even(line, 1.5)
    t = np.gradient(line, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    w = np.array(across, float)
    n = np.cross(t, w)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    v = np.stack([line + w * a * wide / 2 + n * b * thick / 2 for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], 1).reshape(-1, 3)
    tri = []
    for k in range(len(line) - 1):
        for q in range(4):
            a, b = 4 * k + q, 4 * k + (q + 1) % 4
            tri += [(a, b, a + 4), (b, b + 4, a + 4)]
    m = 4 * (len(line) - 1)
    return v, np.array(tri + [(0, 1, 2), (0, 2, 3), (m, m + 2, m + 1), (m, m + 3, m + 2)])


def coil(r: float, z0: float, z1: float, a0: float, a1: float) -> np.ndarray:
    """Spare cable round the drum on pod_middle_plate: angles in degrees. Pan frame."""
    x, y = P.POD_REEL[:2]
    k = max(int(abs(a1 - a0) / 8), 4)
    return np.array([pod(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), z)
                     for a, z in zip(np.linspace(a0, a1, k), np.linspace(z0, z1, k))])


def moving() -> dict[str, np.ndarray]:
    """The settled loops with the display straight ahead and level."""
    return {"round pan": C.pan_ropes([0.0])[0.0].x, "round tilt": C.tilt_ropes([0.0])[0.0].x, "sleeve end": C.sleeve_end()}


def charge_lead_line() -> np.ndarray:
    """The pod's charging lead on the rover, robot frame: from the socket in
    dock_bracket up under the upper plate, back, and up through its slot."""
    sy, sz, _, sl = P.FRONT_SOCKET
    x, y = P.CHARGE_LEAD_SLOT[:2]
    under = P.UPPER_Z - 5.5                          # held by clips: 2.5 free above and below it
    xd, yd, z = -111.0, 70.0, 105.0                  # between a motor driver and the stop button's bracket, down behind both, up into the slot
    pts = [(P.DOCK_FACE_OUTER_X - sl, sy, sz), (104, sy, sz), (104, sy, under), (xd, sy, under), (xd, yd, under), (xd, yd, z)]
    mx, my, r = (x + xd) / 2.0, (y + yd) / 2.0, math.hypot(x - xd, y - yd) / 2.0
    turn = [(mx + (xd - mx) * math.cos(w), my + (yd - my) * math.cos(w), z - r * math.sin(w)) for w in np.linspace(0, math.pi, 25)]
    return even(np.vstack([rounded(pts, 14), turn[1:], [(x, y, 112)]]), 3.0)


def cables() -> list[dict]:
    m = moving()
    px1 = P.POD_PI5_LOCAL[0] + P.POD_PI5_SIZE[0] / 2.0
    px0 = px1 - P.POD_PI5_SIZE[0]
    py1 = P.POD_PI5_LOCAL[1] + P.POD_PI5_SIZE[1] / 2.0
    py0 = py1 - P.POD_PI5_SIZE[1]
    top = P.POD_PI5_Z + P.POD_BOARD_T
    usb_far, usb_mid = py1 - 47.0, py1 - 29.1               # stacks: beside the header, and the middle one
    ux0 = P.POD_UPS_LOCAL[0] - P.POD_UPS_SIZE[0] / 2.0
    sock = {n: P.POD_UPS_LOCAL[1] + dy for n, dy in P.UPS_SOCKET_DY.items()}
    sz = P.POD_UPS_Z + P.POD_BOARD_T + 5.0
    ax0 = P.SERVO_ADAPTER_LOCAL[0] - P.SERVO_ADAPTER_SIZE[0] / 2.0
    ax1 = ax0 + P.SERVO_ADAPTER_SIZE[0]
    ay0 = P.SERVO_ADAPTER_LOCAL[1] - P.SERVO_ADAPTER_SIZE[1] / 2.0
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    black, dark, flat = (0.045, 0.045, 0.05), (0.085, 0.09, 0.10), (0.15, 0.155, 0.17)      # everything the user sees is black or dark grey
    out: list[dict] = []

    def add(cid, name, src, dst, kind, colour, state, meshes, mm, wires, checked, note=""):
        out.append(dict(id=cid, name=name, src=src, dst=dst, kind=kind, colour=colour, state=state, meshes=meshes,
                        length=mm, wires=wires, checked=checked, note=note))

    # --- the four cables to the display: side by side on the middle plate, up
    # through the slot, then in one sleeve to the display's cable cover ---------
    half = P.CABLE_BUNDLE_D / 2.0
    cx = P.DOCK_CABLE_SLOT_DX          # the middle of the slot
    low = np.array([P.PAN_CLAMP_X - P.CABLE_BAR_T - half, 0.0, P.PAN_CLAMP_STRAP_Z[0]])
    middle = even(np.vstack([rounded([(cx, 0, -P.POD_CABLE_STRAIGHT + 2.0), (cx, 0, 2.0), low, m["round pan"][0]], 25), m["round pan"][1:], m["round tilt"], m["sleeve end"][1:]]))
    n, b = frames(middle)
    lane = lambda i, j: middle + 1.9 * (i * n + j * b)
    lz = P.MID_LANE_Z
    lx = P.MID_LANES[0]
    slot = cx - OFF
    def turn_up(y, i, j, x_from=lx, r=12.5):
        """From its lane at x_from in one bend up into the slot, sliding over to its place in the sleeve on the way."""
        x, z1 = slot - 1.9 * i, P.POD_BASE_H - P.POD_CABLE_STRAIGHT + 2.0
        way = even(np.vstack([[(x_from, 0, lz)], [(x + r * (1 - math.sin(w)), 0, lz + r * (1 - math.cos(w))) for w in np.linspace(0, math.pi / 2, 13)], [(x, 0, z1)]]), 1.5)
        t = np.linspace(0, 1, len(way))
        return [pod(p[0], y + (-1.9 * j - y) * q * q * (3 - 2 * q), p[2]) for p, q in zip(way, t)]
    cam_y, hdmi_y, pow_y, tilt_y = P.MID_LANE_Y
    add("sleeve", "Sleeve round the four cables", "Collar on the pod's lid", "Display cable cover", f"one black braided sleeve, about {P.CABLE_BUNDLE_D:g} thick", black, "unproven",
        [tube(middle, P.CABLE_BUNDLE_D)], None, [], "both loops, the collar, the clamps and the inlet, by check_pod.py",
        "Camera, HDMI, display power and the tilt servo's lead run in it. No cable is bought: its bend while moving is a test.")
    d_in, u_in, _ = P.BAY_SLEEVE
    def into(u, y, d, din, uin, turn_y, turn_u):
        """From the end of its lane down into the cover's inlet at depth din, height uin; it turns at turn_y and goes to its plug from behind."""
        return [(R.deep(din), P.DISPLAY_HOUSING_W / 2.0 + 10.0, az + uin), (R.deep(din), turn_y, az + turn_u), (R.deep(d + 2.0), max(y + 14, turn_y), az + u), (R.deep(d), y, az + u)]


    # camera: from the Pi's USB 3 socket, its spare round the drum
    cam = R.camera_mid()
    dia, bend, _ = P.DEPTH_CAM_CABLE
    cam_d = P.DEPTH_CAM_FRONT_D + P.DEPTH_CAM_BODY_D - P.DEPTH_CAM_USB[1]
    cam_yy = P.DEPTH_CAM_Y + P.DEPTH_CAM_USB[0] + P.DEPTH_CAM_USB_PLUG[2]
    a = lane(1, 1)
    rx, ry = P.POD_REEL[:2]
    r, bend_in = P.MID_CAMERA[0] - rx, P.DEPTH_CAM_CABLE[2] + 0.5       # round the drum; its own limit for a bend that never moves
    zc, zu = top + 12.0 + 2.0 * bend_in, top + 12.0
    y0 = usb_mid - ry
    x0 = rx - math.sqrt(r * r + bend_in ** 2 - y0 * y0)                # it rises here, then meets the drum's circle without a kink
    phi = math.atan2(y0, x0 - rx) + math.atan2(bend_in, r)
    ahead = np.array([-math.sin(phi), math.cos(phi)])
    rise = [pod(x0 + bend_in * (1 - math.sin(w)), usb_mid, zu + bend_in * (1 - math.cos(w))) for w in np.linspace(0, math.pi / 2, 13)]
    rise += [pod(*(np.array([x0, usb_mid]) + ahead * bend_in * (1 - math.cos(w))), zc - bend_in * (1 - math.sin(w))) for w in np.linspace(0, math.pi / 2, 13)[1:]]
    xl = P.MID_CAMERA[0] - bend_in
    corner = [pod(xl + bend_in * math.cos(w), cam_y - bend_in * (1 - math.sin(w)), lz) for w in np.linspace(0, math.pi / 2, 13)]
    drop = [pod(rx + r, ry + 16.0 * t, zc + (lz - zc) * t * t * (3 - 2 * t)) for t in np.linspace(0, 1, 9)[1:]]
    down = np.vstack([[pod(px0 - 3, usb_mid, zu)], rise, coil(r, zc, zc, math.degrees(phi), 360)[1:], drop, corner, turn_up(cam_y, 1, 1, xl)[1:], a[:1]])
    out_at = int(np.argmin(np.abs(a[:, 1] - (cam_yy + bend - bend_in - 0.5)) + 99.0 * (np.arange(len(a)) < len(a) - 30)))       # it leaves the sleeve where that lies straight
    up = rounded([a[out_at], (a[out_at][0], cam_yy + bend, a[out_at][2]), (R.deep(cam_d), cam_yy + bend, az + 45.0), (R.deep(cam_d), cam_yy + bend, az + cam), (R.deep(cam_d), cam_yy - 1, az + cam)], bend)
    line = np.vstack([down, a[1:out_at], up])
    add("camera_usb3", "Camera cable (USB 3)", "Raspberry Pi, blue USB 3 socket", "Orbbec Gemini 2, USB-C", "round, USB 3 A to C, about 4.5 thick",
        black, "unproven", [tube(line, dia)], P.DEPTH_CAM_USB_LEN, ["P20"],
        "both loops, its lane and slot, and the end beside the camera",
        f"Drawn {length(line):.0f} long; its spare lies round the drum of pod_middle_plate, a full turn more takes {2 * math.pi * r:.0f}. Cable and camera are not bought.")
    down = rounded([pod(px0 - 3, usb_mid, top + 4), pod(-64, usb_mid, top + 4), pod(-64, -12, top + 4), pod(-64, -12, -11), pod(-20, -12, -11)], 8)
    add("rover_usb", "USB cable to the rover", "Raspberry Pi, blue USB 3 socket", "USB hub on the rover, not drawn", "round, USB 2 or better", black, "unproven",
        [tube(down, 4.5)], None, ["R43"], "opening in the pod's floor", "Drawn to just in front of the stop button, where it turns forward close under the plate. Its plug goes through at a slant: 19 free there, VERIFY with the real plug. Unplug it before the pod comes off.")

    boxes = P.pod_internal_boxes()
    hub = boxes["pod_usb_hub"]
    hz, side = (hub[4] + hub[5]) / 2.0, [hub[2] + s for s in P.POD_HUB_SOCKET]     # its sockets: height, y of the three on its side
    # display power
    a = lane(1, -1)
    (u_pow, _, y_plug), _ = P.DISPLAY_USB
    d_plug = sum(P.DISPLAY_USB_SIZE[1:]) / 2.0
    bx0, bx1, by0, by1, bz0, bz1 = boxes["pod_buck"]
    bxm = (bx0 + bx1) / 2.0
    chy = (P.POD_TRAY[3] + P.POD_CHANNEL[1] - P.POD_CHANNEL[3]) / 2.0                      # middle of the power channel
    chz = P.POD_CHANNEL[2] + P.POD_CHANNEL[3]
    z_pi, z_dis, z_ad, z_vo = chz + 2.1, chz + 6.2, chz + 9.9, chz + 13.4                    # one on the other in it
    j1, j2, jb = P.POD_JOINTS                                # two wire joints at the front, one beside the UPS
    jx, jm, z_j = (j1[0] + j1[1]) / 2.0, (j1[3] + j2[2]) / 2.0, j1[5] + 7.0
    first = rounded([pod(bxm, by0, 13), pod(bxm, 24, 13), pod(bxm, 24, 6), pod(61.5, 24, 6), pod(61.5, -8, 6), pod(61.5, -8, z_j - 3), pod(jx - 2.7, -8, z_j - 3), pod(jx - 2.7, -13, z_j - 3)], 4)
    ends = [rounded([pod(jx - 2.7, -13, z_j - 3), pod(jx - 2.7, y, z_j - 3), pod(jx, y, z_j - 3), pod(jx, y, j1[5] - 1.0)], 2) for y in (sum(j[2:4]) / 2.0 + 2.8 for j in (j1, j2))]
    ends += [rounded([pod(jx, jm, z_j), pod(jx, y, z_j), pod(jx, y, j1[5] - 1.0)], 3) for y in (sum(j[2:4]) / 2.0 - 2.8 for j in (j1, j2))]
    line = np.vstack([rounded([pod(jx, jm, z_j), pod(61.5, jm, z_j), pod(61.5, 3, z_j), pod(54, 3, z_dis), pod(54, 9.9, z_dis), pod(-20, 9.9, z_dis), pod(-20, 9.9, lz), pod(-20, pow_y, lz), pod(lx, pow_y, lz)], 4), turn_up(pow_y, 1, -1)[1:], a[:-7],
                      rounded([a[-7], *into(u_pow, y_plug, d_plug, 26.0, 0.0, 104.0, 0.0)], 8)])
    add("display_power", "Display power (5 V)", "Small 5 V converter, output", "Display, socket marked 5V", "two wires, 24 AWG or thicker, to micro-USB",
        black, "unproven", [tube(line, 3.6), tube(first, 3.6), *(tube(q, 1.7) for q in ends)], None, ["P12", "P13"], "both loops, its lane, slot and plug space",
        f"The converter's own two wires, {length(first):.0f} long, end in two small lever connectors at the front wall; from there drawn {length(line):.0f} long, without the {P.POD_LID_SLACK:g} spare for the lid. The converter is not bought.")

    # servo leads: both straight from the adapter
    plug_x = sum(P.SERVO_PLUG_A) / 2.0
    line = rounded([pod(ax0 - 1, ay0 + 10.5, 10), pod(-55, ay0 + 10.5, 10), pod(-55, -10.3, 16), pod(-55, -10.3, 47), pod(-55, -6, 55), pod(-55, 0, 62), pod(-55, 0, 72), pod(-49, 0, 72), (-40, 0, 4), (plug_x - 6, 0, 5), (plug_x, 0, P.PAN_SERVO_Z)], 6)
    add("pan_servo_lead", "Pan servo lead", "Servo adapter, one servo socket", "Pan servo (ID 8)", "three wires, 5264 plugs", dark, "unproven",
        [tube(line, 3.2)], None, ["P30", "P31", "P32"], "not checked", f"Drawn {length(line):.0f} long; leaves the slot under the collar, straight into the tower. Length to be measured.")
    a = lane(-1, -1)
    stop = int(np.argmin(np.linalg.norm(a - m["round tilt"][0], axis=1))) + 6                  # just past the upper clamp
    past = [a[stop] - 4.0 * n[stop], a[stop] - 4.0 * n[stop] - 8.0 * b[stop] * np.sign(b[stop][1])]        # out beside the HDMI cable, not through it
    line = np.vstack([rounded([pod(ax0 - 1, ay0 + 22.5, 10), pod(-49.5, ay0 + 22.5, 10), pod(-49.5, tilt_y, 10), pod(-49.5, tilt_y, lz), pod(slot + 1.9, tilt_y, lz), pod(slot + 1.9, tilt_y, 53), pod(slot + 1.9, 1.9, P.POD_BASE_H - P.POD_CABLE_STRAIGHT + 2.0), a[0]], 5), a[1:stop],
                      rounded([a[stop], *past, (ax - 44, -24, az - 12), (ax - 32, -29, az - 4), (ax - plug_x, -27, az), (ax - plug_x, P.MAST_TILT_Y0 - 1, az)], 8)])
    add("tilt_servo_lead", "Tilt servo lead", "Servo adapter, second servo socket", "Tilt servo (ID 7)", "three wires, 5264 plugs, one long lead", black, "unproven",
        [tube(line, 3.2)], None, ["P33", "P34", "P35"], "pan loop and slot", f"Drawn {length(line):.0f} long. It leaves the sleeve at the upper clamp. If no ready-made lead is long enough, it goes on from the pan servo's second socket instead.")

    # --- round HDMI cable --------------------------------------------------
    hdmi = px1 - P.POD_HDMI_X[1]
    tx0, tx1, ty0, ty1, tz0, tz1 = P.POD_TRAY
    z0, dh = top + 1.65, P.HDMI_CABLE_D
    wall = P.POD_TRAY_WALL[0]
    zin, yin = tz1 - P.POD_TRAY_IN[2] / 2.0 - 1.0, sum(P.POD_TRAY_IN[:2]) / 2.0
    a = lane(-1, 1)
    lx0, lx1, ly0, ly1 = tx0 + wall + dh, tx1 - wall - dh, ty0 + wall + dh / 2, ty1 - wall - dh / 2
    zl = tz0 + P.POD_TRAY_WALL[1] + dh / 2
    hy, xb = py1 + P.PLUG_HDMI_MICRO[2], hdmi + 2.0 * P.HDMI_TURN_R
    turn, q, up = P.HDMI_TURN_R, P.HDMI_CABLE_BEND, 5.0       # the half turn at the plug; every other bend in here has at least q
    yin = hy + up - q                                        # through the notch in the tray's front end
    quarter = np.linspace(0, math.pi / 2, 10)
    inside = [pod(hdmi, hy, z0), *(pod(hdmi + turn * (1 - math.cos(w)), hy + up + turn * math.sin(w), z0) for w in np.linspace(0, math.pi, 25)),
              *(pod(xb, hy + up - q * math.sin(w), z0 + q * (1 - math.cos(w))) for w in quarter[1:]), *(pod(xb - q * (1 - math.cos(w)), yin, zin - q + q * math.sin(w)) for w in quarter)]
    z = zl + 0.2
    x_a, x_b = tx1 - 2.0, 1.0                                # softly down and across to the tray's left side
    inside += [pod(x_a + (x_b - x_a) * t, yin + (ly1 - yin) * t * t * (3 - 2 * t), zin + (z - zin) * t * t * (3 - 2 * t)) for t in np.linspace(0, 1, 21)]
    corners = [inside[-1]]
    for _ in range(1):                                     # one turn of spare round the rib
        corners += [pod(lx0, ly1, z), pod(lx0, ly0, z), pod(lx1, ly0, z + dh / 2), pod(lx1, ly1, z + dh)]
        z += dh + 0.2
    # then up through the middle plate to its lane, in two arcs
    x_a, r_up = -0.5, q + 0.5
    side_, rise_ = hdmi_y - ly1, lz - z
    way_ = math.hypot(side_, rise_)
    a_up = math.acos(1.0 - way_ / (2.0 * r_up))
    arcs = [(r_up * math.sin(w), r_up * (1 - math.cos(w))) for w in np.linspace(0, a_up, 12)]
    arcs += [(2.0 * r_up * math.sin(a_up) - x, way_ - h) for x, h in reversed(arcs)]
    corners.append(pod(x_a, ly1, z))
    inside = np.vstack([inside, rounded(corners, 11.5)[1:], [pod(x_a - x, ly1 + side_ * h / way_, z + rise_ * h / way_) for x, h in arcs[1:]], [pod(lx, hdmi_y, lz)]])
    d_hdmi, mid_u = sum(P.DISPLAY_HDMI[4:6]) / 2.0, sum(P.DISPLAY_HDMI[2:4]) / 2.0
    line = np.vstack([inside, turn_up(hdmi_y, -1, 1)[1:], a[:-7], rounded([a[-7], *into(mid_u, P.DISPLAY_HDMI[1], d_hdmi, 24.0, 6.0, 105.0, 20.0)], 12)])
    add("hdmi", "HDMI cable, thin and round", "Raspberry Pi, HDMI-A-2 (the micro-HDMI socket away from USB-C)", "Display, HDMI", f"round, about {dh:g} thick, straight plugs",
        black, "unproven", [tube(line, dh)], P.HDMI_CABLE_LENGTH, ["P22"], "both loops, its lane and slot, both plug spaces and the spare in the tray, by check_pod.py",
        f"Drawn {length(line):.0f} long, with one turn of spare in the cable tray, {P.hdmi_spare_turn():.0f} each; there is room for four. The cable is not bought: its bend while moving is a test.")

    # --- Wi-Fi --------------------------------------------------------------
    sxw, _, zw = P.POD_WIFI_SLOT
    hy = P.POD_BASE_W / 2.0
    g0, g1, gf, _ = P.WIFI_GUTTER
    gt = (g0 + g1) / 2.0
    mast = lambda r, t, z: R.from_pod(R.mast_place(cq.Vertex.makeVertex(r, t, z))).Center().toTuple()
    line = rounded([pod(hub[0] - 1, side[0], hz), pod(hub[0] - 29, side[0], hz), pod(hub[0] - 50, side[0], 53.6), pod(sxw, side[0], 53.6), pod(sxw, -hy - 2, 53),
                    mast(-54, gt, gf + 4), mast(-32, gt, gf + 5), mast(-14, gt - 0.5, 58), mast(-1, 6, 63), mast(0, 0, 70)], 13)
    w, t, long = P.WIFI_SOCKET
    z1 = P.WIFI_MAST_Z - 5.0
    end = R.from_pod(R.mast_place(R.box(-t / 2, t / 2, -w / 2, w / 2, z1 - long, z1)))
    ev, ef = end.tessellate(0.5)
    add("wifi_usb", "Wi-Fi extension (USB 2)", "USB hub in the pod", "Wi-Fi adapter on its mast", "round, USB 2.0 extension, 24 AWG power wires", black, "unproven",
        [tube(line, 4.5), (np.array([v.toTuple() for v in ev]), np.array(ef))], 500.0, ["P23"], "opening in the right wall, behind the mast's bracket",
        f"Drawn {length(line) + long:.0f} long with its socket end; 0.3 m would leave too little to take the mast off; 0.5 m leaves about {500 - length(line) - long:.0f}, two flat turns above the drum. The adapter is not measured.")

    # --- power inside the pod -----------------------------------------------
    usbc = px1 - 11.2
    line = rounded([pod(ux0 + 1, sock["5V"], sz), pod(ux0 - 7, sock["5V"], sz), pod(ux0 - 7, sock["5V"], 6.5), pod(ux0 - 7, 10.2, 6.5), pod(ux0 - 7, 10.2, z_pi), pod(usbc, 10.2, z_pi), pod(usbc, 10.2, top + 1.6), pod(usbc, py1 + 1, top + 1.6)], 8)
    add("pi_power", "Pi power (5 V), one lead", "UPS, socket marked 5V", "Raspberry Pi, USB-C", "two wires, 20 or 22 AWG, XH2.54 to USB-C", dark, "unproven",
        [tube(line, 4.0)], None, ["P01", "P02"], "both plugs",
        f"Drawn {length(line):.0f} long, in the power channel. For the Pi, its SSD and the camera only. The plug is rated 3 A: bench test first (HARDWARE 4.2).")
    lev = [np.array([x + P.LEVER_SIZE[0] / 2.0, P.LEVER_Y, 23.0]) for x in P.LEVER_X]
    ly = lambda k: P.LEVER_Y + 3.0 + 6.0 * k                 # the five ways of a lever connector
    lxm = (lev[0][0] + lev[1][0]) / 2.0
    hx, hhy = sum(P.UPS_HEADER[:2]) / 2.0, sum(P.UPS_HEADER[2:]) / 2.0
    line = rounded([pod(hx, hhy - 3, 24), pod(hx, hhy - 3, 35.8), pod(51, hhy - 3, 35.8), pod(51, 24, 39.4), pod(51, hub[2] - 14, 39.4), pod(51, hub[2] - 14, hz), pod(56.5, hub[2] - 14, hz), pod(56.5, hub[2] - 1, hz)], 5)
    add("hub_supply", "Hub supply (5 V)", "UPS, 8-pin header", "USB hub in the pod, 5 V input", "two wires, 22 AWG", dark, "unproven",
        [tube(line, 2.8)], None, ["P03", "P04"], "header plug", f"Drawn {length(line):.0f} long. Find the pins with the meter first: reversed it puts 5 V in the wrong place.")
    f0, f1, f2, f3, _, f5 = P.POD_FUSE_ROOM
    fxm, fym = (f0 + f1) / 2.0, (f2 + f3) / 2.0
    xw, yw = -56.0, 82.5                                     # the lane behind the switch, and the one along the left wall
    bym, bzm = (jb[2] + jb[3]) / 2.0, (jb[4] + jb[5]) / 2.0
    bat = [rounded([pod(ux0 + 1, sock["BAT"], sz), pod(-49.5, sock["BAT"], sz), pod(-49.5, sock["BAT"], 21), pod(-49.5, bym, 21), pod(-49.5, bym, bzm + 2.8), pod(jb[0] + 1, bym, bzm + 2.8)], 4),
           rounded([pod(jb[0] + 1, bym, bzm - 2.8), pod(-54, bym, bzm - 2.8), pod(-54, bym, 14), pod(-54, fym, 14), pod(f1, fym, 14)], 4),
           rounded([pod(lxm, fym, f5), pod(lxm, fym, 46), pod(lxm, ly(4), 46), pod(lxm, ly(4), 23)], 6),
           rounded([pod(lxm, ly(3), 23), pod(lxm, ly(3), 43.6), pod(xw, ly(3), 43.6), pod(xw, yw, 43.6), pod(bxm, yw, 43.6), pod(bxm, yw, 13), pod(bxm, by1, 13)], 6),
           rounded([pod(lxm, ly(0), 23), pod(lxm, ly(0), z_ad), pod(xw, ly(0), z_ad), pod(xw, 13.4, z_ad), pod(4, 13.4, z_ad), pod(4, 13.4, 15.6), pod(4, 2, 15.6), pod(4, ay0 + 20.8, 12), pod(ax1, ay0 + 20.8, 12)], 5)]
    add("battery_lead", "Battery lead (9 to 12.6 V)", "UPS, socket marked BAT, a small wire joint, then the 2 A fuse", "two lever connectors, then display converter and servo adapter", "two wires, split in the lever connectors", dark, "unproven",
        [tube(p, 3.4) for p in bat], None, ["P10", "P11", "P14", "P15", "P16"], "both ends", "2 A at most for everything on it, the voice board too. "
        f"NO FUSE protects the first {int(length(bat[0]) + length(bat[1]))}, from the UPS's socket to the fuse: no nick in the insulation, no loose strand, held away from edges. Drawn: to the small joint beside the UPS {int(length(bat[0]))}, from there to the fuse {length(bat[1]):.0f}, to the connectors {length(bat[2]):.0f}, to the converter {length(bat[3]):.0f}, to the servo adapter {length(bat[4]):.0f}. Only the red wire goes through the joint and the fuse; black goes straight on.")
    jy, jz, _ = P.POD_JACK
    kx, kz, _ = P.POD_SWITCH
    wall = P.POD_BASE_W / 2.0 - P.POD_SHELL_T
    back = P.POD_BASE_L / 2.0
    line = rounded([pod(-back + 10, jy, jz), pod(-56.3, jy, jz), pod(-56.3, sock["INPUT"], jz), pod(-56.3, sock["INPUT"], sz), pod(ux0 + 1, sock["INPUT"], sz)], 5)
    add("charge_lead", "Charging lead (12.6 V)", "Charging jack in the rear wall", "UPS, socket marked INPUT", "two wires, comes with the UPS (150)", dark, "decided",
        [tube(line, 3.2)], 150.0, ["P40"], "both ends", f"Drawn {length(line):.0f} long; the rest folds flat beside the UPS.")
    line = rounded([pod(kx, wall - 16, kz), pod(kx, wall - 25, kz), pod(-51.5, wall - 25, kz), pod(-51.5, sock["SWITCH"], kz), pod(-51.5, sock["SWITCH"], sz), pod(ux0 + 1, sock["SWITCH"], sz)], 5)
    add("switch_lead", "Switch lead", "Push switch in the left wall", "UPS, socket marked SWITCH", "two wires, comes with the UPS (150)", dark, "decided",
        [tube(line, 3.0)], 150.0, ["P41"], "both ends", f"Drawn {length(line):.0f} long; the rest folds flat beside the UPS.")
    shift = np.array([P.DISPLAY_MAST_X, 0.0, P.POD_BASE_TOP_Z])
    line = charge_lead_line() - shift
    x, y = P.CHARGE_LEAD_SLOT[:2]
    out_, wide, up_, dn = P.CHARGE_ANGLE
    body = R.build([R.box(-back - out_, -back - 0.3, y - wide / 2, y + wide / 2, jz - up_, jz + up_), R.box(-back - out_, -back - out_ + 12.0, y - wide / 2, y + wide / 2, jz - dn, jz)])
    av, af = R.from_pod(body).tessellate(0.5)
    plug = np.array([pod(x - P.POD_BASE_CENTRE_X, y, jz - dn - 28.0), pod(x - P.POD_BASE_CENTRE_X, y, jz - dn)])
    add("pod_charge_lead", "The pod's charging lead on the rover", "Socket at the rover's front, marked 12.6 V", "Pod's charging jack, through the angled adapter", "ready-made DC 5.5/2.1 lead, 0.5 m", black, "unproven",
        [tube(line, P.CHARGE_LEAD[0]), tube(plug, P.CHARGE_LEAD[1]), (np.array([v.toTuple() for v in av]), np.array(af))], 500.0, ["R50"], "under the upper plate, by check_rover.py",
        f"Drawn {length(line) + 28 + dn:.0f} long to the jack. Pull it out of the angled adapter before the pod comes off.")

    # --- wires on the Pi's header -------------------------------------------
    pin = lambda k: pod(px1 - 8.37 - 2.54 * ((k - 1) // 2), py0 + (4.77 if k % 2 else 2.23), top + P.POD_PI5_SPACER)
    top_z = 39.4 - top - P.POD_PI5_SPACER                     # up to the lane under the USB hub
    lift = lambda k: [pin(k)]
    v, spk = boxes["voice_board"], boxes["speaker_driver"]
    vz = P.VOICE_BOARD_Z + 5.0
    vp, vr, vs, vm = (P.VOICE_BOARD_LOCAL[0] + x for x in P.VOICE_BOARD_SOCKETS)
    way, folds = R.ribbon_line()
    s45 = math.radians(P.MIC_ARRAY_TURN)
    across = (-math.sin(s45), math.cos(s45), 0.0)
    first = rounded([pod(*p) for p in way[:4]], 3.0)
    second = rounded([pod(*p) for p in way[3:]], 2.5)
    add("voice_ribbon", "Microphone ribbon", "Round microphone board, in its head on the lid", "Voice board", "flat, 24 wires, 0.5 apart", flat, "unproven",
        [band(first, across, P.MIC_RIBBON_W, 0.8), band(second, (1, 0, 0), P.MIC_RIBBON_W, 0.8)], P.MIC_RIBBON,
        ["P68"], "its length, by check_pod.py", f"Lies flat on the inner cover, with {folds} fold of 45 degrees; uses {length(first) + length(second) + 8:.0f}, the rest folds once on that cover. Not bought. The places of both sockets are read from the maker's photos, VERIFY.")
    line = rounded([pod(lxm, ly(1), 23), pod(lxm, ly(1), z_vo), pod(xw + 4, ly(1), z_vo), pod(xw + 4, chy, z_vo), pod(vp, chy, z_vo), pod(vp, chy, 37), pod(vp, 5.0, 42), pod(vp, 5.0, vz), pod(vp, v[2], vz)], 4)
    add("voice_power", "Voice board power (9 to 12.6 V)", "The two lever connectors, behind the 2 A fuse", "Voice board, 12 V screw terminal", "two wires", dark, "unproven",
        [tube(line, 2.8)], None, ["P17"], "not checked", f"Drawn {length(line):.0f} long. Not bought. Test the board at 9 V first.")
    line = rounded([pod(P.POD_HUB_X, hub[3] + 1, hz), pod(P.POD_HUB_X, 82.5, hz), pod(30, 82.5, hz), pod(vm, 82.5, vz), pod(vm, v[3] + 1, vz)], 8)
    add("voice_usb", "Voice board USB", "USB hub in the pod, end socket", "Voice board, USB-C", "round, USB-A to USB-C, angled at the board", dark, "unproven",
        [tube(line, 3.6)], None, ["P67"], "plug space at both ends", f"Drawn {length(line):.0f} long; a 0.3 m cable folds along the left wall. Not bought.")
    add("speaker_lead", "Speaker lead", "Voice board, speaker plug", "Speaker, 3 W 8 ohm", "two wires, comes with the speaker (300)", dark, "unproven",
        [tube(rounded([pod(vs, v[2], vz), pod(vs, 4, vz), pod(20, 4, 43), pod(32.6, 4, 42.0), pod(34.6, 4.2, 34), pod(40, 4.6, 30), pod(50, 5, 29), pod(spk[0], 13, 28)], 4), 2.6)], 300.0, ["P65"], "not checked", "")
    d_hub = 3.8
    yh = -79.5                                               # along the right wall, under the camera's cable on the drum's plate
    line = rounded([pod(P.POD_HUB_X, hub[2] - 1, hz), pod(P.POD_HUB_X, yh, hz), pod(20, yh, hz), pod(-24, yh, 41.7), pod(-63.4, yh, 41.7), pod(-63.4, usb_far, top + 12), pod(px0 - 3, usb_far, top + 12)], 9.4)
    add("hub_usb", "USB hub to the Pi", "Raspberry Pi, USB 2 socket", "USB hub in the pod", "round, the hub's own cable, about 300", dark, "unproven",
        [tube(line, d_hub)], None, ["P05"], "plug space at both ends", f"Drawn {length(line):.0f} long, straight along the right wall; the rest makes one turn round the drum. The hub is not bought. It must not feed 5 V into the Pi.")
    line = rounded([*lift(8), pin(8) + (0, -0.5, top_z), pod(62, py0 + 1.7, 39.4), pod(62, -27, 39.4), pod(62, -27, 34), pod(ax1 - 31.5, -27, 34), pod(ax1 - 31.5, -27, 22), pod(ax1 - 31.5, ay0 + 33, 22), pod(ax1 - 31.5, ay0 + 33, 17)], 5)
    add("servo_uart", "Servo adapter data wires", "Raspberry Pi, header pins 6, 8, 10", "Servo adapter, UART pins", "three jumper wires, one with 1 kilo-ohm", dark, "unproven",
        [tube(line, 2.8)], None, ["P36", "P37", "P38"], "header plugs", f"Drawn {length(line):.0f} long, all three together. The servos' speed of 1 Mbit/s is not tested on these pins.")
    line = rounded([pin(3) + (0, -1.5, 0), pin(3) + (0, -1.5, top_z), pod(54.8, py0 + 4.3, 39.4), pod(54.8, 24, 39.4), pod(54.8, hhy + 3, 35.8), pod(hx, hhy + 3, 35.8), pod(hx, hhy + 3, 24)], 6)
    add("gauge_wires", "UPS gauge wires (I2C)", "Raspberry Pi, header pins 3, 5, 14", "UPS, 8-pin header", "three jumper wires", dark, "decided",
        [tube(line, 2.6)], None, ["P42", "P43", "P44"], "both ends", f"Drawn {length(line):.0f} long. Set the UPS's I2C level to 3V3 first.")

    for c in out:
        assert c["state"] in STATES, c["id"]
        shift = np.array([P.DISPLAY_MAST_X, 0.0, P.POD_BASE_TOP_Z])
        c["meshes"] = [(np.asarray(v, float) + shift, np.asarray(t)) for v, t in c["meshes"]]
    return out


if __name__ == "__main__":
    for c in cables():
        v = np.vstack([v for v, _ in c["meshes"]])
        print(f"{c['id']:16s} {c['state']:9s} box {np.round(v.min(0)).tolist()} {np.round(v.max(0)).tolist()}  {c['note'][:60]}")
