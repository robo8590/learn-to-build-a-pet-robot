# Pod: the whole order list

**Candidate, not released. Please order nothing from this page yet. What to buy first is on its own page: [buy first](buy-first.md).** Made for the pod as it is in the CAD since round 13. Lengths in mm.
Part numbers are examples. The column "a replacement must" says what counts; you find the shop.

## What must happen before the real order

| Step | What | It releases |
| --- | --- | --- |
| 1 | Buy the parts of [buy first](buy-first.md), then the rest of group A; measure them ([measurements](details/measurements.md)) | sizes in the CAD |
| 2 | Print `fit_test_block` and `fit_test_ring`; try inserts, screws, bearing, nut and pins in them | all fits |
| 3 | Power bench test ([bench test](details/bench-test.md)) | supply plan, fuse, torque limits |
| 4 | Cable test 1 and 2 ([cable test](tests/cable-test.md)) | shell and lid |
| 5 | Cable test 3, on draft prints | tower, mast, yoke |
| 5b | Voice test ([voice test](tests/voice-test.md)) | lid |
| 6 | Correct the CAD, run all checks again, export the files | the print order |

**Ready to print today: only the two fit test pieces.** All other parts still wait for a measurement.

## Group A: buy first, because their sizes or behaviour can change the design

| # | Part | Qty | Example | A replacement must |
| --- | --- | --- | --- | --- |
| A1 | Servo 12 V, for pan and tilt | 2, **first** | Feetech STS3215-C018, 30 kg·cm, with its horns, screws and leads | have the same size, 1:345 gear, serial bus (TTL), metal round horns front and back |
| A2 | Servo adapter | 1 | Waveshare Bus Servo Adapter (A) | be this one: its holes and its terminal are in the design |
| A3 | Voice board with round microphone ring | 1 | Seeed reSpeaker Flex XVF3800, **circular, without XIAO** | be this one |
| A4 | USB hub | 1 | Tripp Lite U360-004-SLIM | fit in 107 × 32 × 10.5; two free sockets for Wi-Fi and voice board, at the places of the drawing; its own cable (about 300) and 5 V input in the other end; pass the back-feed test |
| A5 | 5 V converter for the display | 1 | Hobbywing UBEC-3A (2-6S), 43 × 17 × 7, with ready leads. | take 9 to 12.6 V, give 5 V at 1.5 A or more without a heat sink, and come with leads or screw terminals (no soldering). Its 5 V wires must be at least 110 long, VERIFY |
| A6 | HDMI cable, micro-HDMI to HDMI, thin, soft, round | 1 | 0.8 or 1 m | be at most 3 thick, both plugs straight; plugs within [cable test](tests/cable-test.md), row 1 |
| A7 | USB 3 cable, A to C, for the camera | 1 | 0.8 to 1 m | carry 5 Gbit/s, be about 4.5 thick or less, both plugs straight |
| A9 | USB-A to USB-C cable, for the voice board | 1 | 0.3 to 0.5 m, USB 2, thin | have a USB-A plug at most 34 long with the start of its bend, and a USB-C plug **angled to the side**, at most 15 out from the board. VERIFY both on the hub and on the board first |
| A10 | USB 2.0 extension, for Wi-Fi | 1 | 0.5 m | have 24 AWG power wires |
| A11 | USB cable to the rover's hub | 1 | with the rover | – |
| A12 | Charging lead on the rover, 5.5 × 2.1 plug to socket, and an angled adapter | 1 + 1 | with the rover; Delock 83290, 0.5 m, and Delock 80794 | be 0.5 m, 20 AWG or thicker, 3 A; the adapter turns the plug by 90° ([charging and dock](../rover/details/dock.md)) |

- **The hub's sockets** were placed from a photo of the maker. Measure them before the shelf is printed. The official Raspberry Pi USB 3 Hub (57 × 52 × 18) has its sockets on two opposite sides and does not fit.

**The USB hub (A4), proposed:**

