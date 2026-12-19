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
# Ranges are mechanical (geometry-checked in check()); the ESP32 firmware
# soft limits sit 5 deg inside them, and both sit inside the MG90S's own
# ~180 deg of travel (VERIFY on the sample -- clones vary).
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
PANTILT_PAN_SOFT_DEG = 80.0         # +/- commanded by the ESP32
PANTILT_TILT_MECH_DOWN_DEG = -55.0  # negative = looking down
PANTILT_TILT_MECH_UP_DEG = 40.0
PANTILT_TILT_SOFT_DOWN_DEG = -50.0
PANTILT_TILT_SOFT_UP_DEG = 35.0

PANTILT_FLANGE_L = 58.0             # turret flange on the case top (X)
PANTILT_FLANGE_W = 54.0             # (Y); holes on a 44 mm square
PANTILT_FLANGE_T = 4.0
PANTILT_PAN_AXIS_X = 128.0          # case-top centre (case X 96..158)
PANTILT_WELL_OUT = 48.0             # turret well outer square (X x Y)
PANTILT_WELL_TOP_DZ = 26.0          # well top above the case top (Z=311)

PANTILT_YOKE_PLATE_BOT_DZ = 37.0    # yoke plate above the case top...
PANTILT_YOKE_PLATE_TOP_DZ = 41.0    # ...top at case-top+41, axis 17 above it
PANTILT_TILT_AXIS_Z_DZ = 58.0       # tilt axis above case top (Z = 343)
PANTILT_TILT_AXIS_X = 134.0         # 6 mm ahead of the pan axis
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
# Solid stand companion + chassis track (HARDWARE.md 9.6.1). The head
# is now a self-contained unit: display case (panel in a printed
# enclosure, Pi 5 + head UPS + both bucks INSIDE behind the panel),
# pan-tilt turret on the case top, the whole case bolted to a stand
# plate whose runner fins engage two rails bolted to the upper deck.
# Slide forward on the track to dock, two thumb screws lock it,
# slide back and lift to undock -- on the table the runners are the
# stand's sled feet. Stack (docked): deck 132, rail cheeks to 142,
# runner shoulder 142..150, stand plate 150..153, case 153..285,
# turret + camera to ~355. The robot's own UPS stays under the deck
# (motors/ESP32/lidar); the head UPS charges from it when docked.
# --------------------------------------------------------------------------
CASE_FRONT_X = 158.0          # bezel front face (panel glass flush)
CASE_BACK_X = 96.0            # rear cover back face; depth 62
CASE_W = 172.0                # across (Y), +/-86
CASE_H = 132.0                # height (Z), 153..285 when docked
CASE_BOTTOM_Z = 153.0         # on the stand plate top
CASE_WALL_T = 3.0             # printed shell / rear cover thickness
CASE_PI_CENTRE_Z = 246.0      # Pi board centre height (zone above UPS)
CASE_UPS_CENTRE_Z = 186.0     # head UPS centre height (zone below Pi)
CASE_BUCK_Y = 62.0            # bucks beside the UPS at Y=+/-62
CASE_STACK_NEED = 49.0        # riser14 + board1.6 + cooler15 + HAT18 (VERIFY)

STAND_PLATE_L = 195.0         # X: -40..155 in robot coordinates
STAND_PLATE_W = 210.0         # Y: +/-105
STAND_PLATE_T = 3.0
STAND_PLATE_CENTRE_X = 57.5   # stand centre in robot X
STAND_PLATE_Z = 150.0         # stand plate underside when docked
TRACK_RAIL_Y = 80.0           # rail centreline (deck grid line)
TRACK_RAIL_X0, TRACK_RAIL_X1 = -30.0, 140.0
TRACK_GROOVE_HALF = 3.25      # groove half-width (fin is 6 wide, +/-3)
TRACK_FIN_HALF = 3.0          # runner fin half-width, 0.25/side clearance
TRACK_THUMB_POS = [(60.0, 0.0), (-20.0, 0.0)]  # stand->deck screws (grid holes)

