"""3D assembly of the chassis, built with CadQuery.

This is a *visual* model, not the manufacturing source. The DXF and the 1:1 PDF
template come from `build.py` and `params.py` with no dependencies; this file
exists so the plates, brackets, motors, wheels and standoffs can be looked at
together before anything is cut.

    .venv-cad/bin/python cad/model.py            # STEP + STL + shaded renders
    .venv-cad/bin/python cad/model.py --explode  # plus an exploded render

Outputs in cad/out/:
    assembly.step           full model, opens in any CAD package
    assembly.stl            mesh, opens in any slicer or viewer
    assembly_exploded.step  the same parts, pulled apart along their axes
    render_iso.png          shaded isometric
    render_front.png        front elevation
    render_side.png         side elevation
    render_top.png          plan
    render_exploded.png     shaded isometric, exploded
"""

from __future__ import annotations

import os
import sys

import cadquery as cq
import numpy as np
from PIL import Image

import geometry as G
import params as P

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# Stand-in blocks so the assembly reads correctly. These are the real board
# footprints, not drawings of them.
PI5 = (85.0, 56.0, 1.6)
UPS = (93.0, 60.0, 28.0)

COL = {
    "base_plate": (0.76, 0.78, 0.82),
    "upper_plate": (0.86, 0.87, 0.90),
    "standoff": (0.58, 0.60, 0.64),
    "bracket": (0.34, 0.35, 0.38),
    "motor": (0.16, 0.16, 0.18),
    "shaft": (0.72, 0.72, 0.74),
    "coupling": (0.88, 0.70, 0.22),
    "wheel": (0.22, 0.42, 0.72),
    "wheel_R": (0.72, 0.42, 0.22),
    "hub": (0.90, 0.90, 0.92),
    "pi": (0.14, 0.46, 0.26),
    "ups": (0.82, 0.34, 0.14),
    "esp32": (0.20, 0.55, 0.30),
    "bts7960": (0.30, 0.30, 0.55),
    "buck": (0.55, 0.35, 0.20),
    "lidar": (0.10, 0.55, 0.52),
    "lidar_base": (0.22, 0.22, 0.24),
}


# --------------------------------------------------------------------------
# primitives
# --------------------------------------------------------------------------
def _cyl(r: float, z0: float, h: float, x: float = 0.0, y: float = 0.0) -> cq.Solid:
    return cq.Solid.makeCylinder(r, h, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))


def _cyl_y(r: float, y0: float, h: float, x: float, z: float) -> cq.Solid:
    """Cylinder along +Y, used for motors, shafts, couplings and wheels."""
    return cq.Solid.makeCylinder(r, h, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def _box(dx: float, dy: float, dz: float, x: float, y: float, z: float) -> cq.Solid:
    """Box with its lower corner at (x, y, z)."""
    return cq.Solid.makeBox(dx, dy, dz, cq.Vector(x, y, z))


def _stadium(
    cx: float, cy: float, length: float, width: float, angle: float, z0: float, h: float
) -> cq.Solid:
    r = width / 2.0
    half = max(length / 2.0 - r, 0.0)
    s = _box(2 * half if half > 0 else 2 * r, width, h, -half if half > 0 else -r, -r, z0)
    s = s.fuse(_cyl(r, z0, h, -half, 0.0)).fuse(_cyl(r, z0, h, half, 0.0))
    if angle:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), angle)
    return s.translate(cq.Vector(cx, cy, 0))


# --------------------------------------------------------------------------
# parts
# --------------------------------------------------------------------------
def plate(p: G.Plate, z0: float) -> cq.Solid:
    body = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .rect(p.length, p.width)
        .extrude(p.thickness)
        .edges("|Z")
        .fillet(p.corner_r)
    ).val()
    # One boolean, not sixty: OCCT accepts a compound as the cutting tool.
    cutters = [
        _cyl(h.d / 2.0, z0 - 1.0, p.thickness + 2.0, h.x, h.y) for h in p.holes
    ] + [
        _stadium(s.x, s.y, s.length, s.width, s.angle, z0 - 1.0, p.thickness + 2.0)
        for s in p.slots
    ]
    return body.cut(cq.Compound.makeCompound(cutters))


