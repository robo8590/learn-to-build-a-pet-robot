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

CABLE_HOLE_D = 22.0
CABLE_HOLE_POS = [(46.0, -49.0), (-20.0, -48.0)]    # base plate, both between the pack and the fuses: hub cables, charging wires
UPPER_CABLE_HOLE_POS = [(52.0, -50.0)]     # beside the arm's adapter box, above a cable hole of the base plate: its two USB cables and the 12 V lead

MOTOR_SLOT_L = 8.0              # fore/aft squaring adjustment, ±4 mm
MOTOR_WIRE_SLOT = (22.0, 10.0)  # oval cable pass, just inboard of the motor
MOTOR_WIRE_SLOT_Y = {1: 8.0, -1: 31.0}   # centre offset from the centreline, front and rear: at the rear beside the e-stop

# (Legacy 2D lidar + mast removed: camera-only navigation; the freed rear
# deck carries the relocated pod_base and the display mast.)

# --------------------------------------------------------------------------
# Pod base stand + SO-ARM101 + decoupled display mast (HARDWARE.md 9.5/9.6)
#
# Layout (front = +X):
#   1. `pod_base`: printable PETG stand (160 x 184 x 70 mm) at the BACK of
#      the upper deck, housing Pi 5 (+ NVMe + active cooler), UPS Module 3S
#      (direct 5V/5A and 12V 3S, no bucks), 1x speaker, the voice board with
#      its round microphone board, a USB hub,
#      and the Waveshare Bus Servo Adapter (A). Four M4 bolts from below
#      (POD_BASE_BOLTS).
#   2. Display module, bolted to the pod lid: `pan_tower` holds two ball
#      bearings and the ID8 pan servo, `pan_hub` turns in the bearings and
#      carries `display_mast` with the ID7 tilt servo, so the display can
#      face the user while talking. DECOUPLED from the arm: panning/
#      tilting it never moves the arm and the parked arm folds below it.
#   3. `so101_*`: detachable SO-ARM101 follower, bolted straight on the upper
#      plate in front of the pod and to the left of the middle. For work on a
#      table it comes off the rover and clamps to the table like any SO-101,
#      on its own supply. It never stands on the pod.
#   4. `depth_camera_display` on `display_top_rail`: one camera for depth and
#      colour, the Orbbec Gemini 2.
#   5. `wrist_camera`: small RGB module on the SO-ARM101 gripper.
# --------------------------------------------------------------------------
POD_BASE_L = 160.0              # X length
POD_BASE_W = 184.0              # Y width
POD_BASE_H = 70.0               # Z height: 56 without the voice board and the hub
POD_SHELL_T = 3.0               # PETG shell: walls and floor
POD_LID_T = 4.0                 # PETG lid
POD_BASE_CENTRE_X = -40.0       # rover X centre (spans -120..+40, Y -92..+92)

# --------------------------------------------------------------------------
# Inside the pod. Pod frame: x, y from the pod's centre, z from its underside,
# +X front, +Y left. The Pi stands at the right with its USB sockets to the
# rear and its HDMI side to the middle; the UPS stands at the left with its
# four sockets to the rear, beside the lever connectors, the fuse, the charging
# jack and the switch; the servo adapter is in the lane between them. All cables
# to the display meet in one channel on pod_middle_plate, right behind the lid's slot.
# --------------------------------------------------------------------------
# Posts, one M3 lid screw from above and one captive M4 nut near the bottom:
# (x, y, side the nut slides in from). The front middle one has no nut: it only
# holds the lid.
POD_POSTS = [(-72.0, -84.0, 1), (-72.0, 84.0, 1), (72.0, 84.0, -1), (72.0, -84.0, -1), (72.0, 0.0, 0)]
POD_POST_D = 12.0
POD_BASE_BOLTS = [(POD_BASE_CENTRE_X + x, y) for x, y, _ in POD_POSTS if y]  # world; holes in the upper plate
M4_CLEAR_D = 4.5                           # M4 clearance hole
M4_NUT = (7.3, 3.6)                        # pocket for a M4 nut, 7 across flats and 3.2 thick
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
POD_UPS_STANDOFF = 25.0                    # M2.5 male-female, 25 body + 6 thread: hold the board down and pod_middle_plate up
POD_UPS_LOCAL = (0.5, 47.0)                # turned: its sockets look to the rear
POD_UPS_Z = 9.0                            # VERIFY: 6 free below it for the parts on its underside
POD_UPS_HOLES = (86.0, 46.0)
UPS_SOCKET_DY = {"INPUT": -14.0, "SWITCH": -4.7, "BAT": 4.7, "5V": 14.0}    # from the board's middle, along Y; they stand at its rear end
UPS_HEADER = (40.0, 45.5, 29.0, 41.0)      # VERIFY (scaled from Waveshare's photo): its 8-pin header, at the front end
SERVO_ADAPTER_SIZE = (33.0, 42.0, 14.6)    # Waveshare Bus Servo Adapter (A), standing 42 along Y
SERVO_ADAPTER_LOCAL = (-19.5, -6.0)        # power edge to the front, servo sockets to the rear. Along +Y: jack, screw terminal, USB-C
SERVO_ADAPTER_Z = 6.0                      # underside of the board; 2 of parts hang below it
SERVO_ADAPTER_HOLES = (28.0, 37.0)
SERVO_ADAPTER_BOSS_D = 5.0                 # slim: the barrel jack's legs are 2.7 from the hole centre
SPEAKER_L = 70.0                           # shop drawing: along Y
SPEAKER_W = 31.0                           # shop drawing: height, it stands on its long edge
SPEAKER_T = 16.65                          # shop drawing: depth
SPEAKER_HOLES = (64.5, 25.0)               # user: 64 to 65 x 25; shop drawing, scaled: 64 x 25. The 4.2 holes allow 0.6 each way
SPEAKER_FLANGE = (1.7, 1.0)                # corner thickness, and how far the corners sit behind the front face
SPEAKER_GAP = 4.0                          # foam ring between speaker and wall
SPEAKER_Z = 9.0                            # so a driver for the lower screws passes over the board bosses
POD_SPEAKER_LOCAL = (POD_BASE_L / 2.0 - POD_SHELL_T - SPEAKER_GAP - SPEAKER_T / 2.0, 42.0)
SPEAKER_PAD_D = 8.0                        # insert pads on the front wall

# Voice: reSpeaker Flex XVF3800, circular version. NOT BOUGHT: all sizes are
# from its maker's page and STEP files (docs/HARDWARE.md 6.1). VERIFY every one.
# The round microphone board has its own flat head on the lid's rear left
# corner: outside, away from the speaker, the fan and the servos, and on soft
# rubber. Sound holes up, parts and ribbon socket down. The ring's own frame:
# seen from above, before the turn.
MIC_ARRAY = (72.5, 52.5, 1.5, 3.5)         # VERIFY: outside, inside, board, with the ribbon socket below it
MIC_ARRAY_LOCAL = (-72.0, 84.0)            # middle, pod frame: right over the lid's corner screw
MIC_ARRAY_TURN = -45.0                     # the ribbon socket looks to the tower
MIC_ARRAY_SCREWS = [(-31.2, 0.0), (15.6, 27.1), (15.6, -27.1)]     # VERIFY: three 3.3 holes; here guide pins, no screws
MIC_ARRAY_SOUND = [(22.0, 22.0), (22.0, -22.0), (-22.0, 22.0), (-22.0, -22.0)]       # VERIFY: 1.0 wide in the maker's file
MIC_ARRAY_SOCKET = (32.0, 0.0)             # VERIFY: ribbon socket, opposite the single hole; it opens outward (read from the maker's photo)
MIC_ARRAY_SOCKET_SIZE = (5.0, 18.0)        # VERIFY: outward, across
MIC_HOLE_D = 2.5                           # through the head's top
MIC_HOLE_MOUTH = (4.1, 0.8)                # small funnel on top: width, depth
MIC_MESH = (8.4, 0.6)                      # seat for an 8 wide, 0.5 thick acoustic mesh between top and foam: diameter, depth
MIC_FOAM = (10.0, 4.0, 4.0)                # foam ring round every sound hole, squeezed to 3: outside, inside, thickness
MIC_PAD = (7.5, 3.2, 2.0)                  # soft pads under the board, round the pins: outside, inside, thickness when squeezed
MIC_RIBBON = 200.0                         # VERIFY: ribbon to the voice board, 24 wires, 0.5 apart
MIC_RIBBON_W = 12.7                        # VERIFY
HEAD_GAP = 2.5                             # above the lid
HEAD_FLOOR_T = 2.0
HEAD_WALL = 1.8
HEAD_TOP_T = 2.5
HEAD_BOARD_Z = 79.5                        # upper side of the ring, above the pod's underside
HEAD_FOAM_T = 3.0                          # squeezed foam: ring to the head's top
HEAD_OUTLINE = (40.0, 48.0, 11.0, 4.0)     # round part, reach of the nose over the ribbon, its half width, its corners
HEAD_PIN_D = 2.8                           # in the board's 3.3 holes
HEAD_SCREW = ((135.0, 45.0, -135.0), 18.5, 7.5)      # three M2.5 from below: angles, distance from the middle, boss
HEAD_GUIDE = ((20.0, 0.0), (0.0, -20.0))   # two M3x12 set screws stand in the lid, from the head's middle. They guide the head and do not touch it
HEAD_GUIDE_HOLE = 5.0                      # in its floor: 1 free all round
HEAD_GUIDE_BOSS = (7.6, 62.5)              # under the lid: diameter, underside
HEAD_TAPE = (-66.0, -46.0, 58.0, 78.0)     # one square of soft hook-and-loop tape on the lid holds the head: x0, x1, y0, y1
HEAD_CORD = (-70.0, 72.0, 2.0, 40.0)       # thin cord from lid to head, a knot at each end: x, y, holes, free length.
                                           # Shorter than the ribbon's spare, so a knock never pulls at the ribbon
HEAD_SLOT = (42.6, 15.2, 3.4)              # for the ribbon, through head and lid: distance from the middle, long, wide

# The voice board lies above the UPS on pod_middle_plate. USB side to the left wall.
VOICE_BOARD = (70.5, 52.2, 1.5, 10.6, 1.6) # VERIFY: x, y (54.2 with its sockets), board, parts above its underside, pins below it
VOICE_BOARD_LOCAL = (-6.25, 35.9)
VOICE_BOARD_SOCKETS = (-17.75, -0.25, 20.75, 1.25)     # VERIFY, x from the board's middle: 12 V screw terminal, ribbon (read from the maker's photo), speaker, USB-C
VOICE_BOARD_Z = 45.4                       # underside of the board
VOICE_BOARD_HOLES = (62.5, 44.2)           # VERIFY: four 3.3 holes, 4 in from the corners

# USB hub, on its own holder above the speaker. NOT BOUGHT.
M3_HUB_PAD = 4.0                           # pads for its holder stand this far out from the front wall
POD_HUB_Z = 43.2                           # its underside, on the shelf
POD_HUB_SIZE = (32.0, 107.0, 10.5)         # VERIFY: x, y, z. Tripp Lite U360-004-SLIM: 106 x 32 x 10 (data sheet)
POD_HUB_X = 47.5                           # its middle
POD_HUB_Y = 1.5
POD_HUB_SOCKET = (22.0, 47.0, 73.0)        # VERIFY, read from the maker's photo: middle of the three side sockets, from the end with
                                           # the hub's own cable and its micro-USB power input, here the right end. The fourth socket is in the other end
POD_HUB_PLUGS = (29.0, 34.0, 16.0)         # room for plugs: at a side socket, at the end socket, at the end with cable and power input
HUB_HOLDER = (1.8, 2.5, 37.0)              # shelf thickness, back plate thickness, rear edge of the shelf
HUB_HOLDER_Y = (-45.5, 53.5)               # both ends: 2 outside the strap slots
HUB_HOLDER_TOP = 56.5                      # of its back plate: the inner cover's front edge rests on it
HUB_HOLDER_GAP = (65.0, 7.0)               # open round the middle post: from this x, half width
HUB_PAD = ((-12.0, 49.0), (40.0, 49.0))    # y, z: insert pads on the front wall
HUB_STRAP_Y = (-38.0, 46.0)                # two straps, where the hub has no socket
HUB_STRAP_SLOT = (66.0, 69.5)              # they go through the shelf in front of the hub

# Middle plate: one flat print over the UPS and the cable tray. It keeps cables
# and dropped screws off the bare cells, carries the voice board, holds the four
# cables to the display side by side, and stores the spare USB cable round a drum.
# It lies on the cable tray and is held by the four UPS standoffs and one post.
MID_PLATE = (37.6, 2.0)                    # underside, thickness
MID_OUTLINE = ((-46.5, 32.0, -25.5, 20.0), (-46.5, 47.5, 17.0, 77.0), (-49.5, -27.0, -52.0, -25.0))   # x0, x1, y0, y1 of its rectangles
MID_POST = (-45.0, -42.0, 7.0)             # post on the shell's floor, past the Pi's unused network socket: x, y, diameter
MID_PAD_D = 8.0                            # pads under the voice board
MID_LANES = (-44.0, -28.0, -9.9, 9.3, 45.2)   # the four cables: x0, x1, y of both outsides, top. A low wall on the left; from the right the camera's cable comes in
MID_CAMERA = (-33.5, 4.7, -50.0, -26.0)    # its own channel, straight from the drum: middle, inside width, y0, y1
MID_LANE_Y = (-6.2, -2.0, 1.6, 5.4)        # camera, HDMI, display power, tilt servo
MID_LANE_Z = 41.9                          # middle of the cables on the plate
MID_BOSS_GAP = 0.6                         # that plate keeps this far from the inner cover's boss beside it, so it lifts straight out
MID_HUB_NOTCH = (-55.0, -74.0)             # corner of the drum's plate that is left out: the hub's own cable goes down there to the Pi
MID_LANE_TIE = (-42.0, 4.0)                # two slots for a cable tie over the four cables: x, width
MID_RISER = (-26.0, -9.0, -7.0, 15.5)      # opening where HDMI, display power and voice power come up
POD_REEL = (-49.5, -65.5, 44.0, 24.0, 10.4)   # drum for the spare of the camera's cable and the hub's own cable: x, y, plate, drum, height
POD_REEL_FINGER = (8.0, 2.4, (102.0, 278.0, 348.0))   # low posts at its edge: width, thickness, angles

