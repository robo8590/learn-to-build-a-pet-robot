"""Sizes that more than one part of the robot uses: screws and inserts, the
STS3215 servo and its adapter board, a small lever connector, least plastic.

All values in millimetres. A number that must be checked on a real part is marked
VERIFY. Change it here and every part, drawing and check follows.
"""

from __future__ import annotations

M4_CLEAR_D = 4.5                           # M4 clearance hole
M4_NUT = (7.3, 3.6)                        # pocket for a M4 nut, 7 across flats and 3.2 thick
BED_CHAMFER = 0.5                          # on holes that open on the print bed

M25_INSERT_D = 3.5                         # VERIFY: hole for a M2.5 heat-set insert (follow the insert bought)
M25_INSERT_DEPTH = 5.5                     # VERIFY: hole depth for a 4 mm insert
M2_PILOT_D = 1.6                           # VERIFY (fit test): M2 self-tapping screw into PETG
POD_BOARD_T = 1.6                          # a circuit board
M25_CLEAR_D = 2.9
M25_CSK_D = 5.2                            # countersink mouth for a M2.5 flat head (4.7 wide, 90 degrees)
SERVO_ADAPTER_SIZE = (33.0, 42.0, 14.6)    # Waveshare Bus Servo Adapter (A), standing 42 along Y
SERVO_ADAPTER_HOLES = (28.0, 37.0)
SERVO_ADAPTER_BOSS_D = 5.0                 # slim: the barrel jack's legs are 2.7 from the hole centre
LEVER_2 = (13.1, 8.4, 18.6)                # VERIFY: small lever connector, WAGO 221-412: width, height, depth

# 12 V STS3215 C018 servos, in the arm and the pod
STS3215_BODY = (45.2, 24.7, 35.0)          # VERIFY: Waveshare/Feetech STS3215
STS3215_MASS_G = 55.0                      # Feetech spec for the 12 V 30 kg version (ST-3215-C018): 55 +/- 1
STS3215_RATED_KGCM = 10.0                  # same spec: rated torque, 900 mA; the load to compare with, not the stall figure
STS3215_STALL_KGCM_12V = 30.0              # VERIFY: C018 12V variant (6-12.6V)

# Fasteners.
M3_CLEAR_D = 3.4                           # M3 clearance hole
M3_HEAD_D = 5.8                            # counterbore for a M3 socket head (ISO 4762 head 5.5)
M3_INSERT_D = 4.2                          # VERIFY: hole for a M3 heat-set insert (follow the insert bought)
M3_INSERT_DEPTH = 6.0                      # VERIFY: hole depth for a 5 mm insert
M3_CSK_D = 6.4                             # countersink mouth for a M3 flat head (90 degrees)
VESA_INSERT_D = 5.6                        # VERIFY: M4 heat-set insert hole
M2_CLEAR_D = 2.4                           # M2 clearance hole
M2_HEAD_D = 4.4                            # VERIFY: room for the M2 self-tapping screw head


# --------------------------------------------------------------------------
# Least plastic. check() compares these numbers, the check of
# each part measures the finished solids. Our own choice (proposed), for 0.4 nozzles.
# --------------------------------------------------------------------------
PLASTIC_MIN = 0.8                          # two lines of 0.42, or four layers of 0.2: nothing printed may be thinner
INSERT_WALL = 1.5                          # plastic all round a heat-set insert's hole
INSERT_HOLES = [("M3", M3_INSERT_D, (3.9, 4.5)), ("M2.5", M25_INSERT_D, (3.2, 3.8)), ("M4", VESA_INSERT_D, (5.3, 5.9))]      # VERIFY: hole, and what common inserts ask for
INSERT_LONG = {"M3": 5.0, "M2.5": 4.0, "M4": 5.0}         # VERIFY: longest insert each hole must take; buy these or shorter ones
INSERT_DEEPER = 0.3                        # so much deeper than the insert, at least: melted plastic needs a place
WAITS_FITS = "13 print service: bearing, pin, insert and screw fits (fit test)"      # an open point of most printed parts; the number is an item in docs/pod/details/measurements.md
