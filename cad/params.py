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
CABLE_HOLE_POS = [(50.0, -50.0), (-50.0, 50.0)]

MOTOR_SLOT_L = 8.0              # fore/aft squaring adjustment, ±4 mm
MOTOR_WIRE_SLOT = (22.0, 10.0)  # oval cable pass, just inboard of the motor
MOTOR_WIRE_SLOT_Y = 8.0         # centre offset from the centreline

MAST_HOLE_PITCH = 44.0          # 4-hole square for the lidar mast
LIDAR_MAST_POS = (-110.0, 0.0)
LIDAR_Z = 200.0                 # scan plane above the floor

# --------------------------------------------------------------------------
# Camera pan-tilt (HARDWARE.md 9.5) -- printed PETG, 2x bought MG90S,
# Camera Module 3, on TOP of the display case (9.6) in a turret well.
# The camera now sits above the lidar plane on purpose: the display
# case below it already occludes the +/-17.5 deg forward wedge at the
# scan plane, and a 2D lidar only sees its own plane -- the head above
# the case adds nothing to that wedge. What matters instead is the
# down-tilt sweep against the case top, which check() proves.
#   pan   servo_pan  shaft vertical (Z), in the turret well on the case
#   tilt  servo_tilt shaft along Y, bolted in the yoke cheeks
# Axes: pan about (PANTILT_PAN_AXIS_X, 0); tilt about
# (PANTILT_TILT_AXIS_X, *, PANTILT_TILT_AXIS_Z).
# Ranges are mechanical (geometry-checked in check()); the Pi servo
# node's soft limits sit 5 deg inside them, and both sit inside the
# MG90S's own ~180 deg of travel (VERIFY on the sample -- clones vary).
# Pan/tilt is owned by the Pi 5 standalone (PCA9685 I2C PWM driver on
# the carrier inside the case, HARDWARE.md 9.5.1) -- the ESP32 only
# controls the chassis.
# --------------------------------------------------------------------------
MG90S_BODY = (22.8, 12.2, 29.2)     # VERIFY: L x W x H, Tower Pro nominal
MG90S_MASS_G = 13.4                 # VERIFY
MG90S_STALL_KGCM_6V = 2.2           # VERIFY: vendor nominal at 6 V

CAM_BOARD_W = 24.0                  # VERIFY: Camera Module 3 PCB, across (Y)
CAM_BOARD_H = 24.0                  # VERIFY: PCB height (Z at neutral)
CAM_BOARD_T = 1.6                   # VERIFY: PCB thickness (X)
CAM_LENS_HOUSE_D = 7.4              # VERIFY: housing depth ahead of board face
CAM_LENS_TIP_D = 2.6                # VERIFY: lens barrel ahead of housing
CAM_LENS_R = 5.0                    # VERIFY: lens barrel radius

PANTILT_PAN_MECH_DEG = 85.0         # +/- about forward, geometry limit
PANTILT_PAN_SOFT_DEG = 80.0         # +/- commanded by the Pi servo node
PANTILT_TILT_MECH_DOWN_DEG = -55.0  # negative = looking down
PANTILT_TILT_MECH_UP_DEG = 40.0
PANTILT_TILT_SOFT_DOWN_DEG = -50.0
PANTILT_TILT_SOFT_UP_DEG = 35.0

PANTILT_FLANGE_L = 44.0             # turret flange on the case top (X);
#                                   # trimmed from 58 so it fits the slim
#                                   # 48 mm-deep case top (see CASE_BACK_X)
PANTILT_FLANGE_W = 52.0             # (Y); holes on a 38x42 mm rectangle (VERIFY)
PANTILT_FLANGE_T = 4.0
# PANTILT_PAN_AXIS_X is derived below from the case centre -- do not
# hard-code it here (it moved when the case slimmed from 62 to 48 mm).
PANTILT_WELL_X = 40.0               # turret well outer (X); servo body is
#                                   # 22.8 long, ear rails span 40 (VERIFY)
PANTILT_WELL_Y = 48.0               # turret well outer (Y)
PANTILT_WELL_TOP_DZ = 26.0          # well top above the case top

PANTILT_YOKE_PLATE_BOT_DZ = 37.0    # yoke plate above the case top...
PANTILT_YOKE_PLATE_TOP_DZ = 41.0    # ...top at case-top+41, axis 17 above it
PANTILT_TILT_AXIS_Z_DZ = 58.0       # tilt axis above case top
# PANTILT_TILT_AXIS_X is derived below (pan axis + 6 mm).
PANTILT_CHEEK_INNER_Y = 20.0        # cheeks at Y = +/-20..24
PANTILT_CHEEK_OUTER_Y = 24.0
PANTILT_BOARD_BACK_DX = 15.0        # board back face ahead of the tilt axis
PANTILT_TRAY_W = 28.0               # tray back plate across (Y), board is 24
PANTILT_TRAY_H = 26.0               # tray height (Z at neutral), board is 24
PANTILT_TRAY_T = 3.0                # tray back plate thickness (X)
PANTILT_ARM_T = 4.0                 # tilt-arm side plate thickness (Y)

