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

# (Legacy 2D lidar + mast removed: camera-only navigation; the freed rear
# deck carries the relocated pod_base and the display mast.)

# --------------------------------------------------------------------------
# Pod base stand + SO-ARM101 + decoupled display mast (HARDWARE.md 9.5/9.6)
#
# Layout (front = +X):
#   1. `pod_base`: printable PETG stand (160 x 184 x 56 mm) at the BACK of
#      the upper deck, housing Pi 5 (+ NVMe + active cooler), UPS Module 3S
#      (direct 5V/5A and 12V 3S, no bucks), 1x speaker + amp, INMP441 mic,
#      and the Waveshare Bus Servo Adapter (A). Bolts to existing grid holes.
#   2. `display_mast` module: detachable pan/tilt display module docked on
#      the pod lid rear (ID8 pan at mast base + ID7 tilt in the cradle), so
#      it can face the user while talking. DECOUPLED from the arm: panning/
#      tilting it never moves the arm and the parked arm folds below it.
#   3. `so101_*`: detachable 6-DOF SO-ARM101 follower module, docked LOW on
#      the rover deck in front of the pod (full robot) or on the shared
#      pod-lid dock at the display position (table mode, no display module).
#      Deck dock: shoulder Z~252, floor reach in front.
#   4. Top-rail cameras: `depth_camera_display` (RGB-D, left) +
#      `good_rgb_display` (autofocus RGB for look-and-*, right).
#   5. `wrist_camera`: small RGB module on the SO-ARM101 wrist link.
# --------------------------------------------------------------------------
POD_BASE_L = 160.0              # X length
POD_BASE_W = 184.0              # Y width
POD_BASE_H = 56.0               # Z height
POD_BASE_WALL_T = 4.0           # PETG shell/lid thickness
POD_BASE_CENTRE_X = -40.0       # rover X centre (spans -120..+40, Y -92..+92)
POD_BASE_BOLTS = [              # surviving upper-plate M3 grid holes
    (-100.0, 80.0), (-100.0, -80.0), (-20.0, 80.0), (-20.0, -80.0),
]

# Pod-base internal layout: (cx_local, cy_local, dx, dy, dz) relative to
# pod_base centre (X, Y) and pod_base bottom (Z=0 inside pod_base).
POD_UPS_SIZE = (93.0, 60.0, 28.0)          # Waveshare UPS Module 3S + 3x18650
POD_UPS_LOCAL = (-24.0, -52.0)             # rear-right zone inside pod_base
POD_PI5_SIZE = (85.0, 56.0, 26.0)          # Pi 5 + NVMe under + active cooler
POD_PI5_LOCAL = (-30.0, 48.0)              # rear-left zone, ports toward -X
SERVO_ADAPTER_SIZE = (42.0, 33.0, 15.0)    # VERIFY: Waveshare Bus Servo Adapter (A)
SERVO_ADAPTER_LOCAL = (-24.0, 0.0)         # centre-rear zone
AUDIO_AMP_SIZE = (30.0, 22.0, 10.0)        # VERIFY: compact USB/I2S 3W mono amp
AUDIO_AMP_LOCAL = (18.0, 0.0)              # centre-mid zone
SPEAKER_L = 70.0                           # VERIFY: enclosed 3W 8R body (along Y)
SPEAKER_W = 31.0                           # across (along X in pod_base)
SPEAKER_T = 22.0                           # height (along Z in pod_base)
POD_SPEAKER_LOCAL = (56.0, -42.0)          # front-right acoustic bay (1x speaker)
MIC_MODULE = (18.0, 16.0, 4.0)             # VERIFY: INMP441 breakout (Z x Y x X)
POD_MIC_LOCAL = (73.0, 34.0)               # front-left acoustic port (+X forward)

# SO-ARM101 (SO-101 follower) + 12V STS3215 C018 servos (all VERIFY on kit)
STS3215_BODY = (45.2, 24.7, 35.0)          # VERIFY: Waveshare/Feetech STS3215
STS3215_MASS_G = 70.0                      # VERIFY
STS3215_STALL_KGCM_12V = 30.0              # VERIFY: C018 12V variant (6-12.6V)

SO101_BASE_L = 100.0                       # VERIFY: base_so101_v2 footprint (X)
SO101_BASE_W = 100.0                       # VERIFY: base_so101_v2 footprint (Y)
SO101_BASE_H = 62.0                        # VERIFY: base height above upper plate top
SO101_BASE_X = 95.0                        # deck-mounted in front of pod (spans 45..145)
SO101_PAN_MECH_DEG = 110.0                 # +/- SO-ARM101 shoulder_pan mech limit
SO101_PAN_SOFT_DEG = 90.0                  # +/- commanded soft limit (cable slack)
SO101_SHOULDER_DZ = 54.2                   # so101_new_calib shoulder_lift Z offset
SO101_SHOULDER_DX = -12.0                  # shoulder_lift pivot X rel. pan axis
SO101_UPPER_ARM_LEN = 112.6                # so101_new_calib upper_arm_link
SO101_LOWER_ARM_LEN = 134.9                # so101_new_calib lower_arm_link
SO101_WRIST_LEN = 61.1                     # so101_new_calib wrist_link
SO101_GRIPPER_LEN = 65.0                   # VERIFY: gripper jaw length
SO101_PARK_A1_DEG = -100.0                 # parked fold (deck dock): upper arm back over pod
SO101_PARK_A2_DEG = 95.0                   # parked fold (deck dock): forearm forward, below display
SO101_PARK_LID_A1_DEG = 138.0              # parked fold (lid dock): upper arm down-forward over lid
SO101_PARK_LID_A2_DEG = -55.0              # parked fold (lid dock): forearm folds back above upper arm

