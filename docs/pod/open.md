# Pod: open items

What still holds the release. Measurements: [measurements](details/measurements.md).

## Program

- [ ] **Program for the pod's pan and tilt, not written yet.** It needs: the stall test (bench test, step 2), setting the real zero once the display is on, the display's angle limits, and the start sequence ([pan and tilt](details/pan-tilt.md)). Until it exists the display stays limp and leans on its stop.
- [ ] Program: listen all the time, stop speaking when a voice starts ([sound](details/sound.md)).
- [ ] Make the face renderer fullscreen/scaled at 1024 × 600 (`sparky/display/face.py`).

## Before the shell and the lid are printed

- [ ] Choose the speaker again, for music and piano teaching ([pod](README.md), open points).

## Tests before the order

- [ ] Pod's power: the [bench test](details/bench-test.md), before the camera and the hub are built in. Write and test the limits of the two display servos first, each servo alone and held still.
- [ ] Pod's charge jack: is it dead without a charger ([pod power](details/power.md))? Does its charger have the double square on its label ([charging and dock](../rover/details/dock.md))?
- [ ] Pod's run time and charging: measure with `scripts/ups_capacity_test.py` ([pod power](details/power.md)).
- [ ] The pod's hub: once bought, look at its real sockets and test it for 5 V fed back into the Pi ([pod parts](parts.md), A4). The converter: its real size and voltage (A5).
- [ ] Voice board: [voice test](tests/voice-test.md) before the lid is printed, and its work at 9 V ([sound](details/sound.md)).
- [ ] Cable test ([cable test](tests/cable-test.md)), also bending the display's cables over the tilt from −30° to +45°.
- [ ] Fit test, and the answers of the print service ([printed parts](prints.md)).
- [ ] The smaller desk tests: [bench test](details/bench-test.md), second list.

## Sizes

- [ ] Measure the `VERIFY` numbers on the Waveshare 7" LCD, the two `STS3215 C018` servos, `Bus Servo Adapter (A)`, the voice board, the hub and the RGB-D depth camera, correct the pod's numbers in the CAD, and run all pod checks again before printing final parts ([commands](../../cad/README.md)).
- [ ] All `VERIFY` sizes in [measurements](details/measurements.md), items 1, 3 to 8, 12 to 14 and 16.

## When it is built

- [ ] Weigh the finished pod ([pod body](details/body.md)), tip-test it alone on a desk, and later on the rover under braking.
- [ ] Bench-integrate the RGB-D depth camera + wrist RGB camera (drivers, USB bandwidth/power on the Pi 5, extrinsic calibration) for camera-only navigation.
