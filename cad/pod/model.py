"""The pod as an assembly: every solid with its name and colour, for looks and for the checks.

`parts()` places it as on the robot; `alone()` moves it to the pod's own frame: x and y
from the pod's centre, z from its underside. Files in cad/out/pod use the second one.
"""

from __future__ import annotations

import cadquery as cq

import pod.params as P
import pod.parts as R


# Stand-in blocks so the assembly reads correctly.

# Colours come from the parts list in pod/params/registry.py so the
# STEP tree, viewer and template legend always agree.
COL = {pid: p["color"] for pid, p in P.PART_BY_ID.items()}


def pod_base_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """The pod on the rover's upper plate: printed parts from
    pod/parts, and the bought parts in and on it."""
    e = explode
    # part id: direction it moves in the exploded view
    apart = {
        "pod_base_shell": (0, 0, 0), "pod_base_lid": (0, 0, 0.62), "pod_charge_cap": (-0.35, 0.1, 0), "pod_lid_collar": (-0.25, 0, 0.75),
        "pod_ups": (0, 0.25, 0.10), "nvme_ssd": (0, -0.25, 0.20), "pi5_board": (0, -0.25, 0.10), "servo_bus_adapter": (0, 0, 0.12),
        "speaker_driver": (0.25, 0.15, 0.12), "pod_buck": (0.1, 0.25, 0.10), "pod_cable_tray": (0, 0, 0.22), "pod_middle_plate": (0, 0, 0.31),
        "voice_board": (0, 0.05, 0.40), "pod_hub_holder": (0.30, 0, 0.30), "pod_usb_hub": (0.30, 0, 0.40), "pod_inner_cover": (0, 0, 0.50), "pod_cover_door": (0, 0, 0.55),
        "mic_head_floor": (-0.25, 0.25, 0.70), "mic_array": (-0.25, 0.25, 0.77), "mic_head_top": (-0.25, 0.25, 0.85),
        "wifi_mast_bracket": (-0.15, -0.15, 0), "wifi_mast_post": (-0.25, -0.25, 0), "wifi_adapter": (-0.35, -0.35, 0),
    }
    solids = {name: R.PRINTED[name]() for name in apart if name in R.PRINTED}
    solids.update(R.pod_contents())
    return [(name, R.to_world(solids[name]).translate(cq.Vector(dx * e, dy * e, dz + up * e)), COL[name])
            for name, (dx, dy, up) in apart.items()] + [
        (f"pod_lever_connector_{i + 1}", R.to_world(s).translate(cq.Vector(0, 0.25 * e, dz + 0.10 * e)), COL["pod_lever_connector"])
        for i, s in enumerate(R.lever_connectors())] + [
        (f"pod_wire_joint_{i + 1}", R.to_world(s).translate(cq.Vector(0, 0.25 * e if i == 2 else -0.1 * e, dz + 0.10 * e)), COL["pod_wire_joint"])
        for i, s in enumerate(R.wire_joints())]


