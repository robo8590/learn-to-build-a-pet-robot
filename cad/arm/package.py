"""Collects everything to print for the SO-ARM101 in one folder.

ON HOLD: the user has not chosen the arm and its servos. Do not print or order
from this package. It is kept as a record.

    python cad/make.py arm package     # -> cad/out/arm/print_package/

The first run needs the internet: it downloads the maker's files.

The arm itself is printed from the maker's ORIGINAL files, unchanged. They are
downloaded from one fixed commit, and a file with another checksum is refused.
The so101_* shapes in our model only enclose the arm for the space checks:
never print them. Our own arm parts are made by arm/files.py. fit_test_block is the pod's.
"""

from __future__ import annotations

import csv
import hashlib
import os
import shutil
import urllib.request

import cadquery as cq
import numpy as np

import arm.params as P
from arm.files import PRINTS, READ_FIRST as FOLDER_NOTE
from common.export import STL_ANGLE, STL_TOL, open_edges
from common.folders import folder as out_folder
from pod.files import PRINTS as POD_PRINTS

ARM = out_folder("arm", FOLDER_NOTE)
OUT = os.path.join(ARM, "print_package")
CACHE = os.path.join(ARM, "so101_official")
RAW = "https://raw.githubusercontent.com/TheRobotStudio/SO-ARM100/" + P.SO101_COMMIT + "/"
ONE = "STL/SO101/Individual/"
MOUNT = "Optional/SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module/"

