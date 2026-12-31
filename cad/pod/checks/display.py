"""The display module on its own."""

from __future__ import annotations

import pod.params as P
import pod.parts as R
from common.checks import TOUCH, V, result


# --------------------------------------------------------------------------
def check_display() -> None:
    """The display module on its own: assembly, plugs, HDMI length, weight."""
    print("Display housing: assembly, room for plugs, HDMI length, weight")
    front, back, cover = (R.PRINTED[n]() for n in ("display_housing", "display_housing_back", "display_cable_cover"))
    lcd = R.display_lcd()
    hit = max(lcd.translate(V(-d, 0, 0)).intersect(front).Volume() for d in (0, 1, 2, 3, 4, 6, 8, 11, 14, 17, 20, 25))
    result(hit <= TOUCH, "the display goes straight in from behind")
    gap = back.distance(lcd)
    result(gap >= 1.0, f"back against the display's parts: smallest gap {gap:.1f}")

    slack = (P.DISPLAY_HOLE_D - 2.5) / 2.0          # M2.5 screws in the ears
    for size, most, way in zip(P.DISPLAY_GLASS, P.DISPLAY_GLASS_MAX, ("wide", "high")):
        room = (size - most) / 2.0 + P.HOUSING_GLASS_GAP
        result(room + slack - P.DISPLAY_GLASS_OFF >= P.HOUSING_GLASS_SPARE,
               f"glass up to {most:g} {way}: {room:.1f} free per side, {room + slack - P.DISPLAY_GLASS_OFF:.2f} if it sits "
               f"{P.DISPLAY_GLASS_OFF:g} off centre and the ear screws take up {slack:.2f}")

    def hits(name: str, box: tuple, things: dict) -> None:
        room = R.dbox(*box)
        bad = [n for n, s in things.items() if room.intersect(s).Volume() > TOUCH]
        result(not bad, f"room for {name}" + (" -- hits " + ", ".join(bad) if bad else ""))

    closed = {"housing": front, "back": back, "cable cover": cover}
    mid_u = sum(P.DISPLAY_HDMI[2:4]) / 2.0
    mid_d = sum(P.DISPLAY_HDMI[4:6]) / 2.0
    w, t, reach = P.PLUG_HDMI
    y = P.DISPLAY_HDMI[1]
    hits(f"the HDMI plug, {w:g} x {t:g}, {reach:g} beyond its socket",
         (mid_d - t / 2, mid_d + t / 2, y, y + reach, mid_u - w / 2, mid_u + w / 2), closed)
    hits("the same plug on its way in, cable cover off",
         (mid_d - t / 2, mid_d + t / 2, y, y + 60, mid_u - w / 2, mid_u + w / 2), {"housing": front, "back": back})
    hits("the HDMI cable, up to 6.5 thick, leaving to the rear",
         (mid_d, P.BAY_D[1] - P.BAY_WALL, P.DISPLAY_HOUSING_W / 2.0 + 1.0, y + reach, mid_u - 3.3, mid_u + 3.3), closed)
    gap = P.BAY_D[1] - P.BAY_WALL - P.DISPLAY_HOUSING_DEPTH
    result(gap >= 6.5, f"cables leave the bay toward the middle through a {gap:g} gap behind the back")
    mid_hdmi, hdmi_reach = mid_d, reach
    w, t, reach = P.PLUG_USB
    mid_d = sum(P.DISPLAY_USB_SIZE[1:]) / 2.0
    for (u, _, y), name in zip(P.DISPLAY_USB, ("power", "touch")):
        hits(f"the {name} plug, {reach:g} beyond its socket",
             (mid_d - t / 2, mid_d + t / 2, y, y + reach, u - w / 2, u + w / 2), closed)
        hits(f"the {name} lead leaving to the rear",
             (mid_d, P.BAY_D[1] - P.BAY_WALL, P.DISPLAY_HOUSING_W / 2.0 + 1.0, y + reach, u - 3.0, u + 3.0), closed)
    # The HDMI cable's length, along the middle of the bundle.
    pieces = {
        "in the pod": P.hdmi_pod_length(),
        "up to the tower clamp": P.PAN_CLAMP_STRAP_Z[1],
        "pan loop": P.CABLE_PAN_LOOP,
        "mast clamp": P.MAST_CLAMP_STRAP[0],
        "tilt loop": P.CABLE_TILT_LOOP,
        # straight behind the display into the cable cover, up, and round into the plug
        "behind the display to the plug": 2.0 * (P.DISPLAY_HDMI[1] + hdmi_reach) - P.DISPLAY_HOUSING_W / 2.0 - P.SLEEVE_FREE_Y + abs(mid_u - P.BAY_SLEEVE[1]) + P.BAY_SLEEVE[0] - mid_hdmi,
    }
    total = sum(pieces.values())
    spare = P.HDMI_CABLE_LENGTH - total
    result(spare >= P.POD_LID_SLACK, f"HDMI cable: route about {total:.0f}, so {P.HDMI_CABLE_LENGTH:g} leaves {spare:.0f} spare, of which "
           f"{P.POD_LID_SLACK:g} are for opening the lid: " + ", ".join(f"{k} {v:.0f}" for k, v in pieces.items()))
    x0, x1, y0, y1, z0, z1 = P.POD_TRAY
    r = (y1 - y0) / 2.0 - P.POD_TRAY_WALL[0] - P.HDMI_CABLE_D / 2.0
    layers = int((z1 - z0 - P.POD_TRAY_WALL[1]) / P.HDMI_CABLE_D)
    turn = P.hdmi_spare_turn()
    need = (spare + 200.0) / turn                       # a 1000 cable
    result(r >= P.HDMI_CABLE_BEND and need <= layers - 1,
           f"its spare fits in the cable tray: turns of {turn:.0f} with bends of {r:.0f}; an 800 cable needs {spare / turn:.1f}, "
           f"a 1000 one {need:.1f}, one on the other, {layers} fit")

    # Weight, solid PETG at 1.27: the values in pod/params/movement.py must not be lower.
    grams = [(R.PRINTED[n](), 1.27 / 1000.0) for n in (
        "display_housing", "display_housing_back", "display_cable_cover", "vesa_bracket", "display_top_rail",
        "display_camera_adapter")]
    loads = [(s.Volume() * k, s.Center()) for s, k in grams]
    printed = sum(m for m, _ in loads)
    loads += [(P.DISPLAY_LOAD_MASS_G, V(R.deep(P.DISPLAY_T / 2.0), 0, P.DISPLAY_TILT_OFFSET_Z)),
              (P.DEPTH_CAM_MASS_G, R.depth_camera().Center())]
    total = sum(m for m, _ in loads) + P.DISPLAY_TILTING_EXTRA_G
    dx = sum(m * c.x for m, c in loads) / (total - P.DISPLAY_TILTING_EXTRA_G) - P.DISPLAY_TILT_OFFSET_X
    dz = sum(m * c.z for m, c in loads) / (total - P.DISPLAY_TILTING_EXTRA_G) - P.DISPLAY_TILT_OFFSET_Z
    result(printed <= P.DISPLAY_TILTING_PRINT_MASS_G + 1 and dx <= P.DISPLAY_TILTING_CG_DX + 0.5 and dz <= P.DISPLAY_TILTING_CG_DZ + 0.5,
           f"tilting weight: printed {printed:.0f} g, all {total:.0f} g, {dx:.1f} ahead and {dz:.1f} above the tilt axis; "
           f"pod/params uses {P.DISPLAY_TILTING_PRINT_MASS_G:g}, {P.DISPLAY_TILTING_MASS_G:g}, {P.DISPLAY_TILTING_CG_DX:g}, {P.DISPLAY_TILTING_CG_DZ:g}")
    worst = P.display_tilt_torque_worst_kgcm()
    result(worst <= P.STS3215_RATED_KGCM / 2.0, f"tilt load {worst:.2f} kg.cm, {100 * worst / P.STS3215_RATED_KGCM:.0f}% of the servo's rated torque")
