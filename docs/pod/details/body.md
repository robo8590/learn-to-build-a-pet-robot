# Pod: body, and what lies where

Numbers: `POD_BASE_*` in `cad/pod/interface.py`, the rest in `cad/pod/params/`; the printed parts are in `cad/pod/parts/`.

On the rover it stands at the rear of the upper plate, X −120 to +40.

## Shell

- **Pod Base (`pod_base_shell` + `pod_base_lid`, printed PETG):**
  `160 × 184 × 70 mm`, walls and floor 3, lid 4 with ribs 6 deep. Five posts each hold a
  M3 insert for a lid screw and a captive M4 nut. The rover bolts to the four corner posts
  from below (`POD_BASE_BOLTS`: `X = −112` and `+32`, `Y = ±84`). The fifth post was for the table foot, which is no longer used. Fix each nut
  with a drop of glue before the boards go in. The bolts are M4 × 16 knurled thumb screws (head at most 16 wide and 10 high) with a spring washer each,
  turned by hand, no tool. Snug only, about 0.5 N·m: they squeeze the 5 mm of plastic under the nut.

## Inside, in four storeys

| Storey | What lies there |
| --- | --- |
| Floor | Right: `pi5_board` with `nvme_ssd` on top, USB sockets to the rear, HDMI and USB-C to the middle. Left: `pod_ups`, its four sockets to the rear. Between them `servo_bus_adapter`. Left rear corner: fuse and two 5-way lever connectors, wires up. Beside the UPS at the left wall: one 2-way connector for BAT. Left front: `pod_buck` on its edge. Front wall: `speaker_driver`, and two 2-way connectors for the display's 5 V beside the Pi |
| `pod_cable_tray`, z 24 to 38 | over the servo adapter. Holds the HDMI cable's spare: one turn round its rib is 137, four fit. Beside it a channel for the power wires |
| `pod_middle_plate`, z 38 to 40 | covers the bare cells. Carries the voice board, holds the four cables to the display side by side, and stores the spare of the camera's cable round a drum. In front of it, above the speaker, the USB hub on `pod_hub_holder` |
| `pod_inner_cover`, z 57 to 59 | one flat plate over everything, four M2.5 screws. It comes off without unplugging a cable. `pod_cover_door` lifts out by a tab of black cloth tape: fuse and lever connectors lie under it, the cells stay covered. **The lid lies over it,** so the lid must come off first; the door only saves the cover's four screws |

Lengths in the pod's frame: from its centre, +X front, +Y left, z from its underside.

- **The USB hub's sockets** (x 31.5 to 63.5, y −52 to 55), VERIFY on the hub:

| Socket | Use |
| --- | --- |
| side, y −30 | Wi-Fi extension, straight plug |
| side, y −5 and y 21 | free |
| end, left | voice board |
| end, right | the hub's own cable and its micro-USB input |

## Air, jack, switch and openings

- **Air:** in through five slots in the front wall, above the Pi's boards, to the hole in the M.2 board over the cooler's fan. Out through nine slots in the right wall, below that board.
  Six slots in the left wall, near the front, let air in for the UPS and the converter; the nearest is 74 from a sound hole. No fan blows on the microphone's side. **Check once with a strip of paper** that air really goes in there, and read the UPS's temperature in the bench test. **Not measured:** the owned cooler is not the drawn one. Check the Pi's
  temperature at full load with the lid on (`python scripts/ups_status.py` and `vcgencmd measure_temp`).
- **Charging jack and switch** sit straight in the 3 thick walls: the jack in the rear wall (hole 8.2, y 59.5, z 28), the switch in the left wall (hole 12.2, x −55.5, z 33).
  **Test the fit before the shell is printed:** we do not know yet if either part has a thread and nut.
- **Cables to the outside:** to the display up through the lid's slot, under the slit collar `pod_lid_collar`; Wi-Fi through a slot in the right wall behind the mast (below); to the rover down
  through an opening in the floor.
- `wifi_adapter` outside, on the Wi-Fi mast (below).

## Wi-Fi mast

- **Wi-Fi mast (`wifi_mast_bracket`, `wifi_mast_post`):** at the right rear corner, adapter
  upright, 40 to 176 above the lid. Metal weakens the signal, and USB 3 sockets and cables make
  noise at 2.4 GHz.
  - The bracket is fixed with four M3 screws into the pod's corner post. The post comes off with
    two M3 × 16 screws, with the lid closed. Those two use steel nuts, which do not wear out.
  - A USB 2.0 extension of 0.5 m runs from the pod's hub through an opening at the pod's corner straight into the holder, without a duct outside (decided by the user, 2026-12-30).
    The opening is a slot in the right wall, 6 wide and open at the top (x −60.5, from z 50), so every plug passes; lid and foam close it. About 270 of the 500 are used. The rest lies in two flat turns above the drum.
  - **The mast reaches 26 behind the plates.** Allow for it when reversing and docking. It stays
    inside the wheels' outer faces at the side.
  - Do not lift the robot or pod by it. On a table, a push of about 6 N at its top can tip the
    pod (estimate).