# PETG for all, the gauges too: decided by the user. Layer and infill are the maker's (15 %, and 20 %
# from print services). The four walls are ours: PETG is softer than the maker's PLA+.
SETTING = ("PETG", 0.2, 4, 20)
SUPPORT = "yes, where it hangs over more than 45 degrees; none in lying screw holes"
FLAT = "none"
GAUGE = "one real STS3215 servo, to test the fit"
ARM = "the gauges fit"
# folder, file, sha256, which way of the file points up on the print bed, supports, waits for
OFFICIAL = [
    ("1-print-first", "STL/Gauges/Gauge_0.STL", "ba5b60f80ac9a47b1ba92c8c7d28e3128717e9497f6cc289f8d1e31a0243eb41", "as it is in the file", FLAT, GAUGE),
    ("1-print-first", "STL/Gauges/Gauge_tight_1.STL", "8cc075ed3ead3a7de08fbfd15e44e9be0fae61798b8672ebff1df2005ff918dc", "as it is in the file", FLAT, GAUGE),
    ("2-official-arm", ONE + "Base_SO101.stl", "19f3c6baafc23a3bc92805762e906df9514d1008be84d490a90a9096ffdcf3c8", "as it is in the file", SUPPORT, ARM),
    ("2-official-arm", ONE + "Base_motor_holder_SO101.stl", "e10eb1296560bc00dca91af5f35d9be637be026a5b544c0ebfcac51501aa3c70", "the file's Y axis points up", SUPPORT, ARM),
    ("2-official-arm", ONE + "Rotation_Pitch_SO101.stl", "5ef34a5420071627d01323be13e80b7ac8af0760c72d8382c0664c914f281800", "as it is in the file", SUPPORT, ARM),
    ("2-official-arm", ONE + "Motor_holder_SO101_Base.stl", "f9971aa805e2d6fb61726d2787e752a6fe0ff21d3c66023296ee4c57a2b100a4", "the file's X axis points down", SUPPORT, ARM),
    ("2-official-arm", ONE + "Upper_arm_SO101.stl", "96333913c296b13ecb1c81e63e57e4352fb6b5dea7722c84ec1fbd5073e23865", "the file's Y axis points up", SUPPORT, ARM),
    ("2-official-arm", ONE + "Under_arm_SO101.stl", "537b03e68ff7c061da4cc70bf0b5a61018a76c00bccc72d61f022d1644230db5", "the file's Y axis points down", SUPPORT, ARM),
    ("2-official-arm", ONE + "Motor_holder_SO101_Wrist.stl", "936c84ed2c918b3ec14e2c3ec3f742f47bed10a4e3d0a2c9bf7869d0a2a55149", "the file's X axis points down", SUPPORT, ARM),
    ("2-official-arm", ONE + "Wrist_Roll_Pitch_SO101.stl", "14eb2f45ab1b279025ed2aea358f0091aad6aff967faef58527fd216f28fb6e5", "the file's X axis points down", SUPPORT, ARM),
    ("2-official-arm", ONE + "Wrist_Roll_Follower_SO101.stl", "3f47a4b889b95a4c71046bda9ddfc9399d96d80a57ad7fc079700e240323a302", "the file's X axis points up", SUPPORT, ARM),
    ("2-official-arm", ONE + "Moving_Jaw_SO101.stl", "403763bbab8656cc7ce5ea6374741d0860bd19426b5b4b0041de3a2c1275f90b", "the file's X axis points down", SUPPORT, ARM),
    ("2-official-arm", ONE + "WaveShare_Mounting_Plate_SO101.stl", "6275f05ef28cd407be13ea882735282c4a8b2ef64930c77a9e7b5a3811740be1", "the file's Y axis points down", SUPPORT, ARM),
    ("3-wrist-camera", MOUNT + "stl/SO-ARM101_camera_wrist_mount.stl", "e17a626158951ac8cdf8d960962c1a3c8bf23b64635a02f88b62016fe895cef8", "as it is in the file",
     "yes, tree supports (maker's advice)", ARM + "; measure the camera board, 32 x 32, before you fit it"),
]
NOTES = {"Gauge_0.STL": "the servo must go in by hand, without play",
         "Gauge_tight_1.STL": "0.1 tighter than Gauge_0: it may be too tight",
         "WaveShare_Mounting_Plate_SO101.stl": "holds the servo adapter on a table only, never on the rover; later our arm_adapter_box does this",
         "Wrist_Roll_Follower_SO101.stl": "push two M3 nuts into its slots before servo 6 goes in: they hold the camera's mount",
         "SO-ARM101_camera_wrist_mount.stl": "40 % infill (maker's advice). Its two M3 nuts must be in the gripper before servo 6",
         "arm_nut_frame.stl": "needed only on the rover",
         "shoulder_stop.stl": "belongs to the arm. Put it on only after the calibration, and take it off before each new calibration"}
# All eleven arm parts on one plate, already turned the maker's way. Order this OR the single files.
# The maker's plate for smaller beds, Ender_Follower_SO101.stl, is 216 x 215: hardly any room on a 220 bed, so we give single files for it.
PLATE = ("STL/SO101/Follower/Prusa_Follower_SO101.stl", "e1604c622f0d48d7e83e939b3ca7d7b199057da1b99b8a1d76ba43bbfb93363d")
PAPERS = [("LICENSE", "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4")]
OURS = ("fit_test_block", "arm_nut_frame", "shoulder_stop", "arm_adapter_box", "arm_box_cover", "arm_socket")
PETG_G = 1.27                       # g per cm3, usual value


def fetch(path: str, sha: str) -> str:
    """The official file, from the cache or the fixed commit; anything else stops the script."""
    local = os.path.join(CACHE, path)
    if not os.path.exists(local):
        os.makedirs(os.path.dirname(local), exist_ok=True)
        ask = urllib.request.Request(RAW + path, headers={"User-Agent": "python-urllib"})
        with urllib.request.urlopen(ask, timeout=120) as answer:
            data = answer.read()
        if hashlib.sha256(data).hexdigest() != sha:
            raise SystemExit(f"FAIL: {path} is not the official file of commit {P.SO101_COMMIT[:7]}")
        with open(local, "wb") as f:
            f.write(data)
    with open(local, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != sha:
            raise SystemExit(f"FAIL: {local} was changed. Delete it and run again")
    return local


def read_stl(path: str) -> np.ndarray:
    with open(path, "rb") as f:
        data = f.read()
    n = int.from_bytes(data[80:84], "little")
    if len(data) != 84 + 50 * n:
        raise SystemExit(f"FAIL: {path} is not a binary STL")
    return np.frombuffer(data[84:], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])["v"].astype(float)


