# Pod: order list and assembly order

**Candidate, not released. Please order nothing from this page yet. What to buy first is on its own page: `POD_BUY_FIRST.md`.** Made for the pod of commit 2164126. Lengths in mm.
Part numbers are examples. The column "a replacement must" says what counts; you find the shop.

## 1. What must happen before the real order

| Step | What | It releases |
| --- | --- | --- |
| 1 | Buy the parts of `POD_BUY_FIRST.md`, then the rest of group A; measure them (`POD_MEASUREMENTS.md`) | sizes in the CAD |
| 2 | Print `fit_test_block` and `fit_test_ring`; try inserts, screws, bearing, nut and pins in them | all fits |
| 3 | Power bench test (`HARDWARE.md` §4.2) | supply plan, fuse, torque limits |
| 4 | Cable test 1 and 2 (`CABLE_TEST.md`) | shell and lid |
| 5 | Cable test 3, on draft prints | tower, mast, yoke |
| 5b | Voice test (`VOICE_TEST.md`) | lid |
| 6 | Correct the CAD, run all checks again, export the files | the print order |

**Ready to print today: only the two fit test pieces.** All other parts still wait for a measurement.

## 2. Bought parts

### Group A: buy first, because their sizes or behaviour can change the design

| # | Part | Qty | Example | A replacement must |
| --- | --- | --- | --- | --- |
| A1 | Servo 12 V, for pan and tilt | 2, **first**. The arm's six come later in one order | Feetech STS3215-C018, 30 kg·cm, with its horns, screws and leads | have the same size, 1:345 gear, serial bus (TTL), metal round horns front and back |
| A2 | Servo adapter | 1 | Waveshare Bus Servo Adapter (A) | be this one: its holes and its terminal are in the design |
| A3 | Voice board with round microphone ring | 1 | Seeed reSpeaker Flex XVF3800, **circular, without XIAO** | be this one |
| A4 | USB hub | 1 | Tripp Lite U360-004-SLIM | fit in 107 × 32 × 10.5; two free sockets for Wi-Fi and voice board, at the places of the drawing; its own cable (about 300) and 5 V input in the other end; pass the back-feed test |
| A5 | 5 V converter for the display | 1 | Hobbywing UBEC-3A (2-6S), 43 × 17 × 7, with ready leads. | take 9 to 12.6 V, give 5 V at 1.5 A or more without a heat sink, and come with leads or screw terminals (no soldering). Its 5 V wires must be at least 110 long, VERIFY |
| A6 | HDMI cable, micro-HDMI to HDMI, thin, soft, round | 1 | 0.8 or 1 m | be at most 3 thick, both plugs straight; plugs within `CABLE_TEST.md`, row 1 |
| A7 | USB 3 cable, A to C, for the camera | 1 | 0.8 to 1 m | carry 5 Gbit/s, be about 4.5 thick or less, both plugs straight |
| A9 | USB-A to USB-C cable, for the voice board | 1 | 0.3 to 0.5 m, USB 2, thin | have a USB-A plug at most 34 long with the start of its bend, and a USB-C plug **angled to the side**, at most 15 out from the board. VERIFY both on the hub and on the board first |
| A10 | USB 2.0 extension, for Wi-Fi | 1 | 0.5 m | have 24 AWG power wires |
| A11 | USB cable to the rover's hub | 1 | with the rover | – |
| A12 | Charging lead on the rover, 5.5 × 2.1 plug to socket, and an angled adapter | 1 + 1 | with the rover; Delock 83290, 0.5 m, and Delock 80794 | be 0.5 m, 20 AWG or thicker, 3 A; the adapter turns the plug by 90° (`HARDWARE.md` §10) |

- **The hub's sockets** were placed from a photo of the maker. Measure them before the shelf is printed. The official Raspberry Pi USB 3 Hub (57 × 52 × 18) has its sockets on two opposite sides and does not fit.
- **Back-feed test for the hub:** hub on its own 5 V, its cable **not** in the Pi. Measure between the 5 V and ground contacts of its plug: below 0.5 V. Many hubs with an extra
  power input fail this. Then cover the 5 V contact of its plug with a narrow strip of polyimide tape, and measure again.
