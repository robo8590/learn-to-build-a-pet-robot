"""The Wi-Fi adapter and its mast."""

from __future__ import annotations


# USB Wi-Fi adapter: upright on a mast outside the right rear corner, antennas
# up, away from the aluminium plates, the display and the Pi's USB 3 sockets.
# Two printed parts: a bracket that stays on the pod, and a post that comes off
# with two screws, without opening the lid.
# Mast frame: r = away from the pan axis, t = across, z = above the pod's
# underside; r = t = 0 is the middle of the adapter.
WIFI_SIZE = (12.0, 42.0, 136.0)            # VERIFY: Comfast CF-922AC: thickness, width, length with antennas. The largest
                                           # published size; another source gives 11 x 37 x 79, probably folded
WIFI_BODY_L = 79.0                         # VERIFY: the part below the antennas; both straps go here
WIFI_MAST_XY = (-115.0, -140.0)            # middle of the adapter, pod frame: inside the wheels' outer faces
WIFI_MAST_Z = 110.0                        # underside of the adapter: 40 above the lid
WIFI_PLATE = (3.0, 46.6, 100.0, 176.0)     # behind the adapter: thickness, width, z0, z1
WIFI_LIP = (2.0, 3.0)                      # along both edges of the plate: width, height
WIFI_LEDGE = (3.0, 10.0, 24.0)             # under the adapter: thickness, reach, gap in the middle for its USB plug
WIFI_STRAP_Z = (122.0, 164.0)              # middle of each strap
WIFI_STRAP_NOTCH = (16.0, WIFI_LIP[0])      # notches in the plate's edges: height, depth: right through the lip, or a thin rest of it would break off
WIFI_POST = (-21.0, -23.3, 2.7, 12.0, 154.0)    # r of its inner face, t0, t1, z0, z1; it ends in a 45 degree slope
WIFI_POST_SCREW_Z = (18.0, 60.0)           # M3 through the post into the bracket, far apart to keep the pull on them low
WIFI_POST_HEAD = 5.0                       # depth of their counterbores
WIFI_TUBE = (6.5, 16.5, 2.0, 46.0, 107.0)  # the cable's room in front of the post: r of its front wall, t of its far side, wall, z0, z1
WIFI_TUBE_IN = 66.0                        # up to here its back is open beside the post: the cable comes in from the gutter
WIFI_GUTTER = (5.0, 19.0, 48.5, 65.5)      # channel beside the bracket's arm, from the wall to the post: t0, t1, floor, top
WIFI_SOCKET = (18.0, 10.0, 40.0)           # VERIFY: socket end of the USB extension: width, thickness, length
WIFI_FLANGE = (5.0, 10.0, 50.0)            # bracket on the pod's walls: thickness, z0, z1
WIFI_FLANGE_END = (-62.0, -79.0)           # it ends here: x on the right wall, y on the rear wall
WIFI_SIDE_SCREW = ((-72.0, 19.0), (-72.0, 33.0))   # x, z, on the right wall, into the corner post
WIFI_REAR_SCREW = ((-84.0, 26.0), (-84.0, 40.0))   # y, z, on the rear wall, into the same post
WIFI_NUT = (5.8, 2.8, 3.4)                 # pocket for a steel M3 nut behind each post screw, open to the side: across flats,
                                           # thickness, plastic in front of it. Nuts, as this joint is opened often
WIFI_ARM_W = 20.0                          # from the pod's corner to the post
WIFI_PAD_TOP = 68.0                        # top of the bracket's face for the post
WIFI_CHEEK = (3.0, 4.0, 0.3)               # beside the post, against twisting: thickness, how far they reach round it, gap
WIFI_CABLE_D = 4.5                         # VERIFY: the USB 2.0 extension, not bought
