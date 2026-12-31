# Pod: power

The pod runs from its own battery, the Waveshare UPS Module 3S with three cells. It gives two outputs: 5 V for the computer side, and the battery's voltage (9 to 12.6 V) for everything else. All currents here are estimates until the [bench test](bench-test.md). Rules for both batteries: [overview](../../README.md).

## The 5 V side

**The plan: a small USB 2 hub in the pod, fed from the UPS's second 5 V output.** The Pi keeps its USB-C lead for itself and the camera.

| 5 V output of the UPS | Feeds | On average, Pi busy | Camera at its peak | Limit |
| --- | --- | --- | --- | --- |
| Socket marked 5V, the lead to the Pi's USB-C | Pi 5 and SSD 2.4 to 2.8 A, Gemini 2 0.4 A (peak 1.3 A) | **2.8 to 3.2 A** | 3.7 to 4.1 A, short | 3 A per contact (JST) |
| 8-pin header, one 5 V and one GND pin | USB hub: Wi-Fi 0.5 A, the hub itself 0.1 A | 0.6 A | 0.6 A | not published; we use at most 1.5 A |
| Both together | | 3.4 to 3.8 A | 4.3 to 4.7 A | 5 A (Waveshare) |

- **Without this hub** the Pi's lead would carry 3.3 to 3.7 A on average. And at the camera's peak the Pi's sockets would have to give 1.8 A, camera and Wi-Fi together: more than their limit of 1.6 A.
- **Still tight:** with the Pi fully busy the lead can pass 3 A. If the test shows more than 3.0 A over 10 minutes, limit the Pi's clock speed in software.
  The last resort is joining both 5 V outputs into one cable: commit c30aa9f has that plan and its test. The hub then needs another supply.
- **No new danger of feeding the Pi backwards while the pod is off:** hub and Pi hang on the same regulator and the same switch.
- **Setting:** `usb_max_current_enable=1`. The Pi then gives 1.6 A to all its sockets together, and the Gemini 2 needs 1.3 A at its peak.

The hub itself and its back-feed test: [pod parts](../parts.md), A4.

## The battery output (BAT), 2 A at most

| On the BAT socket, battery at 9.9 V | Usual | Loud speech, tilt holding the display 30° down |
| --- | --- | --- |
| 5 V converter for the display | 0.5 A | 0.5 A |
| Voice board, through its 12 V terminal ([sound](sound.md)) | 0.1 A | 0.6 A |
| Pan and tilt servos, holding | 0.7 A | 0.7 A |
| **Together** | **1.3 A** | **1.8 A** |

- **A stalled servo draws 2.7 A,** and both together with the display about 6 A. So both servos get a limit, stored in the servo: [pan and tilt](pan-tilt.md).
- With both servos at their limit, the socket gives 1.8 A, or 2.3 A for a moment during loud speech.
- **One 2 A slow fuse** in the + wire, in a holder in the wire, at most 32 × 12 × 12. It stands upright in the pod's left rear corner (x −75 to −63, y 66 to 78), cap up,
  under a small door in the inner cover. **The lid lies over that door,** so changing the fuse means opening the pod ([pod body](body.md)). Behind it, two lever connectors split the wire in three: display converter, servo adapter, voice board.
  The UPS board itself has no 2 A limiter on this output in Waveshare's schematic, so only the servo limits and this fuse keep the current near 2 A.
- **The piece without a fuse:** red wire, **84 long in the drawing,** measured along the wire from the UPS's socket to the fuse holder: 50 to the small 2-way connector beside the UPS, 34 from there to the holder.
  - **Cut both leads short:** the BAT lead's red wire to about 65 from its plug, the holder's lead on this side to about 60 (VERIFY, the holder is not bought), both with the 11 that are stripped for the connector. That makes at most 105. **Hold each lead in place first, then cut:** too long can be shortened, too short cannot.
  - Wire it with **no cells in the UPS.** Wrap this piece in black cloth tape, tape it to the left wall, away from screws and edges. Nothing moves there. No nick in the insulation, no loose strand outside the connector.
  - **Does the UPS protect it?** Partly. Waveshare's schematic shows a battery protection chip (S-8254AA) in front of this socket. Its trip current is not stated; from the two 0.01 Ω resistors we expect tens of amperes (VERIFY). So it may stop a hard short, but it does not replace the fuse.
    In the same schematic the push switch cuts this socket off. Measure it once: 0 V with the switch off.
- **If the fuse opens:** the display goes dark, the voice board loses its supply, and the servos go limp: the display sinks to its stop.
  The Pi keeps running on its own output. It sees that the servos no longer answer, and should send a message over Wi-Fi. Find the cause before
  putting in a new fuse, never a bigger one. Switch off and unplug the charger before you open the pod; the cells stay live.
- **Display:** the converter gives a fixed 5 V, 1.5 A continuous or more. Leads of 24 AWG or thicker, fine-stranded. Do not power the display from a USB
  socket. Nothing goes into its USB socket for touch.