PANTILT_TILTING_MASS_G = 35.0       # VERIFY: arm + tray + camera + horn
PANTILT_TILTING_CG_DX = 17.0        # VERIFY: CG ahead of tilt axis, mm
PANTILT_RIBBON_LEN = 300.0          # VERIFY: 22->15 FFC Pi CSI -> camera
PANTILT_RIBBON_BEND_MIN = 15.0      # service-loop min bend radius, mm

# --------------------------------------------------------------------------
# Detachable companion head (HARDWARE.md 9.6/9.6.1). The head is a
# self-contained unit: slim display case (panel in a printed shell,
# one PETG carrier behind the panel holding Pi 5 + head UPS + both
# bucks + PCA9685 servo driver), pan-tilt turret on the case top,
# two speakers in pods at the top corners, INMP441 mic pod on the
# right wall. The case bottom carries a SHORT dovetail shoe (~40 mm
# slide) that engages a receiver bolted to the upper deck (fixed,
# vertical) or to the table dock (hinge angle, TBD later); one thumb
# screw locks the slide. No stand plate, no long deck rails.
# Stack (docked): deck top 132, receiver to 142, shoe shoulder
# 142..146, case 146..278, turret + camera to ~347. The robot's own
# UPS stays under the deck (motors/ESP32/lidar); the head UPS charges
# from it when docked. Case depth slimmed 62 -> 48 mm once the audio
# HAT left the stack (see CASE_STACK_NEED).
# --------------------------------------------------------------------------
CASE_FRONT_X = 158.0          # bezel front face (panel glass flush)
CASE_BACK_X = 110.0           # rear cover back face; slim depth 48
CASE_W = 172.0                # across (Y), +/-86
CASE_H = 132.0                # height (Z); bottom derived from mount stack
CASE_BOTTOM_Z = 146.0         # = deck top 132 + receiver 10 + shoe 4 (check())
CASE_WALL_T = 3.0             # printed shell / rear cover thickness
CASE_PI_CENTRE_Z = 239.0      # Pi board centre height (zone above UPS)
CASE_UPS_CENTRE_Z = 179.0     # head UPS centre height (zone below Pi)
CASE_BUCK_Y = 62.0            # bucks beside the UPS at Y=+/-62
# Panel back to cooler rear (~28.7) + 5 mm air gap to the rear cover.
# Zones: carrier/NVMe pocket + board 1.6 + cooler 15 (all VERIFY).
CASE_STACK_NEED = 34.0

# Carrier board (HARDWARE.md 9.6): one printed PETG frame behind the
# panel carries ALL head electronics -- Pi 5 (standoff pillars, NVMe
# pocket on its panel side), head UPS tray (below Pi), both XL4015
# pockets, PCA9685 strip -- and bolts to the case shell. The rear
# cover carries nothing (vents only). Replaces the old Pi riser
# plate + UPS cradle + buck-on-cover mounts.
CARRIER_T = 4.0               # frame thickness (X)
CARRIER_W = 160.0             # across (Y), inside the 166 mm shell inner
CARRIER_H = 120.0             # vertical (Z), case bottom +6 .. +126
CARRIER_FRONT_X = 149.0       # panel-side face (panel back at 151.12,
#                             # port cluster lives in a cut-out window)
CARRIER_REAR_X = CARRIER_FRONT_X - CARRIER_T   # 145.0: component face
PCA9685_SIZE = (62.0, 25.0, 12.0)  # VERIFY: Z x Y x X (16ch I2C PWM
#                             # module, ~62x25 board + servo connectors)
PCA9685_Y = 60.0              # left strip beside the Pi (centre Y=+60)

# Short dovetail mount (HARDWARE.md 9.6.1) -- replaces the 195x210
# aluminium stand plate + 170 mm deck rails. Case-bottom shoe slides
# front-to-back into a receiver; front stop sets position, one thumb
# screw locks. Same shoe pattern mates the table dock later.
MOUNT_SHOE_L = 40.0           # slide length (X), under the case
MOUNT_SHOE_W = 64.0           # width (Y)
MOUNT_SHOE_T = 4.0            # shoulder plate thickness (Z 142..146 docked)
MOUNT_FIN_W = 20.0            # centre fin width (Y), drops into groove
MOUNT_FIN_DROP = 5.0          # fin depth below the shoulder
MOUNT_GROOVE_W = 21.0         # receiver groove width (Y): 0.5 mm/side
MOUNT_RECEIVER_L = 52.0       # groove section (X) on the deck, front
#                             # flush with the deck edge (X=150)
MOUNT_FLANGE_X0 = 60.0        # receiver base flange extends rearward
#                             # to the X=60 grid line for its deck bolts
MOUNT_RECEIVER_W = 80.0       # (Y)
MOUNT_RECEIVER_H = 10.0       # flange + cheeks above the deck top
MOUNT_LOCK_POS = (120.0, 0.0) # thumb knob (robot X, Y) through the shoe
#                             # into a nut block under the receiver
TABLE_DOCK_TILT_TBD = True    # hinge range deferred to the dock design

