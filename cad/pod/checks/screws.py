"""Every screw of the pod: room for its head, its thread and the driver.

drive() is also used by robot/check.py, for the arm's bolts.
"""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
import pod.parts as R
from common.checks import TOUCH, compound, result, rod
from pod.checks.groups import COVERS, HUB_LATER, LATER, MIC_HEAD, POD_INSIDE


def screws() -> list[tuple]:
    """(group, head seat, direction out of the head, thread length under the
    head, thread d, head d, head height, driver d, parts present)."""
    out = []
    up, down = (0, 0, 1), (0, 0, -1)
    fixed = ["pan_tower", "pan_tray", "pan_servo", "bearings"]
    turning = ["pan_hub", "pan_spacer", "pan_coupler"]
    upper = ["display_mast", "tilt_servo"]
    everything = fixed + turning + upper + ["vesa_bracket"]
    panel = ["display_housing", "display_housing_back", "display_lcd", "display_cable_cover"]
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
        out.append(("lid to shell", (x + off, y, 0), up, 10, 3, 0, 0, 6.0, everything + ["pod_base_lid", "pod_base_shell", "pod_lid_collar"] + boards))
        if y:
            out.append(("shell to rover", (x + off, y, -P.POD_BASE_H - P.SEAT_T), down, 15, 4, 0, 0, 0,          # 16, less the spring washer
                        ["pod_base_shell"] + boards))
    out.append(("charging cap to the rear wall", (-P.POD_BASE_L / 2.0 - 3.0 + off, P.POD_JACK[0], P.CHARGE_CAP_SCREW_Z - P.POD_BASE_H), (-1, 0, 0),
                8, 3, 5.5, 3, 5.5, ["pod_base_shell", "pod_charge_cap", *MIC_HEAD] + boards))
    flange = P.POD_SPEAKER_LOCAL[0] + P.SPEAKER_T / 2.0 - sum(P.SPEAKER_FLANGE)
    for y, z in R.speaker_holes():       # goes in first: only the shell and the speaker are there
        out.append(("speaker to front wall", (flange + off, y, z - P.POD_BASE_H), (-1, 0, 0), 6, 3, 5.5, 3, 5.5,
                    ["pod_base_shell", "speaker_driver"]))
    plate = P.POD_BASE_L / 2.0 - P.POD_SHELL_T - P.M3_HUB_PAD - P.HUB_HOLDER[1]
    for y, z in P.HUB_PAD:               # after the Pi, which cannot pass its shelf; countersunk
        out.append(("USB hub holder to front wall", (plate + off, y, z - P.POD_BASE_H), (-1, 0, 0), 8, 3, 0, 0, 5.5,
                    ["pod_base_shell", "speaker_driver", "pod_hub_holder"] + [n for n in boards if n not in LATER]))
    for x, y in R.head_screws():         # on the bench, the head upside down
        out.append(("microphone head's floor to its top", (x + off, y, P.HEAD_GAP), down, 6, 2.5, 0, 0, 5.0, sorted(MIC_HEAD)))
    for x, y in R.collar_screws():
        out.append(("sleeve collar to the lid", (x + off, y, P.POD_COLLAR[3]), up, 8, 3, 0, 0, 6.0, ["pod_base_lid", "pod_lid_collar", "pod_inner_cover", "pan_tower"]))
    for x, y, _ in P.INNER_SCREWS:
        out.append(("inner cover to the shell", (x + off, y, P.INNER_COVER[0] + P.INNER_COVER[1] - P.POD_BASE_H), up, 6, 2.5, 5.0, 2.1, 5.0, ["pod_base_shell"] + boards))
    for x, y in R.voice_holes():
        out.append(("voice board to the middle plate", (x + off, y, P.VOICE_BOARD_Z + P.VOICE_BOARD[2] - P.POD_BASE_H), up, 6, 3, 5.5, 3, 5.5,
                    ["pod_base_shell"] + [n for n in boards if n not in COVERS]))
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
            ("middle plate and cable tray to the UPS standoffs", R.ups_holes(), sum(P.MID_PLATE), 8, 2.5, 5.0, 2.1),
            ("middle plate to its post", [P.MID_POST[:2]], sum(P.MID_PLATE), 6, 2.5, 5.0, 2.1),
            ("servo adapter to shell", R.adapter_holes(), P.SERVO_ADAPTER_Z + P.POD_BOARD_T, 6, 2, 4.0, 1.6)):
        for x, y in holes:
            out.append((group, (x + off, y, z - P.POD_BASE_H), up, length, d, head_d, head_h, 5.0,
                        ["pod_base_shell"] + [n for n in boards if n not in (LATER if group == "servo adapter to shell" else HUB_LATER)]))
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
    return out


