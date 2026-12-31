"""The mast that turns with the display, its tilt servo, and the yoke behind the display."""

from __future__ import annotations


# Rotating mast with the tilt-servo cradle. x from the pan axis, z above the
# lid, except values marked "rel tilt axis".
MAST_FOOT_T = 6.0
MAST_POST_HALF_Y = 10.0
MAST_CABLE_FACE = ((-25.0, 100.0), (2.0, 153.0))  # rear face, bottom and top: the cables lie on it, leaning
                                           # toward the pan axis so that panning mostly twists them
MAST_POST_XZ = [(-14.0, 86.0), (14.0, 86.0), (16.0, 132.0), (33.0, 154.0), (5.5, 154.0),
                MAST_CABLE_FACE[1], MAST_CABLE_FACE[0], (-15.0, 90.0)]  # side outline of the post
MAST_TILT_Y0 = -16.4                       # Y of the tilt servo's idler face: puts the two horns either side of Y=0
MAST_CRADLE_WALL = 4.0
MAST_CRADLE_FLOOR_X = 33.0                 # floor reaches this far forward under the servo
MAST_CRADLE_ROOF_X = 20.0                  # roof and driven-side cheek end
MAST_CRADLE_IDLER_X = 14.9                 # idler-side cheek end (servo's raised area starts at 15.3)
MAST_CRADLE_SEAT = 3.3                     # material under each M2x6 head: 2.5 goes into the case
# Tilt stops: blocks whose faces lie on the back of vesa_bracket's plate when
# the display reaches DISPLAY_TILT_STOP_DEG. Heights are on that plate, from the
# tilt axis; at about 40 a stalled servo pushes with some 75 N.
MAST_STOP_UP = (35.0, 45.0)                # looking up: two columns on the cradle roof, plate heights they touch
MAST_STOP_UP_Y = ((-20.8, -12.8), (11.6, 19.6))    # one over each cheek
MAST_STOP_DOWN = (-34.0, -45.0)            # looking down: nose on the front of the post, as wide as the post
MAST_CLAMP_Z = 132.0                       # VERIFY with the mock-up: upper cable clamp: middle of its strap slot, on that face
MAST_CLAMP_STRAP = (12.0, 3.2)             # strap slot (along the face, thickness) through the post
MAST_CLAMP_STRAP_IN = 3.5                  # material between the slot and the face
# round it inside the cover is thicker than the hole and takes the pull

# VESA 75x75 mount + slim 7-inch display housing (no Pi/UPS/bucks inside)
VESA_PITCH = 75.0                          # standard 75x75 mm VESA hole pattern
VESA_HOLE_D = 4.5                          # M4 clearance, in vesa_bracket
VESA_INSERT_SKIN = 1.0                     # pressed in from inside against this, so the screw cannot pull it out
VESA_BOSS = (10.0, 4.0)                    # inside the back: diameter, height
VESA_BRACKET_W = 90.0                      # printed VESA flange (Y)
VESA_BRACKET_H = 90.0                      # printed VESA flange (Z)
VESA_BRACKET_T = 4.0                       # plate thickness (X)
VESA_STANDOFF_DX = 24.0                    # housing rear face ahead of tilt axis
YOKE_ARM_T = 6.0                           # vesa_bracket arms, outside both servo horns
YOKE_ARM_R = 11.0                          # arm half height and rounded end about the tilt axis
YOKE_SEAT = 3.0                            # material under each driven-horn screw head (M3x6 passes 3 through)
YOKE_SEAT_IDLER = 4.0                      # the idler horn is thinner and the case is right behind it
YOKE_IDLER_GAP = 0.2                       # so the yoke slides over both horns
YOKE_GROOVE = (6.8, 1.5)                   # idler arm, inside groove (height, depth): slides past the shaft end
YOKE_CENTRE_HOLE_D = 6.2                   # driven arm: the horn's centre screw goes in after the yoke
YOKE_GUSSET = 8.0                          # arm to plate, outside
YOKE_NOTCH_Y = 27.0                        # cable notch in the plate, open at the +Y edge
YOKE_NOTCH_HALF_Z = 10.0