# Head audio (HARDWARE.md 9.6): two enclosed 3W 8-ohm mini speakers
# (hshop, 31x70 mm body, PH2.0) in printed pods standing at the case
# top corners, faces forward; driven by the panel 4-pin 2.6Wx2 amp.
SPEAKER_L = 70.0              # VERIFY: enclosure length, vertical in pod (Z)
SPEAKER_W = 31.0              # across (Y) -- hshop 31x70 mm body
SPEAKER_T = 22.0              # VERIFY: enclosure depth (X), not on listing
SPEAKER_Y = 68.0              # pod centres at Y=+/-68 (clear of turret sweep)
SPEAKER_X = 138.0             # pod centre X (front-biased on the case top)
# INMP441 I2S mic module (standalone breakout, 20 cm cable to the Pi
# 40-pin -- no audio HAT in the stack) in a pod on the case RIGHT
# wall (Y=-86), port facing front-right.
MIC_MODULE = (18.0, 16.0, 4.0)     # VERIFY: Z x Y x X breakout footprint
MIC_POD_Z_DZ = 18.0           # pod centre below the case top

# --------------------------------------------------------------------------
# Display (HARDWARE.md 9.6): Waveshare 7inch HDMI LCD (H), no case.
# Vendor drawing numbers (Exterior-Size diagram + FAQ), all VERIFY on the
# sample -- Waveshare revises the PCB (the sample will be Rev4.x).
# Placement: landscape, vertical, inside the printed case (above).
# The panel is 165x124 against a 68 mm deck-to-lidar budget, so it
# cannot sit on the deck or on the front face (the front face is the
# dock); the case sits on its dovetail shoe at the front of the deck
# and crosses the lidar plane in a known, filterable wedge (check()).
# The camera moved to the case top (9.5), so nothing looks through
# the panel any more.
# --------------------------------------------------------------------------
DISPLAY_PANEL_W = 164.9     # VERIFY: overall across (Y) incl. mounting ears
DISPLAY_PANEL_H = 124.27    # VERIFY: overall height (Z) incl. ears
DISPLAY_BODY_W = 148.9      # VERIFY: panel/PCB body across, ears excluded
DISPLAY_BODY_H = 106.96     # VERIFY: panel body height, ears excluded
DISPLAY_HOLE_PITCH_Y = 156.9   # VERIFY: mounting holes across
DISPLAY_HOLE_PITCH_Z = 114.96  # VERIFY: mounting holes vertical
DISPLAY_HOLE_D = 3.4        # VERIFY: ear holes (M3 assumed)
DISPLAY_ACTIVE_W = 152.0    # VERIFY: active area across (from 7" diagonal)
DISPLAY_ACTIVE_H = 89.0     # VERIFY: active area vertical
DISPLAY_T = 6.88            # VERIFY: screen+TP+PCB thickness (vendor FAQ)
DISPLAY_MASS_G = 230.0      # VERIFY
DISPLAY_CURRENT_A = 0.85    # VERIFY: vendor FAQ 750-850 mA at 5 V
DISPLAY_BACK_X = CASE_FRONT_X - DISPLAY_T   # 151.12: panel back plane
DISPLAY_CENTRE_Z = CASE_BOTTOM_Z + CASE_H / 2.0  # 219: panel = case centre

# Operator / charging provisions cut into the plates (HARDWARE.md 9.10).
ESTOP_HOLE_D = 22.0             # panel mushroom switch, upper plate rear-left
ESTOP_POS = (-125.0, 75.0)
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
# The Pi sits vertically behind the panel (9.6) on the carrier:
# board plane YZ, component side to the rear cover, NVMe pocket
# toward the panel (between carrier rear face and the board).
PI5_BOARD_X0 = 139.0        # Pi board panel-side face (X); NVMe zone
#                           # is carrier rear 145 back to this face (6 mm)
PI5_BOARD_BACK_X = PI5_BOARD_X0  # legacy alias: panel-side board face

