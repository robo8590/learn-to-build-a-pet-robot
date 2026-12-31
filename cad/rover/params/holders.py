"""What stands between and under the plates, and the printed parts that hold it."""

from __future__ import annotations

from rover.params.frame import PLATE_L


# --------------------------------------------------------------------------
# Rover: parts between and under the plates (docs/rover/details/body.md, "Between the plates").
# World coordinates: x0, x1, y0, y1, z0, z1. NOTHING HERE IS BOUGHT except the
# motor drivers and the ESP32: sizes come from the makers' drawings, VERIFY all.
# The printed holders are in rover/parts.py; each stands on the base plate.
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
# Dock bracket (docs/rover/details/dock.md): PETG over the front edge, two M3 from below. It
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
CHARGE_PLUG = (16.2, 8.8, 24.6)            # VERIFY: Powerpole pair: across, high, deep; 0.4 of play
DOCK_HOUSING = (125.5, 19.0, 53.0, 1.5)    # rear end, half width, underside of the cover, rear wall
DOCK_COVER_T = 1.6
DOCK_TIE_WALL = (134.0, 137.0, 7.0)        # behind the charging plug: x0, x1, slot for its two wires. A cable tie round them behind the wall takes the pull
DOCK_COVER_SCREWS = [(141.0, -24.0), (141.0, 24.0)]

# Paper layout of the between-decks electronics (docs/rover/details/body.md). Positions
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

# Dock bracket front face, derived from the plate front edge (X = +PLATE_L/2).
DOCK_FACE_INNER_X = PLATE_L / 2.0 + DOCK_FACE_CLEAR
DOCK_FACE_OUTER_X = DOCK_FACE_INNER_X + DOCK_FACE_T
