"""Single source of truth for the chassis dimensions.

All values in millimetres. Numbers taken from a vendor datasheet are marked
with their source; numbers that must be checked against a real part are marked
VERIFY. Change a VERIFY value here and every drawing, DXF and STEP file
re-renders from the new number.

Geometry conventions
--------------------
    X  forward (+) / backward (-)
    Y  left (+) / right (-)
    Z  up (+)
    Z = 0 is the floor.

Mounting style: each 37 mm L-bracket has its foot bolted to the *underside* of
the base plate and hangs downward, so the motors sit below the deck and the
wheels reach the floor. That is why the deck sits above the wheel axle
(`BASE_Z` = axle + 27 mm) instead of below it.
"""

# --------------------------------------------------------------------------
# Motor: GB37-520 12V 333RPM, Hall AB encoder, 6 mm shaft
# --------------------------------------------------------------------------
MOTOR_DIA = 37.0             # hshop spec
MOTOR_GEARBOX_LEN = 22.0     # hshop spec
MOTOR_LEN = 95.0             # VERIFY: total length, encoder cover included
MOTOR_SHAFT_DIA = 6.0        # hshop spec
MOTOR_SHAFT_LEN = 17.0       # VERIFY: usable shaft outside the gearbox face
MOTOR_AXLE_FROM_FOOT = 27.0  # which hole row of the bracket the motor uses

# --------------------------------------------------------------------------
# Bracket: 37 mm L-bracket, 3 mm steel
# --------------------------------------------------------------------------
BRACKET_T = 3.0              # hshop spec: material thickness
BRACKET_FOOT_W = 40.0        # hshop spec: foot width  (along X)
BRACKET_FOOT_L = 42.5        # hshop spec: foot length (along Y, inboard)
BRACKET_FOOT_HOLE_DX = 30.0  # hshop spec: hole pitch along X
BRACKET_FOOT_HOLE_DY = 24.0  # hshop spec: hole pitch along Y
BRACKET_FOOT_HOLE_D = 3.5    # hshop spec
BRACKET_FACE_H = 47.0        # hshop spec: vertical face height

# --------------------------------------------------------------------------
# Wheel: 80 mm mecanum, hexagonal bore
# --------------------------------------------------------------------------
WHEEL_DIA = 80.0             # hshop spec
WHEEL_WIDTH = 37.4           # hshop drawing on the wheel page: 37.40 overall.
                             # (Was a guessed 40.0 VERIFY; confirm on the sample.)
WHEEL_BORE_HEX = 6.7         # hshop spec + drawing: hex bore, not round
COUPLING_LEN = 18.0          # hshop 12x18 hex coupling listing: 18 mm long,
                             # 12 mm hex, 6 mm bore (confirm seating on sample)

# Mecanum X-configuration (HARDWARE.md 8.1): which handedness goes where.
# Key is (sx, sy): sx=+1 front / -1 rear, sy=+1 left / -1 right.
# Swapping a side makes the robot spin instead of strafe, so the templates
# print this at every wheel -- do not rely on remembering it.
WHEEL_HAND = {
    (1, 1): "L",    # FL
    (1, -1): "R",   # FR
    (-1, 1): "R",   # RL
    (-1, -1): "L",  # RR
}
WHEEL_LABEL = {
    (1, 1): "FL", (-1, 1): "RL", (1, -1): "FR", (-1, -1): "RR",
}

# --------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------
WHEELBASE = 220.0   # front axle to rear axle
TRACK = 280.0       # left wheel plane to right wheel plane

PLATE_L = 300.0     # base plate, X
PLATE_W = 236.0     # base plate, Y
PLATE_T = 2.0       # base plate thickness
PLATE_MATERIAL = "aluminium 5052"

UPPER_L = 300.0     # upper plate, X
UPPER_W = 236.0     # upper plate, Y
UPPER_T = 3.0       # upper plate thickness
UPPER_MATERIAL = "aluminium 5052"
UPPER_MATERIAL_NOTE = "3 mm plate: carries the arm reaction and the pan-tilt"

DECK_GAP = 60.0     # standoff length between the two decks
CORNER_R = 20.0     # corner radius of both plates

# --------------------------------------------------------------------------
# Frame features
# --------------------------------------------------------------------------
STANDOFF_HOLE_D = 3.4       # M3 clearance
STANDOFF_POS = [(140.0, 100.0), (140.0, -100.0), (-140.0, 100.0), (-140.0, -100.0)]

GRID_PITCH = 20.0           # bolt-down grid for adapters
GRID_HOLE_D = 3.4           # M3 clearance
GRID_X = [-80.0, -40.0, 0.0, 40.0, 80.0]
GRID_Y = [-80.0, -60.0, -40.0, -20.0, 0.0, 20.0, 40.0, 60.0, 80.0]

UPPER_GRID_X = [-100.0, -60.0, -20.0, 20.0, 60.0, 100.0]
UPPER_GRID_Y = [-80.0, -40.0, 0.0, 40.0, 80.0]

CABLE_HOLE_D = 24.0
CABLE_HOLE_POS = [(50.0, -50.0), (-50.0, 50.0)]     # base plate
UPPER_CABLE_HOLE_POS = [(50.0, 50.0)]      # in the gap between pod and arm base: hub cable and the arm's two leads

MOTOR_SLOT_L = 8.0              # fore/aft squaring adjustment, ±4 mm
MOTOR_WIRE_SLOT = (22.0, 10.0)  # oval cable pass, just inboard of the motor
MOTOR_WIRE_SLOT_Y = 8.0         # centre offset from the centreline

# (Legacy 2D lidar + mast removed: camera-only navigation; the freed rear
# deck carries the relocated pod_base and the display mast.)

# --------------------------------------------------------------------------
# Pod base stand + SO-ARM101 + decoupled display mast (HARDWARE.md 9.5/9.6)
#
# Layout (front = +X):
#   1. `pod_base`: printable PETG stand (160 x 184 x 56 mm) at the BACK of
#      the upper deck, housing Pi 5 (+ NVMe + active cooler), UPS Module 3S
#      (direct 5V/5A and 12V 3S, no bucks), 1x speaker + amp, INMP441 mic,
#      and the Waveshare Bus Servo Adapter (A). Four M4 bolts from below
#      (POD_BASE_BOLTS).
#   2. Display module, bolted to the pod lid: `pan_tower` holds two ball
#      bearings and the ID8 pan servo, `pan_hub` turns in the bearings and
#      carries `display_mast` with the ID7 tilt servo, so the display can
#      face the user while talking. DECOUPLED from the arm: panning/
#      tilting it never moves the arm and the parked arm folds below it.
#   3. `so101_*`: detachable SO-ARM101 follower, bolted straight on the upper
#      plate in front of the pod and to the left of the middle (full robot), or
#      on `arm_lid_adapter` on the pod lid, instead of the display (table mode;
#      only on the table foot, or it tips).
#   4. `depth_camera_display` on `display_top_rail`: one camera for depth and
#      colour, the Orbbec Gemini 2.
#   5. `wrist_camera`: small RGB module on the SO-ARM101 gripper.
# --------------------------------------------------------------------------
POD_BASE_L = 160.0              # X length
POD_BASE_W = 184.0              # Y width
POD_BASE_H = 56.0               # Z height
POD_SHELL_T = 3.0               # PETG shell: walls and floor
POD_LID_T = 4.0                 # PETG lid
POD_BASE_CENTRE_X = -40.0       # rover X centre (spans -120..+40, Y -92..+92)

# --------------------------------------------------------------------------
# Inside the pod. Pod frame: x, y from the pod's centre, z from its underside,
# +X front, +Y left. The Pi stands at the right with its USB sockets to the
# rear and its HDMI side to the middle; the UPS stands at the left with its
# four sockets to the front; the servo adapter is in the lane between them.
# --------------------------------------------------------------------------
# Posts, one M3 lid screw from above and one captive M4 nut near the bottom:
# (x, y, side the nut slides in from). The rover uses the four corners only,
# because its own UPS leaves no room for a spanner under the front middle one.
# The table foot uses all five.
POD_POSTS = [(-72.0, -84.0, 1), (-72.0, 84.0, 1), (72.0, 84.0, -1), (72.0, -84.0, -1), (72.0, 0.0, -1)]
POD_POST_D = 12.0
POD_BASE_BOLTS = [(POD_BASE_CENTRE_X + x, y) for x, y, _ in POD_POSTS if y]  # world; holes in the upper plate
M4_CLEAR_D = 4.5                           # M4 clearance hole
M4_NUT = (7.3, 3.6)                        # pocket for a M4 nut, 7 across flats and 3.2 thick
POD_NUT_Z = 5.0                            # underside of the nut: this much plastic carries the bolt
POD_BOLT_ROOM_Z = 16.0                     # bolt end may reach this height

# Lid: sits on the walls, a lip inside them, ribs between dock and posts.
POD_LIP_GAP = 0.3                          # VERIFY (fit test): lip to wall, all round
POD_LIP = (2.0, 4.0)                       # lip thickness and depth
POD_RIB = (5.0, 8.0)                       # rib width and depth
POD_LID_RIBS = [                           # (x0, y0, x1, y1), pod frame
    (-35.0, -74.0, -35.0, 87.5), (25.0, -74.0, 25.0, 87.5),   # those that reach a wall end in the lip
    (-75.5, -30.0, 75.5, -30.0), (-75.5, 30.0, 75.5, 30.0), (25.0, 0.0, 64.0, 0.0),
    (-35.0, -30.0, -65.0, -77.0), (-35.0, 30.0, -65.0, 77.0),
    (25.0, -30.0, 65.0, -77.0), (25.0, 30.0, 65.0, 77.0),
]
POD_CORNER_R = 4.0                         # upright outside corners of shell and lid
BED_CHAMFER = 0.5                          # on holes that open on the print bed

# Boards. `LOCAL` is the centre, z heights are above the pod's underside.
M25_INSERT_D = 3.5                         # VERIFY: hole for a M2.5 heat-set insert (follow the insert bought)
M25_INSERT_DEPTH = 5.5                     # VERIFY: hole depth for a 4 mm insert
M2_PILOT_D = 1.6                           # VERIFY (fit test): M2 self-tapping screw into PETG
POD_BOARD_T = 1.6
POD_BOSS_D = 7.0
M25_CLEAR_D = 2.9
M25_CSK_D = 5.2                            # countersink mouth for a M2.5 flat head (4.7 wide, 90 degrees)
POD_PI5_STANDOFF = 6.0                     # M2.5 male-female, 6 body + 6 thread: up through the Pi into the brass spacers
POD_PI5_Z = POD_SHELL_T + POD_PI5_STANDOFF # underside of the Pi; its solder joints reach 2 below that
POD_PI5_SPACER = 17.0                      # VERIFY +/-0.5 (user: about 17): Waveshare's brass spacers between the Pi and the M.2 board on top
                                           # (the board must clear the 15.6 high USB sockets)
POD_PI5_SIZE = (85.0, 56.0, 2 * POD_BOARD_T + POD_PI5_SPACER + 7.0)   # up to the M.2 board's power socket. The user's
                                           # 90 x 58 x 30 adds the overhangs and what sticks out below
POD_PI5_LOCAL = (21.5, -58.0)
POD_PI5_HOLES = (58.0, 49.0)               # both boards; hole centres 3.5 from the front end and long edges
POD_PI5_COOLER = (63.5, 42.5, 13.7)        # Raspberry Pi's cooler; the user's own fits under the M.2 board as well
POD_UPS_SIZE = (93.0, 60.0, 24.0)          # Waveshare UPS Module 3S without its acrylic panels (user: 24, drawing: 23.1)
POD_UPS_STANDOFF = 25.0                    # M2.5 male-female, 25 body + 6 thread: hold the board down and the cover up
POD_UPS_COVER_T = 2.0                      # printed plate over the bare cells
POD_UPS_LOCAL = (-29.5, 47.0)
POD_UPS_Z = 9.0                            # VERIFY: 6 free below it for the parts on its underside
POD_UPS_HOLES = (86.0, 46.0)
SERVO_ADAPTER_SIZE = (33.0, 42.0, 14.6)    # Waveshare Bus Servo Adapter (A), standing 42 along Y
SERVO_ADAPTER_LOCAL = (-19.5, -6.0)        # power edge to the front, servo sockets to the rear. Along +Y: jack, screw terminal, USB-C
SERVO_ADAPTER_Z = 6.0                      # underside of the board; 2 of parts hang below it
SERVO_ADAPTER_HOLES = (28.0, 37.0)
SERVO_ADAPTER_BOSS_D = 5.0                 # slim: the barrel jack's legs are 2.7 from the hole centre
AUDIO_AMP_SIZE = (22.0, 20.0, 16.0)        # room for the MAX98357A board (user: 20 x 18) in heat-shrink, on foam tape;
                                           # the height is for its terminal block and pins
AUDIO_AMP_LOCAL = (36.0, 31.0)
SPEAKER_L = 70.0                           # shop drawing: along Y
SPEAKER_W = 31.0                           # shop drawing: height, it stands on its long edge
SPEAKER_T = 16.65                          # shop drawing: depth
SPEAKER_HOLES = (64.5, 25.0)               # user: 64 to 65 x 25; shop drawing, scaled: 64 x 25. The 4.2 holes allow 0.6 each way
SPEAKER_FLANGE = (1.7, 1.0)                # corner thickness, and how far the corners sit behind the front face
SPEAKER_GAP = 4.0                          # foam ring between speaker and wall
SPEAKER_Z = 9.0                            # so a driver for the lower screws passes over the board bosses
POD_SPEAKER_LOCAL = (POD_BASE_L / 2.0 - POD_SHELL_T - SPEAKER_GAP - SPEAKER_T / 2.0, 42.0)
SPEAKER_PAD_D = 8.0                        # insert pads on the front wall
MIC_MODULE = (18.0, 18.0, 3.6)             # INMP441 round board (user: 18 across, 1.0 thick), a foam ring squeezed to 1.4 and
                                           # MIC_STEP. The sound hole and the solder feet, 1.5 proud, face the wall
MIC_STEP = (8.0, 1.2)                      # round the sound hole: outside, height. The foam ring (8 / 4, 2 thick) lies on it
MIC_RING = (18.8, 23.6, MIC_MODULE[2])     # printed pocket behind the wall: inside, outside, length
MIC_CAP_T = 2.0                            # pod_mic_cap: presses the rim between the two rows of pins
MIC_CAP_TAB = (5.0, 1.2)                   # its two tabs: width, reach over the rim; a capacitor starts 2.2 in from it (photo)
MIC_CAP_SCREW = 14.6                       # screws above and below the middle
POD_MIC_LOCAL = (POD_BASE_L / 2.0 - POD_SHELL_T - MIC_MODULE[2] / 2.0, -18.5)
POD_MIC_Z = 19.0                           # underside
POD_MIC_HOLE_D = 4.0

# Openings in the shell.
POD_WALL_SLOT = (4.0, 9.0)                 # air slots: width, spacing
POD_VENTS = [                              # (wall, first centre, count, z0, z1)
    ("right", -16.0, 9, 10.0, 42.0), ("rear", -74.0, 2, 24.0, 44.0),
    ("rear", 25.0, 6, 10.0, 36.0), ("left", -62.0, 8, 10.0, 36.0),
]
POD_REAR_NOTCH = (-52.0, -30.0, 36.0)      # y0, y1, z0: cables out at the rear, closed on top by the lid
POD_SPEAKER_GRILLE = (3.0, 7.0, 8, 4)      # hole, spacing, columns, rows

# Small fixed 5 V converter for the display, on foam tape. Not bought yet.
POD_BUCK_SIZE = (22.0, 17.0, 8.0)          # VERIFY: a listed MP1584 board, 5 V fixed, is 22 x 17 x 4; the rest is tape and wires
POD_BUCK_LOCAL = (45.0, 50.0)

# USB Wi-Fi adapter: upright on a mast outside the right rear corner, antennas
# up, away from the aluminium plates, the display and the Pi's USB 3 sockets.
# Two printed parts: a bracket that stays on the pod, and a post that comes off
# with two screws, without opening the lid. With the arm on the pod, the post
# stands in wifi_table_foot instead, on a USB extension, out of the arm's reach.
# Mast frame: r = away from the pan axis, t = across, z = above the pod's
# underside; r = t = 0 is the middle of the adapter.
WIFI_SIZE = (12.0, 42.0, 136.0)            # VERIFY: Comfast CF-922AC: thickness, width, length with antennas. The largest
                                           # published size; another source gives 11 x 37 x 79, probably folded