def bracket(sx: int, sy: int) -> list[tuple[str, cq.Solid, tuple]]:
    """37 mm L-bracket: horizontal foot under the plate, vertical face outboard."""
    x = sx * P.WHEELBASE / 2.0
    face_y = sy * P.BRACKET_FACE_Y
    # foot: bolted to the underside of the base plate, running inboard
    foot = _box(
        P.BRACKET_FOOT_W,
        P.BRACKET_FOOT_L,
        P.BRACKET_T,
        x - P.BRACKET_FOOT_W / 2.0,
        min(face_y - sy * P.BRACKET_T - sy * P.BRACKET_FOOT_L, face_y - sy * P.BRACKET_T),
        P.BASE_Z - P.BRACKET_T,
    )
    # vertical face, hanging down from the outboard edge of the foot
    face = _box(
        P.BRACKET_FOOT_W,
        P.BRACKET_T,
        P.BRACKET_FACE_H,
        x - P.BRACKET_FOOT_W / 2.0,
        min(face_y - sy * P.BRACKET_T, face_y),
        P.BASE_Z - P.BRACKET_FACE_H,
    )
    return [("bracket", foot, COL["bracket"]), ("bracket", face, COL["bracket"])]


def motor(sx: int, sy: int) -> list[tuple[str, cq.Solid, tuple]]:
    x = sx * P.WHEELBASE / 2.0
    y_in = sy * P.MOTOR_INBOARD_Y
    y_face = sy * (P.BRACKET_FACE_Y - P.BRACKET_T)
    body = _cyl_y(P.MOTOR_DIA / 2.0, min(y_in, y_face), P.MOTOR_LEN, x, P.AXLE_Z)
    shaft_len = P.MOTOR_SHAFT_LEN + 2.0
    shaft = _cyl_y(
        P.MOTOR_SHAFT_DIA / 2.0, min(y_face, y_face + sy * shaft_len), shaft_len, x, P.AXLE_Z
    )
    return [("motor", body, COL["motor"]), ("shaft", shaft, COL["shaft"])]


def wheel(sx: int, sy: int) -> list[tuple[str, cq.Solid, tuple]]:
    x = sx * P.WHEELBASE / 2.0
    y_in = sy * (P.TRACK / 2.0 - P.WHEEL_WIDTH / 2.0)
    y0 = min(y_in, y_in + sy * P.WHEEL_WIDTH)
    tyre = _cyl_y(P.WHEEL_R, y0, P.WHEEL_WIDTH, x, P.AXLE_Z)
    hub = _cyl_y(P.WHEEL_R * 0.42, y0 - 1.0, P.WHEEL_WIDTH + 2.0, x, P.AXLE_Z)
    return [("wheel", tyre, COL["wheel"]), ("hub", hub, COL["hub"])]


def coupling(sx: int, sy: int) -> tuple[str, cq.Solid, tuple]:
    x = sx * P.WHEELBASE / 2.0
    y0 = min(sy * P.BRACKET_FACE_Y, sy * (P.TRACK / 2.0 - P.WHEEL_WIDTH / 2.0))
    return ("coupling", _cyl_y(6.0, y0, P.COUPLING_LEN, x, P.AXLE_Z), COL["coupling"])


def lidar() -> list[tuple[str, cq.Solid, tuple]]:
    x, y = P.LIDAR_MAST_POS
    mast = _cyl(5.0, P.UPPER_TOP_Z, P.MAST_LEN, x, y)
    base = _box(60.0, 58.0, 8.0, x - 30.0, y - 29.0, P.LIDAR_Z - 8.0)
    drum = _cyl(25.0, P.LIDAR_Z, 30.0, x, y)
    return [
        ("lidar_base", mast, COL["lidar_base"]),
        ("lidar_base", base, COL["lidar_base"]),
        ("lidar", drum, COL["lidar"]),
    ]


