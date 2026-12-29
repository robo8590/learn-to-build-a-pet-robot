# Pod: order list and assembly order

**Candidate, not released. Please order nothing from this page yet.** Made for the pod of commit 39b45d2 with the longer hub shelf after it. Lengths in mm.
Part numbers are examples. The column "a replacement must" says what counts; you find the shop.

## 1. What must happen before the real order

| Step | What | It releases |
| --- | --- | --- |
| 1 | Buy group A, measure the parts (`POD_MEASUREMENTS.md`) | sizes in the CAD |
| 2 | Print `fit_test_block` and `fit_test_ring`; try inserts, screws, bearing, nut and pins in them | all fits |
| 3 | Power bench test (`HARDWARE.md` §4.2) | supply plan, fuse, torque limits |
| 4 | Cable test 1 and 2 (`CABLE_TEST.md`) | shell and lid |
| 5 | Cable test 3, on draft prints | tower, mast, yoke |
| 6 | Correct the CAD, run all checks again, export the files | the print order |

**Ready to print today: only the two fit test pieces.** All other parts still wait for a measurement.

## 2. Bought parts

### Group A: buy first, because their sizes or behaviour can change the design

| # | Part | Qty | Example | A replacement must |
| --- | --- | --- | --- | --- |
| A1 | Servo 12 V, for pan and tilt | 2 | Feetech STS3215-C018, 30 kg·cm, with its horns, screws and leads | have the same size, 1:345 gear, serial bus (TTL), metal round horns front and back |
| A2 | Servo adapter | 1 | Waveshare Bus Servo Adapter (A) | be this one: its holes and its terminal are in the design |
| A3 | Voice board with round microphone ring | 1 | Seeed reSpeaker Flex XVF3800, **circular, without XIAO** | be this one |
| A4 | USB hub | 1 | Tripp Lite U360-004-SLIM | fit in 107 × 32 × 10.5; three sockets on one long side and one in the end; its own cable (about 300) and 5 V input in the other end; pass the back-feed test |
| A5 | 5 V converter for the display | 1 | Hobbywing UBEC-3A (2-6S), 43 × 17 × 7, with ready leads. | take 9 to 12.6 V, give 5 V at 1.5 A or more without a heat sink, and come with leads or screw terminals (no soldering) |
| A6 | HDMI cable, micro-HDMI to HDMI, thin, soft, round | 1 | 0.8 or 1 m | be at most 3 thick, both plugs straight; plugs within `CABLE_TEST.md`, row 1 |
| A7 | USB 3 cable, A to C, for the camera | 1 | 0.8 to 1 m | carry 5 Gbit/s, be about 4.5 thick or less, both plugs straight |
| A8 | USB-A to micro-USB cable **with data**, for touch | 1 | 1 m | have thin plugs: at most 11.5 × 8, and 15 beyond the socket |
| A9 | USB-A to USB-C cable, for the voice board | 1 | 0.3 to 0.5 m, USB 2, thin | have a USB-A plug **angled up or down** (not left or right), at most 18 wide and 25 out from the socket. In the hub, its cable must leave towards the hub's underside: sellers use "up" and "down" differently, so compare with the hub. USB-C plug: at most 25 with the start of its bend |
| A10 | USB 2.0 extension, for Wi-Fi | 1 | 0.5 m | have 24 AWG power wires |
| A11 | USB cable to the rover's hub | 1 | with the rover | – |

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
| C1 | Lead XH2.54, 2 contacts, to open ends, for the BAT socket | 1 | 22 AWG, about 150 | be ready crimped. Check which side is + with the meter |
| C2 | Lead XH2.54 to USB-C, for the Pi | 1 | the one that came with the UPS | carry 3 A or more |
| C3 | Fuse holder in the wire, with leads | 1 | for 5 × 20 fuses | be at most 32 × 12 × 12 |
| C4 | Fuse 5 × 20, 2 A, **slow** (T2A) | 5 | – | be slow |
| C5 | Lever connector, 5 wires | 2 | WAGO 221-415 | take 0.2 to 4 mm² |
| C6 | Lever connector, 2 wires | 2 | WAGO 221-412, converter to the display's lead | the same |
| C7 | Lead micro-USB plug to two open wires, for the display's power | 1 | 24 AWG or thicker, 0.8 m | carry 1.5 A; thin plug as A8 |
| C8 | Lead for the hub's 5 V: two header contacts (2.54) to a micro-USB plug | 1 | 22 AWG, about 200 | be ready crimped; the plug at most 21 out from the socket |
| C9 | Servo leads, 3 wires, 5264 plugs | 1 + 1 | about 200 (adapter to pan) and 400 (pan to tilt) | be ready crimped, same pin order at both ends |
| C10 | Jumper wires, socket to socket | 6 | about 200 and 300 | – |
| C11 | 1 kΩ resistor in a jumper wire | 1 | a jumper with resistor, or a resistor in a lever connector | – |
| C12 | USB-C power meter, 5 A | 1 | for the bench test | show volts and amps |