# Decoupled display mast on the pod lid (rear): ID8 pan servo at the mast
# base + ID7 tilt servo in the cradle. The arm never carries the display.
DISPLAY_MAST_X = -85.0                     # mast centre X on pod lid (spans pod rear)
DISPLAY_TILT_OFFSET_X = 68.0               # tilt axis ahead of mast axis
DISPLAY_TILT_OFFSET_Z = 160.0              # tilt axis above pod_base top (pan sweep clears arm turret)
DISPLAY_PAN_MECH_DEG = 110.0               # +/- mast pan mechanical limit (cable slack)
DISPLAY_PAN_SOFT_DEG = 90.0                # +/- commanded pan limit: face the user while talking
DISPLAY_TILT_MECH_DOWN_DEG = -30.0         # negative = looking down
DISPLAY_TILT_MECH_UP_DEG = 45.0            # positive = looking up
DISPLAY_TILT_SOFT_DOWN_DEG = -25.0
DISPLAY_TILT_SOFT_UP_DEG = 40.0

# Universal detachable-module dock interface (HARDWARE.md 9.11): ONE bolt/
# dowel/connector pattern relative to a dock centre, used by every dock.
# The pod-lid dock (centre = DISPLAY_MAST_X) is SHARED: the display module
# or the arm module docks there (never both); the rover-deck dock uses the
# same pattern at ARM_DOCK_DECK_X for the arm module (full-robot mode).
DOCK_BOLT_POS = [(-25.0, -25.0), (-25.0, 25.0), (25.0, -25.0), (25.0, 25.0)]  # rel dock centre
DOCK_DOWEL_POS = [(-25.0, 0.0), (25.0, 0.0)]     # locating dowels, rel dock centre
DOCK_CONNECTOR_DX0 = 36.0                  # flush connector panel, rel centre X start (+X side)
DOCK_CONNECTOR_DX1 = 52.0                  # flush connector panel, rel centre X end
DOCK_PLATE_T = 4.0                         # preserved: module mounting plate thickness
DOCK_PLATE_DX = -35.0                      # module plate rear edge rel pattern centre (spans -35..+69)
DISPLAY_DOCK_PLATE_L = 104.0               # standard module plate (X) — identical for display + arm
DISPLAY_DOCK_PLATE_W = 104.0               # standard module plate (Y) — identical for display + arm
DISPLAY_DOCK_PLATE_DX = DOCK_PLATE_DX      # display plate rear edge rel pattern centre
ARM_DOCK_PLATE_L = 104.0                   # arm module plate footprint (X), fused under so101_base
ARM_DOCK_PLATE_W = 104.0                   # arm module plate footprint (Y)
ARM_DOCK_PLATE_DX = DOCK_PLATE_DX          # arm plate rear edge rel pattern centre
ARM_DOCK_DECK_X = 78.0                     # deck dock pattern centre world X (plate spans 43..147)
ARM_DOCK_LID_X = DISPLAY_MAST_X + 17.0     # arm base centre world X on shared lid dock (-68; plate -120..-16)
ARM_DOCK_LID_INSERT_POS = [(DISPLAY_MAST_X + dx, dy) for dx, dy in DOCK_BOLT_POS]   # lid bolt inserts, world XY
ARM_DOCK_LID_DOWEL_POS = [(DISPLAY_MAST_X + dx, dy) for dx, dy in DOCK_DOWEL_POS]   # lid dowels, world XY

# VESA 75x75 mount + slim 7-inch display housing (no Pi/UPS/bucks inside)
VESA_PITCH = 75.0                          # standard 75x75 mm VESA hole pattern
VESA_HOLE_D = 4.2                          # M4 clearance / brass insert pilot
VESA_BRACKET_W = 90.0                      # printed VESA flange (Y)
VESA_BRACKET_H = 90.0                      # printed VESA flange (Z)
VESA_BRACKET_T = 4.0                       # plate thickness (X)
VESA_STANDOFF_DX = 24.0                    # housing rear face ahead of tilt axis

DISPLAY_HOUSING_W = 172.0                  # across (Y), +/-86
DISPLAY_HOUSING_H = 132.0                  # height (Z)
DISPLAY_HOUSING_DEPTH = 22.0               # slimmed depth (X): panel + cable gap + VESA back
DISPLAY_HOUSING_WALL_T = 3.0               # bezel / rear cover thickness

