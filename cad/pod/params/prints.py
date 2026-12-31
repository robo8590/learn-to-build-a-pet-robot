"""What to print, how, and what each part still waits for; screws, inserts and other small parts to buy."""

from __future__ import annotations

from common.sizes import WAITS_FITS
from pod.params.head import HEAD_CORD, HEAD_GAP, HEAD_TAPE, MIC_FOAM, MIC_PAD
from pod.params.inside import POD_PI5_STANDOFF, POD_UPS_STANDOFF


# Screws for the pan/tilt joint: (thread x length, head, quantity, where).
# Lengths follow from the thicknesses above; the check tests the grip.
POD_SCREWS = [
    ("M3x12", "socket", 4, "pan_tower to the lid inserts"),
    ("M3x10", "socket + washer + shims", 4, "pan_tray lugs to the pan_tower inserts, from below"),
    ("M3x10", "flat", 3, "pan_coupler to the pan_hub inserts, from below"),
    ("M3x6", "socket", 4, "pan_coupler to the pan servo horn, from above through pan_hub"),
    ("M3x10", "socket", 4, "display_mast to the pan_hub inserts"),
    ("M3x6", "socket", 8, "vesa_bracket to the two tilt servo horns"),
    ("M3x6", "centre screw (VERIFY head)", 2, "driven horn of each servo to its shaft; tilt: after the yoke is on"),
    ("M2x6", "self-tapping (VERIFY)", 4, "pan_tray to the pan servo case, from below"),
    ("M2x6", "self-tapping (VERIFY)", 4, "display_mast cradle to the tilt servo case"),
    ("M4x10", "socket", 4, "vesa_bracket to display_housing_back"),
    ("M2.5x5", "pan", 4, "display board to display_housing, through its ears, on 0.3 washers"),
    ("M3x10", "flat", 6, "display_housing_back to display_housing"),
    ("M3x8", "socket", 2, "display_cable_cover to display_housing, from behind"),
    ("M3x10", "flat", 5, "lid to the shell posts, from above"),
    ("M4x16", "knurled thumb screw, head at most 16 across and 10 high, with a spring washer", 4, "rover upper plate to the nuts in the four corner posts, from below, by hand; no tool"),
    ("M3x6", "socket", 4, "speaker to the front wall, from inside, before the boards"),
    ("M2.5x8", "pan", 4, "pod_middle_plate and the cable tray's arms to the four UPS standoffs"),
    ("M2.5x6", "pan", 1, "pod_middle_plate to its post on the shell's floor"),
    ("M3x6", "socket", 4, "voice board to pod_middle_plate"),
    ("M2.5x6", "pan", 4, "pod_inner_cover to the shell"),
    ("M3x8", "flat", 2, "pod_lid_collar to the lid, after the cables"),
    ("M2.5x6", "flat", 3, "mic_head_floor to mic_head_top, from below, with the round microphone board between them"),
    ("M3x8", "socket", 1, "pod_charge_cap to the pod's rear wall"),
    ("M3x8", "flat", 2, "pod_hub_holder to the front wall, from inside, after the speaker and the Pi"),
    ("M2.5x6", "flat", 4, "shell floor to the Pi's standoffs, from below"),
    ("M3x10", "socket", 4, "wifi_mast_bracket to the shell's right rear corner post, from outside"),
    ("M3x16", "socket", 2, "wifi_mast_post to the steel nuts in wifi_mast_bracket; take these two out to remove the mast"),
    ("M3x10", "socket", 4, "display_top_rail to display_housing, from above"),
    ("M3x8", "flat", 4, "display_camera_adapter to display_top_rail, before the camera goes on"),
    ("M3x8", "socket (VERIFY: depth of the thread)", 2, "display_camera_adapter to the camera, from behind"),
    ("M2x6", "self-tapping (VERIFY)", 4, "servo adapter to the shell bosses"),
]
POD_INSERTS_M3 = 55                        # lid 4 + 2 for the microphone head's guide screws + 2 for the collar, pod_middle_plate 4, hub 2 and charging cap 1 in the shell, pan_tower 4,
                                           # pan_hub 3 + 4, shell posts 5, speaker 4, Wi-Fi bracket 4 in the shell, display_housing: back 6, camera rail 4,
                                           # cable cover 2; display_top_rail 4, for the camera adapter
