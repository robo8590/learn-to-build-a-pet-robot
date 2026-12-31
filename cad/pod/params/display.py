"""The display panel, its housing, and the cover over its plugs."""

from __future__ import annotations


DISPLAY_HOUSING_W = 177.0                  # across (Y), +/-88.5; display_cable_cover stands out further at +Y
DISPLAY_HOUSING_H = 132.0                  # height (Z)
DISPLAY_HOUSING_DEPTH = 22.0               # slimmed depth (X): panel + cable gap + VESA back
DISPLAY_HOUSING_WALL_T = 3.0               # bezel / rear cover thickness

# Inside the housing. Frame of the display: y across; u up from the tilt axis,
# which is also the middle of the housing and of the display's board; d = depth
# behind the glass front. Display sizes are further down (DISPLAY_*).
HOUSING_CORNER_R = 5.0                     # outside corners
HOUSING_GLASS_GAP = 1.2                    # all round the glass: also takes DISPLAY_GLASS_MAX sitting off centre
HOUSING_GLASS_SPARE = 0.2                  # least left per side in that case, for print tolerance
BACK_LABELS = (("HDMI", 36.3), ("USB", 17.1), ("5V", 2.6))     # engraved beside the sockets: text, u
BACK_LABEL_Y = 82.0                        # middle of the text
BACK_LABEL_SIZE = (3.8, 0.4)               # height, depth
HOUSING_EAR_BOSS_D = 8.0                   # four posts behind the bezel that carry the display by its ears
HOUSING_EAR_SKIN = 1.5                     # left in front of each M2.5 insert (4 long at most); press them with the bezel on a
                                           # flat metal plate
HOUSING_EAR_SHIM = 0.3                     # nominal washer under each ear
HOUSING_BACK_SCREW = ((-69.0, 60.0), (0.0, 60.0), (69.0, 60.0), (-69.0, -60.0), (0.0, -60.0), (69.0, -60.0))   # y, u
HOUSING_BACK_BOSS_D = 7.6
HOUSING_RAIL_Y = (-60.0, -22.0, 22.0, 60.0)    # M3 inserts in the top edge, for the camera rail (round 4)
HOUSING_RAIL_D = 11.0                      # their depth behind the glass front
HOUSING_RAIL_BOSS = (9.0, 15.5)            # block round each: width, last depth; it stands on the bezel
HOUSING_SIDE_NOTCH = (-5.5, 57.0, 4.5)     # +Y wall is open here for the plugs: u0, u1, first depth
HOUSING_BUTTON_HOLE = (8.0, 6.5, 13.0)     # one hole per button in the -Y wall: width, first and last depth
HOUSING_VENT = (3.0, 10.0)                 # slots in the bottom edge: width, spacing
HOUSING_VENT_Y = (-50.0, -40.0, -30.0, -20.0, -10.0, 10.0, 20.0, 30.0, 40.0, 50.0)
HOUSING_VENT_D = (7.0, 16.0)
BACK_RIB = (3.0, 3.0)                      # stiffening ribs inside the back: width, height
BACK_RIB_Y = 80.0                          # level ribs end here, both sides: free of the HDMI plug
BACK_RIB_U = 62.0                          # upright ribs end here, top and bottom
BACK_VENT_Y = (50.0, 56.0, 62.0, 68.0, 74.0)   # slots in the back, both sides
BACK_VENT_U = ((-33.0, -16.0), (16.0, 33.0))
BACK_VENT_W = 3.0
BACK_TIE = ((76.0,), 10.5, 2.5, 5.0)       # slots for a tie round the sleeve, right before the cable cover: y of the pair, inner edge +/-u, height, width

# Cable bay on the +Y side: display_cable_cover over the plugs. The HDMI plug
# must be straight: an angled one hits the housing or its back.
BAY_U = (-16.0, 66.0)                      # outside
BAY_D = (2.5, 31.0)                        # outside; behind the housing it is open toward the middle for the cables
BAY_Y1 = 116.0                             # outside
BAY_WALL = 2.0
BAY_GAP = 0.2                              # to the housing
BAY_SCREW_Y = 93.0
BAY_SCREW_U = (-9.3, 59.5)                 # lugs on the housing, M3 inserts from behind
BAY_LUG_HALF = 3.8
BAY_SLEEVE = (30.5, 2.2, 13.8)             # where the cable sleeve enters: depth, u, bore. A small rounded inlet, part of this cover
BAY_INLET = (8.0, 39.3, 97.0)              # that inlet: half height, last depth, y where it slopes back to the cover
BAY_HEAD_D = 26.0                          # screw head seats at this depth, sunk in the cover
PLUG_HDMI = (22.0, 12.0, 28.0)             # VERIFY: room for the HDMI plug and its sleeve: along u, depth, beyond the socket
PLUG_USB = (11.5, 8.0, 15.0)               # VERIFY: the same for each angled micro-USB plug