# Paper layout of the between-decks electronics (HARDWARE.md 9.10). Positions
# are plate coordinates; sizes are adapter footprints. Everything here bolts
# to the existing 20 mm grid through a printed adapter -- no new plate holes
# beyond the provisions above. Heights are stacked from the base plate top.
LAYOUT_ESP32_POS = (-60.0, 0.0)     # rear centre, USB facing rear edge
LAYOUT_ESP32_SIZE = (56.0, 32.0)
LAYOUT_IMU_POS = (-38.0, 0.0)       # on the ESP32 carrier, rigid with it
LAYOUT_IMU_SIZE = (20.0, 14.0)
LAYOUT_BTS_CENTRES = [(95.0, 58.0), (95.0, -58.0), (-95.0, 58.0), (-95.0, -58.0)]
# Tray feet bolt to the inboard grid column (x=+-80, y=+-20/+-40): the corner
# grid holes are omitted by geometry._grid near the bracket slots.
LAYOUT_BTS_SIZE = (56.0, 44.0)      # one tray per motor, heatsink up
LAYOUT_BUCK_SIZE = (54.0, 23.0)     # in case: 54 vertical (Z) x 23 across
#                                   # (Y) -- XL4015 module 54x23x18 (hshop),
#                                   # display variant VERIFY on the sample
BUCK_DEPTH_X = 18.0           # module height off the carrier (VERIFY)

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
     "compute: ASR/TTS, ROS 2, Nav2, pan-tilt owner; USB-C power in",
     (0.14, 0.46, 0.26), False, "bought", ""),
    ("carrier_plate", "Carrier plate (printed)", "1",
     f"{CARRIER_W:g}×{CARRIER_H:g}×{CARRIER_T:g} frame (VERIFY)",
     "one PETG frame behind the panel: Pi standoffs + NVMe pocket, "
     "UPS tray, buck pockets, PCA9685 strip; bolts to the case shell",
     (0.45, 0.75, 0.45), True, "print", "PETG"),
    ("pca9685", "PCA9685 servo driver", "1",
     f"{PCA9685_SIZE[0]:g}×{PCA9685_SIZE[1]:g}×{PCA9685_SIZE[2]:g} (VERIFY)",
     "16ch I2C PWM for the 2x MG90S, Pi-owned; servo rail = buck 6V",
     (0.30, 0.30, 0.55), True, "bought", ""),
    ("nvme_ssd", "NVMe SSD 2280", "1", "80×22, on PCIe adapter behind Pi",
     "boot + ROS 2 workspace (Lexar 250 GB)", (0.25, 0.55, 0.35), True, "bought", ""),
    ("ups_module", "UPS Module 3S + cells (robot)", "1", "93×60×28, 3×18650",
     "robot UPS under deck: motors/ESP32; charges head UPS when docked", (0.82, 0.34, 0.14), False, "bought", ""),
    ("esp32_carrier", "ESP32-S3 carrier", "1", f"{LAYOUT_ESP32_SIZE[0]:g}×{LAYOUT_ESP32_SIZE[1]:g}",
     "motor loop, encoders, IMU, watchdog; board bought", (0.20, 0.55, 0.30), False,
     "print", "PETG"),
    ("imu", "MPU6050 IMU", "1", "20×14 module on carrier",
     "yaw rate for odometry fusion", (0.10, 0.40, 0.65), False, "bought", ""),
    ("bts7960", "BTS7960 driver + tray", "4", f"tray {LAYOUT_BTS_SIZE[0]:g}×{LAYOUT_BTS_SIZE[1]:g}, ~35 tall (VERIFY)",
     "H-bridge per motor, heatsink up; board bought", (0.30, 0.30, 0.55), True,
     "print", "PETG"),
    ("buck_5v1", "XL4015 5.1 V buck", "1", f"{LAYOUT_BUCK_SIZE[0]:g}×{LAYOUT_BUCK_SIZE[1]:g} in case (VERIFY)",
     "Pi 5 power via USB-C (+ panel fused tap), on carrier (+hold-up cap)",
     (0.55, 0.35, 0.20), True, "bought", ""),
    ("buck_6v", "XL4015 6 V buck", "1", f"{LAYOUT_BUCK_SIZE[0]:g}×{LAYOUT_BUCK_SIZE[1]:g} in case (VERIFY)",
     "pan-tilt servo rail via PCA9685, on carrier, fused 5 A",
     (0.65, 0.42, 0.25), True, "bought", ""),
    ("speaker_pod", "Speaker pod (printed)", "2",
     f"{SPEAKER_W:g}×{SPEAKER_T:g} base, {SPEAKER_L:g} tall (VERIFY)",
     "PETG pod standing at each case-top corner, speaker face forward",
     (0.45, 0.45, 0.50), True, "print", "PETG"),
    ("speaker_driver", "Mini speaker 3W 8R (bought)", "2",
     f"{SPEAKER_W:g}×{SPEAKER_L:g}×{SPEAKER_T:g} (VERIFY)",
     "enclosed 3W 8-ohm speaker (hshop), panel 4-pin 2.6Wx2 amp",
     (0.55, 0.55, 0.60), True, "bought", ""),
    ("mic_pod", "Microphone pod (printed)", "1", "right-wall pod (VERIFY)",
     "printed pod on the case right wall holding the INMP441 module",
     (0.40, 0.40, 0.45), True, "print", "PETG"),
    ("mic_inmp441", "INMP441 I2S mic module", "1",
     f"{MIC_MODULE[0]:g}×{MIC_MODULE[1]:g} (VERIFY)",
     "standalone I2S MEMS breakout on 20 cm cable to Pi 40-pin "
     "(left channel via snd_rpi_googlevoicehat_soundcard overlay)",
     (0.60, 0.40, 0.30), True, "bought", ""),
    ("estop_switch", "E-stop switch", "1", f"Ø{ESTOP_HOLE_D:g} panel mushroom",
     "NC: opens the motor bus", (0.85, 0.15, 0.12), False, "bought", ""),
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
    ("lidar_mast", "Lidar mast (printed)", "1", f"Ø10 × 68 to scan plane Z={LIDAR_Z:g}",
     "raises RPLIDAR C1 clear of the deck", (0.22, 0.22, 0.24), True, "print", "PETG"),
    ("lidar_baseplate", "Lidar base (printed)", "1", "60×58×8",
     "bolts the mast to the deck; carries drum", (0.22, 0.22, 0.24), True, "print", "PETG"),
    ("lidar_c1", "RPLIDAR C1", "1", "Ø50 drum, 360°",
     "2D lidar on the mast", (0.10, 0.55, 0.52), False, "bought", ""),
    ("pantilt_pedestal", "Pan-tilt turret (printed)", "1",
     f"flange {PANTILT_FLANGE_L:g}×{PANTILT_FLANGE_W:g} on case top, well {PANTILT_WELL_X:g}×{PANTILT_WELL_Y:g}",
     "static turret on the case top: pan servo in the well, ears on rails",
     (0.25, 0.27, 0.30), True, "print", "PETG"),
    ("pantilt_yoke", "Pan-tilt yoke (printed)", "1",
     "plate 44×48, open front bay, cheeks at Y=±20..24 to Z=349",
     "pan rotor: screws to the pan horn, carries the tilt servo in its "
     "cheeks; the open bay is what lets the camera tilt down",
     (0.85, 0.45, 0.15), True, "print", "PETG"),
    ("pantilt_tilt_arm", "Camera tray + tilt arm (printed)", "1",
     f"tray {PANTILT_TRAY_W:g}×{PANTILT_TRAY_H:g} pocketing the "
     f"{CAM_BOARD_W:g}×{CAM_BOARD_H:g} camera board, arm to the tilt horn",
     "tilt rotor: pockets the Camera Module 3 board (lens centre on the "
     "tilt axis height), its side plate screws to the tilt horn",
     (0.90, 0.65, 0.20), True, "print", "PETG"),
    ("camera_3", "Camera Module 3", "1",
     f"board {CAM_BOARD_W:g}×{CAM_BOARD_H:g}×{CAM_BOARD_T:g} (VERIFY), "
     "IMX708 75°, autofocus; lens tip +26.6 ahead of the tilt axis (VERIFY)",
     "vision: 'look and ...' stills + dock AprilTag; rides the tilt arm",
     (0.10, 0.50, 0.25), True, "bought", ""),
    ("mg90s_servo", "MG90S servo", "2",
     f"{MG90S_BODY[0]:g}×{MG90S_BODY[1]:g}×{MG90S_BODY[2]:g} (VERIFY), "
     f"{MG90S_STALL_KGCM_6V:g} kg·cm @ 6 V (VERIFY)",
     "pan (vertical shaft, in the case-top turret) + tilt (shaft along "
     "Y in the yoke cheeks); PCA9685 PWM from the Pi off the fused 6 V rail",
     (0.15, 0.35, 0.75), True, "bought", ""),
    ("display_lcd", "7in HDMI LCD (H)", "1",
     f"{DISPLAY_PANEL_W:g}×{DISPLAY_PANEL_H:g}×{DISPLAY_T:g} (VERIFY), "
     f"holes {DISPLAY_HOLE_PITCH_Y:g}×{DISPLAY_HOLE_PITCH_Z:g}, "
     f"{DISPLAY_CURRENT_A:g} A @ 5 V (VERIFY)",
     "face/status panel in the case bezel; HDMI + touch USB from the Pi "
     "behind it, power from its Power Only port off the head 5.1 V rail",
     (0.08, 0.10, 0.14), True, "bought", ""),
    ("display_case", "Display case shell (printed)", "1",
     f"{CASE_W:g}×{CASE_H:g}×{CASE_FRONT_X - CASE_BACK_X:g} shell (VERIFY)",
     "bezel + walls around the panel; Pi/UPS/bucks mount inside behind it",
     (0.30, 0.32, 0.36), True, "print", "PETG"),
    ("display_case_back", "Case rear cover (printed)", "1",
     f"{CASE_W:g}×{CASE_H:g}×{CASE_WALL_T:g} vented cover (VERIFY)",
     "removable rear cover: vents + buck-pot slots only (no mounts "
     "on it any more -- everything rides the carrier)",
     (0.35, 0.37, 0.40), True, "print", "PETG"),
    ("head_mount_shoe", "Head dock shoe (printed)", "1",
     f"{MOUNT_SHOE_L:g}×{MOUNT_SHOE_W:g} dovetail (VERIFY)",
     "short dovetail shoe under the case; slides into the receiver, "
     "front stop sets position, thumb screw locks",
     (0.40, 0.42, 0.46), True, "print", "PETG"),
    ("head_mount_receiver", "Head dock receiver (printed)", "1",
     f"{MOUNT_RECEIVER_L:g}×{MOUNT_RECEIVER_W:g} (VERIFY)",
     "grooved receiver bolted to the deck grid (fixed vertical angle "
     "on the chassis); same pattern mates the table dock later",
     (0.45, 0.47, 0.51), True, "print", "PETG"),
    ("table_dock", "Table dock (future)", "1",
     "receiver + hinge base, tilt range TBD (VERIFY)",
     "planned: weighted table base with the same dovetail receiver "
     "on a toothed tilt hinge; angle range designed later",
     (0.50, 0.52, 0.56), True, "print", "PETG"),
    ("head_dock", "Head dock hardware", "1 set",
     "thumb screw, GX12 umbilical pair (VERIFY)",
     "lock screw for the dovetail + umbilical: 12V charge x2, GND x2, "
     "USB D+/D-, dock-detect; servo PWM no longer crosses (Pi owns it)",
     (0.35, 0.30, 0.25), True, "bought", "rubber/steel"),
    ("head_ups", "Head UPS 3S + cells", "1",
     "93×60×28, 3×18650, in case (VERIFY)",
     "head power behind the panel; charges from the robot when docked",
     (0.80, 0.35, 0.15), True, "bought", ""),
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
MAST_LEN = LIDAR_Z - UPPER_TOP_Z

