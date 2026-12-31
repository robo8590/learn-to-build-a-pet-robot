"""All dimensions of the arm and of our printed parts for it. ON HOLD: the user has
not chosen the arm and its servos.
"""

from __future__ import annotations

from arm.interface import *
from common.registry import by_id
from common.sizes import *


# SO-ARM101 follower. Everything here is measured in the official files
# (TheRobotStudio/SO-ARM100, commit 141aea7), which are also the files we print, so sizes
# and holes are settled. Only the built arm shows weight, cable room and how far each
# joint really turns (docs/arm/parts.md, 6). arm/so101.py draws it.
SO101_COMMIT = "141aea7bcac2744d92998e30268c413202a56f96"     # of github.com/TheRobotStudio/SO-ARM100: arm/package.py takes the print files from it
SO101_FILE_PAN_X = 38.8353                 # pan axis in the frame of the official simulation files
SO101_FILE_BOTTOM_Z = -2.4                 # and the underside of the base
SO101_MASS_G = 667.0                       # official simulation file, with a wrist camera and its mount
SO101_PAN_MECH_DEG = 110.0                 # +/- shoulder_pan limit
SO101_PAN_SOFT_DEG = 90.0                  # +/- commanded limit (cable slack)
SO101_SHOULDER_DZ = 47.0                   # shoulder_lift axis above the top of the base (119 above its underside)
SO101_SHOULDER_DX = 30.4                   # and ahead of the pan axis
SO101_UPPER_ARM_LEN = 112.6                # shoulder_lift to elbow_flex, along the arm (it also sits 28 to one side)
SO101_LOWER_ARM_LEN = 134.9                # elbow_flex to wrist_flex
SO101_WRIST_LEN = 61.1                     # wrist_flex to wrist_roll
SO101_GRIPPER_LEN = 98.0                   # wrist_roll to the tip of the fixed jaw

# Parked: folded up beside the display. Official joint angles.
SO101_PARK = {"shoulder_pan": -87.0, "shoulder_lift": 16.0, "elbow_flex": 82.0, "wrist_flex": 86.0, "wrist_roll": 90.0, "gripper": -10.0}
SO101_PARK_ROOM = (60.0, 48.0, 40.0)       # kept free of the parked arm in front of the charge jack and the switch: out, along the wall, high
SO101_STRETCH = {"shoulder_lift": 75.0, "elbow_flex": -70.0, "wrist_flex": -10.0}   # furthest reach, 440 from the pan axis
ARM_BRAKE_G = 0.35                         # the parked servos are checked against this braking, any direction

# arm_nut_frame: under the upper plate, holds the four nuts of the arm. They press
# on the aluminium; the plastic only keeps them from turning and falling.
ARM_FRAME_X = (62.0, 148.0)                # clear of the cable pass and of the plate's edge
ARM_FRAME_RAIL_W = 15.0
ARM_FRAME_T = 5.0
ARM_FRAME_RIB = (94.0, 106.0)              # cross rib, x
ARM_FRAME_BOSS = (9.0, 8.0)                # round the M3 inserts: diameter, depth below the plate

# Wrist camera: a 32 x 32 USB board. On the arm it uses the official hex-nut mount
# ("SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module"), printed from its own file.
WRIST_CAM_BOARD = (32.0, 32.0, 1.6)        # VERIFY: across, high, thick