# Two cameras share a rail on top of the display housing (VERIFY models):
# generic RGB-D depth camera (left, D405/D435-class envelope) + good RGB
# overview camera (right, autofocus class for "look and ..." VLM turns).
DEPTH_CAM_BODY_W = 95.0                    # across (Y)
DEPTH_CAM_BODY_H = 37.0                    # height (Z at neutral)
DEPTH_CAM_BODY_D = 25.0                    # depth (X)
DEPTH_CAM_Y = -36.0                        # body centre Y on the top rail
DEPTH_CAM_LENS_D = 6.0                     # VERIFY: lens/IR windows ahead of body face
DEPTH_CAM_LENS_R = 7.0                     # VERIFY: lens barrel radius (visual stand-in)
DEPTH_CAM_MOUNT_W = 170.0                  # top rail width (Y), spans the display top
DEPTH_CAM_MOUNT_H = 12.0                   # top rail height above display top (Z)
DEPTH_CAM_MOUNT_DEPTH = 30.0               # top rail depth (X)
DEPTH_CAM_MASS_G = 90.0                    # VERIFY: typical RGB-D module
GOOD_RGB_BODY_W = 64.0                     # across (Y)
GOOD_RGB_BODY_H = 28.0                     # height (Z at neutral)
GOOD_RGB_BODY_D = 24.0                     # depth (X)
GOOD_RGB_Y = 52.0                          # body centre Y on the top rail
GOOD_RGB_LENS_D = 6.0                      # VERIFY: lens ahead of body face
GOOD_RGB_LENS_R = 6.0                      # VERIFY: lens barrel radius
GOOD_RGB_MASS_G = 45.0                     # VERIFY: typical autofocus RGB module
DISPLAY_TILTING_MASS_G = 430.0             # VERIFY: LCD + housing + VESA + both top cameras
DISPLAY_TILTING_CG_DX = 40.0               # VERIFY: CG ahead of tilt axis, mm
DEPTH_CAM_USB_LEN = 400.0                  # VERIFY: USB3 cable pod lid -> Pi 5

# Small RGB camera on the SO-ARM101 wrist link (eye-in-hand, VERIFY module)
WRIST_CAM_BODY_W = 20.0                    # across (Y)
WRIST_CAM_BODY_H = 10.0                    # height (Z above wrist link)
WRIST_CAM_BODY_D = 30.0                    # along wrist link (X)
WRIST_CAM_LENS_D = 6.0                     # VERIFY: lens ahead of body face (+X)
WRIST_CAM_LENS_R = 5.0                     # VERIFY: lens barrel radius
WRIST_CAM_MOUNT_W = 24.0                   # printed mount width (Y)
WRIST_CAM_MOUNT_H = 10.0                   # printed mount height (Z)
WRIST_CAM_MOUNT_D = 36.0                   # printed mount length (X)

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
DISPLAY_HOLE_D = 3.4        # VERIFY: ear holes (M3 assumed)
DISPLAY_ACTIVE_W = 152.0    # VERIFY: active area across (from 7" diagonal)
DISPLAY_ACTIVE_H = 89.0     # VERIFY: active area vertical
DISPLAY_T = 6.88            # VERIFY: screen+TP+PCB thickness (vendor FAQ)
DISPLAY_MASS_G = 230.0      # VERIFY
DISPLAY_CURRENT_A = 0.85    # VERIFY: vendor FAQ 750-850 mA at 5 V

