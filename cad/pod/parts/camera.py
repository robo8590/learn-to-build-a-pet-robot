"""The camera on top of the display with its cable, and its printed rail and adapter."""

from __future__ import annotations

import cadquery as cq

import pod.params as P
from common.shapes import V, build, csk, cyl
from pod.parts.display import dbox, dcyl, deep


def cam_u(h: float) -> float:
    """Height above the housing's top edge -> u."""
    return P.DISPLAY_HOUSING_H / 2.0 + h


def camera_mid() -> float:
    """u of the camera's middle: its lenses, screws and socket."""
    return cam_u(P.DEPTH_CAM_MOUNT_H + P.DEPTH_CAM_BODY_H / 2.0)


def depth_camera() -> cq.Solid:
    """Orbbec Gemini 2, upright; its USB-C socket is in the +Y end."""
    w, h, d = P.DEPTH_CAM_BODY_W, P.DEPTH_CAM_BODY_H, P.DEPTH_CAM_BODY_D
    fin_w, fin_d = P.DEPTH_CAM_FINS
    u, y, front = camera_mid(), P.DEPTH_CAM_Y, P.DEPTH_CAM_FRONT_D
    rear, mid = front + d, d - fin_d
    straight = w / 2.0 - h / 2.0
    add = [dbox(front, front + mid, y - straight, y + straight, u - h / 2, u + h / 2)]
    add += [dcyl(h, front, front + mid, y + s * straight, u) for s in (-1, 1)]
    add.append(dbox(front + mid - 0.5, rear, y - fin_w / 2, y + fin_w / 2, u - h / 2, u + h / 2))
    cut = [dcyl(2.5, rear - 4.0, rear + 1, y + s * P.DEPTH_CAM_HOLES / 2.0, u) for s in (-1, 1)]
    cut += [dcyl(e, front - 1, front + 0.5, y + a, u) for a, e in ((P.DEPTH_CAM_IR_Y[0], 14.0), (P.DEPTH_CAM_IR_Y[1], 14.0), (P.DEPTH_CAM_RGB_Y, 9.0))]
    a, back = P.DEPTH_CAM_USB
    cut.append(dbox(rear - back - 1.7, rear - back + 1.7, y + a - 6.0, y + a + 1.0, u - 4.6, u + 4.6))
    return build(add, cut)


def camera_cable() -> cq.Solid:
    """Plug in the camera, a quarter bend, then the cable down behind the housing's back."""
    high, thick, long = P.DEPTH_CAM_USB_PLUG
    dia, r, _ = P.DEPTH_CAM_CABLE
    a, back = P.DEPTH_CAM_USB
    d = P.DEPTH_CAM_FRONT_D + P.DEPTH_CAM_BODY_D - back
    y, u = P.DEPTH_CAM_Y + a, camera_mid()
    x, z = deep(d), P.DISPLAY_TILT_OFFSET_Z + u
    path = cq.Workplane("YZ", origin=(x, 0, 0)).moveTo(y + long - 1.0, z).lineTo(y + long, z).radiusArc((y + long + r, z - r), r).lineTo(y + long + r, z - r - 60.0)
    cable = cq.Workplane("XZ", origin=(x, y + long - 1.0, z)).circle(dia / 2.0).sweep(path).val()
    return build([dbox(d - thick / 2, d + thick / 2, y + 0.3, y + long, u - high / 2, u + high / 2), cable])


def display_top_rail() -> cq.Solid:
    """Plate on the housing's top edge, the same for every camera."""
    d0, d1, t, half = P.RAIL_PLATE
    u = cam_u(0)
    z = P.DISPLAY_TILT_OFFSET_Z + u
    cut = []
    for y in P.HOUSING_RAIL_Y:
        x = deep(P.HOUSING_RAIL_D)
        cut += [cyl(P.M3_CLEAR_D, z - 1, z + t + 1, x, y), cyl(P.M3_HEAD_D, z + t - P.RAIL_HEAD, z + t + 1, x, y)]
    ys, ds = P.RAIL_INSERT
    cut += [cyl(P.M3_INSERT_D, z + t - P.M3_INSERT_DEPTH, z + t + 1, deep(d), y) for y in ys for d in ds]
    return build([dbox(d0, d1, -half, half, u, u + t)], cut)


def display_camera_adapter() -> cq.Solid:
    """For the Gemini 2: a plate on the rail, and two narrow posts that take
    the camera by its rear face and leave its cooling fins open."""
    d0, d1, low, _ = P.RAIL_PLATE
    half, t = P.DEPTH_CAM_PLATE
    u = cam_u(low)
    z = P.DISPLAY_TILT_OFFSET_Z + u
    w, gap, thick, above = P.DEPTH_CAM_POST
    p0 = P.DEPTH_CAM_FRONT_D + P.DEPTH_CAM_BODY_D + gap
    mid = camera_mid()
    add, cut = [dbox(d0, d1, -half, half, u, u + t)], []
    for s in (-1, 1):
        y = P.DEPTH_CAM_Y + s * P.DEPTH_CAM_HOLES / 2.0
        add += [dbox(d1 - 1, p0 + thick, y - w / 2, y + w / 2, u, u + t), dbox(p0, p0 + thick, y - w / 2, y + w / 2, u, mid + above)]
        cut.append(dcyl(P.M3_CLEAR_D, p0 - 1, p0 + thick + 1, y, mid))
    ys, ds = P.RAIL_INSERT
    for y in ys:
        for d in ds:
            cut += [cyl(P.M3_CLEAR_D, z - 1, z + t + 1, deep(d), y), csk(P.M3_CSK_D, P.M3_CLEAR_D, V(deep(d), y, z + t), V(0, 0, -1))]
    return build(add, cut)
