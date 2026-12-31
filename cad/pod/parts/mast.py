"""What turns with the display: mast with the tilt servo's cradle, cable clamp bars, and the yoke behind the display. Printed."""

from __future__ import annotations

import math

import cadquery as cq

import pod.params as P
from common.shapes import V, box, build, cyl, cyl_x, cyl_y, prism_x, prism_y, rounded
from pod.parts.place import horn_holes


def mast_face_dir() -> tuple[float, float]:
    """Unit vector (x, z) up the mast's rear cable face."""
    (x0, z0), (x1, z1) = P.MAST_CABLE_FACE
    n = math.hypot(x1 - x0, z1 - z0)
    return (x1 - x0) / n, (z1 - z0) / n


def mast_face_point(along: float, off: float) -> tuple[float, float]:
    """(x, z) at `along` the face from the clamp's middle and `off` its surface."""
    dx, dz = mast_face_dir()
    (x0, z0), _ = P.MAST_CABLE_FACE
    s = (P.MAST_CLAMP_Z - z0) / dz + along
    return x0 + dx * s - dz * off, z0 + dz * s + dx * off


def display_mast() -> cq.Solid:
    z0 = P.PAN_HUB_TOP_Z
    zf = z0 + P.MAST_FOOT_T
    hy = P.MAST_POST_HALF_Y
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    fit, wall = P.SERVO_FIT, P.MAST_CRADLE_WALL
    hv = P.SERVO_BODY_HALF_V
    y_idler = P.MAST_TILT_Y0
    y_driven = y_idler + P.SERVO_TOP_FACE[3]
    x_in = ax - P.SERVO_BODY_A[1] - fit            # inner face of the back wall
    x_back = x_in - wall
    z_lo, z_hi = az - hv - fit, az + hv + fit      # inside of the cradle
    y_lo, y_hi = y_idler + P.SERVO_LOW_FACE[3] - fit, y_driven + fit
    t0, t1, tv, tu = P.SERVO_TOP_BUMP
    xr, xf, xi = P.MAST_CRADLE_ROOF_X, P.MAST_CRADLE_FLOOR_X, P.MAST_CRADLE_IDLER_X
    zb = z_lo - wall

    add = [
        rounded(cyl(P.PAN_HUB_FLANGE_D, z0, zf), P.EDGE_ROUND, (P.PAN_HUB_FLANGE_D / 2, 0, zf)),
        rounded(prism_y(P.MAST_POST_XZ, -hy, hy), P.EDGE_ROUND, *[(x, 0, z) for x, z in P.MAST_CABLE_FACE]),
        # cradle: back wall, roof, two cheeks, floor
        box(x_back, x_in, y_lo - wall, y_hi + wall, zb, z_hi + wall),
        box(x_back, xr, y_lo - wall, y_hi + wall, z_hi, z_hi + wall),
        box(x_back, xi, y_lo - wall, y_lo, zb, z_hi + wall),
        box(x_back, xr, y_hi, y_hi + wall, zb, z_hi + wall),
        box(x_back, xf, y_lo + 1.0, y_hi - 1.0, zb, z_lo),
        box(x_back, xi, y_lo - wall, y_hi + wall, zb, z_lo),
        box(x_back, xr, y_lo, y_hi + wall, zb, z_lo),
        # 45 degree gussets under the cradle, so it prints without supports
        *[prism_x([(0, zb + 1), (y, zb + 1), (y, zb), (s * hy, zb - (abs(y) - hy)), (0, zb - (abs(y) - hy))],
                  x_back, x1)
          for s, y, x1 in ((-1, y_lo - wall, xi), (1, y_hi + wall, xr),
                           (-1, y_lo + 1.0, xf - 6.0), (1, y_hi - 1.0, xf - 6.0))],
    ]

    cut = [
        # the servo's raised area slides in from the front
        box(ax - t1 - fit, xr + 1, y_hi - 1, y_idler + tu + fit, az - tv - fit, az + tv + fit),
        prism_y([mast_face_point(s, -t) for s, t in (
            (-P.MAST_CLAMP_STRAP[0] / 2, P.MAST_CLAMP_STRAP_IN),
            (P.MAST_CLAMP_STRAP[0] / 2, P.MAST_CLAMP_STRAP_IN),
            (P.MAST_CLAMP_STRAP[0] / 2, P.MAST_CLAMP_STRAP_IN + P.MAST_CLAMP_STRAP[1]),
            (-P.MAST_CLAMP_STRAP[0] / 2, P.MAST_CLAMP_STRAP_IN + P.MAST_CLAMP_STRAP[1]))], -20, 20),
    ]
    for x, y in P.MAST_BOLT_POS:
        cut.append(cyl(P.M3_CLEAR_D, z0 - 1, zf + 1, x, y))
    seat = P.MAST_CRADLE_SEAT
    for s in (-1, 1):
        z = az + s * P.SERVO_CASE_HOLES_V
        xl, xt = ax - P.SERVO_CASE_HOLES_LOW_A[1], ax - P.SERVO_CASE_HOLES_TOP_A[1]
        cut += [cyl_y(P.M2_CLEAR_D, y_lo - 10, y_lo + 1, xl, z),
                cyl_y(P.M2_HEAD_D, y_lo - 10, y_lo - seat, xl, z),
                cyl_y(P.M2_CLEAR_D, y_hi - 1, y_hi + 10, xt, z),
                cyl_y(P.M2_HEAD_D, y_hi + seat, y_hi + 10, xt, z)]
    # tilt stops
    down, up = P.DISPLAY_TILT_STOP_DEG
    a, b = (plate_point(up, h) for h in P.MAST_STOP_UP)
    roof = z_hi + wall - 1.0
    add += [prism_y([(x_back + 1.0, roof), (xr, roof), a, b, (b[0] - 7.0, b[1])], *ys) for ys in P.MAST_STOP_UP_Y]
    a, b = (plate_point(down, h) for h in P.MAST_STOP_DOWN)
    xp = P.MAST_POST_XZ[1][0]
    add.append(prism_y([(xp, a[1]), a, b, (xp, b[1] - (b[0] - xp))], -hy, hy))
    mast = build(add, cut)
    return rounded(mast, P.EDGE_ROUND, (x_back, 0, z_hi + wall), (xr, 0, z_hi + wall)).Solids()[0]


