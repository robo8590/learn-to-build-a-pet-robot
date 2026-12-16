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

MAST_HOLE_PITCH = 44.0          # 4-hole square for the lidar / camera masts
LIDAR_MAST_POS = (-110.0, 0.0)
CAMERA_MAST_POS = (120.0, 0.0)
LIDAR_Z = 200.0                 # scan plane above the floor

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
PI5_HOLE_DX = 58.0          # standard Pi 5 pattern
PI5_HOLE_DY = 49.0
PI5_HOLE_D = 2.8            # M2.5 clearance (in the printed riser, not the plate)
PI5_POS = (30.0, 0.0)       # centre of the Pi on the upper deck
PI5_RISER_H = 12.0          # Pi underside above the upper deck: room for the
                            # PCIe-to-M.2 adapter + 2280 NVMe under the board
PI5_RISER_L = 96.0          # printed riser plate, X (stops 6 mm short of the
PI5_RISER_W = 64.0          # Ø24 cable pass); Pi PCB 85 × 56 sits on top
PI5_RISER_DX = 84.0         # riser feet pattern rel. to PI5_POS (plate holes),
PI5_RISER_DY = 52.0         # must stay inside the 96 × 64 riser plate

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
LAYOUT_BUCK_CENTRES = [(0.0, -70.0), (0.0, 70.0)]  # 5.1 V, then 6 V servo rail
LAYOUT_BUCK_SIZE = (38.0, 24.0)
LAYOUT_SPEAKER_POS = (90.0, 60.0)   # upper deck front-left, printed baffle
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
    ("pi5_riser", "Pi riser (printed)", "1", f"{PI5_RISER_L:g}×{PI5_RISER_W:g}×{PI5_RISER_H:g}",
     "holds Pi 12 mm up; NVMe underneath", (0.45, 0.75, 0.45), True, "print", "PETG"),
    ("nvme_ssd", "NVMe SSD 2280", "1", "80×22, on PCIe adapter under Pi",
     "boot + ROS 2 workspace (Lexar 250 GB)", (0.25, 0.55, 0.35), True, "bought", ""),
    ("ups_module", "UPS Module 3S + cells", "1", "93×60×28, 3×18650",
     "charge/balance/gauge; hangs under deck", (0.82, 0.34, 0.14), False, "bought", ""),
    ("esp32_carrier", "ESP32-S3 carrier", "1", f"{LAYOUT_ESP32_SIZE[0]:g}×{LAYOUT_ESP32_SIZE[1]:g}",
     "motor loop, encoders, IMU, watchdog; board bought", (0.20, 0.55, 0.30), False,
     "print", "PETG"),
    ("imu", "MPU6050 IMU", "1", "20×14 module on carrier",
     "yaw rate for odometry fusion", (0.10, 0.40, 0.65), False, "bought", ""),
    ("bts7960", "BTS7960 driver + tray", "4", f"tray {LAYOUT_BTS_SIZE[0]:g}×{LAYOUT_BTS_SIZE[1]:g}, ~35 tall (VERIFY)",
     "H-bridge per motor, heatsink up; board bought", (0.30, 0.30, 0.55), True,
     "print", "PETG"),
    ("buck_5v1", "XL4015 5.1 V buck", "1", f"{LAYOUT_BUCK_SIZE[0]:g}×{LAYOUT_BUCK_SIZE[1]:g}",
     "Pi 5 supply via 40-pin (+hold-up cap)", (0.55, 0.35, 0.20), True, "bought", ""),
    ("buck_6v", "XL4015 6 V buck", "1", f"{LAYOUT_BUCK_SIZE[0]:g}×{LAYOUT_BUCK_SIZE[1]:g}",
     "servos / future arm rail, fused 5 A", (0.65, 0.42, 0.25), True, "bought", ""),
    ("speaker_baffle", "Speaker baffle (printed)", "1", f"Ø{LAYOUT_SPEAKER_D:g} disc",
     "3 W 8 ohm speaker, upper front-left", (0.50, 0.50, 0.55), True, "print", "PETG"),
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

# Overall size including wheels.
OUTER_L = max(PLATE_L, WHEELBASE + WHEEL_DIA)
OUTER_W = TRACK + WHEEL_WIDTH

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
    riser_margin_x = PI5_RISER_L / 2.0 - PI5_RISER_DX / 2.0 - GRID_HOLE_D / 2.0
    riser_margin_y = PI5_RISER_W / 2.0 - PI5_RISER_DY / 2.0 - GRID_HOLE_D / 2.0
    out.append(
        f"Pi riser {PI5_RISER_L:g}×{PI5_RISER_W:g} feet at {PI5_RISER_DX:g}×{PI5_RISER_DY:g}: "
        f"{riser_margin_x:.1f}/{riser_margin_y:.1f} mm hole edge to riser edge"
    )
    if min(riser_margin_x, riser_margin_y) < 2.0:
        out.append("  FAIL: Pi riser feet fall outside the printed riser plate")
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
    out.append(
        f"overall {OUTER_L:.0f} × {OUTER_W:.0f} × {LIDAR_Z + 20:.0f} mm, "
        f"mecanum k = {K_MECANUM:.0f} mm"
    )
    return out


if __name__ == "__main__":
    print("\n".join(check()))