def measure(t: np.ndarray) -> tuple[np.ndarray, float, float, int]:
    """Size in mm, cm3, cm2, and the number of open edges."""
    across = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    _, ids = np.unique(np.round(t.reshape(-1, 3) / 1e-3).astype(np.int64), axis=0, return_inverse=True)
    f = ids.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    big = int(e.max()) + 1
    one, two = np.sort(e[:, 0] * big + e[:, 1]), np.sort(e[:, 1] * big + e[:, 0])
    return (np.ptp(t.reshape(-1, 3), axis=0), np.einsum("ij,ij->", t[:, 0], across) / 6000.0,
            np.linalg.norm(across, axis=1).sum() / 200.0, int((one != two).sum()))


def grams(cm3: float, cm2: float, walls: int, infill: float, density: float) -> int:
    """Rough: a skin of `walls` lines of 0.42 all round, the rest filled in part."""
    skin = min(cm3, cm2 * walls * 0.042)
    return int(round(density * (skin + (cm3 - skin) * infill / 100.0)))


def main() -> int:
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    rows, bad = [], 0
    for folder, path, sha, up, supports, waits in OFFICIAL:
        local, name = fetch(path, sha), os.path.basename(path)
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        shutil.copy(local, os.path.join(OUT, folder, name))
        size, cm3, cm2, leaks = measure(read_stl(local))
        axis = 2 if up.startswith("as it is") else "XYZ".index(up.split()[2])
        high = size[axis]
        bed = sorted((s for i, s in enumerate(size) if i != axis), reverse=True)
        material, layer, walls, infill = SETTING
        infill = 40 if "camera" in name else infill
        bad += leaks != 0
        rows.append([folder, name, 1, "official, unchanged", material, up, layer, walls, infill, supports,
                     f"{bed[0]:.0f} x {bed[1]:.0f} x {high:.0f}", grams(cm3, cm2, walls, infill, PETG_G), waits, NOTES.get(name, "")])
        if leaks:
            print(f"FAIL: {name} has {leaks} open edges")
    folder = os.path.join(OUT, "2-official-arm", "or-all-on-one-plate")
    os.makedirs(folder)
    plate = fetch(*PLATE)
    shutil.copy(plate, folder)
    size, _, _, leaks = measure(read_stl(plate))
    bad += leaks != 0
    for path, sha in PAPERS:
        shutil.copy(fetch(path, sha), os.path.join(OUT, "LICENSE-SO-ARM100.txt"))
    for part_id in OURS:
        E = PRINTS if part_id in PRINTS.table else POD_PRINTS
        side, _turn, supports, waits = E.table[part_id]
        folder = "1-print-first" if part_id == "fit_test_block" else ("5-do-not-print-yet" if part_id in P.ARM_NOT_YET else "4-our-parts")
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        solid = E.on_bed(part_id)
        b = solid.BoundingBox()
        cq.exporters.export(cq.Workplane(obj=solid), os.path.join(OUT, folder, part_id + ".stl"), tolerance=STL_TOL, angularTolerance=STL_ANGLE)
        leaks = open_edges(solid)
        bad += leaks != 0
        layer, walls, _solid, infill = E.settings[part_id]
        rows.append([folder, part_id + ".stl", 1, "ours", E.known[part_id]["material"], "as exported: " + side, layer, walls, infill, supports,
                     f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f}", grams(solid.Volume() / 1000.0, solid.Area() / 100.0, walls, infill, PETG_G),
                     "; ".join(waits) or "nothing", NOTES.get(part_id + ".stl", "")])
    head = ["folder", "file", "quantity", "source", "material", "this way up", "layer mm", "walls", "infill %", "supports", "size on the bed mm", "about g", "waits for", "note"]
    with open(os.path.join(OUT, "PRINT_LIST.csv"), "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([head, *rows])
    arm = sum(r[11] for r in rows if r[0] == "2-official-arm")
    with open(os.path.join(OUT, "READ_FIRST.txt"), "w", encoding="utf-8") as f:
        f.write(READ_FIRST.format(commit=P.SO101_COMMIT, arm=arm, x=size[0], y=size[1], z=size[2]))
    for r in rows:
        print(f"{r[0]:20s} {r[1]:40s} {r[4]:5s} {r[10]:17s} {r[11]:4d} g  waits for: {r[12]}")
    print(f"official arm parts together: about {arm} g\nFiles in {OUT}\n{P.ARM_ON_HOLD}")
    return 1 if bad else 0


READ_FIRST = """ARM ON HOLD: DO NOT PRINT, DO NOT ORDER

The user has not chosen the arm and its servos: even the STS3250 was judged too
weak. This folder is only a record of the SO-ARM101 plan. If another arm is
chosen, nothing in it is needed.

----------------------------------------------------------------------------
SO-ARM101 follower arm: what to print, if this arm is chosen after all

EVERYTHING IN PETG, the gauges too. Millimetres, scale 100 %. Do not change the files.

ORDER
1. 1-print-first     The two gauges and fit_test_block. Same shop, same printer and same PETG as
                     the arm, or the test says nothing. Test the gauges with a real STS3215 servo:
                     it must go into Gauge_0 by hand, without play. Gauge_tight_1 is 0.1 tighter
                     and may be too tight: it shows how close you are.
                     If the servo does not go into Gauge_0, or is loose in it, the shop must adjust
                     its size setting and print the gauges again. Do not print the arm before that.
2. 2-official-arm    The arm, about {arm} g. Either the single files, OR the one plate with all
                     eleven parts, already turned the right way. Not both.
                     The plate is {x:.0f} x {y:.0f} x {z:.0f} mm: it needs a bed of about 250 x 210.
                     For a bed of 220 x 220 take the single files.
3. 3-wrist-camera    The mount for the 32 x 32 camera board. It can also wait.
4. 4-our-parts       shoulder_stop may be printed with the arm. arm_nut_frame only after
                     fit_test_block fits; it is needed only on the rover.
5. 5-do-not-print-yet  Only to look at. PRINT_LIST.csv says what must be measured first.

SETTINGS
PRINT_LIST.csv has them for every file. The arm: layer 0.2, 4 walls, 20 % infill.
The camera mount: the same with 40 %. The one plate has the arm's settings.
"this way up" says how each single file lies on the print bed. It is the maker's own way.
Supports where a part hangs over more than 45 degrees, but none in lying screw holes.
A warning about Moving_Jaw or Under_arm in the shop's program is harmless: its automatic
repair is enough. The weights are estimates.

WHEN YOU BUILD IT (all steps: docs/arm/assembly.md)
- Push two M3 nuts into the slots of the gripper (Wrist_Roll_Follower) BEFORE servo 6 goes in.
  They hold the camera mount. Later you cannot reach the slots.
- WaveShare_Mounting_Plate is for the table only, never on the rover: there it would stick
  out towards the pod.
- Put shoulder_stop on only AFTER the calibration. Take it off before each new calibration.
- PETG gets soft in great heat: do not leave the arm in a parked car.

SOURCE AND LICENCE
Official files: github.com/TheRobotStudio/SO-ARM100, commit
{commit}, unchanged, checked by SHA-256.
Apache License 2.0, see LICENSE-SO-ARM100.txt.
Never print the so101_* shapes from our own model: they only enclose the arm.
"""
