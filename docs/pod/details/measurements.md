# Pod: measurements

What must be measured before something is printed. The item numbers stay fixed. Lengths in mm, weights in grams. Use calipers for anything under 150. Reply in chat with the item number.

Sizes from makers' drawings, nothing to measure: [vendor data](vendor-data.md). The rover's items 15, 17 and 18: [rover open items](../../rover/open.md). The arm's item 11: [arm parts](../../arm/parts.md).

## Measure now: parts you own

| Item | Part | What | Blocks |
| --- | --- | --- | --- |
| 14 | Wi-Fi adapter | Length, width, thickness and weight, antennas folded and opened; length of the part below the antennas; which end the USB plug is on. The published sizes disagree: 136 × 42 × 12 and 79 × 37 × 11. We take 136 as the length with the antennas up, and 79 as the part below them, where the straps go | `wifi_mast_bracket`, `wifi_mast_post` |
| 12 | Display, with calipers | see below | `display_housing`, its back, the cable cover |
| 6 | Pi stack | see below | shell, lid, middle plate |
| 7 | UPS, jack and switch | see below | shell |

### 6. Raspberry Pi stack

Known (user, 2026-12-28 and 29): the stack is about 90 × 58 × 30, the brass spacers about 17. Ordinary jumper plugs fit on both rows of the header with the M.2 board on. If they did not, a low strip with soldered wires would be the fallback.

1. Stand a flat board 3 from the Pi's edge at the header, and hold another 14 above the M.2 board. Do all wires fit between them without pulling on a plug?
2. Tie the wires so that none hangs over the fan's opening.
3. Measure from the top of the M.2 board to the top of the SSD's post and screw. Limit: 20.
4. Measure the USB-C plug from the Pi's edge to where its cable bends freely. Limit: 32.

| Room in the CAD, checked against the user's photo (rough, `VERIFY`) | |
| --- | --- |
| Beside the header | 7.9 wide from the M.2 board to the pod's wall, 3 of it past the Pi's edge, 51 long |
| Above the boards | 20 up to the inner cover; 22.8 at the SSD's post, no rib there. The stack ends about 36 above the pod's underside, the inner cover starts at 57 |
| Over the fan's opening, about 20 wide, 314 mm² | the cable tray does not cover it. The right wall's air slots open 460 mm² above the board |
| 3-pin 5V/5V/GND socket beside the header | in the same place within about 2; the pod does not use it |

### 7. UPS Module 3S, jack and switch

Known: 93 × 60 × 24 without the acrylic panels, 32 with them; the panels come off, and standoffs hold the board in its own holes. By hand, without wires: push switch body 12, rim 14, 16 long behind the rim. Charge jack body 8, rim 10, 8 long behind the rim. The holes are 12.2 and 8.2.

- Try both parts in a 3 thick test plate: **is there a thread and nut, and do they hold?** Waveshare's photo shows a nut on both. In 3 thick, 5 of the jack's 8 are left for its nut.
- Does anything under the UPS board stick out more than 6? Where does the 8-pin header sit (scaled from a photo)?

### 12. Display

Known: the glass is about 165 × 100 by hand; the design uses the vendor's 164.2 × 99.0, and 165 × 100 fits too. The picture comes on by itself. Sockets from behind, left edge, top to bottom: HDMI, touch, power, earphone, VGA. The VGA socket has a mini HDMI shape and is not used. The housing covers it and the earphone socket, and the back is marked "HDMI", "USB" (touch) and "5V" (power).

- Glass width and height; the bezel opening is 166.6 × 101.4.
- From each of the four glass edges to the centre of the nearest hole. The design expects 3.7 left and right, 6.4 at the top, 9.6 at the bottom. The vendor's photo suggests up to 0.75 off that, which still fits.
- Hole spacing, both ways (156.9 × 114.96).

## Measure when it is bought

### 1. The two servos

- A photo of the label and of everything in the bag. Is there a round horn for the back too? Are both of metal, as the drawing says?
- Head of the screw in the middle of the horn: height, diameter, thread. Where the plug sits, and how far it sticks out with its lead.
- Case between the two flat faces (we use 32.0), and over both horns' outer faces with the rear horn pushed in (37.25). The rear horn's thickness, and that it slides on its shaft end. Depth of the case's screw holes.