WIFI_BODY_L = 79.0                         # VERIFY: the part below the antennas; both straps go here
WIFI_MAST_XY = (-115.0, -140.0)            # middle of the adapter, pod frame: inside the wheels' outer faces
WIFI_MAST_Z = 110.0                        # underside of the adapter: 54 above the lid
WIFI_PLATE = (3.0, 46.6, 100.0, 176.0)     # behind the adapter: thickness, width, z0, z1
WIFI_LIP = (2.0, 3.0)                      # along both edges of the plate: width, height
WIFI_LEDGE = (3.0, 10.0, 24.0)             # under the adapter: thickness, reach, gap in the middle for its USB plug
WIFI_STRAP_Z = (122.0, 164.0)              # middle of each strap
WIFI_STRAP_NOTCH = (16.0, 1.5)             # notches in the plate's edges: height, depth
WIFI_POST = (-21.0, -23.3, 2.7, 12.0, 154.0)    # r of its inner face, t0, t1, z0, z1; it ends in a 45 degree slope
WIFI_POST_SCREW_Z = (18.0, 60.0)           # M3 through the post into the bracket, far apart to keep the pull on them low
WIFI_POST_HEAD = 5.0                       # depth of their counterbores
WIFI_CABLE_SLOT = ((40.0, 86.0), 11.0)     # through the post, for 10 wide straps round the USB lead and its socket: z, height
WIFI_FLANGE = (5.0, 10.0, 50.0)            # bracket on the pod's walls: thickness, z0, z1
WIFI_FLANGE_END = (-62.0, -79.0)           # it ends here: x on the right wall, y on the rear wall
WIFI_SIDE_SCREW = ((-72.0, 19.0), (-72.0, 33.0))   # x, z, on the right wall, into the corner post
WIFI_REAR_SCREW = ((-84.0, 26.0), (-84.0, 40.0))   # y, z, on the rear wall, into the same post
WIFI_NUT = (5.8, 2.8, 3.4)                 # pocket for a steel M3 nut behind each post screw, open to the side: across flats,
                                           # thickness, plastic in front of it. Nuts, as this joint is opened often
WIFI_FOOT = (-70.0, 50.0, -65.0, 45.0, 6.0)    # wifi_table_foot: r0, r1, t0, t1, thickness of its plate
WIFI_ARM_W = 20.0                          # from the pod's corner to the post
WIFI_PAD_TOP = 68.0                        # top of the bracket's face for the post
WIFI_CHEEK = (3.0, 4.0, 0.3)               # beside the post, against twisting: thickness, how far they reach round it, gap

# Charge jack and switch sit in a plate screwed over a window in the left
# wall, so their sizes change only that small part.
POD_PANEL_WINDOW = (18.0, 56.0, 8.0, 44.0) # x0, x1, z0, z1
POD_PANEL_WINDOW_CUT = 9.0                 # its top corners at 45 degrees: 20 flat, prints without support
POD_PANEL_PLATE = (8.0, 66.0, 5.0, 47.0)
POD_PANEL_T = 3.0
POD_PANEL_SCREW = ((13.0, 26.0), (61.0, 26.0))
POD_PANEL_PAD = (9.0, 5.0)                 # insert pads inside the wall: size, extra thickness
POD_PANEL_JACK = (28.5, 19.0, 8.2)         # x, z, hole of the DC5521 charge jack (user, by hand: body 8, rim 10, 8 long behind it)
POD_PANEL_SWITCH = (45.5, 33.0, 12.2)      # x, z, hole of the push-button switch (user, by hand: body 12, rim 14, 16 long)
POD_PANEL_JACK_SEAT = (14.5, 2.0)          # VERIFY nut: room inside for the jack's nut, and the plastic left there, so that 6
                                           # of its 8 is left for the nut

# Cables under the lid. They must hang straight from DOCK_BOSS_DEPTH below the
# lid's top face, so the level run before the bend cannot be higher than this.
POD_CABLE_RUN_Z = 22.0                     # centre of the round bundle on its way to the slot
POD_LID_SLACK = 40.0                       # spare length per cable, folded above the Pi's USB plugs

# Flat HDMI ribbon in the pod: straight out of the Pi's second socket (HDMI-A-2;
# the first is too close to the USB-C plug), a level 45 degree fold toward the
# front, up, then back to the lid slot. Its spare lies as a flat S in
# pod_ribbon_tray, which hangs from two of the UPS standoffs.
HDMI_MICRO_END = (17.3, 4.0, 26.5, 6.0)    # VERIFY: straight micro-HDMI end piece (Adafruit 3556): width, thickness, length;
                                           # the last is our estimate of what goes into the socket
POD_HDMI_X = (25.8, 39.2)                  # HDMI-A-1 and HDMI-A-2, from the Pi's front (SD card) end
POD_RIBBON_RISE_X = 41.0                   # where the ribbon goes up
POD_TRAY = (-52.5, 36.0, 13.0, 30.2, 42.5) # x0, x1, width inside, z0, z1: 1.5 below the lid's ribs, just above the servo plugs
POD_TRAY_WALL = (1.5, 1.0)                 # walls, floor
POD_TRAY_IN = 5.0                          # height of the opening in the front wall, where the ribbon comes in
POD_TRAY_OUT = 6.0                         # the rear wall ends this far below the top, where it goes out
POD_TRAY_EAR = (2.4, 10.0)                 # arms to the UPS standoffs: thickness, width

# Two 5-way lever connectors (WAGO 221-415 or equal) that join the UPS's two
# 5 V outputs: between the UPS and the left wall, wires up, each held by a
# cable tie through two of the wall's air slots. Not to be built before the
# bench test in docs/HARDWARE.md 4.2.
LEVER_SIZE = (30.0, 8.4, 18.6)             # WAGO data sheet: width, height, depth; here along X, Y, Z
LEVER_X = (-52.5, -21.7)                   # rear end of each: 5 V, then GND
LEVER_Y = 79.5
LEVER_RIB = (1.6, 9.0)                     # on the floor, between them and the UPS: thickness, height
UPS_HEADER = (-74.5, -69.0, 53.0, 65.0)    # VERIFY (scaled from Waveshare's photo): its 8-pin header, at the rear end

# SO-ARM101 (SO-101 follower) + 12V STS3215 C018 servos (all VERIFY on kit)
STS3215_BODY = (45.2, 24.7, 35.0)          # VERIFY: Waveshare/Feetech STS3215
STS3215_MASS_G = 55.0                      # Feetech spec for the 12 V 30 kg version (ST-3215-C018): 55 +/- 1
STS3215_RATED_KGCM = 10.0                  # same spec: rated torque, 900 mA; the load to compare with, not the stall figure
STS3215_STALL_KGCM_12V = 30.0              # VERIFY: C018 12V variant (6-12.6V)

# SO-ARM101 follower. Everything here is measured in the official files
# (TheRobotStudio/SO-ARM100, commit 141aea7); the user does not own the arm yet,
# so all of it is VERIFY on the real one. cad/so101.py draws it.
SO101_FILE_PAN_X = 38.8353                 # pan axis in the frame of the official simulation files
SO101_FILE_BOTTOM_Z = -2.4                 # and the underside of the base
SO101_BASE_FRONT = 25.8                    # base, ahead of the pan axis
SO101_BASE_REAR = 61.2                     # and behind it. The servo leads leave through two windows in the rear wall
SO101_BASE_L = SO101_BASE_FRONT + SO101_BASE_REAR
SO101_BASE_W = 111.0
SO101_BASE_H = 72.0
SO101_BASE_HOLES = [(-52.2, -31.75), (-52.2, 31.75), (17.6, -27.8), (17.6, 27.8)]     # from the pan axis
SO101_BASE_HOLE_D = 5.0
SO101_BASE_SEAT = 15.5                     # a screw head sits this high above the underside, in a 7.6 wide recess
SO101_MASS_G = 667.0                       # official simulation file, with a wrist camera and its mount
SO101_PAN_MECH_DEG = 110.0                 # +/- shoulder_pan limit
SO101_PAN_SOFT_DEG = 90.0                  # +/- commanded limit (cable slack)
SO101_SHOULDER_DZ = 47.0                   # shoulder_lift axis above the top of the base (119 above its underside)
SO101_SHOULDER_DX = 30.4                   # and ahead of the pan axis
SO101_UPPER_ARM_LEN = 112.6                # shoulder_lift to elbow_flex, along the arm (it also sits 28 to one side)
SO101_LOWER_ARM_LEN = 134.9                # elbow_flex to wrist_flex
SO101_WRIST_LEN = 61.1                     # wrist_flex to wrist_roll
SO101_GRIPPER_LEN = 98.0                   # wrist_roll to the tip of the fixed jaw

# Where it stands on the rover. ARM_DOCK_Y is the one number that moves the arm
# sideways: + is left. Left of the middle, the camera sees past the arm, and the
# microphone stays free. The user has not confirmed the side yet.
ARM_PAN_X = 122.0                          # pan axis: leaves 21 behind the base for its leads
ARM_DOCK_Y = 50.0

# Parked: folded up beside the display. Official joint angles.
SO101_PARK = {"shoulder_pan": -87.0, "shoulder_lift": 16.0, "elbow_flex": 82.0, "wrist_flex": 86.0, "wrist_roll": 90.0, "gripper": -10.0}
SO101_PARK_ROOM = (60.0, 48.0, 40.0)       # kept free of the parked arm in front of the charge jack and the switch: out, along the wall, high
SO101_STRETCH = {"shoulder_lift": 75.0, "elbow_flex": -70.0, "wrist_flex": -10.0}   # furthest reach, 440 from the pan axis
ARM_BRAKE_G = 0.35                         # the parked servos are checked against this braking, any direction
SO101_PARK_LID_A1_DEG = 138.0              # rest pose on the lid (paper): upper arm down-forward over the lid
SO101_PARK_LID_A2_DEG = -55.0              # and forearm back above it

# Decoupled display mast on the pod lid (rear): ID8 pan servo at the mast
# base + ID7 tilt servo in the cradle. The arm never carries the display.
DISPLAY_MAST_X = -45.0                     # pan axis X on the pod lid (75 from the pod's rear edge)
DISPLAY_TILT_OFFSET_X = 45.0               # tilt axis ahead of the pan axis
DISPLAY_TILT_OFFSET_Z = 170.0              # tilt axis above the pod lid (clears the parked arm)
DISPLAY_PAN_MECH_DEG = 110.0               # +/- mast pan mechanical limit (cable slack)
DISPLAY_PAN_SOFT_DEG = 90.0                # +/- commanded pan limit: face the user while talking
DISPLAY_TILT_MECH_DOWN_DEG = -30.0         # negative = looking down
DISPLAY_TILT_MECH_UP_DEG = 45.0            # positive = looking up
DISPLAY_TILT_STOP_DEG = (-33.5, 48.5)      # hard stops: vesa_bracket's plate meets two blocks on display_mast
DISPLAY_TILT_SOFT_DOWN_DEG = -25.0         # commanded limits, normal use
DISPLAY_TILT_ARM_DOWN_DEG = -30.0          # commanded limit for arm work only: the camera then sees more of the floor
DISPLAY_TILT_SOFT_UP_DEG = 40.0

# Module dock on the pod lid (HARDWARE.md 9.11): ONE bolt and pin pattern
# relative to a dock centre, the pan axis at DISPLAY_MAST_X. It takes the
# display's pan_tower OR arm_lid_adapter, never both.
DOCK_BOLT_POS = [(-30.0, -30.0), (-30.0, 30.0), (30.0, -30.0), (30.0, 30.0)]  # 4x M3, rel dock centre
DOCK_DOWEL_POS = [(0.0, -34.0), (0.0, 34.0)]     # locating pins, rel dock centre
DOCK_DOWEL_D = (5.0, 6.0)                  # pin diameters, same order: two sizes so it only fits one way
DOCK_DOWEL_LEN = 16.0                      # steel pin length (bought)
DOCK_DOWEL_PROTRUDE = 4.5                  # pin length standing above the lid
DOCK_DOWEL_HOLE_DEPTH = 5.0                # blind hole in the tower or arm adapter
DOCK_DOWEL_SLIP = 0.2                      # diametral clearance of that hole (fit test)
DOCK_BOSS_D = 10.0                         # bosses under the lid for inserts and pins
DOCK_BOSS_DEPTH = 10.0                     # and how far they hang below the lid
DOCK_CABLE_SLOT = (18.0, 32.0)             # lid cable slot (X, Y)
DOCK_CABLE_SLOT_EDGE = 1.0                 # chamfer round its top and bottom edges: the ribbon can touch them
DOCK_CABLE_SLOT_DX = -57.0                 # slot centre X, rel dock centre (spans -66..-48; -71..-53 in the pod frame)
# arm_lid_adapter: M3 screws to the lid's pattern first, then the arm on top.
ARM_ADAPTER_T = 10.0                       # M4 inserts from above, holes right through (VESA_INSERT_D wide)
ARM_ADAPTER_DX = -35.0                     # its rear edge from the dock centre: clear of the lid's cable slot
ARM_ADAPTER_L = 95.0
ARM_ADAPTER_W = 112.0                      # under the whole width of the arm's base
ARM_ADAPTER_PAN_DX = 32.0                  # the arm's pan axis ahead of the dock centre: keeps the M3 and M4 holes apart
ARM_DOCK_LID_X = DISPLAY_MAST_X + ARM_ADAPTER_PAN_DX    # the arm's pan axis on the lid, world X

# arm_nut_frame: under the upper plate, holds the four nuts of the arm. They press
# on the aluminium; the plastic only keeps them from turning and falling.
ARM_FRAME_X = (62.0, 148.0)                # clear of the cable pass and of the plate's edge
ARM_FRAME_RAIL_W = 15.0
ARM_FRAME_T = 5.0
ARM_FRAME_RIB = (94.0, 106.0)              # cross rib, x
ARM_FRAME_SCREWS = [(100.0, -30.0), (100.0, 30.0)]     # x, y from ARM_DOCK_Y: M3 countersunk from above, under the arm's base
ARM_FRAME_BOSS = (9.0, 8.0)                # round the M3 inserts: diameter, depth below the plate
ARM_DOCK_LID_INSERT_POS = [(DISPLAY_MAST_X + dx, dy) for dx, dy in DOCK_BOLT_POS]   # lid bolt inserts, world XY
ARM_DOCK_LID_DOWEL_POS = [(DISPLAY_MAST_X + dx, dy) for dx, dy in DOCK_DOWEL_POS]   # lid pins, world XY

# Fasteners used by the pod prints.
M3_CLEAR_D = 3.4                           # M3 clearance hole
M3_HEAD_D = 5.8                            # counterbore for a M3 socket head (ISO 4762 head 5.5)
M3_INSERT_D = 4.2                          # VERIFY: hole for a M3 heat-set insert (follow the insert bought)
M3_INSERT_DEPTH = 6.0                      # VERIFY: hole depth for a 5 mm insert
M3_CSK_D = 6.4                             # countersink mouth for a M3 flat head (90 degrees)
M2_CLEAR_D = 2.4                           # M2 clearance hole
M2_HEAD_D = 4.4                            # VERIFY: room for the M2 self-tapping screw head

# STS3215 geometry for the pan and tilt joints. Sources: Waveshare ST3215 STEP
# model and Feetech's spec for the 12 V 30 kg.cm version (ST-3215-C018), which
# agree (docs/POD_MEASUREMENTS.md). VERIFY until checked on the real servo.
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
MAST_STOP_UP_Y = ((-20.8, -12.8), (11.6, 19.6))    # one over each cheek; the ribbon passes between, within +/-5.3
MAST_STOP_DOWN = (-34.0, -45.0)            # looking down: nose on the front of the post, as wide as the post
MAST_CLAMP_Z = 132.0                       # VERIFY with the mock-up: upper cable clamp: middle of its strap slot, on that face
MAST_CLAMP_STRAP = (12.0, 3.2)             # strap slot (along the face, thickness) through the post
MAST_CLAMP_STRAP_IN = 3.5                  # material between the slot and the face