# Dock bracket front face, derived from the plate front edge (X = +PLATE_L/2).
DOCK_FACE_INNER_X = PLATE_L / 2.0 + DOCK_FACE_CLEAR
DOCK_FACE_OUTER_X = DOCK_FACE_INNER_X + DOCK_FACE_T
DOCK_PIN_TIP_X = DOCK_FACE_OUTER_X + DOCK_PIN_PROTRUDE

# Case + pan-tilt derived geometry (case top + the DZ offsets above).
CASE_TOP_Z = CASE_BOTTOM_Z + CASE_H        # 278
CASE_DEPTH_X = CASE_FRONT_X - CASE_BACK_X  # 48 (slim)
PANTILT_PAN_AXIS_X = (CASE_FRONT_X + CASE_BACK_X) / 2.0  # case-top centre
PANTILT_TILT_AXIS_X = PANTILT_PAN_AXIS_X + 6.0  # 6 mm ahead of the pan axis
PANTILT_YOKE_PLATE_BOT_Z = CASE_TOP_Z + PANTILT_YOKE_PLATE_BOT_DZ
PANTILT_YOKE_PLATE_TOP_Z = CASE_TOP_Z + PANTILT_YOKE_PLATE_TOP_DZ
PANTILT_TILT_AXIS_Z = CASE_TOP_Z + PANTILT_TILT_AXIS_Z_DZ
PANTILT_BOARD_X = PANTILT_TILT_AXIS_X + PANTILT_BOARD_BACK_DX  # board back face
PANTILT_LENS_TIP_DX = (PANTILT_BOARD_BACK_DX + CAM_BOARD_T
                       + CAM_LENS_HOUSE_D + CAM_LENS_TIP_D)
