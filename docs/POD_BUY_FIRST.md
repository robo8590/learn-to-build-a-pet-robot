# Pod: buy these first

**Both engineers have approved the eight parts below (2026-12-30).** Lengths in mm. You find the shop; the examples only show what we mean.

With these parts you can test both display servos and the voice board on the desk. Nothing is soldered, and every part except the USB cable goes into the robot later. They stay right in the pod's new inside.

## 1. What to buy

| # | Part | Qty | Example | It must |
| --- | --- | --- | --- | --- |
| 1 | Servo for pan and tilt | **2** | Feetech **STS3215-C018** | be the 12 V type: 30 kg·cm, gear 1:345, serial bus (TTL), 45 × 25 × 35. Each with **two round metal horns**, their screws and a lead with 3 contacts |
| 2 | Servo adapter | **1** | Waveshare **Bus Servo Adapter (A)** | be this one. Its holes and sockets are in the drawing |
| 3 | Voice board | **1** | Seeed **reSpeaker Flex XVF3800, circular, without XIAO** (Seeed's name ends in C4-0) | be this one: a round ring with four microphones **and** a separate main board, with a flat 200 cable between them |
| 4 | Lead for the UPS's BAT socket | **1** | XH2.54 plug with 2 contacts, open wires at the other end | be ready crimped, 22 AWG, about 150, red and black |
| 5 | Fuse holder in the wire, with a cap | **1** | for glass fuses 5 × 20 | have its own two leads, 22 AWG or thicker, and be at most 32 × 12 × 12 |
| 6 | Fuses 5 × 20, **2 A slow** ("T2A") | **5** | – | be marked T, not F |
| 7 | Lever connector, 2 wires | **2** | WAGO 221-412 | take 0.2 to 4 mm². One is a spare |
| 8 | USB-A to USB-C cable **with data**, about 1 m | **1** | perhaps you own one | carry data, not only charge. If your laptop has only USB-C sockets, also a small USB-C to USB-A adapter |

**You own already:** the UPS Module 3S with three 35E cells, switch and charger, the speaker 3 W 8 Ω, the meter, the laptop.

**No 12 V supply is needed.** The pod's own UPS feeds the servos through the fuse, exactly as later in the robot.

## 2. How a wrong one looks

| Part | Wrong | How to see it |
| --- | --- | --- |
| Servo | the **7.4 V** type (C001, C044, C046). Same size, same picture! 12 V can destroy it | label or listing says 7.4 V, or 16 to 19 kg·cm. Often it is only one line in the shop's selection box |
| | a fast type ("HS", about 20 kg·cm), or C047, which we have not checked | not C018. Ask us before you buy it |
| | a normal servo for model aircraft (PWM) | one fixed lead, no two sockets on the body, no number to set |
| | Waveshare's own "ST3215 Servo", 12 V, 30 kg·cm | probably the same servo, same drawing. Ask us, and take both of the same name |
| Adapter | "Servo Driver with ESP32", Feetech URT boards | not the name "Bus Servo Adapter (A)", other size than 42 × 33 |
| Voice board | the **linear** one: a straight bar with four microphones | name ends in L4-0 or L4-1 |
| | the one **with XIAO** | name ends in C4-1. A small extra board sits on the main board. Its program is another one |
| | "ReSpeaker XVF3800 USB 4-Mic Array", or older "Mic Array" models | **one** round board, no separate main board, no flat cable |
| Fuse | 2 A fast ("F2A"), or a car's blade fuse | the letter in front of the 2 |

**Ask the servo's seller in writing:** "Is this STS3215-C018, 12 V? Are two round metal horns and all screws with each servo?"

## 3. When the parts arrive

Take a photo of every label and of everything in the servo's bag, before you use it.

| Part | Look and measure |
| --- | --- |
| Servo | label says 12 V. Two round horns, metal. Middle screw of the horn: thread, height and width of its head. Case between its two flat faces (we use 32.0), and over both horns' outer faces (37.25). The rear horn slides on by hand; its thickness. Depth of the screw holes in the case. How far the plug sticks out with its lead |
| Adapter | board 42 × 33, holes 37 × 28. Two small jumper caps. Height of the green or blue screw terminal |
| Voice board | ring 72.5 outside, three screw holes. **On the ring: where the flat cable's socket sits (we expect opposite the single screw hole, opening outward), its height, and the tallest part on that side.** Flat cable: length (200), width, thickness, and how long its stiff ends are. Main board 70.5 × 54.2, height of its 12 V terminal, where every socket is and to which edge it opens. **Does the speaker's plug fit?** Don't press: Seeed only says "JST" |
| Fuse holder | size with its cap on |

Send us the numbers (list: `POD_MEASUREMENTS.md` 1, 8 and 16). They release the first sizes in the drawing.

## 4. The servos' supply on the desk

```text
UPS, socket BAT   red ----[lever connector]----[fuse holder, 2 A slow]---- + screw   servo adapter
                  black --------------------------------------------------- - screw
```

The piece in front of the fuse has no protection. Keep it short, and never let the two wires touch.

1. The UPS stands in its plastic panels, so that nobody touches a cell. It is charged. **Switch off, no fuse in the holder, no servo connected.**
2. With the lead still out of the UPS: red into the lever connector, one wire of the fuse holder beside it. The holder's other wire to the adapter's screw **+**, black to **−**. Pull gently at each wire.
3. Both jumper caps of the adapter on **B** (USB). Its round socket stays empty for good.
4. Now plug the lead into BAT and switch on. Measure at the lever connector's test slot (red tip of the meter) against the **−** screw: **+11 to +12.6 V**. A minus sign means that the lead's colours are swapped: switch off, and exchange the wires.
5. Switch off, fuse in, cap on, switch on. Measure at the adapter: + and − as printed. Switch off.

**If the fuse blows, look for the reason. Never put a bigger one in.**

## 5. Test both servos and give them their numbers

**Prepare the laptop once:** `ARM_ASSEMBLY.md` 1, the part "The laptop". That page is about the arm, which is on hold, but this part and its table of errors serve the pod's servos too. `PORT` is the name that `lerobot-find-port` shows.

One servo at a time, lying free, no horn on it, fingers off the shaft:

1. UPS off. The first servo's lead into the adapter. USB cable into the laptop. UPS on.
2. This one becomes **pan, number 8**:

   ```bash
   python scripts/arm_servos.py new 8 --port PORT
   ```

   It reads the voltage, and stops if the servo's own limit is too low for 12 V. We don't know this limit from the maker: if it stops there although the label says 12 V, keep the servo and tell us.
   Then it turns the shaft slowly 45° to both sides with 15 % of the torque, leaves it **in its middle**, gives it the number 8 and writes the torque and current limits of `HARDWARE.md` §4.2.
3. `PASS`: write **8 PAN** on it. UPS off, servo out.
4. The second servo the same way with `new 7`. Write **7 TILT** on it.
5. UPS off. Now both servos into the adapter's two sockets. UPS on:

   ```bash
   python scripts/arm_servos.py pod --port PORT
   ```

   Two lines with `ok`: both have their own number, and the limits survived the restart.

**Pass:** even movement, no grinding, at most warm, two times `ok`. **Fail:** do what the message says; `ARM_ASSEMBLY.md` 2 lists what to check first. If the tool says that the connection dropped, the servo is not broken: check the leads and run the same command again.
Send a servo back only when it fails twice, and tell us before.

- **Don't turn the shafts afterwards.** In the robot, pan in its middle means display straight ahead, tilt in its middle means display upright.
- **The horn will not sit exactly straight:** its teeth allow only steps of about 14° (25 teeth, VERIFY), so it can be up to 7° off. That is no fault. Once the display is on, we set the real zero in the software, **before** any angle limit is used.
- **The tool has only run on a simulated servo so far.** If it does anything else than written here: UPS off, and tell us.
- **Later in the pod** the same adapter gets its caps on **A** and three wires to the Pi. The numbers and limits stay in the servos.
- **What the tool cannot do for the pod:** its commands `angles`, `limits`, `check` and `joint` are for the arm, which is on hold. Moving the finished display needs **another program that is not written yet** (`HARDWARE.md` §13). The display's own angle limits come only when the display is built on, because only then its real zero is known: pan ±90° and tilt −25 to 40° in normal use, −30° for work with the arm. The printed stops come a little later: pan ±112°, tilt −33.5 and 48.5°.
- **The stall test** (`HARDWARE.md` §4.2, bench test 2) comes later too: it needs that program and a lever that holds the horn.

## 6. First test of the voice board

1. **Everything without power.** Open the latch of the flat cable's socket, push the cable in straight, close the latch. `VOICE_TEST.md` shows the care it needs. Speaker's plug in, if it fits. Leave the 3.5 mm socket and the 12 V terminal empty.
2. USB cable to the laptop. It appears as a microphone and as a speaker in the sound settings.
3. Record your voice and play it back. Play music quietly: does our speaker sound clean?

If it doesn't appear, try another cable first: many carry no data. The real test with fan and speaker follows with `VOICE_TEST.md`. The microphones sit in a flat head on the lid's left rear corner, as drawn now; the test confirms this place before lid and head are printed.

## 7. If you like: parts for the two fit test prints

Not needed for the tests above. `fit_test_block` and `fit_test_ring` don't depend on the pod's new inside, so these can be bought now too.

| Part | Qty | It must |
| --- | --- | --- |
| Ball bearing 6808-2RS | 2 | be 40 × 52 × 7, with rubber seals. Both stay in the robot |
| Steel locating pins, 5 × 12 and 6 × 12 | 1 + 1 | be ground to size (h6 or m6). Both stay in the robot |
| Brass inserts to press in warm, M2.5, M3 and M4 | about 5 of each | fit our holes: 3.5, 4.2 and 5.6 wide. **Send us the shop's drawing or sizes first:** outside, length, and the hole the maker wants |
| M4 nut; screws M2 × 6 self-tapping and M3 × 10 | 1; 2 + 1 | – |

The inserts are pressed in with a heated tip. Ask the print service if they can do it.

## 8. What must still wait

| Part | Waits for |
| --- | --- |
| USB hub, its 5 V lead, the short angled USB cable for the voice board | the release of the next list, `POD_ORDER.md` groups A and C. The new inside is drawn |
| Display's 5 V converter and its lead | the same |
| Red and black wire, wire stripper, USB load for the bench test, polyimide tape | the same: C13 to C17 there |
| HDMI cable, camera cable, black sleeve | the ways and lengths are drawn; buy one of each and test them first (`CABLE_TEST.md`) |
| Long servo leads | decided: one lead of 900 straight from the adapter to tilt, one of 300 to pan (`POD_ORDER.md` C9). The leads that come with the servos are enough for the desk |
| USB extension for Wi-Fi | drawn: 0.5 m (`POD_ORDER.md` A10) |
| The other brass inserts, screws, standoffs, foam | counted now (`POD_ORDER.md` group D), but the fit test decides the inserts' size |
| What holds the microphone head: fasteners, rubber, foam | drawn and counted (`POD_ORDER.md` D10), but `VOICE_TEST.md` comes first |
| Camera Gemini 2 | the Pi's power test (`HARDWARE.md` §4.2) |
| All prints except the two fit test pieces | the measurements of section 3, the fit test, cable test and voice test |
| Charging lead of the pod on the rover | the rover |
| Everything of the arm: six more servos, second adapter, 12 V supply | **ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.** |
