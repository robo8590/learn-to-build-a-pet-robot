# Pod: power test on the desk

**Before the camera and the hub are built in.** It releases the supply plan, the fuse and the torque limits.

Everything runs from the pod's own UPS, the battery side through the 2 A fuse as in [servo setup](servos.md). **No other 12 V supply is needed.** Use a USB-C power meter for 5 A in the Pi's lead. Shut
the Pi down and switch the UPS off before each change.

1. UPS alone, nothing in its sockets: set the I²C selector to 3V3 with the UPS off. Then switch on and find the header's 5 V and GND pins with the meter. Mark the hub lead's plug: reversed, it puts 5 V in the
   wrong place. Measure SDA and SCL against GND: **3.3 V at most.** More could damage the Pi: then do not connect the gauge, and tell us.
2. Servos, one at a time, before both are connected together. `scripts/arm_servos.py new` has written the registers of [pan and tilt](pan-tilt.md). Hold the horn still with a lever, command a move, and read the current from
   register 69, without its bit 15: that bit only shows the direction. Pass: tilt 0.8 A or less, pan 0.4 A or less, and the servo gives up after about 2 s.
   Then raise register 48 to **500, not 1000,** for a moment: register 28 must switch the servo off after 0.5 s. At 50 % a stalled servo takes about 1.4 A. That is above both protection currents
   and still below the socket's 2 A. Then let tilt hold 3.4 kg·cm for 10 minutes, for example 340 g on the lever, 100 from the shaft.
   **This step needs the program for pan and tilt, which is not written yet** ([open items](../open.md)). `arm_servos.py` cannot do it.
3. Put a ready-made USB load of about 1.3 A (5 V, 10 W or more; it gets hot) on a blue socket. Run the Pi at full load with SSD, Wi-Fi, display and sound for 30 minutes.
4. Pass: all plugs at most warm, `get_throttled` = `0x0`, `EXT5V_V` at least 4.9 V, no USB drop-out, at least 4.75 V at the Wi-Fi adapter.
5. Repeat with the real camera, depth and colour at 30 fps, at 5 Gbit/s. There the lead's 10-minute average must stay at 3.0 A or less.

Never put the UT33D in series at full load: its 10 A input allows under 10 s.

## Other tests on the desk that are still open

- [ ] Sound on the bench: play and record together at 48 kHz with the `googlevoicehat` overlay on the Pi 5, and look for the 100 kΩ on the microphone board ([sound](sound.md)).
- [ ] Bench-test the Waveshare 7inch HDMI LCD (H) on the Pi 5: forced `video=HDMI-A-2:1024x600@60`, picture from power-on with nothing in `HDMI-A-1`, and TTS playback through the voice board and the single `3 W 8 Ω` speaker in `pod_base`.
- [ ] Test the servo adapter on the Pi's UART at 1 Mbit/s, with 1 kΩ in the RXD wire ([pod wiring](wiring.md)).
- [ ] Buy the display's fixed 5 V converter and test it under load before connecting the display ([pod power](power.md)).
- [ ] Camera: once it is here, test depth and 1080p colour at 30 fps together on the Pi 5, with the real cable and Wi-Fi connected, while it can still be returned. Watch for USB drop-outs and `get_throttled` ([pod power](power.md)), and check that its USB 3 cable does not disturb 2.4 GHz Wi-Fi.
- [ ] Measure the CF-922AC with its antennas up, and check its Wi-Fi strength on the mast.
