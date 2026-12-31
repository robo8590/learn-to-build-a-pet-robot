"""Two small pieces with the pod's own hole and seat sizes: printed first, to test the print service."""

from __future__ import annotations

import cadquery as cq

import pod.params as P
from common.shapes import box, build, cyl, cyl_x


def fit_test_block() -> cq.Solid:
    """Bearing seat; then, from -Y to +Y: inserts M3, M3, M2.5, M2.5, M4;
    screw holes M2, M2, M3, and the two pin holes; an M4 nut pocket in the side, and an
    M3 insert in the end face, across the layers like those of the Wi-Fi mast."""
    h = P.FIT_BLOCK_H
    add = [cyl(P.PAN_TOWER_D, 0, h), box(0, 58, -P.PAN_TOWER_D / 2.0, P.PAN_TOWER_D / 2.0, 0, h)]
    cut = [cyl(P.PAN_BEARING[1] + P.PAN_BEARING_SEAT_CLEAR, h - P.PAN_BEARING[2], h + 1), cyl(P.PAN_BEARING_RIB_D, -1, h)]
    inserts = [(P.M3_INSERT_D, P.M3_INSERT_DEPTH)] * 2 + [(P.M25_INSERT_D, P.M25_INSERT_DEPTH)] * 2 + [
        (P.VESA_INSERT_D, P.DISPLAY_HOUSING_WALL_T + P.VESA_BOSS[1] - P.VESA_INSERT_SKIN)]
    holes = [(P.M2_PILOT_D, 5.0)] * 2 + [(P.M3_CLEAR_D, h + 1)] + [
        (d + P.DOCK_DOWEL_SLIP, P.DOCK_DOWEL_HOLE_DEPTH) for d in P.DOCK_DOWEL_D]
    for x, row in ((38.0, inserts), (50.0, holes)):
        for i, (d, depth) in enumerate(row):
            cut.append(cyl(d, h - depth, h + 1, x, -24.0 + 12.0 * i))
    flats, tall = P.M4_NUT
    cut.append(cyl_x(P.M3_INSERT_D, 58.0 - P.M3_INSERT_DEPTH, 59.0, 6.0, h / 2.0))      # lies on its side, for the pull test
    cut += [box(50.0 - flats / 2, 50.0 + flats / 2, -40.0, -21.0, 3.0, 3.0 + tall), cyl(P.M4_CLEAR_D, -1, 7.5, 50.0, -25.0)]
    return build(add, cut)


def fit_test_ring() -> cq.Solid:
    """The hub's journal: it must slide into a 6808-2RS bearing by hand."""
    return build([cyl(P.PAN_BEARING[0] - P.PAN_JOURNAL_CLEAR, 0, 10.0)], [cyl(30.0, -1, 11)])
