"""Boxes inside the pod: what stands where, and the room kept free for plugs, leads and hands."""

from __future__ import annotations

from common.sizes import POD_BOARD_T, SERVO_ADAPTER_SIZE
from pod.interface import DISPLAY_MAST_X, DOCK_CABLE_SLOT, DOCK_CABLE_SLOT_DX, POD_BASE_CENTRE_X, POD_BASE_H, POD_BASE_L, POD_BASE_W
from pod.params.cables import CABLE_BUNDLE_D, HDMI_CABLE_D, HDMI_TURN_R, PLUG_HDMI_MICRO, POD_CHANNEL, POD_DROP_Z, POD_HDMI_X, POD_TRAY, POD_TRAY_IN, POD_TRAY_WALL
from pod.params.inside import *
from pod.params.shell import POD_JACK, POD_SHELL_T, POD_SWITCH


def pod_internal_boxes() -> dict[str, tuple[float, float, float, float, float, float]]:
    """What stands inside the pod: (x0, x1, y0, y1, z0, z1), pod frame."""
    speaker = (SPEAKER_T, SPEAKER_L, SPEAKER_W)
    items = {
        "pod_ups": (*POD_UPS_LOCAL, *POD_UPS_SIZE, POD_UPS_Z),
        "pi5_board": (*POD_PI5_LOCAL, *POD_PI5_SIZE, POD_PI5_Z),
        "servo_bus_adapter": (*SERVO_ADAPTER_LOCAL, SERVO_ADAPTER_SIZE[0], SERVO_ADAPTER_SIZE[1],
                              SERVO_ADAPTER_SIZE[2], SERVO_ADAPTER_Z - 2.0),
        "speaker_driver": (*POD_SPEAKER_LOCAL, *speaker, SPEAKER_Z),
        "voice_board": (*VOICE_BOARD_LOCAL, VOICE_BOARD[0], VOICE_BOARD[1], VOICE_BOARD[3] + VOICE_BOARD[4], VOICE_BOARD_Z - VOICE_BOARD[4]),
        "pod_usb_hub": (POD_HUB_X, POD_HUB_Y, *POD_HUB_SIZE, POD_HUB_Z),
        "pod_buck": (*POD_BUCK_LOCAL, *POD_BUCK_SIZE, POD_SHELL_T + 1.0),
    }
    return {name: (cx - dx / 2.0, cx + dx / 2.0, cy - dy / 2.0, cy + dy / 2.0, z0, z0 + dz)
            for name, (cx, cy, dx, dy, dz, z0) in items.items()}


def hdmi_pod_length() -> float:
    """Round HDMI cable from the end of its plug at the Pi to the lid slot, without the spare turns."""
    x0, x1, y0, y1, z0, z1 = POD_TRAY
    x = POD_PI5_LOCAL[0] + POD_PI5_SIZE[0] / 2.0 - POD_HDMI_X[1]
    plug_end = POD_PI5_LOCAL[1] + POD_PI5_SIZE[1] / 2.0 + PLUG_HDMI_MICRO[2]
    notch = sum(POD_TRAY_IN[:2]) / 2.0
    zin = z1 - POD_TRAY_IN[2] / 2.0
    slot = DISPLAY_MAST_X - POD_BASE_CENTRE_X + DOCK_CABLE_SLOT_DX
    aside = 3.1416 * HDMI_TURN_R + 6.0 + abs(notch - plug_end)               # half a turn under the power channel, then back
    return aside + (zin - POD_PI5_Z - POD_BOARD_T - 1.65) + (x + 2.0 * HDMI_TURN_R - slot) + 2.0 * (y1 - y0) / 2.0 + (POD_BASE_H - zin)


def hdmi_spare_turn() -> float:
    """Length of one turn of spare round the tray's middle rib."""
    x0, x1, y0, y1, _, _ = POD_TRAY
    r = (y1 - y0) / 2.0 - POD_TRAY_WALL[0] - HDMI_CABLE_D / 2.0
    return 2.0 * (x1 - x0 - 2.0 * POD_TRAY_WALL[0] - HDMI_CABLE_D - 2.0 * r) + 6.2832 * r


