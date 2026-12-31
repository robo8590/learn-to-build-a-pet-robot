# Pod: assembly

**The idea:** first every part alone on the desk. Then everything inside the pod, and a full test while it is still open. Only then the lid and the display, so nobody has to open it again for a loose wire.

**Rules for the whole assembly**

- **The switch is off and the fuse is out,** except where a step says otherwise. "Off" means measured: the push switch does not show it.
- **Plug and unplug only when it is off.** That counts for servos, HDMI and every lead at the UPS.
- **Once the cells are in, they are live, also with the switch off.** Take off rings and watch. Lay a piece of card over them until `pod_middle_plate` is on.
- If something gets hot, smells or is not as written: switch off, charger out, and look for the reason. Never a bigger fuse.

**Tools:** hex keys 1.5, 2, 2.5 and 3, small cross-head and flat screwdriver, tweezers, side cutter, wire stripper, meter, a heated tip for the inserts if the print service does not press them in.

**Nobody has built it yet.** The order was thought through on paper and against the tool checks of `.venv-cad/bin/python cad/make.py pod check`.

## Before you start: each part alone, on the desk

The UPS still stands in its plastic panels, with its cells in and nothing plugged in.

| # | Test | Pass |
| --- | --- | --- |
| 1 | **UPS, switched off:** set its small I²C selector to **3V3** | set, and seen by a second look |
| 2 | **UPS, switched on.** Push two loose jumper wires onto the 8-pin header and measure at their far ends, one pair at a time. Find 5 V and GND. Then SDA against GND, and SCL against GND. If your gauge wires are already in the Pi, pull them out of the Pi first | 4.9 to 5.2 V. **SDA and SCL at most 3.3 V.** Pins written down. If SDA or SCL is higher: do not connect the gauge, tell us |
| 3 | **Charging jack:** no charger, UPS on, the 1 kΩ resistor across the jack's two contacts | below 1 V. If not, tell us |
| 4 | **Hub lead:** mark which side of its header plug is 5 V (C8) | it fits the pins from test 2 |
| 5 | **Display converter:** put its jumper cap on **5 V** and tape it over. Feed it from the UPS through the 2 A fuse ([servo setup](details/servos.md)). Nothing on its output | 4.9 to 5.2 V, + where you expect it. **6 V would damage the display** |
| 6 | **Hub, back-feed:** feed the hub at its micro-USB input from a phone charger. Its own cable is **not** in the Pi. Measure between the 5 V and ground contacts of that cable's plug | below 0.5 V. If not: tape over the 5 V contact with C16, and measure again. Still not: another hub |
| 7 | **Both servos:** [servo setup](details/servos.md) | each has its number, limits and middle: 8 PAN, 7 TILT |
| 8 | **Voice board:** first on USB alone ([buy first](buy-first.md)), then also its 12 V terminal, through the 2 A fuse. Measure + and − at the wires before they go in | it works at the battery's voltage too |
| 9 | **Pi** on its own supply: system on the SSD, `usb_max_current_enable=1` set, picture on the display, Wi-Fi adapter found | starts twice in a row by itself |
| 10 | **[Bench test](details/bench-test.md).** Its servo part waits for the pan and tilt program | as written there |

Then: UPS off, everything unplugged, **cells out,** plastic panels off. The UPS goes into the pod without its panels.

## A. Shell

1. Press in all inserts. The two set screws for the microphone head go into the lid with a drop of glue, 5 above it. Glue the four M4 nuts into the corner posts. Let it dry.
2. Speaker with its foam ring to the front wall.
3. `wifi_mast_bracket`: first slide its two steel M3 nuts in from the side, each with a drop of glue. Then the bracket from outside, four screws.
4. Servo adapter, jumper in position **A**. Both servo leads into its sockets: the short one for pan, the long one for tilt. Label their free ends PAN and TILT. Two wires of C13 into its screw terminal, red at +, black at −, about 200 long. Look at the marks twice: the tray hides them later. Tape over the free ends, each one alone. They stay free until step 9.7.
5. Pi stack with its four standoffs, screwed from below ([pod body](details/body.md)). Plug in **at the Pi** now, because these places get covered: HDMI in the socket away from USB-C, the supply lead in USB-C, the gauge and data wires at the header, the camera cable in a **blue** USB socket.
   **Their other ends stay out of the UPS.**