# Inner cover: a second lid under the lid, so that the open pod shows one flat
# plate. A small door opens the fuse and the lever connectors alone.
INNER_COVER = (57.0, 1.8, 0.6)             # underside, thickness, gap to the walls
INNER_SCREWS = ((-42.0, 83.0, "left"), (61.0, 83.0, "left"), (-31.0, -83.0, "right"), (71.5, -67.0, "front"))   # x, y, wall of its boss
INNER_BOSS_D = 7.5
INNER_DOOR = (-71.6, -49.2, 20.7, 76.3)    # x0, x1, y0, y1
INNER_DOOR_LEDGE = (2.0, 0.9, 0.25)        # the door lies on a step: width, depth, gap; foam under the lid keeps it down
INNER_GROOVE = (15.5, 0.6)                  # shallow groove that shows the ribbon's place: width, depth
INNER_CABLES = (-50.5, 11.5)               # open from the rear edge to this x, half width: every plug passes, the cover comes off without unplugging
INNER_RIBBON = (-14.0, 1.0, -12.0, -8.5)   # slot for the microphone ribbon; it runs on to the cables' opening, so the cover comes off with the ribbon plugged in
RIBBON_RIB = (-31.0, -3.0, 1.5)            # the lid's rib is this much shallower over the ribbon: x0, x1, by

# Rubber-lined collar on the lid round the sleeve; slit, so that every cable can be laid in from the side.
POD_COLLAR = (-76.0, -46.5, 24.5, 2.5)     # plate on the lid: x0, x1, half length, thickness
POD_COLLAR_RING = (24.0, 16.0, 5.5, 5.5)   # outside, bore, height above the lid, slit
POD_COLLAR_LEAN = 2.6                      # its ring sits this far ahead of the slot's middle: the sleeve leans to the tower there
POD_COLLAR_SCREW_Y = 20.5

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

# Small fixed 5 V converter for the display, on foam tape. Not bought yet.
POD_BUCK_SIZE = (8.0, 43.0, 17.0)          # VERIFY: Hobbywing UBEC-3A, 43 x 17 x 7 (maker), on 1 of foam tape; it stands on its edge
POD_BUCK_LOCAL = (52.0, 54.5)
POD_BUCK_LEAD = 12.0                       # free at both ends for its leads
POD_FUSE_ROOM = (-75.0, -63.0, 65.8, 77.6, 4.0, 36.0)  # VERIFY: 2 A fuse in a holder in the wire, upright, cap up under the door
POD_CORRAL = (1.4, 7.0)                    # low walls on the floor that hold the fuse, the converter and the lever connectors: thickness, height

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

# Charging jack: in the rear wall, a push from the rover's own lead. Switch: in
# the left wall. Both screw straight into the 3 thick walls.
POD_JACK = (59.5, 28.0, 8.2)               # y, z, hole of the DC5521 charging jack (user, by hand: body 8, rim 10, 8 long behind it)
POD_SWITCH = (-55.5, 33.0, 12.2)           # x, z, hole of the push-button switch (user, by hand: body 12, rim 14, 16 long)
POD_JACK_NUT = 14.5                        # VERIFY: flat room round the hole for the jack's nut
CHARGE_ANGLE = (20.0, 11.0, 6.0, 20.0)     # VERIFY: angled 5.5/2.1 adapter in the jack: out from the wall, wide, up and down from the hole
CHARGE_CAP = (26.0, 20.0, 40.0, 2.0)       # printed cap over it: out from the wall, wide, height, wall
CHARGE_CAP_SCREW_Z = 45.0                  # one M3 above it
CHARGE_CAP_PAD = (9.0, 4.0)                # insert pad inside the wall: size, extra thickness

# Cables under the lid. They must hang straight from POD_CABLE_STRAIGHT below the
# lid's top face, so the level run before the bend cannot be higher than this.
POD_CABLE_STRAIGHT = 8.0
POD_CABLE_RUN_Z = MID_LANE_Z               # they lie on pod_middle_plate, then turn up into the slot
POD_DROP_Z = 40.0                          # up to here the whole slot is free, for the plug of the cable to the rover
POD_LID_SLACK = 40.0                       # spare length per cable; the camera's lies round the drum, HDMI's in the tray

# Round HDMI cable in the pod: straight out of the Pi's second socket (HDMI-A-2;
# the first is too close to the USB-C plug), up past the tray's side, over its
# front end, round the tray's middle rib, and up through pod_middle_plate, which
# is the tray's lid. The tray hangs from the UPS standoffs, under that plate.
PLUG_HDMI_MICRO = (18.0, 10.0, 30.0)       # VERIFY: room for the plug and its sleeve: width, thickness, beyond the socket
HDMI_CABLE_D = 2.5                         # VERIFY: thickness; the user's candidate, no cable is bought
HDMI_CABLE_BEND = 10.0                     # VERIFY: smallest bend where it lies still; its maker gives none
HDMI_CABLE_LENGTH = 800.0                  # VERIFY: 1000 is possible, its spare fits too
POD_HDMI_X = (25.8, 39.2)                  # HDMI-A-1 and HDMI-A-2, from the Pi's front (SD card) end
POD_TRAY = (-28.0, 31.0, -24.0, 8.0, 24.2, 37.6)  # box outside: above the servo adapter; ends ahead of its data pins
POD_TRAY_WALL = (1.6, 1.4)                 # walls, floor
POD_TRAY_RIB = (-13.5, 16.5)               # middle rib, x: the spare lies round it, and the floor bridges half as far in print
HDMI_TURN_R = 9.2                          # the cable's half turn beside its plug at the Pi. VERIFY: a little under HDMI_CABLE_BEND, the USB-C plug beside it leaves no more
POD_TRAY_IN = (-7.0, 0.0, 7.0)             # notch in the front end where the cable comes in: y0, y1, below the top
POD_TRAY_EAR = (2.0, 8.0)                  # flat arms to the UPS standoffs, under pod_middle_plate: thickness, width
POD_CHANNEL = (46.0, 16.4, 18.0, 1.2)      # power channel along the tray's side: front end, outer face, underside, walls
POD_CHANNEL_DROP = (-3.0, 8.0)             # hole in its floor: the servo adapter's two power wires, x

# Two 5-way lever connectors (WAGO 221-415 or equal) that split the UPS's
# battery output behind its 2 A fuse: display converter, servo adapter, voice
# board. Side by side in the rear left corner, wires up, under the door.
LEVER_SIZE = (8.4, 30.0, 18.6)             # WAGO data sheet: height, width, depth; here along X, Y, Z
LEVER_X = (-75.5, -66.8)                   # rear face of each: GND, then +
LEVER_Y = 18.0
# Three 2-way lever connectors (WAGO 221-412, size as ARM_JOINT) for open wire
# ends, on foam tape 1 thick between low walls: x0, x1, y0, y1, z0, z1.
POD_JOINTS = ((68.0, 76.4, -40.0, -26.9, 4.0, 22.6),       # 5 V minus and
              (68.0, 76.4, -26.3, -13.2, 4.0, 22.6),       # 5 V plus: display converter to the display's lead; wires up
              (-44.0, -25.4, 79.6, 88.0, 4.0, 17.1))       # the UPS's BAT wire to the 2 A fuse holder; wires to the rear
POD_JOINT_WIRES = 12.0                     # free in front of them

# 12 V STS3215 C018 servos, in the arm and the pod
STS3215_BODY = (45.2, 24.7, 35.0)          # VERIFY: Waveshare/Feetech STS3215
STS3215_MASS_G = 55.0                      # Feetech spec for the 12 V 30 kg version (ST-3215-C018): 55 +/- 1
STS3215_RATED_KGCM = 10.0                  # same spec: rated torque, 900 mA; the load to compare with, not the stall figure
STS3215_STALL_KGCM_12V = 30.0              # VERIFY: C018 12V variant (6-12.6V)

# SO-ARM101 follower. Everything here is measured in the official files
# (TheRobotStudio/SO-ARM100, commit 141aea7), which are also the files we print, so sizes
# and holes are settled. Only the built arm shows weight, cable room and how far each
# joint really turns (docs/ARM_ORDER.md, 6). cad/so101.py draws it.
SO101_COMMIT = "141aea7bcac2744d92998e30268c413202a56f96"     # of github.com/TheRobotStudio/SO-ARM100: arm_package.py takes the print files from it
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
DOCK_CABLE_SLOT = (18.0, 32.0)             # lid cable slot (X, Y)
DOCK_CABLE_SLOT_EDGE = 1.0                 # chamfer round its top and bottom edges: cables can touch them
DOCK_CABLE_SLOT_DX = -57.0                 # slot centre X, rel dock centre (spans -66..-48; -71..-53 in the pod frame)

# arm_nut_frame: under the upper plate, holds the four nuts of the arm. They press
# on the aluminium; the plastic only keeps them from turning and falling.
ARM_FRAME_X = (62.0, 148.0)                # clear of the cable pass and of the plate's edge
ARM_FRAME_RAIL_W = 15.0
ARM_FRAME_T = 5.0
ARM_FRAME_RIB = (94.0, 106.0)              # cross rib, x
ARM_FRAME_SCREWS = [(100.0, -36.0), (100.0, 36.0)]     # x, y from ARM_DOCK_Y: M3 countersunk from above, under the arm's base
ARM_FRAME_BOSS = (9.0, 8.0)                # round the M3 inserts: diameter, depth below the plate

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
MAST_STOP_UP_Y = ((-20.8, -12.8), (11.6, 19.6))    # one over each cheek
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
    ("M3x10", "flat", 6, "display_housing_back to display_housing"),
    ("M3x8", "socket", 2, "display_cable_cover to display_housing, from behind"),
    ("M3x10", "flat", 5, "lid to the shell posts, from above"),
    ("M4x16", "knurled thumb screw, head at most 16 across and 10 high, with a spring washer", 4, "rover upper plate to the nuts in the four corner posts, from below, by hand; no tool"),
    ("M3x6", "socket", 4, "speaker to the front wall, from inside, before the boards"),
    ("M2.5x8", "pan", 4, "pod_middle_plate and the cable tray's arms to the four UPS standoffs"),
    ("M2.5x6", "pan", 1, "pod_middle_plate to its post on the shell's floor"),
    ("M3x6", "socket", 4, "voice board to pod_middle_plate"),
    ("M2.5x6", "pan", 4, "pod_inner_cover to the shell"),
    ("M3x8", "flat", 2, "pod_lid_collar to the lid, after the cables"),
    ("M2.5x6", "flat", 3, "mic_head_floor to mic_head_top, from below, with the round microphone board between them"),
    ("M3x8", "socket", 1, "pod_charge_cap to the pod's rear wall"),
    ("M3x8", "flat", 2, "pod_hub_holder to the front wall, from inside, after the speaker and the Pi"),
    ("M2.5x6", "flat", 4, "shell floor to the Pi's standoffs, from below"),
    ("M3x10", "socket", 4, "wifi_mast_bracket to the shell's right rear corner post, from outside"),
    ("M3x16", "socket", 2, "wifi_mast_post to the steel nuts in wifi_mast_bracket; take these two out to remove the mast"),
    ("M3x10", "socket", 4, "display_top_rail to display_housing, from above"),
    ("M3x8", "flat", 4, "display_camera_adapter to display_top_rail, before the camera goes on"),
    ("M3x8", "socket (VERIFY: depth of the thread)", 2, "display_camera_adapter to the camera, from behind"),
    ("M2x6", "self-tapping (VERIFY)", 4, "servo adapter to the shell bosses"),
]
POD_INSERTS_M3 = 55                        # lid 4 + 2 for the microphone head's guide screws + 2 for the collar, pod_middle_plate 4, hub 2 and charging cap 1 in the shell, pan_tower 4,
                                           # pan_hub 3 + 4, shell posts 5, speaker 4, Wi-Fi bracket 4 in the shell, display_housing: back 6, camera rail 4,
                                           # cable cover 2; display_top_rail 4, for the camera adapter
POD_INSERTS_M25 = 16                       # shell: UPS 4, middle plate's post 1, inner cover 4; mic_head_top 3; display_housing: ears 4
POD_INSERTS_M4 = 4                         # display_housing_back 4
POD_HARDWARE = [                           # other bought parts for the pod: (what, quantity, where)
    ("M4 nut", 4, "in the four corner posts of the shell before the boards go in, each fixed with a drop of glue"),
    (f"M2.5 standoff, male-female, {POD_PI5_STANDOFF:g} body + 6 thread", 4,
     "replace the screws under the Pi, one at a time; the thread goes through the Pi into the brass spacers"),
    (f"M2.5 standoff, male-female, {POD_UPS_STANDOFF:g} body + 6 thread", 4, "through the UPS board into the shell; the cable tray's arms and pod_middle_plate lie on top"),
    ("M3x12 set screw, steel", 2, "stand in the lid with a drop of glue, 5 above it: they guide the microphone head and do not touch it"),
    (f"self-adhesive hook-and-loop tape, black, soft, both sides together about {HEAD_GAP:g} thick (VERIFY)", 1, f"a square of {HEAD_TAPE[1] - HEAD_TAPE[0]:g} under the microphone head: it holds the head, which comes off by hand"),
    ("thin cord, 1 thick", 1, f"lid to microphone head, {HEAD_CORD[3]:g} free between two knots: if the head is knocked off, the cord holds it, not the ribbon"),
    ("soft rubber pad, 12 across, 2.5 thick", 1, "under the microphone head, over the lid's corner screw"),
    (f"soft foam ring, {MIC_PAD[0]:g} / {MIC_PAD[1]:g}", 3, "under the round microphone board, on the pillars of mic_head_floor"),
    (f"closed-cell foam ring, {MIC_FOAM[0]:g} / {MIC_FOAM[1]:g}, {MIC_FOAM[2]:g} thick", 4, "between the round microphone board and mic_head_top, round each sound hole"),
    ("acoustic mesh, 8 across, 0.5 thick", 4, "in the seats inside mic_head_top"),
    ("black cloth tape, 10 wide", 1, "a flat tab to lift pod_cover_door with; the door is closed, so nothing under it shows"),
    ("stick-on clip for a cable of 6, black", 3, "hold the pod's charging lead under the rover's upper plate"),
    ("closed-cell foam, 2 to 5 thick", 1, "round the ribbon's slot between lid and head; strips under the lid that keep the inner cover quiet and its door shut"),
    ("angled adapter for the charging jack, 5.5/2.1 (VERIFY: Delock 80794)", 1, "stays in the pod's charging jack, under pod_charge_cap"),
    ("charging lead, DC 5.5/2.1, 0.5 m, black (VERIFY: Delock 83290)", 1, "on the rover, from the front socket to that adapter; HARDWARE.md 4.2"),
    ("hook-and-loop strap, 10 wide", 2, "USB hub to pod_hub_holder"),
    ("M3 nut, steel", 2, "slid into wifi_mast_bracket from the side, each fixed with a drop of glue"),
    ("USB 2.0 extension, 0.5 m", 1, "the pod's USB hub to the Wi-Fi mast, laid into the slot of the right wall; its socket end stands in wifi_mast_post"),
    ("foam wedge", 1, "keeps the extension's socket end still inside wifi_mast_post"),
    ("hook-and-loop strap, 12 to 15 wide", 2, "Wi-Fi adapter to wifi_mast_post"),
    ("M2.5 washer, 0.3 thick", 8, "under the display's ears; add or remove to bring the glass level with the bezel"),
    ("cable tie, 3.5 wide at most, black", 4, "1 across the four cables on pod_middle_plate, 1 round the sleeve at display_housing_back, 1 round the sleeve's end inside display_cable_cover (it takes the pull), 1 spare"),
    ("closed-cell foam tape, 1 thick", 1, "between the Wi-Fi adapter and wifi_mast_post"),
]

