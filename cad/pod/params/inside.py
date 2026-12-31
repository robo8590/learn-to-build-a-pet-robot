"""What stands inside the pod: boards, speaker, voice board, USB hub, middle plate,
inner cover, converter, fuse and lever connectors.
"""

from __future__ import annotations

from common.sizes import POD_BOARD_T
from pod.interface import POD_BASE_CENTRE_X, POD_BASE_L
from pod.params.shell import POD_SHELL_T

# --------------------------------------------------------------------------
# Inside the pod. Pod frame: x, y from the pod's centre, z from its underside,
# +X front, +Y left. The Pi stands at the right with its USB sockets to the
# rear and its HDMI side to the middle; the UPS stands at the left with its
# four sockets to the rear, beside the lever connectors, the fuse, the charging
# jack and the switch; the servo adapter is in the lane between them. All cables
# to the display meet in one channel on pod_middle_plate, right behind the lid's slot.
# --------------------------------------------------------------------------
# Boards. `LOCAL` is the centre, z heights are above the pod's underside.
POD_BOSS_D = 7.0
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
SERVO_ADAPTER_LOCAL = (-19.5, -6.0)        # power edge to the front, servo sockets to the rear. Along +Y: jack, screw terminal, USB-C
SERVO_ADAPTER_Z = 6.0                      # underside of the board; 2 of parts hang below it
SPEAKER_L = 70.0                           # shop drawing: along Y
SPEAKER_W = 31.0                           # shop drawing: height, it stands on its long edge
SPEAKER_T = 16.65                          # shop drawing: depth
SPEAKER_HOLES = (64.5, 25.0)               # user: 64 to 65 x 25; shop drawing, scaled: 64 x 25. The 4.2 holes allow 0.6 each way
SPEAKER_FLANGE = (1.7, 1.0)                # corner thickness, and how far the corners sit behind the front face
SPEAKER_GAP = 4.0                          # foam ring between speaker and wall
SPEAKER_Z = 9.0                            # so a driver for the lower screws passes over the board bosses
POD_SPEAKER_LOCAL = (POD_BASE_L / 2.0 - POD_SHELL_T - SPEAKER_GAP - SPEAKER_T / 2.0, 42.0)
SPEAKER_PAD_D = 8.0                        # insert pads on the front wall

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

# Small fixed 5 V converter for the display, on foam tape. Not bought yet.
POD_BUCK_SIZE = (8.0, 43.0, 17.0)          # VERIFY: Hobbywing UBEC-3A, 43 x 17 x 7 (maker), on 1 of foam tape; it stands on its edge
POD_BUCK_LOCAL = (52.0, 54.5)
POD_BUCK_LEAD = 12.0                       # free at both ends for its leads
POD_FUSE_ROOM = (-75.0, -63.0, 65.8, 77.6, 4.0, 36.0)  # VERIFY: 2 A fuse in a holder in the wire, upright, cap up under the door
POD_CORRAL = (1.4, 7.0)                    # low walls on the floor that hold the fuse, the converter and the lever connectors: thickness, height

# Two 5-way lever connectors (WAGO 221-415 or equal) that split the UPS's
# battery output behind its 2 A fuse: display converter, servo adapter, voice
# board. Side by side in the rear left corner, wires up, under the door.
LEVER_SIZE = (8.4, 30.0, 18.6)             # WAGO data sheet: height, width, depth; here along X, Y, Z
LEVER_X = (-75.5, -66.8)                   # rear face of each: GND, then +
LEVER_Y = 18.0
# Three 2-way lever connectors (WAGO 221-412, size LEVER_2 in common/sizes.py) for open wire
# ends, on foam tape 1 thick between low walls: x0, x1, y0, y1, z0, z1.
POD_JOINTS = ((68.0, 76.4, -40.0, -26.9, 4.0, 22.6),       # 5 V minus and
              (68.0, 76.4, -26.3, -13.2, 4.0, 22.6),       # 5 V plus: display converter to the display's lead; wires up
              (-44.0, -25.4, 79.6, 88.0, 4.0, 17.1))       # the UPS's BAT wire to the 2 A fuse holder; wires to the rear
POD_JOINT_WIRES = 12.0                     # free in front of them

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
