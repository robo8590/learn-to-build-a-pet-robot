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
from PIL import Image, ImageDraw, ImageFont

import geometry as G
import params as P

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# Stand-in blocks so the assembly reads correctly. These are the real board
# footprints, not drawings of them.
PI5 = (85.0, 56.0, 1.6)
UPS = (93.0, 60.0, 28.0)

# Colours come from the part registry in params.py (PART_BY_ID) so the
# editor tree, renders and template legend always agree.
COL = {pid: p["color"] for pid, p in P.PART_BY_ID.items()}


def _corner(sx: int, sy: int) -> str:
    return P.corner_label(sx, sy)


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
    c = _corner(sx, sy)
    return [(f"bracket_{c}_foot", foot, COL["bracket"]),
            (f"bracket_{c}_face", face, COL["bracket"])]


def motor(sx: int, sy: int) -> list[tuple[str, cq.Solid, tuple]]:
    x = sx * P.WHEELBASE / 2.0
    y_in = sy * P.MOTOR_INBOARD_Y
    y_face = sy * (P.BRACKET_FACE_Y - P.BRACKET_T)
    body = _cyl_y(P.MOTOR_DIA / 2.0, min(y_in, y_face), P.MOTOR_LEN, x, P.AXLE_Z)
    shaft_len = P.MOTOR_SHAFT_LEN + 2.0
    shaft = _cyl_y(
        P.MOTOR_SHAFT_DIA / 2.0, min(y_face, y_face + sy * shaft_len), shaft_len, x, P.AXLE_Z
    )
    c = _corner(sx, sy)
    return [(f"motor_{c}", body, COL["motor"]), (f"shaft_{c}", shaft, COL["shaft"])]


def wheel(sx: int, sy: int) -> list[tuple[str, cq.Solid, tuple]]:
    x = sx * P.WHEELBASE / 2.0
    y_in = sy * (P.TRACK / 2.0 - P.WHEEL_WIDTH / 2.0)
    y0 = min(y_in, y_in + sy * P.WHEEL_WIDTH)
    tyre = _cyl_y(P.WHEEL_R, y0, P.WHEEL_WIDTH, x, P.AXLE_Z)
    hub = _cyl_y(P.WHEEL_R * 0.42, y0 - 1.0, P.WHEEL_WIDTH + 2.0, x, P.AXLE_Z)
    c = _corner(sx, sy)
    return [(f"wheel_{c}", tyre, COL[f"wheel_{P.WHEEL_HAND[(sx, sy)]}"]),
            (f"hub_{c}", hub, COL["hub"])]


def coupling(sx: int, sy: int) -> tuple[str, cq.Solid, tuple]:
    x = sx * P.WHEELBASE / 2.0
    y0 = min(sy * P.BRACKET_FACE_Y, sy * (P.TRACK / 2.0 - P.WHEEL_WIDTH / 2.0))
    return (f"coupling_{_corner(sx, sy)}",
            _cyl_y(6.0, y0, P.COUPLING_LEN, x, P.AXLE_Z), COL["coupling"])


def lidar() -> list[tuple[str, cq.Solid, tuple]]:
    x, y = P.LIDAR_MAST_POS
    mast = _cyl(5.0, P.UPPER_TOP_Z, P.MAST_LEN, x, y)
    base = _box(60.0, 58.0, 8.0, x - 30.0, y - 29.0, P.LIDAR_Z - 8.0)
    drum = _cyl(25.0, P.LIDAR_Z, 30.0, x, y)
    return [
        ("lidar_mast", mast, COL["lidar_mast"]),
        ("lidar_baseplate", base, COL["lidar_baseplate"]),
        ("lidar_c1", drum, COL["lidar_c1"]),
    ]