- **The hub, proposed: Tripp Lite U360-004-SLIM** ([data sheet](https://assets.tripplite.com/product-pdfs/en/u360004slim.pdf)): four sockets, 107 × 32 × 10, own cable of about 300, and a micro-USB input for its own 5 V.
  A replacement must fit in 107 × 32 × 10.5, have its own 5 V input and the sockets in the same places. It is a USB 3 hub: **put it into a black socket of the Pi**, where it works as USB 2.
  Its lead: two crimped contacts on the UPS header, a micro-USB plug at the hub.
- **Back-feed test, before it is built in:** hub on its own 5 V, its cable not in the Pi. Between the 5 V and ground contacts of its plug there must be less than 0.5 V. Hubs of this kind may
  well fail. Then cover the plug's 5 V contact with a narrow strip of polyimide tape, and measure again. The data lines still work, as the hub has its own supply. VERIFY that the Pi
  still finds the hub with the tape on: some hubs only connect when they see 5 V from the computer.
- **Two of its four sockets are free.** A smaller hub will do if it has two sockets, its own 5 V input and passes the back-feed test.

- **A5 has a jumper cap for 5 or 6 V.** Set 5 V, tape it over, and measure before the display is connected.

## Group B: the camera, when the Pi 5 passes its tests

| # | Part | Qty | Example | A replacement must |
| --- | --- | --- | --- | --- |
| B1 | Depth and colour camera | 1 | Orbbec Gemini 2 (your choice). Test it on the Pi 5 while it can be returned | – (another camera needs another adapter print) |

## Group C: small parts for power and signals, no soldering

| # | Part | Qty | Example | A replacement must |
| --- | --- | --- | --- | --- |
| C1 | Lead XH2.54, 2 contacts, to open ends, for the BAT socket (in [buy first](buy-first.md)) | 1 | 22 AWG, about 150 | be ready crimped. Check which side is + with the meter |
| C2 | Lead XH2.54 to USB-C, for the Pi | 1 | the one that came with the UPS | carry 3 A or more |
| C3 | Fuse holder in the wire, with leads | 1 | for 5 × 20 fuses | be at most 32 × 12 × 12 |
| C4 | Fuse 5 × 20, 2 A, **slow** (T2A) | 5 | – | be slow |
| C5 | Lever connector, 5 wires | 2 | WAGO 221-415 | take 0.2 to 4 mm² |
| C6 | Lever connector, 2 wires | 3 | WAGO 221-412: 2 converter to the display's lead, 1 BAT lead to the fuse holder. 2 of the 3 are already in [buy first](buy-first.md) | the same |
| C7 | Lead micro-USB plug to two open wires, for the display's power | 1 | 24 AWG or thicker, 0.8 m | carry 1.5 A; thin plug: at most 11.5 × 8, and 15 beyond the socket |
| C8 | Lead for the hub's 5 V: two header contacts (2.54) to a micro-USB plug | 1 | 22 AWG, about 200 | be ready crimped; the plug at most 21 out from the socket |
| C9 | Servo leads, 3 wires, 5264 plugs | 1 + 1 | from one set of 3 × 300 and 3 × 900, Waveshare SR-Cable-5264-3PIN-MIX-6PCS: 300 (adapter to pan) and 900 (adapter straight to tilt, not through the pan servo) | be ready crimped, same pin order at both ends; 200 and 400 would do, but 200 leaves only about 50 to plug in the pan servo |
| C10 | Jumper wires, socket to socket | 8 | about 200 and 300. Two are for measuring at the UPS's pins | – |
| C11 | 1 kΩ resistor in a jumper wire | 1 | a jumper with resistor, or a resistor in a lever connector | – |
| C12 | USB-C power meter, 5 A | 1 | for the bench test | show volts and amps |
| C13 | Wire, red and black, **22 AWG**, stranded | 1 m each | from the two 5-way lever connectors to the servo adapter's screws and to the voice board's 12 V terminal | be 22 AWG (0.33 mm²) or a little thicker |
| C14 | Wire stripper for 20 to 24 AWG, and a small side cutter | 1 + 1 | the lever connectors need 11 mm of bare wire | – |
| C15 | USB load, ready-made, set to about 1.3 A at 5 V | 1 | bench test 3 | stand 10 W or more, and have a USB-A plug |
| C16 | Polyimide tape, narrow | 1 roll | for the hub's plug, if it fails the back-feed test | – |
| C17 | 1 kΩ resistor with bare legs | 1 | test of the charging jack | – |

## Group D: mechanical parts

| # | Part | Qty | A replacement must |
| --- | --- | --- | --- |
| D1 | Ball bearing 6808-2RS, 40 × 52 × 7 | 2 | have rubber seals |
| D2 | Steel locating pins, Ø6 × 12 and Ø5 × 12 | 1 + 1 | be ground to size (h6 or m6) |
| D3 | Brass inserts for heat: M3 / M2.5 / M4 | 55 / 16 / 4 (buy 70 / 20 / 6) | have the hole size of the fit test. At most 5 / 4 / 5 long |
| D4 | M2.5 standoff, male-female: 6 body + 6 thread / 25 body + 6 thread | 4 / 4 | 6 + 6 for the Pi, 25 + 6 for the UPS |
| D5 | M4 nut | 4 | – |
| D6 | M3 nut, steel | 2 | – |
| D7 | M2.5 washer, 0.3 thick | 8 | – |
| D8 | M3 shims 0.1 and 0.2 thick, and washers | 1 set | fill 0.5 under the pan servo's tray |
| D9 | Small foam wedge | 1 | hold the socket end of the Wi-Fi extension still in `wifi_mast_post`; can be cut from D11 |
| D10 | For the microphone head: foam rings 10 / 4 × 4 and acoustic mesh 8 across, 4 each; soft foam rings 7.5 / 3.2, 3; soft rubber pad 12 × 2.5, 1; soft black hook-and-loop tape with glue, both sides together about 2.5 thick, 20 × 20; thin cord, 0.2 m; M3 × 12 set screws, 2 | 1 set | foam with closed cells, sizes in `cad/pod/params/prints.py`, `POD_HARDWARE` |
| D11 | Foam tape 1 thick, and foam 2 to 5 thick, both with closed cells | 1 roll + 1 piece | – |
| D12 | Hook-and-loop strap, 10 and 12 to 15 wide | 1 roll each | – |
| D13 | Cable ties, at most 3.5 wide | 20 | – |
| D14 | Black braided sleeve, open along its side, for a bundle of 11 | 1 m | be soft. It ends in `display_cable_cover` |
| D15 | Black cloth tape, 10 wide | 1 roll | – (a tab to lift `pod_cover_door`; round the wire in front of the fuse) |
| D16 | Stick-on cable clips, black, for a cable of 6 | 3 | with the rover: they hold the pod's charging lead under the upper plate |

## Screws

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

## You own already

Raspberry Pi 5 with cooler, M.2 board and SSD; 7 inch display; UPS Module 3S with jack, switch and charger; three 35E cells; speaker (it is being chosen again: [pod](README.md), open points); Wi-Fi adapter CF-922AC; the Pi's own supply;
meter UT33D. The INMP441 and MAX98357A are for sound tests on the desk only.

- **Cooler:** aluminium, active (Hshop), between the Pi and the M.2 board. Not the Raspberry Pi model; the shop gives no size.
- **M.2 board:** Waveshare PCIe-to-M.2 (D), on top of the Pi on four brass spacers, with its own 40 mm cable. SSD: Lexar 2280, 250 GB NVMe, for the system and the ROS 2 workspace.
- **Display:** Waveshare 7inch HDMI LCD (H), no case (Hshop 14628).
- **Wi-Fi adapter** Comfast CF-922AC: required, the user found the Pi's own Wi-Fi too weak with the hardware attached.