def plate_point(tilt: float, height: float) -> tuple[float, float]:
    """(x, z) of a point on the back of vesa_bracket's plate, tilted; `height`
    is measured on the plate, from the tilt axis."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    dx = P.VESA_STANDOFF_DX - P.VESA_BRACKET_T
    return (P.DISPLAY_TILT_OFFSET_X + dx * c - height * s, P.DISPLAY_TILT_OFFSET_Z + dx * s + height * c)


def cable_bar() -> cq.Solid:
    """Own frame: x along the cable, y across, z = 0 on the clamp face."""
    t, hw = P.CABLE_BAR_T, P.CABLE_BAR_W / 2.0
    hl = P.CABLE_BAR_STRAP_L / 2.0
    el, ew = P.CABLE_BAR_EAR
    end = hl + el
    bar = build([box(-end, end, -hw, hw, 0, t)]
                + [box(min(s * hl, s * end), max(s * hl, s * end), -hw - ew, hw + ew, 0, t) for s in (-1, 1)])
    # the bundle leaves over the two upper end edges
    return rounded(bar, P.EDGE_ROUND, (end, 0, t), (-end, 0, t)).Solids()[0]


def cable_bars() -> list[cq.Solid]:
    """The bars in place: tower clamp, mast clamp."""
    bar = cable_bar()
    dx, dz = mast_face_dir()
    x, z = mast_face_point(0.0, 0.0)
    low = cq.Plane(origin=(P.PAN_CLAMP_X, 0, sum(P.PAN_CLAMP_STRAP_Z) / 2.0), xDir=(0, 0, 1), normal=(-1, 0, 0))
    top = cq.Plane(origin=(x, 0, z), xDir=(dx, 0, dz), normal=(-dz, 0, dx))
    return [bar.moved(cq.Location(p)) for p in (low, top)]


# --------------------------------------------------------------------------
# printed part: tilting yoke
# --------------------------------------------------------------------------
def yoke_faces() -> tuple[float, float]:
    """Y of the inner faces of the two arms (idler side, driven side)."""
    return (P.MAST_TILT_Y0 + P.SERVO_IDLER_U[0] - P.YOKE_IDLER_GAP,
            P.MAST_TILT_Y0 + P.SERVO_HORN_U[1])


def yoke_seat(side: int) -> float:
    return P.YOKE_SEAT if side > 0 else P.YOKE_SEAT_IDLER


def vesa_bracket() -> cq.Solid:
    ax, az = P.DISPLAY_TILT_OFFSET_X, P.DISPLAY_TILT_OFFSET_Z
    x1 = ax + P.VESA_STANDOFF_DX
    x0 = x1 - P.VESA_BRACKET_T
    hw, hh = P.VESA_BRACKET_W / 2.0, P.VESA_BRACKET_H / 2.0
    r, t, g = P.YOKE_ARM_R, P.YOKE_ARM_T, P.YOKE_GUSSET
    gh, gd = P.YOKE_GROOVE
    y_i, y_d = yoke_faces()
    add = [box(x0, x1, -hw, hw, az - hh, az + hh)]
    cut = []
    for y_in, s in ((y_i, -1), (y_d, 1)):
        y_out = y_in + s * t
        lo, hi = min(y_in, y_out), max(y_in, y_out)
        add += [box(ax, x0 + 1, lo, hi, az - r, az + r), cyl_y(2 * r, lo, hi, ax, az)]
        if s < 0:
            cut.append(box(ax - r - 1, ax + gh / 2, y_in - gd, y_in, az - gh / 2, az + gh / 2))
        else:
            cut.append(cyl_y(P.YOKE_CENTRE_HOLE_D, lo - 1, hi + 1, ax, az))
        for hx, hz in horn_holes():
            cut.append(cyl_y(P.M3_CLEAR_D, lo - 1, hi + 1, ax + hx, az + hz))
            cut.append(cyl_y(P.M3_HEAD_D, y_in + s * yoke_seat(s), y_out + s, ax + hx, az + hz))
    # gussets on the idler side and above/below the driven arm (its outer face
    # stays flat, because the cables are strapped to it)
    y_o = y_i - t
    add.append(cq.Solid.extrudeLinear(
        cq.Wire.makePolygon([V(x0, y_o, az - r), V(x0 - g, y_o, az - r), V(x0, y_o - g, az - r)],
                            close=True), [], V(0, 0, 2 * r)))
    for s in (-1, 1):
        add.append(prism_y([(x0, az + s * r), (x0 - g, az + s * r), (x0, az + s * (r + g))],
                           y_d, y_d + t))
    cut.append(box(x0 - 1, x1 + 1, P.YOKE_NOTCH_Y, hw + 1, az - P.YOKE_NOTCH_HALF_Z, az + P.YOKE_NOTCH_HALF_Z))
    for sy in (-1, 1):
        for sz in (-1, 1):
            cut.append(cyl_x(P.VESA_HOLE_D, x0 - 1, x1 + 1, sy * P.VESA_PITCH / 2, az + sz * P.VESA_PITCH / 2))
    return build(add, cut)
