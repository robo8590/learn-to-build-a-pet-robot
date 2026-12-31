# Pod: microphones and speaker

**Plan:** one speaker and one round microphone board inside the still part of the pod, so no sound wire passes the moving joints. There is no audio HAT. **The speaker on this page is too weak for music and piano teaching and will be chosen again** ([pod](../README.md), open points).

**Limits for the new speaker,** as long as the voice board drives it:

- One passive speaker, not stereo, and at most about 9 W into 8 Ω at 12 V. Louder or stereo needs its own amplifier and supply.
- It shares the 2 A of the battery output with the servos and the display ([pod power](power.md)).
- The board can only subtract sound that goes through it. Interrupting the robot during loud music is not proven.

## The voice board

**The user requires:** interrupting the robot while it speaks, less background noise, and knowing from where a voice comes, all around. One microphone cannot do the last.
So the INMP441 and the MAX98357A serve only the first tests, below. **Proposed:** reSpeaker Flex XVF3800 with the **circular** microphone board (Seeed). Not bought.

| Part | Size | Connects to |
| --- | --- | --- |
| Microphone ring, four microphones | outside 72.5, inside 52.5, 3 thick; three 3.3 holes on a radius of 31.2 | main board, by its 200 ribbon |
| Main board | 70.5 × 54.2 × 12.2, plus 25 for the plug on the USB side and 12 for the wires and the ribbon on the other; four 3.3 holes | hub in the pod by USB; its 12 V terminal to the BAT lead behind the 2 A fuse ([pod power](power.md)) |
| Speaker | the owned 3 W 8 Ω one, volume limited (below) | the main board, so that it can subtract the robot's own voice |

- **Order the version without XIAO.** The others come with different firmware. Use `respeaker_flex_usb_c48k2ch_v1.0.5.bin`: circular, USB, 48 kHz.
- **Place (proposed, the user has the last word):** in a flat head of its own on the lid's left rear corner, 80 across, its top 15 above the lid. Middle at (−72, 84) in the pod's frame, so it reaches 32 beyond the rear and the left wall. Sound holes 2.5 wide at (−40.9, 84), (−72, 52.9), (−72, 115.1) and (−103.1, 84).
  The nearest hole is 108 from the speaker, 160 from the fan, 70 from the pan servo and 54 from the tower's wall. Two printed parts, `mic_head_top` and `mic_head_floor`. The ring lies between foam rings and soft pads.
  A 20 × 20 square of soft hook-and-loop tape holds the head on the lid, with a rubber pad and foam beside it. Two set screws in the lid guide it without touching it, so nothing hard connects the two. It comes off by hand; how hard you must pull is not tested.
  A cord with 40 free ties the head to the lid. That is shorter than the ribbon's 60 spare, so a knock never pulls at the ribbon.
- **Ribbon:** about 140 of its 200. Down through the head's nose and the lid, one flat fold of 45° on the inner cover, then through a slot to the voice board. A strip of tape on the inner cover holds it, with the spare between tape and head.
  The side with the Seeed logo must face the sound (Seeed). The maker's two photos show it: logo and sound holes on one side, all parts and the ribbon socket on the other. So the logo is on top and the socket below, as drawn. The socket lies directly opposite the single screw hole (the one halfway between two microphones), about 32 from the middle, and opens outward. This is read from the maker's photo; the STEP file does not contain the socket. VERIFY its place, size and height.
