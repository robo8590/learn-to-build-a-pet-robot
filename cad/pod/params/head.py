"""The microphone head on the lid."""

from __future__ import annotations


# Voice: reSpeaker Flex XVF3800, circular version. NOT BOUGHT: all sizes are
# from its maker's page and STEP files (docs/pod/details/sound.md). VERIFY every one.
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
MIC_RIBBON_T = 0.8                         # VERIFY: thickness, as it is drawn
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
