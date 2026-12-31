# Left for later

Not urgent, and nothing here blocks the eight first parts. What must be done before something is printed or cut stands in the open items of the [pod](pod/open.md) and the [rover](rover/open.md).

## First

- **The speaker:** choose it again, for music and piano teaching ([pod](pod/README.md), open points). The shell and the lid wait for it.
- **The program for pan and tilt:** not written. Without it the display does not move ([pan and tilt](pod/details/pan-tilt.md)).

## Pod

- Program: interrupt the robot while it speaks ([sound](pod/details/sound.md)).
- Program: the face in full size on the 7 inch display ([open items](pod/open.md)).
- CAD: a few spots thinner than 0.8, under 3 mm² each, in `pan_tray` and `display_mast`. Thicken them when these parts change next.
- Cable test, voice test, assembly, and the pages for parts and power are long; shorten them after the first use.

## Rover

- Program for the ESP32: motors, odometry, battery reading ([wheels and control](rover/details/drive.md)).
- Measure the plug of the motor's cable ([open items](rover/open.md), item 15).
- Version 2: a dock with pins, and driving there by itself ([charging and dock](rover/details/dock.md)).

## Arm

- Choose a stronger arm. Then its holes, battery and stop are drawn again ([arm](arm/README.md)).
- `make.py arm check` does not notice if the shoulder stop sits 3 too low. Add that check before the stop is printed.

## Tools

- 3D viewer: hide button in the details panel on the right. Click a part, then hide it there. Finding it in the long list on the left is hard. (user, 2026-12-31)
- 3D viewer, explode: move every part out of the pod, also the ones inside, far enough apart that each can be seen and clicked. (user, 2026-12-31)
- `scripts/arm_servos.py` has only run on a simulated servo.
- Plant all 48 deliberate faults in the split CAD again, to see that its checks catch them. Only about 10 were done.
- `cad/arm/package.py` still reads the pod's fit test from `cad/pod/files.py`: the arm should not need the pod.
- Paper template, sheet 7: the label "parked arm" is hidden behind a circle.
- No check runs by itself on GitHub.
- Installing the CAD programs on a new computer is not tried.
