"""The microphone head on the lid."""

from __future__ import annotations

import math

import cadquery as cq
import numpy as np

import pod.params as P
import pod.parts as R
from common.checks import TOUCH, V, compound, result
from pod.checks.groups import MIC_HEAD


def check_head(local: dict[str, cq.Shape]) -> None:
    """The microphone head: holes open, quiet places, soft mounting, ribbon."""
    top, off = P.POD_BASE_H, P.POD_BASE_CENTRE_X - P.DISPLAY_MAST_X
    head, floor, ring, lid = (local[n] for n in ("mic_head_top", "mic_head_floor", "mic_array", "pod_base_lid"))
    holes = R.ring_at(P.MIC_ARRAY_SOUND)
    _, _, inside, up = R.head_heights()
    blocked = [h for h in holes if head.intersect(R.from_pod(R.cyl(1.0, inside - 5, up + 1, *h))).Volume() > TOUCH]
    result(not blocked, "4 sound holes are open: " + ", ".join(f"({x:.1f}, {y:.1f})" for x, y in holes) + " in the pod's frame")
    at = [cq.Vertex.makeVertex(x + off, y, up - top) for x, y in holes]
    far = {n: min(v.distance(local[n]) for v in at) for n in ("speaker_driver", "nvme_ssd", "wifi_adapter", "sts3215_servo_8_display_pan", "sts3215_servo_7_display_tilt")}
    print("  note  nearest sound hole to: " + ", ".join(f"{n} {d:.0f}" for n, d in far.items()))
    result(far["speaker_driver"] >= 80.0 and far["sts3215_servo_8_display_pan"] >= 50.0, "the holes are at least 80 from the speaker and 50 from the pan servo")
    gap = min(head.distance(lid), floor.distance(lid))
    result(gap >= 2.0, f"the head's plastic to the lid: {gap:.1f}, only tape, rubber and foam between them")
    gap = min(ring.distance(head), ring.distance(floor))
    result(0.1 <= gap, f"the round board in the head: {gap:.2f} to the plastic, held between foam rings and soft pads")
    x, y = P.HEAD_CORD[:2]
    pins = [R.from_pod(R.cyl(3.0, top - 7.0, top + 5.0, *q)) for q in R.head_guides()]
    result(min(p.distance(s) for p in pins for s in (floor, ring, head)) >= 0.9, f"the two guide screws do not touch the head: {min(p.distance(s) for p in pins for s in (floor, ring, head)):.1f}")
    tape = R.from_pod(R.box(*P.HEAD_TAPE, top + 0.05, top + P.HEAD_GAP - 0.05))
    result(tape.intersect(compound(pins)).Volume() < TOUCH and abs(R.from_pod(R.box(*P.HEAD_TAPE, top - 1.0, top)).intersect(lid).Volume() - (P.HEAD_TAPE[1] - P.HEAD_TAPE[0]) * (P.HEAD_TAPE[3] - P.HEAD_TAPE[2])) < 1.0,
           "the square of hook-and-loop tape lies on flat lid, clear of screws, slot and cord")
    knots = R.from_pod(R.cyl(4.0, top - P.POD_LID_T - 3.0, top - P.POD_LID_T - 0.1, x, y)), R.from_pod(R.cyl(4.0, top + P.HEAD_GAP + P.HEAD_FLOOR_T + 0.1, top + P.HEAD_GAP + P.HEAD_FLOOR_T + 3.0, x, y))
    got = [n for k in knots for n, s in local.items() if s.intersect(k).Volume() > TOUCH]
    result(not got, "room for both knots of the head's cord" + (" -- " + ", ".join(got) if got else ""))
    others = [s for n, s in local.items() if n not in MIC_HEAD | {"pod_base_lid"}]
    near = compound([head, floor]).distance(compound(others))
    result(near >= 3.0, f"the head to everything else on the pod: {near:.1f}")
    whole = compound([head, floor, ring])
    hit = max(whole.translate(V(0, 0, h)).intersect(compound([lid] + others)).Volume() for h in (0.5, 3.0, 8.0, 15.0, 30.0))
    result(hit <= TOUCH, "the head lifts straight off its two guide screws, display straight ahead")
    # Ribbon: flat on the inner cover, one fold, down through the cover's slot, back into the board.
    line, folds = R.ribbon_line()
    long = sum(float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(line, line[1:])) + 8.0
    result(long + 10.0 <= P.MIC_RIBBON, f"ribbon to the voice board: {long:.0f} used with its plugs, {folds} flat fold; {P.MIC_RIBBON:g} long")
    slot = np.array(line[-4])
    top_z = P.POD_BASE_H - P.POD_LID_T
    hinge, lift = np.array([-P.POD_BASE_L / 2.0, 0.0, top_z]), 12.0
    out = np.array([*R.head_at(P.HEAD_SLOT[0], P.MIC_ARRAY_TURN), top_z]) - hinge
    need = 0.0
    for a in range(0, 91, 10):
        co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = hinge + (0, 0, lift) + np.array([co * out[0] - si * out[2], out[1], si * out[0] + co * out[2]])
        need = max(need, float(np.linalg.norm(p - slot)))
    free = P.MIC_RIBBON - long + sum(float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(line[1:-3], line[2:-3]))
    result(P.HEAD_CORD[3] + 10.0 <= P.MIC_RIBBON - long, f"the head's cord, {P.HEAD_CORD[3]:g}, is shorter than the ribbon's spare, {P.MIC_RIBBON - long:.0f}")
    vents = [math.dist((*h, up), (P.POD_VENTS[2][1] - P.POD_WALL_SLOT[0] / 2.0, P.POD_BASE_W / 2.0, P.POD_VENTS[2][4])) for h in holes]
    result(min(vents) >= 70.0, f"nearest air slot of the left wall to a sound hole: {min(vents):.0f}")
    result(need <= free, f"opening the lid with the ribbon still plugged in: {need:.0f} straight from the inner cover to the lid's slot, {free:.0f} there")