- **A5 has a jumper cap for 5 or 6 V.** Set 5 V, tape it over, and measure before the display is connected.

### Group B: the camera, when the Pi 5 passes its tests

| # | Part | Qty | Example | A replacement must |
| --- | --- | --- | --- | --- |
| B1 | Depth and colour camera | 1 | Orbbec Gemini 2 (your choice). Test it on the Pi 5 while it can be returned | – (another camera needs another adapter print) |

### Group C: small parts for power and signals, no soldering

| # | Part | Qty | Example | A replacement must |
| --- | --- | --- | --- | --- |
| C1 | Lead XH2.54, 2 contacts, to open ends, for the BAT socket (in `POD_BUY_FIRST.md`) | 1 | 22 AWG, about 150 | be ready crimped. Check which side is + with the meter |
| C2 | Lead XH2.54 to USB-C, for the Pi | 1 | the one that came with the UPS | carry 3 A or more |
| C3 | Fuse holder in the wire, with leads | 1 | for 5 × 20 fuses | be at most 32 × 12 × 12 |
| C4 | Fuse 5 × 20, 2 A, **slow** (T2A) | 5 | – | be slow |
| C5 | Lever connector, 5 wires | 2 | WAGO 221-415 | take 0.2 to 4 mm² |
| C6 | Lever connector, 2 wires | 3 | WAGO 221-412: 2 converter to the display's lead, 1 BAT lead to the fuse holder. 2 of the 3 are already in `POD_BUY_FIRST.md` | the same |
| C7 | Lead micro-USB plug to two open wires, for the display's power | 1 | 24 AWG or thicker, 0.8 m | carry 1.5 A; thin plug: at most 11.5 × 8, and 15 beyond the socket |
| C8 | Lead for the hub's 5 V: two header contacts (2.54) to a micro-USB plug | 1 | 22 AWG, about 200 | be ready crimped; the plug at most 21 out from the socket |
| C9 | Servo leads, 3 wires, 5264 plugs | 1 + 1 | from one set of 3 × 300 and 3 × 900, Waveshare SR-Cable-5264-3PIN-MIX-6PCS, which also serves the arm: 300 (adapter to pan) and 900 (to tilt) | be ready crimped, same pin order at both ends; 200 and 400 would do, but 200 leaves only about 50 to plug in the pan servo |
| C10 | Jumper wires, socket to socket | 6 | about 200 and 300 | – |
| C11 | 1 kΩ resistor in a jumper wire | 1 | a jumper with resistor, or a resistor in a lever connector | – |
| C12 | USB-C power meter, 5 A | 1 | for the bench test | show volts and amps |

### Group D: mechanical parts

| # | Part | Qty | A replacement must |
| --- | --- | --- | --- |
| D1 | Ball bearing 6808-2RS, 40 × 52 × 7 | 2 | have rubber seals |
| D2 | Steel locating pins, Ø6 × 12 and Ø5 × 12 | 1 + 1 | be ground to size (h6 or m6) |
| D3 | Brass inserts for heat: M3 / M2.5 / M4 | 55 / 16 / 4 (buy 70 / 20 / 6) | have the hole size of the fit test. M3 count without the 2 of `arm_nut_frame`, which belongs to the rover |
| D4 | M2.5 standoff, male-female: 6 body + 6 thread / 25 body + 6 thread | 4 / 4 | 6 + 6 for the Pi, 25 + 6 for the UPS |
| D5 | M4 nut | 4 | – |
| D6 | M3 nut, steel | 2 | – |
| D7 | M2.5 washer, 0.3 thick | 8 | – |
| D8 | M3 shims 0.1 and 0.2 thick, and washers | 1 set | fill 0.5 under the pan servo's tray |
| D9 | M3 soft washer, 0.5 thick | 6 | nylon or similar |
| D10 | For the microphone head: foam rings 10 / 4 × 4 and acoustic mesh 8 across, 4 each; soft foam rings 7.5 / 3.2, 3; soft rubber pad 12 × 2.5, 1; soft black hook-and-loop tape with glue, both sides together about 2.5 thick, 20 × 20; thin cord, 0.2 m; M3 × 12 set screws, 2 | 1 set | foam with closed cells, sizes in `cad/params.py`, `POD_HARDWARE` |
| D11 | Foam tape 1 thick, and foam 2 to 5 thick, both with closed cells | 1 roll + 1 piece | – |
| D12 | Hook-and-loop strap, 10 and 12 to 15 wide | 1 roll each | – |
| D13 | Cable ties, at most 3.5 wide | 20 | – |
| D14 | Black braided sleeve, open along its side, for a bundle of 11 | 1 m | be soft. It ends in `display_cable_cover` |
| D15 | Black cloth tape, 10 wide | 1 roll | – (a tab to lift `pod_cover_door`; round the wire in front of the fuse) |
| D16 | Stick-on cable clips, black, for a cable of 6 | 3 | with the rover: they hold the pod's charging lead under the upper plate |

