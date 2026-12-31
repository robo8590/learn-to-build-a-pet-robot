"""The whole robot in cad/out/robot: the paper template and the parts list (any python from
3.9 on), STEP, STL and 3D viewer.
"""

from __future__ import annotations

import os

import arm.params
import pod.params
import robot.params as P
import robot.template
import rover.params
import rover.plates as G
from common.folders import clear, failed, folder, sizes
from common.registry import LEGEND_KEY, legend

READ_FIRST = f"""THE WHOLE ROBOT: rover, pod and arm together, for the overview.
{P.PLATE_ON_HOLD}

viewer.html        the robot in 3D. Double-click it.
robot.step, .stl   the same for a CAD program or a slicer.
template.pdf       paper sheets 1:1, to lay real parts on. Not for cutting.
parts_list.txt     every part of all three, with the findings of the numbers.
*.png              pictures, only if somebody asked for them: python cad/make.py robot pictures

What to print and cut is in out/pod and out/rover. The arm is on hold.
Make the files again: python cad/make.py robot
"""
PAPER = ("template.pdf", "parts_list.txt")

# Pairs that fit into one another by design: the viewer lists their gaps at the bottom.
MATES = {frozenset(pair) for pair in (
    ("pod_base_shell", "upper_plate"), ("upper_plate", "so101_base"), ("upper_plate", "arm_nut_frame"),)}


def parts_list() -> str:
    lines = ["SPARKY -- parts of the whole robot", "", *P.check(), *G.lint(), ""]
    lines.append("The pod:")
    lines.append("   1 x pod_base shell + lid         printed PETG stand + middle plate, inner cover with its door, hub holder, cable tray, sleeve collar, charging cap: houses Pi 5, UPS 3S, 1x speaker, voice board, USB hub, bus adapter")
    lines.append("   2 x 12V STS3215 C018 servo       for the display only: pan (ID8) and tilt (ID7), on the pod's UPS. The arm's six are not in this number")
    lines.append("   1 x Bus Servo Adapter (A)        Waveshare UART/USB TTL adapter in pod_base (9-12.6 V direct from 3S)")
    lines.append("   1 x printed display mast module  PETG tower, servo tray, hub, spacer, coupler and mast on the pod lid (servo IDs 8/7)")
    lines.append("   2 x 6808-2RS ball bearing        40x52x7, in the pan tower: they carry the display, the servo only turns it")
    lines.append("   2 x steel pin (6x12 and 5x12)    in the pod lid: the tower fits only one way")
    lines.append("   1 x VESA 75x75 tilt bracket      printed PETG yoke on both servo horns + 4x M4 screws/inserts carrying display_housing")
    lines.append("   1 x display housing + back       printed PETG bezel + VESA back for 7in LCD, cable cover, camera rail and adapter")
    lines.append("   1 x depth and colour camera      Orbbec Gemini 2 (to buy, VERIFY), on rail + adapter on top of the display; USB 3; the only obstacle sensor")
    lines.append("   1 x 7in HDMI LCD (H) (bought)    Waveshare no-case panel in display_housing; HDMI to the Pi, 5V from its own converter in pod_base; its touch socket stays empty")
    lines.append("   1 x 5 V converter (to buy)       small, fixed output, for the display; UPS battery output in")
    lines.append("   1 x USB Wi-Fi CF-922AC (bought)  strapped to a mast at the pod's right rear corner; the post comes off with two screws")
    lines.append("   1 x mini speaker 3W 8R (bought)  1x enclosed driver in pod_base front bay, played by the voice board")
    lines.append("   1 x voice board (to buy)         reSpeaker Flex XVF3800, circular version: main board above the UPS, round microphone board in its own small head on the lid's left rear corner")
    lines.append("   1 x small USB hub (to buy)       in pod_base: voice board and Wi-Fi adapter to one USB 2 socket of the Pi")
    lines.append("   1 x pod UPS 3S (bought)          module + 3x18650 in pod_base: 5V/5A to the Pi, battery output (2 A at most) to the 2 display servos and the display's converter")
    lines.append("Printed parts (PETG):")
    lines.append("   Head pod: pod_base shell + lid + middle plate + inner cover + door + hub holder + cable tray + sleeve collar + charging cap, microphone head in two parts, Wi-Fi mast bracket + post, pan tower/tray/hub/spacer/coupler, 2x cable bar, display mast,")
    lines.append("   VESA 75x75 bracket, display housing + VESA back + cable cover, camera rail + adapter")
    lines += ["", "Parts legend (names match the STEP tree, viewer and template sheet 6):", "   corner parts carry FL/FR/RL/RR; wheels also carry L/R hand", LEGEND_KEY]
    lines += ["", "== rover", *legend(rover.params.PARTS), "", "== pod", *legend(pod.params.PARTS), ""]
    lines.append(f"================ {P.ARM_ON_HOLD} ================")
    lines.append("Which arm, and which servos, is open. This block only records what the model shows today. Nothing here is counted above.")
    lines.append("   1 x arm, printed from its maker's files (cad/arm/package.py), with six servos of its own, ID1 to ID6. Never print our so101_* shapes.")
    lines.append("   1 x wrist RGB camera             32x32 USB board, in the official hex-nut mount; not bought")
    for size, head, n, where in P.ARM_SCREWS:
        lines.append(f"{n:4d} x {size} {head}: {where}")
    lines.append(f"{P.ARM_INSERTS_M3:4d} x M3 heat-set insert, in the arm's printed parts")
    for what, n, where in P.ARM_HARDWARE:
        lines.append(f"{n:4d} x {what}: {where}")
    lines += legend(arm.params.PARTS)
    return "\n".join(lines) + "\n"


def paper() -> int:
    out = folder("robot", READ_FIRST)
    clear(out, PAPER)
    if failed(P.check() + G.lint()):
        return 1
    try:
        robot.template.build(os.path.join(out, "template.pdf"))
        with open(os.path.join(out, "parts_list.txt"), "w", encoding="utf-8") as fh:
            fh.write(parts_list())
    except BaseException:
        clear(out, PAPER)               # half a set is not a set
        raise
    sizes(out, PAPER)
    return 0


def view(explode: bool = False) -> int:
    import cadquery as cq

    import arm.files
    import pod.files
    import robot.cables
    import robot.model as M
    import rover.files
    from common import assembly, viewer

    out, findings = folder("robot", READ_FIRST), P.check() + G.lint()
    clear(out, ("robot.step", "robot.stl", "robot_exploded.step", "viewer.html"))
    if failed(findings):
        return 1
    whole = assembly.save(os.path.join(out, "robot.step"), M.parts(), "robot")
    cq.exporters.export(whole.toCompound(), os.path.join(out, "robot.stl"))
    if explode:
        assembly.save(os.path.join(out, "robot_exploded.step"), M.parts(viewer.EXPLODE_SRC), "robot_exploded")
    viewer.build(os.path.join(out, "viewer.html"), "SPARKY robot", M.parts, P.PART_BY_ID, MATES | pod.files.MATES | rover.files.MATES | arm.files.MATES,
                 robot.cables.cables(), findings, {**rover.files.HOLD, **arm.files.HOLD}, ("base_plate", "upper_plate", "standoff", "pod_base_lid"),
                 "Rover cables are not drawn.")
    return 0
