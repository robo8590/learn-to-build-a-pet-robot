# Sparky: the robot in one page

Sparky is a talking robot for the home, and a platform for learning ROS 2. It has three parts. **They are built in this order: pod, rover, arm** (decided by the user, 2026-12-30).

| Part | What it is | State on 2026-12-31 |
| --- | --- | --- |
| [**Pod**](pod/README.md) | the head: computer, voice, display and camera, own battery | nearly designed. The first eight parts may be bought. **Start here** |
| [**Rover**](rover/README.md) | the base with four wheels, own battery | drawn. **Do not cut the plates, do not order the battery** until an arm is chosen |
| [**Arm**](arm/README.md) | picks things up | **on hold.** The SO-ARM101 is too weak for what the user wants; buy, print and cut nothing |

Nothing is cut or printed.

![The whole robot; the arm is on hold](img/robot.png)

## How the parts work together

| | Pod | Rover | Arm on a table |
| --- | --- | --- | --- |
| Source | Waveshare UPS Module 3S, three Samsung 35E cells | its own welded 3S2P pack | 12 V mains supply |
| Feeds | Pi, display, pan and tilt, sound, Gemini 2, Wi-Fi | wheels, arm, USB hub with ESP32 and wrist camera | arm only |
| Switch | the push switch in the left wall | the stop button in the middle of the back | a switch on the mains side |
| Charger | the UPS's own, 12.6 V / 2 A | proposed: Mascot 4041, 12.6 V / 3.3 A | – |

- **Decided by the user (2026-12-29):** the pod with its display is one device that is never taken apart in use. It comes off the rover as a whole. The arm works on the rover or clamped to a table, never on the pod.
- **The supplies are never joined.** USB cables join only their grounds.
- **The rover's button** cuts the wheels and the arm, never the Pi or the display.
- **The pod's switch** cuts both outputs of the UPS, so also the Pi (Waveshare's schematic). Shut the Pi down first: a sudden cut can lose data.
- **Nothing is soldered** (user): plugs, screw terminals, crimped ends and lever connectors only.
- **One USB cable** joins pod and rover.
- **Two computers:** the Pi thinks (speech, camera, ROS 2), the ESP32 on the rover drives the motors, so the wheels stop even if the Pi hangs ([wheels and control](rover/details/drive.md)).

## Where to find what

| Folder | What |
| --- | --- |
| [`pod/`](pod/README.md), [`rover/`](rover/README.md), [`arm/`](arm/README.md) | one part each. Read its README first; the other pages are for looking things up. Each has its own wiring table |
| [`later.md`](later.md) | everything that is not urgent, in one list |
| [`log/`](log/README.md) | history: what was decided, when and why, and what was rejected |
| [`ARCHITECTURE.md`](ARCHITECTURE.md), [`SETUP.md`](SETUP.md), [`PROJECT_MISSION.md`](PROJECT_MISSION.md), [`baseline.md`](baseline.md) | the software |
| [`../cad/README.md`](../cad/README.md) | the drawings and how to make them |

**Words we use.** `VERIFY`: not yet measured on the real part. "Proposed": our choice, the user may change it. "Decided by the user": fixed. Lengths are in mm, weights in g, unless a page says otherwise.