**Screws** (steel; buy about a fifth more):

| Screw | Head | Qty | Where |
| --- | --- | --- | --- |
| M2 × 6 | self-tapping, VERIFY | 12 | both servos 8, servo adapter 4 |
| M2.5 × 5 | pan | 4 | display's ears |
| M2.5 × 6 | pan | 5 | inner cover 4, middle plate to its post 1 |
| M2.5 × 6 | flat | 7 | Pi, from below 4, microphone head 3 |
| M2.5 × 8 | pan | 4 | middle plate and cable tray, on the UPS standoffs |
| M3 × 6 | socket | 20 | pan horn 4, yoke 8, speaker 4, voice board 4 |
| M3 × 6 | servo centre screw, comes with the servo, VERIFY | 2 | horns |
| M3 × 8 | socket | 5 | cable cover 2, camera 2 (VERIFY depth), charging cap 1 (on the rover only) |
| M3 × 8 | flat | 8 | hub holder 2, camera adapter 4, lid collar 2 |
| M3 × 10 | socket | 16 | pan tray 4, mast 4, Wi-Fi bracket 4, camera rail 4 |
| M3 × 10 | flat | 14 | coupler 3, housing's back 6, lid 5 |
| M3 × 12 | socket | 4 | tower to lid |
| M3 × 16 | socket | 2 | Wi-Fi post |
| M4 × 10 | socket | 4 | yoke to the display |
| M4 × 16 | knurled thumb screw, with spring washer | 4 | pod to the rover |

### You own already

Raspberry Pi 5 with cooler, M.2 board and SSD; 7 inch display; UPS Module 3S with jack, switch and charger; three 35E cells; speaker; Wi-Fi adapter CF-922AC; the Pi's own supply;
meter UT33D. The INMP441 and MAX98357A are for sound tests on the desk only.

## 3. Printed parts

PETG, layer 0.2. Print side, supports, walls and infill per part: `cad/export_parts.py` prints them, and they go to the service with the files. Largest part: 184 long.

