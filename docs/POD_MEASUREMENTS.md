# Pod measurements and part details needed

What we need from you before the pod can be made, in the order that unblocks the
most work. Items 1–5 were answered in part on 2026-12-28, which is enough to start
round 1. The rest are grouped by the round that needs them. The rounds are in
[`POD_DESIGN_LOG.md`](POD_DESIGN_LOG.md). Item numbers stay fixed, so they are not
always in order. Lengths are in mm, weights in grams. Use calipers for anything under
150 mm. A photo with a ruler in frame helps where the shape matters.

Fill in the **Answer** lines, or reply in chat with the item number.

## Round 1 (pan/tilt mast): answered, with one check left

### 1. Pan and tilt servos

- **Tell us:** the exact text on the label of each servo and its voltage. Please send
  a photo of the label, and one of the servo with every horn and screw that came with
  it. We need to know if there is a round horn for the back as well as the front.
- **Why:** the CAD assumes two 12 V STS3215 servos, but `cad/README.md` still says
  MG90S, which is far too small for this display. If they are STS3215, we already
  have the drawing and you do not need to measure them.
- **Blocks:** round 1.
- **Answer (2026-12-28):** Feetech STS3215, 12 V, 30 kg. The user sent a shop listing as
  an example, not a photo of a label. We take the body, horns and screw holes from the
  vendor drawing.
- **Still to check (`VERIFY`):** a photo of the real servos, to confirm the round horn on
  the back, the horn screw size, and the screws that hold the case. Also measure (a) the
  height and diameter of the head of the screw in the middle of the horn, and (b) where the
  servo's plug sits and how far it sticks out with the cable fitted.

### 2. Two decisions about the dock

- **Tell us:** (a) is it fine if the display is held by four screws, or do you need to
  lift it off quickly without tools? (b) must the arm also mount on top of the pod, for
  use on a table?
- **Why:** quick release needs a different dock. An arm on the pod has almost no margin
  against tipping when stretched out holding 250 g (our estimate), so it would need a
  wider foot or a clamp.
- **Answer (2026-12-28):** (a) the display is bolted on. (b) "The arm can be mount on the
  pod for table use." This replaces our earlier default of no arm on the pod.
- **What we do with it:** the display and the arm share one set of four bolts and two
  pins on the lid, one at a time, and can be swapped with the lid on. The arm on a
  table needs a wider foot or a clamp.

## Needed to finish round 1

We can start with allowances, but the parts are not ready to print without these.

### 3. Cameras

- **Tell us:** brand and exact model of all three (depth, main RGB, wrist), and how
  each connects (USB-A, USB-C or ribbon cable).
- **Measure:** nothing yet. We will ask only if we cannot find a drawing.
- **Why:** the CAD uses made-up boxes. A RealSense D435 is 90 × 25 × 25 and a D405
  is 42 × 42 × 23; neither matches the modelled 95 × 37 × 25.
- **Blocks:** round 4 (top cameras) and round 5 (wrist camera). Round 1 can start with
  an allowance.
- **Answer (2026-12-28), main RGB:** settled: Waveshare OV5640 (B), USB, autofocus, board
  9 × 62, 1080p at 30 fps. It turns with the display. The user's rule was Camera Module 3
  if its 500 ribbon works, otherwise this one. Our route estimate needs about 475 to 555
  depending on where the camera sits, which leaves too little spare, so Camera Module 3 is
  dropped.
- **Still needed for round 4 (`VERIFY`):** its depth, mounting holes, lens position, plug
  and cable.
- **Answer, depth and wrist:** none chosen yet. Round 1 uses a marked allowance of 135 g
  for the two top cameras.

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
- **Answer (2026-12-28):** HDMI will be an FPV-style flat ribbon with small end boards;
  the listing offers lengths up to 80 cm. The other cables are not chosen; they must be
  available to buy in Vietnam.
- **Next step:** buy one 80 cm ribbon and the other display cables for the mock-up
  described in round 1 of the design log. Please measure the ribbon's width and thickness
  and the size of its end boards.

### 5. Weights

- **Measure:** the display without cables, and each of the two top cameras, on a
  kitchen scale (±5 g).
- **Why:** they set how easily the pod tips and the load on the tilt servo.
- **Blocks:** the final display position in round 1. We can start with an allowance.
- **Answer (2026-12-28), display:** the shop page says 397 g. The user weighed about 230 g
  without HDMI or cables, but is unsure of the method. We use 397 g for loads until this
  is settled: please weigh the bare display again.
- **Answer, cameras:** open until item 3 is chosen.

## Needed for round 2 (pod shell and lid)

### 6. Raspberry Pi stack height

Assemble the Pi 5, its cooler, the PCIe-to-M.2 (D) board and the SSD the way you
will use them, and lay the stack on a flat table.