# --------------------------------------------------------------------------
# Printed parts for the arm (arm/parts.py). From the pan axis and the underside
# of the base, from the official files: settled. Sizes of bought parts are marked VERIFY.
# --------------------------------------------------------------------------
SO101_WING_TOP = 17.5                      # the flat lattice left and right of the base; channels 2.4 deep run under it
SO101_TURN_R = 53.0                        # the turning yoke needs this radius above the wings
FUSE_BODY = (25.0, 15.0, 33.0)             # VERIFY: Littelfuse FHAC: along the wire, thick, high with its cap
ARM_BOX = (-57.0, 21.0, -125.0, -57.0)     # x0, x1, y0, y1: servo adapter and the arm's 5 A fuse, beside the base's right wing
ARM_BOX_WALL = 2.5
ARM_BOX_FLOOR_Z = 1.5                      # room for the ties under it; two felt pads of this thickness at its outer corners
ARM_BOX_TOP = 25.5                         # of the walls; its cover lies on them
ARM_BOX_COVER_T = 2.0
ARM_BOX_LEADS = 4.0                        # way for the servo leads, between the wall and the adapter
ARM_BOX_REAR = 25.0                        # free behind the adapter: wires of the screw terminal bend here
ARM_ADAPTER_Z = 8.0                        # underside of the board; 2 of parts hang below it
ARM_ADAPTER_SOCKETS = ((5.2, 14.6), (16.8, 24.8), (26.0, 38.0))     # jack, screw terminal, room for the USB-C plug (its middle 32.1), from the
                                           # board's end at the base. Waveshare's STEP file, VERIFY on the real one
ARM_ADAPTER_PARTS = [(5.2, 14.6, -0.5, 13.5, 11.0), (16.8, 24.8, -0.6, 6.2, 8.4), (27.3, 36.9, -0.8, 6.7, 3.2), (0.0, 42.0, 27.8, 33.0, 9.0),
                     (15.0, 42.0, 7.0, 27.5, 1.6)]           # same file: along the board, in from its power edge, height above it
ARM_BOX_POSTS = ((-50.0, -64.0), (14.0, -118.0))   # M3 inserts for the cover
ARM_BOX_POST_D = 8.5
ARM_BOX_FLAP = 8.5                         # the cover closes the openings for the leads down to this far below the walls' top
ARM_BOX_AIR = (2.5, 7.0)                   # slots in the cover: width, spacing
ARM_JOINT = LEVER_2                        # joins the 12 V lead and the fuse holder's lead
ARM_JOINT_XY = (-22.0, -98.2)              # its wire side (it faces the rear), middle. Above the adapter's low parts
ARM_JOINT_TAPE = 1.0                       # foam tape between it and the cover, levers down
ARM_JOINT_WALL = (1.6, 5.0)                # rim on the cover round it: thickness, height
ARM_FUSE_X = -15.0                         # middle; its cap comes through the cover, so the fuse is reached from above
ARM_TONGUE = (-55.0, -28.0, -37.5)         # x0, x1, and how far it reaches over the wing
ARM_TONGUE_T = 3.0
ARM_TONGUE_R = 51.0                        # it stays outside this, away from the turning yoke
ARM_WING_EDGE = ((-55.0, -43.4), (-45.0, -43.4), (-28.0, -52.85))      # the box fits round this edge, 0.4 away: it cannot turn or slide
ARM_TONGUE_TIE = (-35.5, -42.0, 8.2, -34.0)    # one cable tie, 2.5 wide: x, y of the lattice hole, how far out it comes up again, its
                                           # direction. The underside is open only here
ARM_SCREW_ROOM = 18.6                      # free round the base's rear right screw, for a table clamp too
ARM_TIE_SLOT = (4.0, 2.0)                  # for cable ties 3.5 wide
ARM_LEAD_TIES = [(-49.0, -114.7, 5.0, "y"), (-47.0, -98.0, 8.2, "y"), (-40.5, -67.0, 5.5, "x")]      # 12 V lead, USB plug, servo leads: middle, half distance, direction