6. UPS **without cells** on its four standoffs. Look once more: I²C selector at 3V3. Jack into the rear wall, switch into the left wall, their two plugs into INPUT and SWITCH. **Nothing else goes into the UPS yet.**
7. Wires in the left rear corner, **with the BAT plug lying free, not in the UPS:**
   - Fuse holder, **empty**, and the two 5-way lever connectors, wires up. One 2-way connector beside the UPS at the left wall. All stick on foam tape.
   - Cut the BAT lead's red wire to about 65 from its plug, and the holder's lead to about 60. Hold them in place first, then cut. Red goes through the 2-way connector to the fuse holder. Wrap this piece in black cloth tape and tape it to the wall: it has no fuse in front of it ([pod power](details/power.md)).
   - The holder's other lead goes into the first 5-way connector: this is **+**. The BAT lead's black wire goes into the second: this is **−**. Then the converter's input and two wires of C13 for the voice board (about 150), red at +, black at −. **Not the servo adapter's wires:** they first have to go up through a hole in `pod_cable_tray` (step 9.7). Tape over the free ends of the voice board's wires, each one alone.
   - Converter on its edge at the front. Its 5 V wires and the display's lead meet in the two other 2-way connectors at the front wall beside the Pi, wires up. The hub's holder will lie over them.
8. **Meter on resistance, BAT plug still free.** Between + and − at the BAT plug: no connection. At the two 5-way connectors, and at the two 2-way connectors at the front: no lasting beep. A short one is only a capacitor filling.
9. **First power, step by step.** The Pi, the hub and the voice board are not connected to the UPS yet, and no servo is on its lead.
   1. BAT plug into the UPS. Fuse still out.
   2. Cells in, the right way round: compare each one with the mark in its place. Card over them.
   3. Switch on. Measure at the small 2-way connector beside the UPS against the − connector: **+9 to +12.6 V.** A minus sign means that the BAT lead's colours are swapped: off, and tell us. At the + connector behind the empty fuse holder: 0 V. At the header with two jumper wires: 5 V at your marked pins.
   4. Switch off, and see both go to 0 V.
   5. Fuse in, switch on. Measure + and − at the voice board's two wires: 9 to 12.6 V. At the two connectors of the display's lead: 4.9 to 5.2 V, + at its 5 V wire.
   6. Switch off, see 0 V, **fuse out.**
   7. **`pod_cable_tray` over the servo adapter,** the card stays over the cells. The adapter's two wires go up through the hole in the floor of the tray's channel. The HDMI spare goes round the tray's rib. Then the adapter's wires into the two 5-way connectors, **red at +, black at −.**
      Meter on resistance between the two 5-way connectors, as in step 8: no lasting beep. The adapter gets its first power in step 15.
   8. **Now the leads into the UPS.** Lay the Pi's supply lead into the tray's channel from above, and its plug into the socket marked 5V. It is the lead that came with the UPS and that you used in the bench test; both 5 V outputs come from the same converter, so the 5 V you just measured counts for it too. The gauge's three wires onto their pins. The hub's lead onto its marked pins, its micro-USB end lies free.
10. `pod_middle_plate`: **first pass the free ends of HDMI, the display's lead and the voice board's two wires up through its opening,** 17 × 22.5. An HDMI plug of 22 × 12 has only 0.5 to spare: VERIFY with yours before the plate is printed. The camera's cable slips in from the plate's edge. Then take the card away and lower the plate: four screws in the UPS standoffs and one in its post. **From here on the cells are covered.**
11. The camera cable's spare round the drum. The four cables side by side into their channel, one cable tie over them, ends up.
12. `pod_hub_holder` with two straps to the front wall, two screws. Then the voice board onto the middle plate, four screws.
13. Hub into its holder. Plug in: Wi-Fi extension in the side socket near the right end, voice board in the left end socket, the 5 V lead, then the hub's own cable at a **black** socket of the Pi. Wi-Fi extension into the slot of the right wall.
14. Voice board: its two 12 V wires, + and − as marked beside the terminal, then speaker, USB-C and ribbon. The rover's USB cable down through the floor.

**15. Full test, with the pod still open.** Display on a soft cloth beside the pod. HDMI and its 5 V lead into the display. The ribbon's other end into the microphone ring, on a dry card behind the pod's rear wall (the ribbon reaches about 100 past it, VERIFY), nothing metal near it. Wi-Fi adapter into its extension. The camera too, if you have it. **No servo.**

   1. Look over everything: no loose wire, no tool, no screw inside. Both servo leads end free, nothing touches their contacts.
   2. Fuse in, switch on, one hand at the switch. For ten seconds only look, listen and smell.
   3. Check:

   | What | Pass |
   | --- | --- |
   | Display | picture by itself |
   | Pi's supply, `vcgencmd get_throttled` | `0x0` |
   | Hub, Wi-Fi adapter, voice board, camera, `lsusb` | all are listed |
   | Gauge, `python scripts/ups_status.py` | shows the battery's voltage, the same as the meter within 0.2 V |
   | Wi-Fi | connected |
   | Voice board | records your voice; speaker at the lowest volume, then slowly louder |
   | After 15 minutes | nothing too hot to touch: plugs, lever connectors, converter |

   This does not prove that the servo adapter has power. That shows later, when a servo answers in the pan and tilt program.

   4. Shut the Pi down, wait until it is off, **switch off, fuse out.** Unplug display, ring and Wi-Fi adapter.

