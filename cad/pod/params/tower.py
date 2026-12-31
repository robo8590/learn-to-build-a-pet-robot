"""The STS3215 servo as a shape, and the pan joint in its tower."""

from __future__ import annotations


# STS3215 geometry for the pan and tilt joints. Sources: Waveshare ST3215 STEP
# model and Feetech's spec for the 12 V 30 kg.cm version (ST-3215-C018), which
# agree (docs/pod/details/vendor-data.md). VERIFY until checked on the real servo.
# Frame: a = from the shaft toward the body's long end; v = across the body;
# u = along the shaft, 0 at the case face on the idler side, + to the driven horn.
SERVO_BODY_A = (-10.11, 35.11)             # VERIFY: case along a
SERVO_BODY_HALF_V = 12.36                  # VERIFY: case half width
SERVO_BODY_U = (0.0, 31.55)                # VERIFY: case between the small recesses round the screw holes
SERVO_TOP_FACE = (8.0, 34.5, 12.0, 31.8)   # VERIFY: flat face on the driven side: a0, a1, half v, u (32.0 over LOW_FACE)
SERVO_TOP_BUMP = (9.0, 34.3, 7.0, 32.9)    # VERIFY: raised area, driven side: a0, a1, half v, top u
SERVO_LOW_BUMP = (17.4, 29.7, 9.2, -2.1)   # VERIFY: raised area, idler side: a0, a1, half v, bottom u
SERVO_LOW_FACE = (6.0, 34.5, 12.0, -0.2)   # VERIFY: low pad on the idler face: a0, a1, half v, u
SERVO_CENTRE_HEAD_D = 5.5                  # VERIFY: M3x6 screw that holds each driven horn on its shaft
SERVO_HORN_D = 19.95                       # VERIFY: both horns
SERVO_HORN_U = (32.5, 35.0)                # VERIFY: driven horn, inner and outer face
SERVO_IDLER_U = (-2.25, -0.05)             # VERIFY: idler horn, outer and inner face. It slides on the shaft end, so
                                           # its screws pull it out to the yoke. Its own centre screw is not used
SERVO_SHAFT_D = 6.0                        # VERIFY: shaft end, stands proud of the idler horn
SERVO_SHAFT_LOW_U = -2.7                   # VERIFY: shaft end on the idler side
SERVO_HORN_BC = 14.0                       # VERIFY: 4 threaded holes on this circle, both horns
SERVO_CASE_HOLES_LOW_A = (8.3, 32.75)      # VERIFY: case screw holes on the idler face
SERVO_CASE_HOLES_TOP_A = (8.3, 29.0)       # VERIFY: case screw holes on the driven face
SERVO_CASE_HOLES_V = 10.25                 # VERIFY: +/- across, both faces
SERVO_CASE_HOLE_DEPTH = 2.8                # VERIFY: usable depth (core 1.6, looks like M2 self-tapping)
SERVO_PLUG_A = (11.4, 16.4)                # VERIFY: connector recess, opens on the idler face
SERVO_PLUG_HALF_V = 10.0                   # VERIFY
SERVO_FIT = 0.2                            # gap between the case and a printed wall

# Pan joint. Heights are above the lid; the pan axis is the local origin.
PAN_BEARING = (40.0, 52.0, 7.0)            # 6808-2RS: bore, outside, width (standard size)
PAN_BEARING_SHOULDER_D = 42.0              # NSK 6808 abutment: inner-ring shoulder
PAN_BEARING_RIB_D = 50.0                   # NSK 6808 abutment: outer-ring shoulder, maximum bore
PAN_BEARING_SEAT_CLEAR = 0.1               # VERIFY: diametral, depends on the print service (fit test)
PAN_JOURNAL_CLEAR = 0.1                    # VERIFY: diametral, hub in the bearing bore (fit test)
PAN_BEARING_GAP = 10.0                     # between the bearings: rib outside, pan_spacer inside
PAN_SPACER_MID_D = 47.0                    # pan_spacer is thicker between its two 42 ends
PAN_SPACER_END_H = 1.5
PAN_SERVO_Z = 12.5                         # servo idler face; VERIFY: leaves 8.5 for plug and lead below the tray
PAN_TRAY_TOP_Z = PAN_SERVO_Z + SERVO_LOW_FACE[3]               # 12.3, the servo stands on its low pad
PAN_COUPLER_T = 4.0
PAN_COUPLER_CBORE = 1.0                    # so M3x6 passes 3 through the horn without touching the case
PAN_COUPLER_SCREW_R = 15.8                 # 3x M3 flat head, coupler to hub
PAN_COUPLER_BORE_D = 7.8                   # clears the servo's centre screw
PAN_HORN_TOP_Z = PAN_SERVO_Z + SERVO_HORN_U[1]                 # 47.5
PAN_BEARING_LOW_Z = PAN_HORN_TOP_Z + PAN_COUPLER_T             # 51.5
PAN_BEARING_TOP_Z = PAN_BEARING_LOW_Z + PAN_BEARING[2] + PAN_BEARING_GAP  # 68.5
PAN_TOWER_H = PAN_BEARING_TOP_Z + PAN_BEARING[2]               # 75.5

