# Pod measurements and part details needed

Nothing will be ordered until the design is final. This page has two lists: what to
measure now on parts you own, and what to check before printing. Details and
answers follow under the item numbers, which stay fixed and so are not always in order.
The rounds are in [`POD_DESIGN_LOG.md`](POD_DESIGN_LOG.md). Lengths are in mm, weights in
grams. Use calipers for anything under 150 mm.

Fill in the **Answer** lines, or reply in chat with the item number.

## Measure now: parts you own

| Item | Part | What we need |
| --- | --- | --- |
| 14 | Wi-Fi adapter, when it arrives | Length, width, thickness and weight, antennas folded and opened; length of the part below the antennas; where the USB plug is |
| 15 | Rover motor, coupling, ESP32 | Lengths and version, for the later rover work |
| 17 | Motor driver BTS7960 | Length, width, full height with its heat sink, holes, and which side the plugs are on |

## Check before printing

| Item | Part | What to check |
| --- | --- | --- |
| 1 | Two STS3215 servos | Horns, centre screw, case holes and plug |
| 3 | Camera on the display, when it arrives | Which end the USB-C socket is on, depth of its rear M3 threads, size, weight, cable and plug |
| 6 | Pi stack | Dry fit of the jumper wires in the pod's space, height of the SSD's post, length of the USB-C plug |
| 7 | UPS Module 3S | Nothing under the board sticks out more than 6; position of the 8-pin header |
| 7 | Charge jack and switch | Try both in a 3 thick test plate with holes of 8.2 and 12.2: is there a thread and nut, and do they hold? |
| 16 | Voice board, microphone ring, USB hub, after buying | Sizes, holes, plugs, height of the 12 V terminal |
| 12 | Display (owned) | With calipers: glass width and height, glass edge to hole centre on all four sides, hole spacing |
| 4 | Cables | Size of every plug, thickness, and the mock-up |
| 8 | Servo adapter | 42 × 33 board, holes 37 × 28 |
| 8 | Display's 5 V converter | At most 43 × 17 × 7, with 12 at each end for its leads; set to 5 V, measured before it is connected |
| 13 | Print service | Fit test with the real inserts, bearings and screws; pull test of one sideways insert |

## Round 1 (pan/tilt mast): answered, with one check left

### 1. Pan and tilt servos

- **Tell us:** the exact text on the label of each servo and its voltage. Please send
  a photo of the label, and one of the servo with every horn and screw that came with
  it. We need to know if there is a round horn for the back as well as the front.
- **Why:** the design needs two 12 V STS3215 servos. The small servos you own are far too
  weak for this display and are not used.
- **Blocks:** round 1.
- **Answer (2026-12-28):** Feetech STS3215, 12 V, 30 kg. The user sent a shop listing as
  an example, not a photo of a label. We take the body, horns and screw holes from the
  vendor drawing.
- **Still to check (`VERIFY`):** a photo of the real servos, to confirm the round horn on
  the back, the horn screw size, and the screws that hold the case. Also measure (a) the
  height and diameter of the head of the screw in the middle of the horn, and (b) where the
  servo's plug sits and how far it sticks out with the cable fitted.
- **Measure when they arrive:** (c) case thickness between the two flat faces (we use 32.0)
  and over both horns' outer faces with the rear horn pushed in (37.25); (d) the rear
  horn's thickness, and that it slides on its shaft end; (e) depth of the case's screw
  holes; (f) whether the horns are metal, as the drawing says.

### 2. Two decisions about the dock

- **Tell us:** (a) is it fine if the display is held by four screws, or do you need to
  lift it off quickly without tools? (b) must the arm also mount on top of the pod, for
  use on a table?
- **Why:** quick release needs a different dock. An arm on the pod has almost no margin
  against tipping when stretched out holding 250 g (our estimate), so it would need a
  wider foot or a clamp.
- **Answer (2026-12-28):** (a) the display is bolted on. (b) "The arm can be mount on the
  pod for table use." This replaces our earlier default of no arm on the pod.
- **Changed by the user (2026-12-29):** the arm never stands on the pod. On a table it is clamped to the table (`HARDWARE.md` §9.7).
- **What we did with it then:** the display and the arm share one set of four bolts and two
  pins on the lid, one at a time, and can be swapped with the lid on. The arm on a
  table needs a wider foot or a clamp.

