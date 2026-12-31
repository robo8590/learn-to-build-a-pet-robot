"""What to print and how; screws, inserts and small parts to buy; what the plates still wait for."""

from __future__ import annotations

from rover.params.holders import *

# What waits with the arm. Both plates are drawn, but not ready to cut.
PLATE_ON_HOLD = "DO NOT CUT, ARM ON HOLD"
PLATE_WAITS = {
    "base": ("the battery: its tray's four holes, and the two cable holes beside it. Its size depends on the arm, which is on hold",
             "the arm: the lead for it comes up through the cable hole at the right, beside the battery; the main fuse and the relays carry its current too",
             "bought and measured: motors, brackets, motor drivers, ESP32 board, relays, fuses, USB hub, stop button, charging plug"),
    "upper": ("the arm: its four M4 holes, the two countersunk M3 of arm_nut_frame, the cable hole beside it, the grid hole of its 12 V plug, and the plate's 3 mm",
              "the pod's printed shell: lay it on the paper sheet first"),
}

# Every hole in the base plate that carries a holder of rover/parts.py: M3 from below.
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