# The shoulder's stop. The arm's own range ends at -100; the stop holds it at about
# STOP_AT_DEG, so that it cannot reach a hand at the stop button. The software limit stays ahead of it.
SHOULDER_SOFT_MIN_DEG = -65.0              # the servo's own limit, ahead of the stop
STOP_AT_DEG = -70.0                        # agreed by the user: first contact, with the rubber
STOP_X = (-11.0, 14.8)                     # the motor holder's rear wall is at 15.0
STOP_HALF_W = 26.0
STOP_Z0 = 74.8                             # it stands on the yoke, which turns with it
STOP_PAD = 4.0                             # soft rubber glued on top. Without it the arm stops some degrees later
STOP_PAD_RISE = 4.26                       # the same, measured straight up on the slope
STOP_TOP = (111.8 - STOP_PAD_RISE, 121.3 - STOP_PAD_RISE)              # front, rear: parallel to the arm at STOP_AT_DEG, so it lands on the whole face
STOP_GAP = (12.0, 98.0)                    # half width and floor of the opening in the middle
STOP_CLIP_ROOM = (7.0, 15.0, 85.0, 103.0)  # x, y, z0, z1: the holder's cable clip and its cable
STOP_HOLDER_TOP = 102.8
STOP_TIE = (9.0, 1.8)                      # groove for two cable ties, side by side, round stop and motor holder
STOP_TIE_Z = 80.6

# The rover's 12 V plug for the arm, in a clip on the upper plate (hole of the grid).
ARM_SOCKET_DY = -5.5                       # middle of the clip from its screw: clear of the adapter box
ARM_SOCKET = (20.0, 12.4, 8.4, 2.5)        # VERIFY: XT30 with its sleeve: length held, width, height; wall
ARM_SOCKET_Z = 9.0
_ARM_CHOICE = "ON HOLD: the user has not chosen the arm and its servos"
_ARM_BOX_WAITS = (_ARM_CHOICE, "in hand: the arm's servo adapter (holes, sockets), its fuse holder, the WAGO 221-412 and the printed base",)
ARM_NOT_YET = ("arm_adapter_box", "arm_box_cover", "arm_socket")     # arm/package.py puts them in a folder of their own
ARM_PRINT = {                              # written only when asked: make.py arm export
    "arm_nut_frame": ("plate side down, so the screw bosses and pocket floors are on top", ("X", 180), "none; each pocket floor bridges 7", (_ARM_CHOICE, WAITS_FITS)),
    "arm_adapter_box": ("floor down", None, "under the tongue only", _ARM_BOX_WAITS),
    "arm_box_cover": ("top face down", ("X", 180), "none", _ARM_BOX_WAITS),
    "arm_socket": ("underside down", None, "none", (_ARM_CHOICE, "in hand: the XT30 plug of the arm with its sleeve")),
    "shoulder_stop": ("rear face down", ("Y", -90), "none", (_ARM_CHOICE,)),
}
ARM_PRINT_SETTINGS = {"arm_nut_frame": (0.2, 5, 6, 60), "arm_adapter_box": (0.2, 4, 5, 40), "arm_box_cover": (0.2, 4, 5, 40), "arm_socket": (0.2, 4, 5, 40), "shoulder_stop": (0.2, 6, 6, 60)}
ARM_SCREWS = [("M4x25", "socket", 4, "the arm's base to the nuts in arm_nut_frame, through the upper plate; its heads sit in the base"),
              ("M3x8", "flat", 2, "arm_nut_frame to the upper plate, from above, before the arm; countersink the plate by hand"),
              ("M2x6", "self-tapping (VERIFY)", 4, "the arm's servo adapter to arm_adapter_box"),
              ("M3x6", "flat", 2, "arm_box_cover to arm_adapter_box"),
              ("M3x8", "button, from below, before the plates go together", 1, "arm_socket to the upper plate")]
ARM_INSERTS_M3 = 5                         # arm_nut_frame 2, cover of the adapter box 2, arm_socket 1
ARM_HARDWARE = [
    ("M4 nut, steel", 4, "in arm_nut_frame"),
    ("cable tie, 2.5 wide", 1, "holds arm_adapter_box on the base's wing"),
    ("cable tie, 3.5 wide", 7, "3 for the leads in arm_adapter_box, 2 for shoulder_stop, 2 for the plug in arm_socket"),
    (f"felt pad, about 12 x 12, {ARM_BOX_FLOOR_Z:g} thick", 2, "under the outer corners of arm_adapter_box"),
    ("lever connector, 2-way, WAGO 221-412", 1, "under arm_box_cover, on foam tape 1 thick: 12 V lead to the fuse holder"),
    (f"soft rubber sheet, {STOP_PAD:g} thick, about 28 x 52", 1, "glued on shoulder_stop"),
    ("screw clamp, jaw 30 or more", 2, "table only: on the rear corners of the arm's base, outside the turning shoulder"),
]
SO101_BASE_X = ARM_PAN_X + (SO101_BASE_FRONT - SO101_BASE_REAR) / 2.0     # middle of its base
SO101_BASE_BOTTOM_Z = ARM_SEAT_Z           # straight on the plate
SO101_BASE_TOP_Z = SO101_BASE_BOTTOM_Z + SO101_BASE_H  # 204.0
SO101_SHOULDER_Z = SO101_BASE_TOP_Z + SO101_SHOULDER_DZ  # 251.0
SO101_SHOULDER_X = ARM_PAN_X + SO101_SHOULDER_DX         # 152.4, arm turned straight ahead

