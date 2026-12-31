"""Where things sit: from one frame to another, and the hole patterns of the boards.

`from_pod()` moves the pod frame (pod's centre, z from its underside) to the pan
frame, `to_world()` moves that one to the robot.
"""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
from common.shapes import V, about_z, box


def to_world(shape: cq.Shape) -> cq.Shape:
    return shape.translate(V(P.DISPLAY_MAST_X, 0, P.POD_BASE_TOP_Z))


def from_pod(shape: cq.Shape) -> cq.Shape:
    return shape.translate(V(P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X, 0, -P.POD_BASE_H))


def horn_holes() -> list[tuple[float, float]]:
    r = P.SERVO_HORN_BC / 2.0
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
            for a in (45, 135, 225, 315)]


def tilt_place(shape: cq.Shape) -> cq.Shape:
    """Servo frame -> mast: shaft along +Y, body pointing back."""
    plane = cq.Plane(origin=(P.DISPLAY_TILT_OFFSET_X, P.MAST_TILT_Y0, P.DISPLAY_TILT_OFFSET_Z),
                     xDir=(-1, 0, 0), normal=(0, 1, 0))
    return shape.moved(cq.Location(plane))


# --------------------------------------------------------------------------
# bought parts inside the pod, with the features that matter for fit
# --------------------------------------------------------------------------
def rect_holes(centre: tuple[float, float], pitch: tuple[float, float]) -> list[tuple[float, float]]:
    return [(centre[0] + sx * pitch[0] / 2.0, centre[1] + sy * pitch[1] / 2.0) for sx in (-1, 1) for sy in (-1, 1)]


def pi_holes() -> list[tuple[float, float]]:
    """The Pi is turned round: its hole pattern sits at the front (SD card) end."""
    x1 = P.POD_PI5_LOCAL[0] + P.POD_PI5_SIZE[0] / 2.0
    return rect_holes((x1 - 3.5 - P.POD_PI5_HOLES[0] / 2.0, P.POD_PI5_LOCAL[1]), P.POD_PI5_HOLES)


def ups_holes() -> list[tuple[float, float]]:
    return rect_holes(P.POD_UPS_LOCAL, P.POD_UPS_HOLES)


def adapter_holes() -> list[tuple[float, float]]:
    return rect_holes(P.SERVO_ADAPTER_LOCAL, P.SERVO_ADAPTER_HOLES)


def speaker_holes() -> list[tuple[float, float]]:
    """(y, z) on the front wall."""
    return rect_holes((P.POD_SPEAKER_LOCAL[1], P.SPEAKER_Z + P.SPEAKER_W / 2.0), P.SPEAKER_HOLES)


def voice_holes() -> list[tuple[float, float]]:
    return rect_holes(P.VOICE_BOARD_LOCAL, P.VOICE_BOARD_HOLES)


def ring_at(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Points of the round microphone board, seen from above -> pod frame."""
    a = math.radians(P.MIC_ARRAY_TURN)
    return [(P.MIC_ARRAY_LOCAL[0] + x * math.cos(a) - y * math.sin(a), P.MIC_ARRAY_LOCAL[1] + x * math.sin(a) + y * math.cos(a)) for x, y in points]


def head_at(r: float, deg: float) -> tuple[float, float]:
    """A point of the microphone head: distance and angle from its middle -> pod frame."""
    x, y = P.MIC_ARRAY_LOCAL
    return x + r * math.cos(math.radians(deg)), y + r * math.sin(math.radians(deg))


def head_guides() -> list[tuple[float, float]]:
    x, y = P.MIC_ARRAY_LOCAL
    return [(x + dx, y + dy) for dx, dy in P.HEAD_GUIDE]


def head_screws() -> list[tuple[float, float]]:
    angles, r, _ = P.HEAD_SCREW
    return [head_at(r, a) for a in angles]


def head_slot(long: float, wide: float, z0: float, z1: float) -> cq.Shape:
    """Block round the ribbon's way through the head's nose and the lid."""
    x, y = P.MIC_ARRAY_LOCAL
    r = P.HEAD_SLOT[0]
    return about_z(box(r - wide / 2, r + wide / 2, -long / 2, long / 2, z0, z1), P.MIC_ARRAY_TURN).translate(V(x, y, 0))


def mast_place(shape: cq.Shape, back: bool = False) -> cq.Shape:
    """Mast frame (r = away from the pan axis, t = across, z) -> pod frame."""
    x, y = P.WIFI_MAST_XY
    deg = math.degrees(math.atan2(y, x - (P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X)))
    if back:
        return about_z(shape.translate(V(-x, -y, 0)), -deg)
    return about_z(shape, deg).translate(V(x, y, 0))


def mast_straight(shape: cq.Shape) -> cq.Shape:
    """A finished mast part back into the mast frame, for printing."""
    return mast_place(shape.translate(V(P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X, 0, P.POD_BASE_H)), back=True)