PANTILT_LENS_TIP_X = PANTILT_TILT_AXIS_X + PANTILT_LENS_TIP_DX
# Tray/arm corners ahead of / below the tilt axis, in the XZ plane, swept
# over the mechanical tilt range by check(). (dx, dz) rel. the tilt axis.
PANTILT_SWEEP_CORNERS = {
    "lens_tip_top": (PANTILT_LENS_TIP_DX, CAM_LENS_R),
    "lens_tip_bot": (PANTILT_LENS_TIP_DX, -CAM_LENS_R),
    "board_front_top": (PANTILT_BOARD_BACK_DX + CAM_BOARD_T, CAM_BOARD_H / 2.0),
    "board_front_bot": (PANTILT_BOARD_BACK_DX + CAM_BOARD_T, -CAM_BOARD_H / 2.0),
    "tray_front_bot": (PANTILT_BOARD_BACK_DX, -PANTILT_TRAY_H / 2.0),
    "tray_back_bot": (PANTILT_BOARD_BACK_DX - PANTILT_TRAY_T, -PANTILT_TRAY_H / 2.0),
    "arm_front_bot": (PANTILT_BOARD_BACK_DX, -4.0),
}


def _rot_xz(dx: float, dz: float, deg: float) -> tuple[float, float]:
    """Rotate (dx, dz) about the tilt (Y) axis; +deg looks up."""
    import math

    t = math.radians(deg)
    return (dx * math.cos(t) - dz * math.sin(t),
            dx * math.sin(t) + dz * math.cos(t))


