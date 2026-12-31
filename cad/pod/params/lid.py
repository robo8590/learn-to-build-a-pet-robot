"""The lid, the seat of the tower on it, and the collar round the cable sleeve."""

from __future__ import annotations


# Rubber-lined collar on the lid round the sleeve; slit, so that every cable can be laid in from the side.
POD_COLLAR = (-76.0, -46.5, 24.5, 2.5)     # plate on the lid: x0, x1, half length, thickness
POD_COLLAR_RING = (24.0, 16.0, 5.5, 5.5)   # outside, bore, height above the lid, slit
POD_COLLAR_LEAN = 2.6                      # its ring sits this far ahead of the slot's middle: the sleeve leans to the tower there
POD_COLLAR_SCREW_Y = 20.5

# Seat of pan_tower on the pod lid: bolts and pins relative to the pan axis at
# DISPLAY_MAST_X. The display stays on the pod.
DOCK_BOLT_POS = [(-30.0, -30.0), (-30.0, 30.0), (30.0, -30.0), (30.0, 30.0)]  # 4x M3, rel dock centre
DOCK_DOWEL_POS = [(0.0, -34.0), (0.0, 34.0)]     # locating pins, rel dock centre
DOCK_DOWEL_D = (5.0, 6.0)                  # pin diameters, same order: two sizes so it only fits one way
DOCK_DOWEL_LEN = 12.0                      # steel pin length (bought)
DOCK_DOWEL_PROTRUDE = 4.5                  # pin length standing above the lid
DOCK_DOWEL_HOLE_DEPTH = 5.0                # blind hole in the tower
DOCK_DOWEL_SLIP = 0.2                      # diametral clearance of that hole (fit test)
DOCK_BOSS_D = 10.0                         # bosses under the lid for inserts and pins
DOCK_BOSS_DEPTH = 6.0                      # and how far they hang below the lid
DOCK_CABLE_SLOT_EDGE = 1.0                 # chamfer round its top and bottom edges: cables can touch them
