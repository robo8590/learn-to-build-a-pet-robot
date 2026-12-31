# Rover: open items

## Before anything is cut or ordered

- [ ] Another arm: the user looks for a stronger one. It decides the upper plate's holes, the rover's battery, fuses and relays, the stop button's distance, and whether the rover needs a longer or heavier base.
- [ ] Both plates: **do not cut them while the arm is on hold.** Upper plate: its arm holes fit only the SO-ARM101. Base plate: the holes of the battery tray depend on the battery, and that depends on the arm.
- [ ] Base plate, **before cutting**: the 12 hole at (125, 0) is out of the drawing. Check once more in the file for the cutter that it is not there.
- [ ] Rover battery: **do not order it until the arm is chosen.** Then check the currents of [rover power](details/power.md) again, correct the order text, send it to the pack builder and get the answers in writing. Until then, bench tests up to 8 A.

## To test

- [ ] Circuit E on the bench: peak at switch-on, one coil unplugged at a time, pressing and releasing while the wheels turn ([stop button](details/stop-button.md)).
- [ ] Drivers' enable pin: no twitch at switch-on and while programming the ESP32 ([wheels and control](details/drive.md)).
- [ ] The rover's hub ([rover power](details/power.md)): once bought, test it for 5 V fed back into the Pi.
- [ ] Measure the tipping and braking limits of [safety rules](details/safety.md) on the real robot, starting at walking the arm out by hand with the power off.
- [ ] Rover, from the owned-parts check: coupling, motor length and ESP32 version ([pod log](../log/pod.md), round 2 update).

## Item 15: parts you own, measure now

Not needed for the pod. The CAD differs from the shop's data for these. The motor's length sets the track, and the track
decides how easily the robot tips sideways with the arm out ([rover and arm log](../log/rover-and-arm.md), round 5).

- **Measure now:** (a) motor: length from the gearbox face to the rear end, and how far the
  shaft sticks out; (b) coupling: total length, and how much of it goes into the wheel;
  (c) the version printed on the ESP32 module (N4, N16 or N16R8); (d) how many motor
  drivers you have; (e) the plug on the motor's cable: width and thickness. It must pass the 22 × 10 slot in the
  base plate; the CAD takes 17.3 × 5.7 (VERIFY).

## Item 17: motor driver BTS7960, measure now

- **Measure now:** (a) board: length and width (shops list 50 × 50); (b) with the heat sink down: height of the heat sink, and full height with the plug on the pin header (shops list 32 to 43 without the plug); (c) the four holes: diameter,
  and spacing both ways; (d) where the screw terminals and the pin header are, and how far the plugs stick out.
- **Why:** only 60 is free between the plates, and 52 under the arm's nut frame. The heat sink can be live, so it needs plastic under it. The drawing takes heat sink 25, board 1.6, header with plug 17; at most 2 more fits. In front, the header must be at one end of the board.
- **Blocks:** the drivers' trays, not the plates' outline.

## Item 18: when they are bought

- **Measure when they arrive:** relays with their sockets, fuse holders, lever connectors, USB hub, battery pack, button, charging plug, dock pins. Sizes, holes, and room for plugs and wires.
- **Blocks:** their brackets in the chassis round.