def pantilt_swept_top_z() -> float:
    """Highest point of the tilting assembly over the mechanical range."""
    top = PANTILT_TILT_AXIS_Z
    deg = PANTILT_TILT_MECH_DOWN_DEG
    while deg <= PANTILT_TILT_MECH_UP_DEG:
        for dx, dz in PANTILT_SWEEP_CORNERS.values():
            top = max(top, PANTILT_TILT_AXIS_Z + _rot_xz(dx, dz, deg)[1])
        deg += 1.0
    return top


# Display derived geometry.
DISPLAY_FRONT_X = DISPLAY_BACK_X + DISPLAY_T
DISPLAY_TOP_Z = DISPLAY_CENTRE_Z + DISPLAY_PANEL_H / 2.0
DISPLAY_BOTTOM_Z = DISPLAY_CENTRE_Z - DISPLAY_PANEL_H / 2.0


def display_wedge_half_deg() -> float:
    """Half-angle of the forward lidar sector the panel occludes at the
    scan plane, seen from the lidar mast. The panel crosses Z=LIDAR_Z
    only because it starts 8 mm below it; the sector is static and is
    masked in scan processing (HARDWARE.md 9.6)."""
    import math

    dx = DISPLAY_BACK_X - LIDAR_MAST_POS[0]
    return math.degrees(math.atan2(DISPLAY_PANEL_W / 2.0, dx))


# Overall size including wheels, the camera lens tip, the display and
# (frontmost of all) the dock pogo pin tips.
OUTER_FRONT_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0,
                    PANTILT_LENS_TIP_X, DISPLAY_FRONT_X, DOCK_PIN_TIP_X)