# Screws for the pan/tilt joint: (thread x length, head, quantity, where).
# Lengths follow from the thicknesses above; check_pod.py tests the grip.
POD_SCREWS = [
    ("M3x12", "socket", 4, "pan_tower to the lid inserts"),
    ("M3x10", "socket + washer + shims", 4, "pan_tray lugs to the pan_tower inserts, from below"),
    ("M3x10", "flat", 3, "pan_coupler to the pan_hub inserts, from below"),
    ("M3x6", "socket", 4, "pan_coupler to the pan servo horn, from above through pan_hub"),
    ("M3x10", "socket", 4, "display_mast to the pan_hub inserts"),
    ("M3x6", "socket", 8, "vesa_bracket to the two tilt servo horns"),
    ("M3x6", "centre screw (VERIFY head)", 2, "driven horn of each servo to its shaft; tilt: after the yoke is on"),
    ("M2x6", "self-tapping (VERIFY)", 4, "pan_tray to the pan servo case, from below"),
    ("M2x6", "self-tapping (VERIFY)", 4, "display_mast cradle to the tilt servo case"),
    ("M4x10", "socket", 4, "vesa_bracket to display_housing_back"),
    ("M2.5x5", "pan", 4, "display board to display_housing, through its ears, on 0.3 washers"),
    ("M2x6", "self-tapping (VERIFY)", 2, "display_ribbon_clamp to display_housing_back, before it is closed"),
    ("M3x10", "flat", 6, "display_housing_back to display_housing"),
    ("M3x8", "socket", 2, "display_cable_cover to display_housing, from behind"),
    ("M3x10", "flat", 5, "lid to the shell posts, from above"),
    ("M4x12", "hex head, 7 mm spanner", 4, "rover upper plate to the nuts in the four corner posts, from below; snug only, about 0.5 N.m"),
    ("M3x8", "socket", 2, "pod_power_panel to the left wall"),
    ("M3x6", "socket", 4, "speaker to the front wall, from inside, before the boards"),
    ("M2.5x6", "pan", 2, "pod_ups_cover to the UPS standoffs next to the left wall"),
    ("M2.5x10", "pan", 2, "pod_ribbon_tray and pod_ups_cover to the other two UPS standoffs"),
    ("M2.5x6", "flat", 4, "shell floor to the Pi's standoffs, from below"),
    ("M2x6", "self-tapping (VERIFY)", 2, "pod_mic_cap to the shell, before the boards"),
    ("M3x10", "socket", 4, "wifi_mast_bracket to the shell's right rear corner post, from outside"),
    ("M3x16", "socket", 2, "wifi_mast_post to the steel nuts in wifi_mast_bracket or wifi_table_foot; take these two out to remove the mast"),
    ("M3x10", "socket", 4, "display_top_rail to display_housing, from above"),
    ("M3x8", "flat", 4, "display_camera_adapter to display_top_rail, before the camera goes on"),
    ("M3x8", "socket (VERIFY: depth of the thread)", 2, "display_camera_adapter to the camera, from behind"),
    ("M2x6", "self-tapping (VERIFY)", 4, "servo adapter to the shell bosses"),
    ("M4x25", "socket", 4, "the arm's base to the nuts in arm_nut_frame, through the upper plate; its heads sit in the base. Table mode: the same four into arm_lid_adapter"),
    ("M3x8", "flat", 2, "arm_nut_frame to the upper plate, from above, before the arm; countersink the plate by hand"),
    ("M3x12", "socket", 4, "table mode: arm_lid_adapter to the lid inserts"),
    ("M4x25", "hex head, with a washer", 5, "table mode: table_plate to the nuts in all five posts, from below"),
    ("M2x20", "pan, with a nut", 4, "wrist camera board to wrist_cam_stand"),
]
POD_INSERTS_M3 = 48                        # lid 4, pan_tower 4, pan_hub 3 + 4, shell posts 5, panel 2, speaker 4, Wi-Fi bracket 4 in
                                           # the shell, display_housing: back 6, camera rail 4, cable cover 2;
                                           # display_top_rail 4, for the camera adapter; arm_nut_frame 2
POD_INSERTS_M25 = 8                        # shell: UPS 4; display_housing: ears 4
POD_INSERTS_M4 = 8                         # display_housing_back 4, arm_lid_adapter 4
POD_HARDWARE = [                           # other bought parts for the pod: (what, quantity, where)
    ("M4 nut", 5, "in the shell posts before the boards go in, each fixed with a drop of glue; the fifth is for the table foot"),
    (f"M2.5 standoff, male-female, {POD_PI5_STANDOFF:g} body + 6 thread", 4,
     "replace the screws under the Pi, one at a time; the thread goes through the Pi into the brass spacers"),
    (f"M2.5 standoff, male-female, {POD_UPS_STANDOFF:g} body + 6 thread", 4, "through the UPS board into the shell; the cover sits on top"),
    ("M3 nut, steel", 4, "slid in from the side: 2 in wifi_mast_bracket, 2 in wifi_table_foot, each fixed with a drop of glue"),
    ("USB 2.0 extension, 0.5 m", 1, "Pi to the Wi-Fi mast, through the rear notch; its socket is strapped to the post"),
    ("USB 2.0 extension, 1 m", 1, "only with the arm on the pod: from there to the adapter in wifi_table_foot"),
    ("hook-and-loop strap, 10 wide", 2, "USB lead and socket to wifi_mast_post"),
    ("hook-and-loop strap, 12 to 15 wide", 2, "Wi-Fi adapter to wifi_mast_post"),
    ("M2.5 washer, 0.3 thick", 8, "under the display's ears; add or remove to bring the glass level with the bezel"),
    ("cable tie, 3.5 wide at most", 4, "2 for the round cables and the camera cable at display_housing_back, 2 for the lever connectors"),
    ("M4 nut, steel", 4, "in arm_nut_frame, for the arm"),
    ("rubber foot, screwed on", 4, "table_plate; higher than the heads of its bolts"),
    ("closed-cell foam tape, 1 thick", 1, "between the Wi-Fi adapter and wifi_mast_post"),
]

# How each finished part is printed and what still blocks it. export_parts.py
# writes one STL and one STEP per entry. `turn` = (axis, degrees) puts the part
# on the bed. A part is ready to order only when `waits_for` is empty; the
# numbers are items in docs/POD_MEASUREMENTS.md.
_FITS = "13 print service: bearing, pin, insert and screw fits (fit test)"
_SERVO = "1 servo: compare the printed servo sizes with the real one"
_CABLES = "4 cables: bundle thickness, and a mock-up with the real flat HDMI ribbon"
_LOAD = "5 display weight, and 3 camera weight"
_BOARDS = "6 brass spacer length, and 7 parts under the UPS board"
_WIFI = "14 Wi-Fi adapter size"
_POWER = "7 charge jack and switch: test fit, nuts"
_AUDIO = "8 speaker hole spacing, and microphone"
_ARM = "15 the real arm: base, holes, joints"
_WRIST = "11 wrist camera: board size and holes"
_LCD = "12 display: glass size, ear holes, socket positions"
_CAMERA = "3 camera: compare it with the drawing"
POD_PRINT = {
    # id: (face on the bed, turn, supports, waits_for)
    "pod_base_shell": ("floor down", None, "none; the widest opening bridges 20",
                       (_BOARDS, _AUDIO, _CABLES, _FITS)),
    "pod_base_lid": ("top face down", ("X", 180), "none", (_BOARDS, _CABLES, _FITS)),
    "pod_power_panel": ("outer face down", ("X", -90), "none", (_POWER, _FITS)),
    "pod_ups_cover": ("either face", None, "none", (_BOARDS, _FITS)),
    "pod_mic_cap": ("front face down", ("Y", 90), "none", (_AUDIO, _FITS)),
    "pod_ribbon_tray": ("top edge down", ("X", 180), "none; its floor bridges 13", (_BOARDS, _CABLES)),
    "wifi_mast_bracket": ("lower end down", None, "none", (_WIFI, _FITS)),
    "wifi_mast_post": ("on its long side, as exported", ("mast", 90), "a small one under the far half of the ledge", (_WIFI, _FITS)),
    "pan_tower": ("flange down", None, "ask for support under the lower bearing seat's 1 mm ledge; the servo pocket roof and strap slot bridge", (_SERVO, _FITS, _CABLES)),
    "pan_tray": ("servo face down", ("X", 180), "small ones under the four lugs; clean those faces flat, shims sit there", (_SERVO, _FITS)),
    "pan_hub": ("mast face down", ("X", 180), "none", (_FITS,)),
    "pan_spacer": ("either end", None, "none", (_FITS,)),
    "pan_coupler": ("bearing face down", ("X", 180), "none", (_SERVO, _FITS)),
    "display_mast": ("foot down", None, "small ones under the cradle floor's front edge; the cradle roof bridges 40",
                     (_SERVO, _FITS, _CABLES, _LOAD)),
    "cable_bar": ("back face down", ("X", 180), "none", (_FITS, _CABLES)),
    "vesa_bracket": ("display face down", ("Y", 90), "none", (_SERVO, _FITS, _CABLES, _LOAD)),
    "display_housing": ("bezel face down, on a smooth or fine-textured plate: this is the visible face", ("Y", 90), "none",
                        (_LCD, _FITS)),
    "display_housing_back": ("outer face down", ("Y", -90), "none", (_LCD, _FITS, _CABLES)),
    "display_cable_cover": ("outer side face down", ("X", -90), "none", (_LCD, _FITS, _CABLES)),
    "display_ribbon_clamp": ("either face", ("Y", 90), "none", (_CABLES,)),
    "wifi_table_foot": ("plate down", None, "none", (_WIFI, _FITS)),
    "display_top_rail": ("plate down", None, "none", (_FITS,)),
    "display_camera_adapter": ("plate down", None, "none", (_CAMERA, _CABLES, _FITS)),
    "arm_nut_frame": ("plate side down, so the screw bosses and pocket floors are on top", ("X", 180), "none; each pocket floor bridges 7", (_ARM, _FITS)),
    "arm_lid_adapter": ("lid side down", None, "none", (_ARM, _FITS)),
    "wrist_cam_stand": ("foot down", None, "none; the post leans", (_WRIST,)),
    "fit_test_block": ("plain face down", None, "none", ()),
    "fit_test_ring": ("either end", None, "none", ()),
}

FIT_BLOCK_H = 14.0

# What to ask the print service for, per part. 0.4 nozzle and PETG assumed; a
# wall line is then about 0.45 wide. The service's default of 1.2 of wall is too
# thin round inserts, nuts and bearing seats. VERIFY with the service.
# id: (layer height, wall lines, solid layers top and bottom, infill %)
POD_PRINT_SETTINGS = {
    "pod_base_shell": (0.2, 4, 5, 25),
    "pod_base_lid": (0.2, 5, 5, 40),
    "pod_power_panel": (0.2, 4, 5, 40),
    "pod_ups_cover": (0.2, 3, 5, 100),
    "pod_mic_cap": (0.2, 4, 5, 100),
    "pod_ribbon_tray": (0.2, 4, 5, 100),
    "wifi_mast_bracket": (0.2, 6, 6, 50),
    "wifi_mast_post": (0.2, 6, 6, 50),
    "wifi_table_foot": (0.2, 4, 5, 40),
    "pan_tower": (0.2, 5, 6, 40),
    "pan_tray": (0.2, 5, 6, 60),
    "pan_hub": (0.2, 6, 6, 60),
    "pan_spacer": (0.2, 5, 6, 100),
    "pan_coupler": (0.2, 6, 6, 100),
    "display_mast": (0.2, 6, 6, 50),
    "cable_bar": (0.2, 4, 5, 100),
    "vesa_bracket": (0.2, 6, 6, 60),
    "display_housing": (0.2, 4, 5, 30),
    "display_housing_back": (0.2, 5, 6, 60),
    "display_cable_cover": (0.2, 4, 5, 20),
    "display_ribbon_clamp": (0.2, 4, 5, 100),
    "display_top_rail": (0.2, 5, 5, 50),
    "display_camera_adapter": (0.2, 5, 5, 60),
    "arm_nut_frame": (0.2, 5, 6, 60),
    "arm_lid_adapter": (0.2, 6, 6, 60),
    "wrist_cam_stand": (0.2, 4, 5, 30),
    "fit_test_block": (0.2, 5, 6, 40),
    "fit_test_ring": (0.2, 6, 6, 60),
}

# Cables that cross both joints (allowances: none are bought yet).
# Two lanes share the clamps. A flat HDMI ribbon lies on the clamp faces, its
# width along Y, under cable_bar; the round cables lie on the bar. Past the mast
# clamp the ribbon goes over the cradle roof and through the notch in the top of
# vesa_bracket, so tilting bends it only the easy way. The round cables go round
# the +Y side. The 16 bundle still has room for a round HDMI cable.
RIBBON_W = 10.5                            # VERIFY: 20 contacts at 0.5 pitch
RIBBON_T = 0.3                             # VERIFY
RIBBON_BEND_MIN = 5.0                      # own limit for every bend, except the fixed 45 degree folds: those are creases,
                                           # made once and never moved. VERIFY both with the mock-up
RIBBON_LENGTH = 800.0                      # VERIFY: the longest in the user's listing (the 500 ribbon was the dropped camera's)
RIBBON_BEND_GOAL = 15.0                    # own goal for bends that move; VERIFY with the mock-up
RIBBON_PAN_LOOP = 150.0                    # VERIFY: free length, tower clamp to mast clamp
RIBBON_TILT_LOOP = 130.0                   # VERIFY: free length, mast clamp to the vesa_bracket notch
CABLE_BAR_T = 3.0                          # cable_bar: thickness
CABLE_BAR_W = 20.0                         # and width, as wide as the mast's cable face
CABLE_BAR_STRAP_L = 12.4                   # strap lies between the bar's ears
CABLE_BAR_EAR = (2.5, 1.5)                 # ears: length along the cable, how far they stand out in Y
CABLE_BAR_POCKET = (16.5, 0.6)             # ribbon pocket (width, depth): the side lips take the strap force
EDGE_ROUND = 2.0                           # edges a ribbon can touch
EDGE_ROUND_SMALL = 1.0                     # the same where there is no room for 2
CABLE_BUNDLE_D = 16.0                      # VERIFY: HDMI if round, touch USB, display power, camera USB 3, servo lead
CABLE_BEND_R = 20.0                        # VERIFY: smallest bend wanted; follow the cables bought
CABLE_PAN_LOOP = 135.0                     # free length, lower clamp to upper clamp (check_pod.py)
CABLE_TILT_LOOP = 120.0                    # free length, upper clamp to the strap on vesa_bracket

# VESA 75x75 mount + slim 7-inch display housing (no Pi/UPS/bucks inside)
VESA_PITCH = 75.0                          # standard 75x75 mm VESA hole pattern
VESA_HOLE_D = 4.5                          # M4 clearance, in vesa_bracket
VESA_INSERT_D = 5.6                        # VERIFY: M4 heat-set insert hole, in display_housing_back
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
YOKE_RIBBON_W = 20.0                       # ribbon notch in the plate's top edge, centred, open at the top
YOKE_RIBBON_Z0 = 20.0                      # its bottom, above the tilt axis
YOKE_RIBBON_Z = 28.0                       # where the ribbon passes through, above the tilt axis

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
HOUSING_SIDE_NOTCH = (-5.5, 57.0, 4.5)     # +Y wall is open here for the plugs and the ribbon: u0, u1, first depth
HOUSING_BUTTON_HOLE = (8.0, 6.5, 13.0)     # one hole per button in the -Y wall: width, first and last depth
HOUSING_VENT = (3.0, 10.0)                 # slots in the bottom edge: width, spacing
HOUSING_VENT_Y = (-50.0, -40.0, -30.0, -20.0, -10.0, 10.0, 20.0, 30.0, 40.0, 50.0)
HOUSING_VENT_D = (7.0, 16.0)
BACK_RIB = (3.0, 3.0)                      # stiffening ribs inside the back: width, height
BACK_RIB_Y = (14.0, 80.0)                  # level ribs run between these, both sides: free of the ribbon and the HDMI plug
BACK_RIB_U = (62.0, 43.0)                  # upright ribs end here; the second is the +Y one's top end, below the ribbon
RIBBON_SLOT_R_OUT = 1.5                    # rounding of the slot's outside edge
BACK_VENT_Y = (50.0, 56.0, 62.0, 68.0, 74.0)   # slots in the back, both sides
BACK_VENT_U = ((-33.0, -16.0), (16.0, 33.0))
BACK_VENT_W = 3.0
BACK_TIE = ((52.0, 76.0), 10.5, 2.5, 5.0)  # slots for ties round the cables: y of each pair, inner edge +/-u, height, width