PAN_FLANGE = 80.0                          # tower flange, square
PAN_FLANGE_T = 6.0
PAN_TOWER_D = 62.0                         # bearing housing outside
PAN_CAVITY_D = 52.6                        # below the bearings; the lower bearing passes up through it
PAN_POCKET_X = 35.8                        # servo pocket front, inside
PAN_POCKET_HALF_Y = 13.2                   # servo pocket half width, inside
PAN_POCKET_TOP_Z = 47.0
PAN_POCKET_WALL = 4.0
PAN_LEAD_HALF_Y = 7.0                      # servo lead notch at the rear, open at the bottom
PAN_LEAD_TOP_Z = 9.0
PAN_CLAMP_X = -38.5                        # lower cable clamp: rear face (the cables lie on it)
PAN_CLAMP_HALF_Y = 11.0
PAN_CLAMP_Z = (6.0, 38.0)
PAN_CLAMP_STRAP_Z = (22.0, 34.0)           # VERIFY with the mock-up: strap slot, for a reusable strap 10 wide
PAN_CLAMP_STRAP_X = (-35.0, -31.8)         # strap slot depth
PAN_STOP_DEG = 112.0                       # hard stop, just past DISPLAY_PAN_MECH_DEG
PAN_STOP_HALF_DEG = 6.5                    # half width of the stop posts and of the hub lug, as an angle
PAN_STOP_R = (29.0, 35.0)                  # stop posts, radial
PAN_STOP_TOP_Z = 82.0
# The tray hangs from the tower on four lugs, screwed from below. The holes are
# oversize and shims fill the height gap, so tightening does not move a servo
# that has already been lined up with its horn screws.
PAN_TRAY_SCREW_R = 31.0
PAN_TRAY_SCREW_DEG = (55.0, -55.0, 125.0, -125.0)
PAN_TRAY_SCREW_CLEAR_D = 4.4
PAN_TRAY_LUG_HALF_W = 4.5
PAN_TRAY_LUG_Z = (4.0, 7.5)                # washer and screw head stay above the lid
PAN_TRAY_SHIM = 0.5                        # nominal gap above each lug, filled with shims
PAN_TRAY_LUG_GAP = 0.7                     # lug to its pocket, all round
PAN_TRAY_BOSS_WALL = 2.0                   # tower wall around each pocket
PAN_TRAY_GAP = 0.4                         # tray to tower elsewhere

PAN_TRAY_PLATE_T = 4.0                     # plate the servo stands on; open underneath
PAN_TRAY_SEAT = 3.5                        # material under each M2x6 head: 2.5 goes into the case
PAN_TRAY_CHANNEL_HALF_Y = 13.0
PAN_TRAY_BOTTOM_Z = 0.5                    # so the tray never lifts the tower off the lid

PAN_HUB_BORE_D = 23.8                      # access to the four horn screws from above
PAN_HUB_CLAMP_GAP = 0.3                    # hub ends this short of the lower ring, so the screws clamp the rings
PAN_HUB_COLLAR_H = 1.0
PAN_HUB_FLANGE_D = 56.0
PAN_HUB_FLANGE_T = 7.0
PAN_HUB_LUG_R = 32.5
PAN_HUB_TOP_Z = PAN_TOWER_H + PAN_HUB_COLLAR_H + PAN_HUB_FLANGE_T         # 83.5
MAST_BOLT_POS = [(0.0, -22.0), (0.0, 22.0), (-16.0, -16.0), (-16.0, 16.0)]  # hub to mast, 4x M3