OUTER_REAR_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0)
OUTER_L = OUTER_FRONT_X + OUTER_REAR_X
OUTER_W = TRACK + WHEEL_WIDTH
OUTER_H = max(LIDAR_Z + 30.0, pantilt_swept_top_z(), DISPLAY_TOP_Z)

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
        f"upper deck top at Z={UPPER_TOP_Z:.1f} mm, lidar at Z={LIDAR_Z:.0f} mm"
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
    out.append(
        f"carrier in case: PETG frame {CARRIER_W:g}×{CARRIER_H:g}×{CARRIER_T:g} "
        f"at X={CARRIER_FRONT_X:g}..{CARRIER_REAR_X:g}; Pi board panel-side "
        f"face at X={PI5_BOARD_X0:g} (NVMe pocket {CARRIER_REAR_X - PI5_BOARD_X0:g} mm "
        f"deep, VERIFY); UPS/bucks/PCA9685 ride the carrier rear face"
    )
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
    # Pan-tilt: sweep the tilting corners over the mechanical tilt range
    # and report the three clearances that actually bind (all VERIFY until
    # the sample camera/servo are measured -- see HARDWARE.md 9.5).
    swept_top = pantilt_swept_top_z()
    down = PANTILT_TILT_MECH_DOWN_DEG
    lens_bot = PANTILT_TILT_AXIS_Z + _rot_xz(
        *PANTILT_SWEEP_CORNERS["lens_tip_bot"], down)[1]
    tray_bot = PANTILT_TILT_AXIS_Z + _rot_xz(
        *PANTILT_SWEEP_CORNERS["tray_front_bot"], down)[1]
    arm_bot = PANTILT_TILT_AXIS_Z + _rot_xz(
        *PANTILT_SWEEP_CORNERS["arm_front_bot"], down)[1]
    torque = PANTILT_TILTING_MASS_G * PANTILT_TILTING_CG_DX / 10000.0
    out.append(
        f"pan-tilt (case-top turret): pan +/-{PANTILT_PAN_MECH_DEG:g}° mech "
        f"(soft +/-{PANTILT_PAN_SOFT_DEG:g}°), tilt "
        f"{PANTILT_TILT_MECH_DOWN_DEG:g}..+{PANTILT_TILT_MECH_UP_DEG:g}° mech "
        f"(soft {PANTILT_TILT_SOFT_DOWN_DEG:g}..+{PANTILT_TILT_SOFT_UP_DEG:g}°); "
        f"pan axis X={PANTILT_PAN_AXIS_X:g}, tilt axis "
        f"(X={PANTILT_TILT_AXIS_X:g}, Z={PANTILT_TILT_AXIS_Z:g}), swept top "
        f"Z={swept_top:.1f} mm (above the lidar plane -- inside the display "
        f"wedge, so no new occlusion); lens tip X={PANTILT_LENS_TIP_X:g} mm"
    )
    horn_top = CASE_TOP_Z + 35.0  # VERIFY against the sample servo + horn
    out.append(
        f"pan-tilt at full down-tilt: lens tip {lens_bot - CASE_TOP_Z:.1f} mm "
        f"above the case top (Z={CASE_TOP_Z:g}), tray bottom "
        f"{tray_bot - horn_top:.1f} mm above the pan horn "
        f"(horn top Z={horn_top:g} VERIFY), tilt-arm bottom "
        f"{arm_bot - PANTILT_YOKE_PLATE_TOP_Z:.1f} mm above the yoke rails"
    )
    if min(lens_bot - CASE_TOP_Z,
           tray_bot - horn_top,
           arm_bot - PANTILT_YOKE_PLATE_TOP_Z) < 1.5:
        out.append("  FAIL: pan-tilt collides at the down-tilt limit")
    out.append(
        f"pan-tilt tilt torque {torque:.2f} kg·cm worst case "
        f"({PANTILT_TILTING_MASS_G:g} g at {PANTILT_TILTING_CG_DX:g} mm, "
        f"VERIFY) vs MG90S stall {MG90S_STALL_KGCM_6V:g} kg·cm @ 6 V (VERIFY)"
    )
    if torque > MG90S_STALL_KGCM_6V / 4.0:
        out.append("  FAIL: tilt load exceeds a quarter of servo stall")
    # Case stack: panel back to rear-cover inner face must fit the Pi
    # stack (carrier/NVMe pocket + board + cooler; no audio HAT any
    # more -- INMP441 is a cabled module in the right-wall pod).
    stack_avail = DISPLAY_BACK_X - (CASE_BACK_X + CASE_WALL_T)
    out.append(
        f"display case (slim): panel {DISPLAY_PANEL_W:g}×{DISPLAY_PANEL_H:g} "
        f"(VERIFY) in {CASE_W:g}×{CASE_H:g}×{CASE_DEPTH_X:g} case "
        f"(front X={CASE_FRONT_X:g}, back X={CASE_BACK_X:g}); Pi stack "
        f"depth available {stack_avail:.1f} mm vs need "
        f"{CASE_STACK_NEED:g} mm (VERIFY); crosses the lidar plane in a "
        f"+/-{display_wedge_half_deg():.1f} deg forward wedge (mask it "
        f"in scan processing, HARDWARE.md 9.6)"
    )
    if stack_avail < CASE_STACK_NEED:
        out.append("  FAIL: Pi stack does not fit behind the panel")
    if PANTILT_FLANGE_L > CASE_DEPTH_X:
        out.append("  FAIL: pan-tilt flange overhangs the slim case top")
    # UPS zone depth off the carrier rear face vs the rear cover.
    ups_back_x = CARRIER_REAR_X - 28.0
    out.append(
        f"head UPS zone: carrier rear X={CARRIER_REAR_X:g} back 28 mm to "
        f"X={ups_back_x:g}, rear-cover inner face at "
        f"X={CASE_BACK_X + CASE_WALL_T:g} "
        f"({ups_back_x - CASE_BACK_X - CASE_WALL_T:.1f} mm air, VERIFY)"
    )
    if ups_back_x < CASE_BACK_X + CASE_WALL_T:
        out.append("  FAIL: head UPS hits the rear cover")
    # Speaker pods vs the pan-tilt sweep: pod inner edge (Y) must clear
    # the widest swept camera point (lens tip ahead of the pan axis).
    spk_inner_y = SPEAKER_Y - SPEAKER_W / 2.0
    sweep_r = PANTILT_LENS_TIP_DX + (PANTILT_TILT_AXIS_X - PANTILT_PAN_AXIS_X)
    out.append(
        f"speaker pods at Y=+/-{SPEAKER_Y:g} (inner edge Y={spk_inner_y:g}) "
        f"vs pan-tilt sweep radius ~{sweep_r:.1f} mm "
        f"({spk_inner_y - sweep_r:.1f} mm clear, VERIFY)"
    )
    if spk_inner_y - sweep_r < 1.5:
        out.append("  FAIL: speaker pod fouls the pan-tilt sweep")
    out.append(
        f"dovetail mount: groove {MOUNT_GROOVE_W:g} vs fin {MOUNT_FIN_W:g} "
        f"({(MOUNT_GROOVE_W - MOUNT_FIN_W) / 2:.2f} mm/side clearance); "
        f"stack deck top {UPPER_TOP_Z:g} + receiver {MOUNT_RECEIVER_H:g} "
        f"+ shoe {MOUNT_SHOE_T:g} = case bottom Z={CASE_BOTTOM_Z:g}; "
        f"lock screw at {MOUNT_LOCK_POS}"
    )
    if (MOUNT_GROOVE_W - MOUNT_FIN_W) / 2.0 < 0.15:
        out.append("  FAIL: dovetail fin binds in the receiver groove")
    if UPPER_TOP_Z + MOUNT_RECEIVER_H + MOUNT_SHOE_T != CASE_BOTTOM_Z:
        out.append("  FAIL: case bottom does not sit on the mount stack")
    out.append(
        f"overall {OUTER_L:.0f} × {OUTER_W:.0f} × {OUTER_H:.0f} mm, "
        f"mecanum k = {K_MECANUM:.0f} mm"
    )
    return out


if __name__ == "__main__":
    print("\n".join(check()))