### 3. The camera

Orbbec Gemini 2, the user's choice at about 234 US dollars, if we find a seller at that price. **Not ordered;** bought when the robot is ready to drive, and only after the USB power test ([bench test](bench-test.md)). It blocks only its adapter and the rail.

- **From its datasheet (v1.7):** 90 × 25 × 30, each ± 0.5; 97 ± 3 g; two M3 threads 45 ± 0.3 apart in the rear face; USB-C with two M2 threads 15 apart for a locking plug; depth 91 × 66°, colour 86 × 55°; 1.8 to 1.9 W on average, up to 6.5 W at peak, from a port of at least 1.5 A.
- **Scaled from the drawing (`VERIFY`):** the M3 threads are at half the height, the finned part is 69.8 wide, the socket is 5 ahead of the rear face.
- **Check:** size and weight, which end the socket is on (the datasheet's pictures disagree), how deep the M3 threads are, the size of the plug.
- **Cheaper alternative:** Hiwonder "Gemini", 65.3 × 22.5 × 13, two holes of 2.0 at 60 apart. It needs only another adapter.

### 4. Cables and plugs

For each cable: plug width × thickness; length from the socket's face to where the cable can bend; thickness; total length; straight or angled. The biggest plug sets the cable slot in the lid. **Order nothing before you have read the [cable test](../tests/cable-test.md).**

| Cable | Limits and lengths |
| --- | --- |
| HDMI, thin, soft, round, about 2.5 thick | at the display a straight full-size plug, at most 22 × 12, and 28 beyond the socket. At the Pi a straight micro-HDMI plug, at most 18 × 10 and 30 long, in the socket away from USB-C. Angled plugs do not fit. The route needs about 621, plus 40 for opening the lid: 800 fits with one turn in `pod_cable_tray`, 1000 with two |
| Camera, USB 3, A to C, not chosen | about 590, the 40 for the lid included; 0.8 to 1 m fits. Drawn 4.5 thick, smallest bend 12, plug 16 × 7 × 27, only as examples (`VERIFY`). It bends at both joints: thin, flexible, a straight plug at the camera |
| Display's power, micro-USB, not chosen | 11.5 × 8, and 15 beyond the socket. How far does it stick out with its cable bent? |
| USB-C power, UPS to Pi | limit 32, item 6 |

### 5. Weights

The display weighs 230 g without cables, weighed twice by the user. The shop's 397 g is probably with its packaging; loads are still calculated with 397 g, to stay on the safe side. Open: the camera with its adapter.

### 8. Servo adapter, converter, speaker

- **Servo adapter:** board 42 × 33, holes 37 × 28, height of its screw terminal.
- **Display's 5 V converter:** at most 43 × 17 × 7, with 12 at each end for its leads; set to 5 V, and measured before it is connected.
- **Speaker (owned):** 31 × 70 × 16.65 by the shop's drawing; yours measures 30 wide, its holes 25 × 64 to 65. The design uses 64.5 × 25.0, which fits both ends of that range.

### 16. Voice board, microphone ring and USB hub

**First of all the ring's ribbon socket: the head is not printed before it is measured.** Blocks shell, lid, `pod_middle_plate`, `pod_inner_cover`, `pod_hub_holder` and the microphone head.

- **Both ribbon sockets:** which edge they face, which way the contacts face, height. On the ring we expect it opposite the single screw hole, about 32 from the middle, opening outward (read from a photo).
- **Main board:** length, width, hole spacing (62.5 × 44.2), the highest part, height of the 12 V screw terminal (17 is free above the board there).
- **Ring:** outside, inside, thickness with its parts (3.0), the three screw holes, the four sound holes (22.0 from the middle, both ways).
- **Ribbon:** length (200), width (about 13), thickness, length of its stiff ends. How far each plug sticks out.
- **USB hub (Tripp Lite U360-004-SLIM):** length, width, height (at most 107 × 32 × 10.5); middle of the three side sockets, from the end with the cable (22, 47 and 73 were read from a photo); length of its cable (300; 269 needed), and how stiff it is, as it must turn within 29; how far the micro-USB plug sticks out (at most 21, plus its bend).

### 13. Print service

See [printed parts](../prints.md).