def pod_keepouts() -> dict[str, tuple[float, float, float, float, float, float]]:
    """Room kept free for plugs, leads and hands (allowances, pod frame)."""
    px1 = POD_PI5_LOCAL[0] + POD_PI5_SIZE[0] / 2.0           # Pi: front (SD card) end
    px0 = POD_PI5_LOCAL[0] - POD_PI5_SIZE[0] / 2.0
    py1 = POD_PI5_LOCAL[1] + POD_PI5_SIZE[1] / 2.0           # Pi: HDMI side
    top = POD_PI5_Z + POD_BOARD_T                            # Pi: board top
    ux0 = POD_UPS_LOCAL[0] - POD_UPS_SIZE[0] / 2.0
    ax0 = SERVO_ADAPTER_LOCAL[0] - SERVO_ADAPTER_SIZE[0] / 2.0
    ax1 = SERVO_ADAPTER_LOCAL[0] + SERVO_ADAPTER_SIZE[0] / 2.0
    ay0 = SERVO_ADAPTER_LOCAL[1] - SERVO_ADAPTER_SIZE[1] / 2.0
    ay1 = SERVO_ADAPTER_LOCAL[1] + SERVO_ADAPTER_SIZE[1] / 2.0
    sx = DISPLAY_MAST_X - POD_BASE_CENTRE_X + DOCK_CABLE_SLOT_DX
    sw, sl = DOCK_CABLE_SLOT[0] / 2.0, DOCK_CABLE_SLOT[1] / 2.0
    half = CABLE_BUNDLE_D / 2.0
    hdmi, usbc = px1 - POD_HDMI_X[1], px1 - 11.2             # HDMI-A-2: HDMI-A-1 is only 14.6 from USB-C
    hw, ht, hl = PLUG_HDMI_MICRO
    hy = py1 + hl                                            # the cable turns up here
    hz = top + 1.65                                          # middle of the socket
    tx0, tx1, ty0, ty1, tz0, tz1 = POD_TRAY
    jy, jz, _ = POD_JACK
    kx, kz, _ = POD_SWITCH
    rear = POD_BASE_L / 2.0 - POD_SHELL_T
    wall = POD_BASE_W / 2.0 - POD_SHELL_T
    (vx, vy), hub, buck = VOICE_BOARD_LOCAL, pod_internal_boxes()["pod_usb_hub"], pod_internal_boxes()["pod_buck"]
    side = [hub[2] + s for s in POD_HUB_SOCKET]
    return {
        "usb plugs": (px0 - 43.0, px0 - 3.0, py1 - 56.0, py1 - 21.0, top, top + 16.0),
        "usb-c plug": (usbc - 6.5, usbc + 6.5, py1, py1 + 32.0, top - 3.5, top + 6.0),
        "hdmi plug": (hdmi - hw / 2.0, hdmi + hw / 2.0, py1, hy, hz - ht / 2.0, hz + ht / 2.0),
        "pin header plugs": (px1 - 59.0, px1 - 5.0, py1 - 56.5, py1 - 49.0, top, top + POD_PI5_SPACER),
        # past the edge of the M.2 board, which is open 4.9 beside the header
        "pin header wires": (px1 - 57.5, px1 - 7.0, py1 - 58.5, py1 - 51.5, top + POD_PI5_SPACER, top + 28.0),
        "sd card": (px1, px1 + 10.0, py1 - 36.0, py1 - 20.0, POD_PI5_Z - 3.0, top),
        "ups leads": (ux0 - 8.0, ux0 + 8.0, POD_UPS_LOCAL[1] - 19.5, POD_UPS_LOCAL[1] + 19.5, POD_UPS_Z, 34.0),
        # screw terminal only: a plug in the jack would hit the HDMI plug, and USB-C is not used in the pod
        "adapter power wires": (ax1, ax1 + 14.0, ay0 + 16.8, ay0 + 24.8, SERVO_ADAPTER_Z, 20.0),
        "servo plugs": (ax0 - 14.0, ax0 + 5.5, ay0, ay1, SERVO_ADAPTER_Z, 30.0),
        "charging jack": (-rear, -rear + 20.0, jy - 5.5, jy + 5.5, jz - 5.5, jz + 5.5),
        "switch": (kx - 6.8, kx + 6.8, wall - 22.0, wall, kz - 6.8, kz + 6.8),
        "hdmi bend": (hdmi - 3.0, hdmi + 2.0 * HDMI_TURN_R + 3.0, hy, hy + HDMI_TURN_R + 6.5, hz - 2.0, hz + 3.0),       # half a turn, flat, under the power channel
        "hdmi going up": (tx1 + 1.0, hdmi + 2.0 * HDMI_TURN_R + 3.0, POD_TRAY_IN[0], hy, hz + 6.0, tz1 - 1.0),
        "hdmi spare, left": (tx0 + POD_TRAY_WALL[0], tx1 - POD_TRAY_WALL[0], (ty0 + ty1) / 2.0 + 1.0, ty1 - POD_TRAY_WALL[0], tz0 + POD_TRAY_WALL[1], tz1),
        "hdmi spare, right": (tx0 + POD_TRAY_WALL[0], tx1 - POD_TRAY_WALL[0], ty0 + POD_TRAY_WALL[0], (ty0 + ty1) / 2.0 - 1.0, tz0 + POD_TRAY_WALL[1], tz1),
        "power channel": (tx0, POD_CHANNEL[0], ty1, POD_CHANNEL[1] - POD_CHANNEL[3], POD_CHANNEL[2] + POD_CHANNEL[3], tz1),
        "ups header plug and wires": (*UPS_HEADER, POD_UPS_Z + POD_BOARD_T, 35.4),
        "lever connector wires": (LEVER_X[0], LEVER_X[1] + LEVER_SIZE[0], LEVER_Y, LEVER_Y + LEVER_SIZE[1], POD_SHELL_T + LEVER_SIZE[2] + 1.0, 50.0),
        "voice board, USB plug": (vx - 6.0, vx + 9.0, vy + VOICE_BOARD[1] / 2.0, wall, VOICE_BOARD_Z - 1.5, VOICE_BOARD_Z + 10.6),
        "voice board, wires and ribbon": (vx - 23.0, vx + 26.0, vy - VOICE_BOARD[1] / 2.0 - 12.0, vy - VOICE_BOARD[1] / 2.0, VOICE_BOARD_Z, VOICE_BOARD_Z + 10.6),
        "hub, side plug": (hub[0] - POD_HUB_PLUGS[0], hub[0], side[0] - 9.0, side[0] + 9.0, POD_HUB_Z + 0.5, hub[5] - 0.5),
        "hub, end plug": (POD_HUB_X - 9.0, POD_HUB_X + 9.0, hub[3], hub[3] + POD_HUB_PLUGS[1], POD_HUB_Z + 0.5, hub[5] - 0.5),
        "hub, own cable and power plug": (hub[0], hub[1], hub[2] - POD_HUB_PLUGS[2], hub[2], POD_HUB_Z + 0.5, hub[5] - 0.5),
        "display converter leads": (buck[0], buck[1], buck[2] - POD_BUCK_LEAD, buck[3] + POD_BUCK_LEAD, POD_SHELL_T + 1.0, buck[5]),
        "2 A fuse holder": POD_FUSE_ROOM,
        "5 V joints, wires": (POD_JOINTS[0][0], POD_JOINTS[0][1], POD_JOINTS[0][2], POD_JOINTS[1][3], POD_JOINTS[0][5], POD_JOINTS[0][5] + POD_JOINT_WIRES),
        "BAT joint, wires": (POD_JOINTS[2][0] - POD_JOINT_WIRES, POD_JOINTS[2][0], *POD_JOINTS[2][2:]),
        "cables on the middle plate": (MID_LANES[0], MID_LANES[1], MID_LANES[2] + 1.2, MID_LANES[3] - 1.2, sum(MID_PLATE), MID_LANES[4]),
        "cable drop": (sx - sw, sx + sw, -sl, sl, 0.0, POD_DROP_Z),
        # above that only the cables themselves; their plugs go through before the voice board is in
        "cables to the lid slot": (sx - half - 3.0, sx + half + 3.0, -half - 3.0, half + 3.0, POD_DROP_Z, INNER_COVER[0]),
    }
