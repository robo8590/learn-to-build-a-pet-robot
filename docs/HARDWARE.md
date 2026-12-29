# Sparky Hardware — Mobile Platform

Build sheet for the Raspberry Pi 5 robot platform: parts, power, movement, and
body. This is the lab platform used to learn ROS 2 and movement; it is **not**
assumed to become Sparky's final body. For the application architecture see
[`ARCHITECTURE.md`](ARCHITECTURE.md); for install steps see [`SETUP.md`](SETUP.md).

Status: parts selected against local availability; dimensions and masses are
targets until the frame is built.

## 1. Goals and non-goals

| Goal | Detail |
| --- | --- |
| Learn ROS 2 properly | SLAM, Nav2, tf, odometry, docking |
| Indoor navigation | room to room, not a desk toy |
| Holds a screen | display for face/status; driven by the Pi |
| Carries an arm later | mounting points and power reserved now |
| Self-docking | charge contacts and battery telemetry from day one |

| Non-goal | Why |
| --- | --- |
| Balancing / two wheels | explicit deferral; a balance loop would have to live on an MCU and is a separate project |
| Legs / wheel-legged | open-source reference exists (Upkie) but out of scope |
| LanderPi / M3 Pro clone exactness | capability parity with local parts and our own ROS 2 distro |
| Becoming Sparky's final body | separate future decision |

## 2. System split

| Raspberry Pi 5 8 GB | ESP32-S3 |
| --- | --- |
| ROS 2 Jazzy | 500–1000 Hz motor loop |
| Nav2, SLAM, AMCL | 4× encoder read (PCNT hardware) |
| Camera (RGB-D + RGB), vision | 4× wheel PID |
| Sparky stack (ASR, TTS, LLM client) | Mecanum inverse kinematics |
| Display, audio, **SO-ARM101 + display tilt (STS3215)** | Odometry integration → `/odom` |
| Head battery / docking state machine | IMU, robot battery gauge |
| | Watchdog: stops motors if the Pi stalls |

Linux scheduling jitter cannot close a motor loop, and a Pi hang must not leave
the robot driving. This split is the reason for the second MCU.

## 3. Parts

### 3.1 Existing

| Part | Role |
| --- | --- |
| Raspberry Pi 5, 8 GB | compute |
| Aluminium active cooler (Hshop) | cooling, between the Pi and the M.2 board. Not the Raspberry Pi model; the shop gives no size |
| Waveshare PCIe-to-M.2 (D) adapter | NVMe over PCIe FPC, on top of the Pi on four brass spacers, with its own 40 mm cable |
| Lexar 2280 250 GB NVMe | boot + ROS 2 workspace |
| Waveshare 7inch HDMI LCD (H), no case (Hshop 14628) | face/status display — 1024 × 600 IPS, 5-point capacitive touch, HDMI + VGA, 5 V from UPS Module 3S (§4.2) |
| INMP441 I2S MEMS mic module (standalone breakout, Hshop) | ASR input (left channel only), round 18 mm board, on cable in `pod_base` front port to the Pi 40-pin; `snd_rpi_googlevoicehat_soundcard` is a *software* overlay only — **no audio HAT board exists in the build** (§6) |
| Comfast CF-922AC USB Wi-Fi adapter | network. Required: the user found the Pi's own Wi-Fi too weak with the hardware attached. On a mast at the pod's right rear corner (§9.6) |
| 1× mini speaker 3 W 8 Ω enclosed (Hshop, 31 × 70 × 16.65 mm) | TTS output, mounted inside `pod_base` front bay, driven by compact 3 W audio amp (§6) |

### 3.2 Drivetrain and control

| Part | Qty | Spec |
| --- | --- | --- |
| GB37-520 gearmotor | 4 | 12 V, 333 RPM, 30:1, Hall AB encoder |
| Mecanum wheel | 4 | 80 mm Ø × **37.4 mm wide** (hshop drawing), L+R pairs, 6.7 mm hex bore |
| Motor bracket | 4 | 37 mm, 3 mm steel L-bracket (hshop drawing matches `cad/params.py`) |
| Coupling | 4 | 6 mm bore × 12 mm hex × 18 mm long (hshop 12×18 listing). **Does not match the part owned**, which is 6.7 mm hex × 19 mm long like the wheel's bore; to fix with the rover work |
| Base plate | 1 | 300 × 236 × 2 mm aluminium, cut from `cad/out/` |
| Upper plate | 1 | 300 × 236 × 3 mm aluminium, cut from `cad/out/` |
| Standoff | 4 | M3, 60 mm, aluminium |
| BTS7960 H-bridge module | 5 | one spare |
| MKE-K01 ESP32-S3 dev kit | 2 | N4, DevKitC-1 compatible, one spare |
| MPU6050 | 1 | 6-axis IMU, I²C |

### 3.3 Sensing and power

| Part | Qty | Spec |
| --- | --- | --- |
| Depth and colour camera | 1 | one camera for both, on top of the display: Orbbec Gemini 2, the user's choice, **not ordered**. 90×25×30 mm, 97 g, USB 3, depth 91×66°, colour 1080p at 30 fps with 86×55° (§9.6). It is also the only obstacle sensor |
| Wrist RGB camera | 1 | confirmed by the user. USB board 32 × 32 (size VERIFY, not ordered) in the SO-ARM101's official 32 × 32 mount on the gripper. For table use the same board also fits `wrist_cam_stand` (§9.7) |
| 12 V STS3215 C018 servo | 8 | 6× SO-ARM101 joints (`1:345`) + display pan (ID8, mast base) + display tilt (ID7, mast cradle) (§9.5) |
| Waveshare Bus Servo Adapter (A) | 1 | TTL servo bus interface in `pod_base`, on the Pi's UART (§5); powers the two display servos from the pod UPS battery output |
| Compact 3 W audio amp | 1 | I²S mono 3 W amp (MAX98357A board, Hshop) in `pod_base` driving the single 3 W 8 Ω speaker |
| USB 3 cable, A to C, 1 m | 1 | powered hub → camera, through both joints; the length to the hub is not measured (§4.2). Thin and flexible, about 4.5 mm (§9.6) |
| Small 5 V converter, fixed output | 1 | for the display, in `pod_base`: 9–12.6 V in, 5 V, at least 1.5 A continuous, or 2 A if it also feeds the Wi-Fi adapter. Not bought (§4.2) |
| Powered USB hub | 1 | proposed: for both cameras and the ESP32, on the rover and on a table (§4.2). Not bought |
| Waveshare UPS Module 3S | 2 | one in the pod, one in the rover (one owned). 3S Li-ion, charge+balance+I²C gauge + regulated 5 V, 5 A at most; battery output 2 A at most (§4.2–4.3) |
| 18650 Li-ion cell | 6 | three per UPS, 2.5–3.5 Ah per cell, see §3.5 |
| Load-switch / eFuse board | 1 | **open:** no board found without soldering. A study checks whether it is still needed with the bigger battery (§4.3) |
| E-stop mushroom switch, Ø22 | 1 | proposed: one piece, two normally closed contacts, at the rear between the plates (§4.3, §9.10). Buy nothing yet |
| DC charge inlet, panel jack | 1 | Charger input **only** (fused 3 A) — never the motor bus |
| Hold-up capacitor | 0 or 1 | 2200 µF low-ESR on the 5.1 V Pi rail. **Proposed: leave it out.** It has no place in the pod and no wiring. Look again only if the bench test (§4.2) shows dips |
| TVS diode | 1 | ≥15 V standoff on the 12 V bus (brush transients) |
| Fuse, switch, XT60, 16 AWG | — | 15 A motor bus; 2 A slow at the pod UPS's battery output (§4.2); 3 A charge branch; two of 3 A for the arm (proposed, §4.2) |

### 3.4 Deferred subsystems

| Part | Decision |
| --- | --- |
| Arm | **SO-ARM101** follower (6-DOF + gripper, 12 V STS3215 C018) deck-mounted in front of the pod (§9.5) |
| Depth camera | RGB-D on the display (above); replaces the removed 2D lidar for vision-only navigation |
| Charging dock | Phase 2, §10 |

### 3.5 Cell selection

The UPS module takes **18650 only**. A 21700 cell (21.2 × 70.2 mm) will not fit
the 18.4 × 65.0 mm bays; do not substitute it.

