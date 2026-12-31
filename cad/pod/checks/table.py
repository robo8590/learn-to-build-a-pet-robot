"""The pod by itself on a table: weight and tipping."""

from __future__ import annotations

import math

import numpy as np

import pod.params as P
import pod.parts as R
from common.checks import result


def check_table() -> None:
    """The pod with its display, alone on a table: how far from tipping, at any pan."""
    print("Pod and display on a table (estimated masses, no foot)")
    fixed, turning = ("Pi", "Wi-Fi mast", "pod", "pod UPS", "voice board and hub", "microphone head"), ("camera and rail", "display", "display mast")
    mass = {n: (m, np.array([x - P.POD_BASE_CENTRE_X, y, z - P.POD_BASE_BOTTOM_Z])) for n, m, x, y, z in P.POD_MASS_EST}
    prints = {"pod": ("pod_base_shell", "pod_base_lid", "pod_middle_plate", "pod_inner_cover", "pod_cover_door", "pod_lid_collar", "pod_charge_cap", "pod_hub_holder",
                      "pod_cable_tray"), "display mast": ("pan_tower", "pan_tray", "pan_hub", "pan_spacer", "pan_coupler", "display_mast"), "Wi-Fi mast": ("wifi_mast_bracket", "wifi_mast_post")}
    for name, ids in prints.items():
        solid = sum(R.PRINTED[n]().Volume() for n in ids) * 1.27e-3
        result(0.0 <= mass[name][0] - solid <= 190.0, f"estimated mass of the {name}, {mass[name][0]:.0f} g, against its prints as solid PETG, {solid:.0f} g: {mass[name][0] - solid:.0f} for what is bought")
    axis = np.array([P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X, 0.0, 0.0])
    edges = ((np.array([1.0, 0, 0]), P.POD_BASE_L / 2.0, "front"), (np.array([-1.0, 0, 0]), P.POD_BASE_L / 2.0, "rear"),
             (np.array([0, 1.0, 0]), P.POD_BASE_W / 2.0, "left"), (np.array([0, -1.0, 0]), P.POD_BASE_W / 2.0, "right"))
    push_z = P.POD_BASE_H + P.DISPLAY_TOP_Z - P.POD_BASE_TOP_Z
    grams = sum(mass[n][0] for n in fixed + turning)
    worst = []
    for a in np.arange(-P.PAN_STOP_DEG, P.PAN_STOP_DEG + 1, 4.0):
        co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        turn = np.array([[co, -si, 0], [si, co, 0], [0, 0, 1.0]])
        items = [mass[n] for n in fixed] + [(mass[n][0], axis + turn @ (mass[n][1] - axis)) for n in turning]
        cg = sum(m * r for m, r in items) / grams
        for d, edge, name in edges:
            arms = [m * (edge - r @ d) for m, r in items]
            tip = -sum(v for v in arms if v < 0)
            worst.append((sum(v for v in arms if v > 0) / tip if tip > 0 else 99.0, edge - cg @ d, cg[2], a, name))
    ratio = min(worst)
    near = min(worst, key=lambda w: w[1])
    push = grams * 9.81e-3 * near[1] / push_z
    result(ratio[0] >= P.TIP_MARGIN, f"about {grams:.0f} g; holds at least {ratio[0]:.1f} times the tipping moment, any pan (worst: over the {ratio[4]} edge, pan {ratio[3]:.0f})")
    print(f"  note  centre of mass at least {near[1]:.0f} inside the {near[4]} edge, {near[2]:.0f} high: tips when tilted {math.degrees(math.atan2(near[1], near[2])):.0f} degrees, "
          f"or with a push of {push:.1f} N at the top of the display")
