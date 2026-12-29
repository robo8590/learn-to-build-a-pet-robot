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


def strip(edges: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Flat ribbon from its two edges, (n, 2, 3)."""
    tri = [t for i in range(len(edges) - 1) for t in ((2 * i, 2 * i + 1, 2 * i + 2), (2 * i + 1, 2 * i + 3, 2 * i + 2))]
    return edges.reshape(-1, 3), np.array(tri)


def flat(points, wide, r: float = 0.0) -> np.ndarray:
    line = even(rounded(points, r) if r else np.array(points, float), 2.0)
    w = np.array(wide, float) * P.RIBBON_W / 2.0
    return np.stack([line - w, line + w], 1)


def moving() -> dict[str, np.ndarray]:
    """The settled loops with the display straight ahead and level."""
    return {"round pan": C.pan_ropes([0.0])[0.0].x, "round tilt": C.tilt_ropes([0.0])[0.0].x,
            "ribbon pan": C.pan_ribbons([0.0])[0.0].x, "ribbon tilt": C.tilt_ribbons([0.0])[0.0].x}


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
    cx = P.DOCK_CABLE_SLOT_DX - P.DOCK_CABLE_SLOT[0] / 2.0 + half
    low = np.array([P.PAN_CLAMP_X - P.CABLE_BAR_T - half, 0.0, P.PAN_CLAMP_STRAP_Z[0]])
    middle = np.vstack([rounded([(cx, 0, -22), (cx, 0, -4), low, m["round pan"][0]], 25), m["round pan"][1:], m["round tilt"]])
    middle = even(middle)
    n, b = frames(middle)
    lane = lambda i, j: middle + 2.4 * (i * n + j * b)        # four cables side by side, two by two
    behind = R.deep(P.DISPLAY_HOUSING_DEPTH + 3.0)           # just behind the housing's back
    into = lambda u, y, d: [(ax + 14, 34, az + 2), (behind - 2, 50, az + u * 0.4), (behind, 66, az + u), (behind, 91, az + u),
                            (behind + 1, y + 13, az + u), (R.deep(d), y + 14, az + u), (R.deep(d), y, az + u)]

    # camera, with its spare as three flat turns above the USB plugs
    turns = np.linspace(0, 3 * 2 * math.pi, 140)
    coil = np.array([pod(-48 + 18 * math.cos(a), -58 + 18 * math.sin(a), 31.0 + 9.0 * a / turns[-1]) for a in turns])
    cam = R.camera_mid()
    dia, bend, _ = P.DEPTH_CAM_CABLE
    cam_d = P.DEPTH_CAM_FRONT_D + P.DEPTH_CAM_BODY_D - P.DEPTH_CAM_USB[1]
    cam_y = P.DEPTH_CAM_Y + P.DEPTH_CAM_USB[0] + P.DEPTH_CAM_USB_PLUG[2]
    a = lane(1, 1)
    start = rounded([pod(px0 - 3, usb_mid, top + 4), pod(px0 - 32, usb_mid, top + 4), pod(px0 - 36, usb_mid - 6, 27), coil[0]], 10)
    down = rounded([coil[-1], pod(-68, -44, 38), pod(-66, -34, 26), pod(-64, -14, 24), a[0]], 12)
    up = rounded([a[-1], (ax + 14, 36, az), (behind - 1, 52, az + 8), (R.deep(cam_d), cam_y + bend, az + 40),
                  (R.deep(cam_d), cam_y + bend, az + cam), (R.deep(cam_d), cam_y - 1, az + cam)], bend)
    line = np.vstack([start, coil, down, a, up])
    add("camera_usb3", "Camera cable (USB 3)", "Raspberry Pi, blue USB socket (middle pair). Proposed now: the USB hub, not drawn", "Orbbec Gemini 2, USB-C", "round, USB 3 A to C, about 4.5 thick",
        (0.10, 0.55, 0.95), "unproven", [tube(line, dia)], P.DEPTH_CAM_USB_LEN, ["P20"],
        "loops, slot, and the end beside the camera",
        f"Drawn {length(line):.0f} long: {length(line) - length(coil):.0f} of route and three flat turns of spare, {length(coil):.0f}. With 40 of slack for the lid that leaves "
        f"{P.DEPTH_CAM_USB_LEN - length(line) - P.POD_LID_SLACK:.0f} without a place. The place of the turns is not proven. Cable and camera are not bought. "
        "With the proposed USB hub this cable goes on through the floor, and the turns in the pod are not needed.")

    # touch and display power
    a = lane(-1, 1)
    (u_pow, _, y_plug), (u_touch, _, _) = P.DISPLAY_USB
    d_plug = sum(P.DISPLAY_USB_SIZE[1:]) / 2.0
    line = np.vstack([rounded([pod(px0 - 3, usb_far, top + 4), pod(px0 - 38, usb_far, top + 4), pod(-66, -50, 18), pod(-61, -26, 20), a[0]], 12), a,
                      rounded([a[-1], *into(u_touch, y_plug, d_plug)], 8)])
    add("touch_usb", "Touch cable (USB 2)", "Raspberry Pi, USB 2 socket", "Display, socket marked USB (touch)", "round, USB-A to micro-USB, up to 4.5 thick",
        (0.98, 0.72, 0.15), "unproven", [tube(line, 3.6)], None, ["P21"], "loops, slot and plug space",
        f"Drawn {length(line):.0f} long, without spare. Must not feed 5 V back into the Pi: measure first (HARDWARE 4.2).")
    a = lane(-1, -1)
    bx0, bx1, by0, by1, bz0, bz1 = P.pod_internal_boxes()["pod_buck"]
    line = np.vstack([rounded([pod(bx0, (by0 + by1) / 2, bz1 - 2), pod(bx0 - 11, (by0 + by1) / 2, 14), pod(21, 14, 24), pod(-4, 1, 25), pod(-50, 1, 25), pod(-61, 1, 27), a[0]], 9), a,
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

    # --- flat HDMI ribbon ---------------------------------------------------
    hdmi = px1 - P.POD_HDMI_X[1]
    _, _, long, inside = P.HDMI_MICRO_END
    z0, z1 = top + 1.65, P.POD_TRAY[3] + P.POD_TRAY_WALL[1] + 0.5
    sx = P.DOCK_CABLE_SLOT_DX + P.DOCK_CABLE_SLOT[0] / 2.0 - 1.5
    thin = P.RIBBON_T / 2.0
    pr, tr = m["ribbon pan"], m["ribbon tilt"]
    w = np.array([0, P.RIBBON_W / 2.0, 0])
    first = pr[0].mean(axis=0)
    parts = [flat([pod(hdmi, py1 + 1.4 + long - inside, z0), pod(hdmi, P.RIBBON_W / 2.0, z0)], (1, 0, 0)),
             flat([pod(hdmi - P.RIBBON_W / 2.0, 0, z0 + 0.4), pod(P.POD_RIBBON_RISE_X, 0, z0 + 0.4), pod(P.POD_RIBBON_RISE_X, 0, z1),
                   (sx, 0, z1 - P.POD_BASE_H), (sx, 0, 2), (first[0], 0, 16), first], (0, 1, 0), P.RIBBON_BEND_MIN),
             pr, np.stack([pr[-1], [tr[0] - w, tr[0] + w]]), np.stack([tr - w, tr + w], 1)]
    end = tr[-1]
    ins = R.deep(P.RIBBON_LANE_D[1] - 1.0)
    lane_z, hd = az + P.RIBBON_LANE_U, sum(P.DISPLAY_HDMI[4:6]) / 2.0
    mid_u = sum(P.DISPLAY_HDMI[2:4]) / 2.0
    y_end = P.DISPLAY_HDMI[1] + P.HDMI_END[2] - P.HDMI_END[3]
    y_down = y_end + P.RIBBON_END_STIFF + P.RIBBON_W / 2.0
    parts += [flat([end, (ins, 0, end[2]), (ins, 0, lane_z + P.RIBBON_W / 2.0)], (0, 1, 0), P.RIBBON_SLOT_R),
              flat([(ins + 0.4, -P.RIBBON_W / 2.0, lane_z), (ins + 0.4, y_down + P.RIBBON_W / 2.0, lane_z)], (0, 0, 1)),
              flat([(ins + 0.8, y_down, lane_z + P.RIBBON_W / 2.0), (ins + 0.8, y_down, az + mid_u - P.RIBBON_W / 2.0)], (0, 1, 0)),
              flat([(ins + 1.2, y_down + P.RIBBON_W / 2.0, az + mid_u), (R.deep(hd), y_end, az + mid_u)], (0, 0, 1))]
    add("hdmi_ribbon", "Flat HDMI ribbon", "Raspberry Pi, HDMI-A-2 (the micro-HDMI socket away from USB-C)", "Display, HDMI", f"flat, 20 contacts, about {P.RIBBON_W:g} wide",
        (0.95, 0.45, 0.10), "unproven", [strip(e) for e in parts], P.RIBBON_LENGTH, ["P22"], "whole route, by check_pod.py",
        "Route 648. The other 152 lie in the ribbon tray and are not drawn. Three open points: its bend while turning, and the space it shares with the round cables in both loops.")

    # --- Wi-Fi --------------------------------------------------------------
    ny = sum(P.POD_REAR_NOTCH[:2]) / 2.0
    wx, wy = P.WIFI_MAST_XY
    line = rounded([pod(px0 - 3, usb_far - 1, top + 12), pod(px0 - 34, usb_far, top + 12), pod(-70, -52, 34), pod(-76, ny, 44), pod(-92, ny, 44),
                    pod(-104, -70, 44), pod(-106, -112, 50), pod(wx + 6, wy + 14, 66), pod(wx, wy, 92), pod(wx, wy, P.WIFI_MAST_Z)], 14)
    add("wifi_usb", "Wi-Fi extension (USB 2)", "Raspberry Pi, USB 2 socket", "Wi-Fi adapter on its mast", "round, USB 2.0 extension, 24 AWG power wires", (0.20, 0.80, 0.55), "unproven",
        [tube(line, 4.5)], 500.0, ["P23", "P24"], "opening in the rear wall",
        f"Drawn {length(line):.0f} long. The adapter is not measured. On a table a second extension of 1 m goes to the foot.")

    # --- power inside the pod -----------------------------------------------
    usbc = px1 - 11.2
    line = rounded([pod(ux1, sock["5V"], sz), pod(ux1 + 6, sock["5V"], sz), pod(ux1 + 9, 24, 24), pod(41, 14, 23), pod(usbc, 10, 14), pod(usbc, py1 + 1, top + 1.6)], 8)
    add("pi_power", "Pi power (5 V), one lead", "UPS, socket marked 5V", "Raspberry Pi, USB-C", "two wires, XH2.54 to USB-C", (0.75, 0.05, 0.05), "unproven",
        [tube(line, 4.0)], None, ["P01", "P02"], "both plugs",
        "Works today, but full load is 4.1 to 4.5 A and the plug is rated 3 A. Fine for light use only.")
    lev = [np.array([x + P.LEVER_SIZE[0] / 2.0, P.LEVER_Y + P.LEVER_SIZE[1] / 2.0, 26.0]) for x in P.LEVER_X]
    hx, hy = sum(P.UPS_HEADER[:2]) / 2.0, sum(P.UPS_HEADER[2:]) / 2.0
    planned = [rounded([pod(hx, hy, 34), pod(hx, hy + 6, 41), pod(lev[0][0], 82, 41), pod(*lev[0])], 6),
               rounded([pod(lev[0][0], 82, 41), pod(lev[1][0], 82, 41), pod(*lev[1])], 6),
               rounded([pod(lev[1][0], 82, 41), pod(12, 82, 38), pod(26, 62, 30), pod(28, 16, 26), pod(usbc + 3, 12, 16), pod(usbc + 3, py1 + 34, top + 2)], 8)]
    add("pi_power_two", "Pi power from both 5 V outputs", "UPS header and 5V socket, through two lever connectors", "Raspberry Pi, USB-C", "22 AWG, to a USB-C cable for 5 A", (0.95, 0.35, 0.60), "not yet",
        [tube(p, 4.0) for p in planned], None, ["P03", "P04", "P05"], "place of the connectors and the header plug",
        "Paper study only. Its fuse is undecided. Bench test first (HARDWARE 4.2).")
    bat = [rounded([pod(ux1, sock["BAT"], sz), pod(ux1 + 6, sock["BAT"], sz), pod(ux1 + 6, 46, 9), pod(bx0 + 3, 46, 9)], 5),
           rounded([pod(ux1 + 6, sock["BAT"], sz), pod(ux1 + 5, 16, 16), pod(10, ay0 + 21, 12), pod(ax1, ay0 + 21, P.SERVO_ADAPTER_Z + 5)], 7)]
    add("battery_lead", "Battery lead (9 to 12.6 V)", "UPS, socket marked BAT", "5 V converter, and the servo adapter's screw terminal", "two wires, splits in two", (0.55, 0.12, 0.10), "unproven",
        [tube(p, 3.6) for p in bat], None, ["P10", "P11", "P14", "P15", "P16"], "both ends", "2 A at most for everything on it. The place of the split and of the fuses is not decided.")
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
    mic = P.pod_internal_boxes()["mic_inmp441"]
    add("mic_wires", "Microphone wires", "Raspberry Pi, header", "INMP441 microphone", "six jumper wires", (0.95, 0.90, 0.35), "decided",
        [tube(rounded([*lift(12), pod(60, -74, 38), pod(68, -46, 38), pod(mic[0] - 6, -18.5, 36), pod(mic[0], -18.5, 32)], 6), 4.0)], None,
        [f"P5{i}" for i in range(6)], "microphone end and the header plugs", "The wires' way over the M.2 board needs the dry fit (item 6).")
    amp = P.pod_internal_boxes()["audio_amp"]
    add("amp_wires", "Amplifier wires", "Raspberry Pi, header", "MAX98357A amplifier", "five jumper wires", (0.35, 0.85, 0.90), "decided",
        [tube(rounded([*lift(40), pod(24, -70, 39), pod(47, -40, 39), pod(47, 6, 38), pod(40, 24, 26), pod((amp[0] + amp[1]) / 2, amp[2] + 4, amp[5])], 6), 3.6)], None,
        [f"P6{i}" for i in range(5)], "both ends", "Where its 5 V comes from is not written down: see the conflict list.")
    spk = P.pod_internal_boxes()["speaker_driver"]
    add("speaker_lead", "Speaker lead", "Amplifier", "Speaker, 3 W 8 ohm", "two wires, comes with the speaker (300)", (0.75, 0.75, 0.78), "decided",
        [tube(rounded([pod(amp[1] - 3, amp[3] - 6, amp[5]), pod(52, 34, 26), pod(spk[0], 34, 26)], 5), 2.6)], 300.0, ["P65"], "not checked", "")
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