- **Measure:** from the table to (a) the underside of the Pi board, (b) the bottom
  and top of the USB sockets, (c) the top of the cooler. Add a side photo.
- **Also measure:** (d) the length of the spacers between the two boards; (e) how far the
  short ribbon between the boards sticks out past the end with the SD card; (f) how far
  parts stick out below the lower board.
- **Why:** round 2 uses allowances: spacers 14, ribbon 10, and 4 free below the lower board.
  The USB sockets then end 40 above the pod's underside, 4 below the lid's ribs.
- **Blocks:** ordering the shell and lid. The design itself is done.
- **Answer:**

### 7. UPS Module 3S

- **Measure:** (a) total height with cells and the acrylic protection panel fitted;
  (b) the gap between the board and that panel; (c) for the charge jack and the
  push-button switch on their short leads: thread or body diameter, front rim
  diameter, and depth behind the panel; (d) how far parts stick out below the board.
- **Why:** round 2 allows 26 for height, 6 below the board, and Ø12.2 holes with 30 behind
  the wall for the jack and switch. Those two sit in a small separate plate, so their
  sizes do not change the shell unless a nut is wider than 17.
- **Blocks:** ordering the shell, lid and jack plate.
- **Answer:**

### 8. What is inside the pod

- **Tell us:** the model or shop link of each of these you have, or "not bought":
  servo adapter, audio amp, speaker, microphone, USB hub. Also, how many UPS
  Module 3S boards do you have? The design uses one in the pod and one in the rover.
- **Measure:** for the speaker, amp and mic, length × width × height, and the
  spacing and diameter of any mounting holes.
- **What round 2 assumes:** speaker 31 × 70 × 22, amp 20 × 15 × 10, microphone 18 × 16 × 4,
  no USB hub inside the pod. There is no room reserved for a hub.
- **Blocks:** ordering the shell.
- **Answer:**

### 9. May the pod get bigger?

- **Why:** the Pi's side plugs, the UPS leads and air vents need room that a
  160 × 184 × 56 pod may not have.
- **Answer:** no longer needed. Round 2 fits everything in 160 × 184 × 56 with the
  allowances above. We will ask again only if a measurement comes out larger.

## Needed for round 3 (display housing)

### 12. Display check

- **Tell us:** the revision printed on the back (for example Rev4.1).
- **Measure:** glass width × height; from each of the four glass edges to the centre
  of the nearest mounting holes; hole spacing both ways; lit screen width × height;
  and total depth from the glass to the back of the HDMI socket.
- **Why:** Waveshare's photo and 3D file disagree on the glass width (about 167
  against 164.2).
- **Blocks:** round 3.
- **Answer:**

## Needed for round 5 (rover, arm dock and upper plate)

### 11. Robot arm

- **Tell us:** do you have, or plan to buy, the SO-ARM101? Which version?
- **Blocks:** round 5.
- **Answer:**

## Needed before ordering prints

### 13. Print service

- **Tell us:** which service, if chosen, the process (FDM or other), its stated
  tolerance for PETG, and its maximum part size. Will it fit brass threaded inserts,
  or are you happy to press them in with a soldering iron? Also ask how strong their PETG
  is across the layers, in MPa: the posts that hold the pod down pull that way.
- **Blocks:** final hole clearances in every round, from round 1 on. Not needed to
  start.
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
| 7inch HDMI LCD (H) | outline 164.9 × 124.27; holes 156.9 × 114.96, Ø3.2 in the STEP; glass about 164.2 × 99.0 in the STEP, to be confirmed by item 12; 6.88 thick, 13.8 with the HDMI socket | [Drawing](https://www.waveshare.com/img/devkit/LCD/7HP/Exterior-Size.jpg), [STEP](https://files.waveshare.com/upload/9/9b/7inch_HDMI_LCD_%28H%29_drawing.zip), [wiki FAQ](https://www.waveshare.com/wiki/7inch_HDMI_LCD_(H)) |
| Bus Servo Adapter (A) | 42 × 33; holes 37 × 28, Ø2.5; 14.6 high (STEP) | [Product page](https://www.waveshare.com/bus-servo-adapter-a.htm), [STEP](https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)_3D.zip) |
| ST3215 / STS3215 servo | 45.22 × 24.72 × 35 (37.25 over both horns); shaft 10.11 from one end; horn Ø19.2 with 4 holes on a 14 mm circle; case holes 20.5 × 24.45 on one face, 20.5 × 20.7 on the other | [2D drawing](https://files.waveshare.com/upload/0/08/ST3215-2D.zip) |
| SO-101 arm base | about 110.9 × 87 × 72 overall | [Base_SO101.step](https://github.com/TheRobotStudio/SO-ARM100/blob/main/STEP/SO101/Base_SO101.step) |