# How each finished part is printed and what still blocks it. export_parts.py
# writes one STL and one STEP per entry. `turn` = (axis, degrees) puts the part
# on the bed. A part is ready to order only when `waits_for` is empty; the
# numbers are items in docs/POD_MEASUREMENTS.md.
_FITS = "13 print service: bearing, pin, insert and screw fits (fit test)"
_SERVO = "1 servo: compare the printed servo sizes with the real one"
_CABLES = "4 cables: bundle thickness, and a mock-up with the real cables"
_LOAD = "5 display weight, and 3 camera weight"
_BOARDS = "6 brass spacer length, and 7 parts under the UPS board"
_WIFI = "14 Wi-Fi adapter size"
_POWER = "7 charge jack and switch: test fit, nuts; angled charging adapter"
_AUDIO = "8 speaker hole spacing"
_VOICE = "16 voice board, round microphone board and USB hub: bought and measured"
_LCD = "12 display: glass size, ear holes, socket positions"
_CAMERA = "3 camera: compare it with the drawing"
POD_PRINT = {
    # id: (face on the bed, turn, supports, waits_for)
    "pod_base_shell": ("floor down", None, "none", (_BOARDS, _AUDIO, _VOICE, _POWER, _CABLES, _FITS)),
    "pod_base_lid": ("top face down", ("X", 180), "none", (_BOARDS, _VOICE, _CABLES, _FITS)),
    "pod_middle_plate": ("flat underside down", None, "none", (_VOICE, _BOARDS, _CABLES, _FITS)),
    "pod_inner_cover": ("underside down", None, "none", (_VOICE, _FITS)),
    "pod_cover_door": ("top face down", ("X", 180), "none", (_FITS,)),
    "pod_lid_collar": ("plate down", None, "none", (_CABLES, _FITS)),
    "pod_charge_cap": ("rear face down", ("Y", -90), "none", (_POWER, _FITS)),
    "mic_head_top": ("top face down: this is the visible face", ("X", 180), "none", (_VOICE, _FITS)),
    "mic_head_floor": ("underside down", None, "none", (_VOICE, _FITS)),
    "pod_hub_holder": ("back plate down", ("Y", 90), "none", (_VOICE, _FITS)),
    "pod_cable_tray": ("top edge down", ("X", 180), "none; its floor bridges 13", (_BOARDS, _CABLES)),
    "wifi_mast_bracket": ("lower end down", None, "none", (_WIFI, _FITS)),
    "wifi_mast_post": ("on its long side, as exported", ("mast", 90), "a small one under the far half of the ledge; the cable's room bridges 12", (_WIFI, _FITS)),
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
    "display_top_rail": ("plate down", None, "none", (_FITS,)),
    "display_camera_adapter": ("plate down", None, "none", (_CAMERA, _CABLES, _FITS)),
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
    "pod_middle_plate": (0.2, 5, 5, 100),
    "pod_inner_cover": (0.2, 3, 5, 100),
    "pod_cover_door": (0.2, 3, 5, 100),
    "pod_lid_collar": (0.2, 4, 5, 60),
    "pod_charge_cap": (0.2, 4, 5, 60),
    "mic_head_top": (0.2, 4, 6, 100),
    "mic_head_floor": (0.2, 4, 5, 100),
    "pod_hub_holder": (0.2, 4, 5, 60),
    "pod_cable_tray": (0.2, 4, 5, 100),
    "wifi_mast_bracket": (0.2, 6, 6, 50),
    "wifi_mast_post": (0.2, 6, 6, 50),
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
    "display_top_rail": (0.2, 5, 5, 50),
    "display_camera_adapter": (0.2, 5, 5, 60),
    "fit_test_block": (0.2, 5, 6, 40),
    "fit_test_ring": (0.2, 6, 6, 60),
}

# Cables that cross both joints (allowances: none are bought yet).
# All of them, the round HDMI cable too, run as one bundle: over cable_bar at
# both clamps, then round the +Y side of the cradle, straight behind the display and into
# its cable cover.
CABLE_BAR_T = 3.0                          # cable_bar: thickness
CABLE_BAR_W = 20.0                         # and width, as wide as the mast's cable face
CABLE_BAR_STRAP_L = 12.4                   # strap lies between the bar's ears
CABLE_BAR_EAR = (2.5, 1.5)                 # ears: length along the cable, how far they stand out in Y
EDGE_ROUND = 2.0                           # edges a cable can touch
EDGE_ROUND_SMALL = 1.0                     # the same where there is no room for 2
CABLE_BUNDLE_D = 11.0                      # VERIFY: HDMI, display power, camera USB 3, servo lead, about 9, and a sleeve
CABLE_BEND_R = 20.0                        # VERIFY: smallest bend wanted; follow the cables bought
CABLE_PAN_LOOP = 130.0                     # free length, lower clamp to upper clamp (check_pod.py)
CABLE_TILT_LOOP = 128.0                    # free length, upper clamp to SLEEVE_FREE_Y
SLEEVE_FREE_Y = 66.0                       # from here the sleeve lies straight behind the display, into the inlet of display_cable_cover. A cable tie
# round it inside the cover is thicker than the hole and takes the pull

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
DISPLAY_TILTING_PRINT_MASS_G = 264.0       # from the CAD, as solid PETG (check_pod.py compares): housing, back, covers, yoke, rail
DISPLAY_TILTING_EXTRA_G = 60.0             # VERIFY: allowance for plugs, inserts, screws and the moving ends of the cables
DISPLAY_TILTING_CG_DX = 37.0               # CG ahead of the tilt axis (check_pod.py compares)
DISPLAY_TILTING_CG_DZ = 18.0               # CG above the tilt axis (the camera)
DEPTH_CAM_USB_LEN = 800.0                  # VERIFY: USB 3 cable, Pi 5 to the camera: about 590 with the lid's spare; the rest lies in one turn above the Pi's USB plugs. 1000 fits too: two turns of 200, 64 across

# Wrist camera: a 32 x 32 USB board. On the arm it uses the official hex-nut mount
# ("SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module"), printed from its own file.
WRIST_CAM_BOARD = (32.0, 32.0, 1.6)        # VERIFY: across, high, thick

TIP_MARGIN = 2.0                           # holding over tipping moment wanted for the pod with its display on a table

# Estimated masses (HARDWARE.md 9.3) and where they sit, without the arm: g, x, y, z.
# Prints are the CAD volumes at 1.27 g/cm3 (check_pod.py compares). VERIFY the rest on a scale:
# "pod" has 70 for speaker, servo adapter, converter, fuse, connectors, inserts and screws; "display mast"
# has two servos of 55, two bearings of about 33 and screws; "Wi-Fi mast" has 50 for the adapter.
ROVER_MASS_EST = [
    ("plates", 950.0, 0.0, 0.0, 99.0), ("brackets, standoffs, screws", 260.0, 0.0, 0.0, 75.0), ("printed holders", 320.0, 6.0, 14.0, 71.0),
    ("motors", 800.0, 0.0, 0.0, 40.0), ("wheels", 280.0, 0.0, 0.0, 40.0), ("rover battery", 350.0, 43.0, 0.0, 95.0), ("drivers", 264.0, 17.0, 0.0, 95.0),
    ("rover hub", 207.0, 0.0, 29.0, 48.0), ("relays, fuses, button, wires", 300.0, -10.0, 0.0, 90.0),
    ("Pi", 130.0, -22.0, -58.0, 150.0), ("camera and rail", 135.0, 31.0, 0.0, 459.0), ("Wi-Fi mast", 200.0, -147.0, -124.0, 227.0),
    ("display", 450.0, 35.0, 0.0, 372.0), ("display mast", 470.0, -40.0, 0.0, 275.0), ("pod", 700.0, -40.0, 1.0, 172.0),
    ("voice board and hub", 110.0, -20.0, 15.0, 183.0), ("microphone head", 50.0, -112.0, 84.0, 211.0), ("pod UPS", 210.0, -40.0, 47.0, 155.0)]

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

# --------------------------------------------------------------------------
# Rover: parts between and under the plates (HARDWARE.md 4.3, 9.10, 10).
# World coordinates: x0, x1, y0, y1, z0, z1. NOTHING HERE IS BOUGHT except the
# motor drivers and the ESP32: sizes come from the makers' drawings, VERIFY all.
# The printed holders are in rover_parts.py; each stands on the base plate.
# --------------------------------------------------------------------------
ROVER_BOSS = (9.0, 7.0)                    # round a M3 insert, hole from below: diameter, height
ROVER_DECK_H = 7.5                         # top of a hollow holder above the plate: 1.5 of plastic over the inserts, as pins and terminals can be above them; 5.5 free below for screw heads
ROVER_DECK_T = 2.0

# One button for stop, start and emergency, in the middle of the back below the
# upper plate (decided by the user). Example: Eaton M22-PVT-K02.
ESTOP_HOLE_D = 22.5
ESTOP_BUTTON = (-178.0, 0.0, 90.0, 40.0)   # face, middle, height, diameter: facing back
ESTOP_ROOM = (-153.0, -93.0, -25.0, 25.0, 71.0, 109.0)      # VERIFY: body, contacts and wires; the pod's cables pass over it
ESTOP_PANEL = (-153.0, 4.0)                # estop_bracket: outer face of its panel, thickness (Eaton: 1 to 6)
ESTOP_PANEL_UP = 30.0                      # and how far it goes above the button's middle
ESTOP_BRACKET = (52.5, -123.0, 26.5, 4.5)  # half width of the panel, front end of the feet, their inner edge, side walls
ESTOP_GUARD_X = ESTOP_BUTTON[0] - 1.0      # rear end of the guard on each side: a flat wall meets it before the button. 96 between them for a palm
ESTOP_SCREWS = [(-143.0, -37.5), (-143.0, 37.5)]            # x, y: behind the motors, so a driver reaches them

RELAY_ROOMS = [(-49.0, -15.2, 35.0, 118.0, 76.5, 113.5),   # VERIFY: two relays in sockets; pulled out to the left. 22 at the inner end for wires
               (-13.2, 20.6, 35.0, 118.0, 76.5, 113.5)]
RELAY_SOCKET = (33.2, 24.4, 36.0, 61.0)    # VERIFY: wide, high, deep; with the relay in it
RELAY_RACK = (-51.0, 22.6, 57.0, 93.0)     # x0, x1, y0, y1: under the sockets
RELAY_WALL, RELAY_WALL_H = 2.0, 16.0
RELAY_SCREWS = [(-43.0, 82.0), (12.0, 82.0), (-15.5, 66.0)]

FUSE_ROOM = (-50.0, 18.0, -100.0, -75.0, 71.0, 104.0)       # VERIFY: four holders side by side, 15 more at each end for the wires
FUSE_CAP = 25.0                            # free above them, to pull a cap
FUSE_COUNT, FUSE_PITCH, FUSE_WALL, FUSE_COMB_H = 4, 17.0, 1.8, 10.0        # VERIFY: holder 15 wide
FUSE_SCREWS = [(-33.0, -68.0), (1.0, -68.0), (-16.0, -106.0)]

LEVER_ROOMS = {"right": (47.0, 65.6, -115.0, -60.0, 71.0, 101.0),   # six: battery plus and minus
               "left": (47.0, 65.6, 43.0, 115.0, 71.0, 101.0)}      # up to eight: coils, enable, divider, charging
LEVER_WIRES = 18.0                         # in front of them
LEVER_RACK = (2.0, 14.0)                   # wall, and its height
LEVER_SCREWS = {"right": [(41.0, -106.0), (41.0, -69.0)], "left": [(41.0, 106.0), (41.0, 52.0), (70.0, 50.0)]}

# The rover's hub: StarTech ST4200USBM as an example, in an open box under the
# plate. Its plugs point to the right.
HUB_ROOM = (-58.0, 58.0, 0.0, 58.0, 35.0, 61.5)             # VERIFY
HUB_PLUGS = 45.0                           # room for the plugs, on that one side
HUB_TRAY = (3.0, 3.0)                      # walls and floor, flanges
HUB_SCREWS = [(70.0, 50.0), (70.0, -42.0), (-66.0, 50.0), (-66.0, 8.0)]    # each goes into the holder above the plate

ROVER_PACK_ROOM = (3.0, 83.0, -35.0, 35.0, 73.0, 118.0)     # VERIFY: 3S2P pack, 80 x 70 x 45 at most, on battery_tray
PACK_RIM = (2.0, 14.0)                     # rim round the pack: thickness, height above the pack's underside
PACK_STRAP = (18.0, 34.0)                  # the strap across the pack, x0, x1
PACK_SCREWS = [(8.0, -42.0), (70.0, -42.0), (8.0, 42.0), (89.0, 0.0)]