- **Main board:** on `pod_middle_plate` above the UPS, USB side to the left wall. On the opposite edge, with the USB side in front: speaker plug at 14 of its 70.5 length,
  ribbon socket at about 36, 12 V screw terminal at about 53 (read from the maker's photo, VERIFY). The terminal's height is not published: we expect 9 to 10 above the board, and 17 is free there.
- **The board's 3.5 mm socket stays empty:** a plug in it switches the speaker off. Seeed tested the speaker output with 4 Ω, 5 W; ours has 8 Ω, 3 W: [voice test](../tests/voice-test.md) tests it.
- **Limit the volume before the first loud test.** The board's amplifier (TPA3139D2) gives about 9 W into 8 Ω at 12 V, our speaker takes 3 W. Set a fixed upper limit at every start, which no program can raise. Aim for 2 W, that is 4 V at the speaker.
  Begin at the lowest volume, go up in small steps, and stop as soon as it sounds harsh. Filter out everything below about 300 Hz: the speaker hardly plays it, it only strains it.
- **What the owned speaker is good for:** talking. Its lowest frequency is not known; one of the same size, Same Sky CES-703116-28PM, is listed from 710 Hz (search extract, VERIFY). Music and the left hand of a piano (middle C is 262 Hz) sound thin.
  Nothing clearly better fits: the space is about 70 × 31 × 20. Seeed's own 4 Ω, 5 W box is 50 × 45 × 22 and starts at about 500 Hz.
- **One idea for music, not decided:** one passive speaker outside the pod **in place of** the inner one, its two wires through the opening in the floor. `pod_base` stays as it is. It must be a closed box, 4 to 8 Ω, 10 W or more, from 100 Hz or lower, without Bluetooth or its own amplifier. **Interrupting the robot with it is not proven:** test it ([voice test](../tests/voice-test.md)).
  A Bluetooth speaker does not work for this: its sound does not go through the board, so the board cannot subtract it.
- **Direction is not precise:** the maker gives no figure, and the display's tower stands beside it. [voice test](../tests/voice-test.md) tests it, and compares two places under the lid with this head. **The place is final only after that.**
- **Lowest voltage of the 12 V terminal:** not stated. Its amplifier chip allows 3.5 to 14.4 V. Test the whole board at 9 V.
- **Software still needed:** listen all the time, stop speaking when a voice starts, and drop the old answer. Today `speak()` waits until the end and nothing listens.
- Sources: [Seeed wiki](https://wiki.seeedstudio.com/respeaker_flex_introduction/), the maker's STEP files.

## The speaker

- **Speaker (1× only):** a single enclosed 3 W 8 Ω mini speaker (`31 × 70 × 16.65 mm`)
  stands on its long edge behind the front-left grille of `pod_base` (`POD_SPEAKER_LOCAL`),
  held by four M3 screws through its ears with a foam ring between it and the wall.
  The voice board drives it.
- **One speaker, not stereo.** A second 31 × 70 × 16.65 speaker does not fit in the pod: no
  wall has a free place that keeps the plugs, vents and cables clear. Two at the front
  would sit only about 85 apart, too close for much stereo effect.

## First sound tests on the desk, with parts you own

**First tests, on the desk:** the owned INMP441 and MAX98357A on the Pi's header ([pod wiring](wiring.md)), outside the pod. The pod has no place for them any more: without the
voice board, a finished pod has no microphone.

- **Microphone for the tests:** INMP441 (a round board, 18 across), left channel only, `snd_rpi_googlevoicehat_soundcard`, `ROBOT_REC_GAIN=8`.
- **Amp for the tests:** MAX98357A board, 20 × 18 mm. Leave its SD pin unconnected: the 1 MΩ resistor on the board (marked 105) selects
  the mix of left and right, as printed on its back. The overlay's on/off signal on GPIO 16 stays unused:
  its 3.3 V would select the left channel only. The amp is therefore always on.
- **All sound runs at 48 kHz.** The microphone and the amp share their clocks, so both have the same rate at any moment.
  - The microphone needs exactly 64 clocks per stereo frame and at most 3.2 MHz: 48 kHz gives 3.072 MHz. The amp accepts that too.
  - The amp does not support 22.05 or 24 kHz, so speech files must be converted to 48 kHz before they are played.
  - Recording: `sparky/asr/microphone.py` asks for 16 kHz now. Record at 48 kHz and convert down afterwards.
- **Short leads:** at most about 200.
- **Microphone's data line:** the maker wants 100 kΩ from SD to ground. Look for it on the board. If it is missing, switch on the Pi's own pull-down on GPIO 20.
- **Volume:** with GAIN open (9 dB) a full signal is about 1.6 W into 8 Ω. The amp's own maximum is 1.4 W clean and 1.8 W distorted.
- **Not proven yet:** we found no source that shows this microphone and this amp together with the `googlevoicehat` overlay on a Pi 5. Test on the bench:
  play and record at the same time, for 10 minutes.
- INMP441 has **no hardware AEC**. Run speexdsp/WebRTC echo cancellation or
  mute the mic while speaking.
