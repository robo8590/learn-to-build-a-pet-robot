# The rover

**DO NOT CUT, ARM ON HOLD: neither of the two plates, and do not order the battery, until an arm is chosen.** The upper plate has holes that fit only the SO-ARM101. The base plate's battery tray depends on the battery, and the battery on the arm.

The rover is the base with four mecanum wheels. It carries the pod, and later an arm. It has its own battery, its own charger and one big button at the back that stops wheels and arm.

**State (2026-12-31): drawn and checked on paper. Nothing is cut, printed or wired.** Motors, wheels, brackets, motor drivers and ESP32 boards are here. The rest is not bought.

| | |
| --- | --- |
| Size | about 346 × 317 with wheels, plates 300 × 236 |
| Weight | 3.73 kg, with the pod 6.2 kg (estimate) |
| Speed | planned 0.3 to 0.5 m/s |
| Battery | 3 cells in series, 2 in parallel (3S2P), welded by a pack builder. Not ordered |

## What it is for

| Goal | Detail |
| --- | --- |
| Learn ROS 2 properly | SLAM, Nav2, tf, odometry, docking |
| Indoor navigation | room to room, not a desk toy |
| Holds a screen | display for face/status; driven by the Pi |
| Carries an arm later | mounting points and power reserved now |
| Self-docking | charge contacts and battery telemetry from day one |

Not planned: balancing on two wheels, legs, or a copy of the LanderPi / M3 Pro. Whether this becomes Sparky's final body is a separate decision.

## Pages

| You want to know | Page |
| --- | --- |
| what it is made of | [parts](parts.md) |
| battery, charger, fuses, USB hub | [power](details/power.md) |
| how the button stops it | [stop button](details/stop-button.md) |
| ESP32, motors, driving, navigation | [wheels and control](details/drive.md) |
| what is forbidden, and why | [safety rules](details/safety.md) |
| plates, and what lies between them | [body](details/body.md) |
| in which order it is built, first power | [assembly](details/assembly.md) |
| charging plugs now, dock later | [charging and dock](details/dock.md) |
| what is still open | [open items](open.md) |
| every wire | [`wiring.csv`](details/wiring.csv), its source is [`wiring.json`](details/wiring.json) |
