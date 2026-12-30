"""Draws docs/cable_test_sheets.pdf from params.py: three A4 sheets, 1:1:
two for the cardboard box in docs/CABLE_TEST.md, one for the voice test. Needs matplotlib (it is in .venv-cad).

    python cad/cable_sheets.py [output.pdf]
"""

from __future__ import annotations

import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Rectangle

import params as P

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "cable_test_sheets.pdf")
A4 = (210.0, 297.0)
CX, CY = 105.0, 170.0                      # pod centre on the paper; front is up, the pod's left side is on the left
FLOOR = P.POD_SHELL_T                      # heights on the sheets count from the floor's top side
GREY, BLUE, ORANGE, GREEN, RED = "#5a5a5a", "#1f77b4", "#e07000", "#2ca02c", "#d62728"


def at(x: float, y: float) -> tuple[float, float]:
    return CX - y, CY + x


def page(title: str):
    fig = plt.figure(figsize=(A4[0] / 25.4, A4[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A4[0])
    ax.set_ylim(0, A4[1])
    ax.axis("off")
    ax.text(105, 288, title, ha="center", fontsize=13, weight="bold")
    ax.text(105, 282, 'Print at 100 % ("actual size"). The bar at the bottom must measure 100 mm.', ha="center", fontsize=8.5)
    ax.plot([55, 155], [14, 14], "k", lw=1.5)
    for x in (55, 155):
        ax.plot([x, x], [11, 17], "k", lw=1.5)
    ax.text(105, 16, "100 mm", ha="center", fontsize=8.5)
    ax.text(CX, CY + P.POD_BASE_L / 2 + 4, "FRONT", ha="center", fontsize=9)
    ax.text(CX, CY - P.POD_BASE_L / 2 - 8, "REAR", ha="center", fontsize=9)
    return fig, ax


def block(ax, box, text="", colour=GREY, dash=False, dy=0.0, size=6.5, turn=0) -> None:
    x0, x1, y0, y1 = box[:4]
    px, py = at(x0, y1)
    ax.add_patch(Rectangle((px, py), y1 - y0, x1 - x0, fill=not dash, fc="#ededed", ec=colour, lw=1.0, ls="--" if dash else "-"))
    ax.text(px + (y1 - y0) / 2, py + (x1 - x0) / 2 + dy, text, ha="center", va="center", fontsize=size, color=colour, rotation=turn)


def lines(ax, rows, lower: float = 0.0) -> None:
    for i, row in enumerate(rows):
        ax.text(13, CY - P.POD_BASE_L / 2 - 15 - lower - 4.2 * i, row, fontsize=7.6)


def outline(ax) -> None:
    ax.add_patch(Rectangle(at(-P.POD_BASE_L / 2, P.POD_BASE_W / 2), P.POD_BASE_W, P.POD_BASE_L, fill=False, lw=1.4))


def slot() -> tuple[float, float, float, float]:
    x = P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X + P.DOCK_CABLE_SLOT_DX
    w, d = P.DOCK_CABLE_SLOT
    return x - w / 2, x + w / 2, -d / 2, d / 2


def shell(ax) -> None:
    outline(ax)
    t = P.POD_SHELL_T
    ax.add_patch(Rectangle(at(-P.POD_BASE_L / 2 + t, P.POD_BASE_W / 2 - t), P.POD_BASE_W - 2 * t, P.POD_BASE_L - 2 * t, fill=False, lw=0.8))
    for x, y, _ in P.POD_POSTS:
        ax.add_patch(Circle(at(x, y), P.POD_POST_D / 2, fc="#cccccc", ec="k", lw=0.8))


def main() -> int:
    global CX, CY
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    b, k = P.pod_internal_boxes(), P.pod_keepouts()
    high = lambda z: f"{z - FLOOR:g}"
    with PdfPages(out, metadata={"CreationDate": None}) as pdf:
        fig, ax = page("Cable test, sheet 1: floor of the box, seen from above")
        shell(ax)
        block(ax, b["pod_ups"], "UPS, without cells", dy=-32)
        block(ax, b["pi5_board"], "Raspberry Pi + M.2 board\n(real part)", dy=-6)
        block(ax, b["servo_bus_adapter"], "servo\nadapter", dy=-7)
        block(ax, b["speaker_driver"], "speaker")
        block(ax, b["pod_buck"], "5 V\nconverter", size=5.5)
        fx0, fx1, fy0, fy1, _, _ = P.POD_FUSE_ROOM
        block(ax, (fx0, fx1, fy0, fy1), "2 A fuse", size=5.5)
        block(ax, P.POD_TRAY, "", BLUE, True)
        ax.text(*at(P.POD_TRAY[1] - 5, (P.POD_TRAY[2] + P.POD_TRAY[3]) / 2), "A  cable tray", color=BLUE, fontsize=6.5, ha="center")
        block(ax, b["voice_board"], "B  voice board", BLUE, True, dy=10)
        block(ax, b["pod_usb_hub"], "C  USB hub", BLUE, True, dy=-6)
        rx, ry, plate, drum, _ = P.POD_REEL
        for d in (plate, drum):
            ax.add_patch(Circle(at(rx, ry), d / 2, fill=False, ec=ORANGE, lw=1.0, ls="--"))
        ax.text(*at(rx, ry), "D  drum", color=ORANGE, fontsize=6.5, ha="center", va="center")
        for y in P.MID_LANE_Y:
            ax.plot(*zip(at(P.MID_LANES[0], y), at(P.MID_LANES[1], y)), color=GREEN, lw=1.0)
        block(ax, slot(), "lid slot", GREEN, True)
        wx, ww, wz = P.POD_WIFI_SLOT
        ax.plot([at(0, -P.POD_BASE_W / 2)[0]] * 2, [CY + wx - ww / 2, CY + wx + ww / 2], color=RED, lw=3.5)
        lines(ax, [
            f"Heights count from the floor's top side. Walls: {high(P.POD_BASE_H - P.POD_LID_T)} high. Raise the Pi and the UPS by {high(P.POD_PI5_Z)}.",
            "Grey: on the floor. Use the real part or a card box of that size. Dashed: above the floor, on card feet:",
            f"A  cable tray: card channel for the spare HDMI cable, from {high(P.POD_TRAY[4])} to {high(P.POD_TRAY[5])}",
            f"B  voice board: card box, from {high(b['voice_board'][4])} to {high(b['voice_board'][5])}",
            f"C  USB hub: card box, from {high(b['pod_usb_hub'][4])} to {high(b['pod_usb_hub'][5])}. Sockets to the rear and the right; its own cable and power plug to the left",
            f"D  drum of {P.POD_REEL[3]:g} on a card shelf at {high(sum(P.MID_PLATE))}: one turn of the USB 3 cable, and the hub's own cable",
            "Green: opening in the lid straight above, and the four cables side by side on the shelf of D: USB 3, HDMI, tilt servo, display power",
            f"Red: slot in the right wall for the Wi-Fi cable, {P.POD_WIFI_SLOT[1]:g} wide, the top {P.POD_BASE_H - P.POD_LID_T - P.POD_WIFI_SLOT[2]:g} of the wall.",
        ])
        pdf.savefig(fig)
        plt.close(fig)

        fig, ax = page("Cable test, sheet 2: lid, seen from above")
        outline(ax)
        w, deep = P.POD_RIB
        for x0, y0, x1, y1 in P.POD_LID_RIBS:
            (px, py), (qx, qy) = at(x0, y0), at(x1, y1)
            ax.plot([px, qx], [py, qy], color="#d8d8d8", lw=w * 72 / 25.4, solid_capstyle="butt", zorder=0)
            ax.plot([px, qx], [py, qy], "k--", lw=0.6)
        sx0, sx1, sy0, sy1 = slot()
        px, py = at(sx0, sy1)
        ax.add_patch(Rectangle((px, py), sy1 - sy0, sx1 - sx0, fc="w", ec=GREEN, lw=1.6))
        ax.text(px + (sy1 - sy0) / 2, py + (sx1 - sx0) / 2, f"cut out\n{P.DOCK_CABLE_SLOT[0]:g} x {P.DOCK_CABLE_SLOT[1]:g}", color=GREEN, fontsize=7, ha="center", va="center")
        pan = P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X
        for dx, dy in P.DOCK_BOLT_POS:
            ax.add_patch(Circle(at(pan + dx, dy), P.M3_CLEAR_D / 2, fill=False, ec=RED, lw=1.2))
        cx, cy = at(pan, 0)
        ax.plot([cx - 3, cx + 3], [cy, cy], RED)
        ax.plot([cx, cx], [cy - 3, cy + 3], RED)
        r, long, wide = P.HEAD_SLOT
        c = math.cos(math.radians(P.MIC_ARRAY_TURN)), math.sin(math.radians(P.MIC_ARRAY_TURN))
        mx, my = P.MIC_ARRAY_LOCAL
        ends = [at(mx + r * c[0] - s * long / 2 * c[1], my + r * c[1] + s * long / 2 * c[0]) for s in (-1, 1)]
        ax.plot(*zip(*ends), color=BLUE, lw=wide * 72 / 25.4, solid_capstyle="butt")
        ax.text(ends[0][0] + 5, ends[0][1] - 5, "slot for the microphone ribbon", color=BLUE, fontsize=6.5)
        lines(ax, [
            f"Dashed: ribs on the underside, {w:g} wide and {deep:g} deep. Glue card strips there.",
            f"Blue: slot for the flat microphone ribbon, {P.HEAD_SLOT[1]:g} x {P.HEAD_SLOT[2]:g}.",
            "Green: cut this opening right through, and round its edges.",
            f"Red: four {P.M3_CLEAR_D:g} mm holes for the tower (test 3 only). The cross is the pan axis.",
            "For test 3 make this lid from 6 mm plywood, not card.",
        ])
        pdf.savefig(fig)
        plt.close(fig)
        CX, CY = 128.0, 190.0                  # the ring reaches out of the pod's corner
        fig, ax = page("Voice test: where the microphone ring sits, seen from above")
        outline(ax)
        mx, my = P.MIC_ARRAY_LOCAL
        a = math.radians(P.MIC_ARRAY_TURN)
        put = lambda u, v: at(mx + u * math.cos(a) - v * math.sin(a), my + u * math.sin(a) + v * math.cos(a))
        for d in P.MIC_ARRAY[:2]:
            ax.add_patch(Circle(at(mx, my), d / 2, fill=False, ec=BLUE, lw=1.4))
        for u, v in P.MIC_ARRAY_SOUND:
            ax.add_patch(Circle(put(u, v), 1.0, fc=RED, ec=RED))
        for u, v in P.MIC_ARRAY_SCREWS:
            ax.add_patch(Circle(put(u, v), 1.65, fill=False, ec="k", lw=0.8))
        u, v = P.MIC_ARRAY_SOCKET
        long, across = P.MIC_ARRAY_SOCKET_SIZE
        px = [put(u + s * long / 2, v + t * across / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
        ax.plot(*zip(*px), color=GREEN, lw=1.2)
        pan = P.DISPLAY_MAST_X - P.POD_BASE_CENTRE_X
        ax.add_patch(Circle(at(pan, 0), P.PAN_TOWER_D / 2, fill=False, ec=GREY, lw=1.0, ls="--"))
        ax.text(*at(pan, 0), f"tower\n{P.PAN_TOWER_D:g} wide", color=GREY, fontsize=7, ha="center", va="center")
        lines(ax, [
            "Lay the ring on the blue circles, with its ribbon socket on the green mark (toward the tower).",
            f"Raise its upper side to {P.HEAD_BOARD_Z:g} above the table: {P.POD_BASE_H:g} for the pod and {P.HEAD_BOARD_Z - P.POD_BASE_H:g} above its lid.",
            "Red: the four sound holes. Black: the three holes of the board. If they don't lie on the real ones, tell us.",
            "Put a card box of the pod's size (the outline, 70 high) under it, and something as big as the tower and the display in their place.",
            "Ring sizes and hole places come from the maker's files and photos: VERIFY.",
        ], 20.0)
        pdf.savefig(fig)
        plt.close(fig)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
