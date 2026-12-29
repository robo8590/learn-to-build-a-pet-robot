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
        cut = min(r / math.tan(max(half, 0.05)), 0.49 * lu, 0.49 * lv)
        p, q = b + u * cut, b + v * cut
        out += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in np.linspace(0, 1, 9)]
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
    line = even(line)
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


def moving() -> dict[str, np.ndarray]:
    """The settled loops with the display straight ahead and level."""
    return {"round pan": C.pan_ropes([0.0])[0.0].x, "round tilt": C.tilt_ropes([0.0])[0.0].x}


def cables() -> list[dict]:
    m = moving()
    px1 = P.POD_PI5_LOCAL[0] + P.POD_PI5_SIZE[0] / 2.0
    px0 = px1 - P.POD_PI5_SIZE[0]
    py1 = P.POD_PI5_LOCAL[1] + P.POD_PI5_SIZE[1] / 2.0
    py0 = py1 - P.POD_PI5_SIZE[1]
    top = P.POD_PI5_Z + P.POD_BOARD_T
    over = top + P.POD_PI5_SPACER + P.POD_BOARD_T            # top of the M.2 board
    usb_far, usb_mid = py1 - 47.0, py1 - 29.1               # stacks: beside the header, and the middle one
    ux1 = P.POD_UPS_LOCAL[0] + P.POD_UPS_SIZE[0] / 2.0
    sock = {n: P.POD_UPS_LOCAL[1] + dy for n, dy in (("5V", -14.0), ("BAT", -4.7), ("SWITCH", 4.7), ("INPUT", 14.0))}
    sz = P.POD_UPS_Z + P.POD_BOARD_T + 5.0
    ax0 = P.SERVO_ADAPTER_LOCAL[0] - P.SERVO_ADAPTER_SIZE[0] / 2.0
    ax1 = ax0 + P.SERVO_ADAPTER_SIZE[0]
    ay0 = P.SERVO_ADAPTER_LOCAL[1] - P.SERVO_ADAPTER_SIZE[1] / 2.0
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    out: list[dict] = []

    def add(cid, name, src, dst, kind, colour, state, meshes, mm, wires, checked, note=""):
        out.append(dict(id=cid, name=name, src=src, dst=dst, kind=kind, colour=colour, state=state, meshes=meshes,
                        length=mm, wires=wires, checked=checked, note=note))

    # --- the round bundle, from under the lid slot to the yoke -------------
    half = P.CABLE_BUNDLE_D / 2.0
    cx = P.DOCK_CABLE_SLOT_DX          # the middle of the slot
    low = np.array([P.PAN_CLAMP_X - P.CABLE_BAR_T - half, 0.0, P.PAN_CLAMP_STRAP_Z[0]])
    middle = np.vstack([rounded([(cx, 0, -22), (cx, 0, -4), low, m["round pan"][0]], 25), m["round pan"][1:], m["round tilt"]])
    middle = even(middle)
    n, b = frames(middle)
    lane = lambda i, j: middle + 2.4 * (i * n + j * b)        # four cables two by two, the thin HDMI cable in the middle
    behind = R.deep(P.DISPLAY_HOUSING_DEPTH + 3.0)           # just behind the housing's back
    into = lambda u, y, d: [(ax + 14, 34, az + 2), (behind - 2, 50, az + u * 0.4), (behind, 66, az + u), (behind, 91, az + u),
                            (behind + 1, y + 13, az + u), (R.deep(d), y + 14, az + u), (R.deep(d), y, az + u)]

    # camera: from the Pi's USB 3 socket
    cam = R.camera_mid()
    dia, bend, _ = P.DEPTH_CAM_CABLE
    cam_d = P.DEPTH_CAM_FRONT_D + P.DEPTH_CAM_BODY_D - P.DEPTH_CAM_USB[1]
    cam_y = P.DEPTH_CAM_Y + P.DEPTH_CAM_USB[0] + P.DEPTH_CAM_USB_PLUG[2]
    a = lane(1, 1)
    down = rounded([pod(px0 - 3, usb_mid, top + 12), pod(px0 - 30, usb_mid, top + 12), pod(-60, -40, 20), pod(-62, -14, 22), a[0]], 17)
    up = rounded([a[-1], (ax + 14, 36, az), (behind - 1, 52, az + 8), (R.deep(cam_d), cam_y + bend, az + 40),
                  (R.deep(cam_d), cam_y + bend, az + cam), (R.deep(cam_d), cam_y - 1, az + cam)], bend)
    line = np.vstack([down, a, up])
    add("camera_usb3", "Camera cable (USB 3)", "Raspberry Pi, blue USB 3 socket", "Orbbec Gemini 2, USB-C", "round, USB 3 A to C, about 4.5 thick",
        (0.10, 0.55, 0.95), "unproven", [tube(line, dia)], P.DEPTH_CAM_USB_LEN, ["P20"],
        "loops, slot, and the end beside the camera",
        f"Drawn {length(line):.0f} long, without the {P.POD_LID_SLACK:g} spare for opening the lid. Cable and camera are not bought.")
    down = rounded([pod(px0 - 3, usb_mid, top + 4), pod(px0 - 34, usb_mid, top + 4), pod(-60, -36, 14), pod(-58, -8, 8), pod(-58, -4, -30)], 12)
    add("rover_usb", "USB cable to the rover", "Raspberry Pi, blue USB 3 socket", "USB hub on the rover, not drawn", "round, USB 2 or better", (0.30, 0.45, 0.85), "unproven",
        [tube(down, 4.5)], None, ["R43"], "opening in the pod's floor", "Drawn to 30 below the pod. The only cable between pod and rover: unplug it before the pod comes off.")

    hub = P.pod_internal_boxes()["pod_usb_hub"]
    hz, side = (hub[4] + hub[5]) / 2.0, [hub[3] - s for s in P.POD_HUB_SOCKET]     # its sockets: height, y of the three on its side
    # touch and display power
    a = lane(-1, 1)
    (u_pow, _, y_plug), (u_touch, _, _) = P.DISPLAY_USB
    d_plug = sum(P.DISPLAY_USB_SIZE[1:]) / 2.0
    line = np.vstack([rounded([pod(P.POD_HUB_X, hub[2] - 2, hz), pod(P.POD_HUB_X, hub[2] - 28, hz), pod(24, -76, hz), pod(-20, -40, 46), pod(-50, -26, 38), pod(-61, -10, 34), a[0]], 12), a,
                      rounded([a[-1], *into(u_touch, y_plug, d_plug)], 8)])
    add("touch_usb", "Touch cable (USB 2)", "USB hub in the pod", "Display, socket marked USB (touch)", "round, USB-A to micro-USB, up to 4.5 thick",
        (0.98, 0.72, 0.15), "unproven", [tube(line, 3.6)], None, ["P21"], "loops, slot and plug space",
        f"Drawn {length(line):.0f} long, without spare. Must not feed 5 V back into the Pi: measure first (HARDWARE 4.2).")
    a = lane(-1, -1)
    bx0, bx1, by0, by1, bz0, bz1 = P.pod_internal_boxes()["pod_buck"]
    line = np.vstack([rounded([pod((bx0 + bx1) / 2, by0, bz0 + 4), pod((bx0 + bx1) / 2, by0 - 9, bz0 + 5), pod(36, 14, 20), pod(17, 13, 28), pod(-4, 1, 25), pod(-50, 1, 25), pod(-61, 1, 27), a[0]], 9), a,
                      rounded([a[-1], *into(u_pow, y_plug, d_plug)], 8)])
    add("display_power", "Display power (5 V)", "Small 5 V converter, output", "Display, socket marked 5V", "two wires, 24 AWG or thicker, to micro-USB",
        (0.90, 0.20, 0.18), "unproven", [tube(line, 3.6)], None, ["P12", "P13"], "loops, slot and plug space",
        f"Drawn {length(line):.0f} long, without spare. Its way inside the pod is only a sketch. The converter is not bought.")

    # servo bus: adapter -> pan servo -> tilt servo
    a = lane(1, -1)
    plug_x = sum(P.SERVO_PLUG_A) / 2.0
    line = rounded([pod(ax0, ay0 + 11, 11), pod(ax0 - 12, ay0 + 11, 12), pod(-56, -9, 22), pod(-56, -9, 44), (-51, -5, -8), (-49, 0, 4), (-38, 0, 4), (plug_x - 6, 0, 5), (plug_x, 0, P.PAN_SERVO_Z)], 7)
    add("pan_servo_lead", "Pan servo lead", "Servo adapter, one servo socket", "Pan servo (ID 8)", "three wires, 5264 plugs", (0.62, 0.36, 0.92), "unproven",
        [tube(line, 3.6)], None, ["P30", "P31", "P32"], "not checked", f"Drawn {length(line):.0f} long. Length to be measured.")
    start = rounded([(plug_x, -5, P.PAN_SERVO_Z), (plug_x - 6, -5, 4), (-38, -5, 4), (-46, -3, 8), low + (0, -2, 0), a[len(a) // 6]], 6)
    stop = int(np.argmin(np.linalg.norm(a - m["round tilt"][0], axis=1)))
    first = int(np.argmin(np.linalg.norm(a - m["round pan"][0], axis=1)))
    line = np.vstack([start[:-1], a[max(first, len(a) // 6):stop],
                      rounded([a[stop], (ax - 46, -16, az - 14), (ax - 30, -26, az - 4), (ax - plug_x, -27, az), (ax - plug_x, P.MAST_TILT_Y0 - 1, az)], 8)])
    add("tilt_servo_lead", "Tilt servo lead", "Pan servo, second socket", "Tilt servo (ID 7)", "three wires, 5264 plugs", (0.80, 0.55, 0.98), "unproven",
        [tube(line, 3.2)], None, ["P33", "P34", "P35"], "pan loop only", f"Drawn {length(line):.0f} long. Length to be measured.")

    # --- round HDMI cable --------------------------------------------------
    hdmi = px1 - P.POD_HDMI_X[1]
    tx0, tx1, ty0, ty1, tz0, tz1 = P.POD_TRAY
    z0, zt = top + 1.65, tz1 - P.POD_TRAY_IN[2] / 2.0
    wall, dh = P.POD_TRAY_WALL[0], P.HDMI_CABLE_D
    a = lane(0, 0)
    lx0, lx1, ly0, ly1 = tx0 + wall + dh, tx1 - wall - dh, ty0 + wall + dh / 2, ty1 - wall - dh / 2
    zl = tz0 + P.POD_TRAY_WALL[1] + dh / 2
    # in over the +Y wall, one turn round the rib and a bit more, then out at the rear
    inside = [pod(hdmi, py1 + 1, z0), pod(hdmi, ty1 + 3, z0), pod(hdmi, ty1 + 3, zt), pod(hdmi - 2, ly1, zt), pod(hdmi - 12, ly1, zl + 3), pod(lx0, ly1, zl), pod(lx0, ly0, zl),
              pod(lx1, ly0, zl), pod(lx1, ly1 - 1, zl + dh), pod(-20, ly1 - 1, zl + dh), pod(tx0 + 6, 0, zl + dh + 2), pod(a[0][0] - OFF, 0, tz1 - 3), a[0]]
    d_hdmi, mid_u = sum(P.DISPLAY_HDMI[4:6]) / 2.0, sum(P.DISPLAY_HDMI[2:4]) / 2.0
    line = np.vstack([rounded(inside, 12), a, rounded([a[-1], *into(mid_u, P.DISPLAY_HDMI[1], d_hdmi)], 8)])
    add("hdmi", "HDMI cable, thin and round", "Raspberry Pi, HDMI-A-2 (the micro-HDMI socket away from USB-C)", "Display, HDMI", f"round, about {dh:g} thick, straight plugs",
        (0.95, 0.45, 0.10), "unproven", [tube(line, dh)], P.HDMI_CABLE_LENGTH, ["P22"], "loops, slot, both plug spaces and the spare in the tray, by check_pod.py",
        f"Drawn {length(line):.0f} long, with one turn of spare in the cable tray. The cable is not bought: its bend while moving is a test.")

    # --- Wi-Fi --------------------------------------------------------------
    ny = sum(P.POD_REAR_NOTCH[:2]) / 2.0
    wx, wy = P.WIFI_MAST_XY
    line = rounded([pod(hub[0] - 2, side[2], hz), pod(hub[0] - 32, side[2], hz), pod(-14, -30, 47), pod(-60, ny, 46), pod(-76, ny, 44), pod(-92, ny, 44),
                    pod(-104, -70, 44), pod(-106, -112, 50), pod(wx + 6, wy + 14, 66), pod(wx, wy, 92), pod(wx, wy, P.WIFI_MAST_Z)], 14)
    add("wifi_usb", "Wi-Fi extension (USB 2)", "USB hub in the pod", "Wi-Fi adapter on its mast", "round, USB 2.0 extension, 24 AWG power wires", (0.20, 0.80, 0.55), "unproven",
        [tube(line, 4.5)], 500.0, ["P23"], "opening in the rear wall",
        f"Drawn {length(line):.0f} long. The adapter is not measured.")

    # --- power inside the pod -----------------------------------------------
    usbc = px1 - 11.2
    line = rounded([pod(ux1, sock["5V"], sz), pod(ux1 + 6, sock["5V"], sz), pod(ux1 + 9, 24, 24), pod(41, 14, 23), pod(usbc, 10, 14), pod(usbc, py1 + 1, top + 1.6)], 8)
    add("pi_power", "Pi power (5 V), one lead", "UPS, socket marked 5V", "Raspberry Pi, USB-C", "two wires, XH2.54 to USB-C", (0.75, 0.05, 0.05), "unproven",
        [tube(line, 4.0)], None, ["P01", "P02"], "both plugs",
        "For the Pi, its SSD and the camera only. The plug is rated 3 A: bench test first (HARDWARE 4.2).")
    lev = [np.array([x + P.LEVER_SIZE[0] / 2.0, P.LEVER_Y + P.LEVER_SIZE[1] / 2.0, 26.0]) for x in P.LEVER_X]
    hx, hy = sum(P.UPS_HEADER[:2]) / 2.0, sum(P.UPS_HEADER[2:]) / 2.0
    line = rounded([pod(hx, hy, 34), pod(hx, hy, 44), pod(-66, 76, 47), pod(-40, 76, 41), pod(6, 80, 41), pod(24, 80, 46), pod(hub[0] + 9, 82, hz), pod(hub[0] + 9, hub[3] + 2, hz)], 6)
    add("hub_supply", "Hub supply (5 V)", "UPS, 8-pin header", "USB hub in the pod, 5 V input", "two wires, 22 AWG", (0.95, 0.35, 0.60), "unproven",
        [tube(line, 3.0)], None, ["P03", "P04"], "header plug", f"Drawn {length(line):.0f} long. Find the pins with the meter first: reversed it puts 5 V in the wrong place.")
    fuse = P.POD_FUSE_ROOM
    fx = (fuse[0] + fuse[1]) / 2.0
    bat = [rounded([pod(ux1, sock["BAT"], sz), pod(ux1 + 6, sock["BAT"], sz), pod(fx, fuse[3] + 6, 7), pod(fx, fuse[2], 7), pod(fx - 6, fuse[2] - 7, 8), pod(22, 30, 22), pod(20, 74, 32), pod(-6, 82, 41), pod(lev[1][0], 82, 41), pod(*lev[1])], 6),
           rounded([pod(lev[1][0] + 6, 84, 40), pod(8, 84, 38), pod(26, 84, 6), pod((bx0 + bx1) / 2, by1 + 9, 6), pod((bx0 + bx1) / 2, by1, 6)], 6),
           rounded([pod(lev[1][0] + 4, 84, 40), pod(-4, 80, 40), pod(20, 70, 34), pod(21, 20, 20), pod(ax1 + 8, ay0 + 21, 14), pod(ax1, ay0 + 21, P.SERVO_ADAPTER_Z + 5)], 6)]
    add("battery_lead", "Battery lead (9 to 12.6 V)", "UPS, socket marked BAT, then the 2 A fuse", "two lever connectors, then display converter and servo adapter", "two wires, split in the lever connectors", (0.55, 0.12, 0.10), "unproven",
        [tube(p, 3.6) for p in bat], None, ["P10", "P11", "P14", "P15", "P16"], "both ends", "2 A at most for everything on it, the voice board too.")
    jx, jz, _ = P.POD_PANEL_JACK
    kx, kz, _ = P.POD_PANEL_SWITCH
    wall = P.POD_BASE_W / 2.0 - P.POD_SHELL_T
    add("charge_lead", "Charging lead (12.6 V)", "Charge jack in the left wall", "UPS, socket marked INPUT", "two wires, comes with the UPS", (0.85, 0.60, 0.55), "decided",
        [tube(rounded([pod(jx, wall - 8, jz), pod(jx, wall - 18, jz), pod(ux1 + 5, sock["INPUT"], sz), pod(ux1, sock["INPUT"], sz)], 5), 3.4)], 150.0, ["P40"], "both ends", "")
    add("switch_lead", "Switch lead", "Push switch in the left wall", "UPS, socket marked SWITCH", "two wires, comes with the UPS", (0.60, 0.65, 0.70), "decided",
        [tube(rounded([pod(kx, wall - 16, kz), pod(kx, wall - 22, kz), pod(ux1 + 9, 60, 27), pod(ux1 + 6, sock["SWITCH"], sz), pod(ux1, sock["SWITCH"], sz)], 6), 3.0)], 150.0, ["P41"], "both ends", "")

    # --- wires on the Pi's header -------------------------------------------
    pin = lambda k: pod(px1 - 8.37 - 2.54 * ((k - 1) // 2), py0 + (4.77 if k % 2 else 2.23), top + P.POD_PI5_SPACER)
    lift = lambda k: [pin(k), pin(k) + (0, -0.5, 7)]
    boxes = P.pod_internal_boxes()
    v, spk = boxes["voice_board"], boxes["speaker_driver"]
    vz = P.VOICE_BOARD_Z + 5.0
    vp, vr, vs, vm = (P.VOICE_BOARD_LOCAL[0] + x for x in P.VOICE_BOARD_SOCKETS)
    (rx, ry), = R.ring_at([P.MIC_ARRAY_SOCKET])
    rz = P.POD_BASE_H - P.POD_LID_T - P.MIC_ARRAY_GAP - P.MIC_ARRAY[3] + 0.5
    add("voice_ribbon", "Microphone ribbon", "Round microphone board, under the lid", "Voice board", "flat, 24 wires, 0.5 apart; drawn round", (0.95, 0.90, 0.35), "unproven",
        [tube(rounded([pod(rx, ry, rz), pod(rx - 12, ry + 4, rz), pod(-12, -18, 58), pod(vr, -10, 47), pod(vr, 0, vz), pod(vr, v[2], vz)], 6), 2.0)], P.MIC_RIBBON,
        ["P68"], "length with the lid open", "Not bought. The place of its socket on the voice board is read from the maker's photo, VERIFY. No sharp folds.")
    add("voice_power", "Voice board power (9 to 12.6 V)", "The two lever connectors, behind the 2 A fuse", "Voice board, 12 V screw terminal", "two wires", (0.75, 0.25, 0.10), "unproven",
        [tube(rounded([pod(lev[1][0] + 2, 84, 40), pod(-2, 80, 41), pod(20, 66, 44), pod(20, 20, 47), pod(12, 2, 46), pod(vp, 1, 46), pod(vp, 3, vz), pod(vp, v[2], vz)], 5), 3.0)], None, ["P17"], "not checked", "Not bought. Test the board at 9 V first.")
    add("voice_usb", "Voice board USB", "USB hub in the pod", "Voice board, USB-C", "round, USB-A to USB-C", (0.35, 0.85, 0.90), "unproven",
        [tube(rounded([pod(hub[0] - 2, side[0], hz), pod(hub[0] - 13, side[0], hz), pod(hub[0] - 15, side[0] + 10, 38), pod(14, 70, 44), pod(6, 80, 53), pod(vm, 84, 54), pod(vm, 74, vz), pod(vm, v[3], vz)], 8), 3.6)], None, ["P67"], "plug space at both ends", "Not bought.")
    add("speaker_lead", "Speaker lead", "Voice board, speaker plug", "Speaker, 3 W 8 ohm", "two wires, comes with the speaker (300)", (0.75, 0.75, 0.78), "unproven",
        [tube(rounded([pod(vs, v[2], vz), pod(vs, 2, vz), pod(16, 2, 46), pod(48, 8, 44), pod(spk[0] - 3, 12, 30), pod(spk[0], 14, 26)], 6), 2.6)], 300.0, ["P65"], "not checked", "")
    line = rounded([pod(px0 - 3, usb_far - 1, top + 12), pod(px0 - 34, usb_far, top + 12), pod(-52, -34, 40), pod(-40, -26, 47), pod(16, -4, 48), pod(20, 40, 53), pod(24, 72, 52), pod(hub[1] - 9, 78, hz), pod(hub[1] - 9, hub[3] + 2, hz)], 10)
    add("hub_usb", "USB hub to the Pi", "Raspberry Pi, USB 2 socket", "USB hub in the pod", "round, the hub's own cable, about 300", (0.55, 0.62, 0.95), "unproven",
        [tube(line, 4.0)], None, ["P05"], "plug space at both ends", f"Drawn {length(line):.0f} long. The hub is not bought. It must not feed 5 V into the Pi.")
    add("servo_uart", "Servo adapter data wires", "Raspberry Pi, header pins 6, 8, 10", "Servo adapter, UART pins", "three jumper wires, one with 1 kilo-ohm", (0.45, 0.60, 1.00), "unproven",
        [tube(rounded([*lift(8), pod(44, -72, 38), pod(4, -40, 39), pod(-6, -26, 34), pod(ax1 - 9, ay0 + 6, 20)], 6), 3.0)], None, ["P36", "P37", "P38"], "header plugs", "The servos' speed of 1 Mbit/s is not tested on these pins.")
    add("gauge_wires", "UPS gauge wires (I2C)", "Raspberry Pi, header pins 3, 5, 14", "UPS, 8-pin header", "three jumper wires", (0.55, 0.95, 0.55), "decided",
        [tube(rounded([*lift(3), pod(52, -70, 39), pod(50, -20, 40), pod(47, 12, 40), pod(10, 26, 41), pod(-60, 50, 41), pod(hx, hy, 34)], 7), 3.0)], None, ["P42", "P43", "P44"], "both ends", "Set the UPS's I2C level to 3V3 first.")

    for c in out:
        assert c["state"] in STATES, c["id"]
        shift = np.array([P.DISPLAY_MAST_X, 0.0, P.POD_BASE_TOP_Z])
        c["meshes"] = [(np.asarray(v, float) + shift, np.asarray(t)) for v, t in c["meshes"]]
    return out


if __name__ == "__main__":
    for c in cables():
        v = np.vstack([v for v, _ in c["meshes"]])
        print(f"{c['id']:16s} {c['state']:9s} box {np.round(v.min(0)).tolist()} {np.round(v.max(0)).tolist()}  {c['note'][:60]}")
