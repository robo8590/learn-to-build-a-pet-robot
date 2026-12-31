# Pod: buy these first

**Both engineers have approved the eight parts below (2026-12-30).** Lengths in mm. You find the shop; the examples only show what we mean.

With these parts you can test both display servos and the voice board on the desk. Nothing is soldered, and every part except the USB cable goes into the robot later. They stay right in the pod's new inside.

## What to buy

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

## How a wrong one looks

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

## When the parts arrive

Take a photo of every label and of everything in the servo's bag, before you use it.

| Part | Look and measure |
| --- | --- |
| Servo | label says 12 V. Two round horns, metal. Middle screw of the horn: thread, height and width of its head. Case between its two flat faces (we use 32.0), and over both horns' outer faces (37.25). The rear horn slides on by hand; its thickness. Depth of the screw holes in the case. How far the plug sticks out with its lead |
| Adapter | board 42 × 33, holes 37 × 28. Two small jumper caps. Height of the green or blue screw terminal |
| Voice board | ring 72.5 outside, three screw holes. **On the ring: where the flat cable's socket sits (we expect opposite the single screw hole, opening outward), its height, and the tallest part on that side.** Flat cable: length (200), width, thickness, and how long its stiff ends are. Main board 70.5 × 54.2, height of its 12 V terminal, where every socket is and to which edge it opens. **Does the speaker's plug fit?** Don't press: Seeed only says "JST" |
| Fuse holder | size with its cap on |

Send us the numbers (list: [measurements](details/measurements.md) 1, 8 and 16). They release the first sizes in the drawing.

Next: [servo setup](details/servos.md) for the two servos and their supply on the desk.

## First test of the voice board

1. **Everything without power.** Open the latch of the flat cable's socket, push the cable in straight, close the latch. [voice test](tests/voice-test.md) shows the care it needs. Speaker's plug in, if it fits. Leave the 3.5 mm socket and the 12 V terminal empty.
2. USB cable to the laptop. It appears as a microphone and as a speaker in the sound settings.
3. Record your voice and play it back. Play music quietly: does our speaker sound clean?

If it doesn't appear, try another cable first: many carry no data. The real test with fan and speaker follows with [voice test](tests/voice-test.md). The microphones sit in a flat head on the lid's left rear corner, as drawn now; the test confirms this place before lid and head are printed.

## If you like: parts for the two fit test prints

Not needed for the tests above. `fit_test_block` and `fit_test_ring` don't depend on the pod's new inside, so these can be bought now too.

| Part | Qty | It must |
| --- | --- | --- |
| Ball bearing 6808-2RS | 2 | be 40 × 52 × 7, with rubber seals. Both stay in the robot |
| Steel locating pins, 5 × 12 and 6 × 12 | 1 + 1 | be ground to size (h6 or m6). Both stay in the robot |
| Brass inserts to press in warm, M2.5, M3 and M4 | about 5 of each | fit our holes: 3.5, 4.2 and 5.6 wide. **Length: M2.5 at most 4, M3 at most 5, M4 at most 5** (proposed): longer ones do not go fully into the shallowest holes. **Send us the shop's drawing or sizes first:** outside, length, and the hole the maker wants |
| M4 nut; screws M2 × 6 self-tapping and M3 × 10 | 1; 2 + 1 | – |

The inserts are pressed in with a heated tip. Ask the print service if they can do it.

## What must still wait

| Part | Waits for |
| --- | --- |
| USB hub, its 5 V lead, the short angled USB cable for the voice board | the release of the next list, [pod parts](parts.md) groups A and C. The new inside is drawn |
| Display's 5 V converter and its lead | the same |
| Red and black wire, wire stripper, USB load for the bench test, polyimide tape | the same: C13 to C17 there |
| HDMI cable, camera cable, black sleeve | the ways and lengths are drawn; buy one of each and test them first ([cable test](tests/cable-test.md)) |
| Long servo leads | decided: one lead of 900 straight from the adapter to tilt, one of 300 to pan ([pod parts](parts.md) C9). The leads that come with the servos are enough for the desk |
| USB extension for Wi-Fi | drawn: 0.5 m ([pod parts](parts.md) A10) |
| The other brass inserts, screws, standoffs, foam | counted now ([pod parts](parts.md) group D), but the fit test decides the inserts' size |
| What holds the microphone head: fasteners, rubber, foam | drawn and counted ([pod parts](parts.md) D10), but [voice test](tests/voice-test.md) comes first |
| Camera Gemini 2 | the Pi's power test ([bench test](details/bench-test.md)) |
| All prints except the two fit test pieces | the measurements of section 3, the fit test, cable test and voice test |
| Charging lead of the pod on the rover | the rover |
| Everything of the arm: six more servos, second adapter, 12 V supply | **ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.** |