POD_INSERTS_M25 = 16                       # shell: UPS 4, middle plate's post 1, inner cover 4; mic_head_top 3; display_housing: ears 4
POD_INSERTS_M4 = 4                         # display_housing_back 4
POD_HARDWARE = [                           # other bought parts for the pod: (what, quantity, where)
    ("M4 nut", 4, "in the four corner posts of the shell before the boards go in, each fixed with a drop of glue"),
    (f"M2.5 standoff, male-female, {POD_PI5_STANDOFF:g} body + 6 thread", 4,
     "replace the screws under the Pi, one at a time; the thread goes through the Pi into the brass spacers"),
    (f"M2.5 standoff, male-female, {POD_UPS_STANDOFF:g} body + 6 thread", 4, "through the UPS board into the shell; the cable tray's arms and pod_middle_plate lie on top"),
    ("M3x12 set screw, steel", 2, "stand in the lid with a drop of glue, 5 above it: they guide the microphone head and do not touch it"),
    (f"self-adhesive hook-and-loop tape, black, soft, both sides together about {HEAD_GAP:g} thick (VERIFY)", 1, f"a square of {HEAD_TAPE[1] - HEAD_TAPE[0]:g} under the microphone head: it holds the head, which comes off by hand"),
    ("thin cord, 1 thick", 1, f"lid to microphone head, {HEAD_CORD[3]:g} free between two knots: if the head is knocked off, the cord holds it, not the ribbon"),
    ("soft rubber pad, 12 across, 2.5 thick", 1, "under the microphone head, over the lid's corner screw"),
    (f"soft foam ring, {MIC_PAD[0]:g} / {MIC_PAD[1]:g}", 3, "under the round microphone board, on the pillars of mic_head_floor"),
    (f"closed-cell foam ring, {MIC_FOAM[0]:g} / {MIC_FOAM[1]:g}, {MIC_FOAM[2]:g} thick", 4, "between the round microphone board and mic_head_top, round each sound hole"),
    ("acoustic mesh, 8 across, 0.5 thick", 4, "in the seats inside mic_head_top"),
    ("black cloth tape, 10 wide", 1, "a flat tab to lift pod_cover_door with; the door is closed, so nothing under it shows"),
    ("stick-on clip for a cable of 6, black", 3, "hold the pod's charging lead under the rover's upper plate"),
    ("closed-cell foam, 2 to 5 thick", 1, "round the ribbon's slot between lid and head; strips under the lid that keep the inner cover quiet and its door shut"),
    ("angled adapter for the charging jack, 5.5/2.1 (VERIFY: Delock 80794)", 1, "stays in the pod's charging jack, under pod_charge_cap"),
    ("charging lead, DC 5.5/2.1, 0.5 m, black (VERIFY: Delock 83290)", 1, "on the rover, from the front socket to that adapter; docs/pod/details/power.md"),
    ("hook-and-loop strap, 10 wide", 2, "USB hub to pod_hub_holder"),
    ("M3 nut, steel", 2, "slid into wifi_mast_bracket from the side, each fixed with a drop of glue"),
    ("USB 2.0 extension, 0.5 m", 1, "the pod's USB hub to the Wi-Fi mast, laid into the slot of the right wall; its socket end stands in wifi_mast_post"),
    ("foam wedge", 1, "keeps the extension's socket end still inside wifi_mast_post"),
    ("hook-and-loop strap, 12 to 15 wide", 2, "Wi-Fi adapter to wifi_mast_post"),
    ("M2.5 washer, 0.3 thick", 8, "under the display's ears; add or remove to bring the glass level with the bezel"),
    ("cable tie, 3.5 wide at most, black", 4, "1 across the four cables on pod_middle_plate, 1 round the sleeve at display_housing_back, 1 round the sleeve's end inside display_cable_cover (it takes the pull), 1 spare"),
    ("closed-cell foam tape, 1 thick", 1, "between the Wi-Fi adapter and wifi_mast_post"),
]
# How each finished part is printed and what still blocks it. `make.py pod export`
# writes one STL and one STEP per entry. `turn` = (axis, degrees) puts the part
# on the bed. A part is ready to order only when `waits_for` is empty; the
# numbers are items in docs/pod/details/measurements.md.
_SERVO = "1 servo: compare the printed servo sizes with the real one"
_CABLES = "4 cables: bundle thickness, and a mock-up with the real cables"
_LOAD = "5 display weight, and 3 camera weight"
_BOARDS = "6 brass spacer length, and 7 parts under the UPS board"
_WIFI = "14 Wi-Fi adapter size"
_POWER = "7 charge jack and switch: test fit, nuts; angled charging adapter"
_AUDIO = "8 speaker hole spacing"
_SPEAKER = "the speaker is being chosen again: size, holes, place and sound openings can change"
_VOICE = "16 voice board, round microphone board and USB hub: bought and measured"
_LCD = "12 display: glass size, ear holes, socket positions"
_CAMERA = "3 camera: compare it with the drawing"
POD_PRINT = {
    # id: (face on the bed, turn, supports, waits_for)
    "pod_base_shell": ("floor down", None, "none", (_SPEAKER, _BOARDS, _AUDIO, _VOICE, _POWER, _CABLES, WAITS_FITS)),
    "pod_base_lid": ("top face down", ("X", 180), "none", (_SPEAKER, _BOARDS, _VOICE, _CABLES, WAITS_FITS)),
    "pod_middle_plate": ("flat underside down", None, "none", (_VOICE, _BOARDS, _CABLES, WAITS_FITS)),
    "pod_inner_cover": ("underside down", None, "none", (_VOICE, WAITS_FITS)),
    "pod_cover_door": ("top face down", ("X", 180), "none", (WAITS_FITS,)),
    "pod_lid_collar": ("plate down", None, "none", (_CABLES, WAITS_FITS)),
    "pod_charge_cap": ("rear face down", ("Y", -90), "none", (_POWER, WAITS_FITS)),
    "mic_head_top": ("top face down: this is the visible face", ("X", 180), "none", (_VOICE, WAITS_FITS)),
    "mic_head_floor": ("underside down", None, "none", (_VOICE, WAITS_FITS)),
    "pod_hub_holder": ("back plate down", ("Y", 90), "none", (_VOICE, WAITS_FITS)),
    "pod_cable_tray": ("top edge down", ("X", 180), "none; its floor bridges 13", (_BOARDS, _CABLES)),
    "wifi_mast_bracket": ("lower end down", None, "none", (_WIFI, WAITS_FITS)),
    "wifi_mast_post": ("on its long side, as exported", ("mast", 90), "a small one under the far half of the ledge; the cable's room bridges 12", (_WIFI, WAITS_FITS)),
    "pan_tower": ("flange down", None, "ask for support under the lower bearing seat's 1 mm ledge; the servo pocket roof and strap slot bridge", (_SERVO, WAITS_FITS, _CABLES)),
    "pan_tray": ("servo face down", ("X", 180), "small ones under the four lugs; clean those faces flat, shims sit there", (_SERVO, WAITS_FITS)),
    "pan_hub": ("mast face down", ("X", 180), "none", (WAITS_FITS,)),
    "pan_spacer": ("either end", None, "none", (WAITS_FITS,)),
    "pan_coupler": ("bearing face down", ("X", 180), "none", (_SERVO, WAITS_FITS)),
    "display_mast": ("foot down", None, "small ones under the cradle floor's front edge; the cradle roof bridges 40",
                     (_SERVO, WAITS_FITS, _CABLES, _LOAD)),
    "cable_bar": ("back face down", ("X", 180), "none", (WAITS_FITS, _CABLES)),
    "vesa_bracket": ("display face down", ("Y", 90), "none", (_SERVO, WAITS_FITS, _CABLES, _LOAD)),
    "display_housing": ("bezel face down, on a smooth or fine-textured plate: this is the visible face", ("Y", 90), "none",
                        (_LCD, WAITS_FITS)),
    "display_housing_back": ("outer face down", ("Y", -90), "none", (_LCD, WAITS_FITS, _CABLES)),
    "display_cable_cover": ("outer side face down", ("X", -90), "none", (_LCD, WAITS_FITS, _CABLES)),
    "display_top_rail": ("plate down", None, "none", (WAITS_FITS,)),
    "display_camera_adapter": ("plate down", None, "none", (_CAMERA, _CABLES, WAITS_FITS)),
    "fit_test_block": ("plain face down", None, "none", ()),
    "fit_test_ring": ("either end", None, "none", ()),
}