def display_mast_parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Display module on the pod-lid dock: pan tower with two bearings and the
    ID8 pan servo, hub, mast, ID7 tilt servo, VESA yoke, display, and
    the camera on its rail and adapter. The parts to print come from pod/parts."""
    e = explode

    # 1. Pan/tilt parts: (name, solid, explode offset x, explode offset z)
    low_bearing, top_bearing = R.pan_bearings()
    pins = R.dock_pins()
    low_bar, top_bar = R.cable_bars()
    joint = [
        ("dock_pin_1", pins[0], 0.0, 0.50, "dock_pin"),
        ("dock_pin_2", pins[1], 0.0, 0.50, "dock_pin"),
        ("pan_tray", R.pan_tray(), 0.0, 0.62, "pan_tray"),
        ("sts3215_servo_8_display_pan", R.pan_servo(), 0.0, 0.75, "sts3215_servo"),
        ("pan_tower", R.pan_tower(), 0.0, 1.35, "pan_tower"),
        ("cable_bar_1", low_bar, -0.40, 1.35, "cable_bar"),
        ("pan_coupler", R.pan_coupler(), 0.0, 1.75, "pan_coupler"),
        ("pan_bearing_1", low_bearing, 0.0, 1.85, "pan_bearing"),
        ("pan_spacer", R.pan_spacer(), 0.0, 1.95, "pan_spacer"),
        ("pan_bearing_2", top_bearing, 0.0, 2.05, "pan_bearing"),
        ("pan_hub", R.pan_hub(), 0.0, 2.20, "pan_hub"),
        ("display_mast", R.display_mast(), -0.10, 2.45, "display_mast"),
        ("cable_bar_2", top_bar, -0.50, 2.45, "cable_bar"),
        ("sts3215_servo_7_display_tilt", R.tilt_servo(), 0.40, 2.45, "sts3215_servo"),
        ("vesa_bracket", R.vesa_bracket(), 0.75, 2.45, "vesa_bracket"),
    ]

    # 2. Display: housing, back, clamp, cable cover and the bought LCD
    face = [
        ("display_housing_back", R.display_housing_back(), 1.00, "display_housing_back"),
        ("display_cable_cover", R.display_cable_cover(), 1.00, "display_cable_cover"),
        ("display_lcd", R.display_lcd(), 1.25, "display_lcd"),
        ("display_housing", R.display_housing(), 1.50, "display_housing"),
    ]
    screen = cq.Solid.makeBox(0.2, P.DISPLAY_ACTIVE_W, P.DISPLAY_ACTIVE_H, cq.Vector(
        P.DISPLAY_FRONT_X, -P.DISPLAY_ACTIVE_W / 2.0, P.DISPLAY_CENTRE_Z + P.DISPLAY_GLASS_U - P.DISPLAY_ACTIVE_H / 2.0))

    # 3. The camera on its rail and adapter.
    top = [
        ("display_top_rail", R.to_world(R.display_top_rail()), 1.25),
        ("display_camera_adapter", R.to_world(R.display_camera_adapter()), 1.40),
        ("depth_camera_display", R.to_world(R.depth_camera()), 1.55),
        ("depth_camera_cable", R.to_world(R.camera_cable()), 1.55),
    ]

    return [
        (name, R.to_world(solid).translate(cq.Vector(ex * e, 0, dz + ez * e)), COL[pid])
        for name, solid, ex, ez, pid in joint
    ] + [
        (name, R.to_world(solid).translate(cq.Vector(ex * e, 0.6 * e * (name == "display_cable_cover"), dz + 2.45 * e)), COL[pid])
        for name, solid, ex, pid in face
    ] + [
        ("display_lcd_screen", screen.translate(cq.Vector(1.25 * e, 0, dz + 2.45 * e)), (0.35, 0.55, 0.75)),
    ] + [
        (name, solid.translate(cq.Vector(ex * e, 0, dz + (2.70 + 0.2 * (name != "display_top_rail")) * e)), COL[name])
        for name, solid, ex in top
    ]


def parts(explode: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Every solid of the pod, where it is on the robot."""
    return pod_base_parts(explode) + display_mast_parts(explode)


def from_pan_axis(parts: dict[str, cq.Shape]) -> dict[str, cq.Shape]:
    """The same solids in the frame of pod/parts: pan axis, top of the lid."""
    return {n: s.translate(cq.Vector(-P.DISPLAY_MAST_X, 0, -P.POD_BASE_TOP_Z)) for n, s in parts.items()}


ALONE = (-P.POD_BASE_CENTRE_X, 0.0, -P.POD_BASE_BOTTOM_Z)          # from the robot's frame to the pod's own


def alone(explode: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    return [(name, solid.translate(cq.Vector(*ALONE)), colour) for name, solid, colour in parts(explode)]