- **UPS cells:** the acrylic panels are removed, so `pod_middle_plate` covers the bare cells. Never run the pod without it. Do not tap the cell holder for more current.

## Run time and charging

| Three 35E cells, down to 9.9 V | Power | New cells | Cells at 80 % |
| --- | --- | --- | --- |
| Waiting, face on | 19 W | 1 h 35 | 1 h 15 |
| Talking and looking, half busy | 28 W | **1 h 05** | 50 min |
| Everything busy: cameras, speech, pan and tilt | 33 W | 55 min | 45 min |

**The target of 1 h is met with new cells, and falls to about 50 minutes as they age.** These are calculations. `scripts/ups_capacity_test.py` measures the real pack.

- **Charging and running at the same time:** yes, Waveshare allows it. Its schematic has no charging circuit: the 12.6 V charger feeds the pod directly, and only what is
  left goes into the cells. If the pod needs more than the charger's 2 A, the cells add the rest.

| With the charger plugged in | What happens |
| --- | --- |
| Pod switched off | full in about 2.5 h |
| Waiting, 19 W | charges slowly, about 0.3 A: 9 h or more |
| Talking, 28 W | the cells still lose about 0.5 A: empty after about 6 h |
| Everything busy, 33 W | empty after about 3 h |

- **So on the charger the pod can run for hours, but it fills up only while waiting or off.** Turning the display's brightness down helps most.
- **On the rover** the same charger goes into the round socket at the front ([charging and dock](../../rover/details/dock.md)), on a table straight into the pod.
- **The jack should be dead without a charger.** Waveshare's schematic shows a circuit at the input (M1, Q2, Q3) that lets current in and not out, marked "option". Its photo shows the parts fitted.
  **Test on ours:** no charger, pod on, 1 kΩ across the jack's two contacts: below 1 V. If it is more, tell us before the lead is bought: it then needs a fuse at the pod.
- **No stronger charger:** Waveshare allows only 12.6 V / 2 A, and 2 A is also the cells' limit.
- **Ageing:** a charger that stays plugged in holds the cells at 4.2 V each. Lithium cells age faster that way: stored full at 25 °C for a year they keep about 80 %,
  at 40 % charge about 96 % (Battery University). Samsung's charging rule also ends at a small current, and a running pod can hide that moment from the charger.
- **Rule: do not leave it plugged in for good.** The Pi reads the gauge and tells the user when to unplug, at about 90 %, and when to plug in again. With the pod off, unplug when the
  charger's light turns green. Optional extra, not in the plan: a mains plug that the Pi switches by itself.
- **The gauge** measures the current in or out of the cells, up to 3.2 A. Nearly empty with everything busy, 3.3 A is possible: it then shows too little.
- **After a complete discharge** the UPS may give no output until its BOOT button is pressed (Waveshare). It is inside the pod. So the Pi must shut down in time.

## Low battery

Proposed. Software acts first, and the pack's own cut-off comes last. The Pi reads the UPS's gauge and publishes `sensor_msgs/BatteryState`.

| Level | The pod does |
| --- | --- |
| 11.4 V, averaged | say so |
| 10.2 V for 5 s | say so again, look straight ahead, then pan and tilt torque off |
| 9.9 V for 30 s | the Pi shuts itself down |
| 8.4 V (2.8 V per cell) | the UPS switches itself off; Waveshare gives no voltage |

**Switch the pod off after the Pi has shut down.** It still feeds its display and hub, and drains the battery to its cut-off.

## Cells

The UPS module takes **18650 only**. A 21700 cell (21.2 × 70.2 mm) will not fit
the 18.4 × 65.0 mm bays; do not substitute it.

| Cell | Capacity | Discharge | Note |
| --- | --- | --- | --- |
| Unbranded 18650, 10C | 2500 mAh | 25 A | works; shorter cycle life |
| Samsung INR18650-35E | 3500 mAh | 8 A continuous | tier-one; ~40% more runtime. 13 A only for a short time (Samsung's specification, item 3.8) |
| EVE INR18650/35V | 3500 mAh | — | equivalent class |

Pack energy: 27.8 Wh at 2.5 Ah, 38.9 Wh at 3.5 Ah. Verify any cell before use:
3.4–3.6 V on arrival, no spot-weld marks, manufacturer marking present.

For the pod, at most about 3.3 A, the 35E is strong enough. For the rover it is not: [rover power](../../rover/details/power.md).

**Sources:** [UPS page](https://www.waveshare.com/wiki/UPS_Module_3S), [UPS schematic](https://files.waveshare.com/wiki/UPS%20Module%203S/Ups01.pdf),
[Pi 5 USB power white paper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf),
[JST XH](https://pcb.mit.edu/labs/lab_01_KiCAD/eXH.pdf),
[ageing of full cells](https://batteryuniversity.com/article/bu-808-how-to-prolong-lithium-based-batteries).