# Operator / charging provisions cut into the plates (HARDWARE.md 9.10).
ESTOP_HOLE_D = 22.0             # panel mushroom switch, upper plate front-right
ESTOP_POS = (130.0, -80.0)      # clear of relocated pod (x<=-120..40) + arm base (y>=-50)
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
# The Pi 5 sits horizontally inside pod_base (board plane XY, cooler up,
# NVMe SSD underneath on the PCIe-to-M.2 (D) adapter, rear ports at -X).
PI5_BOARD_X0 = POD_BASE_CENTRE_X + POD_PI5_LOCAL[0] - POD_PI5_SIZE[0] / 2.0
PI5_BOARD_BACK_X = PI5_BOARD_X0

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
     "compute in pod_base: ASR/TTS, vision, SO-ARM101 + display owner; direct 5V/5A from UPS 3S",
     (0.14, 0.46, 0.26), False, "bought", ""),
    ("nvme_ssd", "NVMe SSD 2280", "1", "80×22, on PCIe adapter under Pi",
     "boot + workspace (Lexar 250 GB)", (0.25, 0.55, 0.35), True, "bought", ""),
    ("ups_module", "UPS Module 3S + cells (robot)", "1", "93×60×28, 3×18650",
     "robot UPS under deck: motors/ESP32; charges pod UPS when docked", (0.82, 0.34, 0.14), False, "bought", ""),
    ("pod_ups", "UPS Module 3S + cells (pod)", "1", "93×60×28, 3×18650",
     "pod power in pod_base: direct 5V/5A to Pi+LCD, 12V 3S to STS3215 servos (no bucks)",
     (0.80, 0.35, 0.15), False, "bought", ""),
    ("servo_bus_adapter", "Bus Servo Adapter (A)", "1",
     f"{SERVO_ADAPTER_SIZE[0]:g}×{SERVO_ADAPTER_SIZE[1]:g}×{SERVO_ADAPTER_SIZE[2]:g} (VERIFY)",
     "Waveshare UART/USB TTL bus adapter in pod_base; drives 8x 12V STS3215 C018",
     (0.28, 0.32, 0.58), True, "bought", ""),
    ("audio_amp", "Compact 3W audio amp", "1",
     f"{AUDIO_AMP_SIZE[0]:g}×{AUDIO_AMP_SIZE[1]:g}×{AUDIO_AMP_SIZE[2]:g} (VERIFY)",
     "USB/I2S 3W amp in pod_base driving the single front speaker",
     (0.42, 0.32, 0.52), True, "bought", ""),
    ("esp32_carrier", "ESP32-S3 carrier", "1", f"{LAYOUT_ESP32_SIZE[0]:g}×{LAYOUT_ESP32_SIZE[1]:g}",
     "motor loop, encoders, IMU, watchdog; board bought", (0.20, 0.55, 0.30), False,
     "print", "PETG"),
    ("imu", "MPU6050 IMU", "1", "20×14 module on carrier",
     "yaw rate for odometry fusion", (0.10, 0.40, 0.65), False, "bought", ""),
    ("bts7960", "BTS7960 driver + tray", "4", f"tray {LAYOUT_BTS_SIZE[0]:g}×{LAYOUT_BTS_SIZE[1]:g}, ~35 tall (VERIFY)",
     "H-bridge per motor, heatsink up; board bought", (0.30, 0.30, 0.55), True,
     "print", "PETG"),
    ("speaker_driver", "Mini speaker 3W 8R (bought)", "1",
     f"{SPEAKER_W:g}×{SPEAKER_L:g}×{SPEAKER_T:g} (VERIFY)",
     "1x enclosed 3W 8-ohm speaker (hshop) inside pod_base front bay",
     (0.55, 0.55, 0.60), True, "bought", ""),
    ("mic_inmp441", "INMP441 I2S mic module", "1",
     f"{MIC_MODULE[0]:g}×{MIC_MODULE[1]:g} (VERIFY)",
     "standalone I2S MEMS breakout in pod_base front port, cable to Pi 40-pin",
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
    ("pod_base_shell", "Pod base shell (printed)", "1",
     f"{POD_BASE_L:g}×{POD_BASE_W:g}×{POD_BASE_H - POD_BASE_WALL_T:g} (VERIFY)",
     "PETG base stand housing Pi 5, UPS 3S, 1x speaker, mic, servo adapter; bolts to rover grid",
     (0.30, 0.32, 0.36), True, "print", "PETG"),
    ("pod_base_lid", "Pod base top lid (printed)", "1",
     f"{POD_BASE_L:g}×{POD_BASE_W:g}×{POD_BASE_WALL_T:g} (VERIFY)",
     "removable PETG top deck carrying the display mast + cable pass-through",
     (0.36, 0.38, 0.42), True, "print", "PETG"),
    ("so101_base", "SO-ARM101 base (printed)", "1",
     f"{SO101_BASE_L:g}×{SO101_BASE_W:g}×{SO101_BASE_H:g} (VERIFY)",
     "base_so101_v2 + holder + fused dock plate; docks on rover deck (full robot) or pod lid (table mode); holds pan servo",
     (0.25, 0.27, 0.30), True, "print", "PETG"),
    ("so101_rotation_pitch", "SO-ARM101 Rotation_Pitch (printed)", "1",
     "standard SO101 turret (VERIFY)",
     "standard SO-ARM101 shoulder turret: carries shoulder_lift; display is decoupled onto its own mast",
     (0.85, 0.45, 0.15), True, "print", "PETG"),
    ("so101_upper_arm", "SO-ARM101 upper arm (printed)", "1",
     f"link {SO101_UPPER_ARM_LEN:g} mm (VERIFY)",
     "upper_arm_so101_v1 driven by shoulder_lift servo",
     (0.88, 0.52, 0.20), True, "print", "PETG"),
    ("so101_lower_arm", "SO-ARM101 lower arm (printed)", "1",
     f"link {SO101_LOWER_ARM_LEN:g} mm (VERIFY)",
     "lower_arm_so101_v1 driven by elbow_flex servo",
     (0.90, 0.58, 0.25), True, "print", "PETG"),
    ("so101_wrist", "SO-ARM101 wrist (printed)", "1",
     f"link {SO101_WRIST_LEN:g} mm (VERIFY)",
     "wrist_roll_so101_v1 driven by wrist_flex + wrist_roll servos",
     (0.92, 0.65, 0.30), True, "print", "PETG"),
    ("so101_gripper", "SO-ARM101 gripper (printed)", "1",
     f"jaw {SO101_GRIPPER_LEN:g} mm (VERIFY)",
     "SO-ARM101 fixed + moving_jaw_so101_v1 gripper",
     (0.94, 0.72, 0.35), True, "print", "PETG"),
    ("sts3215_servo", "STS3215 C018 12V servo", "8",
     f"{STS3215_BODY[0]:g}×{STS3215_BODY[1]:g}×{STS3215_BODY[2]:g}, {STS3215_STALL_KGCM_12V:g} kg·cm (VERIFY)",
     "6x SO-ARM101 joints (1:345) + display pan (ID8, mast base) + display tilt (ID7, mast cradle); direct 12V 3S",
     (0.15, 0.35, 0.75), True, "bought", ""),
    ("vesa_bracket", "VESA 75×75 tilt bracket (printed)", "1",
     f"{VESA_BRACKET_W:g}×{VESA_BRACKET_H:g}×{VESA_BRACKET_T:g}, {VESA_PITCH:g}×{VESA_PITCH:g} M4 (VERIFY)",
     "bolts to the display-mast tilt horn and carries display_housing via VESA 75x75; pans+tilts with the display module",
     (0.45, 0.75, 0.45), True, "print", "PETG"),
    ("display_lcd", "7in HDMI LCD (H)", "1",
     f"{DISPLAY_PANEL_W:g}×{DISPLAY_PANEL_H:g}×{DISPLAY_T:g} (VERIFY), "
     f"holes {DISPLAY_HOLE_PITCH_Y:g}×{DISPLAY_HOLE_PITCH_Z:g}, "
     f"{DISPLAY_CURRENT_A:g} A @ 5 V (VERIFY)",
     "face/status panel in slim display_housing; HDMI/touch/5V from pod_base UPS",
     (0.08, 0.10, 0.14), True, "bought", ""),
    ("display_housing", "Display housing front (printed)", "1",
     f"{DISPLAY_HOUSING_W:g}×{DISPLAY_HOUSING_H:g}×{DISPLAY_HOUSING_DEPTH:g} (VERIFY)",
     "slim bezel + shell around 7in LCD; carries the top camera rail (depth + good RGB)",
     (0.30, 0.32, 0.36), True, "print", "PETG"),
    ("display_housing_back", "Display VESA rear cover (printed)", "1",
     f"{DISPLAY_HOUSING_W:g}×{DISPLAY_HOUSING_H:g}×{DISPLAY_HOUSING_WALL_T:g}, VESA {VESA_PITCH:g}×{VESA_PITCH:g} (VERIFY)",
     "rear cover with 4x M4 VESA 75x75 brass inserts + cable exit",
     (0.35, 0.37, 0.40), True, "print", "PETG"),
    ("display_dock_plate", "Display dock plate (printed)", "1",
     f"{DISPLAY_DOCK_PLATE_L:g}×{DISPLAY_DOCK_PLATE_W:g}×4 mm standard module plate at X={DISPLAY_MAST_X:g} (VERIFY)",
     "fixed half of the display-module dock on pod lid: bolt flange + connector block; pan servo sits on it",
     (0.32, 0.34, 0.38), True, "print", "PETG"),
    ("display_mast", "Display mast rotating post (printed)", "1",
     f"post on pan servo at X={DISPLAY_MAST_X:g} to tilt axis Z +{DISPLAY_TILT_OFFSET_Z:g} (VERIFY)",
     "rotating half of the display module on ID8 pan servo: post + cradle for ID7 tilt servo + VESA bracket",
     (0.40, 0.42, 0.46), True, "print", "PETG"),
    ("display_top_rail", "Display top camera rail (printed)", "1",
     f"{DEPTH_CAM_MOUNT_W:g}×{DEPTH_CAM_MOUNT_H:g}×{DEPTH_CAM_MOUNT_DEPTH:g} (VERIFY)",
     "PETG rail across the top of display_housing carrying depth + good RGB cameras; pans/tilts with display",
     (0.45, 0.47, 0.51), True, "print", "PETG"),
    ("depth_camera_display", "RGB-D depth camera (bought)", "1",
     f"body {DEPTH_CAM_BODY_W:g}×{DEPTH_CAM_BODY_H:g}×{DEPTH_CAM_BODY_D:g} mm (VERIFY generic envelope)",
     "vision + obstacle distance: left of top rail on display; USB3 to Pi 5 in pod_base",
     (0.10, 0.50, 0.25), True, "bought", ""),
    ("good_rgb_display", "Good RGB overview camera (bought)", "1",
     f"body {GOOD_RGB_BODY_W:g}×{GOOD_RGB_BODY_H:g}×{GOOD_RGB_BODY_D:g} mm (VERIFY autofocus module)",
     "look-and-* VLM camera: right of top rail on display; autofocus RGB to Pi 5",
     (0.20, 0.35, 0.60), True, "bought", ""),
    ("wrist_camera_mount", "Wrist camera mount (printed)", "1",
     f"{WRIST_CAM_MOUNT_D:g}×{WRIST_CAM_MOUNT_W:g}×{WRIST_CAM_MOUNT_H:g} (VERIFY)",
     "PETG saddle on top of so101_wrist link; carries the wrist RGB camera",
     (0.55, 0.45, 0.30), True, "print", "PETG"),
    ("wrist_camera", "Wrist RGB camera (bought)", "1",
     f"body {WRIST_CAM_BODY_D:g}×{WRIST_CAM_BODY_W:g}×{WRIST_CAM_BODY_H:g} mm (VERIFY generic module)",
     "eye-in-hand RGB for final grasp alignment; USB/CSI to Pi 5, flex loop at wrist",
     (0.62, 0.35, 0.20), True, "bought", ""),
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

# Dock bracket front face, derived from the plate front edge (X = +PLATE_L/2).
DOCK_FACE_INNER_X = PLATE_L / 2.0 + DOCK_FACE_CLEAR
DOCK_FACE_OUTER_X = DOCK_FACE_INNER_X + DOCK_FACE_T
DOCK_PIN_TIP_X = DOCK_FACE_OUTER_X + DOCK_PIN_PROTRUDE

# Pod base + deck-mounted SO-ARM101 + decoupled display mast + cameras.
POD_BASE_BOTTOM_Z = UPPER_TOP_Z             # 132.0 when mounted on rover upper_plate
POD_BASE_TOP_Z = POD_BASE_BOTTOM_Z + POD_BASE_H  # 188.0
SO101_BASE_BOTTOM_Z = UPPER_TOP_Z + DOCK_PLATE_T  # arm dock plate on the upper plate, in front of pod
SO101_BASE_TOP_Z = SO101_BASE_BOTTOM_Z + SO101_BASE_H  # 198.0
SO101_SHOULDER_Z = SO101_BASE_TOP_Z + SO101_SHOULDER_DZ  # 252.2
SO101_SHOULDER_X = SO101_BASE_X + SO101_SHOULDER_DX      # 83.0
ARM_DOCK_LID_SHOULDER_X = ARM_DOCK_LID_X + SO101_SHOULDER_DX  # -80.0 (arm on shared lid dock)
ARM_DOCK_LID_SHOULDER_Z = (POD_BASE_TOP_Z + DOCK_PLATE_T + SO101_BASE_H
                           + SO101_SHOULDER_DZ)  # 308.2

DISPLAY_TILT_AXIS_X = DISPLAY_MAST_X + DISPLAY_TILT_OFFSET_X      # -17.0
DISPLAY_TILT_AXIS_Z = POD_BASE_TOP_Z + DISPLAY_TILT_OFFSET_Z      # 348.0
DISPLAY_HOUSING_BACK_X = DISPLAY_TILT_AXIS_X + VESA_STANDOFF_DX   # 7.0
DISPLAY_HOUSING_FRONT_X = DISPLAY_HOUSING_BACK_X + DISPLAY_HOUSING_DEPTH  # 29.0
DISPLAY_FRONT_X = DISPLAY_HOUSING_FRONT_X                         # 29.0 (glass flush)
DISPLAY_BACK_X = DISPLAY_FRONT_X - DISPLAY_T                      # 22.12
DISPLAY_CENTRE_Z = DISPLAY_TILT_AXIS_Z                            # 348.0
DISPLAY_TOP_Z = DISPLAY_CENTRE_Z + DISPLAY_HOUSING_H / 2.0        # 414.0
DISPLAY_BOTTOM_Z = DISPLAY_CENTRE_Z - DISPLAY_HOUSING_H / 2.0     # 282.0
DEPTH_CAM_CENTRE_Z = DISPLAY_TOP_Z + DEPTH_CAM_MOUNT_H + DEPTH_CAM_BODY_H / 2.0  # 444.5
DEPTH_CAM_BODY_X = (DISPLAY_HOUSING_BACK_X + DISPLAY_HOUSING_DEPTH / 2.0
                    - DEPTH_CAM_BODY_D / 2.0)
DEPTH_CAM_LENS_TIP_X = DEPTH_CAM_BODY_X + DEPTH_CAM_BODY_D + DEPTH_CAM_LENS_D
DEPTH_CAM_TOP_Z = DISPLAY_TOP_Z + DEPTH_CAM_MOUNT_H + DEPTH_CAM_BODY_H            # 463.0
GOOD_RGB_CENTRE_Z = DISPLAY_TOP_Z + DEPTH_CAM_MOUNT_H + GOOD_RGB_BODY_H / 2.0     # 440.0
GOOD_RGB_BODY_X = (DISPLAY_HOUSING_BACK_X + DISPLAY_HOUSING_DEPTH / 2.0
                   - GOOD_RGB_BODY_D / 2.0)
GOOD_RGB_LENS_TIP_X = GOOD_RGB_BODY_X + GOOD_RGB_BODY_D + GOOD_RGB_LENS_D
GOOD_RGB_TOP_Z = DISPLAY_TOP_Z + DEPTH_CAM_MOUNT_H + GOOD_RGB_BODY_H              # 454.0

# Display-sweep corners in pan/tilt space: (dx from mast axis, dy, dz from
# tilt axis). Housing dy=+-86, rail dy=+-85, depth body dy=-83.5/11.5,
# good-RGB body dy=20/84. Used by display_sweep_point() over pan x tilt.
DISPLAY_SWEEP_CORNERS_3D: dict[str, tuple[float, float, float]] = {}
for _dx in (DISPLAY_HOUSING_BACK_X - DISPLAY_MAST_X, DISPLAY_HOUSING_FRONT_X - DISPLAY_MAST_X):
    for _dy in (-DISPLAY_HOUSING_W / 2.0, DISPLAY_HOUSING_W / 2.0):
        for _dz in (-DISPLAY_HOUSING_H / 2.0, DISPLAY_HOUSING_H / 2.0):
            DISPLAY_SWEEP_CORNERS_3D[f"housing_{_dx:g}_{_dy:g}_{_dz:g}"] = (_dx, _dy, _dz)
for _dy in (-DEPTH_CAM_MOUNT_W / 2.0, DEPTH_CAM_MOUNT_W / 2.0):
    DISPLAY_SWEEP_CORNERS_3D[f"rail_top_{_dy:g}"] = (
        DISPLAY_FRONT_X - DISPLAY_MAST_X, _dy,
        DISPLAY_TOP_Z + DEPTH_CAM_MOUNT_H - DISPLAY_TILT_AXIS_Z)
for _dx in (DEPTH_CAM_BODY_X - DISPLAY_MAST_X,
            DEPTH_CAM_BODY_X + DEPTH_CAM_BODY_D - DISPLAY_MAST_X):
    for _dy in (DEPTH_CAM_Y - DEPTH_CAM_BODY_W / 2.0, DEPTH_CAM_Y + DEPTH_CAM_BODY_W / 2.0):
        for _dz in (DEPTH_CAM_TOP_Z - DEPTH_CAM_MOUNT_H - DEPTH_CAM_BODY_H - DISPLAY_TILT_AXIS_Z,
                    DEPTH_CAM_TOP_Z - DISPLAY_TILT_AXIS_Z):
            DISPLAY_SWEEP_CORNERS_3D[f"depthcam_{_dx:g}_{_dy:g}_{_dz:g}"] = (_dx, _dy, _dz)
DISPLAY_SWEEP_CORNERS_3D["depthcam_lens_top"] = (
    DEPTH_CAM_LENS_TIP_X - DISPLAY_MAST_X, DEPTH_CAM_Y,
    DEPTH_CAM_CENTRE_Z - DISPLAY_TILT_AXIS_Z + DEPTH_CAM_LENS_R)
for _dx in (GOOD_RGB_BODY_X - DISPLAY_MAST_X,
            GOOD_RGB_BODY_X + GOOD_RGB_BODY_D - DISPLAY_MAST_X):
    for _dy in (GOOD_RGB_Y - GOOD_RGB_BODY_W / 2.0, GOOD_RGB_Y + GOOD_RGB_BODY_W / 2.0):
        DISPLAY_SWEEP_CORNERS_3D[f"goodrgb_{_dx:g}_{_dy:g}"] = (
            _dx, _dy, GOOD_RGB_TOP_Z - DISPLAY_TILT_AXIS_Z)
DISPLAY_SWEEP_CORNERS_3D["goodrgb_lens_top"] = (
    GOOD_RGB_LENS_TIP_X - DISPLAY_MAST_X, GOOD_RGB_Y,
    GOOD_RGB_CENTRE_Z - DISPLAY_TILT_AXIS_Z + GOOD_RGB_LENS_R)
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
    """Return local (x0, x1, y0, y1, z0, z1) boxes inside pod_base cavity."""
    items = {
        "pod_ups": (*POD_UPS_LOCAL, *POD_UPS_SIZE),
        "pi5_board": (*POD_PI5_LOCAL, *POD_PI5_SIZE),
        "servo_bus_adapter": (*SERVO_ADAPTER_LOCAL, *SERVO_ADAPTER_SIZE),
        "audio_amp": (*AUDIO_AMP_LOCAL, *AUDIO_AMP_SIZE),
        "speaker_driver": (*POD_SPEAKER_LOCAL, SPEAKER_W, SPEAKER_L, SPEAKER_T),
        "mic_inmp441": (*POD_MIC_LOCAL, MIC_MODULE[2], MIC_MODULE[1], MIC_MODULE[0]),
    }
    boxes = {}
    for name, (cx, cy, dx, dy, dz) in items.items():
        z0 = POD_BASE_WALL_T + (14.0 if name == "mic_inmp441" else 0.0)
        boxes[name] = (cx - dx / 2.0, cx + dx / 2.0,
                       cy - dy / 2.0, cy + dy / 2.0,
                       z0, z0 + dz)
    return boxes


# Overall size including wheels, the display/camera, SO-ARM101 upright reach,
# and (frontmost of all) the dock pogo pin tips.
SO101_UPRIGHT_TOP_Z = (SO101_SHOULDER_Z + SO101_UPPER_ARM_LEN
                       + SO101_LOWER_ARM_LEN + SO101_WRIST_LEN)
OUTER_FRONT_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0,
                    DISPLAY_FRONT_X, DEPTH_CAM_LENS_TIP_X, DOCK_PIN_TIP_X)