# The flat HDMI ribbon goes through the yoke's top notch and a slot in the back,
# over a rounded edge, under display_ribbon_clamp, folds at 45 degrees and runs
# inside the housing to the cable bay at +Y. There it folds down, then back into
# a straight end piece in the HDMI socket.
RIBBON_SLOT = (16.0, 22.0)                 # in the back: width, lower edge (u); its upper edge is at the ribbon
RIBBON_PAD = (26.0, 45.0, 4.0)             # thicker area above the slot: width, top (u), height
RIBBON_SLOT_R = 6.0                        # rounding of the slot's upper inside edge: the ribbon's standing bend
RIBBON_CLAMP = (24.0, 36.0, 44.5, 2.5)     # printed bar: width, u0, u1, thickness
RIBBON_CLAMP_SCREW = (9.0, 40.2)           # +/-y, u
RIBBON_CLAMP_POCKET = (13.0, 0.25)         # width, depth: a little less than the ribbon, so it is held but not crushed
RIBBON_LANE_U = 50.4                       # middle of the level run inside, from the fold to the bay
RIBBON_LANE_D = (10.5, 15.5)               # free depth along it

# Cable bay on the +Y side: display_cable_cover over the plugs. It fits a STRAIGHT
# end piece for the flat ribbon ("A1" in the user's listing), or a round HDMI cable
# instead. The angled ones do not fit: their board lies across the plug and hits
# the housing or its back. Sizes from Adafruit 3548, as the listing gives none:
# VERIFY on the real part.
BAY_U = (-16.0, 66.0)                      # outside
BAY_D = (2.5, 31.0)                        # outside; behind the housing it is open toward the middle for the cables
BAY_Y1 = 116.0                             # outside
BAY_WALL = 2.0
BAY_GAP = 0.2                              # to the housing
BAY_SCREW_Y = 93.0
BAY_SCREW_U = (-9.3, 59.5)                 # lugs on the housing, M3 inserts from behind
BAY_LUG_HALF = 3.8
BAY_HEAD_D = 26.0                          # screw head seats at this depth, sunk in the cover
HDMI_END = (17.3, 5.0, 27.5, 11.0)         # VERIFY: straight end piece: along u, depth, length, part of it inside the socket
RIBBON_END_STIFF = 3.0                     # VERIFY: ribbon next to an end piece that must stay straight
PLUG_HDMI = (22.0, 12.0, 25.0)             # VERIFY: room for a round cable's plug: along u, depth, beyond the socket
PLUG_USB = (11.5, 8.0, 15.0)               # VERIFY: the same for each angled micro-USB plug

# One camera on top of the display housing, in the middle, turning with it: it
# gives depth and colour. The user's choice is the Orbbec Gemini 2, not
# ordered. Sizes from its datasheet v1.7 (docs/POD_MEASUREMENTS.md, item 3);
# * is scaled from the drawing. display_top_rail bolts to the four inserts in
# the housing and fits any camera; display_camera_adapter is made for this one.
DEPTH_CAM_BODY_W = 90.0                    # VERIFY: across (Y)
DEPTH_CAM_BODY_H = 25.0                    # VERIFY: height, +/-0.5
DEPTH_CAM_BODY_D = 30.0                    # VERIFY: depth, +/-0.5
DEPTH_CAM_FINS = (69.8, 10.0)              # VERIFY*: the rear part with the cooling fins: width, depth
DEPTH_CAM_HOLES = 45.0                     # VERIFY: M3 threads in the rear face, +/-0.3 apart, at half its height*
DEPTH_CAM_USB = (34.9, 5.0)                # VERIFY*: USB-C socket in the end of the finned part: y, distance from the rear face
DEPTH_CAM_USB_PLUG = (16.0, 7.0, 26.9)     # VERIFY: straight plug's body: height, thickness, length (example: EFB 1.0 m cable)
DEPTH_CAM_CABLE = (4.5, 17.0, 12.0)        # VERIFY: USB 3 cable (same example): diameter; bend beside the camera, which does not move; smallest bend
DEPTH_CAM_IR_Y = (-25.0, 25.0)             # the two lenses that measure depth
DEPTH_CAM_RGB_Y = 11.0                     # the colour lens
DEPTH_CAM_FOV = (91.0, 66.0)               # depth: across, up and down
DEPTH_CAM_RGB_FOV = (86.0, 55.0)           # colour, 16:9
DEPTH_CAM_Y = 0.0                          # its middle
DEPTH_CAM_FRONT_D = 0.0                    # its front, level with the display's glass, so the housing is never in view
RAIL_PLATE = (3.0, 22.0, 8.0, 66.0)        # display_top_rail: first and last depth, thickness, half width
RAIL_HEAD = 3.2                            # counterbore for its four M3 into the housing: 4.8 is left under the head
RAIL_INSERT = ((-33.0, 33.0), (8.0, 17.0))    # M3 inserts for a camera adapter: y, depth
DEPTH_CAM_PLATE = (39.0, 4.0)              # display_camera_adapter: half width, thickness; as deep as the rail
DEPTH_CAM_GAP = 1.0                        # air between plate and camera; its feet stand 0.4 proud*
DEPTH_CAM_POST = (11.0, 0.3, 4.7, 5.5)     # two posts behind the camera: width, gap to it, thickness, height above the screw
DEPTH_CAM_MOUNT_W = 2.0 * RAIL_PLATE[3]
DEPTH_CAM_MOUNT_H = RAIL_PLATE[2] + DEPTH_CAM_PLATE[1] + DEPTH_CAM_GAP    # underside of the camera above the housing
HOLE_WALL_MIN = 1.5                        # plastic between any two holes in the rail and the adapter
# Room kept free on top of the housing for any other camera: d0, d1, half width, height.
CAMERA_ROOM = (-1.0, 35.0, 66.0, 51.0)
DEPTH_CAM_MASS_G = 100.0                   # VERIFY: datasheet, 97 +/-3, without its cable
DISPLAY_TILTING_PRINT_MASS_G = 262.0       # from the CAD, as solid PETG (check_pod.py compares): housing, back, covers, yoke, rail
DISPLAY_TILTING_EXTRA_G = 60.0             # VERIFY: allowance for plugs, inserts, screws and the moving ends of the cables
DISPLAY_TILTING_CG_DX = 37.0               # CG ahead of the tilt axis (check_pod.py compares)
DISPLAY_TILTING_CG_DZ = 18.0               # CG above the tilt axis (the camera)
DEPTH_CAM_USB_LEN = 1000.0                 # VERIFY: USB 3 cable, Pi 5 to the camera

# Wrist camera: a 32 x 32 USB board. On the arm it uses the official hex-nut mount
# ("SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module"), printed from its own file.
# wrist_cam_stand holds the same board on a table.
WRIST_CAM_BOARD = (32.0, 32.0, 1.6)        # VERIFY: across, high, thick
WRIST_CAM_HOLES = (27.0, 28.0)             # VERIFY: hole spacing, 27 in the official mount; the stand takes both
WRIST_CAM_HOLE_D = 2.9                     # for M2, wide enough for either spacing
WRIST_CAM_BACK = 9.0                       # VERIFY: room behind the board for its plug and parts
STAND_FOOT = (90.0, 80.0, 5.0)             # x, y, thickness
STAND_LENS_Z = 95.0                        # middle of the board above the table
STAND_TILT_DEG = 30.0                      # looking down
STAND_POST = (18.0, 14.0)                  # width, thickness: narrow, so the screws' nuts can be reached
STAND_PLATE = (42.0, 44.0, 4.0)            # face for the board: across, high, thick
STAND_RAIL_W = 6.5                         # two upright rails carry the board, WRIST_CAM_BACK in front of the plate
STAND_CLAMP_HOLE_D = 4.5                   # two in the foot, to screw it to a board

# Table foot: one flat plate under the pod, bought, sawn and drilled by hand from
# a paper template. Bolted to all five posts. HARDWARE.md 9.11 compares materials.
TABLE_PLATE = (340.0, 340.0, 12.0)         # plywood
TABLE_PLATE_AHEAD = 20.0                   # its middle, ahead of the pod's: the arm stands and reaches forward
TABLE_PLATE_KGM3 = 680.0                   # VERIFY: birch plywood; weigh it
TABLE_FEET_IN = 12.0                       # middle of each rubber foot from both edges
TABLE_POD_G = 755.0                        # estimate: pod without display and mast
TIP_MARGIN = 2.0                           # holding over tipping moment wanted, standing still, 250 g at full reach

# Estimated masses (HARDWARE.md 9.3) and where they sit, without the arm: g, x, y, z.
ROVER_MASS_EST = [
    ("plates", 950.0, 0.0, 0.0, 99.0), ("brackets, standoffs, screws", 260.0, 0.0, 0.0, 75.0), ("printed adapters", 180.0, 0.0, 0.0, 120.0),
    ("motors", 800.0, 0.0, 0.0, 40.0), ("wheels", 280.0, 0.0, 0.0, 40.0), ("robot UPS", 210.0, 10.0, 0.0, 111.0), ("drivers", 120.0, 8.0, 0.0, 92.0),
    ("Pi", 130.0, -22.0, -58.0, 150.0), ("camera and rail", 135.0, 31.0, 0.0, 445.0), ("Wi-Fi mast", 160.0, -155.0, -140.0, 240.0),
    ("display", 450.0, 35.0, 0.0, 358.0), ("display mast", 120.0, -45.0, 0.0, 290.0), ("pod", 280.0, -40.0, 0.0, 160.0), ("pod UPS", 210.0, -70.0, 47.0, 155.0)]

# --------------------------------------------------------------------------
# Display (HARDWARE.md 9.6): Waveshare 7inch HDMI LCD (H), no case.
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
DISPLAY_TILTING_MASS_G = (DISPLAY_LOAD_MASS_G + DISPLAY_TILTING_PRINT_MASS_G
                          + DISPLAY_TILTING_EXTRA_G + DEPTH_CAM_MASS_G)
DISPLAY_CURRENT_A = 0.85    # VERIFY: vendor FAQ 750-850 mA at 5 V

# Operator / charging provisions (HARDWARE.md 9.10).
# E-stop, START, relay and load switch are PROPOSED: the user has not decided the
# circuit yet (HARDWARE.md 4.3), so these are reserved spaces, with no holes in any
# plate. x0, x1, y0, y1, z0, z1.
ESTOP_HOLE_D = 22.0
ESTOP_BUTTON = (-178.0, -60.0, 91.0, 40.0) # face, middle, height, diameter: rear, on the base plate, facing back
ESTOP_ROOM = (-153.0, -93.0, -85.0, -35.0, 72.0, 110.0)     # VERIFY: body with two contacts and its wires
ESTOP_SOCKET_ROOM = (-150.0, -130.0, -45.0, -15.0, 38.0, 66.0)   # VERIFY: for the stop on a cable, under the base plate
ESTOP_PLUG_ROOM = (-178.0, -150.0, -45.0, -15.0, 38.0, 66.0)     # its plug, or the shorting plug; no further back than the button
START_BUTTON = (0.0, -118.0, 100.0, 18.0)  # x, face, height, diameter: right edge, facing right, flush in a ring
START_ROOM = (-14.0, 14.0, -118.0, -73.0, 86.0, 114.0)
RELAY_ROOM = (-40.0, 20.0, 78.0, 113.0, 92.0, 127.0)        # 40 A relay in a socket, lying down
LOAD_SWITCH_ROOM = (-30.0, 50.0, 38.0, 98.0, 70.0, 90.0)    # below the relay
HUB_ROOM = (-36.0, 50.0, -24.0, 24.0, 38.0, 66.0)           # PROPOSED, VERIFY: USB hub under the base plate, no holes
HUB_PLUGS = 40.0                                            # room for plugs on both long sides
ROVER_PACK_ROOM = (-26.0, 54.0, -38.0, 32.0, 71.0, 120.0)   # VERIFY: the bigger battery instead of the UPS module, on a tray about 4 thick
CHARGE_INLET_D = 12.0           # panel DC jack to the UPS charger input only
CHARGE_INLET_POS = (125.0, 0.0)  # base plate, front centre
DOCK_BRACKET_POS = [(135.0, -25.0), (135.0, 25.0)]  # base plate front edge:
# the printed dock bracket bolts here and wraps the front edge; the pogo pins
# wire to the same charger-input node as the inlet.
#
# Dock bracket (HARDWARE.md section 10) -- attachment, material, electrics:
#   Attachment: a PETG wrap over the front edge. Two ears lie on the base
#   plate top, one over each DOCK_BRACKET_POS hole, joined by a vertical
#   front face just clear of the plate's front edge (X = PLATE_L/2). Each ear
#   is through-bolted 2x M3 (screw through ear + plate, nut underneath) --
#   no heat-set insert and no adhesive. The ears are separate tabs at
#   Y = +/-25 with a gap between them, so the charge inlet at (125, 0)
#   stays accessible between the ears.
#   Material: PETG, and it MUST stay insulating. The base plate is
#   conductive aluminium; a metal bracket (or conductive paint/filler)
#   would short the two pogo pins to each other and to the plate.
#   Electrics: the bracket itself carries NO current. Current flows
#   dock plate -> pogo pin (metal, bought) -> insulated wire soldered to
#   the pin tail, exiting the back/bottom of the front face under the
#   plate edge -> 3 A fuse -> UPS charger input only (same node as the
#   charge inlet, never the cell tap or motor bus). See HARDWARE.md 4.3/10.
DOCK_TOP_T = 3.0            # ear (foot) thickness, lying on the base plate top
DOCK_FACE_T = 4.0           # front-face wall thickness (along X)
DOCK_FACE_W = 76.0          # front-face width (along Y)
DOCK_EAR_W = 26.0           # each bolt ear's width (along Y), centred on +/-25
DOCK_BRACKET_REAR_X = 118.0  # rear edge of the ears; 17 mm behind the bolt holes
DOCK_FACE_CLEAR = 3.0       # gap: plate front edge -> inner face of front wall
DOCK_FACE_BOTTOM_Z = 10.0   # front face lower edge, above the floor
DOCK_PIN_COUNT = 2
DOCK_PIN_PITCH = 20.0       # VERIFY: pin spacing, pins at Y = +/-PITCH/2
DOCK_PIN_Z = 25.0           # pin centre height above the floor
DOCK_PIN_D = 4.0            # VERIFY: barrel diameter of the chosen pogo pin
DOCK_PIN_PROTRUDE = 5.0     # VERIFY: tip projection beyond the front face

# --------------------------------------------------------------------------
# Mounted electronics (drives hole placement, not part selection)
# --------------------------------------------------------------------------
PI5_HOLE_DX = 58.0          # standard Pi 5 pattern (across, Y in case)
PI5_HOLE_DY = 49.0          # (vertical, Z in case)
PI5_HOLE_D = 2.8            # M2.5 clearance (in the carrier pillars)
# The Pi 5 sits horizontally inside pod_base (board plane XY, cooler up,
# NVMe SSD underneath on the PCIe-to-M.2 (D) adapter, rear ports at -X).
PI5_BOARD_X0 = POD_BASE_CENTRE_X + POD_PI5_LOCAL[0] - POD_PI5_SIZE[0] / 2.0
PI5_BOARD_BACK_X = PI5_BOARD_X0

# Paper layout of the between-decks electronics (HARDWARE.md 9.10). Positions
# are plate coordinates; sizes are adapter footprints. Everything here bolts
# to the existing 20 mm grid through a printed adapter -- no new plate holes
# beyond the provisions above. Heights are stacked from the base plate top.
LAYOUT_ESP32_POS = (-60.0, 0.0)     # rear centre, USB facing rear edge
LAYOUT_ESP32_SIZE = (56.0, 32.0)
LAYOUT_IMU_POS = (-38.0, 0.0)       # on the ESP32 carrier, rigid with it
LAYOUT_IMU_SIZE = (20.0, 14.0)
LAYOUT_BTS_CENTRES = [(95.0, 58.0), (95.0, -58.0), (-95.0, 58.0), (-63.0, -58.0)]
# Tray feet bolt to the grid columns x=+-80 and -40: the corner grid holes are
# omitted by geometry._grid near the bracket slots. The rear right tray stands
# further forward, to leave room for the e-stop.
LAYOUT_UPS = (10.0, 0.0, 93.0, 60.0, 28.0) # robot UPS under the upper plate: centre, size. Sockets to the front
LAYOUT_UPS_GAP = 4.0                       # to the plate, with an insulating sheet in it
LAYOUT_BTS_SIZE = (56.0, 44.0)      # one tray per motor, heatsink up

