# Cable test: what to buy and what to do

**Please order nothing yet.** Read the list first and tell us what you want to change.

This test answers one question: do the cables fit in the pod and survive the moving display? It must
pass before the pod's shell, lid and moving parts are printed for real. Lengths are in mm.

There are three tests. Each needs more parts than the one before, so stop if one fails.

| Test | Question | Needs |
| --- | --- | --- |
| 1. On the desk | Does the thin HDMI cable give a picture, also when bent? | HDMI cable |
| 2. Cardboard box | Do the spare cable lengths fit, and can the lid open? | all cables, cardboard, the paper drawing |
| 3. Moving | Do picture and USB 3 survive about 200 movements? | seven draft prints, two bearings, a few screws |

**Not part of this test:** all power tests (the Pi's lead, the hub's supply, the camera's peak). They stay **"not yet"**. The camera is not needed either.

## What to buy

Prices were seen on 2026-12-29 and can change. "Not seen" means that we could not open the page or it
showed no price.

### Buy first, for tests 1 and 2

| # | Part | Qty | What to look for | Why | Where |
| --- | --- | --- | --- | --- | --- |
| 1 | HDMI cable, micro-HDMI to full-size HDMI, **round, thin and soft**, both plugs **straight** | 1 | 0.8 or 1 m, about 2.5 thick, at most 3. Plug with its sleeve: at the Pi at most 18 × 10 and 30 long, at the display at most 22 × 12 and 28 long beyond the socket. It must show 1024 × 600, so any HDMI version will do | It is the HDMI cable in the pod and bends at both joints | You find the shop. Ask for the thickness and both plug sizes |
| 4 | USB 3 cable, USB-A to USB-C, both straight | 1 | 0.8 to 1 m; "5 Gbps" or "USB 3.2 Gen 1", as thin and soft as you can find | Will carry the camera | Ugreen 20882, 1 m: 99,000 đ at [Phúc Anh](https://www.phucanh.vn/tra-gop/49720). Its thickness is not given, and we did not see its speed on a page, so check for 5 Gbps. Search: `cáp USB 3.0 A sang C 5Gbps 1m mềm`, `cáp silicone USB-A USB-C 5Gbps 1m`, `slim soft USB 3.2 Gen 1 A to C cable 1m` |
| 5 | USB-A to micro-USB cable, soft | 1 | 1 m. Look in the display's box first: one shop lists such a cable with it | Stands in for the display's power lead. A touch cable is no longer needed: talking instead (decided by the user) | Trusmi silicone, 1 m, data: 50,000 đ at [FPT Shop](https://fptshop.com.vn/phu-kien/cap-micro-1m-trusmi-ca34-059-silicon). Or Ugreen 60136: 54,000 đ, in stock at [hshop](https://hshop.vn/cap-micro-usb-to-usb-2-0-dai-1m-cao-cap-60136-chinh-hang-ugreen) |
| 6 | USB 2.0 extension, plug to socket | 1 | 0.5 m | The Wi-Fi cable | Ugreen 10313: 45,000 đ at [Hacom](https://hacom.vn/cap-usb-2-0-noi-dai-0-5m-ugreen-10313). It gives no wire size, and the final one should have 24 AWG power wires, so this one may be for the test only |
| 6b | Black braided sleeve, open along its side | 1 m | For a bundle of about 11, soft | Holds the moving cables together behind the mast | You find the shop |
| 7 | Hook-and-loop strap | 1 roll | 10 wide | Holds the cables without crushing them | Price not seen. Search: `băng dính gai dán 10mm`, `hook and loop cable strap 10mm` |

### Can wait, for test 3. Buy only after tests 1 and 2 pass

| # | Part | Qty | What to look for | Why | Where |
| --- | --- | --- | --- | --- | --- |
| 8 | Ball bearing 6808-2RS | 2 | 40 × 52 × 7, rubber seals | The mast turns in them. They are also the final parts | Price not seen: [Lazada, brand KML](https://www.lazada.vn/products/vong-bi-bac-dan-cau-hat-tron-mong-6804-6807-6808-6809-nap-phot-kim-loai-cao-su-hang-kml-trung-quoc-i2748033411.html). Choose 6808 with rubber seals. Search: `vòng bi 6808-2RS 40x52x7` |
| 9 | Draft prints, seven pieces | 1 set | See "Printed parts" below | The cables rub on exactly these shapes | The print service. Ask for a price |
| 10 | M3 brass inserts | 7 | The size used in the fit test | They go into `pan_hub` | Search: `ốc cấy nhiệt M3`, `M3 heat-set insert` |
| 11 | Screws | 4 + 3 + 4 + 8 + 4 | M3×16 socket with nuts; M3×10 flat-head; M3×10 socket; M3×6 socket; M4×16 socket with nuts | Tower to lid; coupler to hub; mast to hub; yoke to the dummy servo; board to yoke | Search: `ốc lục giác M3`, `M3 socket head screw` |
| 12 | USB-C storage for the speed test | 1 | A small portable SSD with a USB-C socket, USB 3. **Borrow one if you can** | Shows that the USB 3 link stays fast while the cable moves | No need to buy |
| 13 | High-flex USB 3 cable, A to C, 1 m | 1 | Only if cable 4 fails | Made for bending, at least 10,000 bends | 42.79 US dollars, not in stock, at [L-com](https://l-com.com/usb-usb-30-high-flex-type-a-male-to-type-c-male-cable-1m), part U3A00015-1M. Look for that number at DigiKey |

### You already own

- **The official Raspberry Pi 5 supply** (USB-C, 5 V / 5 A, 27 W). It powers the Pi in tests 1 and 3, instead of the UPS.
- Raspberry Pi 5 with cooler, M.2 board and SSD; the 7 inch display; jumper wires (three of them
  twisted together stand in for the tilt servo's lead).
- From the house: cardboard, a ruler, tape, a round stick of 10, a USB charger of 5 V and 2 A or more for the
  display.
- **The UPS stays out of tests 1 and 3.** For test 2, take its cells out or use a card box of the same size.

## Printed parts

- **Tests 1 and 2 need no prints.** Print the first two pages of [`cable_test_sheets.pdf`](cable_test_sheets.pdf) on A4
  at 100 %. They show the box floor and the lid at full size. Page 3 is for [voice test](voice-test.md).
- **Test 3 needs draft prints,** because the result depends on the real curves. Cheap PLA is fine:
  `pan_tower`, `pan_hub`, `pan_spacer`, `pan_coupler`, `display_mast`, `vesa_bracket` and `cable_bar` (2). That is at
  most 330 g. They may not be good enough for the robot later.
- **No servos needed:** you move everything by hand. A dummy tilt servo must hold the yoke. We have
  **not drawn it yet**. We will, if you agree to test 3.
- **Wood instead of prints:** the lid (6 plywood, sheet 2) and the display's housing (3 to 5 plywood, 177 × 132).

## Test 1: on the desk

Power the Pi from its official supply, not from the UPS. Switch the Pi and the display off before you plug
or unplug the HDMI cable.

| Step | Do this | Pass | Fail |
| --- | --- | --- | --- |
| 1.1 | Measure each cable's thickness and each plug: width, thickness, and length up to where the cable can bend. Send us the numbers | HDMI cable at most 3 thick, its plugs within the sizes above. USB 3 cable at most 4.5 thick | Anything bigger: stop and send us the numbers |
| 1.2 | Plug the HDMI cable into the display and into the Pi's micro-HDMI socket **away from** the USB-C socket. Leave the other one empty. Power the display from the charger | The picture comes up by itself, twice in a row after power-off | No picture. Try the Pi with a normal HDMI cable |
| 1.3 | Watch a moving picture for 10 minutes | No flicker, no coloured dots | Any of these |
| 1.4 | Lay the cable in one loop round a stick of 20 and hold it for a minute | The picture is as good as in 1.3 | Flicker or no picture: this cable cannot be used. Tell us |

## Test 2: cardboard box

Everything stays unplugged from power in this test. **The UPS holds charged cells even when it is off, so take the
cells out first.** Or use a card box of the same size, 93 × 60 × 24, in its place.

**Build the box.** Glue sheet 1 on the floor and make the walls 63 high inside. Make the lid from sheet 2, with card
strips 6 deep as ribs. Put in the real Pi stack and the UPS without cells (or its card box), each raised by 6, and card boxes for the other parts,
also for the voice board and the hub. Fold a card channel for the HDMI cable's spare, 12 high inside, like `pod_cable_tray`. Heights count from the floor's upper side, as on the sheet. Over it put a card shelf, its upper side 36.6 above the floor,
like `pod_middle_plate`, with a round drum of 24, 10 high, where the sheet says D. Cut the slot for the Wi-Fi cable in the right wall, where the sheet is red: 6 wide, down to 47 above the floor. No microphone head is needed here.

| Step | Do this | Pass | Fail |
| --- | --- | --- | --- |
| 2.1 | Push every plug through the 18 × 32 opening in the lid, one after another | All go through, also with the other cables already in it | A plug is too big: the opening must change |
| 2.2 | Plug all cables into the Pi and the hub's card box, and lead them up through the opening. Keep 40 spare in each. Lay the HDMI cable's spare in the channel: one turn for 0.8 m, two or three for 1 m | Nothing is bent sharply | Note what is in the way |
| 2.3 | **Spare USB 3 cable.** Lead the cable from the Pi round the drum, half a turn at least, then on its way with 40 of slack. Our drawing gives 680 for that, so measure it. Wind the rest round the drum: one turn takes 101. The other cables must be in too | The lid lies flat without pressing. Nothing covers the round fan opening of the M.2 board | The lid stays up, or the turns do not fit on the drum: **do not print the shell.** Send us a photo |
| 2.4 | **Opening the lid.** Mark each cable where it leaves the lid and hold it there. Lift the lid 12, then tip it back over the rear wall until it stands upright. Do this 10 times | No plug is pulled. Every time the spare goes back into its place and the lid lies flat | A cable is tight, or the spare gets trapped |

## Test 3: moving

**Build it.** Bolt the tower to the plywood lid. Fit the bearings, hub, mast, dummy servo and yoke. Bolt the
plywood board to the yoke and tie the display to its front. Fix the SSD to its top edge, where the camera will be.
Fit **every** cable: HDMI, USB 3, the micro-USB cable and the three twisted wires. Put them together in the black sleeve.
A cable bar and a loose strap hold the bundle at the tower and at the mast.

- Free length between tower and mast: 130.
- Free length between the mast's clamp and the tie at the display's back: 128. The sleeve no longer touches the yoke.
- Power the Pi from its official supply, with that cable led out of the box. Use the card box for the UPS, not the real one.
- Clamp the box to the table. The display makes it top-heavy.

| Step | Do this | Pass | Fail |
| --- | --- | --- | --- |
| 3.1 | No power. Turn the mast slowly from stop to stop, about 110° each way, then tilt from 30° down to 45° up | No cable is tight, trapped or rubbing on an edge | Change the free length by 5 and try again. Write down the lengths that work |
| 3.2 | **Turning.** At the middle and at both ends of the turn, look for the tightest curve between tower and mast | A round stick of 40 fits inside the curve | A tighter curve, or a kink |
| 3.3 | **Tilting.** The same between mast and yoke, at 30° down, level and 45° up | A round stick of 40 fits inside the curve, and the bundle does not touch the display | A tighter curve, a kink, or it touches |
| 3.5 | Power on. Plug the SSD into a **blue** USB socket and type `lsusb -t` on the Pi | The line for the SSD shows `5000M` or more | `480M`: turn the USB-C plug over and try again. Still 480M: try another cable |
| 3.6 | Run the two commands below. Move the display slowly through every position | The picture stays. The speed stays above 100 MB/s. No new line with `reset` or `disconnect` | Any of these. Write down the position |
| 3.7 | **200 movements.** One movement is turning left, right and back, then down, up and back. Stop after 10, 50, 100 and 200 to look at the cables and repeat 3.6 | Same picture and speed at the end as at the start. No kink, no worn spot | Write down the number and stop |
| 3.8 | Repeat 2.4 once, with a second person holding the display | As in 2.4 | As in 2.4 |
| 3.9 | **Later, when the two servos are here:** let the pan servo turn the display with all cables to 110° each way, slowly, and read its load (register 60) while it holds | At most half of its limit of 15 % | More: tell us. The limit then becomes 25 %, and we do the sum for the 2 A fuse again |

For step 3.6 open two terminals on the Pi. `lsblk` shows the name of the SSD: use it in place of `sda`. Both
commands only read; they change nothing on the disk.

```
sudo dmesg -w
while true; do sudo hdparm -t /dev/sda; done
```

If the second one is missing, install it with `sudo apt install hdparm`. Stop both with Ctrl+C.

The 200 is our own number, not a rating from the maker. It finds early faults. It does not prove that the
cables last for years.

## What the results decide

| Result | What happens next |
| --- | --- |
| Tests 1 and 2 pass | We draw the dummy servo, and you can buy the parts for test 3 |
| All three pass | The cables no longer hold up the printed parts. Other checks still do |
| 1.4 or 3.7 fails on the HDMI cable | Another thin HDMI cable, of finer wires |
| 2.3 fails with a 1 m cable | Try 0.8 m. If that fails too, the shell must change before it is printed |
| 3.2 or 3.3 fails | We change the free lengths or the clamps |
| Only the USB 3 cable fails | Try cable 13 |
