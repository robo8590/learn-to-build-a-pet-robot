"""Minimal DXF R12 writer for flat parts.

R12 (AC1009) is the most widely accepted DXF flavour for laser and waterjet
shops: it needs no splines, no LWPOLYLINE, and every CAM package on earth reads
it. What is cut is on layer CUT and limited to LINE, ARC and CIRCLE, which is
all a flat plate needs -- corner radii and slot caps are arcs. Remarks for
people are TEXT on layer NOTES, which is not cut.

Units are millimetres and are declared in the header ($INSUNITS = 4), so the
shop does not have to guess the scale.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class _Ent:
    kind: str
    layer: str
    data: dict


class Drawing:
    def __init__(self) -> None:
        self.ents: list[_Ent] = []

    # -- primitives --------------------------------------------------------
    def circle(self, cx: float, cy: float, r: float, layer: str = "CUT") -> None:
        self.ents.append(_Ent("CIRCLE", layer, {"cx": cx, "cy": cy, "r": r}))

    def line(self, x1: float, y1: float, x2: float, y2: float, layer: str = "CUT") -> None:
        self.ents.append(_Ent("LINE", layer, {"x1": x1, "y1": y1, "x2": x2, "y2": y2}))

    def arc(
        self, cx: float, cy: float, r: float, a0: float, a1: float, layer: str = "CUT"
    ) -> None:
        self.ents.append(_Ent("ARC", layer, {"cx": cx, "cy": cy, "r": r, "a0": a0, "a1": a1}))

    def text(self, x: float, y: float, high: float, words: str, layer: str = "NOTES") -> None:
        """A remark for people. NOTES is not cut."""
        self.ents.append(_Ent("TEXT", layer, {"x": x, "y": y, "h": high, "s": words}))

    # -- shapes ------------------------------------------------------------
    def rounded_rect(
        self, x: float, y: float, w: float, h: float, r: float, layer: str = "CUT"
    ) -> None:
        """Outline with corner radius r, lower-left corner at (x, y)."""
        t = min(r, w / 2.0, h / 2.0)
        x2, y2 = x + w, y + h
        if t <= 0:
            self.line(x, y, x2, y, layer)
            self.line(x2, y, x2, y2, layer)
            self.line(x2, y2, x, y2, layer)
            self.line(x, y2, x, y, layer)
            return
        self.line(x + t, y, x2 - t, y, layer)
        self.arc(x2 - t, y + t, t, 270.0, 360.0, layer)
        self.line(x2, y + t, x2, y2 - t, layer)
        self.arc(x2 - t, y2 - t, t, 0.0, 90.0, layer)
        self.line(x2 - t, y2, x + t, y2, layer)
        self.arc(x + t, y2 - t, t, 90.0, 180.0, layer)
        self.line(x, y2 - t, x, y + t, layer)
        self.arc(x + t, y + t, t, 180.0, 270.0, layer)

    def slot(
        self,
        cx: float,
        cy: float,
        length: float,
        width: float,
        angle_deg: float = 0.0,
        layer: str = "CUT",
    ) -> None:
        import math

        a = math.radians(angle_deg)
        ux, uy = math.cos(a), math.sin(a)
        vx, vy = -uy, ux
        r = width / 2.0
        half = max(length / 2.0 - r, 0.0)
        c1 = (cx - ux * half, cy - uy * half)
        c2 = (cx + ux * half, cy + uy * half)
        self.line(c2[0] + vx * r, c2[1] + vy * r, c1[0] + vx * r, c1[1] + vy * r, layer)
        self.line(c1[0] - vx * r, c1[1] - vy * r, c2[0] - vx * r, c2[1] - vy * r, layer)
        self.arc(c2[0], c2[1], r, angle_deg - 90.0, angle_deg + 90.0, layer)
        self.arc(c1[0], c1[1], r, angle_deg + 90.0, angle_deg + 270.0, layer)

    # -- output ------------------------------------------------------------
    @staticmethod
    def _g(code: int, value) -> list[str]:
        if isinstance(value, float):
            value = f"{value:.4f}".rstrip("0").rstrip(".")
            if value in ("-0", ""):
                value = "0"
        return [str(code), str(value)]

    def save(self, path: str) -> None:
        out: list[str] = []

        def sec(name: str) -> None:
            out.extend(["0", "SECTION", "2", name])

        def endsec() -> None:
            out.extend(["0", "ENDSEC"])

        sec("HEADER")
        out.extend(self._g(9, "$ACADVER"))
        out.extend(self._g(1, "AC1009"))
        out.extend(self._g(9, "$INSUNITS"))
        out.extend(self._g(70, 4))
        out.extend(self._g(9, "$MEASUREMENT"))
        out.extend(self._g(70, 1))
        endsec()

        sec("TABLES")
        out.extend(["0", "TABLE", "2", "LAYER", "70", "2"])
        for name, colour in (("CUT", 7), ("NOTES", 8)):
            out.extend(
                ["0", "LAYER", "2", name, "70", "0", "62", str(colour), "6", "CONTINUOUS"]
            )
        out.extend(["0", "ENDTAB"])
        endsec()

        sec("ENTITIES")
        for e in self.ents:
            d = e.data
            out += ["0", e.kind, "8", e.layer]
            if e.kind == "CIRCLE":
                out += self._g(10, d["cx"]) + self._g(20, d["cy"]) + self._g(30, 0.0)
                out += self._g(40, d["r"])
            elif e.kind == "LINE":
                out += self._g(10, d["x1"]) + self._g(20, d["y1"]) + self._g(30, 0.0)
                out += self._g(11, d["x2"]) + self._g(21, d["y2"]) + self._g(31, 0.0)
            elif e.kind == "ARC":
                out += self._g(10, d["cx"]) + self._g(20, d["cy"]) + self._g(30, 0.0)
                out += self._g(40, d["r"]) + self._g(50, d["a0"]) + self._g(51, d["a1"])
            elif e.kind == "TEXT":
                out += self._g(10, d["x"]) + self._g(20, d["y"]) + self._g(30, 0.0)
                out += self._g(40, d["h"]) + self._g(1, d["s"])
        out.extend(["0", "ENDSEC", "0", "EOF"])

        with open(path, "w", newline="\r\n") as fh:
            fh.write("\n".join(out) + "\n")