DOCK_BRACKET_POS = [(143.0, -33.0), (143.0, 33.0)]          # base plate, front edge
# Dock bracket (HARDWARE.md 10): PETG over the front edge, two M3 from below. It
# holds the rover's charging plug and, above it, the pod's charging socket. It
# MUST insulate: the plate is aluminium. The plug goes only to the pack's
# charging lead, through the 5 A fuse; the socket only to the pod's UPS.
# Version 2 may charge through pins: the block's sides beside the plug, Y = +/-13
# to +/-30 at Z 59, stay free for up to two pairs, so only this bracket changes.
DOCK_TOP_T = 8.0            # ears, on the plate
DOCK_FACE_T = 16.0          # front block along X
DOCK_FACE_W = 82.0          # along Y
DOCK_EAR_W = 14.0
DOCK_BRACKET_REAR_X = 136.5 # rear edge of the ears, ahead of the front drivers
DOCK_FACE_CLEAR = 0.5       # plate edge to the block: a bump goes into the plate, not into the screws
DOCK_FACE_BOTTOM_Z = 50.0
CHARGE_PLUG_Z = 59.0        # above the motors
FRONT_SOCKET = (0.0, 86.0, 12.0, 34.0)     # VERIFY: Y, Z of the pod's charging socket, its body's diameter and length
FRONT_SOCKET_BLOCK = (10.0, 95.0, 2.5, 5.5)   # half width, top, wall behind the body: it takes the push; slot for the lead
FRONT_LABEL = ("POD 12.6 V ONLY", 4.6, 0.6)   # engraved below the socket: text, height, depth
CHARGE_LEAD_SLOT = (-134.0, 59.5, 24.0, 15.0)   # in the upper plate, under pod_charge_cap: X, Y, long, wide. The lead's plug passes
CHARGE_LEAD = (6.0, 10.0)                  # VERIFY: the pod's charging lead (example: Delock 83290): thickness, and across its straight plug
CHARGE_PLUG = (16.2, 8.8, 24.6)            # VERIFY: Powerpole pair: across, high, deep; 0.4 of play
DOCK_HOUSING = (125.5, 19.0, 53.0, 1.5)    # rear end, half width, underside of the cover, rear wall
DOCK_COVER_T = 1.6
DOCK_TIE_WALL = (134.0, 137.0, 7.0)        # behind the charging plug: x0, x1, slot for its two wires. A cable tie round them behind the wall takes the pull
DOCK_COVER_SCREWS = [(141.0, -24.0), (141.0, 24.0)]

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
# are plate coordinates. Each holder has its own holes in the base plate
# (ROVER_HOLES below); the grid stays for later parts and cable ties.
ESP32_ROOM = (-92.9, -21.0, -34.0, 34.0, 76.5, 106.5)        # VERIFY: ESP32 on an expansion board, 70 x 66, with plugs on it
ESP32_PLUG_ROOM = (-21.0, 1.0, -15.0, 15.0, 78.0, 98.0)     # its USB plug, to the front: an angled one, 22 is too short for a straight plug and its bend
ESP32_RIM = (1.8, 3.0)                     # low edge that keeps the board in place; open at the USB end
ESP32_STRAP_X = (-52.0,)                   # slots for one strap across the board
ESP32_SCREWS = [(-83.0, 20.0), (-83.0, -20.0), (-30.0, -20.0), (-66.0, 8.0)]
IMU_TAB = (-50.0, -33.0, -59.0, -34.0)     # MPU6050 beside the ESP32, on the same part, X arrow forward
IMU_HOLES = (15.5, -46.5)                  # VERIFY: hole spacing along Y, middle
LAYOUT_ESP32_POS = ((ESP32_ROOM[0] + ESP32_ROOM[1]) / 2.0, 0.0)
LAYOUT_ESP32_SIZE = (70.0, 66.0)
LAYOUT_IMU_POS = ((IMU_TAB[0] + IMU_TAB[1]) / 2.0, IMU_HOLES[1])
LAYOUT_IMU_SIZE = (16.0, 21.0)             # VERIFY
BTS_BOARD = (50.0, 56.0, 43.0)             # VERIFY on the owned ones: room for both sizes in question, 50 x 50 x 43 (shops) and 44 x 56 x 35 (older note)
BTS_PITCH = (37.0, 43.0)                   # VERIFY: square hole patterns that the slots take, for the square board
BTS_PITCH_LONG = (38.0, 37.0, 50.0)        # VERIFY: and for the long board, across and along (from, to). Else a cable tie through the slots holds it
BTS_HEAD_ROOM = 7.2                        # round the screw heads, under the deck
BTS_STACK = (25.0, 1.6, 17.0, 7.0)         # VERIFY, estimated from pictures: heat sink (below), board, header with its plug (above), wire bend
BTS_DECK_H = {"F": 6.5, "R": 7.5}          # top of the trays; the rear ones have insert holes under the heat sink, which can be live
BTS_SKIN = 1.5                             # least plastic between heat sink and metal
BTS_HEADER_ROOM = (12.0, 40.0)             # VERIFY: the header stands at the front end of the front boards: along X, across; its wires bend up there, ahead of the nut frame's rib
LAYOUT_BTS_CENTRES = [(111.0, 50.0), (111.0, -50.0), (-77.0, 65.0), (-77.0, -65.0)]      # FL, FR, RL, RR
LAYOUT_BTS_SIZE = (50.0, 57.0)             # one tray per motor, heat sink down, plugs up
DRIVER_SCREWS = {"F": [(79.5, 43.0), (79.5, 57.0), (141.0, 50.0)],                       # x, |y|: beside the motors
                 "R": [(-82.0, 65.0), (-66.0, 50.0), (-66.0, 76.0)]}

# --------------------------------------------------------------------------
# Printed parts for the arm (arm_parts.py). From the pan axis and the underside
# of the base, from the official files: settled. Sizes of bought parts are marked VERIFY.
# --------------------------------------------------------------------------
SO101_WING_TOP = 17.5                      # the flat lattice left and right of the base; channels 2.4 deep run under it
SO101_TURN_R = 53.0                        # the turning yoke needs this radius above the wings
FUSE_BODY = (25.0, 15.0, 33.0)             # VERIFY: Littelfuse FHAC: along the wire, thick, high with its cap
ARM_BOX = (-57.0, 21.0, -125.0, -57.0)     # x0, x1, y0, y1: servo adapter and the arm's 5 A fuse, beside the base's right wing
ARM_BOX_WALL = 2.5
ARM_BOX_FLOOR_Z = 1.5                      # room for the ties under it; two felt pads of this thickness at its outer corners
ARM_BOX_TOP = 25.5                         # of the walls; its cover lies on them
ARM_BOX_COVER_T = 2.0
ARM_BOX_LEADS = 4.0                        # way for the servo leads, between the wall and the adapter
ARM_BOX_REAR = 25.0                        # free behind the adapter: wires of the screw terminal bend here
ARM_ADAPTER_Z = 8.0                        # underside of the board; 2 of parts hang below it
ARM_ADAPTER_SOCKETS = ((5.2, 14.6), (16.8, 24.8), (26.0, 38.0))     # jack, screw terminal, room for the USB-C plug (its middle 32.1), from the
                                           # board's end at the base. Waveshare's STEP file, VERIFY on the real one
ARM_ADAPTER_PARTS = [(5.2, 14.6, -0.5, 13.5, 11.0), (16.8, 24.8, -0.6, 6.2, 8.4), (27.3, 36.9, -0.8, 6.7, 3.2), (0.0, 42.0, 27.8, 33.0, 9.0),
                     (15.0, 42.0, 7.0, 27.5, 1.6)]           # same file: along the board, in from its power edge, height above it
ARM_BOX_POSTS = ((-50.0, -64.0), (14.0, -118.0))   # M3 inserts for the cover
ARM_BOX_POST_D = 8.5
ARM_BOX_FLAP = 8.5                         # the cover closes the openings for the leads down to this far below the walls' top
ARM_BOX_AIR = (2.5, 7.0)                   # slots in the cover: width, spacing
ARM_JOINT = (13.1, 8.4, 18.6)              # VERIFY: WAGO 221-412: width, height, depth. Joins the 12 V lead and the fuse holder's lead
ARM_JOINT_XY = (-22.0, -98.2)              # its wire side (it faces the rear), middle. Above the adapter's low parts
ARM_JOINT_TAPE = 1.0                       # foam tape between it and the cover, levers down
ARM_JOINT_WALL = (1.6, 5.0)                # rim on the cover round it: thickness, height
ARM_FUSE_X = -15.0                         # middle; its cap comes through the cover, so the fuse is reached from above
ARM_TONGUE = (-55.0, -28.0, -37.5)         # x0, x1, and how far it reaches over the wing
ARM_TONGUE_T = 3.0
ARM_TONGUE_R = 51.0                        # it stays outside this, away from the turning yoke
ARM_WING_EDGE = ((-55.0, -43.4), (-45.0, -43.4), (-28.0, -52.85))      # the box fits round this edge, 0.4 away: it cannot turn or slide
ARM_TONGUE_TIE = (-35.5, -42.0, 8.2, -34.0)    # one cable tie, 2.5 wide: x, y of the lattice hole, how far out it comes up again, its
                                           # direction. The underside is open only here
ARM_SCREW_ROOM = 18.6                      # free round the base's rear right screw, for a table clamp too
ARM_TIE_SLOT = (4.0, 2.0)                  # for cable ties 3.5 wide
ARM_LEAD_TIES = [(-49.0, -114.7, 5.0, "y"), (-47.0, -98.0, 8.2, "y"), (-40.5, -67.0, 5.5, "x")]      # 12 V lead, USB plug, servo leads: middle, half distance, direction

# The shoulder's stop. The arm's own range ends at -100; the stop holds it at about
# STOP_AT_DEG, so that it cannot reach a hand at the stop button. The software limit stays ahead of it.
SHOULDER_SOFT_MIN_DEG = -65.0              # the servo's own limit, ahead of the stop
STOP_AT_DEG = -70.0                        # agreed by the user: first contact, with the rubber
STOP_X = (-11.0, 14.8)                     # the motor holder's rear wall is at 15.0
STOP_HALF_W = 26.0
STOP_Z0 = 74.8                             # it stands on the yoke, which turns with it
STOP_PAD = 4.0                             # soft rubber glued on top. Without it the arm stops some degrees later
STOP_PAD_RISE = 4.26                       # the same, measured straight up on the slope
STOP_TOP = (111.8 - STOP_PAD_RISE, 121.3 - STOP_PAD_RISE)              # front, rear: parallel to the arm at STOP_AT_DEG, so it lands on the whole face
STOP_GAP = (12.0, 98.0)                    # half width and floor of the opening in the middle
STOP_CLIP_ROOM = (7.0, 15.0, 85.0, 103.0)  # x, y, z0, z1: the holder's cable clip and its cable
STOP_HOLDER_TOP = 102.8
STOP_TIE = (9.0, 1.8)                      # groove for two cable ties, side by side, round stop and motor holder
STOP_TIE_Z = 80.6

# The rover's 12 V plug for the arm, in a clip on the upper plate (hole of the grid).
ARM_SOCKET_XY = (60.0, -80.0)
ARM_SOCKET_DY = -5.5                       # middle of the clip from its screw: clear of the adapter box
ARM_SOCKET = (20.0, 12.4, 8.4, 2.5)        # VERIFY: XT30 with its sleeve: length held, width, height; wall
ARM_SOCKET_Z = 9.0
_ARM_CHOICE = "ON HOLD: the user has not chosen the arm and its servos"
_ARM_BOX_WAITS = (_ARM_CHOICE, "in hand: the arm's servo adapter (holes, sockets), its fuse holder, the WAGO 221-412 and the printed base",)
ARM_NOT_YET = ("arm_adapter_box", "arm_box_cover", "arm_socket")     # arm_package.py puts them in a folder of their own
ARM_PRINT = {                              # export_parts.py writes these only when asked by name or with --arm
    "arm_nut_frame": ("plate side down, so the screw bosses and pocket floors are on top", ("X", 180), "none; each pocket floor bridges 7", (_ARM_CHOICE, _FITS)),
    "arm_adapter_box": ("floor down", None, "under the tongue only", _ARM_BOX_WAITS),
    "arm_box_cover": ("top face down", ("X", 180), "none", _ARM_BOX_WAITS),
    "arm_socket": ("underside down", None, "none", (_ARM_CHOICE, "in hand: the XT30 plug of the arm with its sleeve")),
    "shoulder_stop": ("rear face down", ("Y", -90), "none", (_ARM_CHOICE,)),
}
ARM_PRINT_SETTINGS = {"arm_nut_frame": (0.2, 5, 6, 60), "arm_adapter_box": (0.2, 4, 5, 40), "arm_box_cover": (0.2, 4, 5, 40), "arm_socket": (0.2, 4, 5, 40), "shoulder_stop": (0.2, 6, 6, 60)}
ARM_SCREWS = [("M4x25", "socket", 4, "the arm's base to the nuts in arm_nut_frame, through the upper plate; its heads sit in the base"),
              ("M3x8", "flat", 2, "arm_nut_frame to the upper plate, from above, before the arm; countersink the plate by hand"),
              ("M2x6", "self-tapping (VERIFY)", 4, "the arm's servo adapter to arm_adapter_box"),
              ("M3x6", "flat", 2, "arm_box_cover to arm_adapter_box"),
              ("M3x8", "button, from below, before the plates go together", 1, "arm_socket to the upper plate")]
ARM_INSERTS_M3 = 5                         # arm_nut_frame 2, cover of the adapter box 2, arm_socket 1
ARM_HARDWARE = [
    ("M4 nut, steel", 4, "in arm_nut_frame"),
    ("cable tie, 2.5 wide", 1, "holds arm_adapter_box on the base's wing"),
    ("cable tie, 3.5 wide", 7, "3 for the leads in arm_adapter_box, 2 for shoulder_stop, 2 for the plug in arm_socket"),
    (f"felt pad, about 12 x 12, {ARM_BOX_FLOOR_Z:g} thick", 2, "under the outer corners of arm_adapter_box"),
    ("lever connector, 2-way, WAGO 221-412", 1, "under arm_box_cover, on foam tape 1 thick: 12 V lead to the fuse holder"),
    (f"soft rubber sheet, {STOP_PAD:g} thick, about 28 x 52", 1, "glued on shoulder_stop"),
    ("screw clamp, jaw 30 or more", 2, "table only: on the rear corners of the arm's base, outside the turning shoulder"),
]

# --------------------------------------------------------------------------
# Least plastic. check() compares these numbers, check_pod.py and check_rover.py
# measure the finished solids. Our own choice (proposed), for 0.4 nozzles.
# --------------------------------------------------------------------------
PLASTIC_MIN = 0.8                          # two lines of 0.42, or four layers of 0.2: nothing printed may be thinner
INSERT_WALL = 1.5                          # plastic all round a heat-set insert's hole
WALLS_MIN = [                              # name, thickness, least
    ("the pod's wall and floor", POD_SHELL_T, 2.4), ("the pod's lid", POD_LID_T, 3.0), ("the microphone head's wall", HEAD_WALL, 1.6),
    ("the display housing's back", DISPLAY_HOUSING_WALL_T, 2.4), ("the display cable cover's wall", BAY_WALL, 1.6), ("the cradle of the tilt servo", MAST_CRADLE_WALL, 3.0),
    ("the bearing housing", PAN_POCKET_WALL, 3.0), ("the cable tray's wall", POD_TRAY_WALL[0], 1.2), ("the relay rack's wall", RELAY_WALL, 1.6),
    ("the fuse rack's wall", FUSE_WALL, 1.6), ("a rover holder's top", ROVER_DECK_T, 1.6), ("the plastic over an insert in a rover holder", ROVER_DECK_H - M3_INSERT_DEPTH, BTS_SKIN),
    ("the ring round an insert in a rover holder", (ROVER_BOSS[0] - M3_INSERT_D) / 2.0, INSERT_WALL)]
INSERT_HOLES = [("M3", M3_INSERT_D, (3.9, 4.5)), ("M2.5", M25_INSERT_D, (3.2, 3.8)), ("M4", VESA_INSERT_D, (5.3, 5.9))]      # VERIFY: hole, and what common inserts ask for

