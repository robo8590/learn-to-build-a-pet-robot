# Rover: power

## Battery: 3S2P (decided by the user)

**Order nothing until the arm is chosen** (2026-12-31). A stronger arm changes the currents below, the fuses, the relays and the wires, and perhaps the voltage. The welded pack cannot be changed later.
The motor currents are estimates. The pod does not draw from this battery.

| Situation | Total |
| --- | --- |
| Standing, arm working | 5.5 A |
| Driving, arm parked | 6.2 A |
| Speeding up, arm parked | 10.2 A |
| Driving or speeding up with the arm working | 9.5 to 13.5 A |
| One wheel stalled, arm working | 14 A |
| All four wheels stalled | 24 A |

- **Order text for the pack builder, proposed. Do not send it yet,** it was written for the SO-ARM101:

  > Lithium-ion pack 3S2P, six new cells Molicel INR18650-P30B of one batch, 10.8 V nominal, 6.0 Ah. Welded nickel strips, no spring contacts. At most 80 × 70 × 45 mm, in a
  > hard or well wrapped insulated case.
  > Protection board with balancing: 20 A continuous or more; overcurrent 30 to 40 A; short-circuit protection; charge stop at 4.25 V per cell or less.
  > Discharge stop at 2.8 V per cell after about 1 s, back on only above 3.2 V per cell or when a charger is connected. No charging below 0 °C.
  > Output: 14 AWG, 150 mm, XT60 female. Charging lead, separate: 16 AWG, 450 mm, Anderson Powerpole finger-proof, red and black side by side, with a holder for a
  > 5 A blade fuse in the plus wire, 100 mm from the pack. Both leads leave at the top of one corner.
  > **Required:** the charging lead gives out no voltage while no charger is connected (below 1 V with 1 kΩ across it). Please say how you do this, and how much voltage it takes from the charger.
  > It is charged with 12.6 V, 3.3 A (Mascot 4041). Please test the pack with this charger, with one load of 20 A for 10 s, and send the data sheet of the board.

  So the pack's own lead is the rover's charging plug, with no joint between. It must be dead without a charger, because the dock of version 2 has bare pins and the welded pack cannot be changed later ([charging and dock](dock.md)).
  If a builder can only do it with a plain diode, the pack stops at about 90 % (our estimate), and its board may no longer balance the cells: ask us first.
- **Why not 35E cells:** two strings give 16 A, enough on paper, but with about three times the resistance of the 30 A cells. They hold about 10 % more.
- **Place:** on the base plate, X 3 to 83, Y ±35, Z 73 to 118. Its leads leave at the rear right corner, at the top: the ESP32's USB plug stands behind the middle.
- **Holding it:** the printed `battery_tray`, on the plate with four M3 screws from below into brass inserts. One strap goes round the tray and the pack.
- **Charger, proposed:** Mascot 4041 for three cells: 12.6 V, 3.3 A, 131 × 57.5 × 36. It stands on the floor or a table. About 2 h to nearly full, at most 1 h more to the end. Each cell
  gets 1.7 A of the 3 A that Molicel gives as standard.
  - It stops when less than 0.3 A flows, or after 1 h at full voltage. It starts again at 12.3 V.
  - A rover that is on takes about 0.7 A, so it would be topped up again and again. **So charge with the rover's button pressed** ([safety rules](safety.md)): then it takes nothing, and
    the charger can finish. The rover cannot read its battery then. The charger's light shows when it is full (VERIFY on ours), and the Pi reminds after 3 h.
  - **Never use it for the pod,** whose cells take 2 A at most. Its plug does not fit the pod's jack.
- **Charging:** by the plug in the front of the dock bracket. It goes only to the pack's charging lead, never to the motors, through the 5 A fuse. **No dock pins in version 1** ([charging and dock](dock.md)).
- **Bench tests until then:** 8 A at most, one string of 35E, and the cells **not** in the UPS's holder. The only rating we found for such spring
  contacts is 3 A.

One string of the pod's 35E cells is too weak for the finished rover: 8 A against 9.5 to 14 A.

## The rover's USB hub

- **The rover's hub, for example StarTech ST4200USBM:** USB 2, four sockets, runs on 7 to 24 V, so it needs no converter. A replacement needs three sockets, 1 A together, an input of
  9 to 12.6 V, and room under the base plate. It has its own 2 A fuse. Keep motor wires 20 away.
  - **Test 1, backward supply:** hub on, its cable out of the Pi. Between the power contacts of the cable's plug there must be less than 0.5 V.
  - **Test 2, rover off:** the hub may then run from the Pi. Allowed: 0.3 A or less, with the wrist camera's picture closed.
  - If one test fails, take another hub.
- **Wrist camera:** compressed video (MJPEG). Uncompressed 1080p at 30 fps is too much for USB 2.
- **If USB is lost,** the ESP32 must stop the motors by itself.

## Low battery

Proposed. Software acts first, and the pack's own cut-off comes last. The pod has its own limits ([pod power](../../pod/details/power.md)).

| Level | The rover does |
| --- | --- |
| 11.4 V, averaged | drive to the dock and say so |
| 10.2 V for 5 s | stop the wheels, park the arm, then torque off |
| 9.9 V for 30 s, motors and arm off | say that the button should be pressed |
| 8.4 V (2.8 V per cell) | the pack switches itself off |

- **Press the button after a low-battery stop.** With everything stopped, the rover still takes about 0.7 A (estimate). Left on, the battery drains to its cut-off.
- **If the ESP32 hangs,** its own watchdog must stop the motors. Without a battery reading for 2 minutes, the Pi stops all driving and says so.
- **Little room for the dip:** measure the voltage while driving with the arm working, before setting the limits for good.
- **Who measures:** the ESP32 through two resistors behind the relays ([stop button](stop-button.md)). It publishes `sensor_msgs/BatteryState` on `/battery_state` at 1 Hz, which drives docking and the spoken warning.
