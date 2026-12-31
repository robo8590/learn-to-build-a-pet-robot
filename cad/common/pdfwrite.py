"""A very small, dependency-free PDF writer.

Only what a shop drawing needs: lines, polylines, circles, stadium slots,
rectangles, dashed centre lines and text, all positioned in millimetres with
Y measured downwards from the top of the page. One unit in this API is one
millimetre on paper, so a drawing is 1:1 by construction -- print at "actual
size", never "fit to page".

Kept deliberately tiny instead of pulling in ReportLab: the template must be
reproducible by anyone with a stock Python, and the scale maths stays visible.
"""

from __future__ import annotations

MM = 72.0 / 25.4          # PostScript points per millimetre
KAPPA = 0.5522847498      # circle -> cubic bezier constant


class Canvas:
    def __init__(self, page_w_mm: float = 420.0, page_h_mm: float = 297.0):
        self.pw = page_w_mm * MM
        self.ph = page_h_mm * MM
        self.pages: list[str] = []
        self._buf: list[str] = []
        self._stroke = (0.0, 0.0, 0.0)
        self._fill = None
        self._width = 0.35
        self._dash: tuple[float, float] | None = None
        # True once the current page has any drawing/text operation. Style
        # resets alone (emitted by add_page) must not create a blank page.
        self._dirty = False

    # -- page management ---------------------------------------------------
    def add_page(self) -> None:
        if self._buf and self._dirty:
            # Newline, not "" -- "S396.85" is one token to a PDF parser.
            self.pages.append("\n".join(self._buf))
        self._buf = []
        self._dirty = False
        self.set_dash(None)
        self.set_width(0.35)
        self.set_stroke(0.0, 0.0, 0.0)

    def _sax(self, v: float) -> str:
        return f"{v:.3f}".rstrip("0").rstrip(".")

    def _x(self, x_mm: float) -> str:
        return self._sax(x_mm * MM)

    def _y(self, y_mm: float) -> str:
        return self._sax(self.ph - y_mm * MM)

    # -- style -------------------------------------------------------------
    def set_stroke(self, r: float, g: float, b: float) -> None:
        self._stroke = (r, g, b)
        self._buf.append(f"{r:g} {g:g} {b:g} RG")

    def set_fill(self, r: float, g: float, b: float) -> None:
        self._fill = (r, g, b)
        self._buf.append(f"{r:g} {g:g} {b:g} rg")

    def no_fill(self) -> None:
        self._fill = None

    def set_width(self, w_mm: float) -> None:
        self._width = w_mm
        self._buf.append(f"{self._sax(w_mm * MM)} w")

    def set_dash(self, pattern: tuple[float, float] | None, phase: float = 0.0) -> None:
        self._dash = pattern
        if pattern is None:
            self._buf.append("[] 0 d")
        else:
            self._buf.append(f"[{pattern[0] * MM:.3f} {pattern[1] * MM:.3f}] {phase * MM:.3f} d")

    # -- primitives --------------------------------------------------------
    def line(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self._dirty = True
        self._buf.append(
            f"{self._x(x1)} {self._y(y1)} m {self._x(x2)} {self._y(y2)} l S"
        )

    def poly(self, pts: list[tuple[float, float]], close: bool = True) -> None:
        if not pts:
            return
        self._dirty = True
        d = [f"{self._x(pts[0][0])} {self._y(pts[0][1])} m"]
        d += [f"{self._x(px)} {self._y(py)} l" for px, py in pts[1:]]
        d.append("h S" if close else "S")
        self._buf.append(" ".join(d))

    def circle(self, cx: float, cy: float, r: float) -> None:
        self._dirty = True
        k = r * KAPPA
        p = (
            f"{self._x(cx + r)} {self._y(cy)} m "
            f"{self._x(cx + r)} {self._y(cy + k)} {self._x(cx + k)} {self._y(cy + r)} "
            f"{self._x(cx)} {self._y(cy + r)} c "
            f"{self._x(cx - k)} {self._y(cy + r)} {self._x(cx - r)} {self._y(cy + k)} "
            f"{self._x(cx - r)} {self._y(cy)} c "
            f"{self._x(cx - r)} {self._y(cy - k)} {self._x(cx - k)} {self._y(cy - r)} "
            f"{self._x(cx)} {self._y(cy - r)} c "
            f"{self._x(cx + k)} {self._y(cy - r)} {self._x(cx + r)} {self._y(cy - k)} "
            f"{self._x(cx + r)} {self._y(cy)} c h S"
        )
        self._buf.append(p)

    def slot(self, cx: float, cy: float, length: float, width: float, angle_deg: float = 0.0) -> None:
        """Stadium cut-out: two half circles joined by straight flanks."""
        self._dirty = True
        import math

        a = math.radians(angle_deg)
        ux, uy = math.cos(a), math.sin(a)   # along the slot
        vx, vy = -uy, ux                    # across the slot
        r = width / 2.0
        half = max(length / 2.0 - r, 0.0)
        c1 = (cx - ux * half, cy - uy * half)
        c2 = (cx + ux * half, cy + uy * half)

        def pt(px, py, du, dv):
            return (px + ux * du + vx * dv, py + uy * du + vy * dv)

        def s(p) -> str:
            return f"{self._x(p[0])} {self._y(p[1])}"

        k = r * KAPPA
        d = [f"{s(pt(*c2, 0, r))} m"]
        # right cap, sweeping through +u
        d.append(f"{s(pt(*c2, k, r))} {s(pt(*c2, r, k))} {s(pt(*c2, r, 0))} c")
        d.append(f"{s(pt(*c2, r, -k))} {s(pt(*c2, k, -r))} {s(pt(*c2, 0, -r))} c")
        d.append(f"{s(pt(*c1, 0, -r))} l")
        d.append(f"{s(pt(*c1, -k, -r))} {s(pt(*c1, -r, -k))} {s(pt(*c1, -r, 0))} c")
        d.append(f"{s(pt(*c1, -r, k))} {s(pt(*c1, -k, r))} {s(pt(*c1, 0, r))} c")
        d.append("h S")
        self._buf.append(" ".join(d))

    def rect(self, x: float, y: float, w: float, h: float) -> None:
        self._dirty = True
        self._buf.append(
            f"{self._x(x)} {self._y(y + h)} {self._sax(w * MM)} {self._sax(h * MM)} re S"
        )

    def fill_rect(self, x: float, y: float, w: float, h: float) -> None:
        self._dirty = True
        self._buf.append(
            f"{self._x(x)} {self._y(y + h)} {self._sax(w * MM)} {self._sax(h * MM)} re f"
        )

    def rounded_rect(self, x: float, y: float, w: float, h: float, r: float) -> None:
        self._dirty = True
        k = r * KAPPA
        x2, y2 = x + w, y + h
        d = [
            f"{self._x(x + r)} {self._y(y)} m",
            f"{self._x(x2 - r)} {self._y(y)} l",
            f"{self._x(x2 - r + k)} {self._y(y)} {self._x(x2)} {self._y(y + r - k)} "
            f"{self._x(x2)} {self._y(y + r)} c",
            f"{self._x(x2)} {self._y(y2 - r)} l",
            f"{self._x(x2)} {self._y(y2 - r + k)} {self._x(x2 - r + k)} {self._y(y2)} "
            f"{self._x(x2 - r)} {self._y(y2)} c",
            f"{self._x(x + r)} {self._y(y2)} l",
            f"{self._x(x + r - k)} {self._y(y2)} {self._x(x)} {self._y(y2 - r + k)} "
            f"{self._x(x)} {self._y(y2 - r)} c",
            f"{self._x(x)} {self._y(y + r)} l",
            f"{self._x(x)} {self._y(y + r - k)} {self._x(x + r - k)} {self._y(y)} "
            f"{self._x(x + r)} {self._y(y)} c",
            "h S",
        ]
        self._buf.append(" ".join(d))

    # -- text --------------------------------------------------------------
    @staticmethod
    def _esc(s: str) -> str:
        return s.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")

    def text(
        self,
        x: float,
        y: float,
        s: str,
        size: float = 3.0,
        anchor: str = "start",
        rotation: float = 0.0,
    ) -> None:
        # Helvetica is not monospaced; 0.52 em per character is close enough
        # for centring labels that never exceed a few dozen characters.
        w = len(s) * size * 0.52
        if anchor == "middle":
            x -= w / 2.0
        elif anchor == "end":
            x -= w
        self._dirty = True
        import math

        ca, sa = math.cos(math.radians(rotation)), math.sin(math.radians(rotation))
        self._buf.append(
            f"BT /F1 {size * MM:.3f} Tf "
            f"{ca:.4f} {sa:.4f} {-sa:.4f} {ca:.4f} "
            f"{self._x(x)} {self._y(y)} Tm ({self._esc(s)}) Tj ET"
        )

    # -- dimension helpers -------------------------------------------------
    def dim_h(self, x1: float, x2: float, y: float, label: str, size: float = 3.0) -> None:
        self.set_width(0.2)
        self.set_stroke(0.25, 0.25, 0.25)
        self.line(x1, y, x2, y)
        for xx in (x1, x2):
            self.line(xx, y - 1.6, xx, y + 1.6)
        self.text((x1 + x2) / 2.0, y - 1.2, label, size, "middle")
        self.set_stroke(0.0, 0.0, 0.0)
        self.set_width(0.35)

    def dim_v(self, x: float, y1: float, y2: float, label: str, size: float = 3.0) -> None:
        self.set_width(0.2)
        self.set_stroke(0.25, 0.25, 0.25)
        self.line(x, y1, x, y2)
        for yy in (y1, y2):
            self.line(x - 1.6, yy, x + 1.6, yy)
        self.text(x + 2.0, (y1 + y2) / 2.0, label, size, "start")
        self.set_stroke(0.0, 0.0, 0.0)
        self.set_width(0.35)

    def centreline(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.set_dash((6.0, 2.0))
        self.set_stroke(0.6, 0.2, 0.2)
        self.line(x1, y1, x2, y2)
        self.set_dash(None)
        self.set_stroke(0.0, 0.0, 0.0)

    # -- output ------------------------------------------------------------
    def save(self, path: str) -> None:
        self.add_page()
        objs: list[str] = []
        n_pages = len(self.pages)
        # 1 catalog, 2 pages tree, 3 font, then (page, content) pairs
        page_ids = [4 + 2 * i for i in range(n_pages)]
        objs.append("<< /Type /Catalog /Pages 2 0 R >>")
        kids = " ".join(f"{i} 0 R" for i in page_ids)
        objs.append(f"<< /Type /Pages /Count {n_pages} /Kids [{kids}] >>")
        objs.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
        for i, content in enumerate(self.pages):
            cid = 5 + 2 * i
            objs.append(
                f"<< /Type /Page /Parent 2 0 R "
                f"/MediaBox [0 0 {self.pw:.3f} {self.ph:.3f}] "
                f"/Resources << /Font << /F1 3 0 R >> >> "
                f"/Contents {cid} 0 R >>"
            )
            data = content.encode("latin-1", "replace")
            objs.append(
                f"<< /Length {len(data)} >>\nstream\n" + content + "\nendstream"
            )

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets: list[int] = []
        for i, body in enumerate(objs, start=1):
            offsets.append(len(out))
            out += f"{i} 0 obj\n".encode() 
            out += body.encode("latin-1", "replace")
            out += b"\nendobj\n"
        xref = len(out)
        out += f"xref\n0 {len(objs) + 1}\n".encode()
        out += b"0000000000 65535 f \n"
        for off in offsets:
            out += f"{off:010d} 00000 n \n".encode()
        out += (
            f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n"
        ).encode()
        with open(path, "wb") as fh:
            fh.write(out)