FIT_BLOCK_H = 14.0

# What to ask the print service for, per part. 0.4 nozzle and PETG assumed; a
# wall line is then about 0.45 wide. The service's default of 1.2 of wall is too
# thin round inserts, nuts and bearing seats. VERIFY with the service.
# id: (layer height, wall lines, solid layers top and bottom, infill %)
POD_PRINT_SETTINGS = {
    "pod_base_shell": (0.2, 4, 5, 25),
    "pod_base_lid": (0.2, 5, 5, 40),
    "pod_middle_plate": (0.2, 5, 5, 100),
    "pod_inner_cover": (0.2, 3, 5, 100),
    "pod_cover_door": (0.2, 3, 5, 100),
    "pod_lid_collar": (0.2, 4, 5, 60),
    "pod_charge_cap": (0.2, 4, 5, 60),
    "mic_head_top": (0.2, 4, 6, 100),
    "mic_head_floor": (0.2, 4, 5, 100),
    "pod_hub_holder": (0.2, 4, 5, 60),
    "pod_cable_tray": (0.2, 4, 5, 100),
    "wifi_mast_bracket": (0.2, 6, 6, 50),
    "wifi_mast_post": (0.2, 6, 6, 50),
    "pan_tower": (0.2, 5, 6, 40),
    "pan_tray": (0.2, 5, 6, 60),
    "pan_hub": (0.2, 6, 6, 60),
    "pan_spacer": (0.2, 5, 6, 100),
    "pan_coupler": (0.2, 6, 6, 100),
    "display_mast": (0.2, 6, 6, 50),
    "cable_bar": (0.2, 4, 5, 100),
    "vesa_bracket": (0.2, 6, 6, 60),
    "display_housing": (0.2, 4, 5, 30),
    "display_housing_back": (0.2, 5, 6, 60),
    "display_cable_cover": (0.2, 4, 5, 20),
    "display_top_rail": (0.2, 5, 5, 50),
    "display_camera_adapter": (0.2, 5, 5, 60),
    "fit_test_block": (0.2, 5, 6, 40),
    "fit_test_ring": (0.2, 6, 6, 60),
}