### Group D: mechanical parts

| # | Part | Qty | A replacement must |
| --- | --- | --- | --- |
| D1 | Ball bearing 6808-2RS, 40 × 52 × 7 | 2 | have rubber seals |
| D2 | Steel locating pins, Ø6 × 12 and Ø5 × 12 | 1 + 1 | be ground to size (h6 or m6) |
| D3 | Brass inserts for heat: M3 / M2.5 / M4 | 55 / 8 / 4 (buy 70 / 12 / 6) | have the hole size of the fit test. M3 count without the 2 of `arm_nut_frame`, which belongs to the rover |
| D4 | M2.5 standoff, male-female: 6 body + 6 thread / 25 body + 6 thread | 6 / 4 | 6 + 6: 4 for the Pi, 2 on the UPS cover. 25 + 6: 4 for the UPS |
| D5 | M4 nut | 4 | – |
| D6 | M3 nut, steel | 2 | – |
| D7 | M2.5 washer, 0.3 thick | 8 | – |
| D8 | M3 shims 0.1 and 0.2 thick, and washers | 1 set | fill 0.5 under the pan servo's tray |
| D9 | M3 soft washer, 0.5 thick | 6 | nylon or similar |
| D10 | Foam rings, O-rings 5 × 1.5, acoustic mesh 8 across | 4 each | foam with closed cells, sizes in `cad/params.py`, `POD_HARDWARE` |
| D11 | Foam tape 1 thick, closed cells | 1 roll | – |
| D12 | Hook-and-loop strap, 10 and 12 to 15 wide | 1 roll each | – |
| D13 | Cable ties, at most 3.5 wide | 20 | – |
| D14 | Black braided sleeve, open along its side, for a bundle of 11 | 1 m | be soft |

**Screws** (steel; buy about a fifth more):

| Screw | Head | Qty | Where |
| --- | --- | --- | --- |
| M2 × 6 | self-tapping, VERIFY | 12 | both servos 8, servo adapter 4 |
| M2.5 × 5 | pan | 4 | display's ears |
| M2.5 × 6 | pan | 2 | voice board's holder, on the short standoffs |
| M2.5 × 6 | flat | 4 | Pi, from below |
| M2.5 × 16 | pan | 2 | voice board's holder, tray and UPS cover |
| M3 × 6 | socket | 20 | pan horn 4, yoke 8, speaker 4, voice board 4 |
| M3 × 6 | servo centre screw, comes with the servo, VERIFY | 2 | horns |
| M3 × 8 | socket | 6 | cable cover 2, power panel 2, camera 2 (VERIFY depth) |
| M3 × 8 | flat | 6 | hub holder 2, camera adapter 4 |
| M3 × 10 | socket | 16 | pan tray 4, mast 4, Wi-Fi bracket 4, camera rail 4 |
| M3 × 10 | flat | 14 | coupler 3, housing's back 6, lid 5 |
| M3 × 12 | socket | 4 | tower to lid |
| M3 × 12 | flat | 3 | microphone cover |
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
| `pod_power_panel` | 1 | 58 × 42 × 3 | jack and switch, fits |
| `pod_ups_cover`, `pod_cable_tray` | 1 + 1 | 93 × 60 × 2; 113 × 53 × 12 | Pi and UPS check, cables, fits |
| `pod_mic_cover`, `pod_voice_holder`, `pod_hub_holder` | 1 each | Ø76 × 10; 94 × 64 × 5; 107 × 36 × 14 | voice board, hub, fits |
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

**A. Shell**

