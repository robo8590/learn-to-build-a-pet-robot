# Voice test: does the robot hear well beside its own fan, servos and speaker?

**Do this before the final lid is printed.** It decides where the microphone ring goes. Lengths in mm.
The pass limits are our own proposals, not the maker's, unless a line says so.

| Place | What | Known from the drawing |
| --- | --- | --- |
| **A1** | flat under the lid, front right (drawn before) | speaker 49 to 99 away, fan 41 to 62, tower's foot 6 |
| **A2** | flat under the lid, rear right, middle at (−38, −50) in the pod's frame | nearest hole: speaker 90, fan 62, tower's foot about 5 after a small cut. The tower hides a wide part to the left |
| **B** | in its own flat head on the lid's left rear corner (**drawn now**, from the user's idea of a head outside): 80 across, middle at (−72, 84), so it sticks out 32 at the back and at the side; holes 15 above the lid | nearest hole: speaker 108, fan 160, tower's wall 54, pan servo 70. The tower hides a part to the front right, about 30° to 72° |

**Expected: B** (both engineers; the user has the last word on seeing its pictures). The fan decides: its noise cannot be subtracted, the speaker's can. What the makers say, and what we take from it:

- XMOS, maker of the chip: loudspeaker as far from the microphones as possible and mechanically decoupled, closed chambers behind both, nothing loose that rattles,
  and 6 to 10 dB of room before the microphones overload at the loudest sound.
- Seeed, maker of the board: ring level, holes open to the sound, away from fans and speakers.
- Flat in the lid, the microphones hear no echo from the lid. In B they are only 15 above it, so by a rough sum the echo matters above about 5 kHz only. What speaks for B is its distance from fan,
  servos and speaker. Its ribbon must be the supplied one of 200: neither maker names a longer one that works. Seeed says it is not made for constant movement, so it lies still, covered and held with tape inside the pod.
- **What speaks against B:** it stands on the same lid as the pan servo, and the air slots in the left wall are 74 from the nearest hole. So nothing hard may touch between head and lid, and the fan blows out on the other side.
- We found no figure from either maker for the distance to the speaker, or for how exact the direction is. So this test decides.

## What you need

- Voice board with ring and ribbon ([pod parts](../parts.md), A3), the owned speaker, the Pi with its cooler, a phone or second person for speech, a tape measure.
- A cardboard box of the pod's size, with the Pi and the speaker at their places in it. Speaker: closed at its back, foam between it and the wall.
- A lid of 3 to 4 thick wood or foam board with the four holes, 2.5 wide, for A1 and for A2. Tape the unused ones shut. For B a flat round box of card, 80 across and 12 high, on the lid's corner, middle at (−72, 84), its top 15 above the lid, held as in the robot: one 20 × 20 square of soft hook-and-loop tape and a rubber pad. Page 3 of [`cable_test_sheets.pdf`](cable_test_sheets.pdf) shows the ring's place at full size. **Cut the pod's air openings into the box's walls too:** the fan's noise comes out there.
- A closed can or tube, 80 across and 80 high, on the lid as the tower, and a board of 177 × 132 above it as the display.
- Soft foam rings between ring and lid, and foam or a cover below the ring, so that no sound comes from inside the box.
- For the servo test: the two servos (A1 in [pod parts](../parts.md)), one of them screwed to the tower. For B, tower and head must stand on the same lid, the head only on its tape and pad. Without them, do that step later. The other steps do not need them.
- Power: the pod's battery output with its 2 A fuse, as in the robot. On USB power alone the speaker may be quieter.

**The ring:** the side with the Seeed logo faces the sound. **The 3.5 mm socket stays empty,** or the speaker is silent. Listen first if our speaker (8 Ω, 3 W) sounds clean: Seeed names only 4 Ω. **Set the volume limit first** ([sound](../details/sound.md)): the amplifier can give three times what this speaker takes.

**The ribbon:** power off before you plug or unplug it. Open the latch first. If it needs a fold as in the robot: only once, around a card 1 thick, never pressed flat, and at least 5 from the sockets.

## Preparation

1. Load the firmware with six channels: `dfu-util -R -e -a 1 -D respeaker_flex_usb_c16k6ch_v1.0.5.bin`. Channels 3 to 6 are the raw microphones. Look on the maker's GitHub page for the newest version with this kind of name. **Only names with `usb_c`:** `l` is
   for the straight microphone bar. After the test load `respeaker_flex_usb_c48k2ch_v1.0.5.bin` again.