- **The mast stays on the pod,** on the rover and on a table.
- **Carry the pod with both hands under the shell,** never by the microphone head, the display or the Wi-Fi mast.

## Fixing the Pi

- **Fixing the Pi:** the M.2 board already uses the Pi's four holes, so the stack stands on
  four M2.5 standoffs. The stack never comes apart:
  1. Turn the stack over. Replace the four screws under the Pi, **one at a time**, with M2.5
     male-female standoffs, 6 mm body and 6 mm thread. The thread goes up through the Pi and
     4.4 into the brass spacer.
  2. With the pod off the rover, stand the stack on the shell's floor, over the four holes.
  3. From below, start four M2.5 × 6 flat-head screws by hand, then tighten. They hold 3.1
     in the standoffs and end flush with the floor.

## Taking it apart, and opening it

- **Order for taking out:** inner cover, voice board, hub, hub holder, middle plate, cable tray, UPS. Then the Pi, the servo adapter and the converter are free. Each lifts straight up. Before the cable tray: servo adapter's two wires out of the lever connectors, they run through a hole in the tray.
- **Opening the pod, also for the fuse:** Pi shut down, pod switched off, charger unplugged, arm moved clear of the pod. The cells stay live. **Hold or support the display
  and lid the whole time:** tipped back, their weight pulls the open pod over backwards on a
  table (estimate). On the rover they reach 289 behind the pod. Lift the
  microphone head off its tape first: it covers a lid screw. It hangs on its cord, and its ribbon stays plugged in. Undo
  five M3 screws, lift the lid 12, then tip it back over the rear wall. This uses 34 of the
  40 spare length stored in each cable. The ribbon needs 113 of its free 156.
  To go deeper: peel the ribbon's tape off the inner cover, undo its four screws, and slide ribbon and cables out through its opening. Unplug the ribbon at the voice board only if the lid must come off completely.
  Only the rover's USB cable goes down through the floor, so unplug nothing else for this.
- **The display module stays on the pod.** The pattern that holds it (four M3 at `(±30, ±30)`, two pins, at X −45 on the lid) is now only for building and repair, no longer for
  swapping. The cables go through the open 18 × 32 slot, without a connector block or ports.

The steps, also for the fuse: [pod assembly](../assembly.md), "Opening it later".

## Weight and tipping (estimate)

| Part | Mass |
| --- | --- |
| Pi, cooler, SSD, M.2 board | 130 g |
| UPS module with its cells | 210 g |
| Shell, lid, holders, speaker, servo adapter, converter, fuse, screws | 700 g |
| Voice board and USB hub | 110 g |
| Microphone head | 50 g |
| Display (230 g, weighed by the user), its housing and yoke | 450 g |
| Display mast with pan parts, two servos, two bearings | 470 g |
| Camera with rail and adapter (Gemini 2: 97 g) | 135 g |
| Wi-Fi adapter and mast | 200 g |
| **Pod** | **2.46 kg** |

**VERIFY: weigh it when it is built,** then correct the list in `cad/pod/params/movement.py` (`POD_MASS_EST`) and run the checks again.

- **On a table** the pod stands without a foot: about 2.46 kg by our estimate (above). It tips over at a push of about 5 N at the top of the display when that is turned far to the side,
  or 5.5 to 7 N when it looks straight ahead; or when the pod is tilted by about 28°. Hold it when you press on the screen.

## On the rover, or alone

| Combination | Use |
| --- | --- |
| Pod alone on a table | chat, "look and …" (the camera's colour image) |
| Pod opposite the clamped arm on a table ([arm body](../../arm/body.md)) | tests and training with both cameras |
| Arm and a laptop | first tests and calibration |
| Pod and arm on the rover | mobile manipulation (current CAD assembly) |

- **Before lifting the pod off:** switch it off, press the rover's button, and unplug the USB cable and the charging lead. The loose plug goes into its clip on the upper plate.
- **Never plug or unplug a servo lead with the power on.**
- **Pod on the rover:** four M4 thumb screws from below, one USB cable and the charging lead.