def electronics(z_offset: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Block models of the boards, so clearances are visible.

    Positions/sizes are the paper layout in HARDWARE.md 9.10 (params.py
    LAYOUT_*); heights of the BTS7960 heatsink and bucks are VERIFY on the
    bench samples.
    """
    cx, cy = P.PI5_POS
    pi_z = P.UPPER_TOP_Z + P.PI5_RISER_H + z_offset
    out = [
        # Printed riser: raises the Pi PI5_RISER_H; the M.2 adapter + SSD
        # live in the space beneath the board.
        (
            "pi5_riser",
            _box(P.PI5_RISER_L, P.PI5_RISER_W, P.PI5_RISER_H - 2.0,
                 cx - P.PI5_RISER_L / 2.0, cy - P.PI5_RISER_W / 2.0,
                 P.UPPER_TOP_Z + z_offset),
            COL["pi5_riser"],
        ),
        (
            "nvme_ssd",
            _box(80.0, 22.0, 2.5, cx - 40.0, cy - 11.0, pi_z - 3.0),
            COL["nvme_ssd"],
        ),
        (
            "pi5_board",
            _box(PI5[0], PI5[1], PI5[2], cx - PI5[0] / 2, cy - PI5[1] / 2, pi_z),
            COL["pi5_board"],
        ),
        # UPS module under the deck, in the gap between the plates, on a printed
        # adapter. The cell bay has to stay reachable from the side.
        (
            "ups_module",
            _box(UPS[0], UPS[1], UPS[2], cx - UPS[0] / 2, cy - UPS[1] / 2,
                 P.UPPER_Z - UPS[2] - 4.0 + z_offset),
            COL["ups_module"],
        ),
    ]
    # ESP32-S3 carrier on the base plate, rear centre; IMU rides on it.
    ex, ey = P.LAYOUT_ESP32_POS
    ew, ed = P.LAYOUT_ESP32_SIZE
    out.append((
        "esp32_carrier",
        _box(ew, ed, 12.0, ex - ew / 2, ey - ed / 2, P.BASE_TOP_Z + 6.0 + z_offset),
        COL["esp32_carrier"],
    ))
    ix, iy = P.LAYOUT_IMU_POS
    iw, id_ = P.LAYOUT_IMU_SIZE
    out.append((
        "imu",
        _box(iw, id_, 3.0, ix - iw / 2, iy - id_ / 2,
             P.BASE_TOP_Z + 6.0 + 12.0 + z_offset),
        COL["imu"],
    ))
    # One BTS7960 tray per corner, heatsink up.
    bw, bd = P.LAYOUT_BTS_SIZE
    for bx, by in P.LAYOUT_BTS_CENTRES:
        corner = _corner(1 if bx > 0 else -1, 1 if by > 0 else -1)
        out.append((
            f"bts7960_{corner}",
            _box(bw, bd, 35.0, bx - bw / 2, by - bd / 2, P.BASE_TOP_Z + 6.0 + z_offset),
            COL["bts7960"],
        ))
    # XL4015 bucks either side of centre: (0,-70) is 5.1 V, (0,+70) is 6 V.
    kw, kd = P.LAYOUT_BUCK_SIZE
    for (kx, ky), pid in zip(P.LAYOUT_BUCK_CENTRES, ("buck_5v1", "buck_6v")):
        out.append((
            pid,
            _box(kw, kd, 15.0, kx - kw / 2, ky - kd / 2, P.BASE_TOP_Z + 4.0 + z_offset),
            COL[pid],
        ))
    return out


def operator_parts(upper_dz: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    """Panel hardware on the plates: e-stop, speaker, charge inlet, dock."""
    ex, ey = P.ESTOP_POS
    sx_, sy_ = P.LAYOUT_SPEAKER_POS
    cx_, cy_ = P.CHARGE_INLET_POS
    return [
        ("estop_switch",
         _cyl(P.ESTOP_HOLE_D / 2.0, P.UPPER_TOP_Z + upper_dz, 8.0, ex, ey),
         COL["estop_switch"]),
        ("speaker_baffle",
         _cyl(P.LAYOUT_SPEAKER_D / 2.0, P.UPPER_TOP_Z + upper_dz, 3.0, sx_, sy_),
         COL["speaker_baffle"]),
        ("charge_inlet",
         _cyl(P.CHARGE_INLET_D / 2.0, P.BASE_TOP_Z, 6.0, cx_, cy_),
         COL["charge_inlet"]),
        # Printed bracket wrapping the front edge; pogo pins on its face.
        ("dock_bracket",
         _box(10.0, 70.0, 30.0, P.PLATE_L / 2.0 - 4.0, -35.0, 10.0),
         COL["dock_bracket"]),
    ]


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
                f"standoff_{x:+.0f}_{y:+.0f}",
                _cyl(2.5, P.BASE_TOP_Z + dz, P.DECK_GAP, x, y),
                COL["standoff"],
            )
        )

    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.extend(bracket(sx, sy))
            ps.extend(motor(sx, sy))
            ps.append(coupling(sx, sy))
            # Wheels carry their mecanum hand in the name (wheel_FL_L) so
            # the STEP file itself encodes the X-configuration.
            hand = P.WHEEL_HAND[(sx, sy)]
            for name, solid, color in wheel(sx, sy):
                if name.startswith("wheel_"):
                    name = f"{name}_{hand}"
                ps.append((name, solid.translate(cq.Vector(0, sy * out, 0)), color))

    for name, solid, color in lidar():
        ps.append((name, solid.translate(cq.Vector(0, 0, dz)), color))
    for name, solid, color in electronics():
        ps.append((name, solid.translate(cq.Vector(0, 0, dz)), color))
    ps.extend(operator_parts(dz))

    return ps


def assembly(ps: list[tuple[str, cq.Solid, tuple]]) -> cq.Assembly:
    """Assembly whose child names ARE the part names (no numeric suffixes):
    the cq-editor tree reads wheel_FL_L / bts7960_FR / motor_RL directly."""
    names = [n for n, _, _ in ps]
    if len(names) != len(set(names)):
        dupes = sorted({n for n in names if names.count(n) > 1})
        raise ValueError(f"duplicate part names in assembly: {dupes}")
    a = cq.Assembly(name="chassis")
    for name, solid, color in ps:
        a.add(solid, name=name, color=cq.Color(*color))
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


LEGEND_IDS = [
    "base_plate", "upper_plate", "bracket", "motor", "coupling",
    "wheel_L", "wheel_R", "pi5_board", "ups_module", "esp32_carrier",
    "bts7960", "buck_5v1", "buck_6v", "estop_switch", "lidar_c1", "speaker_baffle",
]

# Exploded-view callouts: part name -> (label offset px, short label).
# One representative instance per part type; offsets are hand-tuned for the
# iso camera so labels clear the model.
CALLOUTS = {
    "lidar_c1": ((30, -70), "lidar_c1 RPLIDAR"),
    "lidar_mast": ((60, 10), "lidar_mast"),
    "upper_plate": ((-280, -110), "upper_plate 300x236x3"),
    "pi5_board": ((50, -40), "pi5_board"),
    "pi5_riser": ((-260, 0), "pi5_riser + nvme under"),
    # esp32_carrier / ups_module get no callout: in the iso exploded view
    # they sit occluded under the raised upper plate, so a leader would
    # point at the wrong solid. They are in the legend and the STEP tree.
    "bts7960_FL": ((30, 40), "bts7960_FL tray"),
    "buck_5v1": ((80, 90), "buck_5v1 / buck_6v"),
    "base_plate": ((-220, 40), "base_plate 300x236x2"),
    "motor_FL": ((30, 30), "motor_FL GB37-520"),
    "coupling_FL": ((-180, 100), "coupling_FL hex"),
    "wheel_FL_L": ((30, 60), "wheel_FL_L (L hand)"),
    "wheel_FR_R": ((-180, 40), "wheel_FR_R (R hand)"),
    "bracket_FR_face": ((30, -50), "bracket_FR steel L"),
    "estop_switch": ((-180, -30), "estop_switch"),
    "speaker_baffle": ((90, -100), "speaker_baffle Ø58"),
    "charge_inlet": ((30, 90), "charge_inlet"),
    "dock_bracket": ((-190, 80), "dock_bracket + pogos"),
}


def _font(size: int) -> ImageFont.ImageFont:
    for path in ("/System/Library/Fonts/Helvetica.ttc",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _legend(img: Image.Image) -> Image.Image:
    """Append a colour-swatch legend strip (registry colours/names)."""
    cols = 4
    rows = (len(LEGEND_IDS) + cols - 1) // cols
    rh, strip_h = 30, rows * 30 + 12
    out = Image.new("RGB", (img.width, img.height + strip_h), (32, 32, 32))
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    font = _font(17)
    for i, pid in enumerate(LEGEND_IDS):
        x = 16 + (i % cols) * (img.width // cols)
        y = img.height + 8 + (i // cols) * rh
        c = tuple(int(v * 255) for v in P.PART_BY_ID[pid]["color"])
        d.rectangle([x, y + 2, x + 22, y + 20], fill=c, outline=(200, 200, 200))
        d.text((x + 30, y + 2), pid, fill=(235, 235, 235), font=font)
    return out


def _callouts(img: Image.Image, anchors: dict[str, tuple[float, float]]) -> None:
    """Draw leader-line labels at projected part anchors (in place)."""
    d = ImageDraw.Draw(img)
    font = _font(16)
    for name, ((dx, dy), text) in CALLOUTS.items():
        if name not in anchors:
            continue
        ax, ay = anchors[name]
        lx, ly = ax + dx, ay + dy
        tw = d.textlength(text, font=font)
        lx = max(4, min(lx, img.width - tw - 14))
        ly = max(4, min(ly, img.height - 26))
        d.line([(ax, ay), (lx + (tw / 2 if dx < 0 else 0), ly + 10)],
               fill=(180, 30, 30), width=2)
        d.ellipse([ax - 4, ay - 4, ax + 4, ay + 4], fill=(180, 30, 30))
        d.rectangle([lx - 5, ly - 3, lx + tw + 5, ly + 19],
                    fill=(255, 255, 255), outline=(60, 60, 60))
        d.text((lx, ly), text, fill=(20, 20, 20), font=font)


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
    annotate: bool = False,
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
    if annotate:
        mid_x = (xp.min() + xp.max()) / 2.0
        mid_y = (yp.min() + yp.max()) / 2.0
        anchors = {}
        for pname, solid, _c in ps:
            if pname not in CALLOUTS:
                continue
            ctr = solid.Center()
            v = np.array([ctr.x, ctr.y, ctr.z])
            px_ = ((v @ right - mid_x) * scale + W / 2.0) / supersample
            py_ = (H / 2.0 - (v @ up - mid_y) * scale) / supersample
            anchors[pname] = (float(px_), float(py_))
        _callouts(out, anchors)
    out = _legend(out)
    out.save(path)


# --------------------------------------------------------------------------
def verify_step_names(path: str, expected: set[str]) -> None:
    """Reload the exported STEP the way cq-editor does (cq.Assembly.load)
    and check every part name survived. The tree in the editor then reads
    wheel_FL_L / motor_RR / ... instead of anonymous solids."""
    loaded = cq.Assembly.load(path)
    got = {c.name for c in loaded.children}
    missing = expected - got
    if missing:
        raise RuntimeError(f"STEP lost part names on round-trip: {sorted(missing)}")
    print(f"STEP name check OK ({len(got)} parts) -- open assembly.step in cq-editor")


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    explode = 90.0 if "--explode" in sys.argv else 0.0

    ps = parts(0.0)
    assy = assembly(ps)
    step_path = os.path.join(OUT, "assembly.step")
    assy.save(step_path)
    verify_step_names(step_path, {n for n, _, _ in ps})
    cq.exporters.export(assy.toCompound(), os.path.join(OUT, "assembly.stl"))

    for name, cam in CAMS.items():
        render(ps, os.path.join(OUT, f"render_{name}.png"), cam)

    if explode:
        ex = parts(explode)
        assembly(ex).save(os.path.join(OUT, "assembly_exploded.step"))
        render(ex, os.path.join(OUT, "render_exploded.png"), CAMS["iso"],
               annotate=True)

    for name in sorted(os.listdir(OUT)):
        path = os.path.join(OUT, name)
        print(f"{os.path.getsize(path):9d}  {name}")


if __name__ == "__main__":
    main()