# --------------------------------------------------------------------------
# Part registry: the shared vocabulary of STEP tree, renders, template and
# manifest. One entry per part TYPE; corner instances are named by model.py
# as "<id>_<corner>" (e.g. motor_FL, wheel_RR_L, bts7960_FR). Colours here
# are the model/render colours. `verify` marks dims not yet measured on a
# sample part.
# --------------------------------------------------------------------------
PARTS = [
    # id, display name, qty, key dims (mm), purpose, colour, verify, process,
    # material. `process` is what you must do to get the part: "laser" for the
    # cut plates, "print" for anything fabricated in PETG, "bought" for vendor
    # parts. `material` is blank where the vendor decides it.
    ("base_plate", "Base plate", "1", f"{PLATE_L:g}×{PLATE_W:g}×{PLATE_T:g}",
     "carries brackets, adapters, drivers", (0.76, 0.78, 0.82), False,
     "laser", "aluminium 5052"),
    ("upper_plate", "Upper plate", "1", f"{UPPER_L:g}×{UPPER_W:g}×{UPPER_T:g}",
     "Pi/UPS/masts; reacts arm + pan-tilt loads", (0.86, 0.87, 0.90), False,
     "laser", "aluminium 5052"),
    ("standoff", "Deck standoff", "4", f"M3 × {DECK_GAP:g}",
     "joins the two decks at (±140,±100)", (0.58, 0.60, 0.64), False,
     "bought", "aluminium"),
    ("bracket", "37 mm L-bracket", "4", "foot 40×42.5, face 47",
     "bolts under base plate; carries motor", (0.34, 0.35, 0.38), False,
     "bought", "steel 3 mm"),
    ("motor", "GB37-520 gearmotor", "4", f"Ø{MOTOR_DIA:g} × {MOTOR_LEN:g} (VERIFY), 12 V 333 RPM",
     "drive, Hall encoder AB", (0.16, 0.16, 0.18), True, "bought", ""),
    ("shaft", "Motor shaft", "4", f"Ø{MOTOR_SHAFT_DIA:g} × {MOTOR_SHAFT_LEN:g} exposed (VERIFY)",
     "6 mm D-shaft out of the gearbox", (0.72, 0.72, 0.74), True, "bought", ""),
    ("coupling", "Hex coupling", "4", f"6 mm bore × 12 hex × {COUPLING_LEN:g}",
     "shaft to wheel hub (hshop 12×18)", (0.88, 0.70, 0.22), False, "bought", ""),
    ("wheel_L", "Mecanum wheel L", "2", f"Ø{WHEEL_DIA:g} × {WHEEL_WIDTH:g}, hex 6.7",
     "left-hand mecanum (rollers)", (0.22, 0.42, 0.72), False, "bought", ""),
    ("wheel_R", "Mecanum wheel R", "2", f"Ø{WHEEL_DIA:g} × {WHEEL_WIDTH:g}, hex 6.7",
     "right-hand mecanum (rollers)", (0.72, 0.42, 0.22), False, "bought", ""),
    ("hub", "Wheel hub", "4", "Ø34 disc, hex bore",
     "screwed to wheel; coupling drives it", (0.90, 0.90, 0.92), False, "bought", ""),
    ("pi5_board", "Raspberry Pi 5", "1", "85×56×1.6, 8 GB",
     "compute in pod_base: ASR/TTS, vision, SO-ARM101 + display owner; direct 5V/5A from UPS 3S",
     (0.14, 0.46, 0.26), False, "bought", ""),
    ("nvme_ssd", "NVMe SSD 2280", "1", "80×22, on PCIe adapter above the Pi",
     "boot + workspace (Lexar 250 GB), on the PCIe-to-M.2 (D) board on top of the Pi", (0.25, 0.55, 0.35), True, "bought", ""),
    ("ups_module", "UPS Module 3S + cells (robot)", "1", "93×60×28, 3×18650",
     "robot UPS under deck: motors/ESP32", (0.82, 0.34, 0.14), False, "bought", ""),
    ("pod_ups", "UPS Module 3S + cells (pod)", "1", "93×60×24 without the acrylic panels, 3×18650",
     "pod power in pod_base: 5V/5A to the Pi, 3S battery output (2 A at most) to the two display servos and pod_buck",
     (0.80, 0.35, 0.15), False, "bought", ""),
    ("servo_bus_adapter", "Bus Servo Adapter (A)", "1",
     f"{SERVO_ADAPTER_SIZE[0]:g}×{SERVO_ADAPTER_SIZE[1]:g}×{SERVO_ADAPTER_SIZE[2]:g} (VERIFY)",
     "Waveshare UART/USB TTL bus adapter in pod_base; powers the 2 display servos, sends data to all 8",
     (0.28, 0.32, 0.58), True, "bought", ""),
    ("audio_amp", "Compact 3W audio amp", "1",
     "20×18 board, room for "
     f"{AUDIO_AMP_SIZE[0]:g}×{AUDIO_AMP_SIZE[1]:g}×{AUDIO_AMP_SIZE[2]:g}",
     "I2S 3W amp in pod_base, in heat-shrink on foam tape, driving the single front speaker",
     (0.42, 0.32, 0.52), True, "bought", ""),
    ("esp32_carrier", "ESP32-S3 carrier", "1", f"{LAYOUT_ESP32_SIZE[0]:g}×{LAYOUT_ESP32_SIZE[1]:g}",
     "motor loop, encoders, IMU, watchdog; board bought", (0.20, 0.55, 0.30), False,
     "print", "PETG"),
    ("imu", "MPU6050 IMU", "1", "20×14 module on carrier",
     "yaw rate for odometry fusion", (0.10, 0.40, 0.65), False, "bought", ""),
    ("bts7960", "BTS7960 driver + tray", "4", f"tray {LAYOUT_BTS_SIZE[0]:g}×{LAYOUT_BTS_SIZE[1]:g}, ~35 tall (VERIFY)",
     "H-bridge per motor, heatsink up; board bought", (0.30, 0.30, 0.55), True,
     "print", "PETG"),
    ("speaker_driver", "Mini speaker 3W 8R (bought)", "1",
     f"{SPEAKER_W:g}×{SPEAKER_L:g}×{SPEAKER_T:g} (VERIFY)",
     "1x enclosed 3W 8-ohm speaker (hshop), screwed behind the front grille of pod_base",
     (0.55, 0.55, 0.60), True, "bought", ""),
    ("mic_inmp441", "INMP441 I2S mic module", "1",
     f"{MIC_MODULE[0]:g}×{MIC_MODULE[1]:g} (VERIFY)",
     "standalone I2S MEMS breakout in pod_base front port, cable to Pi 40-pin",
     (0.60, 0.40, 0.30), True, "bought", ""),
    ("estop_switch", "E-stop switch, reserved space", "1", f"Ø{ESTOP_HOLE_D:g} panel mushroom, two contacts (VERIFY)",
     "PROPOSED: stops the wheels and the arm through a relay and a load switch; the arm then drops", (0.85, 0.15, 0.12), True, "bought", ""),
    ("start_button", "START button, reserved space", "1", f"flush, hole 16 (VERIFY)",
     "PROPOSED: switches the motor supply on again after an e-stop", (0.15, 0.55, 0.25), True, "bought", ""),
    ("motor_relay", "Motor relay in a socket, reserved space", "1", "40 A (VERIFY)",
     "PROPOSED: held by the e-stop circuit", (0.35, 0.35, 0.40), True, "bought", ""),
    ("load_switch", "Load switch board, reserved space", "1", "80×60×20 (VERIFY)",
     "PROPOSED: behind the relay, in the motor supply", (0.25, 0.40, 0.35), True, "bought", ""),
    ("charge_inlet", "Charge inlet jack", "1", f"Ø{CHARGE_INLET_D:g} panel",
     "to UPS charger input only (fused 3 A)", (0.20, 0.20, 0.25), False, "bought", ""),
    ("dock_bracket", "Dock bracket (printed)", "1",
     f"wrap {DOCK_FACE_W:g} wide over front edge, ears bolt (135,+/-25)",
     "PETG carrier, INSULATING: holds the pogo pins clear of the aluminium "
     "plate; the bracket itself carries no current (pins + wires conduct)",
     (0.60, 0.60, 0.62), True, "print", "PETG (insulating)"),
    ("dock_pogo_pin", "Dock pogo pin", "2",
     f"Ø{DOCK_PIN_D:g} barrel (VERIFY), pitch {DOCK_PIN_PITCH:g}, "
     f"Z={DOCK_PIN_Z:g}, tip +{DOCK_PIN_PROTRUDE:g} (VERIFY); 3 mm stroke",
     "bought spring contact: dock plate -> pin -> wire -> fused 3 A -> "
     "UPS charger input only, never the motor bus",
     (0.85, 0.65, 0.25), True, "bought", ""),
    ("pod_base_shell", "Pod base shell (printed)", "1",
     f"{POD_BASE_L:g}×{POD_BASE_W:g}×{POD_BASE_H - POD_LID_T:g}, walls {POD_SHELL_T:g} (VERIFY boards)",
     "PETG base stand housing Pi 5, UPS 3S, 1x speaker, mic, servo adapter; M4 nuts in its posts hold it down",
     (0.30, 0.32, 0.36), True, "print", "PETG"),
    ("pod_base_lid", "Pod base top lid (printed)", "1",
     f"{POD_BASE_L:g}×{POD_BASE_W:g}×{POD_LID_T:g}, ribs {POD_RIB[1]:g} deep (VERIFY fits)",
     "removable PETG top deck: module dock (4x M3 inserts, 2 pins) + cable slot; 5x M3 into the shell posts",
     (0.36, 0.38, 0.42), True, "print", "PETG"),
    ("pod_buck", "Small fixed 5 V converter", "1", f"{POD_BUCK_SIZE[0]:g}×{POD_BUCK_SIZE[1]:g}×{POD_BUCK_SIZE[2]:g} allowance (VERIFY)",
     "UPS battery output to 5 V for the display alone; not bought yet", (0.20, 0.45, 0.60), True, "bought", ""),
    ("wifi_adapter", "USB Wi-Fi adapter, Comfast CF-922AC", "1", f"{WIFI_SIZE[1]:g}×{WIFI_SIZE[2]:g}×{WIFI_SIZE[0]:g} (VERIFY)",
     "the Pi's own Wi-Fi is too weak on the robot; upright on a mast at the right rear corner, on a short USB 2.0 extension", (0.15, 0.15, 0.17), True, "bought", ""),
    ("wifi_mast_bracket", "Wi-Fi mast bracket (printed)", "1", f"{WIFI_FLANGE[2] - WIFI_FLANGE[1]:g} high, round the pod's right rear corner",
     "4x M3 into the shell's corner post; stays on the pod", (0.40, 0.42, 0.47), True, "print", "PETG"),
    ("wifi_mast_post", "Wi-Fi mast post (printed)", "1", f"{WIFI_PLATE[3] - WIFI_POST[3]:g} high, {WIFI_PLATE[1]:g} wide (VERIFY adapter)",
     "2x M3 to the bracket; two straps hold the adapter. Comes off for transport and for the arm on a table", (0.46, 0.48, 0.53), True, "print", "PETG"),
    ("wifi_table_foot", "Wi-Fi table foot (printed)", "1", f"{WIFI_FOOT[1] - WIFI_FOOT[0]:g}×{WIFI_FOOT[3] - WIFI_FOOT[2]:g}",
     "holds wifi_mast_post beside the pod while the arm is on it; put a weight on it. Not part of the rover", (0.40, 0.42, 0.47), True, "print", "PETG"),
    ("pod_ribbon_tray", "Ribbon tray (printed)", "1", f"{POD_TRAY[1] - POD_TRAY[0]:g}×{POD_TRAY[2] + 2 * POD_TRAY_WALL[0]:g}×{POD_TRAY[4] - POD_TRAY[3]:g} (VERIFY ribbon)",
     "holds the spare HDMI ribbon under the lid, off the cables and boards; on two UPS standoffs", (0.85, 0.80, 0.55), True, "print", "PETG"),
    ("pod_lever_connector", "5-way lever connector", "2", f"{LEVER_SIZE[0]:g}×{LEVER_SIZE[2]:g}×{LEVER_SIZE[1]:g}, WAGO 221-415 or equal",
     "joins the UPS's two 5 V outputs; do not build before the bench test (HARDWARE.md 4.2)", (0.90, 0.50, 0.15), True, "bought", ""),
    ("pod_ups_cover", "UPS cover (printed)", "1", f"{POD_UPS_SIZE[0]:g}×{POD_UPS_SIZE[1]:g}×{POD_UPS_COVER_T:g}",
     "keeps cables and dropped screws off the bare cells", (0.70, 0.72, 0.76), True, "print", "PETG"),
    ("pod_mic_cap", "Microphone cap (printed)", "1", f"Ø{MIC_RING[1]:g}×{MIC_CAP_T:g} (VERIFY board)",
     "2x M2: presses the microphone and its foam ring against the front wall", (0.70, 0.60, 0.40), True, "print", "PETG"),
    ("pod_power_panel", "Pod jack and switch plate (printed)", "1",
     f"{POD_PANEL_PLATE[1] - POD_PANEL_PLATE[0]:g}×{POD_PANEL_PLATE[3] - POD_PANEL_PLATE[2]:g}×{POD_PANEL_T:g} (VERIFY holes)",
     "carries the pod UPS charge jack and switch on the left wall; 2x M3",
     (0.55, 0.50, 0.30), True, "print", "PETG"),
    ("so101_base", "SO-ARM101 base (printed)", "1",
     f"{SO101_BASE_L:g}×{SO101_BASE_W:g}×{SO101_BASE_H:g} (VERIFY)",
     "official base_so101_v2, unchanged; 4x M4 to the upper plate, or to arm_lid_adapter on the pod lid; holds the pan servo",
     (0.25, 0.27, 0.30), True, "print", "PETG"),
    ("so101_rotation_pitch", "SO-ARM101 Rotation_Pitch (printed)", "1",
     "standard (VERIFY)",
     "standard SO-ARM101 shoulder turret: carries shoulder_lift; display is decoupled onto its own mast",
     (0.85, 0.45, 0.15), True, "print", "PETG"),
    ("so101_upper_arm", "SO-ARM101 upper arm (printed)", "1",
     f"link {SO101_UPPER_ARM_LEN:g} mm (VERIFY)",
     "upper_arm_so101_v1 driven by shoulder_lift servo",
     (0.88, 0.52, 0.20), True, "print", "PETG"),
    ("so101_lower_arm", "SO-ARM101 lower arm (printed)", "1",
     f"link {SO101_LOWER_ARM_LEN:g} mm (VERIFY)",
     "lower_arm_so101_v1 driven by elbow_flex servo",
     (0.90, 0.58, 0.25), True, "print", "PETG"),
    ("so101_wrist", "SO-ARM101 wrist (printed)", "1",
     f"link {SO101_WRIST_LEN:g} mm (VERIFY)",
     "wrist_roll_so101_v1 driven by wrist_flex + wrist_roll servos",
     (0.92, 0.65, 0.30), True, "print", "PETG"),
    ("so101_gripper", "SO-ARM101 gripper (printed)", "1",
     f"jaw {SO101_GRIPPER_LEN:g} mm (VERIFY)",
     "SO-ARM101 fixed + moving_jaw_so101_v1 gripper",
     (0.94, 0.72, 0.35), True, "print", "PETG"),
    ("arm_nut_frame", "Arm nut frame (printed)", "1",
     f"{ARM_FRAME_X[1] - ARM_FRAME_X[0]:g}×{2 * 31.75 + ARM_FRAME_RAIL_W + 0.5:g}×{ARM_FRAME_BOSS[1]:g}",
     "under the upper plate, 2x M3 countersunk from above; keeps the arm's four M4 nuts from turning", (0.50, 0.45, 0.35), True, "print", "PETG"),
    ("arm_lid_adapter", "Arm adapter for the pod lid (printed)", "1",
     f"{ARM_ADAPTER_L:g}×{ARM_ADAPTER_W:g}×{ARM_ADAPTER_T:g}",
     "table mode: 4x M3 + 2 pins to the lid, 4x M4 inserts for the arm. Not on the rover", (0.50, 0.45, 0.35), True, "print", "PETG"),
    ("wrist_cam_stand", "Stand for the wrist camera (printed)", "1",
     f"{STAND_FOOT[0]:g}×{STAND_FOOT[1]:g}, lens {STAND_LENS_Z:g} high (VERIFY board)",
     "holds the 32×32 camera board on a table, looking down", (0.55, 0.45, 0.30), True, "print", "PETG"),
    ("table_plate", "Table foot plate", "1", f"{TABLE_PLATE[0]:g}×{TABLE_PLATE[1]:g}×{TABLE_PLATE[2]:g} plywood",
     "table mode: under the pod, 5x M4 from below, 4 rubber feet; needed for the arm. Drill from the paper template", (0.80, 0.68, 0.48), True, "cut", "plywood"),
    ("sts3215_servo", "STS3215 C018 12V servo", "8",
     f"{STS3215_BODY[0]:g}×{STS3215_BODY[1]:g}×{STS3215_BODY[2]:g}, {STS3215_STALL_KGCM_12V:g} kg·cm (VERIFY)",
     "6x SO-ARM101 joints (1:345) + display pan (ID8, mast base) + display tilt (ID7, mast cradle); direct 12V 3S",
     (0.15, 0.35, 0.75), True, "bought", ""),
    ("vesa_bracket", "VESA 75×75 tilt bracket (printed)", "1",
     f"{VESA_BRACKET_W:g}×{VESA_BRACKET_H:g}×{VESA_BRACKET_T:g}, {VESA_PITCH:g}×{VESA_PITCH:g} M4 (VERIFY)",
     "yoke on both horns of the tilt servo; carries display_housing on 4x M4, with a cable notch at +Y",
     (0.45, 0.75, 0.45), True, "print", "PETG"),
    ("display_lcd", "7in HDMI LCD (H)", "1",
     f"{DISPLAY_PANEL_W:g}×{DISPLAY_PANEL_H:g}×{DISPLAY_T:g} (VERIFY), "
     f"holes {DISPLAY_HOLE_PITCH_Y:g}×{DISPLAY_HOLE_PITCH_Z:g}, "
     f"{DISPLAY_CURRENT_A:g} A @ 5 V (VERIFY)",
     "face/status panel in display_housing; HDMI and touch from the Pi, 5 V from pod_buck",
     (0.08, 0.10, 0.14), True, "bought", ""),
    ("display_housing", "Display housing front (printed)", "1",
     f"{DISPLAY_HOUSING_W:g}×{DISPLAY_HOUSING_H:g}×{DISPLAY_HOUSING_DEPTH:g} (VERIFY)",
     "bezel level with the glass + shell; 7in LCD on its four ears; 4x M3 inserts on top for the camera rail",
     (0.30, 0.32, 0.36), True, "print", "PETG"),
    ("display_housing_back", "Display VESA rear cover (printed)", "1",
     f"{DISPLAY_HOUSING_W:g}×{DISPLAY_HOUSING_H:g}×{DISPLAY_HOUSING_WALL_T:g}, VESA {VESA_PITCH:g}×{VESA_PITCH:g} (VERIFY)",
     "rear cover with 4x M4 VESA 75x75 brass inserts, ribbon slot, vents; 6x M3 to display_housing",
     (0.35, 0.37, 0.40), True, "print", "PETG"),
    ("display_cable_cover", "Display cable cover (printed)", "1",
     f"{BAY_Y1 - DISPLAY_HOUSING_W / 2.0:g}×{BAY_U[1] - BAY_U[0]:g}×{BAY_D[1] - BAY_D[0]:g} (VERIFY plugs)",
     "over the HDMI and USB plugs on the +Y side; 2x M3 from behind",
     (0.42, 0.44, 0.48), True, "print", "PETG"),
    ("display_ribbon_clamp", "Display ribbon clamp (printed)", "1",
     f"{RIBBON_CLAMP[0]:g}×{RIBBON_CLAMP[2] - RIBBON_CLAMP[1]:g}×{RIBBON_CLAMP[3]:g}",
     "holds the flat HDMI ribbon inside display_housing_back; 2x M2",
     (0.85, 0.80, 0.55), True, "print", "PETG"),
    ("fit_test_block", "Fit test, block (printed)", "1", "print this first",
     "bearing seat, insert, screw, nut and pin holes at the sizes used in the pod; not part of the robot",
     (0.60, 0.60, 0.60), True, "print", "PETG"),
    ("fit_test_ring", "Fit test, ring (printed)", "1", "print this first",
     "journal for the 6808-2RS bore; not part of the robot",
     (0.60, 0.60, 0.60), True, "print", "PETG"),
    ("pan_tower", "Pan tower (printed)", "1",
     f"{PAN_FLANGE:g}×{PAN_FLANGE:g}×{PAN_STOP_TOP_Z:g}, seats for 2x 6808-2RS (VERIFY fits)",
     "fixed base of the display module: 4x M3 + 2 pins to the pod lid; bearing housing, pan stops, lower cable clamp",
     (0.32, 0.34, 0.38), True, "print", "PETG"),
    ("pan_tray", "Pan servo tray (printed)", "1",
     f"plate {PAN_TRAY_PLATE_T:g} thick, 4x M2 to servo, 4x M3 lugs to tower (VERIFY servo)",
     "holds the ID8 pan servo in pan_tower; moves a little until its screws are tightened, to line the horn up",
     (0.55, 0.57, 0.60), True, "print", "PETG"),
    ("pan_hub", "Pan hub (printed)", "1",
     f"journal Ø{PAN_BEARING[0]:g}, flange Ø{PAN_HUB_FLANGE_D:g} (VERIFY fits)",
     "turns in the two bearings and carries the mast, so the servo carries no weight",
     (0.62, 0.45, 0.20), True, "print", "PETG"),
    ("pan_spacer", "Pan bearing spacer (printed)", "1",
     f"Ø{PAN_BEARING_SHOULDER_D:g}/Ø{PAN_BEARING[0]:g} × {PAN_BEARING_GAP:g}",
     "keeps the two bearing inner rings apart",
     (0.70, 0.60, 0.35), True, "print", "PETG"),
    ("pan_coupler", "Pan servo coupler (printed)", "1",
     f"Ø{PAN_BEARING_SHOULDER_D:g} × {PAN_COUPLER_T:g}, 4x M3 on Ø{SERVO_HORN_BC:g} (VERIFY servo)",
     "joins the servo horn to pan_hub and clamps the bearing inner rings",
     (0.75, 0.40, 0.25), True, "print", "PETG"),
    ("pan_bearing", "Pan bearing 6808-2RS", "2",
     f"{PAN_BEARING[0]:g}×{PAN_BEARING[1]:g}×{PAN_BEARING[2]:g}",
     "carry the display's weight and any push on it",
     (0.70, 0.72, 0.75), False, "bought", ""),
    ("dock_pin", "Dock locating pin, steel", "2",
     f"Ø{DOCK_DOWEL_D[1]:g} and Ø{DOCK_DOWEL_D[0]:g} × {DOCK_DOWEL_LEN:g}",
     "pressed into the pod lid; two sizes so a module fits only one way",
     (0.75, 0.77, 0.80), False, "bought", ""),
    ("cable_bar", "Cable clamp bar (printed)", "2",
     f"{CABLE_BAR_STRAP_L + 2 * CABLE_BAR_EAR[0]:g}×{CABLE_BAR_W + 2 * CABLE_BAR_EAR[1]:g}×{CABLE_BAR_T:g}, ribbon pocket {CABLE_BAR_POCKET[0]:g}×{CABLE_BAR_POCKET[1]:g} (VERIFY)",
     "lies between ribbon and strap at the tower and mast clamps, so the strap cannot crease the flat HDMI ribbon",
     (0.85, 0.80, 0.55), True, "print", "PETG"),
    ("display_mast", "Display mast (printed)", "1",
     f"pan axis X={DISPLAY_MAST_X:g}, tilt axis {DISPLAY_TILT_OFFSET_X:g} ahead and {DISPLAY_TILT_OFFSET_Z:g} above the lid (VERIFY)",
     "post on pan_hub + cradle for the ID7 tilt servo + upper and tilt-joint cable clamps",
     (0.40, 0.42, 0.46), True, "print", "PETG"),
    ("display_top_rail", "Camera rail on the display (printed)", "1",
     f"{2 * RAIL_PLATE[3]:g}×{RAIL_PLATE[1] - RAIL_PLATE[0]:g}×{RAIL_PLATE[2]:g}",
     "on top of display_housing, 4x M3; 4x M3 inserts take the adapter of any camera", (0.45, 0.47, 0.51), True, "print", "PETG"),
    ("display_camera_adapter", "Camera adapter for the Gemini 2 (printed)", "1",
     f"{2 * DEPTH_CAM_PLATE[0]:g}×{DEPTH_CAM_FRONT_D + DEPTH_CAM_BODY_D + DEPTH_CAM_POST[1] + DEPTH_CAM_POST[2] - RAIL_PLATE[0]:g}",
     "on display_top_rail, 4x M3; holds the camera by its rear face. Another camera needs only another adapter", (0.36, 0.38, 0.42), True, "print", "PETG"),
    ("depth_camera_display", "Depth and colour camera, Orbbec Gemini 2", "1",
     f"{DEPTH_CAM_BODY_W:g}×{DEPTH_CAM_BODY_H:g}×{DEPTH_CAM_BODY_D:g} mm (VERIFY); the user's choice, not ordered",
     "vision, look-and-* and the only obstacle sensor; USB 3 to a blue Pi port; 2x M3 in its rear face",
     (0.10, 0.50, 0.25), True, "bought", ""),
    ("depth_camera_cable", "USB 3 cable, A to C, 1 m", "1",
     f"about {DEPTH_CAM_CABLE[0]:g} thick, smallest bend {DEPTH_CAM_CABLE[2]:g} (VERIFY: example values, no cable chosen)",
     "blue Pi port to the camera, through both joints; the model shows its plug and first bend", (0.12, 0.12, 0.14), True, "bought", ""),
    ("wrist_camera_mount", "Wrist camera mount (printed)", "1",
     "official file (VERIFY)", "official hex-nut mount for a 32×32 USB camera, printed unchanged; 2x M3 to the gripper",
     (0.55, 0.45, 0.30), True, "print", "PETG"),
    ("wrist_camera", "Wrist RGB camera (bought)", "1",
     f"board {WRIST_CAM_BOARD[0]:g}×{WRIST_CAM_BOARD[1]:g} (VERIFY)",
     "eye-in-hand RGB for the last part of a grasp; USB, flex loop at the wrist",
     (0.62, 0.35, 0.20), True, "bought", ""),
]
PART_BY_ID = {
    pid: {
        "id": pid, "name": name, "qty": qty, "dims": dims,
        "purpose": purpose, "color": color, "verify": verify,
        "process": process, "material": material,
    }
    for pid, name, qty, dims, purpose, color, verify, process, material in PARTS
}