# --------------------------------------------------------------------------
# Display (HARDWARE.md 9.6): Waveshare 7inch HDMI LCD (H), no case.
# Vendor drawing numbers (Exterior-Size diagram + FAQ), all VERIFY on the
# sample -- Waveshare revises the PCB (the sample will be Rev4.x).
# Placement: landscape, vertical, inside the printed case (above).
# The panel is 165x124 against a 68 mm deck-to-lidar budget, so it
# cannot sit on the deck or on the front face (the front face is the
# dock); the case stands on the stand plate at the front of the deck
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
PI5_HOLE_D = 2.8            # M2.5 clearance (in the printed riser)
# The Pi now sits vertically behind the panel (9.6): board plane YZ,
# component side to the rear cover, NVMe cavity toward the panel.
PI5_RISER_H = 14.0          # panel-back to Pi-board: PCIe adapter + NVMe
PI5_RISER_L = 96.0          # printed riser plate across (Y); board 85 wide
PI5_RISER_W = 64.0          # riser plate vertical (Z); board 56 tall
PI5_BOARD_BACK_X = DISPLAY_BACK_X - PI5_RISER_H  # 137.12: Pi board panel-side face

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
LAYOUT_BUCK_SIZE = (38.0, 24.0)     # in case: 24 across (Y) x 38 vertical (Z)
LAYOUT_SPEAKER_POS = (45.0, 68.0)   # stand top front-left, printed baffle
LAYOUT_SPEAKER_D = 58.0             # baffle OD; driver hole is printed, VERIFY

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
     "compute: ASR/TTS, ROS 2, Nav2", (0.14, 0.46, 0.26), False, "bought", ""),
    ("pi5_riser", "Pi riser (printed)", "1", f"{PI5_RISER_L:g}×{PI5_RISER_W:g}×{PI5_RISER_H:g} vertical (VERIFY)",
     "holds Pi behind the panel; NVMe cavity toward the panel", (0.45, 0.75, 0.45), True, "print", "PETG"),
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
    ("buck_5v1", "XL4015 5.1 V buck", "1", f"{LAYOUT_BUCK_SIZE[1]:g}×{LAYOUT_BUCK_SIZE[0]:g} in case (VERIFY)",
     "Pi 5 + display power, inside the case (+hold-up cap)", (0.55, 0.35, 0.20), True, "bought", ""),
    ("buck_6v", "XL4015 6 V buck", "1", f"{LAYOUT_BUCK_SIZE[1]:g}×{LAYOUT_BUCK_SIZE[0]:g} in case (VERIFY)",
     "pan-tilt servos, inside the case, fused 5 A", (0.65, 0.42, 0.25), True, "bought", ""),
    ("speaker_baffle", "Speaker baffle (printed)", "1", f"Ø{LAYOUT_SPEAKER_D:g} disc",
     "3 W 8 ohm speaker, on the stand top front-left", (0.50, 0.50, 0.55), True, "print", "PETG"),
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
     f"flange {PANTILT_FLANGE_L:g}×{PANTILT_FLANGE_W:g} on case top, well {PANTILT_WELL_OUT:g} sq",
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
     "Y in the yoke cheeks); ESP32 LEDC PWM off the fused 6 V rail",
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
     "removable rear cover: vents, buck pots, HAT mic opening (VERIFY)",
     (0.35, 0.37, 0.40), True, "print", "PETG"),
    ("stand_plate", "Stand plate", "1",
     f"{STAND_PLATE_L:g}×{STAND_PLATE_W:g}×{STAND_PLATE_T:g} (VERIFY)",
     "stand base: carries the case, speaker baffle and track runners",
     (0.55, 0.57, 0.60), True, "laser", "aluminium 5052"),
    ("head_rail", "Track rail (printed)", "2",
     "170 long, grooved bar at Y=+/-80 (VERIFY)",
     "bolted to the deck grid; stand runner fins slide in the groove",
     (0.40, 0.42, 0.46), True, "print", "PETG"),
    ("head_dock", "Head dock hardware", "1 set",
     "runners+fins, 2x thumb screws, stop caps (VERIFY)",
     "slide-to-dock: fins guide in the rails, stop sets position, screws lock",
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
CASE_TOP_Z = CASE_BOTTOM_Z + CASE_H        # 285
STAND_PLATE_TOP_Z = STAND_PLATE_Z + STAND_PLATE_T  # 153 = case bottom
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
        f"Pi riser vertical in case: plate {PI5_RISER_L:g}×{PI5_RISER_W:g}, "
        f"board back at X={PI5_BOARD_BACK_X:.1f} (panel back "
        f"{DISPLAY_BACK_X:.1f} minus riser depth {PI5_RISER_H:g})"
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
    # stack (riser/NVMe + board + cooler + HAT), all VERIFY reserves.
    stack_avail = DISPLAY_BACK_X - (CASE_BACK_X + CASE_WALL_T)
    out.append(
        f"display case: panel {DISPLAY_PANEL_W:g}×{DISPLAY_PANEL_H:g} "
        f"(VERIFY) in {CASE_W:g}×{CASE_H:g} case (front X={CASE_FRONT_X:g}, "
        f"back X={CASE_BACK_X:g}); Pi stack depth available "
        f"{stack_avail:.1f} mm vs need {CASE_STACK_NEED:g} mm (VERIFY); "
        f"crosses the lidar plane in a +/-{display_wedge_half_deg():.1f} deg "
        f"forward wedge (mask it in scan processing, HARDWARE.md 9.6)"
    )
    if stack_avail < CASE_STACK_NEED:
        out.append("  FAIL: Pi stack does not fit behind the panel")
    out.append(
        f"track dock: groove half-width {TRACK_GROOVE_HALF:g} vs fin "
        f"{TRACK_FIN_HALF:g} ({TRACK_GROOVE_HALF - TRACK_FIN_HALF:.2f} mm/side "
        f"clearance); stand plate Z={STAND_PLATE_Z:g}..{STAND_PLATE_TOP_Z:g} "
        f"on runner shoulders at cheek-top Z=142; thumb screws at "
        f"{TRACK_THUMB_POS} into deck grid holes"
    )
    if TRACK_GROOVE_HALF - TRACK_FIN_HALF < 0.15:
        out.append("  FAIL: runner fin binds in the rail groove")
    out.append(
        f"overall {OUTER_L:.0f} × {OUTER_W:.0f} × {OUTER_H:.0f} mm, "
        f"mecanum k = {K_MECANUM:.0f} mm"
    )
    return out


if __name__ == "__main__":
    print("\n".join(check()))