# --------------------------------------------------------------------------
# Part registry: the shared vocabulary of STEP tree, renders, template and
# manifest. One entry per part TYPE; corner instances are named by model.py
# as "<id>_<corner>" (e.g. motor_FL, wheel_RR_L, bts7960_FR). Colours here
# are the model/render colours. `verify` marks dims not yet measured on a
# sample part.
# --------------------------------------------------------------------------
DARK, DARK2 = (0.17, 0.18, 0.195), (0.22, 0.23, 0.25)     # everything printed on the pod: black or dark grey
PARTS = [
    # id, display name, qty, key dims (mm), purpose, colour, verify, process,
    # material. `process` is what you must do to get the part: "laser" for the
    # cut plates, "print" for anything fabricated in PETG, "official" for a part of
    # the SO-ARM101 (its maker's file, from arm_package.py: our shape only encloses it,
    # so never print ours), "bought" for vendor parts. `material` is blank where the vendor decides it.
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
    ("rover_battery", "Rover battery", "1", "3S2P pack, at most 80×70×45 (VERIFY)",
     "motors, arm, ESP32 and USB hub; not bought yet", (0.82, 0.34, 0.14), True, "bought", ""),
    ("pod_ups", "UPS Module 3S + cells (pod)", "1", "93×60×24 without the acrylic panels, 3×18650",
     "pod power in pod_base: 5V/5A to the Pi, 3S battery output (2 A at most) to the two display servos and pod_buck",
     (0.80, 0.35, 0.15), False, "bought", ""),
    ("servo_bus_adapter", "Bus Servo Adapter (A)", "1",
     f"{SERVO_ADAPTER_SIZE[0]:g}×{SERVO_ADAPTER_SIZE[1]:g}×{SERVO_ADAPTER_SIZE[2]:g} (VERIFY)",
     "Waveshare UART/USB TTL bus adapter in pod_base; powers the 2 display servos, sends data to all 8",
     (0.28, 0.32, 0.58), True, "bought", ""),
    ("esp32_carrier", "ESP32-S3 on its expansion board", "1", "70×66×30 with plugs (VERIFY)",
     "motor loop, encoders, IMU, watchdog; ESP32 bought, expansion board not", (0.20, 0.55, 0.30), True, "bought", ""),
    ("imu", "MPU6050 IMU", "1", f"{LAYOUT_IMU_SIZE[1]:g}×{LAYOUT_IMU_SIZE[0]:g} (VERIFY)",
     "yaw rate for odometry fusion; 2x M2.5 on esp32_tray", (0.10, 0.40, 0.65), True, "bought", ""),
    ("bts7960", "BTS7960 motor driver", "4", f"{BTS_BOARD[0]:g}×{BTS_BOARD[1]:g}×{BTS_BOARD[2]:g} (VERIFY)",
     "H-bridge per motor, heat sink down on closed plastic (it can be live), plugs up; bought", (0.30, 0.30, 0.55), True, "bought", ""),
    ("driver_tray_front", "Motor driver tray, front (printed)", "2", "71×57×7 (VERIFY board)",
     "one front driver on four nylon spacers; 3x M3 from below, beside the motor", (0.52, 0.50, 0.68), True, "print", "PETG"),
    ("driver_tray_rear", "Motor driver tray, rear (printed)", "2", "50×57×7 (VERIFY board)",
     "one rear driver on four nylon spacers; 3x M3 from below", (0.52, 0.50, 0.68), True, "print", "PETG"),
    ("battery_tray", "Rover battery tray (printed)", "1", "82×70, rim 14 high (VERIFY pack)",
     "4x M3 from below; one strap holds the pack", (0.72, 0.60, 0.50), True, "print", "PETG"),
    ("esp32_tray", "ESP32 tray (printed)", "1", "72×93×11 (VERIFY board)",
     "ESP32 board under one strap, and the IMU; 4x M3 from below", (0.45, 0.62, 0.50), True, "print", "PETG"),
    ("speaker_driver", "Mini speaker 3W 8R (bought)", "1",
     f"{SPEAKER_W:g}×{SPEAKER_L:g}×{SPEAKER_T:g} (VERIFY)",
     "1x enclosed 3W 8-ohm speaker (hshop), screwed behind the front grille of pod_base",
     (0.55, 0.55, 0.60), True, "bought", ""),
    ("mic_array", "Round microphone board", "1", f"Ø{MIC_ARRAY[0]:g} / Ø{MIC_ARRAY[1]:g} × {MIC_ARRAY[3]:g} (VERIFY)",
     "four microphones of the reSpeaker Flex XVF3800, in the flat head on the lid; ribbon to the voice board; not bought yet", (0.12, 0.45, 0.35), True, "bought", ""),
    ("voice_board", "Voice board", "1", f"{VOICE_BOARD[0]:g}×54.2×{VOICE_BOARD[3] + VOICE_BOARD[4]:g} (VERIFY)",
     "reSpeaker Flex XVF3800 main board above the UPS: hears past the robot's own voice and plays the speaker; not bought yet", (0.16, 0.32, 0.55), True, "bought", ""),
    ("pod_usb_hub", "USB hub in the pod", "1", f"{POD_HUB_SIZE[1]:g}×{POD_HUB_SIZE[0]:g}×{POD_HUB_SIZE[2]:g} (VERIFY)",
     "USB 2: voice board and Wi-Fi adapter to one socket of the Pi; not bought yet", (0.22, 0.24, 0.28), True, "bought", ""),
    ("estop_switch", "Stop button", "1", f"hole Ø{ESTOP_HOLE_D:g}, two contacts, e.g. Eaton M22-PVT-K02 (VERIFY)",
     "one button for stop, start and emergency: cuts the wheels and the arm through two relays; the arm then drops", (0.85, 0.15, 0.12), True, "bought", ""),
    ("estop_bracket", "Stop button bracket (printed)", "1", f"{2 * ESTOP_BRACKET[0]:g}×{ESTOP_BRACKET[1] - ESTOP_GUARD_X:g}×{ESTOP_BUTTON[2] + ESTOP_PANEL_UP - 69:g} (VERIFY button)",
     "carries the button at the middle of the back; 2x M3 from below", (0.62, 0.55, 0.35), True, "print", "PETG"),
    ("motor_relay", "Motor relay in its socket", "2", f"{RELAY_SOCKET[0]:g} wide, {RELAY_SOCKET[3]:g} long, 40 A (VERIFY)",
     "two in series, held through the stop button; pull out to the left", (0.35, 0.35, 0.40), True, "bought", ""),
    ("relay_rack", "Relay rack (printed)", "1", f"{RELAY_RACK[1] - RELAY_RACK[0]:g}×{RELAY_RACK[3] - RELAY_RACK[2]:g} (VERIFY sockets)",
     "two relay sockets, one cable tie each; 3x M3 from below", (0.50, 0.52, 0.58), True, "print", "PETG"),
    ("fuse_holder", "Fuse holder in the wire", "4", "25×15×33 (VERIFY)",
     "main 20 A, charging 5 A, hub 2 A, coils 1 A", (0.25, 0.40, 0.35), True, "bought", ""),
    ("fuse_rack", "Fuse rack (printed)", "1", f"{FUSE_COUNT} places, {FUSE_PITCH:g} apart (VERIFY holder)",
     "fuse holders side by side, caps up; 3x M3 from below", (0.45, 0.58, 0.54), True, "print", "PETG"),
    ("rover_lever_connector", "Lever connector", "12", "WAGO 221-415 and 221-413",
     "the rover's wire joints: no solder, no crimping", (0.90, 0.50, 0.15), True, "bought", ""),
    ("lever_rack_right", "Lever connector rack, right (printed)", "1", "six connectors",
     "battery plus and minus; 2x M3 from below", (0.70, 0.55, 0.40), True, "print", "PETG"),
    ("lever_rack_left", "Lever connector rack, left (printed)", "1", "up to eight connectors",
     "small wires; 3x M3 from below, one of them also holds rover_hub_tray", (0.70, 0.55, 0.40), True, "print", "PETG"),
    ("rover_hub", "USB hub of the rover", "1", "115×57.3×26.3, StarTech ST4200USBM (VERIFY)",
     "ESP32, wrist camera and the arm's adapter to the pod; runs on the battery's voltage; not bought yet", (0.22, 0.24, 0.28), True, "bought", ""),
    ("rover_hub_tray", "Rover hub tray (printed)", "1", f"{HUB_ROOM[1] - HUB_ROOM[0]:g}×{HUB_ROOM[3] - HUB_ROOM[2]:g}×{WHEEL_DIA / 2 + MOTOR_AXLE_FROM_FOOT - HUB_ROOM[4] + HUB_TRAY[0]:g} (VERIFY hub)",
     "open box under the base plate; 4x M3 from below", (0.50, 0.50, 0.56), True, "print", "PETG"),
    ("charge_plug", "Rover charging plug", "1", "Powerpole pair, 15.8×8.4×24.6 (VERIFY)",
     "in the front of dock_bracket; to the pack's charging lead only, 5 A fuse", (0.75, 0.15, 0.15), True, "bought", ""),
    ("dock_bracket", "Dock bracket (printed)", "1", f"{DOCK_FACE_W:g} wide, over the front edge (VERIFY plug and socket)",
     "holds the rover's charging plug and the pod's charging socket; insulates; 2x M3 from below", (0.60, 0.60, 0.62), True, "print", "PETG (insulating)"),
    ("dock_cover", "Dock bracket cover (printed)", "1", f"{2 * DOCK_HOUSING[1]:g} wide, {DOCK_COVER_T:g} thick",
     "closes the plug's wires from below; 2x M3", (0.50, 0.50, 0.54), True, "print", "PETG (insulating)"),
    ("pod_front_socket", "Pod charging socket at the front", "1", f"DC 5.5/2.1, body Ø{FRONT_SOCKET[2]:g} (VERIFY)",
     "above the rover's own plug, in dock_bracket; 12.6 V for the pod's UPS only, through the lead under the upper plate", (0.08, 0.08, 0.09), True, "bought", ""),
    ("pod_base_shell", "Pod base shell (printed)", "1",
     f"{POD_BASE_L:g}×{POD_BASE_W:g}×{POD_BASE_H - POD_LID_T:g}, walls {POD_SHELL_T:g} (VERIFY boards)",
     "PETG base stand housing Pi 5, UPS 3S, 1x speaker, voice board, USB hub, servo adapter; M4 nuts in its posts hold it down",
     DARK, True, "print", "PETG"),
    ("pod_base_lid", "Pod base top lid (printed)", "1",
     f"{POD_BASE_L:g}×{POD_BASE_W:g}×{POD_LID_T:g}, ribs {POD_RIB[1]:g} deep (VERIFY fits)",
     "removable PETG top deck: seat of the pan tower (4x M3 inserts, 2 pins) and of the microphone head, cable slot; 5x M3 into the shell posts",
     DARK2, True, "print", "PETG"),
    ("pod_buck", "Small fixed 5 V converter", "1", f"{POD_BUCK_SIZE[0]:g}×{POD_BUCK_SIZE[1]:g}×{POD_BUCK_SIZE[2]:g} (VERIFY)",
     "UPS battery output to 5 V for the display alone; not bought yet", (0.20, 0.45, 0.60), True, "bought", ""),
    ("wifi_adapter", "USB Wi-Fi adapter, Comfast CF-922AC", "1", f"{WIFI_SIZE[1]:g}×{WIFI_SIZE[2]:g}×{WIFI_SIZE[0]:g} (VERIFY)",
     "the Pi's own Wi-Fi is too weak on the robot; upright on a mast at the right rear corner, on a short USB 2.0 extension", (0.15, 0.15, 0.17), True, "bought", ""),
    ("wifi_mast_bracket", "Wi-Fi mast bracket (printed)", "1", f"{WIFI_FLANGE[2] - WIFI_FLANGE[1]:g} high, round the pod's right rear corner",
     "4x M3 into the shell's corner post; stays on the pod", DARK, True, "print", "PETG"),
    ("wifi_mast_post", "Wi-Fi mast post (printed)", "1", f"{WIFI_PLATE[3] - WIFI_POST[3]:g} high, {WIFI_PLATE[1]:g} wide (VERIFY adapter)",
     "2x M3 to the bracket; two straps hold the adapter. Comes off for transport", DARK, True, "print", "PETG"),
    ("pod_cable_tray", "Cable tray (printed)", "1", f"{POD_TRAY[1] - POD_TRAY[0]:g}×{POD_TRAY[3] - POD_TRAY[2]:g}×{POD_TRAY[5] - POD_TRAY[4]:g} (VERIFY place and cable)",
     "spare HDMI cable below pod_middle_plate, and the power channel beside it; its arms lie on the UPS standoffs", DARK2, True, "print", "PETG"),
    ("pod_lever_connector", "5-way lever connector", "2", f"{LEVER_SIZE[0]:g}×{LEVER_SIZE[2]:g}×{LEVER_SIZE[1]:g}, WAGO 221-415 or equal",
     "splits the UPS's battery output, behind the 2 A fuse, to display converter, servo adapter and voice board (HARDWARE.md 4.2)", (0.90, 0.50, 0.15), True, "bought", ""),
    ("pod_wire_joint", "2-way lever connector", "3", f"{ARM_JOINT[0]:g}×{ARM_JOINT[1]:g}×{ARM_JOINT[2]:g} (VERIFY), WAGO 221-412",
     "joins open wire ends: two at the display converter's output, one between the UPS's BAT wire and the 2 A fuse holder", (0.90, 0.50, 0.15), True, "bought", ""),
    ("pod_middle_plate", "Middle plate (printed)", "1", f"{MID_OUTLINE[1][1] + POD_REEL[2] / 2 - POD_REEL[0]:g} long, plate {MID_PLATE[1]:g} (VERIFY board)",
     "covers the bare cells, carries the voice board, keeps the display's cables side by side, drum for the spare USB cable", DARK2, True, "print", "PETG"),
    ("pod_inner_cover", "Inner cover (printed)", "1", f"{POD_BASE_L - 2 * POD_SHELL_T - 2 * INNER_COVER[2]:g}×{POD_BASE_W - 2 * POD_SHELL_T - 2 * INNER_COVER[2]:g}×{INNER_COVER[1]:g}",
     "one flat plate over everything when the lid is open; 4x M2.5", DARK2, True, "print", "PETG"),
    ("pod_cover_door", "Door in the inner cover (printed)", "1", f"{INNER_DOOR[1] - INNER_DOOR[0] - 2 * INNER_DOOR_LEDGE[2]:g}×{INNER_DOOR[3] - INNER_DOOR[2] - 2 * INNER_DOOR_LEDGE[2]:g}×{INNER_COVER[1]:g}",
     "lifts out by hand: the 2 A fuse and the lever connectors, with the cells still covered", DARK, True, "print", "PETG"),
    ("pod_lid_collar", "Sleeve collar on the lid (printed)", "1", f"{POD_COLLAR[1] - POD_COLLAR[0]:g}×{2 * POD_COLLAR[2]:g}×{POD_COLLAR_RING[2]:g} (VERIFY bundle)",
     "closes the lid's slot round the cable sleeve; 2x M3", DARK, True, "print", "PETG"),
    ("pod_charge_cap", "Cap over the pod's charging plug (printed)", "1", f"{CHARGE_CAP[0]:g}×{CHARGE_CAP[1]:g}×{CHARGE_CAP_SCREW_Z + 5:g} (VERIFY plug)",
     "covers the angled adapter behind the pod; 1x M3", DARK, True, "print", "PETG"),
    ("mic_head_top", "Microphone head, top (printed)", "1", f"Ø{2 * HEAD_OUTLINE[0]:g}×{HEAD_BOARD_Z + HEAD_FOAM_T + HEAD_TOP_T - POD_BASE_H - HEAD_GAP:g} (VERIFY board)",
     "flat round head on the lid's rear left corner, over the round microphone board; held by hook-and-loop tape, comes off by hand", DARK, True, "print", "PETG"),
    ("mic_head_floor", "Microphone head, floor (printed)", "1", f"Ø{2 * (HEAD_OUTLINE[0] - HEAD_WALL):g}, {HEAD_FLOOR_T:g} thick (VERIFY board)",
     "closes the head from below; 3x M2.5", DARK2, True, "print", "PETG"),
    ("pod_hub_holder", "USB hub holder (printed)", "1", f"{HUB_HOLDER_Y[1] - HUB_HOLDER_Y[0]:g} wide (VERIFY hub)",
     "shelf above the speaker, 2x M3 to the front wall; two straps hold the hub", DARK2, True, "print", "PETG"),
    ("so101_base", "SO-ARM101 base (official file)", "1",
     f"{SO101_BASE_L:g}×{SO101_BASE_W:g}×{SO101_BASE_H:g}",
     "Base_SO101 and Base_motor_holder_SO101; 4x M4 to the upper plate; holds the pan servo",
     (0.25, 0.27, 0.30), False, "official", "PETG"),
    ("so101_rotation_pitch", "SO-ARM101 Rotation_Pitch (official file)", "1",
     "official file",
     "Rotation_Pitch_SO101 and Motor_holder_SO101_Base; carries the shoulder servo",
     (0.85, 0.45, 0.15), False, "official", "PETG"),
    ("so101_upper_arm", "SO-ARM101 upper arm (official file)", "1",
     f"link {SO101_UPPER_ARM_LEN:g} mm",
     "Upper_arm_SO101, driven by the shoulder servo",
     (0.88, 0.52, 0.20), False, "official", "PETG"),
    ("so101_lower_arm", "SO-ARM101 lower arm (official file)", "1",
     f"link {SO101_LOWER_ARM_LEN:g} mm",
     "Under_arm_SO101 and Motor_holder_SO101_Wrist, driven by the elbow servo",
     (0.90, 0.58, 0.25), False, "official", "PETG"),
    ("so101_wrist", "SO-ARM101 wrist (official file)", "1",
     f"link {SO101_WRIST_LEN:g} mm",
     "Wrist_Roll_Pitch_SO101, driven by the wrist servos",
     (0.92, 0.65, 0.30), False, "official", "PETG"),
    ("so101_gripper", "SO-ARM101 gripper (official file)", "1",
     f"jaw {SO101_GRIPPER_LEN:g} mm",
     "Wrist_Roll_Follower_SO101 and Moving_Jaw_SO101",
     (0.94, 0.72, 0.35), False, "official", "PETG"),
    ("arm_adapter_box", "Arm adapter box (printed)", "1", f"{ARM_BOX[1] - ARM_BOX[0]:g}×{ARM_TONGUE[2] - ARM_BOX[2]:g}×{ARM_BOX_TOP - ARM_BOX_FLOOR_Z:g} (VERIFY)",
     "stays on the arm's base, on the rover and on a table: servo adapter and one fuse; one cable tie", (0.45, 0.50, 0.42), True, "print", "PETG"),
    ("arm_box_cover", "Cover of the arm adapter box (printed)", "1", f"{ARM_BOX[1] - ARM_BOX[0]:g}×{ARM_BOX[3] - ARM_BOX[2]:g}×{ARM_BOX_COVER_T:g} (VERIFY)",
     "nothing live can be touched under it; the fuse's cap comes through", (0.55, 0.60, 0.52), True, "print", "PETG"),
    ("arm_servo_adapter", "Bus Servo Adapter (A) of the arm", "1", f"{SERVO_ADAPTER_SIZE[1]:g}×{SERVO_ADAPTER_SIZE[0]:g}×{SERVO_ADAPTER_SIZE[2]:g} (VERIFY)",
     "arm servos to USB; not bought yet", (0.20, 0.45, 0.35), True, "bought", ""),
    ("arm_fuse_holder", "Fuse holder in the wire, arm", "1", "25×15×33 (VERIFY)", "5 A, for all six servos", (0.25, 0.40, 0.35), True, "bought", ""),
    ("arm_lever_connector", "2-way lever connector, arm", "1", f"{ARM_JOINT[0]:g}×{ARM_JOINT[1]:g}×{ARM_JOINT[2]:g} (VERIFY)", "WAGO 221-412, under the cover: 12 V lead to the fuse holder", (0.85, 0.50, 0.15), True, "bought", ""),
    ("arm_socket", "Arm's 12 V socket holder (printed)", "1", f"{ARM_SOCKET[0]:g}×{ARM_SOCKET[1] + 2 * ARM_SOCKET[3]:g}×{ARM_SOCKET_Z + ARM_SOCKET[2]:g} (VERIFY plug)",
     "on the upper plate; holds the rover's 12 V plug for the arm with two cable ties; 1x M3 from below", (0.55, 0.50, 0.45), True, "print", "PETG"),
    ("shoulder_stop", "Shoulder stop (printed)", "1", f"{STOP_X[1] - STOP_X[0]:g}×{2 * STOP_HALF_W:g}×{STOP_TOP[1] - STOP_Z0:g} (VERIFY on the arm)",
     f"holds the upper arm at about {STOP_AT_DEG:g}° when it falls back, away from the stop button; two cable ties", (0.80, 0.45, 0.25), True, "print", "PETG"),
    ("shoulder_stop_rubber", "Rubber on the shoulder stop", "1", f"{STOP_PAD:g} thick", "glued on, softens the blow", (0.15, 0.15, 0.15), True, "bought", ""),
    ("arm_nut_frame", "Arm nut frame (printed)", "1",
     f"{ARM_FRAME_X[1] - ARM_FRAME_X[0]:g}×{2 * ARM_FRAME_SCREWS[1][1] + ARM_FRAME_BOSS[0]:g}×{ARM_FRAME_BOSS[1]:g}",
     "under the upper plate, 2x M3 countersunk from above; keeps the arm's four M4 nuts from turning", (0.50, 0.45, 0.35), True, "print", "PETG"),
    ("sts3215_servo", "STS3215 C018 12V servo, display", "2",
     f"{STS3215_BODY[0]:g}×{STS3215_BODY[1]:g}×{STS3215_BODY[2]:g}, {STS3215_STALL_KGCM_12V:g} kg·cm (VERIFY)",
     "display pan (ID8, in pan_tower) and display tilt (ID7, in display_mast), on the UPS's battery output; the arm's six are arm_servo",
     (0.15, 0.35, 0.75), True, "bought", ""),
    ("arm_servo", "STS3215 servo of the arm", "6",
     f"{STS3215_BODY[0]:g}×{STS3215_BODY[1]:g}×{STS3215_BODY[2]:g} (VERIFY)",
     "the arm's joints (ID1 to ID6); which servo, and which arm, is open",
     (0.15, 0.35, 0.75), True, "bought", ""),
    ("vesa_bracket", "VESA 75×75 tilt bracket (printed)", "1",
     f"{VESA_BRACKET_W:g}×{VESA_BRACKET_H:g}×{VESA_BRACKET_T:g}, {VESA_PITCH:g}×{VESA_PITCH:g} M4 (VERIFY)",
     "yoke on both horns of the tilt servo; carries display_housing on 4x M4, with a cable notch at +Y",
     DARK2, True, "print", "PETG"),
    ("display_lcd", "7in HDMI LCD (H)", "1",
     f"{DISPLAY_PANEL_W:g}×{DISPLAY_PANEL_H:g}×{DISPLAY_T:g} (VERIFY), "
     f"holes {DISPLAY_HOLE_PITCH_Y:g}×{DISPLAY_HOLE_PITCH_Z:g}, "
     f"{DISPLAY_CURRENT_A:g} A @ 5 V (VERIFY)",
     "face/status panel in display_housing; HDMI from the Pi, 5 V from pod_buck; its touch is not used",
     (0.08, 0.10, 0.14), True, "bought", ""),
    ("display_housing", "Display housing front (printed)", "1",
     f"{DISPLAY_HOUSING_W:g}×{DISPLAY_HOUSING_H:g}×{DISPLAY_HOUSING_DEPTH:g} (VERIFY)",
     "bezel level with the glass + shell; 7in LCD on its four ears; 4x M3 inserts on top for the camera rail",
     DARK, True, "print", "PETG"),
    ("display_housing_back", "Display VESA rear cover (printed)", "1",
     f"{DISPLAY_HOUSING_W:g}×{DISPLAY_HOUSING_H:g}×{DISPLAY_HOUSING_WALL_T:g}, VESA {VESA_PITCH:g}×{VESA_PITCH:g} (VERIFY)",
     "rear cover with 4x M4 VESA 75x75 brass inserts, vents; 6x M3 to display_housing",
     DARK, True, "print", "PETG"),
    ("display_cable_cover", "Display cable cover (printed)", "1",
     f"{BAY_Y1 - DISPLAY_HOUSING_W / 2.0:g}×{BAY_U[1] - BAY_U[0]:g}×{BAY_D[1] - BAY_D[0]:g} (VERIFY plugs)",
     "over the HDMI and USB plugs on the +Y side; 2x M3 from behind",
     DARK, True, "print", "PETG"),
    ("fit_test_block", "Fit test, block (printed)", "1", "print this first",
     "bearing seat, insert, screw, nut and pin holes at the sizes used in the pod; not part of the robot",
     (0.60, 0.60, 0.60), True, "print", "PETG"),
    ("fit_test_ring", "Fit test, ring (printed)", "1", "print this first",
     "journal for the 6808-2RS bore; not part of the robot",
     (0.60, 0.60, 0.60), True, "print", "PETG"),
    ("pan_tower", "Pan tower (printed)", "1",
     f"{PAN_FLANGE:g}×{PAN_FLANGE:g}×{PAN_STOP_TOP_Z:g}, seats for 2x 6808-2RS (VERIFY fits)",
     "fixed base of the display module: 4x M3 + 2 pins to the pod lid; bearing housing, pan stops, lower cable clamp",
     DARK, True, "print", "PETG"),
    ("pan_tray", "Pan servo tray (printed)", "1",
     f"plate {PAN_TRAY_PLATE_T:g} thick, 4x M2 to servo, 4x M3 lugs to tower (VERIFY servo)",
     "holds the ID8 pan servo in pan_tower; moves a little until its screws are tightened, to line the horn up",
     DARK2, True, "print", "PETG"),
    ("pan_hub", "Pan hub (printed)", "1",
     f"journal Ø{PAN_BEARING[0]:g}, flange Ø{PAN_HUB_FLANGE_D:g} (VERIFY fits)",
     "turns in the two bearings and carries the mast, so the servo carries no weight",
     DARK2, True, "print", "PETG"),
    ("pan_spacer", "Pan bearing spacer (printed)", "1",
     f"Ø{PAN_BEARING_SHOULDER_D:g}/Ø{PAN_BEARING[0]:g} × {PAN_BEARING_GAP:g}",
     "keeps the two bearing inner rings apart",
     DARK2, True, "print", "PETG"),
    ("pan_coupler", "Pan servo coupler (printed)", "1",
     f"Ø{PAN_BEARING_SHOULDER_D:g} × {PAN_COUPLER_T:g}, 4x M3 on Ø{SERVO_HORN_BC:g} (VERIFY servo)",
     "joins the servo horn to pan_hub and clamps the bearing inner rings",
     DARK2, True, "print", "PETG"),
    ("pan_bearing", "Pan bearing 6808-2RS", "2",
     f"{PAN_BEARING[0]:g}×{PAN_BEARING[1]:g}×{PAN_BEARING[2]:g}",
     "carry the display's weight and any push on it",
     (0.70, 0.72, 0.75), False, "bought", ""),
    ("dock_pin", "Dock locating pin, steel", "2",
     f"Ø{DOCK_DOWEL_D[1]:g} and Ø{DOCK_DOWEL_D[0]:g} × {DOCK_DOWEL_LEN:g}",
     "pressed into the pod lid; two sizes so a module fits only one way",
     (0.75, 0.77, 0.80), False, "bought", ""),
    ("cable_bar", "Cable clamp bar (printed)", "2",
     f"{CABLE_BAR_STRAP_L + 2 * CABLE_BAR_EAR[0]:g}×{CABLE_BAR_W + 2 * CABLE_BAR_EAR[1]:g}×{CABLE_BAR_T:g} (VERIFY)",
     "round-edged seat for the cable bundle at the tower and mast clamps; the strap goes over both",
     DARK, True, "print", "PETG"),
    ("display_mast", "Display mast (printed)", "1",
     f"pan axis X={DISPLAY_MAST_X:g}, tilt axis {DISPLAY_TILT_OFFSET_X:g} ahead and {DISPLAY_TILT_OFFSET_Z:g} above the lid (VERIFY)",
     "post on pan_hub + cradle for the ID7 tilt servo + upper and tilt-joint cable clamps",
     DARK, True, "print", "PETG"),
    ("display_top_rail", "Camera rail on the display (printed)", "1",
     f"{2 * RAIL_PLATE[3]:g}×{RAIL_PLATE[1] - RAIL_PLATE[0]:g}×{RAIL_PLATE[2]:g}",
     "on top of display_housing, 4x M3; 4x M3 inserts take the adapter of any camera", DARK2, True, "print", "PETG"),
    ("display_camera_adapter", "Camera adapter for the Gemini 2 (printed)", "1",
     f"{2 * DEPTH_CAM_PLATE[0]:g}×{DEPTH_CAM_FRONT_D + DEPTH_CAM_BODY_D + DEPTH_CAM_POST[1] + DEPTH_CAM_POST[2] - RAIL_PLATE[0]:g}",
     "on display_top_rail, 4x M3; holds the camera by its rear face. Another camera needs only another adapter", DARK2, True, "print", "PETG"),
    ("depth_camera_display", "Depth and colour camera, Orbbec Gemini 2", "1",
     f"{DEPTH_CAM_BODY_W:g}×{DEPTH_CAM_BODY_H:g}×{DEPTH_CAM_BODY_D:g} mm (VERIFY); the user's choice, not ordered",
     "vision, look-and-* and the only obstacle sensor; USB 3 to a blue Pi port; 2x M3 in its rear face",
     (0.10, 0.50, 0.25), True, "bought", ""),
    ("depth_camera_cable", "USB 3 cable, A to C, 1 m", "1",
     f"about {DEPTH_CAM_CABLE[0]:g} thick, smallest bend {DEPTH_CAM_CABLE[2]:g} (VERIFY: example values, no cable chosen)",
     "blue Pi port to the camera, through both joints; the model shows its plug and first bend", (0.12, 0.12, 0.14), True, "bought", ""),
    ("wrist_camera_mount", "Wrist camera mount (official file)", "1",
     "official file", "official hex-nut mount for a 32×32 USB camera, printed unchanged; 2x M3 to the gripper",
     (0.55, 0.45, 0.30), False, "official", "PETG"),
    ("wrist_camera", "Wrist RGB camera", "1",
     f"board {WRIST_CAM_BOARD[0]:g}×{WRIST_CAM_BOARD[1]:g} (VERIFY)",
     "eye-in-hand RGB for the last part of a grasp; USB, flex loop at the wrist; not bought yet",
     (0.62, 0.35, 0.20), True, "bought", ""),
]
# Decided by the user: the arm is on hold. It stays in the model, but nothing of it
# is printed, cut or bought, and every list shows these parts apart from the rest.
ARM_ON_HOLD = "ARM ON HOLD: do not print, cut or buy"
ARM_PARTS = ("arm_nut_frame", "arm_adapter_box", "arm_box_cover", "arm_socket", "shoulder_stop", "shoulder_stop_rubber", "arm_servo", "arm_servo_adapter",
             "arm_fuse_holder", "arm_lever_connector", "so101_base", "so101_rotation_pitch", "so101_upper_arm", "so101_lower_arm", "so101_wrist",
             "so101_gripper", "wrist_camera_mount", "wrist_camera")