def corner_label(sx: int, sy: int) -> str:
    """'FL'/'FR'/'RL'/'RR' for sx=+1 front/-1 rear, sy=+1 left/-1 right."""
    return WHEEL_LABEL[(sx, sy)]

# --------------------------------------------------------------------------
# Derived geometry: computed, do not edit
# --------------------------------------------------------------------------
WHEEL_R = WHEEL_DIA / 2.0

# Outboard face of the bracket's vertical plate.
BRACKET_FACE_Y = TRACK / 2.0 - WHEEL_WIDTH / 2.0 - COUPLING_LEN
# Inboard end of the motor body. Must stay > 0 or the left and right motors
# collide on the centreline -- this is what really sets the track width.
MOTOR_INBOARD_Y = BRACKET_FACE_Y - BRACKET_T - MOTOR_LEN
# The bracket foot, measured from the outboard end to the inboard end.
BRACKET_FOOT_INNER_Y = BRACKET_FACE_Y - BRACKET_T - BRACKET_FOOT_L
BRACKET_FOOT_CY = BRACKET_FACE_Y - BRACKET_T - BRACKET_FOOT_L / 2.0

# Deck heights above the floor.
AXLE_Z = WHEEL_R                        # 40.0
BASE_Z = AXLE_Z + MOTOR_AXLE_FROM_FOOT  # underside of the base plate
BASE_TOP_Z = BASE_Z + PLATE_T
UPPER_Z = BASE_TOP_Z + DECK_GAP
UPPER_TOP_Z = UPPER_Z + UPPER_T

# Dock bracket front face, derived from the plate front edge (X = +PLATE_L/2).
DOCK_FACE_INNER_X = PLATE_L / 2.0 + DOCK_FACE_CLEAR
DOCK_FACE_OUTER_X = DOCK_FACE_INNER_X + DOCK_FACE_T
DOCK_PIN_TIP_X = DOCK_FACE_OUTER_X + DOCK_PIN_PROTRUDE

# Pod base + deck-mounted SO-ARM101 + decoupled display mast + cameras.
POD_BASE_BOTTOM_Z = UPPER_TOP_Z             # 132.0 when mounted on rover upper_plate
POD_BASE_TOP_Z = POD_BASE_BOTTOM_Z + POD_BASE_H  # 188.0
SO101_BASE_X = ARM_PAN_X + (SO101_BASE_FRONT - SO101_BASE_REAR) / 2.0     # middle of its base
SO101_BASE_BOTTOM_Z = UPPER_TOP_Z           # straight on the plate
SO101_BASE_TOP_Z = SO101_BASE_BOTTOM_Z + SO101_BASE_H  # 204.0
SO101_SHOULDER_Z = SO101_BASE_TOP_Z + SO101_SHOULDER_DZ  # 251.0
SO101_SHOULDER_X = ARM_PAN_X + SO101_SHOULDER_DX         # 152.4, arm turned straight ahead
ARM_DOCK_BOLTS = [(ARM_PAN_X + x, ARM_DOCK_Y + y) for x, y in SO101_BASE_HOLES]   # world; holes in the upper plate
ARM_DOCK_LID_SHOULDER_X = ARM_DOCK_LID_X + SO101_SHOULDER_DX   # arm on the pod lid
ARM_DOCK_LID_SHOULDER_Z = POD_BASE_TOP_Z + ARM_ADAPTER_T + SO101_BASE_H + SO101_SHOULDER_DZ

DISPLAY_TILT_AXIS_X = DISPLAY_MAST_X + DISPLAY_TILT_OFFSET_X
DISPLAY_TILT_AXIS_Z = POD_BASE_TOP_Z + DISPLAY_TILT_OFFSET_Z
DISPLAY_HOUSING_BACK_X = DISPLAY_TILT_AXIS_X + VESA_STANDOFF_DX
DISPLAY_HOUSING_FRONT_X = DISPLAY_HOUSING_BACK_X + DISPLAY_HOUSING_DEPTH
DISPLAY_FRONT_X = DISPLAY_HOUSING_FRONT_X
DISPLAY_BACK_X = DISPLAY_FRONT_X - DISPLAY_T
DISPLAY_CENTRE_Z = DISPLAY_TILT_AXIS_Z
DISPLAY_TOP_Z = DISPLAY_CENTRE_Z + DISPLAY_HOUSING_H / 2.0
DISPLAY_BOTTOM_Z = DISPLAY_CENTRE_Z - DISPLAY_HOUSING_H / 2.0
DEPTH_CAM_CENTRE_Z = DISPLAY_TOP_Z + DEPTH_CAM_MOUNT_H + DEPTH_CAM_BODY_H / 2.0
DEPTH_CAM_FRONT_X = DISPLAY_FRONT_X - DEPTH_CAM_FRONT_D
DEPTH_CAM_BODY_X = DEPTH_CAM_FRONT_X - DEPTH_CAM_BODY_D
DEPTH_CAM_TOP_Z = DISPLAY_TOP_Z + DEPTH_CAM_MOUNT_H + DEPTH_CAM_BODY_H

# Display-sweep corners in pan/tilt space: (dx from mast axis, dy, dz from
# tilt axis). Housing dy=+-88.5, cable bay dy=116, camera rail dy=+-66, camera dy=+-45.
# Used by display_sweep_point() over pan x tilt.
DISPLAY_SWEEP_CORNERS_3D: dict[str, tuple[float, float, float]] = {}
for _dx in (DISPLAY_HOUSING_BACK_X - DISPLAY_MAST_X, DISPLAY_HOUSING_FRONT_X - DISPLAY_MAST_X):
    for _dy in (-DISPLAY_HOUSING_W / 2.0, DISPLAY_HOUSING_W / 2.0):
        for _dz in (-DISPLAY_HOUSING_H / 2.0, DISPLAY_HOUSING_H / 2.0):
            DISPLAY_SWEEP_CORNERS_3D[f"housing_{_dx:g}_{_dy:g}_{_dz:g}"] = (_dx, _dy, _dz)