| Part | Qty | Size | Still waits for |
| --- | --- | --- | --- |
| `fit_test_block`, `fit_test_ring` | 1 + 1 | 89 × 62 × 14; Ø40 × 10 | **nothing: first order** |
| `pod_base_shell` | 1 | 160 × 184 × 66 | Pi and UPS check, speaker holes, voice board, hub, converter, cables, fits |
| `pod_base_lid` | 1 | 160 × 184 × 10 | Pi and UPS check, voice board, cables, fits |
| `pod_middle_plate`, `pod_cable_tray` | 1 + 1 | 119 × 165 × 12; 94 × 98 × 20 | Pi and UPS check, voice board, cables, fits |
| `pod_inner_cover`, `pod_cover_door` | 1 + 1 | 153 × 177 × 2; 22 × 55 × 2 | voice board, fits |
| `pod_hub_holder` | 1 | 15 × 96 × 36 | hub, fits |
| `pod_lid_collar` | 1 | 30 × 49 × 6 | cables, fits |
| `mic_head_top`, `mic_head_floor` | 1 + 1 | Ø80 × 13; Ø76 × 4 | voice board and ring, voice test, fits |
| `pod_charge_cap` | 1 | 50 × 20 × 26 | jack and angled adapter; needed on the rover only |
| `pan_tower`, `pan_tray`, `pan_hub`, `pan_spacer`, `pan_coupler` | 1 each | up to 80 × 80 × 82 | servo, cables, fits |
| `display_mast`, `vesa_bracket` | 1 + 1 | 71 × 56 × 131; 90 × 90 × 35 | servo, cables, weights, fits |
| `cable_bar` | 2 | 17 × 23 × 3 | cables, fits |
| `display_housing`, `display_housing_back`, `display_cable_cover` | 1 each | 132 × 185 × 22; 132 × 177 × 7; 29 × 82 × 27 | display with calipers, cables, fits |
| `display_top_rail`, `display_camera_adapter` | 1 + 1 | 19 × 132 × 8; 32 × 78 × 23 | camera, cables, fits |
| `wifi_mast_bracket`, `wifi_mast_post` | 1 + 1 | 63 × 51 × 58; 25 × 164 × 47 | Wi-Fi adapter, fits |

`arm_nut_frame` belongs to the rover's order. **Ask the service:** can they press in the inserts? If not, you need a heated tip for them. That is not soldering, but it is the same tool.

## 4. Assembly order

**Before you start:** all electronics have passed the bench test, both servos have their numbers (pan 8, tilt 7), their torque limits and their middle position, and the UPS has no cells in it.
Tools: hex keys 2, 2.5 and 3, small cross-head screwdriver, tweezers, meter.

**The idea:** first everything inside the pod, with the four cables to the display sticking out at the top. Then the lid over them. The display comes last, so nobody has to hold it while the pod is open.

**A. Shell**

1. Press in all inserts. The two set screws for the microphone head go into the lid with a drop of glue, 5 above it. Glue the four M4 nuts into the corner posts. Let it dry.
2. Speaker with its foam ring to the front wall.
3. `wifi_mast_bracket` from outside.
4. Servo adapter, jumper in position A. Both servo leads into its sockets: the short one for pan, the long one for tilt.
5. Pi stack with its four standoffs, screwed from below (`HARDWARE.md` §9.6). Plug in now, because their places get covered: HDMI in the socket away from USB-C, the Pi's supply lead, the gauge and data wires at the header, the camera cable in a **blue** USB socket.
6. UPS without cells on its four standoffs. Jack into the rear wall, switch into the left wall, both plugs into the UPS.
7. In the left rear corner the fuse holder and the two 5-way lever connectors, wires up, one 2-way connector for the BAT lead beside the UPS at the left wall. **Still no cells in the UPS.** Cut the BAT lead's red wire to about 65 from its plug and the holder's lead to about 60 (hold them in place first, then cut), wrap this piece in black cloth tape and tape it to the wall: it has no fuse in front of it (`HARDWARE.md` §4.2). Converter on its edge at the front, and the two other 2-way connectors at the front wall beside the Pi, wires up: join the converter's 5 V wires and the display's lead there now, later the hub's holder lies over them. All three stick on foam tape. BAT lead, converter, servo adapter and voice board wires into the levers, + and − apart. Leave the fuse out.
8. **Check with the meter, no cells yet:** no connection between + and − on the BAT lead and on both 5 V leads.
9. Switch off. Put the cells in, the right way round. Switch on, measure BAT and 5 V, switch off again.
10. `pod_cable_tray` over the servo adapter: the HDMI spare goes round its rib, the power wires into its channel. Then `pod_middle_plate` on top, four screws in the UPS standoffs and one in its post. **From here on the cells are covered.**
11. The camera cable's spare round the drum. The four cables side by side into their channel, one cable tie over them, ends up.
12. `pod_hub_holder` with two straps to the front wall, two screws. Then the voice board onto the middle plate, four screws.
13. Hub into its holder. Plug in: Wi-Fi in the side socket near the right end, voice board in the left end socket, the 5 V lead, then the hub's own cable at a **black** socket of the Pi. Wi-Fi cable into the slot of the right wall.
14. Voice board: 12 V wires (check + and −), speaker, USB-C, ribbon. The rover's USB cable down through the floor.
15. `pod_inner_cover` over the cables, the ribbon through its slot, four screws. Fold the ribbon once as drawn and hold it with tape. Stick a tab of black cloth tape on the small door. Fuse in, door closed.