| Cell | Capacity | Discharge | Note |
| --- | --- | --- | --- |
| Unbranded 18650, 10C | 2500 mAh | 25 A | works; shorter cycle life |
| Samsung INR18650-35E | 3500 mAh | 8 A continuous | tier-one; ~40% more runtime. 13 A only for a short time (Samsung's specification, item 3.8) |
| EVE INR18650/35V | 3500 mAh | — | equivalent class |

Pack energy: 27.8 Wh at 2.5 Ah, 38.9 Wh at 3.5 Ah. Verify any cell before use:
3.4–3.6 V on arrival, no spot-weld marks, manufacturer marking present.

**One string of the 35E is too weak for the finished rover:** 8 A against 9.5 to 14 A. So the first bench tests get a limit
of **8 A**, and the plan for the rover is a stronger pack (§4.3, proposed).

## 4. Power

### 4.1 Pack

3S Li-ion: 9.0–12.6 V, chosen because it matches 12 V motors without a
converter. 2S underdrives them; 4S overvolts by 35%.

| Capacity | Energy | Mixed runtime |
| --- | --- | --- |
| 2.5 Ah | 27.8 Wh | ~1.0 h |
| 3.5 Ah | 38.9 Wh | ~1.4 h |

Runtime assumes ~12 W of compute (Pi 5 + NVMe + depth/wrist cameras + buck losses)
plus ~1 A of motor current at indoor speeds. The display adds ~4 W
continuous (0.85 A at 5 V, VERIFY) — budget roughly a quarter off the
runtimes below with the panel fitted and lit.

### 4.2 Rails

| Rail | Source | Load |
| --- | --- | --- |
| 12 V (9.0–12.6 V) | pack via 16 AWG + 15 A fuse + switch + e-stop + load-switch/eFuse (§4.3) | BTS7960 ×4 (rover); the pod has its own supplies, see below |
| 5 V / 5 A | **Waveshare UPS Module 3S direct regulated 5 V output** (no external buck) | Pi 5 through USB-C. The lead is over its plug's rating; see below. The display has its own 5 V converter |

**Pod power (round 2, updated with the Wi-Fi adapter; estimates until bench-tested):**

| Supply | Feeds | Limit | Expected |
| --- | --- | --- | --- |
| UPS 5 V, one XH2.54 lead | Pi 5, NVMe, Wi-Fi, touch, amp | 5 A (module); 3 A per XH2.54 contact with 22 AWG wire (JST) | 3.4–3.8 A with both cameras on the hub, 4.1–4.5 A without the hub: **over the plug rating** both ways |
| 5 V converter, fed by the UPS battery output | 7" display | behind the shared 2 A fuse | 0.75–0.85 A (vendor FAQ), about 0.5 A at the battery |
| UPS battery output, XH2.54 | the converter, and the display pan and tilt servos through the servo adapter | 2 A (vendor) | under 1.5 A moving; one stalled servo alone draws 2.7 A |
| Separate 12 V supply | the arm, all six servos | two feeds, 3 A each (below) | about 1 A with little load, 4.5 A at full reach with 250 g; never from the pod UPS |

- **Why the display has its own converter:** with the Wi-Fi adapter (0.4–0.5 A, from one
  user's test of the same chip) everything on the module's 5 V would need 5.0–5.4 A of its
  5 A. The converter takes the display off that rail. Use one with a fixed 5 V output: a
  wrongly set adjustable one can destroy the display.
- **A second UPS does not solve this.** It does not fit in the pod, and the Pi would still
  draw through one lead. The rover needs its own UPS anyway, so the full robot uses two.
- **Bench gate (§13):** the single lead is not good enough for full load. Moving both cameras to a powered hub leaves
  3.4 to 3.8 A, so the hub alone does not bring the plug under 3 A. How to fix that is being studied (below).
- **Camera's peak:** the Gemini 2 takes 1.8 to 1.9 W on average, with 1080p colour and full depth
  at 30 fps. Its peak is up to 6.5 W, about 1.3 A, and Orbbec asks for a port that can give at
  least 1.5 A.
  - The estimates above count 0.7 A for a depth camera. At its peak the total could pass 5 A, the
    module's limit, for a moment.
  - The Pi's USB ports would need about 1.9 A together, and they give 1.6 A (table below).
  - So the plan is now: both cameras on a powered USB 3 hub (below). The pod has no space for it.

| Without a hub, on the Pi's USB ports | Current at 5 V | Source |
| --- | --- | --- |
| Gemini 2, peak | 1.3 A (6.5 W); 0.4 A on average | Orbbec datasheet v1.7 |
| Wi-Fi adapter | 0.4 to 0.5 A | one user's test of the same chip; ours is not measured |
| Display's touch | about 0.1 A | our guess, no source |
| **Together, at the camera's peak** | **1.8 to 1.9 A** | |
| All four ports can give | 1.6 A | Raspberry Pi white paper, below |

- **UPS cells:** the acrylic panels are removed, so `pod_ups_cover` covers the bare cells.
  Never run the pod without it.
- **Display lead:** 24 AWG or thicker, fine-stranded because it bends at both the pan and
  the tilt joint, fused at the battery output (below). Do not power the display from
  a Pi USB port. Its touch cable must not feed 5 V back into the Pi: measure the touch
  plug's 5 V pin with only `Power Only` connected, and use a cable with that wire cut if
  it is live.
- **Servos:** set the torque limit of both display servos in firmware so that neither can
  draw stall current.
- **Battery output fuse:** one 2 A slow fuse in the + wire, right at the socket marked BAT.
  The converter and the servo adapter both branch off behind it.
  - Why one: it protects every wire behind it, and the output gives 2 A at most. Two fuses, 1 A for the
    converter and 2 A for the servos, would let 3 A through together, more than the output may give.
  - The price: a fault in the servos also turns the display off. The Pi and the sound keep running.
  - A 2 A fuse does not hold the current at 2 A. It only opens on a real fault, so the servos' torque
    limits are still needed.
  - Place: above the BAT socket, pod frame x 20–52, y 43–55, z 27.5–39.5. The holder may be 32 × 12 × 12 at most: one of
    42 × 12 × 12 fits nowhere near. Tie it to its own leads. Checked against the CAD's boxes and the drawn cable routes,
    not in the real pod. No holder is chosen.
- **Arm:** its 12 V supply plugs into the arm, not the pod. Only data and ground run from
  the servo adapter to the arm; leave the 12 V wire of that lead unconnected. The two
  12 V supplies are then never joined. See the next section.
- Do not tap the pod UPS's cell holder for more current. That bypasses its protection.

- **Wi-Fi extensions:** ask for 24 AWG power wires in both. At 0.5 A, 1.5 m there and back loses about
  0.13 V with 24 AWG, 0.20 V with 26 and 0.32 V with 28, before the plugs. From 5.0 V, 28 AWG falls
  below our limit of 4.75 V at the adapter. This applies to today's wiring too.

#### The arm's supply: proposed, unproven

Never from the pod UPS: its battery output gives 2 A.

- **Two feeds**, each with a 3 A fuse and 22 AWG wire: feed A to servos 1 and 2, feed B to servos 3 to 6. Only the
  supply wire between servos 2 and 3 is cut; data and ground run on. Both feeds share one locking plug that cannot
  go in the wrong way round.
- **Why two:** a servo's own lead and plug carry about 3 A. One feed for all six would pass more than 4 A through the first plug.
- **Gripper:** the 4.5 A below count it without a tight grip: 2.2 A on feed A and 2.4 A on feed B. When it squeezes, it goes up to
  its torque limit. That limit must stay near 0.7 A, or feed B passes 3 A.
- **What the fuses do:** they protect the wires against a short circuit. They do **not** protect a stalled servo.
  A stalled servo takes 2.7 A, so a 3 A fuse stays closed. The servo's own limit must act: DFRobot's page for the
  ST3215 says it switches its output off after 2 s above 2 A. VERIFY on ours, and set the torque limits.

| Arm current (our estimate: 0.18 A per servo, plus 0.09 A for each kg·cm) | |
| --- | --- |
| Parked | about 1.5 A if every servo holds; near 0 with torque off |
| 250 g at full reach | about 4.5 A (more than the arm may lift there, §9.7) |
| All six stalled | 16 A: the servos' limits must prevent it |

| | On a table | On the rover |
| --- | --- | --- |
| Source | 12 V mains supply, shared with the hub: Mean Well GST120A12-R7B, 8.5 A, for example. The arm's own lead has a switch that can break 5 A DC | the rover's battery, behind the e-stop relay and the load switch (§4.3) |
| Voltage | 12 V, steady | 12.6 V full, 9 V empty; the load switch opens at 10.2 V |
| At the low end | – | the servos turn more slowly, and stall at about 25 kg·cm instead of 30 |
| Noise | – | the motors share the battery. Keep the arm's wires apart from theirs, and join them only at the load switch |

- **Weak point on the rover: the voltage dip.** With a guessed 0.2 Ω for cells, tap and wires, 4 A for the arm and 4 A
  for driving take 1.6 V away. The load switch then opens at a resting voltage of 11.8 V, which is a battery that is
  still half full, and the arm drops. So the software must limit the **sum** of both currents, and driving and lifting
  at the same time stays forbidden (§8.8). Measure the real resistance before relying on this.
- If the test fails, give the arm its own 3S battery. Do not raise the fuse.

#### The powered USB hub: proposed

**Both cameras go on the hub, on the rover and on a table. Touch and Wi-Fi stay on the Pi.** Nothing is bought.

| At the camera's peak | Rover | Table |
| --- | --- | --- |
| The Pi's USB ports, limit 1.6 A | 0.6 A: Wi-Fi 0.5, touch 0.1 | the same |
| Devices on the hub, at 5 V | 1.7 A: Gemini 2 1.3, ESP32 0.3, wrist camera 0.13 | 1.4 A, no ESP32 |
| The hub's own 12 V input | about 1.0 A | about 0.7 A |

The figures for the ESP32 and the wrist camera are estimates.

- **It must have:** USB 3 at 5 Gbit/s, four ports, 1.5 A on one port and 3 A together, an input of 9 to 12.6 V, and **no 5 V fed back
  into the Pi**: with the hub powered and its Pi plug hanging loose, that plug must show 0 V.
- **It plugs into a blue port of the Pi:** the middle pair, between the Ethernet socket and the black pair beside the 40-pin header.
- **Supply on the rover:** the battery, behind the main switch but before the e-stop relay, with its own 2 A fuse and 22 AWG. The cameras
  stay on after an emergency stop.
- **Supply on a table:** the arm's 12 V mains supply. The hub branches off before the arm's switch, also with its own
  2 A fuse, because this supply can give 8.5 A.
- **Wrist camera:** use compressed video (MJPEG). Uncompressed 1080p at 30 fps is too much for USB 2.
- **First candidate: Waveshare USB3.2-Gen1-HUB-4U. Not chosen yet.** By the maker's drawing it is 86 × 47.8 × 27.6 with its fixing ears, without plugs. Its product page gives 2 A per port and 5 A together. Its wiki also has a
  sentence that says 1.2 A, which would be too little. We think that sentence was copied from an older hub's wiki, but that is not
  proven. To settle it, ask Waveshare for the part number of the port's power switch, or load one port with 1.5 A (3.3 Ω, 25 W, it gets
  hot) for 10 minutes: at least 4.75 V, and no trip.
- **Fallback:** StarTech HB31C5A2CME, 7 to 24 V, 2.4 A per port. It is 180 × 60 × 25, too big for the place below.
- Motor and arm current must return straight to the battery, never through the hub or a USB shield.
- If USB is lost, the ESP32 must stop the motors by itself.
- **Place on the rover, proposed, space only, no holes:** under the base plate in the middle, X −36 to 50, Y −24 to 24. It hangs 1 below the
  plate on an insulating sheet, 38 above the floor, about 35 with a cover against dust. The robot's lowest point stays at 20.
- **Its USB 3 cables and the motor wires:** about 45 apart at the closest place on paper. Twist the motor wires, keep them at least 20 away, and
  let them cross at a right angle. It must pass a 30-minute test with the wheels turning. Close unused sockets with dust caps.
- **Turn it so that the cameras' sockets face +Y,** the side of the hole at `(−50, 50)`. The hub's own cable to the Pi can be bought longer, so that
  one goes round the hub.
- **Place on the table plate, proposed:** left rear corner, pod frame X −148 to −100, Y 84 to 170, 20 from the pod.
- **The camera's cable on the rover, on paper:** through both loops, straight down through the lid's slot, the pod's floor opening and the upper
  plate, over the ESP32, and through the base plate's round hole at `(−50, 50)`.
  - It needs 760 to 810 of its 1000, with 40 of slack for the lid. Tie the other 190 to 240 between the plates.
  - The floor opening, 32 × 18, takes this cable and the hub's own. Pass the USB-A plugs through one after the other.
  - On the first candidate, the cameras' sockets and the socket for the Pi's cable are on opposite long sides. The hub's own
    cable goes round the hub (above). That route is not drawn.
  - VERIFY the plugs' lengths. The 3D viewer still draws this cable to the Pi.
- **On a table the floor opening is closed.** Both USB cables must leave through the notch in the pod's rear wall, Y −52 to −30 and 20 high,
  together with the Wi-Fi lead. Whether the notch holds them all is not checked.
- **The camera's cable ties the display to the rover.** Before the pod or the display comes off, unplug it at the hub, under the robot,
  and pull it up through all three openings. It must be able to slide: opening the lid pulls 28 of it up through the floor, so
  put no tight strap at the floor opening.

#### Idea: keep the camera on the Pi without a hub

**No longer the plan:** both cameras go on the hub. Kept as a fallback. Not proven, and nothing is bought or built for it.

| Way | USB ports, at the camera's peak | Verdict |
| --- | --- | --- |
| As it is now | 1.8 to 1.9 A of 1.6 A | over the limit |
| Camera in "Binned Sparse" mode (5.0 W) | 1.5 to 1.6 A | no margin, and less depth detail |
| **Wi-Fi adapter's 5 V from the display's converter** | **1.4 A** | **best on paper** |
| The same, with "Binned Sparse" | 1.1 A | fallback |
| Camera's 5 V from the converter | 0.5 to 0.6 A | rejected: means cutting a USB 3 cable, and overloads the battery output |
| Powered USB 3 hub for both cameras | 0.6 A | **the plan now**; the hub does not fit in the pod |

- **Wiring:** open the Wi-Fi extension's red wire inside the pod. The adapter's side goes to the
  converter's 5 V. **The Pi's side is cut back and insulated.** Black is joined to both the Pi and
  the converter. The two data wires stay whole.
- **Feeding back into the Pi:** with the red wire open, the converter cannot reach the Pi's 5 V. A
  little current can still leak through the data wires when the Pi has no power and the converter
  does. So one switch must turn both on and off, and the leak must be measured. A restart of the Pi
  no longer restarts the adapter.
- **Converter:** 1.2 to 1.4 A for display and adapter. The minimum of 1.5 A continuous is then too
  tight, so buy one for 2 A continuous or more. If its voltage dips, the display flickers too.
- **UPS:** its 5 V output is relieved by 0.4 to 0.5 A. The battery output gives about 0.3 A more, 0.8
  to 0.9 A for the converter at 9 V (90 % efficiency assumed). With both servos moving, that can pass
  its 2 A limit. **This can rule the idea out,** so measure the servos first.
- **Space:** two joints in shrink tube, about 6 × 20 each, beside the converter (22 × 17 × 8). Not in
  the CAD. A 2 A converter may be larger.

**Supply for these tests:** the user's official Raspberry Pi 5 supply, USB-C, 5 V / 5 A, 27 W (owned, not in use).

**Bench test, before the camera is bought.** Shut the Pi down and switch the UPS off before each change.

1. Measure the adapter alone, sending at full speed, and the current of both display servos moving
   with their torque limits set. Stop if the battery output would pass 2 A.
2. Unplug the Pi's USB-C cable and leave the UPS on: the Pi has no power, the converter does. With the
   changed lead unplugged from the Pi, check that its plug has no 5 V.
3. Still without the USB-C cable, plug the lead into the Pi. The Pi's USB 5 V must stay near 0 V.
4. Put a dummy load of about 1.3 A (3.9 Ω, 20 W or more, it gets hot) on a blue USB port in place of the
   camera. Run Wi-Fi, touch, display and SSD for 30 minutes. The display and the adapter stay on the
   converter. **Power the Pi from a supply and cable rated 5 V / 5 A for this step,** or do it only after
   the two-output test below has passed. Never through the single XH lead: it would carry about 4.2 to 4.7 A.
5. Pass: no USB drop-out, `get_throttled` = `0x0`, a steady display, and at least 4.75 V at the adapter
   (our limit), measured with both extensions connected (1.5 m).
6. Repeat with the real camera when it is here. A resistor does not show its short peaks.

#### The Pi's supply: no soldering

**Decided by the user (2026-12-29): nothing is soldered to the UPS board.** The whole robot uses plugs, screw terminals and lever connectors.
A power study has compared a better ready-made supply with keeping this UPS. Until the user has chosen, the next section is
the only plan on paper for this UPS.

#### Feed the Pi from both 5 V outputs

**Not proven, and not to be built yet.** This is a paper study. It counts only after the bench
test below passes. The pod has the space for it.

- **Idea:** keep the UPS and use both of its 5 V outputs, joined into one USB-C cable rated 5 A.
  1. The XH2.54 socket marked "5V": one 5 V and one GND contact.
  2. The 8-pin header at the UPS's other end. By the labels in Waveshare's photo: pins 7 and 8
     are 5 V, 5 and 6 GND, 3 and 4 3.3 V, 2 SDA, 1 SCL.
- **Joints:** three red wires in one 5-way lever connector, three black in another. The Pi end is
  a cut USB-C cable rated 100 W (5 A). Insulate its unused wires one by one.
- **Expected:** about 1.5 A per contact at 4.5 A if they share evenly. The real split is unknown
  until measured. The total stays at 4.1 to 4.5 A of the module's 5 A, so 0.5 to 0.9 A is left.
- **If one plug comes out:** without the XH plug, each header pin carries about 2.25 A, over our
  limit. Without the header plug, the XH plug carries everything. Both must be secured: tie the
  header plug, and mark its direction, because reversed it puts 5 V in the wrong place.
- **Fuse: undecided.** The UPS lists over-current and short protection but gives no trip current
  for its 5 V side. The bench test must settle this before anything is built: either find the
  trip current, or put a fuse in the joined red wire and check that the voltage at the Pi stays
  high enough (`EXT5V_V` below). Use wires of 22 AWG or thicker.
- **Setting:** keep `usb_max_current_enable=1`. The Pi may still say the supply cannot give 5 A.
- **One regulator feeds both outputs** (Waveshare's schematic). But the socket sits behind one more transistor than the header, so the header
  will probably carry more than its share. The test must show how much.

| Rejected | Why |
| --- | --- |
| Better USB-C cable alone | the XH plug still carries 4.1–4.5 A |
| Powered hub alone | leaves 3.4–3.8 A on the plug |
| 5 V converter on the battery output for the Pi | needs about 2.8 A at 9 V; the output's limit is 2 A |
| Second UPS in the pod | does not fit |
| Pi GPIO 5 V pins | a misplaced plug can destroy the Pi |

**Bench test.** Shut the Pi down and switch the UPS off before changing any wiring.

1. With nothing connected, find the header's 5 V and GND pins with the meter and mark the plug.
2. UPS on: check that the socket and the header show nearly the same voltage. If not, stop and do not join them. A continuity test
   with the UPS off says nothing here: the transistor between the two is then open, on a good board too.
3. Plug the finished cable into a loose USB-C test socket, not the Pi. Check for no short, about
   5.1 V, and the right polarity.
4. Pi idle: put the meter (10 A input) in the joined red wire, read within 10 s, remove it.
5. Pi idle, one red wire connected at a time, all black ones connected: measure millivolts from
   the back of its plug to the lever connector. Resistance is that voltage divided by the idle
   current. Do the same for each black wire with all red ones connected.
6. Run CPU, SSD, cameras, Wi-Fi, display and sound for 30 minutes. Measure the millivolts on
   every wire again. Current is voltage divided by resistance.
7. Read `vcgencmd get_throttled`, and `EXT5V_V` from `vcgencmd pmic_read_adc`.

Never put the UT33D in series at full load. Its 10 A input allows under 10 s, sources disagree
on whether it has a fuse, and its leads drop enough voltage to crash the Pi.

| Pass limit (ours, not a vendor's) | |
| --- | --- |
| Each XH2.54 wire | 2.5 A at most |
| Each header wire | 1.5 A at most |
| All red wires together | 4.5 A at most |
| `EXT5V_V` | 4.9 V at least |
| `get_throttled` | `0x0` |
| Plugs and header | warm at most |

If it fails, limit loads in software. If the header gets hot, drop
this idea and choose another supply.

**Parts, not bought:** 100 W USB-C cable (Ugreen 80371, [hacom.vn](https://hacom.vn/cap-sac-nhanh-ugreen-80371-c-to-c-100w-cadt1015)),
USB-C test socket ([hshop](https://hshop.vn/dau-noi-usb-c-2-chan-kem-cap-ket-noi)), an XH2.54
lead of 22 AWG, two 5-way lever connectors (WAGO 221-415 or equal, 32 A), and four 22 AWG leads
with 3 A contacts in a 2 × 4 plug. We found no Vietnamese listing for the last two: buy later.

**Sources:** [Pi 5 USB power white paper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf),
[UPS schematic](https://files.waveshare.com/wiki/UPS%20Module%203S/Ups01.pdf),
[JST XH](https://pcb.mit.edu/labs/lab_01_KiCAD/eXH.pdf),
[UT33D manual](https://images.clasohlson.com/medias/sys_master/9542627131422.pdf). Raspberry Pi's
documents do not cover joining two outputs of one supply; that part is our own design.

### 4.3 The UPS module

Waveshare UPS Module 3S provides charging (12.6 V/2 A), cell balancing,
overcharge/overdischarge/overcurrent/short/reverse protection, and an I²C gauge
reporting voltage, current, and power. It supports charge-while-discharge, so the
robot can run docked.

Constraint: its battery output is 2 A at most (vendor). In the rover, **motor current must
tap the cell holder terminals directly**, through the fuse and switch. The module
then only manages charging, balancing, and telemetry.

That tap bypasses the module's protection, so the motor bus gets its own
hardware protection chain — firmware is *not* the last line of defence:

```
cell tap (+) ─ fuse 15 A ─ main switch ─ e-stop (NC) ─ load-switch/eFuse ─ 12 V distribution ─ BTS7960 ×4
                                                                  │
                                          hardware UVLO 10.2 V, current limit ~15 A, >=20 V rated
                                          (independent of ESP32 firmware; ESP32 may also command it off)
```

- The **load-switch/eFuse** is the decision that makes the tap acceptable: its
  comparator-based undervoltage lockout opens the bus at 10.2 V and its current
  limit crowbars a dead short faster than the fuse, **even if the ESP32 is hung
  or dead**. The 15 A fuse remains for catastrophic faults; neither device
  alone is sufficient.
- The **e-stop** (mushroom, NC contacts) sits in the same series path — pressing
  it de-energises the motor bus regardless of software. It does not cut the Pi.
- **Open (C14): this series path is not good enough for the e-stop.** Its contact cannot carry this
  current. See "E-stop circuit" below. Buy neither the button, a relay nor a load switch before that is decided.
- The UPS module keeps its existing roles: charging, balancing, and the I²C
  gauge the ESP32 reads for `BatteryState`. Staged firmware shedding (servos →
  motors → announce) happens *before* the hardware UVLO trips (§4.4).
- **Charging is segregated:** the panel charge inlet and the dock pogo pins
  both wire (fused 3 A) to the UPS module's charger input only — never to the
  cell tap or motor bus. 16 AWG on the tap run, strain-relieved at the holder;
  no hot-plugging the tap.
- **Weak point of this plan:** the holder's spring contacts. The only rating we found, for a similar holder, is 3 A. So for the first
  bench tests: limit 8 A, and the cells **not** in the UPS's holder.
- **The dock bracket itself conducts nothing.** It is printed PETG — an
  insulator that holds the two metal pogo pins clear of the conductive
  aluminium base plate and of each other. Current enters the robot only via
  the pins and their insulated wire tails (§10). Never print it in
  conductive filament, and keep bare pin tails/wire ends from touching the
  plate edge.

#### A stronger rover battery: decided by the user (2026-12-29)

The user wants the bigger pack. No model is chosen, so buy nothing yet. The motor currents are estimates.

| Situation | Total | One string of 35E, 8 A | Two strings, 16 A |
| --- | --- | --- | --- |
| Standing, arm working | 5.5 A | enough | enough |
| Driving, arm parked | 6.2 A | enough | enough |
| Speeding up, arm parked | 10.2 A | **too weak** | enough |
| Driving or speeding up with the arm working | 9.5 to 13.5 A | **too weak** | enough |
| One wheel stalled, arm working | 14 A | **too weak** | enough |
| All four wheels stalled | 24 A | **too weak** | too weak: the load switch's 15 A limit must open. No board is chosen (below) |

- **Pack:** 3S2P of 18650 cells, 16 A continuous or more, welded by a pack builder and not at home. Protection board for 20 A or more,
  charging input 12.6 V, XT60 plug, at most 80 × 70 × 45.
- **It replaces the rover's UPS module.** The rover then needs a new battery gauge, and a new path for charging.
- **Place, space only:** on the base plate, X −26 to 54, Y −38 to 32, up to Z 120. It must not go further right than Y −38: a cable hole starts there.
- **Holding it, proposed, not drawn:** a printed tray with brass inserts. Flat-head M3 screws come from below, flush in the base plate at X 0
  and 40, because the USB hub hangs there. The strap goes round the tray and the pack only. The tray lifts the pack by about 4.
- A stronger pack does not allow lifting and driving together (§8.8). Measure the voltage dip first.
- **Little room for the dip:** docking starts at 11.4 V, and the hardware limit is planned at 10.2 V. At 14 A that allows only about
  86 mΩ for cells, protection board, fuse, relay and wires together.

#### E-stop circuit: open, a new study follows

**Decided by the user (2026-12-29): the button cuts the arm's power too,** and there is no stop on a cable. Buy, cut and wire nothing from this
section.

**Problem.** A normal 22 mm contact block may carry 10 A all the time, but is rated for switching only
0.5 A at 24 V DC with a coil or motor as load (1 million times; Schneider data sheet ZBE102). The motor
bus has a 15 A fuse. So the button must switch something small, and that must switch the bus.

**Circuit C is not usable as drawn.** It put the button's two contacts on a 40 A relay and on the enable input of an electronic load switch behind
it. The review found four faults:

1. The ESP32's "off" wire went straight to the same enable input. A high pin would have held the load switch on, against the button and the
   low-battery limit.
2. A loose ground wire would have put about 12 V on that input. TI's chip takes 7 V at most.
3. TI's evaluation board TPS25983EVM can be set to 2, 5, 18 or 20 A, but not to 15 A.
4. That board has no terminal for the enable wire, only a test loop.

The first two can be solved with a few parts. TI's board cannot do the last two without changes and
soldering, which the user has ruled out, and we have found no ready-made board that can. The rows of C in `wiring.json` stay only until the new circuit replaces them.

**Next: a study of a simpler circuit with two ordinary relays in series,** held through the button, with a START button. It must also show whether the
load switch can go, once the bigger battery has its own protection board.

**What stays true for any relay circuit:**

- **Relay, for example** TE V23134-B0052-X270: 12 V car type, makes and breaks 40 A at 14 V DC, coil 90 Ω, so 0.14 A through the button. It pulls
  in at 7.2 V or less at 23 °C, about 8.3 V with a coil at 60 °C (copper, our calculation), and releases at 1.6 V.
- **It lets go when the button opens the coil's wire.** The battery's voltage does not matter for this. TE gives about 2 ms, with a resistor
  across the coil. A diode there would slow it, and TE says that it shortens the contact's life.
- **The button:** one piece, or one whose contacts open when the contact block comes off its back. Its contacts must be marked as positive
  opening (IEC 60947-5-1, appendix K), and must stand the coil's short spike of about 95 V.
- **Hidden faults:** the ESP32 must be able to notice a relay contact that has welded shut. Test the button with the wheels lifted, each month
  and after every rebuild.
- **The wheels roll on:** without power the motors do not brake. Measure the stopping distance at full speed.
- **Still to test:** releasing the button at once while the wheels are still turning must not pull the relay in
  again. The motors work as generators then, and the drivers hold some charge.
- **START moves nothing by itself:** see the software rule in §8.8.
- **No separate START button and no main switch of its own:** the user wants one button for stop, start and emergency (2026-12-29). The circuit
  must be worked out for that. The CAD keeps no space for a START button, a load switch or a main switch any more.
- **E-stop: in the middle of the back, below the upper plate, facing back** (decided by the user, 2026-12-29).
  - Button face at `(−178, 0)`, its middle 90 above the floor, between the two rear drivers. The Wi-Fi mast stands at the right rear corner,
    its nearest part more than 100 from the button's middle.
  - **There the arm can touch the button.** It can lean back over the pod beside the display's tower, and down behind it. Closest distances
    found by a search over many poses, with the display in any position, a few mm on the safe side. Whether the arm can travel to that pose is not checked.

    | The shoulder may lean back to | Arm to the button | Arm to a hand 60 behind it |
    | --- | --- | --- |
    | −100, its full range | **0** | 26 |
    | −85 | 29 | 60 |
    | −70 | 86 | 115 |
    | −55 | 149 | 178 |
    | −100, button 60 to the right (earlier place) | 46 | 63 |

  - **Working plan, waiting for the user:** the shoulder leans back to −70 at most. Parking (16) and the furthest reach (75) stay far from that.
    On paper only places in the air within about 100 of the arm's turning axis are lost. It needs both of these:
    1. **A printed stop at the shoulder.** Not drawn: it needs the real arm. It is the only one that also works when the button cuts the
       power: the arm then falls, and a servo without power holds no limit. A wrong zero cannot defeat it either.
    2. **The angle limit inside the shoulder servo** (registers 9 and 11). By the memory table from Waveshare, it is kept after power-off if the
       lock, register 55, is 0 while it is written. VERIFY on the real servo that it refuses a target beyond the limit after a restart.
  - **Calibrating removes the servo's limit:** LeRobot's calibration sets the full range, then writes the range that the arm was moved through by hand.
    So fit the printed stop first, and calibrate against it. Changing one limit alone also moves LeRobot's zero, which is the middle between
    both limits: 30 less range at one end moves it by 15. A trained model needs the same zero. Check the limit at every start of the arm's program.
  - Without the stop the arm **can come near a hand there**. Pressing the button cuts the arm's supply, and the arm then falls.
  - A limit in the robot's program helps, but does not count: the button is for when software fails.
  - A bracket goes on the base plate, with a printed ear on each side as high as the unpressed button and room for a
    palm, so that a wall or the Wi-Fi cable cannot press it. The body may be 50 × 60 × 38.
  - Not needed before the arm is fitted, but the decision is needed before anything is cut.

**What the button does to the arm. Decided by the user: it cuts the arm too.**

| | Arm loses power | Arm keeps power |
| --- | --- | --- |
| Danger | it falls, and the gripper lets go: up to about 3 J with 250 g (our estimate) | it can go on pressing or pinching: about 30 N at 100 mm from a joint at stall (our estimate) |
| Someone is caught | the arm goes limp and can be moved by hand | they need the software to let go |
| If the software hangs | still stops | does not stop |

A fall is short and over quickly. An arm that keeps pushing is not, and a hung program is exactly when the
button is needed. The normal stop stays a software "hold", which does not drop anything. The button does
**not** stop the display's two servos or the Pi: they run from the pod's own UPS.

**Parts, nothing to be bought yet. Stock and prices only from search results: VERIFY.**

| Part | Where | Seen |
| --- | --- | --- |
| Relay TE 7-1393302-5 (V23134-B0052-C642, without the resistor) | DigiKey | about 350 in stock, about 6 €. The type with the resistor is 1-1414099-0: not looked up |
| Any 12 V 40 A car relay with socket | Lazada, Shopee: `rơ le ô tô 12V 40A 4 chân kèm đế` | sold, but we saw no data sheet. None on the first page of hshop's relay list |
| Button; one or two normally closed contacts, by the study | DigiKey: Eaton M22-PVT-K02, 122 CAD. Cheaper: LA38 with 2 NC, `nút dừng khẩn cấp phi 22 2NC` | LA38: no data sheet seen, so no proof of positive opening |
| Load switch board | open: see above | TI's TPS25983EVM does not fit |

Sources: [Schneider ZBE102](https://cdn.erply.com/files/396198/ZBE102-en-US.pdf),
[TE V23134](https://mouser.com/datasheet/2/418/9/ENG_DS_V23134X0000A001_2303-3451170.pdf).

### 4.4 Cutoffs

| Level | Threshold | Action |
| --- | --- | --- |
| Docking trigger | 20 % / ~11.4 V | navigate to dock |
| Firmware servo/motor shed | ~10.8 V | servos off, then motors off (ESP32 commands the load-switch) |
| Hardware UVLO (load-switch) | 10.2 V | motor bus opened regardless of firmware |
| Never exceed | 9.9 V (3.3 V/cell) | pack damage |

**After a low-battery cut the robot stays where it is,** with any circuit that needs START (§4.3). It cannot drive on to the dock, and cannot start
again after charging, until a person presses START.

Publish `sensor_msgs/BatteryState` on `/battery_state` from the ESP32 at 1 Hz by
reading the module's I²C gauge. This single topic drives docking, cutoff, and the
spoken low-battery announcement.

## 5. Pi 5 interfaces

Every single connection, pod and rover, is in [`wiring.json`](wiring.json) with its pins, status and open
conflicts. The 3D viewer (`cad/webview.py`) shows the pod's cables.

| Interface | Used for | Notes |
| --- | --- | --- |
| PCIe FPC | NVMe SSD on the (D) adapter **on top of** the Pi in `pod_base` | the board is open beside the 40-pin header, so jumper wires leave past its edge |
| USB 3.0 (a blue port, middle pair) | the powered hub, and through it the depth and colour camera, the wrist camera and the ESP32-S3 | proposed (§4.2). Full depth at 30 fps alone is about 430 Mbit/s or more, too much for USB 2 |
| MIPI CSI / USB 2.0 | Wrist RGB camera on SO-ARM101 wrist | flex loop across wrist joints (VERIFY final module interface) |
| USB-C | **5 V / 5 A power in** (from UPS Module 3S) | see §4.2 |
| USB ×4 | hub (blue), display touch, Wi-Fi adapter; one free | Add `usb_max_current_enable=1`: without a 5 A USB-C handshake the Pi gives all ports together 600 mA, with it 1.6 A. Expected about 0.6 A with both cameras on the hub (§4.2) |
| USB hub | on the rover or on the table plate, not in the pod | its cable leaves through the floor opening on the rover, and through the notch in the rear wall on a table. It has its own 12 V supply; choose one that does not feed 5 V back to the Pi (§4.2) |
| micro-HDMI ×2 | display, on the socket **away from** USB-C (`HDMI-A-2`) | flat ribbon, up the display mast to `display_housing`. The straight end piece is 17.3 wide, and `HDMI-A-1` is only 14.6 from USB-C |
| 40-pin header | INMP441 mic and amp on I²S (GPIO 18–21), pod-UPS gauge on I²C (GPIO 2, 3), servo adapter on UART0 (GPIO 14, 15) | no pin is used twice; no HAT. The header never feeds the Pi. Small supplies for the mic and the amp come out of it (proposed, below). Ordinary jumper plugs fit on both rows with the M.2 board on (user's photo) |
| I²S (overlay) | mic capture (left channel) | `snd_rpi_googlevoicehat_soundcard` overlay, see §6 |

**Supplies and grounds on the header.** Proposed, except where the table says that it is built: wire nothing else from it yet.

| Pin | To | Note |
| --- | --- | --- |
| 1 (3.3 V) | microphone VDD | never 5 V |
| 39 (GND) | microphone GND, and its L/R pin | L/R to ground selects the left channel |
| 2 (5 V) | amplifier VIN | takes power out of the Pi, 0.3–0.4 A at full volume. This is Adafruit's wiring. It is not the rejected idea of feeding the Pi through this pin |
| 34 (GND) | amplifier GND | |
| 14 (GND) | UPS gauge ground | **built by the user, and it works.** If the second 5 V feed (§4.2) is built, take this ground from its GND lever connector: that feed uses both ground pins of the UPS header |
| 9 (GND) | the user's own sound wiring | in use. Which board it goes to, and the user's other sound pins, are not written down yet. Where they work, this table will follow them |
| 12 and 35 | microphone and amplifier | each pin serves two boards, so its wire splits in two |
| 36 (GPIO 16) | nothing | the sound overlay drives this pin as an on/off signal for an amplifier. Keep it free |

Set the UPS's I²C selector to 3V3, and measure SDA and SCL, before they touch the Pi.

**Servo adapter on UART.** This frees a USB port.

- **Levels:** the vendor's schematic shows all its logic at 3.3 V, so it is safe for the Pi.
- **Wiring:** jumper in position A, then TXD to pin 8, RXD to pin 10 and GND to pin 6 (the
  vendor joins RX to RX and TX to TX). Its servo voltage never goes to the Pi.
- **Power:** 9–12.6 V into its screw terminal. Its round power jack and USB-C are not used in the
  pod: the HDMI end piece needs that space.
- **Protection:** put 1 kΩ in the RXD wire. The adapter drives that wire high whenever it
  has power, and the Pi may be off.
- **Setup:** `dtparam=uart0=on`, port `/dev/ttyAMA0`, serial console off.
- **Still to test:** the servos' 1 Mbit/s on this port. If it fails, use the adapter's USB
  socket; the pod then needs a powered hub on a table too.

## 6. Audio

**Decision (redesigned pod): 1× speaker + INMP441 mic inside `pod_base`.**
Both the single speaker and the INMP441 mic stay inside the stationary `pod_base`
stand instead of moving with the display, keeping audio wiring out of the moving
arm and pan/tilt joints. There is no audio HAT board in this build.

- **Mic:** the INMP441 breakout (Hshop) sits in a front port on `pod_base`
  (`POD_MIC_LOCAL`, right of the middle), wired to the Pi 40-pin inside the enclosure
  (left channel only via `snd_rpi_googlevoicehat_soundcard`; `ROBOT_REC_GAIN=8`). It lies
  in a printed pocket, sound hole to the wall, on a foam ring 2 thick with a hole in the
  middle. `pod_mic_cap` presses its rim down with two M2 screws.
- **Speaker (1× only):** a single enclosed 3 W 8 Ω mini speaker (`31 × 70 × 16.65 mm`)
  stands on its long edge behind the front-left grille of `pod_base` (`POD_SPEAKER_LOCAL`),
  held by four M3 screws through its ears with a foam ring between it and the wall,
  driven by a compact 3 W audio amp (I²S) inside `pod_base` rather than
  routing speaker wires back down from the display's 4-pin HDMI header.
- **Amp:** MAX98357A board, 20 × 18 mm, in heat-shrink so its contacts cannot touch another
  board. Leave its SD pin unconnected: the 1 MΩ resistor on the board (marked 105) selects
  the mix of left and right, as printed on its back. The overlay's on/off signal on GPIO 16 stays unused:
  its 3.3 V would select the left channel only. The amp is therefore always on.
- **One speaker, not stereo.** A second 31 × 70 × 16.65 speaker does not fit in the pod: no
  wall has a free place that keeps the plugs, vents and cables clear. Two at the front
  would need a longer pod and a new place for the microphone, and would sit only about 85
  apart, too close for much stereo effect. A second amp would also add 0.3–0.4 A at full
  volume to a 5 V supply that is already tight.
- **If stereo is wanted later:** two amps share BCLK, LRC and DIN. For the left one, connect
  SD to 3.3 V. For the right one, connect SD to 3.3 V through 330 kΩ (about 1.07 V at the
  pin; the datasheet's right channel is 0.83–1.24 V in the worst case). The datasheet's own
  value, 210 kΩ, assumes no other resistor. With the board's 1 MΩ to 5 V it gives 1.31 V,
  which may select left. Measure SD first on a new board: other makers fit other resistors.
- INMP441 has **no hardware AEC**. Run speexdsp/WebRTC echo cancellation or
  mute the mic while speaking.

## 7. Control board

### 7.1 ESP32-S3 (MKE-K01, N4)

DevKitC-1 compatible: official ESP32-S3-WROOM-1 module, CH343P USB-UART for
flashing, separate native USB OTG for micro-ROS, GPIO headers, RGB LED on
GPIO 48, RESET/BOOT buttons. N4 (4 MB flash, no PSRAM) is sufficient — PSRAM is
only for on-device vision and costs GPIO 33–37.

Why this chip: **four PCNT units** = four hardware quadrature decoders, zero CPU
cost; dual core so the control loop is never preempted by USB.

### 7.2 Pin budget

| Function | Pins | Count |
| --- | --- | --- |
| 4× BTS7960 (RPWM / LPWM) | front left 15/16, front right 17/14, rear left 10/11, rear right 12/13 | 8 |
| 4× encoder (A / B) | front left 42/41, front right 40/39, rear left 38/47, rear right 21/18 | 8 |
| MPU6050 and battery gauge, I²C | SDA 8, SCL 9 | 2 |
| Two motor supply voltages, to find a welded relay (§4.3) | 1, 2, through dividers | 2 |
| Motor supply off: kept free for it, circuit open (§4.3) | 35 | 1 |
| Motor current (`IS`), optional | 4, 5, 6, 7 | 4 |
| Arm + display servos | — | 0 (Pi-owned via Bus Servo Adapter (A), §9.5) |
| micro-ROS | native USB (19/20) | 0 |
| **Total** | 36 and 37 stay free | **25** |

**The pins are proposed.** 35 to 37 are free only on the N4. Compare the list with the labels on the real MKE-K01 before wiring.

Avoid: 19/20 (USB), 26–32 (flash), 33/34 (not brought out), 48 (LED), 0/3/45/46 (strapping),
43/44 (UART0 console).

Wire `EN` on each BTS7960 to 3.3 V and control direction with RPWM/LPWM only.

**Proposed, to check on the real parts before wiring:**

- **BTS7960 `VCC`:** read the name of the small logic chip on the board. A 74HC244 at 5 V needs about
  3.5 V to read a high signal, and the ESP32 gives 3.3 V. So feed `VCC` with 3.3 V if it is an HC type,
  and with 5 V if it is an HCT type. Check on one motor before wiring four.
- **Encoders:** feed them with 3.3 V. If they do not count cleanly, use 5 V and a level shifter on all
  eight signals. The ESP32's inputs must never see 5 V.

### 7.3 Motor drivers

| Property | Why BTS7960 |
| --- | --- |
| Interface | PWM + DIR straight into ESP32 LEDC; no bus in the control loop |
| Resolution | 12–14 bit at 20 kHz — above audible |
| Control | one register write, no vendor library |
| Headroom | 43 A means a 5 A stall is thermally invisible; no latch-off |
| Current sense | `IS` pin gives rough stall/jam detection |
| Voltage | works to 27 V, so a future 4S pack is not a driver replacement |

The current rating is not the requirement — the direct PWM interface is.

## 8. Movement

### 8.1 Drivetrain: 4WD mecanum

Chosen because the reference platforms use it and because it gives three degrees
of freedom on the floor: forward, strafe, and rotate independently. The concrete
wins for this robot:

- Strafe sideways to align with a charging dock without turning.
- Keep the camera on a person's face while moving around a table.
- Correct lateral position while facing a table square-on for the arm.

Costs, accepted:

| Cost | Effect |
| --- | --- |
| Efficiency | 25–40 % of torque lost to roller slip; 333 RPM feels like ~200 |
| Floor dependence | hard, flat surfaces only; rugs, thresholds, cable runs are hazards |
| Odometry | lateral roller slip is invisible; `vy` is unreliable, so fuse the IMU |
| Contact | all four wheels must touch; the frame is aluminium plate and steel brackets, not printed |
| Tuning | per-wheel kinematics and a holonomic controller |

L/R layout (X configuration): **FL = L, FR = R, RL = R, RR = L**. Swapping sides
makes the robot spin instead of strafe.

### 8.2 Motor numbers

| Spec | Value |
| --- | --- |
| Rated | 12 V, 333 RPM no-load, 250 RPM loaded |
| Gearbox | 30:1 |
| Encoder | Hall AB, 11 PPR per channel |
| Torque | 3.5 kg·cm rated, 5 kg·cm max |
| Current | 120 mA idle, ~1 A rated |
| Shaft | **6 mm** D-shaft |

Derived:

| Quantity | Value |
| --- | --- |
| Counts per wheel revolution | 11 × 4 × 30 = **1320** |
| Wheel circumference (80 mm) | 251.3 mm |
| Resolution | **0.19 mm per count** |
| Top speed at 333 RPM | **1.39 m/s** |
| Practical Nav2 speed | 0.3–0.5 m/s |

Coupling: **6 mm** variant. Set screw on the D-flat, threadlocker applied, and
runout checked by hand before powering up — a cocked coupling shakes the chassis
and corrupts depth-camera scans.

### 8.3 Kinematics

Per-wheel linear speed for a mecanum base, with x forward, y left, ω positive
counter-clockwise, and `k = Lx + Ly` (half wheelbase + half track):

```
w_FL = ( vx - vy - k·ω ) / r
w_FR = ( vx + vy + k·ω ) / r
w_RL = ( vx + vy - k·ω ) / r
w_RR = ( vx - vy + k·ω ) / r
```

Forward kinematics for `/odom` is the same matrix solved backwards, integrating
each wheel's measured distance.

**Verify the signs on the bench**, not on paper: command pure `vy > 0` and
confirm the robot strafes left; command pure `ω` and confirm it rotates in place
with all four wheels contributing. Sign errors here are the most common mecanum
bug and look like "the robot dances instead of driving".

### 8.4 Control loops

| Loop | Rate | Notes |
| --- | --- | --- |
| Encoder sampling | 1 kHz | PCNT hardware read |
| Wheel PID | 500–1000 Hz | PI with feed-forward; clamp integral |
| Odometry publish | 30–50 Hz | `/odom` + `odom → base_link` |
| IMU read | 100–200 Hz | heading rate for fusion |
| `/cmd_vel` timeout | 0.3 s | stop on loss (watchdog) |

Practical details:

- **Deadband:** a GB37-520 does not move below ~15–25 % duty. Build a
  duty-vs-speed calibration table at boot, or the robot will refuse small
  corrections.
- **Voltage compensation:** scale duty by `12.0 / measured_pack_voltage` so a
  fresh pack and a flat pack behave the same.
- **Covariance:** publish honest non-zero `pose.covariance`. Publishing zeros
  tells the EKF the odometry is perfect and makes fusion actively worse.
- **Current limit:** read the BTS7960 `IS` pins and cut duty on a stall so a
  gearbox is not cooked against furniture.

### 8.5 Odometry and calibration

Targets: **1–2 % distance error**, **1–2° per 360° turn**.

1. Command 3 m straight; compare with the reported distance; scale wheel radius.
2. Command ten 360° turns; compare total heading; scale wheelbase/track.
3. Optional UMBmark square to separate systematic from random error.

Confirm with `ros2 run tf2_ros tf2_echo odom base_link` while pushing the robot
by hand: pose moves when pushed, stops when stopped.

Fusion: wheel odometry + MPU6050 through `robot_localization` (EKF) publish
`odom → base_link`; `slam_toolbox` or AMCL supplies `map → odom`.

### 8.6 Nav2 configuration sketch

| Item | Value |
| --- | --- |
| Controller | MPPI or DWB with holonomic support |
| Footprint | ~0.34 × 0.32 m, or a circular radius of 0.23 m |
| Max velocity | 0.4 m/s forward, 0.25 m/s lateral |
| Max rotation | 0.8 rad/s |
| Local costmap | rolling window ~3 m, RGB-D point-cloud obstacle layer |
| Global costmap | map + inflation ~0.35 m |
| Sensors | depth camera (`/depth/image`, point cloud), `/odom`, `/tf`, IMU |
| Recoveries | clear costmaps, turn on the spot. No backing up: nothing sees behind the robot (§8.8) |

### 8.7 Docking

| Layer | Method |
| --- | --- |
| Coarse | Nav2 to staging pose 0.7 m in front of the dock |
| Fine | AprilTag on dock + RGB-D depth camera |
| Confirm | UPS I²C charge current > 0.2 A |

Framework: `opennav_docking` with the `SimpleChargingDock` plugin
(`use_battery_status: true`, `staging_x_offset: -0.7`,
`controller.dock_collision_threshold: 0.3`). Camera detection feeds
`detected_dock_pose`; battery state feeds `isCharging()`.

Sequence: battery < 20 % → cancel task → navigate to staging → dock action (creep
at 0.04 m/s) → current detected → docked. Undock only above 95 %.

**Never decide "docked" from a pose** — only from current. Handle: dock pushed
away, missed contacts, 10 s timeout → back off 0.3 m and retry.

### 8.8 Safety limits

- Speed cap in firmware, not only in Nav2.
- `/cmd_vel` timeout stop.
- Physical e-stop switch on the 12 V bus.
- Tilt cutoff: if the IMU shows > 30° for 0.5 s, stop.
- Battery cutoff at 10.2 V.
- **Coming back after a stop (rule):** pressing START, or power coming back in any way, moves nothing.
  - The ESP32 starts in the state "stopped", with all PWM outputs at zero. It enters the same state whenever the motor
    voltage goes away, the USB link is lost, or commands stop arriving.
  - The arm's software starts with the servos' torque off. Before switching it on, it reads where each joint is and
    makes that the target. If a joint cannot be read, torque stays off.
  - Commands from before the stop are thrown away. The robot leaves "stopped" only after a person clears it in
    the program **and** a new command arrives. The model may not clear it by itself.
  - Test with the wheels lifted and the arm resting on the table: hold a drive command, press the e-stop, release
    it, press START. Nothing may move. VERIFY what the servos do on their own when their power returns.
- **Driving with the arm (rule):** drive only with the arm parked, or with anything it holds kept close to the body.
  - **Exception:** slow driving with the arm stretched forward, only while it is working: at most **0.15 m/s** and
    **1 m/s²** when starting or braking, on a flat floor. VERIFY on the real robot. On paper the rover tips forward at
    0.32 g with 250 g held far out, and when it hits a fixed edge at about 0.4 m/s.
  - Do not lift and drive at the same time: the battery's voltage may dip too far (§4.2).
  - Parked, it tips at 0.66 g when braking and 0.87 g sideways, and its most loaded servo holds 3.1 of its rated 10 kg·cm
    while braking at 0.35 g. All of this uses estimated masses.
- **Reversing (rule):** nothing sees behind the robot. The Wi-Fi mast sticks out 26 behind the plates and the proposed e-stop 28,
  so turn to face the way before driving. Only backing away from the dock is allowed: straight, slowly, and with the space behind checked first.
- **Places the moving arm can hit (rule):** the Wi-Fi mast, the charge jack, the power switch and the e-stop. The program must keep the
  arm away from all of them, and from the display. This is a software limit, so nobody reaches in while the arm has power.
- **Charging the pod (rule):** charge only with the arm parked and its supply off. The plug sits inside the arm's reach.
  Second barrier: while the pod's UPS gauge shows charging, the software keeps the arm disabled.
- Announce low battery out loud before docking; silence looks like failure.

### 8.9 Not building

| Deferred | Reason |
| --- | --- |
| Balancing 2-wheel | balance loop must run on an MCU; separate project |
| Legs / wheel-legged | large effort, unrelated to ROS 2 learning |
| Ackermann steering | no benefit indoors |
| Suspension chassis (M3 Pro class) | not reproducible locally; rigid base is fine |

## 9. Robot body

### 9.1 Dimensions

All values are rendered from `cad/params.py`; the drawing set and the DXF are
generated from that one file.

| Property | Value |
| --- | --- |
| Base plate | 300 × 236 mm, 2 mm aluminium, R20 corners |
| Upper plate | 300 × 236 mm, 3 mm aluminium, R20 corners |
| Wheelbase (front–rear axle) | 220 mm |
| Track (left–right wheel plane) | 280 mm |
| Overall, wheels included | **340 × 317 mm**, from the dock pins to the proposed e-stop (wheel width 37.4 mm per hshop drawing) |
| Base plate underside above floor | 67 mm |
| Upper deck top above floor | 132 mm |
| Display top / camera top | 424 mm / 462 mm above floor |
| Ground clearance | **20.0 mm under the bracket faces — the lowest point**; 21.5 mm under the motor bodies |
| Mass | ≈ 3.0 kg without arm |

### 9.2 Frame

Two flat plates, four steel brackets, four standoffs. Nothing is printed
structurally.

- The four 37 mm L-brackets bolt to the **underside** of the base plate and hang
  down, so the motors sit below the deck and the wheel flanges reach the floor.
  This is what puts the deck at 67 mm instead of below the axle.
- The motor bodies reach to within 4 mm of the centreline, so **track width is
  set by motor length, not by layout preference**. 280 mm between wheel planes
  is the minimum that clears the 95 mm motor bodies; the design has 8 mm of
  slack at the centre.
- Bracket feet mount through 8 mm slots, not round holes, so the axles can be
  squared after assembly.
- A 20 mm grid of M3 holes covers both decks. **No electronics are fastened
  directly to a plate**: each board gets a printed adapter that bolts to the
  grid, so a wrong hole costs a 20 g reprint instead of a 380 g recut. (The
  Pi's M2.5 pattern lives in the printed carrier pillars either way, §9.6.)
  Operator provisions (e-stop, charge inlet, dock
  bracket) are dedicated holes by necessity; see §9.10.
- Base plate: aluminium 5052, 2 mm — roughly 13× stiffer than 3 mm PETG over the
  same span, so no ribs and no shimming the wheels.
- Upper plate: aluminium 5052, 3 mm. Acrylic was the first choice and is fine
  for static boards, but PMMA creeps under sustained load and cracks from a
  drilled hole, so it cannot react an arm. Aluminium costs 320 g and removes the
  question; it is also the same material and shop as the base plate.

The decks are joined by four M3 × 60 mm standoffs at (±140, ±100), M3 × 8 screws
from each side. That leaves a 60 mm open gap between the plates. What occupies
it:

| Between the decks | Size | Why there |
| --- | --- | --- |
| UPS Module 3S + cells | 93 × 60 × 28 | hangs from the upper deck under the Pi; a 28 mm pack clears the 60 mm gap |
| (`pod_base` houses Pi 5, pod UPS, speaker, mic, servo adapter, one small converter for the display) | — | all pod compute/power/audio in `pod_base` |
| Wiring harness and the 12 V bus | — | the two Ø24 passes at (50, −50) and (−50, 50) |

The gap is open on all four sides, which keeps it cool and easy to wire, but it
also collects dust and a child can reach the fuse and switch through it. A
printed side shroud for the gap itself remains a later phase, not the plate cut.

Fabrication files, cut list, and the 1:1 fit-check template live in `cad/`
(see `cad/README.md`). The plate geometry is defined in `cad/params.py`; the
DXF and the PDF drawing set are rendered by `cad/build.py` with no third-party
package. An optional 3D assembly (`cad/model.py`) uses CadQuery and exists only
for visual checking before anything is cut.

### 9.3 Mass budget (estimate)

| Item | Mass |
| --- | --- |
| Base plate (2 mm aluminium) | ~380 g |
| Upper plate (3 mm aluminium) | ~570 g |
| 4× 37 mm L-brackets, standoffs, screws | ~260 g |
| Printed adapters, masts, battery retainer, carrier | ~180 g |
| 4× GB37-520 | ~800 g |
| 4× 80 mm mecanum wheels | ~280 g |
| 3× 18650 + UPS module | ~210 g |
| Pi 5 + cooler + NVMe + adapter | ~130 g |
| 4× BTS7960 | ~120 g |
| Camera + rail and adapter | ~135 g (Gemini 2: 97 g) |
| Wi-Fi adapter + mast | ~160 g (adapter 50 g is a guess, VERIFY) |
| Display panel + housing, back, cable cover, bracket | ~450 g (display 230 g, weighed by the user; prints counted as solid) |
| Display mast (printed, on pod lid) | ~120 g (VERIFY) |
| `pod_base` shell + lid + speaker + mic + adapter + amp | ~280 g (VERIFY) |
| Pod UPS 3S in `pod_base` (module + cells) | ~210 g |
| SO-ARM101 with its six servos and wrist camera | ~670 g (from the official files, VERIFY); the two display servos are 55 g each |
| **Total** | **≈ 5.0 kg** (pod mounted on rover) |

Steel L-brackets and aluminium plate add about 500 g over a printed frame. In
exchange the frame does not creep, the wheels stay square, and the motor
mounts do not crack at the screw holes — the two failure modes that end most
first builds.

### 9.4 Sensor and component placement

| Item | Placement | Reason |
| --- | --- | --- |
| (lidar removed) | — | camera-only navigation: RGB-D depth on the display replaces the 2D lidar |
| `pod_base` stand | `160 × 184 × 56 mm` PETG on upper deck rear `X=−120..+40` (or desktop) | holds Pi 5, UPS 3S, 1× speaker, INMP441 mic, Bus Servo Adapter (A), audio amp, 5 V converter; the Wi-Fi adapter is on a mast at its right rear corner |
| SO-ARM101 arm | base straight on the upper plate, pan axis at `(122, 50)`: in front of the pod, 50 left of the middle; shoulder joint `Z=251` | leaves the camera a free view past the arm (§9.7) |
| Display mast (pan+tilt module) | `pan_tower` screwed to the `pod_base` lid at `X=−45`, two 6808-2RS bearings; ID8 pan servo inside + ID7 tilt servo in the mast cradle | decoupled from arm: pans `±90°` soft / `±110°` mech to face the user, tilts `−30°..+45°` via VESA `75×75` |
| Display | `177 × 132 × 22 mm` housing, plus a cable cover 28 wide on its left side, at `X=24..46, Z=292..424` | Waveshare 7" LCD only; no Pi/UPS inside; parked arm folds below its bottom edge |
| Depth and colour camera | on the rail on the display's top edge, lenses at `Z≈450`, top 462 | navigation, obstacles and "look and …"; pans/tilts with the display |
| Wrist camera | 32 × 32 board in the official mount on the gripper | sees the last few centimetres, which the display camera cannot; moves with the gripper |
| Battery (rover) | space only: base plate, X −26 to 54, Y −38 to 32, Z 71 to 120, §9.10 | powers the motors, the arm, the ESP32 and the USB hub. It does not charge `pod_ups`: the pod charges through its own jack (§10) |
| Drivers (BTS7960 ×4) | base plate trays at `(±95, ±58)`, §9.10 | one per motor, short 16 AWG runs |
| ESP32-S3 + IMU | base plate carrier behind the battery at `(−58, 0)` | USB reachable from the right edge for flashing; IMU rigid on the same carrier |
| E-stop | space only: middle of the back, below the upper plate, button face at `(−178, 0)`, 90 above the floor | §4.3. One button for stop, start and emergency. It cuts the wheels and the arm |
| Charge inlet + dock | panel jack `(125, 0)` on base plate; printed pogo bracket at front | both feed charger input only, never the motor bus |

### 9.5 SO-ARM101 + Display Pan-Tilt Kinematics

Canonical numbers live in `cad/params.py` (`SO101_*`, `STS3215_*`,
`DISPLAY_*`, `VESA_*`, `DEPTH_CAM_*`, `WRIST_CAM_*`); the CAD model is
`so101_arm_parts()` and `display_mast_parts()` in `cad/model.py`, and
`params.check()` sweeps the panning/tilting display + top cameras over
pan `±110°` × tilt `−30°..+45°` in 3D.

- **Decoupled pan/tilt display.** The Waveshare 7-inch display no longer
  rides on the arm. It is a detachable module on its own printed mast,
  screwed to the `pod_base` lid at `X=−45`: an **ID8 pan servo**
  in the tower turns it `±90°` soft (`±110°` mech) to face the user
  while talking, and an **ID7 tilt servo** in the cradle tilts it
  independently. Neither motion moves the arm, and the arm's parked fold
  stays below the display's bottom edge (`Z=292`) so the screen remains
  visible.
- **Mast servos.** The mast's cradle (tilt axis `45 mm` ahead of the
  pan axis and `170 mm` above `pod_base` top, i.e. `Z=358`) holds the
  tilt servo (`sts3215_servo_7_display_tilt`, horizontal Y-axis shaft);
  both its horns bolt to the printed **VESA 75×75 mm** yoke
  (`vesa_bracket`), which attaches via 4× M4 screws to brass inserts on
  the back of `display_housing`. The pan servo
  (`sts3215_servo_8_display_pan`, vertical Z shaft) sits in `pan_tower`
  and only turns `pan_hub`; two ball bearings carry the weight. Cables
  run in a loop behind the tower and mast (no continuous rotation).
  A flat HDMI ribbon has its own lane under the clamp bars (`cable_bar`)
  and over the cradle; it needs a mock-up before the clamps are final.
- **Arm on the plate, 50 to the left.** Pan axis at `(122, 50)`, shoulder joint `Z=251`. Why, and what it can carry: §9.7.
- **Parked:** the arm is folded and turned to the left, below the display's bottom edge, so the screen stays visible.
- **Clearances & torque.** Over the full pan × tilt sweep, the display +
  top cameras clear `pod_base` top by **≥89 mm** and keep about 19 mm to the parked arm. The
  swept bottom stays at `Z≈278` (arm base top `Z=204`). Worst-case static tilt load (`~819 g` with a 100 g camera, looking
  down 30° ≈ `3.4 kg·cm`, with the display counted at 397 g) is **~34 %** of the 12 V
  STS3215 C018's rated `10 kg·cm`. Pan gravity torque is ~0 (vertical axis).
- **Control & power.** All 8× **12 V STS3215 C018** servos daisy-chain
  on one TTL serial bus to the **Waveshare Bus Servo Adapter (A)**
  inside `pod_base` (UART to Pi 5). The pod UPS powers the two display
  servos; the arm has its own 12 V supply (§4.2). Module docks pass the
  bus/power through (§9.11).
- **Cameras (two).** They are the main inputs of the planned model that drives the base and the arm
  from pictures and a command, so both need a rigid mount, a repeatable position and, where possible,
  fixed focus. One **depth and colour camera** on top of the display serves navigation,
  obstacle distance, arm target localization and the "look and …" functions. A small **RGB wrist camera** sits in the official
  mount on the gripper, for final-grasp alignment (cable along the arm: VERIFY).

### 9.6 Pod Base Stand, Display Mast & Slim VESA Display Housing

Canonical numbers live in `cad/params.py` (`POD_BASE_*`, `DISPLAY_*`,
`VESA_*`); the printed parts are in
`cad/pod_parts.py` and `cad/model.py` places them.

- **Pod Base (`pod_base_shell` + `pod_base_lid` + `pod_power_panel`, printed PETG):**
  `160 × 184 × 56 mm`, walls and floor 3, lid 4 with ribs 8 deep. Five posts each hold a
  M3 insert for a lid screw and a captive M4 nut. The rover bolts to the four corner posts
  from below (`POD_BASE_BOLTS`: `X = −112` and `+32`, `Y = ±84`). **These need new holes in
  the upper plate, added in round 5.** The table foot uses all five posts. Fix each nut
  with a drop of glue before the boards go in. Tighten the M4 bolts until snug only, about
  0.5 N·m: they squeeze the 5 mm of plastic under the nut.
- **Internal `pod_base` layout** (pod frame: from the pod's centre, +X front, +Y left):
  - `pi5_board` with `nvme_ssd` (the M.2 (D) board and SSD) on top, at the right, turned so
    the USB sockets face the rear and HDMI and USB-C face the middle. The cooler's fan draws
    air through the hole in the M.2 board.
  - `pod_ups` at the left, its four sockets to the front, under `pod_ups_cover`.
  - `servo_bus_adapter` in the lane between them, power edge to the front, fed at its screw
    terminal.
  - `pod_ribbon_tray` above the servo adapter, screwed to two of the UPS standoffs. It carries
    the HDMI ribbon and its spare length, away from the lid's ribs.
  - Space for two lever connectors between the UPS and the left wall (§4.2), each tied through
    the wall's air slots. They block part of those slots.
  - `speaker_driver` behind the front-left grille; `mic_inmp441` behind a hole right of the
    front middle post; `audio_amp` in heat-shrink and `pod_buck`, both on foam tape
    on the floor.
  - `wifi_adapter` outside, on the Wi-Fi mast (below).
  - Charge jack and switch in `pod_power_panel`, on the left wall: holes 8.2 and 12.2. The plate
    is 2 thick behind the jack, so 6 of its 8 length is left for a nut. **Test the fit before
    printing the final plate:** we do not know yet if either part has a thread and nut.
  - Cables: up through the lid slot; out at the rear through a notch the lid closes; down to
    the rover through an opening in the floor, straight under the slot.
- **Wi-Fi mast (`wifi_mast_bracket`, `wifi_mast_post`):** at the right rear corner, adapter
  upright, 54 to 190 above the lid. Metal weakens the signal, and USB 3 sockets and cables make
  noise at 2.4 GHz.
  - The bracket is fixed with four M3 screws into the pod's corner post. The post comes off with
    two M3 × 16 screws, with the lid closed. Those two use steel nuts, which do not wear out.
  - A 0.5 m USB 2.0 extension runs from the Pi through the rear notch. Two straps hold it to the
    post.
  - **The mast reaches 26 behind the plates.** Allow for it when reversing and docking. It stays
    inside the wheels' outer faces at the side.
  - Do not lift the robot or pod by it. On a table, a push of about 5 to 9 N at its top tips the
    pod (estimate).
- **Arm on the pod (table use): take the mast off.** The Wi-Fi keeps working:
  1. Undo the two cable straps and unplug the adapter.
  2. Take out the two screws. The post comes off with the adapter still strapped to it.
  3. Screw the post to `wifi_table_foot` with the same two screws.
  4. Join it to the pod with a second USB 2.0 extension, 1 m long. Stand it outside the arm's
     reach, at the edge of the table.
  5. **Clamp the foot to the table,** with a small clamp at the front middle of its plate, tight by
     hand only. Keep the cable out of the clamp. Without a clamp, use double-sided tape. A 500 g
     weight helps only a little. Bare, the foot tips at a touch. Do not use the mast as a handle.
- **Fixing the Pi:** the M.2 board already uses the Pi's four holes, so the stack stands on
  four M2.5 standoffs. The stack never comes apart:
  1. Turn the stack over. Replace the four screws under the Pi, **one at a time**, with M2.5
     male-female standoffs, 6 mm body and 6 mm thread. The thread goes up through the Pi and
     4.4 into the brass spacer.
  2. With the pod off the rover, stand the stack on the shell's floor, over the four holes.
  3. From below, start four M2.5 × 6 flat-head screws by hand, then tighten. They hold 3.1
     in the standoffs and end flush with the floor.
- **Tray before UPS cover:** `pod_ribbon_tray` sits over the UPS cover's screws. Take the tray off
  first. The UPS leads cross under it.
- **Opening the pod:** servos off, arm moved clear of the pod. **Hold or support the display
  and lid the whole time:** tipped back, their weight pulls the open pod over backwards on a
  table (estimate: 2 N·m against 0.6). On the rover they reach 289 behind the pod. Undo
  five M3 screws, lift the lid 12, then tip it back over the rear wall. This uses 28 of the
  40 spare length stored in each cable above the Pi's USB plugs. The camera's cable goes on to the hub (§4.2):
  its 40 must be able to slide up through the floor opening.
- **Display housing (`display_housing`, `display_housing_back`, `display_cable_cover`,
  `display_ribbon_clamp`):** `177 × 132 × 22 mm`, printed PETG.
  - The Waveshare 7inch HDMI LCD (H) goes in from behind and hangs on its four ears. Thin
    washers under the ears bring its glass level with the bezel.
  - The back carries four M4 brass inserts on a **75 × 75 mm VESA pattern**. They are pressed
    in from inside against a shoulder, so the screws cannot pull them out.
  - The flat HDMI ribbon goes in through a slot in the back, under the clamp, folds at 45°
    and runs inside to the left side. HDMI and both USB plugs sit there under
    `display_cable_cover`, which comes off with two screws while the display is in place.
    The sockets are marked on the back. The display's VGA socket has a mini HDMI shape; it is
    not used, and the housing covers it.
    The ribbon needs the **straight** full-size HDMI end piece there; the angled ones do not
    fit. A round HDMI cable with an angled plug is the fallback.
  - The five buttons are reached through holes in the right side.
- **Camera rail (`display_top_rail`) and adapter (`display_camera_adapter`):** the rail bolts to
  the housing's top edge with four M3 screws and fits any camera. The adapter is made for the
  Orbbec Gemini 2, so another camera needs only another adapter. **Keep both unprinted until the
  real camera is measured.**
  - Two narrow posts hold the camera by the M3 threads in its rear face. They leave most of its
    cooling fins open. Fit rail and adapter first, then the camera.
  - The cable leaves at the left end and runs down behind the housing. Tie it to the slots in the
    back: that is its strain relief. The camera also has two M2 threads, 15 apart, for a plug with
    locking screws.
  - The datasheet's pictures disagree on which end the socket is. If it is the right end, turn the
    camera over and rotate the picture in software.
  - Space of 132 × 36 × 51 above the housing is kept free for another model, and the Wi-Fi mast
    clears it.
- **The camera is the only obstacle sensor, and it turns with the display.** It sees only where
  the face points, 91° wide. Nothing sees the sides or the rear.
  - Floor ahead of the plates that it cannot see, over the rover's whole width: 600 with the
    display level, 320 at 15° down, 160 at 30° down. The parked arm hides nothing of it.
  - **User's decision:** the robot stops whenever its face turns to someone, so there is no extra
    front sensor. Sideways and backward driving stays blind.
  - **Wider rule:** the robot must not drive while the display is turned away from the way ahead, for
    any reason.
  - **Two fixed display positions:** driving is pan 0, tilt −15°. Arm work is pan −20° (to the right, away from the
    arm), tilt −30° (§9.7). The model must always see the same view, so do not use other positions for these two.
- **Tilt stops:** blocks on `display_mast` stop the yoke at −33.5° and +48.5°, also with the
  power off. Set the servo limits to −30° and +45° so it never pushes against them.
- **Camera-only note:** the legacy 2D lidar and its mast are removed;
  obstacle distance and navigation perception come from the display's
  RGB-D depth camera (plus wheel odometry/IMU fusion).

### 9.7 Arm (SO-ARM101)

Not owned. All shapes and masses come from the official files (commit `141aea7`), so every fit is `VERIFY`.

**On the rover.** The base stands on the upper plate, pan axis at `(122, 50)`. Four M4 × 25 screws go down through its own
holes and the plate, into nuts in `arm_nut_frame` under the plate. `ARM_DOCK_Y` in `cad/params.py` is the only number
that sets the 50.

- **Why to the left:** in the middle, the arm hides its own working area from the display camera.

| Arm's base, display tilt −30° | Depth sees the target | Colour sees it | Gripper is seen |
| --- | --- | --- | --- |
| In the middle | 34 % | 22 % | 42 % |
| 50 to the right | 58 % | 44 % | 65 % |
| **50 to the left** | **59 %** | **44 %** | **84 %** |
| 60 to the left | 60 % | 48 % | 91 % |

  Share of 272 calculated target places on the floor in front, each row with its best display pan. "Gripper is seen" means
  at least a tenth of it. 60 leaves no room at the plate's edge.
- **One fixed position is enough:** the figures for 50 to the left all belong to pan −20°, tilt −30°. 5° more or less pan
  costs at most 8 points. At tilt −25° they are clearly worse: 43, 21 and 59 %.
- **What the camera does not see:** the gripper just above the floor. That is the wrist camera's job.
- **Tilt −30° changes no part.** It is only the servo's limit; the stops are at −33.5°.
- **After every refit** calibrate again where the camera is relative to the arm.

**What it can carry.** One table, for the worst height between floor and shoulder, measured from the pan axis:

| Distance | Can hold | Short lift only, at most 2 s |
| --- | --- | --- |
| 220 | 200 g | 400 g |
| 280 | 180 g | 380 g |
| 300 | 150 g | 340 g |
| 350 | 80 g | 230 g |
| 400 | 30 g | 160 g |
| 440, full reach | 0 | 130 g |

- "Can hold" stays within the servo's rated 10 kg·cm. "Short lift" goes up to 15 kg·cm, about 1.5 A against the servo's
  cut-out at 2 A. Above that the servo switches off and the arm drops.
- Plan for up to **200 g, held close**. The 250 g in the tipping figures is a safety case, not a promise.

**Parked:** `SO101_PARK` in `cad/params.py`. Folded, turned 87° to the left, everything within the wheels and behind the
dock pins, top at 379. It keeps about 19 to the moving display. At the charge jack and the power switch a hand has
100 free.

**Leads.** They leave the base through two windows at its rear, into a gap of 21 (16 at the motor holder) in front of
the pod. Tie them down at once, or they rub on the speaker's grille. From the pod: out through the opening in its floor,
under the plate, and up through the round pass at `(50, 50)`. VERIFY that a servo plug and its bend fit in the gap.

- **Speaker:** the arm's base stands about 21 in front of it. Try the sound with a 111 × 72 box there.

**On the pod, for table use.** `arm_lid_adapter` takes the place of the display module. The pod alone would tip over:
it holds only 0.4 of the tipping moment. It must stand on the table foot:

| Foot, 340 × 340 | Mass | 250 g at full reach | 500 g |
| --- | --- | --- | --- |
| None | – | 0.4 times: falls | falls |
| Aluminium, 3 mm | 929 g | 3.5 | 1.9 |
| **Plywood, 12 mm** | 943 g | **3.6** | 1.9 |
| Plywood, 12 mm, only 300 × 300 | 734 g | 2.2 | 1.3 |
| Small foot, clamped to the table | – | must take 2.2 N·m | 3.3 N·m |

  (Times the tipping moment, about the rubber feet, standing still. We want at least 2.)

- **Recommended: the plywood.** It is as safe as the aluminium, any wood shop cuts it, and sheet 8 of `template.pdf` is its
  drilling template. A clamped foot is smaller, but it is safe only while somebody has remembered to clamp it.
- Its middle is 20 ahead of the pod's. Five M4 × 25 from below, four rubber feet 12 from the edges.
- The rear left rubber foot sits under the hub's place: its screw must not stick out on top.
- The Wi-Fi adapter's own table foot stands beside the plate, not on it.
- **Camera for table use:** the display is off the pod, so the wrist camera's board can also sit in `wrist_cam_stand`, 95 above the
  table, looking down 30°. Fit it with its plug pointing up: the space behind the board is closed at the bottom. Turn the
  picture in software. The Gemini 2 needs a stand of its own, on its tripod thread (size: VERIFY), and its 1 m cable comes from the lid's slot. Fix that stand
  to the plywood plate: whenever it moves, the camera must be calibrated to the arm again.

### 9.8 Printed parts and fabrication

Nothing structural is printed. The plates are cut; the printed parts are
adapters and masts that carry no bending load.

| Part | How | Material / why |
| --- | --- | --- |
| Base plate | laser or waterjet | aluminium 5052, 2 mm — stiffness for the motor mounts |
| Upper plate | laser or waterjet | aluminium 5052, 3 mm — arm reaction and pan-tilt loads |
| L-brackets | bought | 3 mm steel, 37 mm motor pattern |
| Board adapters, masts, battery retainer | printed | PETG — tough, cheap, forgiving |
| Pan-tilt, dock bracket, display frames | printed | PETG; ASA if a part sits near the motor heat. The dock bracket **must be insulating PETG** (§10) — it isolates the pogo pins from the aluminium plate |
| Never | | PLA — creeps under load and in a warm room |

Tooling these parts require: digital calipers, an M3 fastener assortment, and a
filament dryer if printing PETG in this climate. Heat-set inserts are needed
only in printed adapters, not in the plates.

### 9.9 Assembly order

1. Print `cad/out/template.pdf` at 1:1 and check it against the real motor,
   bracket, wheel, Pi 5, and UPS module. Correct `cad/params.py` if anything
   disagrees.
2. Cut the two plates from the DXF. Bolt the four L-brackets to the underside of
   the base plate.
3. Mount the motors and wheels; verify the L/R pattern before wiring.
4. Wire the 12 V bus: fuse, switch, distribution.
5. Bring up one motor with the ESP32 and a bench supply; confirm encoder
   direction and PID sign.
6. Add the remaining three; confirm mecanum kinematics by hand test.
7. Stand off the upper plate; mount the Pi, boot from NVMe, install ROS 2 Jazzy.
8. Add depth + wrist cameras; confirm image/depth topics and USB bandwidth/power.
9. Calibrate odometry; run camera-based navigation; then Nav2.
10. Only then: dock, display, arm.

### 9.10 Between-decks layout (paper design, before cutting)

Everything between the plates bolts to the existing 20 mm grid through a
printed PETG adapter — no further plate holes beyond the provisions already in
`cad/params.py` (pod, arm and cable holes upper; charge inlet Ø12 + dock-bracket holes base). Coordinates below are plate coordinates (mm, origin at
plate centre, +X front, +Y left); footprints and grid feet were checked against
the generated hole lists in `cad/geometry.py`, including the grid holes that
`_grid` omits near bracket slots and cable passes. Heights stack from the base
plate top (Z=69) within the 60 mm deck gap unless stated. Canonical layout
lives in `params.py` (`LAYOUT_*`, `WHEEL_HAND`) so templates/DXF/model follow it.

| Item | Position | Footprint / height | Adapter feet (grid holes) | Notes |
| --- | --- | --- | --- | --- |
| ESP32-S3 carrier | (−58, 0), turned across the plate | 32 × 56, ~12 tall | ears to (−40,±20) ✓ and (−80,0) ✓ | USB faces the right edge. Keep X −66…−50, Y −70…−28 free for its plug: only 1 to the driver's tray |
| MPU6050 IMU | (−58, 20) on the ESP32 carrier | 20 × 14 | — (same carrier) | Rigid with carrier; X-forward. Plan overlap with the carrier is intentional stacking |
| BTS7960 tray ×4 | (±95, ±58) | 56 × 44, module ~35 tall (VERIFY) | inboard tab to (±80,±40) ✓ + tab to (±80,±20) ✓ | One per motor; corner grid holes (±80,±60/80) are omitted near bracket slots, hence the inboard feet. Raised 6 mm: bracket-foot screw tips protrude ~3 mm above the base plate underneath |
| `pod_base`, display pan/tilt module, `vesa_bracket`, `display_housing`, depth and colour camera, wrist camera | `160 × 184 × 56` PETG stand (rear) + slim VESA housing on mast | `pod_base` bolts to `(-112, ±84)` and `(32, ±84)` on `upper_plate`, four 4.5 holes; SO-ARM101 in front of the pod, §9.7 (or on the lid, §9.11) | Houses Pi 5, `pod_ups` (direct 5V/5A + 12V 3S, no bucks), 1× speaker + amp, INMP441 mic, Bus Servo Adapter (A); pan/tilt display module on the lid dock, arm in front |
| Cable opening under the pod | upper (−102, 0) | slot 48 × 24 | — | The pod's own opening is 32 × 18. Glue an edge strip, 2 thick at most, on the cut edge only: a lip on top would sit under the pod's floor |
| USB hub, space only | **under** the base plate, X −36…50, Y −24…24, Z 38–66 | 86 × 48 × 28, and 40 for plugs on both long sides | no holes yet | Proposed (§4.2) |
| Rover battery, space only | on the base plate, X −26…54, Y −38…32, Z 71–120 | 80 × 70 × 45, and about 4 for a tray | flat-head M3 from below, flush, at X 0 and 40 (proposed, not drawn) | Decided by the user. It replaces the UPS module. No model chosen, so no holes |
| `arm_nut_frame` | under the upper plate, X 62–148, Y 12–88 | 86 × 75 × 8 | 2× M3 flat from above | Holds the arm's four M4 nuts against the metal. Its bolt ends keep 5.5 to everything below |
| E-stop, space only | X −153…−93, Y ±25, Z 71–109; button face X −178, middle Y 0, Z 90 | 60 × 50 × 38 | bracket not drawn | Place decided by the user (§4.3). **No hole in either plate.** The pod's cables pass over it, with 20 to spare below the upper plate. Fit the button after those cables |
| Cables of the rear motors | base plate slots at (−110, ±31) | 22 × 10 | — | Moved out from ±8, because the e-stop's body would cover them. They come up between it and the driver trays, in a gap of 11. The front slots stay at ±8 |
| Two relays in sockets, space only | X −30…5 and 7…42, Y 46…106, Z 70–105 | 35 × 60 × 35 each | not drawn | Proposed (§4.3). They come out to the left. No socket is chosen: the size is our allowance |
| Fuses, space only | X −30…50, Y −115…−75, Z 70–110 | 80 × 40 × 40 | not drawn | Proposed (§4.3). Reached from the right edge, between the wheels. No holder is chosen: the size is our allowance |
| Charge inlet | base (125, 0) Ø12 | panel DC jack | — (panel hole) | Charger-input node only, fused 3 A; clear of front bracket slots |
| Dock bracket | base front edge (135, ±25) | PETG wrap: 2 bolt ears (26 wide, rear edge X=118) on the plate top + front face (76 wide, inner X=153, bottom Z=10), open between the ears so the charge inlet stays accessible | 2× M3 **through-bolt + nut under the plate** at the edge holes (one per ear; `DOCK_BRACKET_POS`) | Insulating carrier only — carries **no current**. 2× bought pogo pins through the front face at Z=25, pitch 20 (VERIFY, §10); their wires exit under the front edge and join the fused charger-input node |

Clearance rules the layout obeys: adapter feet land only on grid holes that
survive `geometry._grid` (verified by script against the generated plates);
nothing sits over a bracket-foot slot except the raised BTS trays (6 mm feet);
the battery's space keeps clear of both cable passes in the base plate.

Cable routes (paper): motor power 16 AWG from the battery to the fuses at the right
edge, to the two relays at the left (§4.3), then to each BTS tray; encoder pairs drop through the motor wire slots;
the hub's USB cable goes from the pod's floor opening down to the hub; charge inlet and dock
pogo leads run along the front edge to the battery's charging input (open, §4.3). The pogo wire
tails are soldered behind the bracket's front face, exit downward/backward
from the wrap (below the plate's front edge, never touching its bare edge),
and join the same fused charger-input node as the charge inlet.

### 9.11 Detachable modules & dock interface

The pod stand is the hub; three modules dock to it (or, for the arm, to
the rover deck). Modules combine and test separately:

| Combination | Contents | Use |
| --- | --- | --- |
| Table tutor | pod stand + display pan/tilt module (depth and colour camera on top) | chat, "look and …" (the camera's colour image) |
| Table manipulator | pod stand + arm module (wrist RGB) on the plywood foot, camera on a stand | desk pick/place; looking with the camera on the stand or the wrist camera |
| Full robot | chassis + pod stand + display module + arm module + both cameras (depth and colour, wrist) | mobile manipulation (current CAD assembly) |

**Mechanical docks** — one universal pattern everywhere (located by two pins,
held by four screws; `cad/params.py` `DOCK_*`, relative to each dock centre):
4× M3 at `(±30, ±30)`, one Ø5 and one Ø6 steel pin at `(0, ∓34)` so a module fits
only one way, and an 18 × 32 cable slot centred 57 behind the pattern on the pod lid.
There is no connector block: cables pass through the slot and plug in.

| Dock | Position (pattern centre) | Mates with |
| --- | --- | --- |
| **Shared pod-lid dock** | pod lid, `X=−45` (the pan axis) | display module (`pan_tower`, 80×80 flange) **or** `arm_lid_adapter` (table mode), never both at once. The arm on the pod needs the table foot (§9.7), or it tips |
| Arm on the rover | upper plate, pan axis `(122, 50)` | the arm's own base, four M4 into `arm_nut_frame`. No adapter plate, no pins |
| Camera places | rail on the display, stand for table use, arm wrist | depth and colour camera on the first two, wrist camera on the third |

`arm_lid_adapter` is 10 thick, so its four M4 inserts and the pins fit. It holds the arm's pan axis 32 ahead of the display's, at
`X=−13`, with the shoulder joint at `Z=317` on the rover's scale, 66 higher than on the plate. It stays clear of the cable slot.

**Connections per module** (there is no connector block; cables pass through the lid slot):

| Signal | Path | Notes |
| --- | --- | --- |
| Display servos: 12 V, data, ground | one servo lead from the adapter in the pod | IDs 7 and 8 |
| Arm servos: data and ground only | servo lead from the adapter | IDs 1–6; the arm has its own 12 V supply (§4.2) |
| Display power, touch, HDMI | from the pod through the slot | HDMI: flat ribbon at the front of the slot, the round cables at the rear |
| Cameras | USB through the hub, proposed (§4.2) | |

Software detects docks (servo IDs that answer + USB enumeration), assigns camera roles
(the depth camera's colour image, and the wrist camera), and
loads the calibration/policy profile for the active arm dock (deck
shoulder `Z=251` vs lid shoulder `Z=317`). Dock/undock only with servos
unpowered or holding — never hot-swap a live servo bus.

## 10. Charging dock

| Element | Spec |
| --- | --- |
| Supply | 12.6 V / 2 A from the UPS module's charger |
| Contacts | 2× spring pogo pins on robot front, ~25 mm height, 3 mm stroke |
| Plates | brass/copper 20 × 8 mm on the dock |
| Guidance | 60° V-funnel, ±40 mm capture |
| Base | weighted, rubber feet, against a wall |
| Marker | printed AprilTag on the dock face |

Front contacts rather than a floor ramp: simpler mechanically, and mecanum
strafing handles the last 20 mm of lateral error.

**The dock charges the rover's UPS only.** The pod charges through the jack in its left wall.
A 12.6 V charge cannot come from the rover's 9–12.6 V battery without a special converter of about 25 W, which
would drain the rover. Joining both chargers' inputs at the dock could let one pack push current into
the other. There is no simple safe circuit, so nothing is promised.

### 10.1 Dock bracket (robot side) — attachment, material, electrics

Canonical numbers live in `cad/params.py` (`DOCK_*`); the CAD model is
`_dock_parts()` in `cad/model.py`. Summary:

- **Attachment:** a printed PETG wrap over the base plate's front edge.
  Two ears lie flat on the plate top, one over each Ø3.4 hole at
  (135, ±25), and are through-bolted with 2× M3 × 10 screws — screw head on
  the ear, nut under the plate (no heat-set insert, no adhesive). The ears
  join a vertical front face that hangs 3 mm clear of the plate edge
  (inner face X=153, bottom edge Z=10), so the wrap locates against the
  edge without rubbing the cut aluminium. The ears are separate tabs with
  a gap between them, leaving the Ø12 charge inlet at (125, 0) exposed
  between the ears (6 mm clear each side).
- **Material:** PETG, **insulating — this is a safety property, not a
  preference.** The base plate is conductive 5052 aluminium. A metal
  bracket, conductive-filled filament, or bare wire tails touching the
  plate edge would short the charging pins to the plate and to each
  other. The bracket's job is purely mechanical: hold the pins at
  Z=25, pitch 20 mm (VERIFY against the bought pin), tips projecting
  5 mm past the front face (VERIFY), clear of the plate.
- **Electrical path (the only path):** dock brass/copper plates →
  pogo pins (bought metal contacts through the front face) → insulated
  wires soldered to the pin tails behind the face → out of the bottom/back
  of the wrap, under the plate's front edge → along the front edge →
  3 A fuse → UPS charger input. This is the same segregated node as the
  panel charge inlet (§4.3): charger input only, never the cell tap or
  the motor bus. Mark polarity at the pins before first docking; the
  pins are not interchangeable once wired.

Still VERIFY on a bought sample before printing the final bracket:
pin barrel diameter/bore (modelled Ø4), pitch (20 mm), protrusion and
stroke, and the wire-tail exit — all in `params.py` as `DOCK_PIN_*`.

## 11. Rejected options

| Option | Why rejected |
| --- | --- |
| TT-motor chassis (MKE-R01, acrylic kits) | no encoders, 8.4 V ceiling, toy scale, no part transfers |
| MKE-M17 (L9110) | 0.8 A / 1.5 A peak, 6–9 V — dies on a 12 V motor |
| MKE-M18 (BD62130) | 3 A is adequate, but I²C, 8-bit duty, no encoder input, latching protection |
| LiPo pack | replaced by 18650 + UPS module: safer, docks in place, no balance ritual |
| Waveshare UPS HAT (E) | 4S = 16.8 V, wrong for 12 V motors; consumes the 40-pin |
| Geekworm X750 | 5 V / 2.5 A, below Pi 5 needs; Pi 4 form factor |
| ESP32-S3-WROOM-1 bare module | SMD component, needs a custom PCB |
| ESP32-S3-EYE | camera demo board, wrong form factor |
| Camera Module 3 Wide (120°) | RGB-D on the display mast covers the workspace; a wide RGB-only module adds no depth |
| 2D lidar (RPLIDAR C1M1 / STL-19P / A1M8) | removed in the camera-only redesign: RGB-D depth on the display replaces it for obstacle distance; saves mass, power and the rear mast |

## 12. Wish list (deferred — not in current CAD/BOM)

- [ ] **Lift column under the arm/display pod** — a telescoping/scissor lift
  that raises the SO-ARM101 shoulder (currently `Z=251`) for high shelves
  and counters, instead of lengthening the arm links (which costs payload
  torque and stiffness). Revisit when a household task needs targets above
  ~600 mm; then check column stiffness, tip-over stability with the arm
  raised/extended, cable/harness flex, and re-run the reach + torque
  checks in `cad/params.py`. Deliberately **not** modelled in CAD yet.

## 13. Open items

- [ ] Pi's supply: the user chooses after the power study, without soldering (§4.2). Bench-test it at full load before building it in. Also check that the two display servos stay under the 2 A battery output with their torque limits set.
- [ ] Rover battery: choose the 3S2P pack, its gauge and its charging path (§4.3). Until then, bench tests up to 8 A.
- [ ] E-stop circuit: study two relays in series, then the user decides (§4.3).
- [ ] Bench-test the Waveshare 7inch HDMI LCD (H) on the Pi 5: forced `video=HDMI-A-2:1024x600@60`, picture from power-on with nothing in `HDMI-A-1`, 5-point touch over USB, and TTS playback via the single `3 W 8 Ω` speaker + amp inside `pod_base`.
- [ ] Measure the `VERIFY` numbers on the Waveshare 7" LCD, `SO-ARM101` kit, `12 V STS3215 C018` servos, `Bus Servo Adapter (A)`, `audio amp`, the RGB-D depth camera and wrist camera models, update `cad/params.py`, and re-run `python3 cad/build.py` + `cad/model.py` before printing final parts.
- [ ] Make the face renderer fullscreen/scaled at 1024 × 600 (`sparky/display/face.py`).
- [ ] Bench-integrate the RGB-D depth camera + wrist RGB camera (drivers, USB bandwidth/power on the Pi 5, extrinsic calibration) for camera-only navigation.
- [ ] Camera: once it is here, test depth and 1080p colour at 30 fps together on the Pi, with the real 1 m cable, Wi-Fi and touch connected. Watch for USB drop-outs and `get_throttled` (§4.2), and check that its USB 3 cable does not disturb 2.4 GHz Wi-Fi.
- [ ] Measure the CF-922AC with its antennas up, and check its Wi-Fi strength on the mast and on the clamped table foot with 1.5 m of extension.
- [ ] USB power, before the camera is bought: load the hub with a dummy load for the camera, and check the length of the camera's cable to the hub (§4.2).
- [ ] Settle the hub's current per port, 1.2 or 2 A, then choose the hub (§4.2), and check that it does not feed 5 V back to the Pi.
- [ ] Test the servo adapter on the Pi's UART at 1 Mbit/s, with 1 kΩ in the RXD wire (§5).
- [ ] Buy the display's fixed 5 V converter and test it under load before connecting the display (§4.2).
- [ ] Rover, from the owned-parts check: coupling, motor length and ESP32 version (`POD_DESIGN_LOG.md`, round 2 update).
- [ ] Bench-flex the display's cables (`CABLE_TEST.md`) across the mast tilt sweep (`−30°..+45°`) and the wrist-camera flex loop across the arm joints.
- [ ] Weigh the assembled `pod_base` + SO-ARM101 + VESA display pod and tip-test both on a desk (arm extended forward) and on the rover under braking.
- [ ] Arm: measure its base and holes against sheet 2 **before** the upper plate is cut, weigh it, and check the load table and the 2 A cut-out.
- [ ] Arm on the rover's battery: measure the voltage dip with the arm lifting and the wheels driving (§4.2).
- [ ] Measure the tipping and braking limits of §8.8 on the real robot, starting at walking the arm out by hand with the power off.
- [ ] Base plate, **must be fixed before cutting**: the charge inlet's hole leaves only 1.0 of metal to the two front motor-cable slots. Move one of them.
