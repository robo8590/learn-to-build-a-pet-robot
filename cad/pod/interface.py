"""Everything the pod and the rover must agree on, and nothing else.

The pod reads its own numbers from here and nothing from rover/ or arm/. The rover
makes its plate from the same numbers. robot/check.py compares both sides, so a
change on one side alone is found.

World coordinates, in millimetres: X forward, Y left, Z up from the floor, X = Y = 0
in the middle of the rover's plates. Pod frame: x, y from the pod's centre, z from
its underside.
"""

from __future__ import annotations

# The plate the pod stands on. On a table SEAT_T does not matter: the four bolts stay out.
SEAT_Z = 132.0                             # top of the rover's upper plate above the floor
SEAT_T = 3.0                               # and its thickness: the pod's bolts are as long as this needs
POD_BASE_BOTTOM_Z = SEAT_Z

# The pod's box.
POD_BASE_L = 160.0              # X length
POD_BASE_W = 184.0              # Y width
POD_BASE_H = 70.0               # Z height: 56 without the voice board and the hub
POD_BASE_CENTRE_X = -40.0       # rover X centre (spans -120..+40, Y -92..+92)

# Bolts: four M4 from below. Posts, one M3 lid screw from above and one captive M4 nut near the bottom:
# (x, y, side the nut slides in from). The front middle one has no nut: it only
# holds the lid.
POD_POSTS = [(-72.0, -84.0, 1), (-72.0, 84.0, 1), (72.0, 84.0, -1), (72.0, -84.0, -1), (72.0, 0.0, 0)]
POD_BASE_BOLTS = [(POD_BASE_CENTRE_X + x, y) for x, y, _ in POD_POSTS if y]  # world; holes in the upper plate

# The opening in the pod's floor, straight below the lid's cable slot: the USB cable
# to the rover comes through it. The upper plate has a wider one below it.
DISPLAY_MAST_X = -45.0                     # pan axis X on the pod lid (75 from the pod's rear edge)
DOCK_CABLE_SLOT = (18.0, 32.0)             # lid cable slot (X, Y)
DOCK_CABLE_SLOT_DX = -57.0                 # slot centre X, rel dock centre (spans -66..-48; -71..-53 in the pod frame)
_x = DISPLAY_MAST_X - POD_BASE_CENTRE_X + DOCK_CABLE_SLOT_DX
POD_FLOOR_OPENING = (_x - DOCK_CABLE_SLOT[0] / 2.0, _x + DOCK_CABLE_SLOT[0] / 2.0, -DOCK_CABLE_SLOT[1] / 2.0, DOCK_CABLE_SLOT[1] / 2.0)     # pod frame: x0, x1, y0, y1

# The pod's charging lead: from the socket at the rover's front, under the upper
# plate, up through this slot and into the jack in the pod's rear wall.
CHARGE_LEAD_SLOT = (-134.0, 59.5, 24.0, 15.0)   # in the upper plate, under pod_charge_cap: X, Y, long, wide. The lead's plug passes
CHARGE_LEAD = (6.0, 10.0)                  # VERIFY: the pod's charging lead (example: Delock 83290): thickness, and across its straight plug