def electronics(z_offset: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Block models of the boards, so clearances are visible.

    Positions/sizes are the paper layout in HARDWARE.md 9.10 (params.py
    LAYOUT_*); heights of the BTS7960 heatsink and bucks are VERIFY on the
    bench samples.
    """
    cx, cy = P.PI5_POS
    out = [
        # Pi 5 on its printed riser above the upper deck (NVMe underneath)
        (
            "pi",
            _box(PI5[0], PI5[1], PI5[2], cx - PI5[0] / 2, cy - PI5[1] / 2,
                 P.UPPER_TOP_Z + P.PI5_RISER_H + z_offset),
            COL["pi"],
        ),
        # UPS module under the deck, in the gap between the plates, on a printed
        # adapter. The cell bay has to stay reachable from the side.
        (
            "ups",
            _box(UPS[0], UPS[1], UPS[2], cx - UPS[0] / 2, cy - UPS[1] / 2,
                 P.UPPER_Z - UPS[2] - 4.0 + z_offset),
            COL["ups"],
        ),
    ]
    # ESP32-S3 carrier on the base plate, rear centre.
    ex, ey = P.LAYOUT_ESP32_POS
    ew, ed = P.LAYOUT_ESP32_SIZE
    out.append((
        "esp32",
        _box(ew, ed, 12.0, ex - ew / 2, ey - ed / 2, P.BASE_TOP_Z + 6.0 + z_offset),
        COL["esp32"],
    ))
    # One BTS7960 tray per corner, heatsink up.
    bw, bd = P.LAYOUT_BTS_SIZE
    for bx, by in P.LAYOUT_BTS_CENTRES:
        out.append((
            "bts7960",
            _box(bw, bd, 35.0, bx - bw / 2, by - bd / 2, P.BASE_TOP_Z + 6.0 + z_offset),
            COL["bts7960"],
        ))
    # XL4015 bucks either side of centre.
    kw, kd = P.LAYOUT_BUCK_SIZE
    for kx, ky in P.LAYOUT_BUCK_CENTRES:
        out.append((
            "buck",
            _box(kw, kd, 15.0, kx - kw / 2, ky - kd / 2, P.BASE_TOP_Z + 4.0 + z_offset),
            COL["buck"],
        ))
    return out


def parts(explode: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Every solid in the assembly, in the order you would build it."""
    base, upper = G.plates()
    dz = explode
    out = explode * 0.9

    ps: list[tuple[str, cq.Solid, tuple]] = [
        ("base_plate", plate(base, P.BASE_Z), COL["base_plate"]),
        ("upper_plate", plate(upper, P.UPPER_Z + dz), COL["upper_plate"]),
    ]

    for x, y in P.STANDOFF_POS:
        ps.append(
            (
                "standoff",
                _cyl(2.5, P.BASE_TOP_Z + dz, P.DECK_GAP, x, y),
                COL["standoff"],
            )
        )

    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.extend(bracket(sx, sy))
            ps.extend(motor(sx, sy))
            ps.append(coupling(sx, sy))
            # Name and shade wheels by mecanum hand so the STEP file itself
            # carries the X-configuration (FL=L, FR=R, RL=R, RR=L).
            hand = P.WHEEL_HAND[(sx, sy)]
            corner = P.WHEEL_LABEL[(sx, sy)]
            for name, solid, color in wheel(sx, sy):
                if name == "wheel":
                    ps.append((f"wheel_{corner}_{hand}",
                               solid.translate(cq.Vector(0, sy * out, 0)),
                               COL["wheel_R"] if hand == "R" else color))
                else:
                    ps.append((name, solid.translate(cq.Vector(0, sy * out, 0)), color))

    for name, solid, color in lidar():
        ps.append((name, solid.translate(cq.Vector(0, 0, dz)), color))
    for name, solid, color in electronics():
        ps.append((name, solid.translate(cq.Vector(0, 0, dz)), color))

    return ps


def assembly(ps: list[tuple[str, cq.Solid, tuple]]) -> cq.Assembly:
    a = cq.Assembly(name="chassis")
    for i, (name, solid, color) in enumerate(ps):
        a.add(solid, name=f"{name}_{i}", color=cq.Color(*color))
    return a


# --------------------------------------------------------------------------
# shaded renderer: no OpenGL, no display, works over ssh
# --------------------------------------------------------------------------
CAMS = {
    "front": (1.0, 0.0, 0.10),
    "side": (0.0, 1.0, 0.10),
    "iso": (1.0, 1.0, 0.75),
    "top": (0.0, 0.0, 1.0),
}

LIGHT = np.array([-0.45, -0.35, 0.82])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def _basis(cam: tuple) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    w = np.array(cam, dtype=float)
    w /= np.linalg.norm(w)
    up = np.array([0.0, 0.0, 1.0]) if abs(w[2]) < 0.95 else np.array([0.0, 1.0, 0.0])
    right = np.cross(up, w)
    right /= np.linalg.norm(right)
    up = np.cross(w, right)
    return right, up, w


def render(
    ps: list[tuple[str, cq.Solid, tuple]],
    path: str,
    cam: tuple,
    size: tuple[int, int] = (1400, 1050),
    tolerance: float = 0.9,
    supersample: int = 2,
) -> None:
    """Rasterise with a z-buffer.

    A painter's algorithm is not good enough here: the Pi sits 1.6 mm above the
    deck, so its triangles and the deck's are at almost the same depth and get
    drawn in a random order. A depth buffer is exact and costs one numpy pass
    per triangle.
    """
    tris: list[np.ndarray] = []
    cols: list[np.ndarray] = []
    for _name, solid, color in ps:
        verts, faces = solid.tessellate(tolerance)
        v = np.array([[p.x, p.y, p.z] for p in verts], dtype=float)
        f = np.array(faces, dtype=np.int32)
        tris.append(v[f])
        cols.append(np.tile(np.array(color, dtype=float), (len(f), 1)))

    t = np.concatenate(tris)          # (n, 3, 3) world coordinates
    c = np.concatenate(cols)          # (n, 3) base colour

    right, up, w = _basis(cam)
    xp = t @ right
    yp = t @ up
    zp = t @ w                        # larger = nearer the camera

    # Two-sided flat shading, so the underside is not a black hole.
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(n, axis=1)
    ln[ln == 0] = 1.0
    n /= ln[:, None]
    shade = 0.34 + 0.66 * np.abs(n @ LIGHT)
    rgb = np.clip(c * shade[:, None], 0.0, 1.0)

    W, H = size[0] * supersample, size[1] * supersample
    span_x = max(xp.max() - xp.min(), 1e-6)
    span_y = max(yp.max() - yp.min(), 1e-6)
    margin = 0.05
    scale = min(W * (1 - 2 * margin) / span_x, H * (1 - 2 * margin) / span_y)
    px = (xp - (xp.min() + xp.max()) / 2.0) * scale + W / 2.0
    py = H / 2.0 - (yp - (yp.min() + yp.max()) / 2.0) * scale

    zbuf = np.full((H, W), -np.inf, dtype=np.float32)
    img = np.ones((H, W, 3), dtype=np.float32)

    for i in range(len(t)):
        x0 = max(int(np.floor(px[i].min())), 0)
        x1 = min(int(np.ceil(px[i].max())) + 1, W)
        y0 = max(int(np.floor(py[i].min())), 0)
        y1 = min(int(np.ceil(py[i].max())) + 1, H)
        if x1 <= x0 or y1 <= y0:
            continue

        ax, ay = px[i, 0], py[i, 0]
        bx, by = px[i, 1], py[i, 1]
        cx_, cy_ = px[i, 2], py[i, 2]
        area = (bx - ax) * (cy_ - ay) - (by - ay) * (cx_ - ax)
        if abs(area) < 1e-9:
            continue

        gx, gy = np.meshgrid(
            np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5
        )
        l0 = ((bx - gx) * (cy_ - gy) - (by - gy) * (cx_ - gx)) / area
        l1 = ((cx_ - gx) * (ay - gy) - (cy_ - gy) * (ax - gx)) / area
        l2 = 1.0 - l0 - l1
        inside = (l0 >= -1e-9) & (l1 >= -1e-9) & (l2 >= -1e-9)
        if not inside.any():
            continue

        z = l0 * zp[i, 0] + l1 * zp[i, 1] + l2 * zp[i, 2]
        sub = zbuf[y0:y1, x0:x1]
        hit = inside & (z > sub)
        if not hit.any():
            continue
        sub[hit] = z[hit]
        img[y0:y1, x0:x1][hit] = rgb[i]

    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if supersample > 1:
        out = out.resize(size, Image.LANCZOS)
    out.save(path)


# --------------------------------------------------------------------------
def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    explode = 90.0 if "--explode" in sys.argv else 0.0

    ps = parts(0.0)
    assy = assembly(ps)
    assy.save(os.path.join(OUT, "assembly.step"))
    cq.exporters.export(assy.toCompound(), os.path.join(OUT, "assembly.stl"))

    for name, cam in CAMS.items():
        render(ps, os.path.join(OUT, f"render_{name}.png"), cam)

    if explode:
        ex = parts(explode)
        assembly(ex).save(os.path.join(OUT, "assembly_exploded.step"))
        render(ex, os.path.join(OUT, "render_exploded.png"), CAMS["iso"])

    for name in sorted(os.listdir(OUT)):
        path = os.path.join(OUT, name)
        print(f"{os.path.getsize(path):9d}  {name}")


if __name__ == "__main__":
    main()