# What waits with it. Both plates are drawn, but not ready to cut.
PLATE_ON_HOLD = "DO NOT CUT, ARM ON HOLD"
PLATE_WAITS = {
    "base": ("the battery: its tray's four holes, and the two cable holes beside it. Its size depends on the arm, which is on hold",
             "the arm: the lead for it comes up through the cable hole at the right, beside the battery; the main fuse and the relays carry its current too",
             "bought and measured: motors, brackets, motor drivers, ESP32 board, relays, fuses, USB hub, stop button, charging plug"),
    "upper": ("the arm: its four M4 holes, the two countersunk M3 of arm_nut_frame, the cable hole beside it, the grid hole of its 12 V plug, and the plate's 3 mm",
              "the pod's printed shell: lay it on the paper sheet first"),
}
PART_BY_ID = {
    pid: {
        "id": pid, "name": name, "qty": qty, "dims": dims,
        "purpose": purpose, "color": color, "verify": verify,
        "process": process, "material": material, "on_hold": pid in ARM_PARTS,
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

# Every hole in the base plate that carries a holder of rover_parts.py: M3 from below.
ROVER_HOLES = [(x, s * y, "driver tray") for s in (1, -1) for k in "FR" for x, y in DRIVER_SCREWS[k]]
for _pts, _what in ((PACK_SCREWS, "battery tray"), (ESP32_SCREWS, "ESP32 tray"), (RELAY_SCREWS, "relay rack"), (FUSE_SCREWS, "fuse rack"),
                    (LEVER_SCREWS["right"] + LEVER_SCREWS["left"], "lever rack"), (ESTOP_SCREWS, "stop button"), (DOCK_BRACKET_POS, "dock bracket"),
                    (HUB_SCREWS, "hub tray")):
    ROVER_HOLES += [(x, y, _what) for x, y in _pts if (x, y) not in [h[:2] for h in ROVER_HOLES]]
ROVER_PRINT = {                            # like POD_PRINT: face on the bed, turn, supports, open points
    "driver_tray_front": ("flat top down", ("X", 180), "none", ("17 motor driver: height and holes",)),
    "driver_tray_rear": ("flat top down", ("X", 180), "none", ("17 motor driver: height and holes",)),
    "battery_tray": ("underside down", None, "none", ("18 rover parts, bought and measured",)),
    "esp32_tray": ("top down", ("X", 180), "small ones inside the low rim", ("18 rover parts, bought and measured",)),
    "relay_rack": ("underside down", None, "under the deck, or none: it bridges 31", ("18 rover parts, bought and measured",)),
    "fuse_rack": ("underside down", None, "none", ("18 rover parts, bought and measured",)),
    "lever_rack_right": ("underside down", None, "none", ("18 rover parts, bought and measured",)),
    "lever_rack_left": ("underside down", None, "none", ("18 rover parts, bought and measured",)),
    "rover_hub_tray": ("floor down", None, "under the four flanges", ("18 rover parts, bought and measured",)),
    "estop_bracket": ("feet down", None, "none; the button's hole is bridged", ("18 rover parts, bought and measured",)),
    "dock_bracket": ("front face down", ("Y", 90), "none", ("18 rover parts, bought and measured",)),
    "dock_cover": ("flat", None, "none", ("18 rover parts, bought and measured",)),
}
ROVER_PRINT_SETTINGS = {n: (0.2, 5, 5, 50) for n in ROVER_PRINT}
ROVER_SCREWS = [("M3x6", "button (ISO 7380), from below", sum(1 for h in ROVER_HOLES if h[:2] not in HUB_SCREWS), "holders on the base plate"),
                ("M3x10", "button, from below", len(HUB_SCREWS), "rover_hub_tray, through the plate into the holders above"),
                ("M3x6", "button, from below", len(DOCK_COVER_SCREWS), "dock_cover"),
                ("M3x6", "NYLON, pan, from below, before the tray goes on", 16, "nylon spacers to the driver trays"),
                ("M3x6", "NYLON, pan, from above", 16, "motor drivers to their spacers")]
ROVER_HARDWARE = [(f"M3 spacer, NYLON, female-female, as long as the driver's heat sink is high, about {BTS_STACK[0]:g} (VERIFY)", 16, "under the four motor drivers; if the holes do not match, plastic cable ties through the slots"),
                  ("cable tie, 3.5 wide, plastic", 4, "2 round the relay sockets, 1 round the wires behind the charging plug, 1 round the lead behind the pod's charging socket: it takes the pull"),
                  ("plastic sleeve or edge strip for a 22 hole", 2, "the cable holes of the base plate, after deburring")]
ROVER_INSERTS_M3 = len(ROVER_HOLES) + len(DOCK_COVER_SCREWS)

# Pod base + deck-mounted SO-ARM101 + decoupled display mast + cameras.
POD_BASE_BOTTOM_Z = UPPER_TOP_Z             # 132.0 when mounted on rover upper_plate
POD_BASE_TOP_Z = POD_BASE_BOTTOM_Z + POD_BASE_H  # 188.0
SO101_BASE_X = ARM_PAN_X + (SO101_BASE_FRONT - SO101_BASE_REAR) / 2.0     # middle of its base
SO101_BASE_BOTTOM_Z = UPPER_TOP_Z           # straight on the plate
SO101_BASE_TOP_Z = SO101_BASE_BOTTOM_Z + SO101_BASE_H  # 204.0
SO101_SHOULDER_Z = SO101_BASE_TOP_Z + SO101_SHOULDER_DZ  # 251.0
SO101_SHOULDER_X = ARM_PAN_X + SO101_SHOULDER_DX         # 152.4, arm turned straight ahead
ARM_DOCK_BOLTS = [(ARM_PAN_X + x, ARM_DOCK_Y + y) for x, y in SO101_BASE_HOLES]   # world; holes in the upper plate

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
    items = {
        "pod_ups": (*POD_UPS_LOCAL, *POD_UPS_SIZE, POD_UPS_Z),
        "pi5_board": (*POD_PI5_LOCAL, *POD_PI5_SIZE, POD_PI5_Z),
        "servo_bus_adapter": (*SERVO_ADAPTER_LOCAL, SERVO_ADAPTER_SIZE[0], SERVO_ADAPTER_SIZE[1],
                              SERVO_ADAPTER_SIZE[2], SERVO_ADAPTER_Z - 2.0),
        "speaker_driver": (*POD_SPEAKER_LOCAL, *speaker, SPEAKER_Z),
        "voice_board": (*VOICE_BOARD_LOCAL, VOICE_BOARD[0], VOICE_BOARD[1], VOICE_BOARD[3] + VOICE_BOARD[4], VOICE_BOARD_Z - VOICE_BOARD[4]),
        "pod_usb_hub": (POD_HUB_X, POD_HUB_Y, *POD_HUB_SIZE, POD_HUB_Z),
        "pod_buck": (*POD_BUCK_LOCAL, *POD_BUCK_SIZE, POD_SHELL_T + 1.0),
    }
    return {name: (cx - dx / 2.0, cx + dx / 2.0, cy - dy / 2.0, cy + dy / 2.0, z0, z0 + dz)
            for name, (cx, cy, dx, dy, dz, z0) in items.items()}


def hdmi_pod_length() -> float:
    """Round HDMI cable from the end of its plug at the Pi to the lid slot, without the spare turns."""
    x0, x1, y0, y1, z0, z1 = POD_TRAY
    x = POD_PI5_LOCAL[0] + POD_PI5_SIZE[0] / 2.0 - POD_HDMI_X[1]
    plug_end = POD_PI5_LOCAL[1] + POD_PI5_SIZE[1] / 2.0 + PLUG_HDMI_MICRO[2]
    notch = sum(POD_TRAY_IN[:2]) / 2.0
    zin = z1 - POD_TRAY_IN[2] / 2.0
    slot = DISPLAY_MAST_X - POD_BASE_CENTRE_X + DOCK_CABLE_SLOT_DX
    aside = 3.1416 * HDMI_TURN_R + 6.0 + abs(notch - plug_end)               # half a turn under the power channel, then back
    return aside + (zin - POD_PI5_Z - POD_BOARD_T - 1.65) + (x + 2.0 * HDMI_TURN_R - slot) + 2.0 * (y1 - y0) / 2.0 + (POD_BASE_H - zin)


def hdmi_spare_turn() -> float:
    """Length of one turn of spare round the tray's middle rib."""
    x0, x1, y0, y1, _, _ = POD_TRAY
    r = (y1 - y0) / 2.0 - POD_TRAY_WALL[0] - HDMI_CABLE_D / 2.0
    return 2.0 * (x1 - x0 - 2.0 * POD_TRAY_WALL[0] - HDMI_CABLE_D - 2.0 * r) + 6.2832 * r


def pod_keepouts() -> dict[str, tuple[float, float, float, float, float, float]]:
    """Room kept free for plugs, leads and hands (allowances, pod frame)."""
    px1 = POD_PI5_LOCAL[0] + POD_PI5_SIZE[0] / 2.0           # Pi: front (SD card) end
    px0 = POD_PI5_LOCAL[0] - POD_PI5_SIZE[0] / 2.0
    py1 = POD_PI5_LOCAL[1] + POD_PI5_SIZE[1] / 2.0           # Pi: HDMI side
    top = POD_PI5_Z + POD_BOARD_T                            # Pi: board top
    ux0 = POD_UPS_LOCAL[0] - POD_UPS_SIZE[0] / 2.0
    ax0 = SERVO_ADAPTER_LOCAL[0] - SERVO_ADAPTER_SIZE[0] / 2.0
    ax1 = SERVO_ADAPTER_LOCAL[0] + SERVO_ADAPTER_SIZE[0] / 2.0
    ay0 = SERVO_ADAPTER_LOCAL[1] - SERVO_ADAPTER_SIZE[1] / 2.0
    ay1 = SERVO_ADAPTER_LOCAL[1] + SERVO_ADAPTER_SIZE[1] / 2.0
    sx = DISPLAY_MAST_X - POD_BASE_CENTRE_X + DOCK_CABLE_SLOT_DX
    sw, sl = DOCK_CABLE_SLOT[0] / 2.0, DOCK_CABLE_SLOT[1] / 2.0
    half = CABLE_BUNDLE_D / 2.0
    hdmi, usbc = px1 - POD_HDMI_X[1], px1 - 11.2             # HDMI-A-2: HDMI-A-1 is only 14.6 from USB-C
    hw, ht, hl = PLUG_HDMI_MICRO
    hy = py1 + hl                                            # the cable turns up here
    hz = top + 1.65                                          # middle of the socket
    tx0, tx1, ty0, ty1, tz0, tz1 = POD_TRAY
    jy, jz, _ = POD_JACK
    kx, kz, _ = POD_SWITCH
    rear = POD_BASE_L / 2.0 - POD_SHELL_T
    wall = POD_BASE_W / 2.0 - POD_SHELL_T
    (vx, vy), hub, buck = VOICE_BOARD_LOCAL, pod_internal_boxes()["pod_usb_hub"], pod_internal_boxes()["pod_buck"]
    side = [hub[2] + s for s in POD_HUB_SOCKET]
    return {
        "usb plugs": (px0 - 43.0, px0 - 3.0, py1 - 56.0, py1 - 21.0, top, top + 16.0),
        "usb-c plug": (usbc - 6.5, usbc + 6.5, py1, py1 + 32.0, top - 3.5, top + 6.0),
        "hdmi plug": (hdmi - hw / 2.0, hdmi + hw / 2.0, py1, hy, hz - ht / 2.0, hz + ht / 2.0),
        "pin header plugs": (px1 - 59.0, px1 - 5.0, py1 - 56.5, py1 - 49.0, top, top + POD_PI5_SPACER),
        # past the edge of the M.2 board, which is open 4.9 beside the header
        "pin header wires": (px1 - 57.5, px1 - 7.0, py1 - 58.5, py1 - 51.5, top + POD_PI5_SPACER, top + 28.0),
        "sd card": (px1, px1 + 10.0, py1 - 36.0, py1 - 20.0, POD_PI5_Z - 3.0, top),
        "ups leads": (ux0 - 8.0, ux0 + 8.0, POD_UPS_LOCAL[1] - 19.5, POD_UPS_LOCAL[1] + 19.5, POD_UPS_Z, 34.0),
        # screw terminal only: a plug in the jack would hit the HDMI plug, and USB-C is not used in the pod
        "adapter power wires": (ax1, ax1 + 14.0, ay0 + 16.8, ay0 + 24.8, SERVO_ADAPTER_Z, 20.0),
        "servo plugs": (ax0 - 14.0, ax0 + 5.5, ay0, ay1, SERVO_ADAPTER_Z, 30.0),
        "charging jack": (-rear, -rear + 20.0, jy - 5.5, jy + 5.5, jz - 5.5, jz + 5.5),
        "switch": (kx - 6.8, kx + 6.8, wall - 22.0, wall, kz - 6.8, kz + 6.8),
        "hdmi bend": (hdmi - 3.0, hdmi + 2.0 * HDMI_TURN_R + 3.0, hy, hy + HDMI_TURN_R + 6.5, hz - 2.0, hz + 3.0),       # half a turn, flat, under the power channel
        "hdmi going up": (tx1 + 1.0, hdmi + 2.0 * HDMI_TURN_R + 3.0, POD_TRAY_IN[0], hy, hz + 6.0, tz1 - 1.0),
        "hdmi spare, left": (tx0 + POD_TRAY_WALL[0], tx1 - POD_TRAY_WALL[0], (ty0 + ty1) / 2.0 + 1.0, ty1 - POD_TRAY_WALL[0], tz0 + POD_TRAY_WALL[1], tz1),
        "hdmi spare, right": (tx0 + POD_TRAY_WALL[0], tx1 - POD_TRAY_WALL[0], ty0 + POD_TRAY_WALL[0], (ty0 + ty1) / 2.0 - 1.0, tz0 + POD_TRAY_WALL[1], tz1),
        "power channel": (tx0, POD_CHANNEL[0], ty1, POD_CHANNEL[1] - POD_CHANNEL[3], POD_CHANNEL[2] + POD_CHANNEL[3], tz1),
        "ups header plug and wires": (*UPS_HEADER, POD_UPS_Z + POD_BOARD_T, 35.4),
        "lever connector wires": (LEVER_X[0], LEVER_X[1] + LEVER_SIZE[0], LEVER_Y, LEVER_Y + LEVER_SIZE[1], POD_SHELL_T + LEVER_SIZE[2] + 1.0, 50.0),
        "voice board, USB plug": (vx - 6.0, vx + 9.0, vy + VOICE_BOARD[1] / 2.0, wall, VOICE_BOARD_Z - 1.5, VOICE_BOARD_Z + 10.6),
        "voice board, wires and ribbon": (vx - 23.0, vx + 26.0, vy - VOICE_BOARD[1] / 2.0 - 12.0, vy - VOICE_BOARD[1] / 2.0, VOICE_BOARD_Z, VOICE_BOARD_Z + 10.6),
        "hub, side plug": (hub[0] - POD_HUB_PLUGS[0], hub[0], side[0] - 9.0, side[0] + 9.0, POD_HUB_Z + 0.5, hub[5] - 0.5),
        "hub, end plug": (POD_HUB_X - 9.0, POD_HUB_X + 9.0, hub[3], hub[3] + POD_HUB_PLUGS[1], POD_HUB_Z + 0.5, hub[5] - 0.5),
        "hub, own cable and power plug": (hub[0], hub[1], hub[2] - POD_HUB_PLUGS[2], hub[2], POD_HUB_Z + 0.5, hub[5] - 0.5),
        "display converter leads": (buck[0], buck[1], buck[2] - POD_BUCK_LEAD, buck[3] + POD_BUCK_LEAD, POD_SHELL_T + 1.0, buck[5]),
        "2 A fuse holder": POD_FUSE_ROOM,
        "5 V joints, wires": (POD_JOINTS[0][0], POD_JOINTS[0][1], POD_JOINTS[0][2], POD_JOINTS[1][3], POD_JOINTS[0][5], POD_JOINTS[0][5] + POD_JOINT_WIRES),
        "BAT joint, wires": (POD_JOINTS[2][0] - POD_JOINT_WIRES, POD_JOINTS[2][0], *POD_JOINTS[2][2:]),
        "cables on the middle plate": (MID_LANES[0], MID_LANES[1], MID_LANES[2] + 1.2, MID_LANES[3] - 1.2, sum(MID_PLATE), MID_LANES[4]),
        "cable drop": (sx - sw, sx + sw, -sl, sl, 0.0, POD_DROP_Z),
        # above that only the cables themselves; their plugs go through before the voice board is in
        "cables to the lid slot": (sx - half - 3.0, sx + half + 3.0, -half - 3.0, half + 3.0, POD_DROP_Z, INNER_COVER[0]),
    }


# Overall size including wheels, the display/camera, SO-ARM101 upright reach,
# and the charging bracket at the front.
SO101_UPRIGHT_TOP_Z = (SO101_SHOULDER_Z + SO101_UPPER_ARM_LEN
                       + SO101_LOWER_ARM_LEN + SO101_WRIST_LEN + SO101_GRIPPER_LEN)
OUTER_FRONT_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0,
                    DISPLAY_FRONT_X, DEPTH_CAM_FRONT_X, DOCK_FACE_OUTER_X)
OUTER_REAR_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0, -ESTOP_GUARD_X)     # the Wi-Fi mast ends 3 before the guards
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
        if name == "cable drop":         # goes through the floor by design
            z0 = cav_z0
        if x0 < -cav_x or x1 > cav_x or y0 < -cav_y or y1 > cav_y or z0 < cav_z0 or z1 > cav_z1:
            out.append(f"  FAIL: pod_base {name} escapes inner cavity")
    # A plug may enter the box of the board it belongs to, nothing else.
    own = {"usb plugs": "pi5_board", "usb-c plug": "pi5_board", "hdmi plug": "pi5_board",
           "pin header plugs": "pi5_board", "pin header wires": "pi5_board", "sd card": "pi5_board", "ups leads": "pod_ups",
           "ups header plug and wires": "pod_ups", "adapter power wires": "servo_bus_adapter", "servo plugs": "servo_bus_adapter",
           "voice board, USB plug": "voice_board", "voice board, wires and ribbon": "voice_board", "hub, side plug": "pod_usb_hub",
           "hub, end plug": "pod_usb_hub", "hub, own cable and power plug": "pod_usb_hub", "display converter leads": "pod_buck"}
    names = list(boxes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if own.get(b) == a:
                continue
            p, q = boxes[a], boxes[b]
            if all(p[k] < q[k + 1] - 1e-6 and q[k] < p[k + 1] - 1e-6 for k in (0, 2, 4)):
                out.append(f"  FAIL: pod_base {a} overlaps {b}")
    straight = POD_BASE_H - POD_CABLE_STRAIGHT - POD_CABLE_RUN_Z
    out.append(f"cables under the lid slot: {straight:g} mm to turn up in, bend radius {CABLE_BEND_R:g} wanted")
    if straight < CABLE_BEND_R:
        out.append("  FAIL: the cable run is too high to turn up into the lid slot")
    pod_x0 = POD_BASE_CENTRE_X - POD_BASE_L / 2.0
    pod_x1 = POD_BASE_CENTRE_X + POD_BASE_L / 2.0
    pod_y = POD_BASE_W / 2.0
    out.append(
        f"pod_base: {POD_BASE_L:g}×{POD_BASE_W:g}×{POD_BASE_H:g} mm PETG at "
        f"X={pod_x0:g}..{pod_x1:g}, Y=±{pod_y:g}, Z={POD_BASE_BOTTOM_Z:g}..{POD_BASE_TOP_Z:g} "
        f"(Pi 5, UPS 3S direct 5V/3S, 1x speaker, voice board, USB hub, Bus Servo Adapter)"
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

    rooms = {"stop button": ESTOP_ROOM, "relay 1": RELAY_ROOMS[0], "relay 2": RELAY_ROOMS[1], "battery": ROVER_PACK_ROOM,
             "fuses": (FUSE_ROOM[0], FUSE_ROOM[1], FUSE_ROOM[2] - 15.0, FUSE_ROOM[3] + 15.0, BASE_TOP_Z, FUSE_ROOM[5] + FUSE_CAP),
             "ESP32": ESP32_ROOM, "ESP32's USB plug": ESP32_PLUG_ROOM}
    for side, (x0, x1, y0, y1, _z0, z1) in LEVER_ROOMS.items():
        rooms[f"lever connectors, {side}"] = (x0 - LEVER_RACK[0], x1 + LEVER_WIRES, y0, y1, BASE_TOP_Z, z1)
    for sx in (-1, 1):                                      # the motors' cables come up here, and need 15 above the plate
        for sy in (-1, 1):
            cx, cy = sx * WHEELBASE / 2.0, sy * MOTOR_WIRE_SLOT_Y[sx]
            rooms[f"motor cable {corner_label(sx, sy)}"] = (cx - MOTOR_WIRE_SLOT[0] / 2, cx + MOTOR_WIRE_SLOT[0] / 2, cy - MOTOR_WIRE_SLOT[1] / 2,
                                                            cy + MOTOR_WIRE_SLOT[1] / 2, BASE_TOP_Z, BASE_TOP_Z + 15.0)
    for i, (bx, by) in enumerate(LAYOUT_BTS_CENTRES):
        rooms[f"driver {i + 1}"] = (bx - LAYOUT_BTS_SIZE[0] / 2, bx + LAYOUT_BTS_SIZE[0] / 2, by - LAYOUT_BTS_SIZE[1] / 2, by + LAYOUT_BTS_SIZE[1] / 2,
                                    BASE_TOP_Z, BASE_TOP_Z + BTS_DECK_H['F' if bx > 0 else 'R'] + sum(BTS_STACK[:3]))
    for a, b in itertools.combinations(rooms, 2):
        p, q = rooms[a], rooms[b]
        if all(p[k] < q[k + 1] - 1e-6 and q[k] < p[k + 1] - 1e-6 for k in (0, 2, 4)):
            out.append(f"  FAIL: between the decks, {a} and {b} share space")
    over = UPPER_Z - ESTOP_ROOM[5]
    out.append(f"stop button at Y={ESTOP_BUTTON[1]:g}, Z={ESTOP_BUTTON[2]:g}; the pod's cables have {over:g} to pass between its body and the upper plate")
    if over < CABLE_BUNDLE_D:
        out.append("  FAIL: the e-stop's body blocks the pod's cable opening")
    for n, (x0, x1, y0, y1, _z0, z1) in rooms.items():
        for x, y in POD_BASE_BOLTS:
            if z1 > UPPER_Z - 10.0 and _math.hypot(max(x0 - x, x - x1, 0.0), max(y0 - y, y - y1, 0.0)) < 8.0:
                out.append(f"  FAIL: {n} takes the spanner's room at the pod's bolt {x:g}, {y:g}")
    # The upper plate's thumb screws: a free lane from the side to each of them.
    for x, y in POD_BASE_BOLTS:
        lane = (x - 11.0, x + 9.0, min(y, _math.copysign(UPPER_W / 2.0, y)), max(y, _math.copysign(UPPER_W / 2.0, y)), 97.0, UPPER_Z)
        for n, q in rooms.items():
            if n != "fuses" and all(lane[k] < q[k + 1] - 1e-6 and q[k] < lane[k + 1] - 1e-6 for k in (0, 2, 4)):
                out.append(f"  FAIL: {n} stands in the way to the pod's thumb screw at {x:g}, {y:g}")
    if ESTOP_BUTTON[0] >= ESTOP_PANEL[0] or ESTOP_GUARD_X >= ESTOP_PANEL[0]:
        out.append("  FAIL: the stop button's face does not stand behind its panel")
    out.append(f"charging at the front: the rover's plug at Z={CHARGE_PLUG_Z:g}, the pod's socket at Z={FRONT_SOCKET[1]:g}, both at Y=0, faces at X={DOCK_FACE_OUTER_X:g}")
    if FRONT_SOCKET[1] - FRONT_SOCKET[2] / 2.0 - (CHARGE_PLUG_Z + CHARGE_PLUG[1] / 2.0) < 12.0:
        out.append("  FAIL: less than 12 between the rover's plug and the pod's socket: a hand cannot hold one while the other is in")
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
    # The tower's bolt pattern must fit the lid (its centre is the pan axis).
    if not (pod_x0 <= DISPLAY_MAST_X - PAN_FLANGE / 2.0
            and DISPLAY_MAST_X + PAN_FLANGE / 2.0 <= pod_x1):
        out.append("  FAIL: pan tower flange overhangs the pod lid")
    slot_x0 = DOCK_CABLE_SLOT_DX - DOCK_CABLE_SLOT[0] / 2.0
    slot_x1 = DOCK_CABLE_SLOT_DX + DOCK_CABLE_SLOT[0] / 2.0
    if slot_x1 > -PAN_FLANGE / 2.0:
        out.append("  FAIL: lid cable slot is covered by the tower flange")
    if DISPLAY_MAST_X + slot_x0 < pod_x0 + POD_SHELL_T + 2.0:
        out.append("  FAIL: lid cable slot runs into the pod's rear wall")
    if PAN_STOP_DEG <= DISPLAY_PAN_MECH_DEG:
        out.append("  FAIL: pan stop is inside the pan range")
    for dx, dy in DOCK_BOLT_POS + DOCK_DOWEL_POS:
        wx, wy = DISPLAY_MAST_X + dx, dy
        if not (pod_x0 + 2.0 <= wx <= pod_x1 - 2.0 and abs(wy) <= pod_y - 2.0):
            out.append("  FAIL: the tower's bolts or pins lie outside the pod lid")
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
    if DISPLAY_LOAD_MASS_G < DISPLAY_MASS_G:
        out.append("  FAIL: the loads are computed with less than the display weighs")
    if torque > STS3215_RATED_KGCM / 2.0:
        out.append("  FAIL: display tilt load exceeds half of the STS3215's rated torque")
    if not (DISPLAY_TILT_STOP_DEG[0] < DISPLAY_TILT_MECH_DOWN_DEG and DISPLAY_TILT_MECH_UP_DEG < DISPLAY_TILT_STOP_DEG[1]):
        out.append("  FAIL: a tilt stop is inside the tilt range")
    # Prints: walls that carry or that a hand meets, and the holes the inserts melt into.
    for name, wall, least in WALLS_MIN:
        if wall < least - 1e-6:
            out.append(f"  FAIL: {name} is {wall:g} thick, at least {least:g} wanted")
    for size, hole, (lo, hi) in INSERT_HOLES:
        if not lo <= hole <= hi:
            out.append(f"  FAIL: the hole for a {size} heat-set insert is {hole:g}, usual are {lo:g} to {hi:g}")
    # The pod's charging lead comes up through its slot in the upper plate, plug first.
    long, wide = CHARGE_LEAD_SLOT[2:]
    out.append(f"slot for the pod's charging lead: {long:g} x {wide:g}; the lead is {CHARGE_LEAD[0]:g} thick and its plug {CHARGE_LEAD[1]:g} across (VERIFY)")
    if wide < max(CHARGE_LEAD) + 2.0 or long < max(CHARGE_LEAD) + 2.0:
        out.append("  FAIL: the slot for the pod's charging lead is too narrow for the lead or its plug, with 1 free all round")
    out.append(
        f"overall {OUTER_L:.0f} × {OUTER_W:.0f} × {OUTER_H:.0f} mm, "
        f"mecanum k = {K_MECANUM:.0f} mm"
    )
    return out


if __name__ == "__main__":
    import sys

    found = check()
    print("\n".join(found))
    sys.exit(any("FAIL" in line for line in found))