PARTS = [                                  # id, name, quantity, sizes, purpose, colour, verify, process, material: see common/registry.py
    ("so101_base", "SO-ARM101 base (official file)", "1",
     f"{SO101_BASE_L:g}×{SO101_BASE_W:g}×{SO101_BASE_H:g}",
     "Base_SO101 and Base_motor_holder_SO101; 4x M4 to the upper plate; holds the pan servo",
     (0.25, 0.27, 0.30), False, "official", "PETG"),
    ("so101_rotation_pitch", "SO-ARM101 Rotation_Pitch (official file)", "1",
     "official file",
     "Rotation_Pitch_SO101 and Motor_holder_SO101_Base; carries the shoulder servo",
     (0.85, 0.45, 0.15), False, "official", "PETG"),
    ("so101_upper_arm", "SO-ARM101 upper arm (official file)", "1",
     f"link {SO101_UPPER_ARM_LEN:g} mm",
     "Upper_arm_SO101, driven by the shoulder servo",
     (0.88, 0.52, 0.20), False, "official", "PETG"),
    ("so101_lower_arm", "SO-ARM101 lower arm (official file)", "1",
     f"link {SO101_LOWER_ARM_LEN:g} mm",
     "Under_arm_SO101 and Motor_holder_SO101_Wrist, driven by the elbow servo",
     (0.90, 0.58, 0.25), False, "official", "PETG"),
    ("so101_wrist", "SO-ARM101 wrist (official file)", "1",
     f"link {SO101_WRIST_LEN:g} mm",
     "Wrist_Roll_Pitch_SO101, driven by the wrist servos",
     (0.92, 0.65, 0.30), False, "official", "PETG"),
    ("so101_gripper", "SO-ARM101 gripper (official file)", "1",
     f"jaw {SO101_GRIPPER_LEN:g} mm",
     "Wrist_Roll_Follower_SO101 and Moving_Jaw_SO101",
     (0.94, 0.72, 0.35), False, "official", "PETG"),
    ("arm_adapter_box", "Arm adapter box (printed)", "1", f"{ARM_BOX[1] - ARM_BOX[0]:g}×{ARM_TONGUE[2] - ARM_BOX[2]:g}×{ARM_BOX_TOP - ARM_BOX_FLOOR_Z:g} (VERIFY)",
     "stays on the arm's base, on the rover and on a table: servo adapter and one fuse; one cable tie", (0.45, 0.50, 0.42), True, "print", "PETG"),
    ("arm_box_cover", "Cover of the arm adapter box (printed)", "1", f"{ARM_BOX[1] - ARM_BOX[0]:g}×{ARM_BOX[3] - ARM_BOX[2]:g}×{ARM_BOX_COVER_T:g} (VERIFY)",
     "nothing live can be touched under it; the fuse's cap comes through", (0.55, 0.60, 0.52), True, "print", "PETG"),
    ("arm_servo_adapter", "Bus Servo Adapter (A) of the arm", "1", f"{SERVO_ADAPTER_SIZE[1]:g}×{SERVO_ADAPTER_SIZE[0]:g}×{SERVO_ADAPTER_SIZE[2]:g} (VERIFY)",
     "arm servos to USB; not bought yet", (0.20, 0.45, 0.35), True, "bought", ""),
    ("arm_fuse_holder", "Fuse holder in the wire, arm", "1", "25×15×33 (VERIFY)", "5 A, for all six servos", (0.25, 0.40, 0.35), True, "bought", ""),
    ("arm_lever_connector", "2-way lever connector, arm", "1", f"{ARM_JOINT[0]:g}×{ARM_JOINT[1]:g}×{ARM_JOINT[2]:g} (VERIFY)", "WAGO 221-412, under the cover: 12 V lead to the fuse holder", (0.85, 0.50, 0.15), True, "bought", ""),
    ("arm_socket", "Arm's 12 V socket holder (printed)", "1", f"{ARM_SOCKET[0]:g}×{ARM_SOCKET[1] + 2 * ARM_SOCKET[3]:g}×{ARM_SOCKET_Z + ARM_SOCKET[2]:g} (VERIFY plug)",
     "on the upper plate; holds the rover's 12 V plug for the arm with two cable ties; 1x M3 from below", (0.55, 0.50, 0.45), True, "print", "PETG"),
    ("shoulder_stop", "Shoulder stop (printed)", "1", f"{STOP_X[1] - STOP_X[0]:g}×{2 * STOP_HALF_W:g}×{STOP_TOP[1] - STOP_Z0:g} (VERIFY on the arm)",
     f"holds the upper arm at about {STOP_AT_DEG:g}° when it falls back, away from the stop button; two cable ties", (0.80, 0.45, 0.25), True, "print", "PETG"),
    ("shoulder_stop_rubber", "Rubber on the shoulder stop", "1", f"{STOP_PAD:g} thick", "glued on, softens the blow", (0.15, 0.15, 0.15), True, "bought", ""),
    ("arm_nut_frame", "Arm nut frame (printed)", "1",
     f"{ARM_FRAME_X[1] - ARM_FRAME_X[0]:g}×{2 * ARM_FRAME_SCREWS[1][1] + ARM_FRAME_BOSS[0]:g}×{ARM_FRAME_BOSS[1]:g}",
     "under the upper plate, 2x M3 countersunk from above; keeps the arm's four M4 nuts from turning", (0.50, 0.45, 0.35), True, "print", "PETG"),
    ("arm_servo", "STS3215 servo of the arm", "6",
     f"{STS3215_BODY[0]:g}×{STS3215_BODY[1]:g}×{STS3215_BODY[2]:g} (VERIFY)",
     "the arm's joints (ID1 to ID6); which servo, and which arm, is open",
     (0.15, 0.35, 0.75), True, "bought", ""),
    ("wrist_camera_mount", "Wrist camera mount (official file)", "1",
     "official file", "official hex-nut mount for a 32×32 USB camera, printed unchanged; 2x M3 to the gripper",
     (0.55, 0.45, 0.30), False, "official", "PETG"),
    ("wrist_camera", "Wrist RGB camera", "1",
     f"board {WRIST_CAM_BOARD[0]:g}×{WRIST_CAM_BOARD[1]:g} (VERIFY)",
     "eye-in-hand RGB for the last part of a grasp; USB, flex loop at the wrist; not bought yet",
     (0.62, 0.35, 0.20), True, "bought", ""),
]
PART_BY_ID = by_id(PARTS, on_hold=True)
ARM_PARTS = tuple(PART_BY_ID)


def check() -> list[str]:
    """The findings for the arm alone. Where it stands on the rover is checked in robot/params.py."""
    out = [f"SO-ARM101: base {SO101_BASE_L:g}×{SO101_BASE_W:g}×{SO101_BASE_H:g}, pan +/-{SO101_PAN_SOFT_DEG:g}° (mech +/-{SO101_PAN_MECH_DEG:g}°)"]
    for size, hole, (lo, hi) in INSERT_HOLES:
        if not lo <= hole <= hi:
            out.append(f"  FAIL: the hole for a {size} heat-set insert is {hole:g}, usual are {lo:g} to {hi:g}")
    return out