1. Press in all inserts. Glue the four M4 nuts into the corner posts. Let it dry.
2. Speaker with its foam ring to the front wall.
3. `wifi_mast_bracket` from outside.
4. Servo adapter, jumper in position A. Then converter and fuse holder on the floor.
5. UPS on its four standoffs. Jack and switch into `pod_power_panel`, panel on the left wall, both plugs into the UPS.
6. Pi stack with its four standoffs, screwed from below (`HARDWARE.md` §9.6).
7. Wires that end up under other parts: gauge, servo data, hub's 5 V lead at the header, Pi's supply lead, BAT lead with fuse and lever connectors. Leave the fuse out.
8. **Check with the meter, no cells yet:** no connection between + and − on the BAT lead and on both 5 V leads.
9. Switch off. Put the cells in, the right way round. Switch on, measure BAT and 5 V, switch off again. Now put the 2 A fuse in: later its place is hard to reach. Then `pod_ups_cover` with the two short standoffs.
10. Two straps through the slots of `pod_hub_holder`, then the holder to the front wall, still without the hub.

**B. Pan and tilt, on the desk**

1. Tower: lower bearing, `pan_spacer`, upper bearing. `pan_hub` from above, `pan_coupler` from below: its three screws clamp the inner rings.
2. Pan servo into `pan_tray`, tray into the tower from below, with shims. Then from above, through the hub: four horn screws and the servo's centre screw. With the mast on, they are out of reach.
3. Tilt servo into the mast's cradle. Mast onto the hub.
4. Yoke onto both horns, eight screws, then the centre screw. Turn everything by hand from stop to stop.

**C. Lid**

1. Underside: mesh, foam rings, microphone ring, `pod_mic_cover`. Plug the ribbon into the ring first, and close its opening with foam. Top: glue in the four O-rings.
2. Tower onto the two pins, four screws from above.

**D. Display, on a soft cloth**

1. Display into its housing, washers under the ears until the glass is level. Back on.
2. Camera rail, camera adapter, then the camera.
3. Back onto the yoke, four M4 screws. Plug in HDMI, touch, power and camera. Cable cover on.
4. Bundle the cables in the sleeve, over both `cable_bar`s. Free length 130 at the pan joint and 110 at the tilt joint. **Turn and tilt to every end before you tighten the straps.**

**E. Bring lid and shell together, two people: one holds the lid and the display all the time**

1. Lid upright behind the rear wall. Lead all plugs through the slot, one after another.
2. Plug in: HDMI and camera at the Pi, pan servo at its adapter, display power at the lever connectors. Lay the HDMI spare into `pod_cable_tray`; it is still loose.
3. `pod_voice_holder` on top: its two long screws also hold tray and UPS cover. Then the voice board on it.
4. Hub into its holder, its cable to the left, two straps. Plug in: touch at the end socket on the right, Wi-Fi in the side socket beside it, voice board in the side socket next to the hub's cable. The middle
   side socket stays empty. Hub's 5 V lead, then the hub's cable at a **black** socket of the Pi.
5. Voice board: 12 V wires (check + and −), speaker, USB-C, ribbon. The rover's USB cable down through the floor.
6. Lay the camera cable's spare in flat turns above the Pi's USB plugs. Nothing over the fan.
7. First start with the lid still open and held. The servos must stay limp: no movement now. Look for picture, touch, Wi-Fi, camera and voice board.
8. Lower the lid over the rear edge, let no cable get trapped, five screws. Only now switch the servos' torque on, as in the start sequence of `HARDWARE.md` §4.2.
9. Wi-Fi post with adapter, two screws. Wi-Fi cable strapped to it.

**F. On the rover:** pod onto the plate, four thumb screws from below, by hand. Then its one USB cable into the rover's hub.

**To take the pod apart again** go through E backwards. Shut the Pi down and switch off first. The cells stay live under their cover.
**The Pi comes out only after the hub and its holder** (two screws).

## 5. What still holds the release

- Hub: its real sockets and the back-feed test (A4). Converter: its real size and voltage (A5).
- All `VERIFY` sizes in `POD_MEASUREMENTS.md`, items 1, 3 to 8, 12 to 14 and 16.
- Bench test, cable test, fit test, and the answers of the print service (item 13).
- This assembly order was thought through on paper and against `check_pod.py`'s tool checks. Nobody has built it.
