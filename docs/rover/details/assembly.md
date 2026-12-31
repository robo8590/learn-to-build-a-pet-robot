# Rover: assembly order

**DO NOT CUT, ARM ON HOLD: neither of the two plates, and do not order the battery, until an arm is chosen.** The pod comes first: [pod assembly](../../pod/assembly.md).

1. Print `cad/out/robot/template.pdf` at 1:1 and check it against the real motor,
   bracket, wheel, Pi 5, and UPS module. Correct `cad/rover/params/` or `cad/pod/params/` if anything
   disagrees.
2. Cut the two plates from the DXF files, **both only when the arm is chosen** ([arm body](../../arm/body.md)). Bolt the four L-brackets to the underside of
   the base plate.
3. Mount the motors and wheels; verify the L/R pattern before wiring.
4. Screw the printed holders to the base plate from below, the hub's tray last. Wire the rover's
   supply ([rover power](power.md)) and the drivers **before the upper plate goes on**: their screw terminals cannot be reached later.
   **All fuse holders are wired in now, still without fuses.** Then follow "First power" below.
5. Bring up one motor with the ESP32, with the 10 A fuse of "First power"; confirm encoder
   direction and PID sign.
6. Add the remaining three; confirm mecanum kinematics by hand test.
7. Stand off the upper plate; mount the finished pod; install ROS 2 Jazzy.
8. Check the depth camera, which came with the pod; confirm image/depth topics and USB bandwidth/power. The wrist camera comes with the arm.
9. Calibrate odometry; run camera-based navigation; then Nav2.
10. Only then: the arm, once one is chosen.

## First power: no fuse is missing, and none is bigger than written

| Fuse | Protects | It must be there |
| --- | --- | --- |
| 2 A slow, pod | everything on the UPS's battery output | from the first desk test on ([servo setup](../../pod/details/servos.md)) |
| 5 A, charging | the pack's charging lead. The pack builder puts the holder in | look for it before the charger is connected the first time |
| 20 A, main | all of the rover's wires | behind the pack's plug, before anything else. For the first tests **10 A** |
| 1 A | button and relay coils | before the main fuse goes in |
| 2 A, hub | the rover's hub | before the hub is connected |
| 5 A, arm | the arm's leads and adapter | comes with the arm, on the arm. **Until then the arm's 12 V lead is not connected to the rover's plus connector** |

1. Pack unplugged, button pressed, all fuses out, motors unplugged from the drivers, wheels off the ground.
2. Meter on resistance, between plus and minus behind the main fuse: no lasting beep. A short one is only the drivers' capacitors filling.
3. Plug the pack in. In front of the main fuse 9 to 12.6 V, + where it should be. Behind it nothing.
4. Unplug the pack. Put in 1 A and, as main fuse, **10 A**. Pack in again, button released: both relays click, and the voltage is there behind them. Button pressed: it goes to nothing.
5. The hub's 2 A fuse, then the ESP32. Then one motor, then all four, still with the wheels lifted.
6. Only when all this works, put in the 20 A main fuse for driving.

**Before every change:** press the button and unplug the pack. If a fuse blows, find the reason first. The switch-on peak ([stop button](stop-button.md)) might blow the 10 A fuse; if it does so twice with nothing else wrong, tell us.