OUTER_REAR_X = max(PLATE_L / 2.0, WHEELBASE / 2.0 + WHEEL_DIA / 2.0)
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
    cav_x = POD_BASE_L / 2.0 - POD_BASE_WALL_T
    cav_y = POD_BASE_W / 2.0 - POD_BASE_WALL_T
    cav_z0, cav_z1 = POD_BASE_WALL_T, POD_BASE_H - POD_BASE_WALL_T
    pboxes = pod_internal_boxes()
    for name, (x0, x1, y0, y1, z0, z1) in pboxes.items():
        if x0 < -cav_x or x1 > cav_x or y0 < -cav_y or y1 > cav_y or z0 < cav_z0 or z1 > cav_z1:
            out.append(f"  FAIL: pod_base {name} escapes inner cavity")
    pnames = list(pboxes)
    for i in range(len(pnames)):
        for j in range(i + 1, len(pnames)):
            ax0, ax1, ay0, ay1, az0, az1 = pboxes[pnames[i]]
            bx0, bx1, by0, by1, bz0, bz1 = pboxes[pnames[j]]
            if ax0 < bx1 and ax1 > bx0 and ay0 < by1 and ay1 > by0 and az0 < bz1 and az1 > bz0:
                out.append(f"  FAIL: pod_base {pnames[i]} overlaps {pnames[j]}")
    pod_x0 = POD_BASE_CENTRE_X - POD_BASE_L / 2.0
    pod_x1 = POD_BASE_CENTRE_X + POD_BASE_L / 2.0
    pod_y = POD_BASE_W / 2.0
    out.append(
        f"pod_base: {POD_BASE_L:g}×{POD_BASE_W:g}×{POD_BASE_H:g} mm PETG at "
        f"X={pod_x0:g}..{pod_x1:g}, Y=±{pod_y:g}, Z={POD_BASE_BOTTOM_Z:g}..{POD_BASE_TOP_Z:g} "
        f"(Pi 5, UPS 3S direct 5V/3S, 1x speaker, INMP441 mic, Bus Servo Adapter)"
    )
    if any(abs(sx) < POD_BASE_L / 2.0 + 4.0 and abs(sy) < pod_y
           for sx, sy in ((x - POD_BASE_CENTRE_X, y) for x, y in STANDOFF_POS)):
        out.append("  FAIL: pod_base fouls corner deck standoffs")
    # E-stop bezel (~32 mm across) must clear the pod footprint entirely.
    estop_r = 16.0
    if (pod_x0 - estop_r <= ESTOP_POS[0] <= pod_x1 + estop_r
            and abs(ESTOP_POS[1]) <= pod_y + estop_r):
        out.append("  FAIL: pod_base covers the e-stop switch")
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
                # Arm turret/base zone (approx boxes, expanded): turret
                # X 60..120, |Y|<=30, Z<=275; base X 40..150, |Y|<=55, Z<=205.
                if 60.0 <= wx <= 120.0 and abs(wy) <= 30.0 and wz < 275.0:
                    turret_hit = True
                if 40.0 <= wx <= 150.0 and abs(wy) <= 55.0 and wz < 205.0:
                    turret_hit = True
            tilt += 5.0
        pan += 5.0
    # Universal dock pattern must fit both hosts (shared lid dock centre =
    # DISPLAY_MAST_X for display AND arm modules; deck dock at ARM_DOCK_DECK_X).
    if not (pod_x0 <= DISPLAY_MAST_X + DISPLAY_DOCK_PLATE_DX
            and DISPLAY_MAST_X + DISPLAY_DOCK_PLATE_DX + DISPLAY_DOCK_PLATE_L <= pod_x1):
        out.append("  FAIL: display dock plate overhangs the pod lid")
    if not (DISPLAY_DOCK_PLATE_L == ARM_DOCK_PLATE_L
            and DISPLAY_DOCK_PLATE_W == ARM_DOCK_PLATE_W
            and DISPLAY_DOCK_PLATE_DX == ARM_DOCK_PLATE_DX):
        out.append("  FAIL: display/arm module plates differ — dock plates must be identical")
    for dx, dy in DOCK_BOLT_POS + DOCK_DOWEL_POS:
        wx, wy = DISPLAY_MAST_X + dx, dy
        if not (pod_x0 + 2.0 <= wx <= pod_x1 - 2.0 and abs(wy) <= pod_y - 2.0):
            out.append("  FAIL: universal dock pattern outside the pod lid")
    lid_plate_x0 = DISPLAY_MAST_X + ARM_DOCK_PLATE_DX
    lid_plate_x1 = lid_plate_x0 + ARM_DOCK_PLATE_L
    if lid_plate_x0 < pod_x0 or lid_plate_x1 > pod_x1:
        out.append("  FAIL: arm module plate overhangs the pod lid (lid dock)")
    deck_plate_x0 = ARM_DOCK_DECK_X + ARM_DOCK_PLATE_DX
    deck_plate_x1 = deck_plate_x0 + ARM_DOCK_PLATE_L
    if deck_plate_x0 < pod_x1 - 2.0 or deck_plate_x1 > UPPER_L / 2.0 - 2.0:
        out.append("  FAIL: arm deck dock plate fouls pod front or plate edge")
    # Lid-dock parked fold must stay above the pod lid.
    import math as _math

    _a1 = _math.radians(SO101_PARK_LID_A1_DEG)
    _a2 = _math.radians(SO101_PARK_LID_A2_DEG)
    _elb = (ARM_DOCK_LID_SHOULDER_X + SO101_UPPER_ARM_LEN * _math.sin(_a1),
            ARM_DOCK_LID_SHOULDER_Z + SO101_UPPER_ARM_LEN * _math.cos(_a1))
    _wri = (_elb[0] + SO101_LOWER_ARM_LEN * _math.sin(_a2),
            _elb[1] + SO101_LOWER_ARM_LEN * _math.cos(_a2))
    if min(_elb[1], _wri[1]) < POD_BASE_TOP_Z + 10.0 or _wri[0] < pod_x0 - 5.0:
        out.append("  FAIL: arm lid-dock parked fold hits the pod lid/rear edge")
    torque = DISPLAY_TILTING_MASS_G * DISPLAY_TILTING_CG_DX / 10000.0
    out.append(
        f"SO-ARM101 deck-mounted in front of pod: base at X={SO101_BASE_X:g} "
        f"({SO101_BASE_L:g}×{SO101_BASE_W:g}×{SO101_BASE_H:g} on dock plate), pan +/-{SO101_PAN_SOFT_DEG:g}° "
        f"(mech +/-{SO101_PAN_MECH_DEG:g}°), shoulder at (X={SO101_SHOULDER_X:g}, Z={SO101_SHOULDER_Z:g}); "
        f"decoupled display mast at X={DISPLAY_MAST_X:g} on pod lid: ID8 pan +/-{DISPLAY_PAN_SOFT_DEG:g}° "
        f"soft, ID7 tilt at (X={DISPLAY_TILT_AXIS_X:g}, Z={DISPLAY_TILT_AXIS_Z:g}), tilt "
        f"{DISPLAY_TILT_MECH_DOWN_DEG:g}..+{DISPLAY_TILT_MECH_UP_DEG:g}° mech"
    )
    out.append(
        f"VESA {VESA_PITCH:g}×{VESA_PITCH:g} display + top depth/RGB cameras: "
        f"housing {DISPLAY_HOUSING_W:g}×{DISPLAY_HOUSING_H:g}×{DISPLAY_HOUSING_DEPTH:g} "
        f"at X={DISPLAY_HOUSING_BACK_X:g}..{DISPLAY_HOUSING_FRONT_X:g}, "
        f"Z={DISPLAY_BOTTOM_Z:g}..{DISPLAY_TOP_Z:g}, depth top Z={DEPTH_CAM_TOP_Z:g}, "
        f"good-RGB top Z={GOOD_RGB_TOP_Z:g} (swept top Z={swept_top:.1f}); "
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
        f"({DISPLAY_TILTING_MASS_G:g} g at {DISPLAY_TILTING_CG_DX:g} mm, VERIFY) vs "
        f"12V STS3215 C018 stall {STS3215_STALL_KGCM_12V:g} kg·cm (VERIFY)"
    )
    if torque > STS3215_STALL_KGCM_12V / 4.0:
        out.append("  FAIL: display tilt load exceeds a quarter of STS3215 stall")
    out.append(
        f"overall {OUTER_L:.0f} × {OUTER_W:.0f} × {OUTER_H:.0f} mm, "
        f"mecanum k = {K_MECANUM:.0f} mm"
    )
    return out


if __name__ == "__main__":
    print("\n".join(check()))