for _dx in BAY_D:
    for _dz in BAY_U:
        DISPLAY_SWEEP_CORNERS_3D[f"bay_{_dx:g}_{_dz:g}"] = (DISPLAY_FRONT_X - _dx - DISPLAY_MAST_X, BAY_Y1, _dz)
for _dy in (-DEPTH_CAM_MOUNT_W / 2.0, DEPTH_CAM_MOUNT_W / 2.0):
    DISPLAY_SWEEP_CORNERS_3D[f"rail_top_{_dy:g}"] = (
        DISPLAY_FRONT_X - RAIL_PLATE[0] - DISPLAY_MAST_X, _dy,
        DISPLAY_TOP_Z + RAIL_PLATE[2] - DISPLAY_TILT_AXIS_Z)
for _dx in (DEPTH_CAM_BODY_X - DEPTH_CAM_POST[1] - DEPTH_CAM_POST[2] - DISPLAY_MAST_X, DEPTH_CAM_FRONT_X - DISPLAY_MAST_X):
    for _dy in (DEPTH_CAM_Y - DEPTH_CAM_BODY_W / 2.0, DEPTH_CAM_Y + DEPTH_CAM_BODY_W / 2.0):
        for _dz in (DISPLAY_TOP_Z - DISPLAY_TILT_AXIS_Z, DEPTH_CAM_TOP_Z - DISPLAY_TILT_AXIS_Z):
            DISPLAY_SWEEP_CORNERS_3D[f"depthcam_{_dx:g}_{_dy:g}_{_dz:g}"] = (_dx, _dy, _dz)
del _dx, _dy, _dz


def _rot_xz(dx: float, dz: float, deg: float) -> tuple[float, float]:
    """Rotate (dx, dz) about the tilt (Y) axis; +deg looks up."""
    import math

    t = math.radians(deg)
    return (dx * math.cos(t) - dz * math.sin(t),
            dx * math.sin(t) + dz * math.cos(t))


def display_sweep_point(dx_mast: float, dy: float, dz: float,
                        pan_deg: float, tilt_deg: float) -> tuple[float, float, float]:
    """World (x, y, z) of a display corner (given rel. mast axis / tilt axis)
    after tilt about the Y axis, then pan about the mast Z axis.
    +tilt looks up; +pan rotates the display face toward -Y (clockwise
    seen from above) — sign only matters for sweep clearance symmetry."""
    import math

    rx, rz = _rot_xz(dx_mast - DISPLAY_TILT_OFFSET_X, dz, tilt_deg)
    dx2 = rx + DISPLAY_TILT_OFFSET_X
    p = math.radians(pan_deg)
    return (DISPLAY_MAST_X + dx2 * math.cos(p) - dy * math.sin(p),
            dx2 * math.sin(p) + dy * math.cos(p),
            DISPLAY_TILT_AXIS_Z + rz)


def display_tilt_torque_kgcm(tilt_deg: float) -> float:
    """Gravity torque on the tilt servo; the camera height matters as well."""
    dx, _dz = _rot_xz(DISPLAY_TILTING_CG_DX, DISPLAY_TILTING_CG_DZ, tilt_deg)
    return DISPLAY_TILTING_MASS_G * dx / 10000.0


def display_tilt_torque_worst_kgcm() -> float:
    lo, hi = int(DISPLAY_TILT_MECH_DOWN_DEG), int(DISPLAY_TILT_MECH_UP_DEG)
    return max(abs(display_tilt_torque_kgcm(d)) for d in range(lo, hi + 1))


def display_swept_top_z() -> float:
    """Highest point of the display + top cameras over tilt (pan keeps Z)."""
    top = DISPLAY_TILT_AXIS_Z
    deg = DISPLAY_TILT_MECH_DOWN_DEG
    while deg <= DISPLAY_TILT_MECH_UP_DEG:
        for dx_mast, _dy, dz in DISPLAY_SWEEP_CORNERS_3D.values():
            top = max(top, display_sweep_point(dx_mast, _dy, dz, 0.0, deg)[2])
        deg += 1.0
    return top


def pod_internal_boxes() -> dict[str, tuple[float, float, float, float, float, float]]:
    """What stands inside the pod: (x0, x1, y0, y1, z0, z1), pod frame."""
    speaker = (SPEAKER_T, SPEAKER_L, SPEAKER_W)
    mic = (MIC_MODULE[2], MIC_MODULE[1], MIC_MODULE[0])
    items = {
        "pod_ups": (*POD_UPS_LOCAL, *POD_UPS_SIZE, POD_UPS_Z),
        "pi5_board": (*POD_PI5_LOCAL, *POD_PI5_SIZE, POD_PI5_Z),
        "servo_bus_adapter": (*SERVO_ADAPTER_LOCAL, SERVO_ADAPTER_SIZE[0], SERVO_ADAPTER_SIZE[1],
                              SERVO_ADAPTER_SIZE[2], SERVO_ADAPTER_Z - 2.0),
        "audio_amp": (*AUDIO_AMP_LOCAL, *AUDIO_AMP_SIZE, POD_SHELL_T),
        "speaker_driver": (*POD_SPEAKER_LOCAL, *speaker, SPEAKER_Z),
        "mic_inmp441": (*POD_MIC_LOCAL, *mic, POD_MIC_Z),
        "pod_buck": (*POD_BUCK_LOCAL, *POD_BUCK_SIZE, POD_SHELL_T),
    }
    return {name: (cx - dx / 2.0, cx + dx / 2.0, cy - dy / 2.0, cy + dy / 2.0, z0, z0 + dz)
            for name, (cx, cy, dx, dy, dz, z0) in items.items()}


def pod_ribbon_length() -> float:
    """Flat HDMI ribbon from its end piece at the Pi to the lid slot, along its middle, without the spare."""
    py1 = POD_PI5_LOCAL[1] + POD_PI5_SIZE[1] / 2.0
    hdmi = POD_PI5_LOCAL[0] + POD_PI5_SIZE[0] / 2.0 - POD_HDMI_X[1]
    _, _, long, inside = HDMI_MICRO_END
    r, quarter = RIBBON_BEND_MIN, RIBBON_BEND_MIN * 1.5708
    z0 = POD_PI5_Z + POD_BOARD_T + 1.65
    z1 = POD_TRAY[3] + POD_TRAY_WALL[1] + 0.5
    slot = DISPLAY_MAST_X - POD_BASE_CENTRE_X + DOCK_CABLE_SLOT_DX + DOCK_CABLE_SLOT[0] / 2.0
    return (-(py1 + 1.4 + long - inside)                    # out of the end piece, to the fold on the middle line
            + (POD_RIBBON_RISE_X - r - hdmi) + quarter      # forward, and up
            + (z1 - z0 - 2 * r) + quarter
            + (POD_RIBBON_RISE_X - r - slot))               # back to the slot


def pod_keepouts() -> dict[str, tuple[float, float, float, float, float, float]]:
    """Room kept free for plugs, leads and hands (allowances, pod frame)."""
    px1 = POD_PI5_LOCAL[0] + POD_PI5_SIZE[0] / 2.0           # Pi: front (SD card) end
    px0 = POD_PI5_LOCAL[0] - POD_PI5_SIZE[0] / 2.0
    py1 = POD_PI5_LOCAL[1] + POD_PI5_SIZE[1] / 2.0           # Pi: HDMI side
    top = POD_PI5_Z + POD_BOARD_T                            # Pi: board top
    ux1 = POD_UPS_LOCAL[0] + POD_UPS_SIZE[0] / 2.0
    ax0 = SERVO_ADAPTER_LOCAL[0] - SERVO_ADAPTER_SIZE[0] / 2.0
    ax1 = SERVO_ADAPTER_LOCAL[0] + SERVO_ADAPTER_SIZE[0] / 2.0
    ay0 = SERVO_ADAPTER_LOCAL[1] - SERVO_ADAPTER_SIZE[1] / 2.0
    ay1 = SERVO_ADAPTER_LOCAL[1] + SERVO_ADAPTER_SIZE[1] / 2.0
    sx = DISPLAY_MAST_X - POD_BASE_CENTRE_X + DOCK_CABLE_SLOT_DX
    sw, sl = DOCK_CABLE_SLOT[0] / 2.0, DOCK_CABLE_SLOT[1] / 2.0
    half = CABLE_BUNDLE_D / 2.0
    hdmi, usbc = px1 - POD_HDMI_X[1], px1 - 11.2             # HDMI-A-2: HDMI-A-1 is only 14.6 from USB-C
    hw, ht, hl, hin = HDMI_MICRO_END
    hz = top + 1.65                                          # middle of the socket
    tw = POD_TRAY[2] / 2.0
    jx, jz, _ = POD_PANEL_JACK
    kx, kz, _ = POD_PANEL_SWITCH
    wall = POD_BASE_W / 2.0 - POD_SHELL_T
    front = POD_BASE_L / 2.0 - POD_SHELL_T
    return {
        "usb and network plugs": (px0 - 43.0, px0 - 3.0, py1 - 56.0, py1 - 2.0, top, top + 16.0),
        "usb-c plug": (usbc - 6.5, usbc + 6.5, py1, py1 + 32.0, top - 3.5, top + 6.0),
        "hdmi plug": (hdmi - hw / 2.0 - 0.4, hdmi + hw / 2.0 + 0.4, py1, py1 + 1.4 + hl - hin + 0.5, hz - ht / 2.0 - 1.0, hz + ht / 2.0 + 1.0),
        "pin header plugs": (px1 - 59.0, px1 - 5.0, py1 - 56.5, py1 - 49.0, top, top + POD_PI5_SPACER),
        # past the edge of the M.2 board, which is open 4.9 beside the header
        "pin header wires": (px1 - 57.5, px1 - 7.0, py1 - 58.5, py1 - 51.5, top + POD_PI5_SPACER, top + 28.0),
        "sd card": (px1, px1 + 10.0, py1 - 36.0, py1 - 20.0, POD_PI5_Z - 3.0, top),
        "ups leads": (ux1 - 8.0, ux1 + 1.5, POD_UPS_LOCAL[1] - 21.0, POD_UPS_LOCAL[1] + 21.0, POD_UPS_Z, 34.0),
        # screw terminal only: a plug in the jack would hit the HDMI end piece, and USB-C is not used in the pod
        "adapter power wires": (ax1, ax1 + 14.0, ay0 + 16.8, ay0 + 24.8, SERVO_ADAPTER_Z, 20.0),
        "servo plugs": (ax0 - 14.0, ax0 + 5.5, ay0, ay1, SERVO_ADAPTER_Z, 30.0),
        "charge jack": (jx - 8.5, jx + 8.5, wall - 30.0, wall, jz - 8.5, jz + 8.5),
        "switch": (kx - 8.5, kx + 8.5, wall - 30.0, wall, kz - 8.5, kz + 8.5),
        "ribbon fold": (hdmi - 6.0, POD_RIBBON_RISE_X - 5.0, -6.0, 6.0, hz - 1.0, hz + 1.5),
        "ribbon going up": (POD_RIBBON_RISE_X - 5.0, POD_RIBBON_RISE_X + 2.0, -6.0, 6.0, hz - 1.0, 38.0),
        "ribbon run": (POD_TRAY[0] + POD_TRAY_WALL[0], POD_TRAY[1] - POD_TRAY_WALL[0], -tw, tw,
                       POD_TRAY[3] + POD_TRAY_WALL[1], POD_TRAY[4]),            # in the tray, with its spare
        "ups header plug and wires": (*UPS_HEADER, POD_UPS_Z + POD_BOARD_T, 43.0),
        "lever connector wires": (LEVER_X[0], LEVER_X[1] + LEVER_SIZE[0], LEVER_Y, LEVER_Y + LEVER_SIZE[1], POD_SHELL_T + LEVER_SIZE[2] + 1.0, 42.0),
        "microphone wires": (50.0, front - MIC_RING[2] - MIC_CAP_T, POD_MIC_LOCAL[1] - 7.0, POD_MIC_LOCAL[1] + 7.0,
                             POD_MIC_Z + 2.0, POD_MIC_Z + 16.0),
        "amp wires": (AUDIO_AMP_LOCAL[0] - 11.0, AUDIO_AMP_LOCAL[0] + 11.0, AUDIO_AMP_LOCAL[1] - 10.0,
                      AUDIO_AMP_LOCAL[1] + 10.0, POD_SHELL_T + AUDIO_AMP_SIZE[2], 40.0),
        "2 A fuse holder": (20.0, 52.0, 43.0, 55.0, 27.5, 39.5),        # HARDWARE.md 4.2; no holder chosen
        "cable run": (sx - half, sx + half, py1 - 2.0, -sl, POD_CABLE_RUN_Z - half, POD_CABLE_RUN_Z + half),
        "cable drop": (sx - sw, sx + sw, -sl, sl, 0.0, POD_BASE_H),
    }


# Overall size including wheels, the display/camera, SO-ARM101 upright reach,
# and (frontmost of all) the dock pogo pin tips.
SO101_UPRIGHT_TOP_Z = (SO101_SHOULDER_Z + SO101_UPPER_ARM_LEN
                       + SO101_LOWER_ARM_LEN + SO101_WRIST_LEN + SO101_GRIPPER_LEN)
OUTER_FRONT_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0,
                    DISPLAY_FRONT_X, DEPTH_CAM_FRONT_X, DOCK_PIN_TIP_X)
OUTER_REAR_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0, -ESTOP_BUTTON[0])     # the Wi-Fi mast ends 2 before the button
OUTER_L = OUTER_FRONT_X + OUTER_REAR_X
OUTER_W = TRACK + WHEEL_WIDTH
OUTER_H = max(display_swept_top_z(), SO101_UPRIGHT_TOP_Z)

# Mecanum turning constant k = Lx + Ly (used by the kinematics, not the frame).
K_MECANUM = WHEELBASE / 2.0 + TRACK / 2.0


