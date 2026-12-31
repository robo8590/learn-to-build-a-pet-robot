# The pod

The pod is Sparky's head: a box with the computer, and on it a display with a camera that turns and tilts. It works alone on a table, or on the rover.

**State (2026-12-31): drawn and checked on paper. Nothing is printed, and no servo has moved.** Lengths in mm.

![The whole pod](img/pod.png)

| | |
| --- | --- |
| Size | box 160 × 184 × 70. The display's top is at 306, the camera on it reaches about 344 |
| Weight | about 2.46 kg (estimate) |
| Runs for | about 1 hour with new cells, 50 minutes as they age (calculated) |
| Display | 7 inch. Turns 90° to each side, tilts 25° down and 40° up |

## What is inside

![Inside, without the lid](img/inside.png)

| Part | What it does |
| --- | --- |
| Raspberry Pi 5 with SSD | the computer |
| UPS with three cells | battery and its charging |
| Voice board | hears where a voice comes from, removes the robot's own voice |
| Speaker | talking, music, piano teaching. **It will be chosen again,** see open points |
| USB hub | connects Wi-Fi and the voice board |
| Servo adapter | passes the Pi's commands to the two servos |
| Small converter | makes 5 V for the display |

Outside: four microphones in a flat round head on the left rear corner, and the Wi-Fi adapter on a mast at the right rear corner.

![From behind: microphone head on the left, Wi-Fi mast on the right](img/pod_back.png)

The small box on the left covers the charging plug. The thick black sleeve holds the display's cables.

## How the power flows

```text
charger 12.6 V, 2 A --> UPS with three cells
                         |-- 5 V ------------------> Raspberry Pi --> camera
                         |-- 5 V ------------------> USB hub --> Wi-Fi, voice board (data)
                         '-- battery, 9 to 12.6 V
                               '-- fuse 2 A --+--> two servos
                                              +--> voice board and speaker
                                              '--> converter 5 V --> display
```

One push switch in the left wall turns everything off. **The cells stay live inside, also when it is off.** Shut the Pi down before you switch off.

## What it can do, and what not yet

| Planned and drawn | Not yet |
| --- | --- |
| Show a face, speak, see | **turn and tilt: the program is not written.** Until then the display is limp and leans on its stop |
| Hear a voice and its direction | be interrupted while it speaks: the program is missing. How well it hears is not tested |
| Run on the charger | fill the battery while it talks: it only fills up while waiting or switched off |
| Stand alone on a table | take a hard push: about 5 N at the display's top can tip it |

## Decisions

**Decided by the user:** the pod is one device with its own battery, no touch, PETG, no soldering, and the arm never stands on the pod.

**Our proposals, accepted by the user on 2026-12-31:**

1. **Microphones outside, on the left rear corner.** The head sticks out 32 to the back and to the side. It is far from fan and speaker. The [voice test](tests/voice-test.md) decides before the lid is printed.
2. **The fuse is inside, under the lid.** A new fuse means opening the pod with a second person: five screws, and the microphone head comes off first.
3. **One hour on battery.** More would need a bigger battery and a bigger pod.
4. **The servos are held weak on purpose:** tilt at 30 % and pan at 15 % of their force. That keeps the current below the 2 A that the UPS allows. The numbers are calculated, not tried.
5. **A USB hub inside,** because the Pi's sockets cannot feed camera and Wi-Fi together. It is not bought. It must pass a test first.

## Open points

**The speaker will be chosen again:** music and piano teaching are main functions of the pod, and the owned 3 W speaker is too weak for that. **Do not print the shell or lid before.**

| Open | Decides |
| --- | --- |
| The eight first parts, which you may buy now: [buy first](buy-first.md) | the first real sizes |
| Two fit test pieces: the only prints that are ready to order | all holes and fits |
| Power test, cable test, voice test, all on the desk | shell, lid, moving parts |
| Program for pan and tilt | whether the display moves at all |

**Order nothing else yet,** and print nothing except the two fit test pieces. The full list: [open items](open.md).

## Do next

1. [Buy first](buy-first.md): the eight parts.
2. When they are here: [servo setup](details/servos.md), then the first test of the voice board, on the same page as the parts.
3. Choose the speaker again.
4. [Cable test](tests/cable-test.md), [voice test](tests/voice-test.md) and [power test](details/bench-test.md), all on the desk.

## Build

- [All parts](parts.md) and [printed parts](prints.md): order only what is released
- [Assembly](assembly.md), from the first to the last step
- [Open items](open.md), and what is [left for later](../later.md)

## Look up

- **How it works:** [power](details/power.md), [pan and tilt](details/pan-tilt.md), [sound](details/sound.md), [wiring](details/wiring.md), [body](details/body.md), [display and camera](details/display.md)
- **Sizes:** [what to measure](details/measurements.md), [from the makers](details/vendor-data.md)
- **Why it is so:** [log](../log/README.md)
