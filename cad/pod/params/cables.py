"""Cables: under the lid, the HDMI cable and its tray, the bundle that crosses both joints."""

from __future__ import annotations

from pod.params.inside import MID_LANE_Z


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
CABLE_PAN_LOOP = 130.0                     # free length, lower clamp to upper clamp (the check settles it)
CABLE_TILT_LOOP = 128.0                    # free length, upper clamp to SLEEVE_FREE_Y
SLEEVE_FREE_Y = 66.0                       # from here the sleeve lies straight behind the display, into the inlet of display_cable_cover. A cable tie