## Needed to finish round 1

We can start with allowances, but the parts are not ready to print without these.

### 3. Cameras

- **Answer (2026-12-29):** one camera on the display for both depth and colour: **Orbbec Gemini 2**,
  the user's choice at about 234 US dollars, if we find a seller at that price. **Not ordered.**
- **From its datasheet (v1.7):** 90 × 25 × 30, each ± 0.5; 97 ± 3 g; two M3 threads 45 ± 0.3 apart in the
  rear face; USB-C with two M2 threads 15 apart for a locking plug; depth 91 × 66°, colour 86 × 55°;
  1.8 to 1.9 W on average, up to 6.5 W at peak, from a port of at least 1.5 A.
- **Scaled from the drawing (`VERIFY`):** the M3 threads are at half the height, the finned part
  is 69.8 wide, and the socket is 5 ahead of the rear face.
- **Check on the real camera before printing its adapter:** the size, which end the socket is on
  (the datasheet's pictures disagree), how deep the M3 threads are, and the size of the plug.
- **Cheaper alternative:** Hiwonder "Gemini", 65.3 × 22.5 × 13, two holes of 2.0 at 60 apart. It
  needs only another adapter.
- **Earlier choices, dropped:** Camera Module 3 (its 500 ribbon is too short), then Waveshare
  OV5640 (B) beside a separate depth camera.
- **Bought later:** when the robot is ready to drive, and only after the USB power test
  (`HARDWARE.md` §4.2).
- **Wrist camera:** round 5.

### 4. Cable plugs

For each cable you will really use: USB-C power (UPS to Pi), micro-HDMI at the Pi,
HDMI at the display, both micro-USB plugs at the display, and each camera cable.

- **Measure:** (a) plug width × thickness; (b) length from the socket face to the
  point where the cable can start to bend; (c) cable diameter; (d) total length.
  Say whether the plug is straight or angled.
- **Why:** the biggest plug sets the size of the cable slot in the lid. The
  Pi's power and HDMI sockets are 12 mm from a solid wall, and the display's sockets
  face a solid wall.
- **Blocks:** rounds 2 and 3, and the final cable slot in round 1. If you have not
  bought cables yet, tell us and we will specify them.
- **Answer (2026-12-29):** HDMI will be a thin, soft, **round** cable, about 2.5 thick. It replaces the flat ribbon. The other cables are not chosen.
- **HDMI plugs, with their sleeves:** at the display a straight full-size plug, at most 22 × 12, and 28 long beyond the socket. At the Pi a straight micro-HDMI plug, at
  most 18 × 10 and 30 long, in the socket away from USB-C. Angled plugs do not fit.
- **HDMI length:** the route needs about 621, plus 40 for opening the lid. 800 fits with one turn in `pod_cable_tray`, 1000 with two.
- **Camera cable (USB 3, A to C), not chosen:** the route needs about 590, the 40 for opening the lid included. 0.8 to 1 m fits. We draw it 4.5 thick with a smallest bend of 12 and a
  plug of 16 × 7 × 27, only as examples (`VERIFY`; EFB cable below). It bends at both joints, so choose
  a thin, flexible one, with a straight plug at the camera.
- **Next step:** the shopping list and the test steps are in [`CABLE_TEST.md`](CABLE_TEST.md). Order nothing before
  you have read it. Please measure each cable's thickness
  and each plug.

### 5. Weights

- **Measure:** the display without cables, and each of the two top cameras, on a
  kitchen scale (±5 g).
- **Why:** they set how easily the pod tips and the load on the tilt servo.
- **Blocks:** the final display position in round 1. We can start with an allowance.
- **Answer (2026-12-28), display:** 230 g without cables, weighed twice by the user. The
  shop's 397 g is probably with its packaging. Loads are still calculated with 397 g, to
  stay on the safe side.
- **Answer, cameras:** open until item 3 is chosen.

## Needed to order the round 2 parts (pod shell and lid)

### 6. Raspberry Pi stack

- **Answer (2026-12-28):** the M.2 board sits on top of the Pi on four brass spacers, with
  the cooler between them. The stack is about 90 × 58 × 30. That matches the drawings: 85
  plus 3 for the USB sockets and 1.8 for the SD slot, and 56.5 plus the HDMI sockets.
- **Answer (2026-12-29):** (a) the spacers are about 17. (b) Ordinary jumper plugs go on the
  inner row of the header with the M.2 board on. They are the plan; a low strip with soldered
  wires is the fallback.
- **Answer (photo, 2026-12-29):** about ten jumper wires are plugged in, on both rows of the header, with
  the M.2 board on. So the plugs fit.
- **Checked against the photo** (sizes read from it are rough, `VERIFY`). Nothing clashes:

| In the photo | In the CAD |
| --- | --- |
| Wires leave past the Pi's long edge, some arch over the M.2 board | 7.9 wide from the M.2 board to the pod's wall, 3 of it past the Pi's edge, 51 long. Above the boards 20 up to the microphone cover |
| Round opening over the cooler's fan, about 20 | The microphone cover is 20 above the boards. The cable tray does not cover it. The right wall's air slots open 460 mm² above the board; the opening is 314 mm² |
| SSD held by a post and screw at the USB end | 22.8 free above the board there, no rib. The post's height cannot be read from above |
| Straight USB-C plug, its thick part about 14 beyond the M.2 board | 32 kept free for the plug and the start of its cable |
| 3-pin 5V/5V/GND socket beside the header | in the same place within about 2; the pod does not use it |

- **Check before printing:**
  1. Stand a flat board 3 from the Pi's edge at the header, and hold another 14 above the M.2 board. Do
     all wires fit between them without pulling on a plug?
  2. Tie the wires so that none hangs over the fan's opening.
  3. Measure from the top of the M.2 board to the top of the SSD's post and screw. Limit: 20.
  4. Measure the USB-C plug from the Pi's edge to where its cable bends freely. Limit: 32.
- **Room left:** the stack ends about 36 above the pod's underside and the microphone cover starts at 56.

### 7. UPS Module 3S

- **Answer (2026-12-28):** 93 × 60 × 24 without the acrylic panels, 32 with them. The panels
  come off and the board is held by standoffs in its own holes. You own one; the full
  robot needs two (pod and rover).
- **Answer (2026-12-29), by hand, without wires:** push switch: body 12, front rim 14, 16 long
  behind the rim. Charge jack: body 8, front rim 10, 8 long behind the rim. The holes are now
  12.2 and 8.2.
- **Not known:** whether either has a thread and nut. Waveshare's photo shows a nut on both. The
  plate is 3 thick, and 2 behind the jack, so 6 of the jack's 8 is left for its nut.
- **Check before printing:** try both parts in a small 3 thick test plate, with the jack's hole
  thinned to 2. Also check that nothing under the UPS board sticks out more than 6, and where the
  8-pin header sits (`VERIFY`: scaled from a photo).
- **Blocks:** ordering the shell and the jack plate.

### 8. What is inside the pod

- **Answer (2026-12-28):** the speaker is 31 × 70 × 16.65 (shop drawing; yours measures 30
  wide). The servo
  adapter is not bought yet. The INMP441 microphone and the MAX98357A amp are for tests on the desk only and have no place in the pod.
- **Answer, speaker (user, by hand):** holes 25 × 64 to 65 apart. The design uses 64.5 × 25.0,
  which fits both ends of that range.
- **Blocks:** ordering the shell.

### 9. May the pod get bigger?

- **Why:** the Pi's side plugs, the UPS leads and air vents need room that a
  160 × 184 × 56 pod may not have.
- **Answer:** round 2 fitted everything in 160 × 184 × 56. Since round 6 the pod is 70 high, for the voice board and the USB hub. Length and width stay.

### 14. USB Wi-Fi adapter

- **Tell us:** it is required, because the Pi's own Wi-Fi is too weak with the hardware
  attached (your test).
- **Measure now:** length, width and thickness, with the antennas folded and opened, and
  which end the USB plug is on.
- **Why:** the published sizes disagree: 136 × 42 × 12 and 79 × 37 × 11. We take 136 as the
  length with the antennas up, and 79 as the part below them, where the straps go.
- **Blocks:** `wifi_mast_bracket` and `wifi_mast_post`, not the shell.
- **Answer:**

### 16. Voice board, microphone ring and USB hub

Not bought. All sizes in the CAD come from the maker's drawings, or are an allowance.

- **Voice board and ring (reSpeaker Flex XVF3800, circular), when they arrive. First of all (b): the head is not printed before the ring's socket is measured.** (a) main board: length, width, hole spacing (62.5 × 44.2), the highest part, and the
  height of the 12 V screw terminal (17 is free above the board there); (b) both ribbon sockets: which edge they face, which way the contacts face, height. On the ring we expect the socket opposite the single screw hole, about 32 from the middle, opening outward (read from a photo); (c) ring: outside, inside,
  thickness with its parts (3.0), the three screw holes, the four sound holes (22.0 from the middle, both ways); (d) ribbon: length (200), width (about 13), thickness, length of its stiff ends; (e) how far each plug sticks out.
- **USB hub (Tripp Lite U360-004-SLIM), when it arrives:** length, width, height (at most 107 × 32 × 10.5); middle of the three side sockets, from the end with the cable (22, 47 and 73 were read
  from a photo); length of its cable (300; 269 needed); how stiff the cable is, as it must turn within 29; and how far the micro-USB plug sticks out (at most 21, plus its bend).
- **Blocks:** ordering the shell, the lid, `pod_middle_plate`, `pod_inner_cover`, `pod_hub_holder` and the microphone head.

## Needed for round 3 (display housing)

### 12. Display check

- **Answer (2026-12-28):** the glass is about 165 × 100, measured by hand. The user thinks
  the vendor's 164.2 × 99.0 is right, so the design uses that, and 165 × 100 fits too. From
  the glass edge to the nearest hole centre is around 5. The picture comes on by itself
  when power is connected, so the Power button is not needed.
- **Sockets, from behind, left edge, top to bottom:** HDMI, touch, power, earphone, VGA. The
  VGA socket has a mini HDMI shape and is not used. The housing covers it and the earphone
  socket, and the back is marked "HDMI", "USB" (touch) and "5V" (power) beside the others.
- **Check with calipers before ordering `display_housing`, its back and the cable cover:**
  - glass width and height; the bezel opening is 166.6 × 101.4;
  - from each of the four glass edges to the centre of the nearest hole. The design expects
    3.7 left and right, 6.4 at the top and 9.6 at the bottom. The vendor's photo suggests the
    glass sits up to 0.75 off that, which still fits;
  - hole spacing, both ways (156.9 × 114.96);
  - the straight HDMI plug with its sleeve: length, width and thickness, and how far it
    stands out of the socket (limits: 22 × 12, 28 beyond the socket);
  - the two micro-USB plugs: how far each sticks out of its socket with its cable bent. No
    plug is chosen yet. We leave 11.5 × 8, and 15 beyond the socket.

## Needed for round 5 (rover, arm dock and upper plate)

### 11. Robot arm (on hold)

**ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.** Nothing here needs measuring now.

- **Answer:** not owned, and built last (after pod and rover). The design uses the official SO-ARM101 files.
- **Settled by those files (2026-12-30), nothing to measure:** the base's four holes (within 0.04 of ours; a 4.5 bolt leaves room for the printer), its thickness at the screws, and how far it sticks out. `arm_package.py` takes the files from one fixed version and checks them.
- **Measure when the parts are here:** (a) servo adapter: length, width, height, holes, and where its sockets are;
  (b) fuse holder with its cap, and the WAGO 221-412; (c) XT30 plug with its sleeve; (d) thickness of the printed base where our box clips on;
  (e) whether a servo plug and its bend fit in 21; (f) the wrist camera's board: size, hole spacing (27 or 28), and height of
  the parts and the plug behind it (we allow 9).
- **Measure on the built arm:** weight with servos, without supply (we expect 810 to 840 g; the CAD still uses 667 g); how far each joint turns with its cables on; the shoulder stop's test (`HARDWARE.md` 9.7).
- **Blocks:** printing `arm_adapter_box`, `arm_box_cover` and `arm_socket`. **Since the hold it blocks the upper plate and `arm_nut_frame` again:** their holes for the arm fit only the SO-ARM101.

### 15. Rover parts you own

Not needed for the pod. The CAD differs from the shop's data for these. The motor's length sets the track, and the track
decides how easily the robot tips sideways with the arm out (`POD_DESIGN_LOG.md`, round 5).

- **Measure now:** (a) motor: length from the gearbox face to the rear end, and how far the
  shaft sticks out; (b) coupling: total length, and how much of it goes into the wheel;
  (c) the version printed on the ESP32 module (N4, N16 or N16R8); (d) how many motor
  drivers you have.
- **Answer:**

### 17. Motor driver BTS7960

- **Measure now:** (a) board: length and width (shops list 50 × 50); (b) with the heat sink down: height of the heat sink, and full height with the plug on the pin header (shops list 32 to 43 without the plug); (c) the four holes: diameter,
  and spacing both ways; (d) where the screw terminals and the pin header are, and how far the plugs stick out.
- **Why:** only 60 is free between the plates, and 52 under the arm's nut frame. The heat sink can be live, so it needs plastic under it. The drawing takes heat sink 25, board 1.6, header with plug 17; at most 2 more fits. In front, the header must be at one end of the board.
- **Blocks:** the drivers' trays, not the plates' outline.
- **Answer:**

### 18. Rover parts, bought and measured

- **Measure when they arrive:** relays with their sockets, fuse holders, lever connectors, USB hub, battery pack, button, charging plug, dock pins. Sizes, holes, and room for plugs and wires.
- **Blocks:** their brackets in the chassis round.

## Needed before ordering prints

### 13. Print service

- **Tell us:** which service, if chosen, the process (FDM or other), its stated
  tolerance for PETG, and its maximum part size. Will it fit brass threaded inserts,
  or are you happy to press them in with a soldering iron? Also ask how strong their PETG
  is across the layers, in MPa: the posts that hold the pod down pull that way.
- **Blocks:** final hole clearances in every round, from round 1 on. Not needed to
  start.
- **Likely service (2026-12-28), not final:** 3Dmeo, Ho Chi Minh City: FDM, PETG, up to
  400 × 400 × 400, layers of 0.1, 0.2 or 0.3, infill 10 to 100 %. Their normal wall of 1.2 is
  too thin for these parts, so each order must carry the settings that
  `cad/export_parts.py` prints. They publish no tolerance, no strength across the layers and
  nothing about inserts.
- **First order:** `fit_test_block` and `fit_test_ring`. Try them with a real 6808-2RS
  bearing, the inserts, the screws, an M4 nut and the two pins, then tell us which are too
  tight or too loose.
- **Pull test:** `fit_test_block` has one M3 insert in its end face, like the Wi-Fi mast's. Hang
  about 15 kg from a screw in it. We estimate a pull of up to 140 N and found no figure to
  compare with.
- **Answer:**

## Answered

### 10. Upper aluminium plate

- **Asked:** has it been cut?
- **Answer (2026-12-28):** no. Nothing has been laser cut or printed yet, so its
  holes can change to suit the pod. Please do not cut it until round 5 is done.

## Already found in vendor drawings

You do not need to measure these.

| Part | Values | Source |
| --- | --- | --- |
| Raspberry Pi 5 | 85 × 56; holes 58 × 49, Ø2.7, 3.5 from the edges; USB sockets overhang 3 | [Mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf) |
| Pi 5 Active Cooler | 63.5 × 42.5 × 13.7 (height includes the pins); maker asks for a well ventilated case | [Product brief](https://datasheets.raspberrypi.com/cooling/raspberry-pi-active-cooler-product-brief.pdf) |
| PCIe-to-M.2 Board (D) | 85 × 56.5; holes 58 × 49; SSD post overhangs 3 | [Drawing](https://www.waveshare.com/img/devkit/accBoard/PCIe-TO-M.2-Board-D/PCIe-TO-M.2-Board-D-details-size.jpg) |
| UPS Module 3S | 93 × 60; holes 86 × 46, Ø3.0 (3.1 in the STEP); holder and board 23.1 high, without the parts underneath | [Drawing](https://www.waveshare.com/img/devkit/accBoard/UPS-Module-3S/UPS-Module-3S-details-size.jpg), [STEP](https://files.waveshare.com/upload/3/38/UPS_Module_3Sstep.zip) |
| UPS connectors | four XH2.54 sockets on one short end; battery output 2 A; jack and switch on ~15 cm leads | [Wiki](https://www.waveshare.com/wiki/UPS_Module_3S), [product page](https://www.waveshare.com/ups-module-3s.htm) |
| 7inch HDMI LCD (H) | outline 164.9 × 124.27; holes 156.9 × 114.96, Ø3.2 in the STEP; glass 164.2 × 99.0 in the STEP (caliper check in item 12); 6.88 thick, 13.8 with the HDMI socket | [Drawing](https://www.waveshare.com/img/devkit/LCD/7HP/Exterior-Size.jpg), [STEP](https://files.waveshare.com/upload/9/9b/7inch_HDMI_LCD_%28H%29_drawing.zip), [wiki FAQ](https://www.waveshare.com/wiki/7inch_HDMI_LCD_(H)) |
| Bus Servo Adapter (A) | 42 × 33; holes 37 × 28, Ø2.5; 14.6 high (STEP) | [Product page](https://www.waveshare.com/bus-servo-adapter-a.htm), [STEP](https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)_3D.zip) |
| ST3215 / STS3215 servo | 45.22 × 24.72 × 35 (37.25 over both horns); shaft 10.11 from one end; horn Ø19.95 with 4 holes on a 14 mm circle; case holes 20.5 × 24.45 on one face, 20.5 × 20.7 on the other. 12 V 30 kg version: 55 g, rated torque 10 kg·cm at 900 mA, stall 30 kg·cm at 2.7 A | [2D drawing](https://files.waveshare.com/upload/0/08/ST3215-2D.zip), [Feetech's specification ST-3215-C018](https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772519923113075854851.pdf) |
| SO-101 arm base | about 110.9 × 87 × 72 overall | [Base_SO101.step](https://github.com/TheRobotStudio/SO-ARM100/blob/main/STEP/SO101/Base_SO101.step) |
| Mini speaker 3 W 8 Ω | 31 × 70 × 16.65, body behind the ears 66 long; ears 1.7 thick, 2.7 from the front to their back; four holes Ø4.2; lead 300 with PH2.0 plug | [Shop page and drawing](https://hshop.vn/loa-mini-speaker-3w-8ohm) |
| MAX98357A amp, electrical | 1.4 W into 8 Ω at 5 V (1 % distortion), 92 % efficient; SD pin: right channel from 0.77 to 1.4 V, left above that, mix from 0.16 to 0.77 V | [Datasheet](https://www.makerguides.com/wp-content/uploads/2026/01/Datasheet_MAX98357A.pdf) |
| Bus Servo Adapter (A), electrical | logic at 3.3 V; UART with the jumper in position A | [Schematic](https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)-Sch.pdf), [wiring](https://docs.waveshare.com/Bus_Servo_Adapter_A/Product-Wiring-Example) |
| Bus Servo Adapter (A), power | round 5.5 × 2.1 power jack and a screw terminal, either one | [Product page](https://www.waveshare.com/bus-servo-adapter-a.htm) |
| Orbbec Gemini 2 | see item 3 | [Datasheet v1.7](https://files.seeedstudio.com/products/Orbbec/Orbbec_Gemini_2_Series_Datasheet_V1.7_20240316.pdf) |
| USB 3 cable, A to C, 1.0 m, EFB EBUSBC-USBC5GAK.1 (example) | 4.5 thick, smallest bend 12; one plug is angled | [Product page](https://www.efb-elektronik.de/en/detail/8fda9c264b064e1c8be39c2a7a8efe5d), read as a summary, not checked word for word |
| Flexible USB 3 cable, A to C, L-com U3A00015 (example) | 4.2 thick, 26 AWG power wires, at least 10,000 bends, bend radius not given; 0.75 and 1.0 m | [Product page and drawing](https://l-com.com/usb-usb-30-high-flex-type-a-male-to-type-c-male-cable-1m) |
| 5-way lever connector, WAGO 221-415 | 30 × 8.4 × 18.6; strip 11 | data sheet, read only as a search extract |
| Lexar 2280 SSD | 22 × 80 (the 2280 format); thickness not published by the shop | [Shop page](https://hshop.vn/o-cung-ssd-m-2-2280-nvme-pcie-lexar-raspberry-pi-jetson-nano) |
| Pi 5 USB supply | 1.6 A for all ports with a 5 A supply or `usb_max_current_enable=1`, else 600 mA | [White paper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf) |

The cooler you own is not the Raspberry Pi one in this table. The shop gives no size for
it. It fits under your M.2 board, so it fits in the pod.
