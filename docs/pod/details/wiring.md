# Pod: wiring and the Pi's sockets

**Every single connection** is in [`wiring.csv`](wiring.csv): both ends, pins, wire size, colour, status. Its source is [`wiring.json`](wiring.json), which also lists open conflicts. After a change run `python3 scripts/wiring_csv.py`. What joins pod and rover, the USB cable (R43) and the charging lead (R50), stands in the [rover's table](../../rover/details/wiring.csv). The pod's 3D viewer (`.venv-cad/bin/python cad/make.py pod view`, then `cad/out/pod/viewer.html`) shows the pod's cables.

## USB plan

| Pi's socket | Pod on the rover | Pod alone on a table | Pod opposite the arm on a table |
| --- | --- | --- | --- |
| Blue 1 | Gemini 2 | Gemini 2 | Gemini 2 |
| Black 1 | hub in the pod: Wi-Fi, voice board | the same | the same |
| Blue 2 | hub on the rover: ESP32, wrist camera, arm's servo adapter | free | arm's servo adapter |
| Black 2 | free | free | wrist camera |
| Current from the Pi, at the camera's peak, limit 1.6 A | 1.3 A | 1.3 A | 1.5 A |

- **One USB cable joins pod and rover.** Unplug it and undo the screws, and the pod comes off as a whole.
- **Wi-Fi extensions:** ask for 24 AWG power wires. At 0.5 A, 1.5 m there and back loses about 0.13 V with 24 AWG and 0.32 V with 28.

The rover's own hub: [rover power](../../rover/details/power.md). If USB is lost, the ESP32 stops the motors by itself.

## Which socket does what

| Interface | Used for | Notes |
| --- | --- | --- |
| PCIe FPC | NVMe SSD on the (D) adapter **on top of** the Pi in `pod_base` | the board is open beside the 40-pin header, so jumper wires leave past its edge |
| USB 3.0 (a blue port, middle pair) | the depth and colour camera | proposed ([pod power](power.md)). Full depth at 30 fps alone is about 430 Mbit/s or more, too much for USB 2 |
| USB 2.0 | wrist camera | through the rover's hub, or straight into the Pi on a table. Flex loop across the wrist joints |
| USB-C | **5 V / 5 A power in** (from UPS Module 3S) | one lead, for the Pi and the Gemini 2 only ([pod power](power.md)) |
| USB ×4 | Gemini 2 (blue), rover's hub (blue), hub in the pod; one free | Add `usb_max_current_enable=1`: without a 5 A USB-C handshake the Pi gives all ports together 600 mA, with it 1.6 A. Expected 1.3 A at the camera's peak, 1.5 A with the arm on a table ([pod power](power.md)) |
| USB hubs | one in the pod, one on the rover | the rover's cable leaves through the floor opening. Neither may feed 5 V into the Pi ([pod power](power.md)) |
| micro-HDMI ×2 | display, on the socket **away from** USB-C (`HDMI-A-2`) | thin round HDMI cable, up the display mast to `display_housing`. Its plug may be 18 wide, and `HDMI-A-1` is only 14.6 from USB-C |
| 40-pin header | pod-UPS gauge on I²C (GPIO 2, 3), servo adapter on UART0 (GPIO 14, 15) | no pin is used twice; no HAT. The header never feeds the Pi. For the first sound tests on the desk also the microphone and the amplifier, on I²S (GPIO 18–21). Ordinary jumper plugs fit on both rows with the M.2 board on (user's photo) |
| I²S (overlay) | desk tests only: mic capture (left channel) and amplifier | `snd_rpi_googlevoicehat_soundcard` overlay, see [sound](sound.md) |

## The 40-pin header

**The whole 40-pin header.** The user left the sound wiring to us, so this table replaces their first wiring. Bold pins are used, all others stay empty.
The microphone and amplifier rows are for the first tests on the desk only; in the finished pod these pins stay empty.

| Odd pin | Goes to | Even pin | Goes to |
| --- | --- | --- | --- |
| **1** 3.3 V | microphone VDD, never 5 V | **2** 5 V | amplifier VIN, 0.3–0.4 A at full volume |
| **3** GPIO 2, SDA | battery gauge | 4 5 V | – |
| **5** GPIO 3, SCL | battery gauge | **6** GND | servo adapter |
| 7 GPIO 4 | – | **8** GPIO 14, TXD | servo adapter TXD |
| 9 GND | – | **10** GPIO 15, RXD | servo adapter RXD, through 1 kΩ |
| 11 GPIO 17 | – | **12** GPIO 18 | microphone SCK **and** amplifier BCLK |
| 13 GPIO 27 | – | **14** GND | battery gauge |
| 15 GPIO 22 | – | 16 GPIO 23 | – |
| 17 3.3 V | – | 18 GPIO 24 | – |
| 19 GPIO 10 | – | 20 GND | – |
| 21 GPIO 9 | – | 22 GPIO 25 | – |
| 23 GPIO 11 | – | 24 GPIO 8 | – |
| 25 GND | – | 26 GPIO 7 | – |
| 27 GPIO 0 | keep free: reserved for HAT boards | 28 GPIO 1 | keep free: reserved for HAT boards |
| 29 GPIO 5 | – | 30 GND | – |
| 31 GPIO 6 | – | 32 GPIO 12 | – |
| 33 GPIO 13 | – | **34** GND | amplifier GND |
| **35** GPIO 19 | microphone WS **and** amplifier LRC | 36 GPIO 16 | keep free: the sound overlay drives it |
| 37 GPIO 26 | – | **38** GPIO 20 | microphone SD, sound into the Pi |
| **39** GND | microphone GND **and** L/R: this selects the left channel | **40** GPIO 21 | amplifier DIN, sound out of the Pi |

- **Pins 12, 35 and 39 each feed two places:** use ready-made one-to-two jumper leads, nothing soldered.
- **Pin 2 only takes power out of the Pi.** This is not the rejected idea of feeding the Pi through it.
- **Battery gauge:** the UPS's own, on pins 3, 5 and 14, built by the user, and it works. Set the UPS's I²C selector to 3V3, and measure SDA and SCL first: 3.3 V at most ([bench test](bench-test.md), step 1).
- **When the voice board comes** ([sound](sound.md)), the microphone and the amplifier go, and with them pins 1, 2, 12, 34, 35, 38, 39 and 40.

## The servo adapter

**The pod's servo adapter on UART,** for pan and tilt. The arm's own adapter uses USB ([arm power](../../arm/power.md)).

- **Levels:** the vendor's schematic shows all its logic at 3.3 V, so it is safe for the Pi.
- **Wiring:** jumper in position A, then TXD to pin 8, RXD to pin 10 and GND to pin 6 (the
  vendor joins RX to RX and TX to TX). Its servo voltage never goes to the Pi.
- **Power:** 9–12.6 V into its screw terminal. Its round power jack and USB-C are not used in the
  pod: the HDMI plug needs that space.
- **Protection:** put 1 kΩ in the RXD wire. The adapter drives that wire high whenever it
  has power, and the Pi may be off.
- **Setup:** `dtparam=uart0=on`, port `/dev/ttyAMA0`, serial console off.
- **Still to test:** the servos' 1 Mbit/s on this port. If it fails, use the adapter's USB
  socket, on the hub in the pod.