def check() -> list[str]:
    """Return the findings that must hold for this layout to work."""
    out = []
    out.append(
        f"motor inboard end at Y={MOTOR_INBOARD_Y:.1f} mm, so the gap between "
        f"the left and right motors is {2 * MOTOR_INBOARD_Y:.1f} mm"
    )
    if MOTOR_INBOARD_Y < 2.0:
        out.append("  FAIL: motors collide on the centreline -- increase TRACK")
    out.append(
        f"bracket foot spans Y={BRACKET_FOOT_INNER_Y:.1f}..{BRACKET_FACE_Y:.1f} mm"
    )
    if BRACKET_FOOT_INNER_Y < -(PLATE_W / 2.0):
        out.append("  FAIL: bracket foot hangs off the plate")
    out.append(
        f"axle at Z={AXLE_Z:.1f} mm, base plate underside at Z={BASE_Z:.1f} mm, "
        f"upper deck top at Z={UPPER_TOP_Z:.1f} mm (camera-only; no lidar)"
    )
    bracket_bottom = BASE_Z - BRACKET_FACE_H
    out.append(
        f"ground clearance: {bracket_bottom:.1f} mm under the bracket faces "
        f"(lowest point), {AXLE_Z - MOTOR_DIA / 2.0:.1f} mm under the motors, "
        f"{BASE_Z:.1f} mm under the plate"
    )
    wheel_inner = TRACK / 2.0 - WHEEL_WIDTH / 2.0
    out.append(
        f"wheel inner face clears the plate edge by "
        f"{wheel_inner - PLATE_W / 2.0:.1f} mm"
    )
    if wheel_inner - PLATE_W / 2.0 < 3.0:
        out.append("  WARN: wheel nearly rubs the plate edge -- check WHEEL_WIDTH")
    shaft_tip = BRACKET_FACE_Y - BRACKET_T + MOTOR_SHAFT_LEN
    engage = shaft_tip - BRACKET_FACE_Y
    out.append(
        f"shaft engages the coupling by {engage:.1f} mm "
        f"(coupling spans Y={BRACKET_FACE_Y:.1f}..{wheel_inner:.1f})"
    )
    if engage < 12.0:
        out.append("  WARN: short shaft engagement in coupling -- check MOTOR_SHAFT_LEN")
    # Pod base internal cavity check: every component must fit inside the
    # inner cavity and not collide with any sibling.
    cav_x = POD_BASE_L / 2.0 - POD_SHELL_T
    cav_y = POD_BASE_W / 2.0 - POD_SHELL_T
    cav_z0, cav_z1 = POD_SHELL_T, POD_BASE_H - POD_LID_T
    boxes = {**pod_internal_boxes(), **pod_keepouts()}
    for name, (x0, x1, y0, y1, z0, z1) in boxes.items():
        if name == "cable drop":         # goes through floor and lid by design
            z0, z1 = cav_z0, cav_z1
        if x0 < -cav_x or x1 > cav_x or y0 < -cav_y or y1 > cav_y or z0 < cav_z0 or z1 > cav_z1:
            out.append(f"  FAIL: pod_base {name} escapes inner cavity")
    # A plug may enter the box of the board it belongs to, nothing else.
    own = {"usb and network plugs": "pi5_board", "usb-c plug": "pi5_board", "hdmi plug": "pi5_board",
           "pin header plugs": "pi5_board", "pin header wires": "pi5_board", "sd card": "pi5_board", "ups leads": "pod_ups",
           "ups header plug and wires": "pod_ups", "adapter power wires": "servo_bus_adapter", "servo plugs": "servo_bus_adapter",
           "amp wires": "audio_amp", "microphone wires": "mic_inmp441"}
    names = list(boxes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if own.get(b) == a:
                continue
            p, q = boxes[a], boxes[b]
            if all(p[k] < q[k + 1] - 1e-6 and q[k] < p[k + 1] - 1e-6 for k in (0, 2, 4)):
                out.append(f"  FAIL: pod_base {a} overlaps {b}")
    straight = POD_BASE_H - DOCK_BOSS_DEPTH - POD_CABLE_RUN_Z
    out.append(f"cables under the lid slot: {straight:g} mm to turn up in, bend radius {CABLE_BEND_R:g} wanted")
    if straight < CABLE_BEND_R:
        out.append("  FAIL: the cable run is too high to turn up into the lid slot")
    pod_x0 = POD_BASE_CENTRE_X - POD_BASE_L / 2.0
    pod_x1 = POD_BASE_CENTRE_X + POD_BASE_L / 2.0
    pod_y = POD_BASE_W / 2.0
    out.append(
        f"pod_base: {POD_BASE_L:g}×{POD_BASE_W:g}×{POD_BASE_H:g} mm PETG at "
        f"X={pod_x0:g}..{pod_x1:g}, Y=±{pod_y:g}, Z={POD_BASE_BOTTOM_Z:g}..{POD_BASE_TOP_Z:g} "
        f"(Pi 5, UPS 3S direct 5V/3S, 1x speaker, INMP441 mic, Bus Servo Adapter)"
    )
    if any(abs(sx) < POD_BASE_L / 2.0 + 4.0 and abs(sy) < pod_y
           for sx, sy in ((x - POD_BASE_CENTRE_X, y) for x, y in STANDOFF_POS)):
        out.append("  FAIL: pod_base fouls corner deck standoffs")
    # The arm's base stands on the upper plate, between the pod and the front edge.
    arm_x0, arm_x1 = ARM_PAN_X - SO101_BASE_REAR, ARM_PAN_X + SO101_BASE_FRONT
    out.append(f"arm base on the upper plate: X={arm_x0:g}..{arm_x1:g}, Y={ARM_DOCK_Y - SO101_BASE_W / 2.0:g}..{ARM_DOCK_Y + SO101_BASE_W / 2.0:g}, "
               f"{arm_x0 - pod_x1:g} ahead of the pod (VERIFY on the real arm)")
    if arm_x0 - pod_x1 < 20.0 or arm_x1 > UPPER_L / 2.0 or abs(ARM_DOCK_Y) + SO101_BASE_W / 2.0 > UPPER_W / 2.0:
        out.append("  FAIL: the arm's base does not fit between the pod and the plate's edges, with 20 for its leads")
    if any(UPPER_L / 2.0 - abs(x) < 10.0 or UPPER_W / 2.0 - abs(y) < 10.0 for x, y in ARM_DOCK_BOLTS):
        out.append("  FAIL: an arm bolt is less than 10 from the plate's edge")
    # Between the decks, two reserved or placed boxes must not share space.
    import itertools
    import math as _math

    rooms = {"e-stop": ESTOP_ROOM, "START": START_ROOM, "relay": RELAY_ROOM, "load switch": LOAD_SWITCH_ROOM}
    ux, uy, ul, uw, uh = LAYOUT_UPS
    rooms["robot UPS"] = (ux - ul / 2, ux + ul / 2, uy - uw / 2, uy + uw / 2, UPPER_Z - LAYOUT_UPS_GAP - uh, UPPER_Z - LAYOUT_UPS_GAP)
    rooms["ESP32"] = (LAYOUT_ESP32_POS[0] - LAYOUT_ESP32_SIZE[0] / 2, LAYOUT_ESP32_POS[0] + LAYOUT_ESP32_SIZE[0] / 2,
                      -LAYOUT_ESP32_SIZE[1] / 2, LAYOUT_ESP32_SIZE[1] / 2, BASE_TOP_Z, BASE_TOP_Z + 21.0)
    rooms["ESP32's USB plug"] = (-130.0, rooms["ESP32"][0], -16.0, 16.0, BASE_TOP_Z, BASE_TOP_Z + 21.0)
    for i, (bx, by) in enumerate(LAYOUT_BTS_CENTRES):
        rooms[f"driver {i + 1}"] = (bx - LAYOUT_BTS_SIZE[0] / 2, bx + LAYOUT_BTS_SIZE[0] / 2, by - LAYOUT_BTS_SIZE[1] / 2, by + LAYOUT_BTS_SIZE[1] / 2,
                                    BASE_TOP_Z, BASE_TOP_Z + 41.0)
    for a, b in itertools.combinations(rooms, 2):
        p, q = rooms[a], rooms[b]
        if all(p[k] < q[k + 1] - 1e-6 and q[k] < p[k + 1] - 1e-6 for k in (0, 2, 4)):
            out.append(f"  FAIL: between the decks, {a} and {b} share space")
    for n in ("e-stop", "START", "relay", "load switch", "ESP32"):
        p, q = rooms[n], ROVER_PACK_ROOM
        if all(p[k] < q[k + 1] - 1e-6 and q[k] < p[k + 1] - 1e-6 for k in (0, 2, 4)):
            out.append(f"  FAIL: the bigger battery's space and {n} overlap")
    for n, (x0, x1, y0, y1, _z0, z1) in rooms.items():
        for x, y in POD_BASE_BOLTS:
            if z1 > UPPER_Z - 10.0 and _math.hypot(max(x0 - x, x - x1, 0.0), max(y0 - y, y - y1, 0.0)) < 8.0:
                out.append(f"  FAIL: {n} takes the spanner's room at the pod's bolt {x:g}, {y:g}")
    # Dock bracket: ears must cover their bolt holes without covering the
    # charge inlet between them; the front face must clear the plate edge.
    ear_in_y = min(abs(y) for _x, y in DOCK_BRACKET_POS) - DOCK_EAR_W / 2.0
    inlet_clear = ear_in_y - CHARGE_INLET_D / 2.0
    bolt_rear_margin = DOCK_BRACKET_POS[0][0] - DOCK_BRACKET_REAR_X
    out.append(
        f"dock bracket: PETG ears at Y=+/-25 (rear edge X={DOCK_BRACKET_REAR_X:g}, "
        f"{bolt_rear_margin:g} mm behind the M3 holes) clear the charge inlet "
        f"by {inlet_clear:g} mm; front face inner X={DOCK_FACE_INNER_X:g} "
        f"({DOCK_FACE_CLEAR:g} mm clear of the plate edge), bottom "
        f"Z={DOCK_FACE_BOTTOM_Z:g}; {DOCK_PIN_COUNT}x pogo pins pitch "
        f"{DOCK_PIN_PITCH:g} at Z={DOCK_PIN_Z:g}, tips X={DOCK_PIN_TIP_X:g} (VERIFY)"
    )
    if inlet_clear < 2.0:
        out.append("  FAIL: dock-bracket ears would cover the charge inlet")
    if DOCK_FACE_CLEAR < 1.0:
        out.append("  FAIL: dock-bracket front face rubs the base-plate edge")
    if DOCK_FACE_BOTTOM_Z < 5.0:
        out.append("  FAIL: dock-bracket face bottom too close to the floor")
    if min(abs(y) for _x, y in DOCK_BRACKET_POS) <= DOCK_PIN_PITCH / 2.0:
        out.append("  FAIL: pogo pins must sit inboard of the bolt ears")
    out.append(
        "mecanum X-config: FL=L, FR=R, RL=R, RR=L -- see templates"
    )
    # SO-ARM101 deck-mounted in front of the pod + decoupled pan/tilt mast.
    # 3D sweep: pan (mast Z axis) x tilt (Y axis) over the mechanical ranges;
    # corners must clear the pod lid and the arm turret/base boxes.
    swept_top = display_swept_top_z()
    min_z_over_pod = POD_BASE_TOP_Z + 1000.0
    swept_min_z = DISPLAY_TILT_AXIS_Z + 1000.0
    turret_hit = False
    pan = -DISPLAY_PAN_MECH_DEG
    while pan <= DISPLAY_PAN_MECH_DEG:
        tilt = DISPLAY_TILT_MECH_DOWN_DEG
        while tilt <= DISPLAY_TILT_MECH_UP_DEG:
            for dx_mast, dy, dz in DISPLAY_SWEEP_CORNERS_3D.values():
                wx, wy, wz = display_sweep_point(dx_mast, dy, dz, pan, tilt)
                swept_min_z = min(swept_min_z, wz)
                if (pod_x0 - 5.0 <= wx <= pod_x1 + 5.0
                        and abs(wy) <= pod_y + 5.0):
                    min_z_over_pod = min(min_z_over_pod, wz - POD_BASE_TOP_Z)
                # The arm's base, 5 larger all round. check_pod.py checks the parked arm.
                if (arm_x0 - 5.0 <= wx <= arm_x1 + 5.0 and abs(wy - ARM_DOCK_Y) <= SO101_BASE_W / 2.0 + 5.0
                        and wz < SO101_BASE_TOP_Z + 5.0):
                    turret_hit = True
            tilt += 5.0
        pan += 5.0
    # The dock pattern must fit the lid (its centre is the pan axis, for display and arm).
    if not (pod_x0 <= DISPLAY_MAST_X - PAN_FLANGE / 2.0
            and DISPLAY_MAST_X + PAN_FLANGE / 2.0 <= pod_x1):
        out.append("  FAIL: pan tower flange overhangs the pod lid")
    slot_x0 = DOCK_CABLE_SLOT_DX - DOCK_CABLE_SLOT[0] / 2.0
    slot_x1 = DOCK_CABLE_SLOT_DX + DOCK_CABLE_SLOT[0] / 2.0
    if slot_x1 > -PAN_FLANGE / 2.0 or slot_x1 > ARM_ADAPTER_DX:
        out.append("  FAIL: lid cable slot is covered by the tower flange or the arm adapter")
    if DISPLAY_MAST_X + slot_x0 < pod_x0 + POD_SHELL_T + 2.0:
        out.append("  FAIL: lid cable slot runs into the pod's rear wall")
    if PAN_STOP_DEG <= DISPLAY_PAN_MECH_DEG:
        out.append("  FAIL: pan stop is inside the pan range")
    for dx, dy in DOCK_BOLT_POS + DOCK_DOWEL_POS:
        wx, wy = DISPLAY_MAST_X + dx, dy
        if not (pod_x0 + 2.0 <= wx <= pod_x1 - 2.0 and abs(wy) <= pod_y - 2.0):
            out.append("  FAIL: universal dock pattern outside the pod lid")
    lid_plate_x0 = DISPLAY_MAST_X + ARM_ADAPTER_DX
    lid_plate_x1 = lid_plate_x0 + ARM_ADAPTER_L
    if lid_plate_x0 < pod_x0 or lid_plate_x1 > pod_x1:
        out.append("  FAIL: arm module plate overhangs the pod lid (lid dock)")
    # Lid-dock parked fold must stay above the pod lid.
    import math as _math

    _a1 = _math.radians(SO101_PARK_LID_A1_DEG)
    _a2 = _math.radians(SO101_PARK_LID_A2_DEG)
    _elb = (ARM_DOCK_LID_SHOULDER_X + SO101_UPPER_ARM_LEN * _math.sin(_a1),
            ARM_DOCK_LID_SHOULDER_Z + SO101_UPPER_ARM_LEN * _math.cos(_a1))
    _wri = (_elb[0] + SO101_LOWER_ARM_LEN * _math.sin(_a2),
            _elb[1] + SO101_LOWER_ARM_LEN * _math.cos(_a2))
    if min(_elb[1], _wri[1]) < POD_BASE_TOP_Z + 10.0 or _wri[0] < pod_x0 - 5.0:
        out.append("  FAIL: arm lid-dock parked fold hits the pod lid/rear edge")
    torque = display_tilt_torque_worst_kgcm()
    out.append(
        f"SO-ARM101 on the upper plate, pan axis at X={ARM_PAN_X:g}, Y={ARM_DOCK_Y:g}: base "
        f"{SO101_BASE_L:g}×{SO101_BASE_W:g}×{SO101_BASE_H:g}, pan +/-{SO101_PAN_SOFT_DEG:g}° "
        f"(mech +/-{SO101_PAN_MECH_DEG:g}°), shoulder at (X={SO101_SHOULDER_X:g}, Z={SO101_SHOULDER_Z:g}); "
        f"decoupled display mast at X={DISPLAY_MAST_X:g} on pod lid: ID8 pan +/-{DISPLAY_PAN_SOFT_DEG:g}° "
        f"soft, ID7 tilt at (X={DISPLAY_TILT_AXIS_X:g}, Z={DISPLAY_TILT_AXIS_Z:g}), tilt "
        f"{DISPLAY_TILT_MECH_DOWN_DEG:g}..+{DISPLAY_TILT_MECH_UP_DEG:g}° mech"
    )
    out.append(
        f"VESA {VESA_PITCH:g}×{VESA_PITCH:g} display + camera: "
        f"housing {DISPLAY_HOUSING_W:g}×{DISPLAY_HOUSING_H:g}×{DISPLAY_HOUSING_DEPTH:g} "
        f"at X={DISPLAY_HOUSING_BACK_X:g}..{DISPLAY_HOUSING_FRONT_X:g}, "
        f"Z={DISPLAY_BOTTOM_Z:g}..{DISPLAY_TOP_Z:g}, camera top Z={DEPTH_CAM_TOP_Z:g} "
        f"(swept top Z={swept_top:.1f}); "
        f"pan x tilt sweep clears pod lid by {min_z_over_pod:.1f} mm, "
        f"swept bottom Z={swept_min_z:.1f} (arm base top Z={SO101_BASE_TOP_Z:g})"
    )
    if min_z_over_pod < 10.0:
        out.append("  FAIL: panning/tilting display gets too close to pod_base top")
    if turret_hit:
        out.append("  FAIL: panning/tilting display sweep hits the arm turret/base zone")
    if swept_min_z < SO101_BASE_TOP_Z + 40.0:
        out.append("  FAIL: sweeping display gets too close to the deck-mounted arm base/turret zone")
    out.append(
        f"display tilt torque {torque:.2f} kg·cm worst case "
        f"({DISPLAY_TILTING_MASS_G:g} g, {DISPLAY_TILTING_CG_DX:g} mm ahead and "
        f"{DISPLAY_TILTING_CG_DZ:g} mm above the tilt axis, VERIFY) vs "
        f"12V STS3215 C018 rated {STS3215_RATED_KGCM:g} and stall {STS3215_STALL_KGCM_12V:g} kg·cm"
    )
    if torque > STS3215_RATED_KGCM / 2.0:
        out.append("  FAIL: display tilt load exceeds half of the STS3215's rated torque")
    if not (DISPLAY_TILT_STOP_DEG[0] < DISPLAY_TILT_MECH_DOWN_DEG and DISPLAY_TILT_MECH_UP_DEG < DISPLAY_TILT_STOP_DEG[1]):
        out.append("  FAIL: a tilt stop is inside the tilt range")
    out.append(
        f"overall {OUTER_L:.0f} × {OUTER_W:.0f} × {OUTER_H:.0f} mm, "
        f"mecanum k = {K_MECANUM:.0f} mm"
    )
    return out


if __name__ == "__main__":
    print("\n".join(check()))