# --------------------------------------------------------------------------
# Display (docs/pod/details/display.md): Waveshare 7inch HDMI LCD (H), no case.
# Vendor drawing numbers (Exterior-Size diagram + FAQ), all VERIFY on the
# sample -- Waveshare revises the PCB (the sample will be Rev4.x).
# Placement: landscape, vertical, inside the slim VESA display housing
# carried by the 7th STS3215 tilt motor ahead of SO-ARM101 Rotation_Pitch.
# --------------------------------------------------------------------------
DISPLAY_PANEL_W = 164.9     # VERIFY: overall across (Y) incl. mounting ears
DISPLAY_PANEL_H = 124.27    # VERIFY: overall height (Z) incl. ears
DISPLAY_BODY_W = 148.9      # VERIFY: panel/PCB body across, ears excluded
DISPLAY_BODY_H = 106.96     # VERIFY: panel body height, ears excluded
DISPLAY_HOLE_PITCH_Y = 156.9   # VERIFY: mounting holes across
DISPLAY_HOLE_PITCH_Z = 114.96  # VERIFY: mounting holes vertical
DISPLAY_HOLE_D = 3.2        # VERIFY: ear holes
# From the vendor's STEP model, in the display frame above: y, u, d.
DISPLAY_GLASS = (164.2, 99.0, 4.3)     # VERIFY with calipers: the vendor's model; the user measured 165 x 100 by hand
DISPLAY_GLASS_MAX = (165.0, 100.0)     # must also fit
DISPLAY_GLASS_OFF = 0.75               # VERIFY: how far off centre the glass may sit on its board (from the vendor's photo)
DISPLAY_GLASS_U = 1.6       # VERIFY: glass centre above the board's centre
DISPLAY_EAR_D = 6.1         # VERIFY: front of the board and its ears
DISPLAY_BOARD_T = 1.6       # VERIFY
DISPLAY_EAR_W = 8.0         # VERIFY: each corner ear, across
DISPLAY_HDMI = (72.2, 83.3, 28.8, 43.9, 8.4, 14.0)     # VERIFY: y0, y1, u0, u1, d0, d1
DISPLAY_USB = ((2.6, 77.0, 82.5), (17.1, 77.0, 82.5))  # VERIFY: power, touch: u centre, y0, y1
DISPLAY_USB_SIZE = (7.4, 7.7, 10.6)                    # VERIFY: width, d0, d1
DISPLAY_BUTTON_U = (26.0, 13.0, 0.0, -13.0, -26.0)     # VERIFY: Power, Menu, Up, Down, Exit; on the -Y edge
DISPLAY_BUTTON = (3.3, 7.0, 11.6)                      # VERIFY: across, along u, d1
DISPLAY_BACK_PARTS = (                                 # VERIFY: other parts behind the board: y0, y1, u0, u1, d1
    (70.4, 84.5, -17.6, -11.1, 12.7), (75.0, 82.5, -39.7, -28.5, 11.1), (41.0, 45.7, -42.0, -32.0, 13.7),
    (18.5, 32.2, 13.9, 33.7, 9.5), (-15.5, 15.2, -12.8, -7.6, 9.5))
DISPLAY_ACTIVE_W = 152.0    # VERIFY: active area across (from 7" diagonal)
DISPLAY_ACTIVE_H = 89.0     # VERIFY: active area vertical
DISPLAY_T = 6.88            # VERIFY: screen+TP+PCB thickness (vendor FAQ)
DISPLAY_MASS_G = 230.0      # weighed by the user, twice, without cables
DISPLAY_LOAD_MASS_G = 397.0 # the shop's figure (probably with its packaging); loads use it to stay on the safe side
DISPLAY_CURRENT_A = 0.85    # VERIFY: vendor FAQ 750-850 mA at 5 V