16. `pod_inner_cover` over the cables, the ribbon through its slot, four screws. Fold the ribbon once as drawn and hold it with tape. Stick a tab of black cloth tape on the small door.
17. Switch off, measured. **Fuse in, cap on, door closed.** From now on the fuse lies under the lid. Stick a strip of tape over the switch: it stays off until E.

## B. Pan and tilt, on the desk

The tool left both servos **in their middle.** Don't turn their shafts. In the robot, the middle of pan means display straight ahead, the middle of tilt means display upright.

1. Tower: lower bearing, `pan_spacer`, upper bearing. `pan_hub` from above, `pan_coupler` from below: its three screws clamp the inner rings.
2. Pan servo with its horn into `pan_tray`, tray into the tower from below, with shims. Turn the **hub**, not the servo, until the mast will look **ahead: away from the tower's rear opening for the lead.** The sign for ahead: the hub's lug points to the rear, and so do the two mast holes that sit behind the middle. Look from above: the four holes of horn and coupler must meet.
   If they don't, `pan_tray` comes out again, and the horn goes on **six teeth further, almost a quarter turn.** That moves its holes by only 3.6° (25 teeth, VERIFY). Repeat until it fits best: about 2° off is reachable, and the program corrects the rest later. Then from above, through the hub: four horn screws and the servo's centre screw. With the mast on, they are out of reach.
3. Tilt servo into the mast's cradle. Mast onto the hub.
4. Yoke onto both horns, its flat face **upright**, with the same six-teeth trick on the driven horn, about 2° off. Eight screws, then the centre screw. Turn everything gently by hand from stop to stop: it must reach both stops.

## C. Lid onto the shell

1. Lid upright behind the rear wall. Lead the plugs of the four cables, the pan servo's lead and the ribbon up through their slots, one after another.
2. Lower the lid, let no cable get trapped, five screws.
3. **The switch is off.** A second person holds the tower, with mast and yoke on it, beside the lid and turns it so that you see its open underside. Plug in the pan servo there, through the wide channel in `pan_tray`: its socket cannot be reached any more once the tower stands. A lead of 300 leaves about 150 to work with (from the CAD, VERIFY).
   Then the tower onto the two pins, the lead in its rear opening, four screws from above. Push the lead's spare back down through the slot.
4. `pod_lid_collar` round the cables, two screws.
5. Microphone head: ribbon up through the head's floor and into the ring's socket. Ring into the head between its foam, floor on with three screws. Tie head and lid with the cord, 40 free between the knots. Then press the head onto its tape: the two set screws in the lid only show the place.
6. Wi-Fi post with its adapter, two screws. The extension's end into it with the foam wedge, cable strapped to the post.

## D. Display, on a soft cloth, then onto the pod

1. Display into its housing, washers under the ears until the glass is level. Back on.
2. Camera rail, camera adapter, then the camera.
3. A second person holds the display. Back onto the yoke, four M4 screws.
4. The cables into the sleeve, over both `cable_bar`s at tower and mast. Free length 130 at the pan joint, 128 at the tilt joint. Plug in the tilt servo, HDMI, power and camera. The socket for touch stays empty.
5. One cable tie at the display's back, one round the sleeve's end, then the cable cover. **Turn and tilt to every end by hand before you tighten straps and ties.**

## E. First start with the servos

1. **Hold the display with one hand:** the servos are limp, so it sinks to its stop when you let go. Take the tape off the switch and switch on. The servos must stay limp. If one moves or holds: off, and tell us.
2. Picture, Wi-Fi, camera, microphones and speaker as in A 15.
3. **The pod is finished here for now.** It can be used with the display leaning on its stop, or held upright by hand.
4. **Pan and tilt under power wait for a program that is not written yet** ([pan and tilt](details/pan-tilt.md)). It checks the limits in both servos, sets the real zero, then switches the torque on as in the start sequence there. Do not switch the torque on with another tool.

## F. On the rover, later

First the angled adapter into the pod's jack and `pod_charge_cap` over it, one screw. Pod onto the plate, four thumb screws from below, by hand. Then its USB cable into the rover's hub, and the rover's charging lead up into the angled adapter.
On a table leave cap and adapter off: the charger goes straight into the jack.

## Opening it later, also for the fuse

**The small door over the fuse lies under the lid.** So also for a new fuse:

1. Shut the Pi down, switch off, unplug the charger. On the rover also press its button.
2. Microphone head off by hand, it stays on its cord and ribbon. Five screws. Tip the lid back while a second person holds the display ([pod body](details/body.md)).
3. For the fuse, only lift the small door out: the inner cover stays on. Find the reason first, then the same fuse again: 2 A slow.
4. For everything else, the inner cover's four screws. **The cells stay live** under the middle plate.

**To take it apart** go backwards. Before the middle plate comes off: switch off, fuse out. Then the cells out first, and only then any lead at the UPS. The cable tray comes off only when the servo adapter's two wires are out of the 5-way connectors.
