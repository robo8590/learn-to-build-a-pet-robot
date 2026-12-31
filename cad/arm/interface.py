"""Everything the arm and the rover must agree on. ON HOLD: the user has not chosen
the arm and its servos. The numbers are those of the SO-ARM101 as it is drawn now.

World coordinates in millimetres, as in pod/interface.py.
"""

from __future__ import annotations

# Decided by the user: the arm is on hold. It stays in the model, but nothing of it
# is printed, cut or bought, and its files and lists stay apart from the rest.
ARM_ON_HOLD = "ARM ON HOLD: do not print, cut or buy"

# The plate it stands on. robot/check.py compares this with the rover's own numbers.
ARM_SEAT_Z = 132.0                         # top of the rover's upper plate above the floor
ARM_SEAT_T = 3.0                           # and its thickness

# Its base, from the official files, and its bolts.
SO101_BASE_FRONT = 25.8                    # base, ahead of the pan axis
SO101_BASE_REAR = 61.2                     # and behind it. The servo leads leave through two windows in the rear wall
SO101_BASE_L = SO101_BASE_FRONT + SO101_BASE_REAR
SO101_BASE_W = 111.0
SO101_BASE_H = 72.0
SO101_BASE_HOLES = [(-52.2, -31.75), (-52.2, 31.75), (17.6, -27.8), (17.6, 27.8)]     # from the pan axis
SO101_BASE_HOLE_D = 5.0
SO101_BASE_SEAT = 15.5                     # a screw head sits this high above the underside, in a 7.6 wide recess

# Where it stands on the rover. ARM_DOCK_Y is the one number that moves the arm
# sideways: + is left. Left of the middle, the camera sees past the arm, and the
# microphone stays free. The user has not confirmed the side yet.
ARM_PAN_X = 122.0                          # pan axis: leaves 21 behind the base for its leads
ARM_DOCK_Y = 50.0
ARM_FRAME_SCREWS = [(100.0, -36.0), (100.0, 36.0)]     # x, y from ARM_DOCK_Y: M3 countersunk from above, under the arm's base
ARM_DOCK_BOLTS = [(ARM_PAN_X + x, ARM_DOCK_Y + y) for x, y in SO101_BASE_HOLES]   # world; holes in the upper plate
ARM_SOCKET_XY = (60.0, -80.0)              # its 12 V socket holder hangs on this hole of the plate's grid