def solids_there() -> dict[str, cq.Shape]:
    """Every solid a screw or its driver could meet, pan frame."""
    solids = {n: make() for n, make in R.PRINTED.items()}
    solids["pan_servo"], solids["tilt_servo"] = R.pan_servo(), R.tilt_servo()
    solids["bearings"] = compound(R.pan_bearings())
    solids["display_lcd"] = R.display_lcd()
    solids.update(R.pod_contents())
    solids.update({f"pod_lever_connector_{i + 1}": s for i, s in enumerate(R.lever_connectors())})
    solids.update({f"pod_wire_joint_{i + 1}": s for i, s in enumerate(R.wire_joints())})
    solids["depth_camera_display"], solids["depth_camera_cable"] = R.depth_camera(), R.camera_cable()
    return solids


def drive(screw_list: list[tuple], solids: dict[str, cq.Shape]) -> int:
    """One result for each group of screws. Returns the number of groups."""
    groups: dict[str, list[str]] = {}
    for group, seat, out, length, d, head_d, head_h, driver, present in screw_list:
        bad = groups.setdefault(group, [])
        start = tuple(p + 0.02 * o for p, o in zip(seat, out))
        path = [rod(driver, tuple(p + (head_h + 0.05) * o for p, o in zip(seat, out)), out,
                    120.0 if group.startswith(("speaker", "USB hub")) else 150.0)] if driver else []       # the pod is 154 long inside
        if head_d:
            path.append(rod(head_d, start, out, head_h))
        for name in present:
            for shape in path:
                if solids[name].intersect(shape).Volume() > TOUCH:
                    bad.append(f"head or driver hits {name}")
        # The whole thread, 0.3 wider than the screw, must pass every printed hole: a hole
        # that is a little out of place shows. Servos, the camera and the boards' standoffs have
        # threads, so only their core must be free, and M2 screws cut their own thread into the shell's bosses.
        inward = tuple(-o for o in out)
        core, wide = rod(1.5 if d == 2 else d - 0.6, seat, inward, length), rod(d + (0.2 if d == 2 else 0.3), seat, inward, length)
        for name in present:
            cuts_in = name.endswith("servo") or name in ("depth_camera_display", "pi5_board", "pod_ups") or (d == 2 and name == "pod_base_shell")
            vol = solids[name].intersect(core if cuts_in else wide).Volume()
            if vol > (0.2 if name.endswith("servo") else TOUCH):
                bad.append(f"thread hits {name} ({vol:.2f} mm3)")
    for group, bad in groups.items():
        count = sum(1 for s in screw_list if s[0] == group)
        result(not bad, f"{group}: {count} screws" + (" -- " + "; ".join(sorted(set(bad))) if bad else ""))
    return len(groups)


def check_screws() -> None:
    print("Screws: head room, thread room and a straight path for the driver")
    result(P.PAN_TRAY_LUG_Z[0] - 3.5 >= 0.3, "tray screw heads stay above the lid")
    all_screws = screws()
    places = drive(all_screws, solids_there())
    result(sum(s[2] for s in P.POD_SCREWS) == len(all_screws), f"screw list in pod/params/prints.py matches: {len(all_screws)} screws in {places} places")