**B. Pan and tilt, on the desk**

1. Tower: lower bearing, `pan_spacer`, upper bearing. `pan_hub` from above, `pan_coupler` from below: its three screws clamp the inner rings.
2. Pan servo into `pan_tray`, tray into the tower from below, with shims. Then from above, through the hub: four horn screws and the servo's centre screw. With the mast on, they are out of reach.
3. Tilt servo into the mast's cradle. Mast onto the hub.
4. Yoke onto both horns, eight screws, then the centre screw. Turn everything by hand from stop to stop.

**C. Lid onto the shell**

1. Lid upright behind the rear wall. Lead the plugs of the four cables, the pan servo's lead and the ribbon up through their slots, one after another.
2. Lower the lid, let no cable get trapped, five screws.
3. A second person holds the tower, with mast and yoke on it, beside the lid and turns it so that you see its open underside. Plug in the pan servo there, through the wide channel in `pan_tray`: its socket cannot be reached any more once the tower stands. A lead of 300 leaves about 150 to work with (from the CAD, VERIFY).
   Then the tower onto the two pins, the lead in its rear opening, four screws from above. Push the lead's spare back down through the slot.
4. `pod_lid_collar` round the cables, two screws.
5. Microphone head: ribbon up through the head's floor and into the ring's socket. Ring into the head between its foam, floor on with three screws. Tie head and lid with the cord, 40 free between the knots. Then press the head onto its tape: the two set screws in the lid only show the place.

**D. Display, on a soft cloth, then onto the pod**

1. Display into its housing, washers under the ears until the glass is level. Back on.
2. Camera rail, camera adapter, then the camera.
3. A second person holds the display. Back onto the yoke, four M4 screws.
4. The cables into the sleeve, over both `cable_bar`s at tower and mast. Free length 130 at the pan joint, 128 at the tilt joint. Plug in the tilt servo, HDMI, power and camera. The socket for touch stays empty.
5. One cable tie at the display's back, one round the sleeve's end, then the cable cover. **Turn and tilt to every end by hand before you tighten straps and ties.**

**E. First start**

1. Switch on. The servos must stay limp: no movement now. Look for picture, Wi-Fi, camera and voice board.
2. Only then switch the servos' torque on, as in the start sequence of `HARDWARE.md` §4.2.
3. Wi-Fi post with adapter, two screws. Wi-Fi cable strapped to it.

**F. On the rover:** first the angled adapter into the pod's jack and `pod_charge_cap` over it, one screw. Pod onto the plate, four thumb screws from below, by hand. Then its USB cable into the rover's hub, and the rover's charging lead up into the angled adapter.
On a table leave cap and adapter off: the charger goes straight into the jack.

**To open the pod later:** microphone head off by hand, five screws, tip the lid back while a second person holds the display (`HARDWARE.md` §9.6). For the fuse the small door is enough.
**To take it apart** go backwards. Shut the Pi down and switch off first. The cells stay live under the middle plate.

## 5. What still holds the release

- Hub: its real sockets and the back-feed test (A4). Converter: its real size and voltage (A5).
- All `VERIFY` sizes in `POD_MEASUREMENTS.md`, items 1, 3 to 8, 12 to 14 and 16.
- Bench test, cable test, voice test, fit test, and the answers of the print service (item 13).
- This assembly order was thought through on paper and against `check_pod.py`'s tool checks. Nobody has built it.
