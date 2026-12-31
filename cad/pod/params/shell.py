"""The pod's shell: walls, posts, openings, charging jack, switch and the cap behind them."""

from __future__ import annotations

POD_SHELL_T = 3.0               # PETG shell: walls and floor
POD_LID_T = 4.0                 # PETG lid
POD_POST_D = 12.0
POD_NUT_Z = 5.0                            # underside of the nut: this much plastic carries the bolt
POD_BOLT_ROOM_Z = 16.0                     # bolt end may reach this height

# Lid: sits on the walls, a lip inside them, ribs between dock and posts.
POD_LIP_GAP = 0.3                          # VERIFY (fit test): lip to wall, all round
POD_LIP = (2.0, 4.0)                       # lip thickness and depth
POD_RIB = (5.0, 6.0)                       # rib width and depth
POD_LID_RIBS = [                           # (x0, y0, x1, y1), pod frame
    (-33.5, -74.0, -33.5, 87.5), (25.0, -74.0, 25.0, 87.5),   # those that reach a wall end in the lip
    (-75.5, -30.0, 75.5, -30.0), (-75.5, 30.0, 75.5, 30.0), (25.0, 0.0, 64.0, 0.0),
    (-33.5, -30.0, -65.0, -77.0), (-62.0, 30.0, -62.0, 87.5),
    (25.0, -30.0, 65.0, -77.0), (25.0, 30.0, 65.0, 77.0),
]
POD_LID_EDGE = 1.0                         # chamfer round the lid's top edge, the same as on the microphone head
POD_CORNER_R = 4.0                         # upright outside corners of shell and lid

# Openings in the shell.
POD_WALL_SLOT = (4.0, 9.0)                 # air slots: width, spacing
POD_VENTS = [                              # (wall, first centre, count, z0, z1)
    ("front", -57.0, 5, 31.0, 57.0),       # cool air in, above the Pi's boards, and under pod_hub_holder
    ("right", -16.0, 9, 10.0, 28.0),       # the cooler's warm air out, below them, round the corner from the intake
    ("left", 14.0, 6, 10.0, 34.0),         # cool air in for the UPS and the converter, at the front, away from the microphones
]
POD_WIFI_SLOT = (-60.5, 6.0, 50.0)         # right wall, beside the corner post, behind the mast's bracket: x, width, z0. Open to
                                           # the top, so the cable is laid in with its plugs on; the lid closes it. A bit of foam fills the rest
POD_SPEAKER_GRILLE = (3.0, 7.0, 8, 4)      # hole, spacing, columns, rows

# Charging jack: in the rear wall, a push from the rover's own lead. Switch: in
# the left wall. Both screw straight into the 3 thick walls.
POD_JACK = (59.5, 28.0, 8.2)               # y, z, hole of the DC5521 charging jack (user, by hand: body 8, rim 10, 8 long behind it)
POD_SWITCH = (-55.5, 33.0, 12.2)           # x, z, hole of the push-button switch (user, by hand: body 12, rim 14, 16 long)
POD_JACK_BODY = (8.0, 10.0)                # the same measurement: what passes the hole, and the rim that must not
POD_SWITCH_BODY = (12.0, 14.0)
POD_JACK_NUT = 14.5                        # VERIFY: flat room round the hole for the jack's nut
CHARGE_ANGLE = (20.0, 11.0, 6.0, 20.0)     # VERIFY: angled 5.5/2.1 adapter in the jack: out from the wall, wide, up and down from the hole
CHARGE_CAP = (26.0, 20.0, 40.0, 2.0)       # printed cap over it: out from the wall, wide, height, wall
CHARGE_CAP_SCREW_Z = 45.0                  # one M3 above it
CHARGE_CAP_PAD = (9.0, 4.0)                # insert pad inside the wall: size, extra thickness