2. Find the board's card number with `arecord -l`, and use it in place of `3` below.
3. Record 10 s: `arecord -D plughw:3,0 -c 6 -r 16000 -f S16_LE -d 10 quiet.wav`
4. Read the level: `sox quiet.wav -n remix 3 4 5 6 sinc 300-4000 stats`. Use the line `RMS lev dB`: for a voice the lowest of the four numbers, for a noise the highest. For step 4 use `Pk lev dB`, without `sinc 300-4000`.
5. If the raw channels are silent, open them in `alsamixer`. **Write down all settings and never change them between two recordings.**
6. Note the direction the board shows when you stand straight in front: that is zero. `python xvf_host.py DOA_VALUE` gives 0 to 359, and 1 behind it when it hears speech.

**The voice for all steps:** normal, about as loud as at a table, 1.2 to 1.6 m above the floor. The box stands about 130 above the floor, as on the rover.
First record it at 1 m and at 3 m in a quiet room. "Voice" below is this level.

## The test, once for each place

| # | Record | Pass | If it fails |
| --- | --- | --- | --- |
| 1 | everything off, quiet room | voice at 3 m at least 15 dB above it | the room is too loud, or a gap at the foam rings |
| 2 | fan at full speed | voice at 3 m at least 10 dB above it, and 18 of 20 short commands understood at 3 m | close the ring from below, foam round the fan's grille, slower fan while listening. Then another place |
| 3 | pan and tilt moving slowly, one after the other | voice at 1 m at least 10 dB above it, and 17 of 20 commands understood at 1 m | for B, find the way of the noise first: hold the head by hand 10 above the lid and record again. Quieter: it comes through the lid, so softer or less tape under the head. The same: it comes through the air. Then soft washers under ring and servo tray, slower movement. Last: the robot holds still while it listens |
| 4 | speaker at the loudest volume that we want to use, playing speech | highest peak of every raw microphone at −6 dB or lower (XMOS) | less volume, foam round the speaker. Then the place further from it |
| 5 | the robot speaks for 2 minutes, nobody else does | the recogniser finds no command in channel 1 | less volume, look for rattling parts, foam |
| 6 | **interrupting:** the robot speaks, you say "stop" 20 times | understood in channel 1: 19 of 20 at 1 m, 17 of 20 at 3 m | less volume, then another place. Last: one fixed word stops the speech |
| 7 | **direction:** eight sides, every 45°, at 1 m and at 3 m, five times each | the middle one of five within 20° in front (−45° to 45°), within 30° elsewhere, never front and back mixed up | look at which side fails: is it behind the tower? Then another place |
| 8 | step 7 again at 3 m, front, rear and both sides, with the fan at full speed | within 30° | as step 2 |

- **Why 30° is enough:** the camera sees 91° wide. If the display turns to within 30° of a voice, the person is in the picture.
- **Steps 5 and 6** use recordings: `arecord` runs while the board itself plays the speech (`aplay -D plughw:3,0 speech.wav`). Only sound played through the board can be subtracted.
  Our program cannot listen while it speaks yet ([sound](../details/sound.md)), so nothing has to react in this test.
- **Before step 5** let the robot speak for half a minute. `python xvf_host.py AEC_AECCONVERGED` should then show 1.

**Only if an outside speaker is wanted for music, later:** steps 4 to 6 again with it at its place, first with speech, then with music. Send the same sound to left and right: the maker of the chip takes only the left channel as the sound to subtract. Nobody has shown yet that interrupting works then, also not through the 3.5 mm socket.
**Hearing a piano** is a test of its own: the board's filter is made for speech and may remove notes.

## What the result decides

| Result | Then |
| --- | --- |
| B passes and A2 fails, or B is better by 6 dB or more in steps 2 to 4 | the head on the corner, with the supplied ribbon |
| both pass, with less than 6 dB between them | the user chooses: A2 has nothing outside and fewer parts, B is further from the fan |
| A2 passes and B fails | the ring goes under the lid |
| only A1 passes | the ring stays at the front right |
| all fail in the same step | not the place is the reason: take the fix from that row, then repeat that step |

**The shell is the same for both.** The lid, the inner cover and the head wait for this test.

**After that, once more on a printed draft lid** with the real foam, the real tower and the real servos: steps 2, 3, 6 and 7. Cardboard and a can do not carry vibration as the real parts do.

## Sources

[XMOS: acoustic design guidelines for the XVF3800](https://www.xmos.com/documentation/XM-014888-PC/html/modules/fwk_xvf/doc/user_guide/06_acoustic_design_guidelines.html) (read through a search page, not opened),
[Seeed: reSpeaker Flex](https://wiki.seeedstudio.com/respeaker_flex_introduction/), [its questions and answers](https://wiki.seeedstudio.com/respeaker_flex_faq/),
[firmware and control commands](https://github.com/respeaker/reSpeaker_Flex).
