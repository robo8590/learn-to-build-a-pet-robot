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
| Display, audio, **the display's two servos (STS3215)**, later an arm | Odometry integration → `/odom` |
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
| Waveshare 7inch HDMI LCD (H), no case (Hshop 14628) | face/status display — 1024 × 600 IPS, HDMI + VGA, its own 5 V converter (§4.2). Its touch is **not used** (decided by the user: talking instead) |
| INMP441 I2S MEMS mic module (standalone breakout, Hshop) | for the first sound tests on the desk only, not built into the pod (§6). ASR input (left channel only), round 18 mm board, on the Pi 40-pin; `snd_rpi_googlevoicehat_soundcard` is a *software* overlay only — **no audio HAT board exists in the build** (§6) |
| Comfast CF-922AC USB Wi-Fi adapter | network. Required: the user found the Pi's own Wi-Fi too weak with the hardware attached. On a mast at the pod's right rear corner (§9.6) |
| 1× mini speaker 3 W 8 Ω enclosed (Hshop, 31 × 70 × 16.65 mm) | TTS output, mounted inside `pod_base` front bay, driven by the voice board (§6.1) |

### 3.2 Drivetrain and control

| Part | Qty | Spec |
| --- | --- | --- |
| GB37-520 gearmotor | 4 | 12 V, 333 RPM, 30:1, Hall AB encoder |
| Mecanum wheel | 4 | 80 mm Ø × **37.4 mm wide** (hshop drawing), L+R pairs, 6.7 mm hex bore |
| Motor bracket | 4 | 37 mm, 3 mm steel L-bracket (hshop drawing matches `cad/params.py`) |
| Coupling | 4 | 6 mm bore × 12 mm hex × 18 mm long (hshop 12×18 listing). **Does not match the part owned**, which is 6.7 mm hex × 19 mm long like the wheel's bore; to fix with the rover work |
| Base plate | 1 | 300 × 236 × 2 mm aluminium. **Do not cut it while the arm is on hold:** its battery tray and battery depend on the arm (§9.7) |
| Upper plate | 1 | 300 × 236 × 3 mm aluminium. **Do not cut it while the arm is on hold:** its holes for the arm belong to the SO-ARM101 (§9.7) |
| Standoff | 4 | M3, 60 mm, aluminium |
| BTS7960 H-bridge module | 5 | one spare |
| MKE-K01 ESP32-S3 dev kit | 2 | N4, DevKitC-1 compatible, one spare |
| MPU6050 | 1 | 6-axis IMU, I²C |

### 3.3 Sensing and power

| Part | Qty | Spec |
| --- | --- | --- |
| Depth and colour camera | 1 | one camera for both, on top of the display: Orbbec Gemini 2, the user's choice, **not ordered**. 90×25×30 mm, 97 g, USB 3, depth 91×66°, colour 1080p at 30 fps with 86×55° (§9.6). It is also the only obstacle sensor |
| Wrist RGB camera | 1 | confirmed by the user. USB board 32 × 32 (size VERIFY, not ordered) in the SO-ARM101's official 32 × 32 mount on the gripper. It stays on the arm, on a table too. **Waits with the arm (on hold)** |
| 12 V STS3215 C018 servo | 2 | display pan (ID8, mast base) and display tilt (ID7, mast cradle), `1:345` (§9.5). The SO-ARM101 would need six more: **on hold, do not buy them** |
| Waveshare Bus Servo Adapter (A) | 1 | in `pod_base`, on the Pi's UART (§5), for pan and tilt. Not bought. A second one belongs to the arm: **on hold** |
| Compact 3 W audio amp | 1 | MAX98357A board (Hshop), owned: for the first sound tests on the desk only (§6) |
| USB 3 cable, A to C, 0.8 to 1 m | 1 | Pi → camera, through both joints. Thin and flexible, about 4.5 mm (§9.6) |
| Small 5 V converter | 1 | for the display, in `pod_base`: proposed Hobbywing UBEC-3A, 9–12.6 V in, 5 V, at least 1.5 A continuous. Not bought (§4.2) |
| USB hub in the pod | 1 | proposed: Tripp Lite U360-004-SLIM, with its own micro-USB power input, for Wi-Fi and the voice board (§4.2). Not bought |
| USB hub on the rover | 1 | proposed: 9 to 12.6 V input, for the ESP32, the wrist camera and the arm's servo adapter (§4.2). Not bought |
| Voice board | 1 | proposed: reSpeaker Flex XVF3800, circular, without XIAO (§6.1). Not bought |
| 12 V mains supply for the arm | – | **on hold with the arm, do not buy it** (§4.2) |
| Waveshare UPS Module 3S | 1 | in the pod, owned. Charge port, balancing, I²C gauge, regulated 5 V with 5 A at most, battery output with 2 A at most (§4.2) |
| 18650 Li-ion cell | 3 | Samsung 35E for the pod's UPS, see §3.5 |
| Rover battery | 1 | 3S2P of 30 A cells, welded by a pack builder (§4.3). **Do not order it until the arm is chosen** |
| Rover charger | 1 | proposed: Mascot 4041, 12.6 V, 3.3 A, for the rover only (§4.3). Not bought |
| Relays with sockets | 2 | 12 V, 40 A, in series behind the rover's button (§4.3). Buy nothing yet |
| Rover button, Ø22 mushroom | 1 | stop, start and emergency in one: one piece, two normally closed contacts, at the rear between the plates (§4.3, §9.10). Buy nothing yet |
| Pod's charging lead on the rover | 1 | ready-made extension 5.5 × 2.1, 0.5 m, 20 AWG or thicker, with an angled adapter at the pod's end, from the front to the jack in the pod's rear wall (§10). Not bought |
| Rover charging plug | 1 | Powerpole on the pack's own charging lead, in the printed dock bracket (§4.3). Charging input **only** (5 A fuse), never the motor supply |
| TVS diode | 1 | 1.5KE16A on the 12 V bus, for the motors' voltage spikes (§4.3) |
| Fuses | — | pod: 2 A slow at the UPS's battery output (§4.2). Arm: 5 A. Rover: 20 A, 2 A, 1 A, and 5 A for charging (§4.3). All proposed |

### 3.4 Deferred subsystems

| Part | Decision |
| --- | --- |
| Arm | **ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.** Its data stays in §9.7 until another arm is chosen |
| Depth camera | RGB-D on the display (above); replaces the removed 2D lidar for vision-only navigation |
| Charging dock | version 2, decided by the user. What version 1 prepares: §10.2 |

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
of **8 A**, and the rover gets a stronger pack (§4.3). For the pod, at most about 3.3 A, the 35E is strong enough.

## 4. Power

### 4.1 Two batteries, one switch each

**Decided by the user (2026-12-29).** The pod with its display is one device that is never taken apart in use. It comes off the rover as a whole. The arm
works on the rover or clamped to a table, never on the pod.

| | Pod | Rover | Arm on a table |
| --- | --- | --- | --- |
| Source | Waveshare UPS Module 3S, three Samsung 35E cells | its own welded 3S2P pack (§4.3) | 12 V mains supply (§4.2) |
| Feeds | Pi, display, pan and tilt, sound, Gemini 2, Wi-Fi | wheels, arm, USB hub with ESP32 and wrist camera | arm only |
| Switch | the push switch in the left wall | the stop button in the middle of the back | a switch in the 12 V lead |
| Charger | the UPS's own, 12.6 V / 2 A | open (§4.3) | – |

- **The supplies are never joined.** USB cables join only their grounds.
- **The rover's button** cuts the wheels and the arm, never the Pi or the display.
- **The pod's switch** cuts both outputs of the UPS, so also the Pi (Waveshare's schematic). Shut the Pi down first: a sudden cut can lose data.
- **Nothing is soldered** (user): plugs, screw terminals, crimped ends and lever connectors only.

### 4.2 The pod's power

All currents are estimates until the bench test below.

#### 5 V side

**The plan: a small USB 2 hub in the pod, fed from the UPS's second 5 V output.** The Pi keeps its USB-C lead for itself and the camera.

| 5 V output of the UPS | Feeds | On average, Pi busy | Camera at its peak | Limit |
| --- | --- | --- | --- | --- |
| Socket marked 5V, the lead to the Pi's USB-C | Pi 5 and SSD 2.4 to 2.8 A, Gemini 2 0.4 A (peak 1.3 A) | **2.8 to 3.2 A** | 3.7 to 4.1 A, short | 3 A per contact (JST) |
| 8-pin header, one 5 V and one GND pin | USB hub: Wi-Fi 0.5 A, the hub itself 0.1 A | 0.6 A | 0.6 A | not published; we use at most 1.5 A |
| Both together | | 3.4 to 3.8 A | 4.3 to 4.7 A | 5 A (Waveshare) |

- **Without this hub** the Pi's lead would carry 3.3 to 3.7 A on average. And at the camera's peak the Pi's sockets would have to give 1.8 A, camera and Wi-Fi together: more than their limit of 1.6 A.
- **Two of its four sockets are free now,** because the touch cable is gone. A smaller hub will do if it has two sockets, its own 5 V input and passes the back-feed test.
- **Still tight:** with the Pi fully busy the lead can pass 3 A. If the test shows more than 3.0 A over 10 minutes, limit the Pi's clock speed in software.
  The last resort is joining both 5 V outputs into one cable: commit c30aa9f has that plan and its test. The hub then needs another supply.
- **No new danger of feeding the Pi backwards while the pod is off:** hub and Pi hang on the same regulator and the same switch.
- **The hub, proposed: Tripp Lite U360-004-SLIM** ([data sheet](https://assets.tripplite.com/product-pdfs/en/u360004slim.pdf)): four sockets, 107 × 32 × 10, own cable of about 300, and a micro-USB input for its own 5 V.
  A replacement must fit in 107 × 32 × 10.5, have its own 5 V input and the sockets in the same places. It is a USB 3 hub: **put it into a black socket of the Pi**, where it works as USB 2.
  Its lead: two crimped contacts on the UPS header, a micro-USB plug at the hub.
- **Back-feed test, before it is built in:** hub on its own 5 V, its cable not in the Pi. Between the 5 V and ground contacts of its plug there must be less than 0.5 V. Hubs of this kind may
  well fail. Then cover the plug's 5 V contact with a narrow strip of polyimide tape, and measure again. The data lines still work, as the hub has its own supply. VERIFY that the Pi
  still finds the hub with the tape on: some hubs only connect when they see 5 V from the computer.
- **Setting:** `usb_max_current_enable=1`. The Pi then gives 1.6 A to all its sockets together, and the Gemini 2 needs 1.3 A at its peak.

#### Battery output (BAT), 2 A at most

| On the BAT socket, battery at 9.9 V | Usual | Loud speech, tilt holding the display 30° down |
| --- | --- | --- |
| 5 V converter for the display | 0.5 A | 0.5 A |
| Voice board, through its 12 V terminal (§6) | 0.1 A | 0.6 A |
| Pan and tilt servos, holding | 0.7 A | 0.7 A |
| **Together** | **1.3 A** | **1.8 A** |

- **A stalled servo draws 2.7 A,** and both together with the display about 6 A. So both servos get a limit:

| Servo | Needs at most | Torque limit | At a stall, at most about |
| --- | --- | --- | --- |
| Tilt, ID 7 | 3.4 kg·cm (§9.5) | 30 %, about 9 kg·cm | 0.8 A |
| Pan, ID 8 | friction only | 15 %, about 4.5 kg·cm | 0.4 A |

- With both servos at their limit, the socket gives 1.8 A, or 2.3 A for a moment during loud speech.
- **The limit is stored in the servo itself,** so it also holds without our program, or when the program has a fault. The torque switch is off at every start, so the servos are limp then.

| Register (Waveshare's table) | Factory | Tilt, ID 7 | Pan, ID 8 | What it does |
| --- | --- | --- | --- | --- |
| 16, maximum torque | 1000 = 100 % | **300** | **150** | the main limit. Copied to register 48 at every start |
| 28, protection current, steps of 6.5 mA | 511 | **138** = 0.9 A | **77** = 0.5 A | second barrier, if a program raises register 48 again |
| 38, time for it, steps of 10 ms | 200 = 2 s | 50 = 0.5 s | 50 = 0.5 s | |
| 36, overload torque | 80 % | 25 % | 12 % | at 80 % the servo would never notice a stall, because its limit is lower |
| 35, time for it, steps of 10 ms | 200 = 2 s | 200 | 200 | |
| 34, torque after an overload | 20 % | 20 %, about 6 kg·cm: still holds the display | 5 % | |

- **How to write them:** register 55 (lock) to 0, write, then 55 to 1. Switch the servo off and on, and read all of them back.
- **Pan at 15 % is only a start value.** Bending the cables may take 2 to 5 kg·cm at 110° (estimate). Once all cables are in, turn to both ends and read the load.
  If it needs more than half of the limit, set 25 % and do the sum for the 2 A fuse again.
- **Calculated, not proven:** the stall current counts as falling in step with the torque limit. It probably falls faster, so the real value should be lower.
  VERIFY too whether registers 34 and 36 count in percent of the full torque or of our limit.
- **Acceleration,** register 41: 0 means as fast as possible. The program must set a gentle value before the first movement.
- **Start sequence:**
  1. The push switch turns on the display, the hub, the voice board and the Pi. The servos get power but stay limp.
  2. When the Pi runs, the program checks the registers above, reads both angles, and makes them the targets.
  3. Torque on for tilt. After one second, torque on for pan. Then move, one after the other, with a gentle start.
  4. During loud speech, move only one servo at a time.
- **One 2 A slow fuse** in the + wire, in a holder in the wire, at most 32 × 12 × 12. It stands upright in the pod's left rear corner (x −75 to −63, y 66 to 78), cap up,
  under a small door in the inner cover. **The lid lies over that door,** so changing the fuse means opening the pod (§9.6). Behind it, two lever connectors split the wire in three: display converter, servo adapter, voice board.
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

#### Run time and charging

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
- **On the rover** the same charger goes into the round socket at the front (§10), on a table straight into the pod.
- **The jack should be dead without a charger.** Waveshare's schematic shows a circuit at the input (M1, Q2, Q3) that lets current in and not out, marked "option". Its photo shows the parts fitted.
  **Test on ours:** no charger, pod on, 1 kΩ across the jack's two contacts: below 1 V. If it is more, tell us before the lead is bought: it then needs a fuse at the pod.
- **No stronger charger:** Waveshare allows only 12.6 V / 2 A, and 2 A is also the cells' limit.
- **Ageing:** a charger that stays plugged in holds the cells at 4.2 V each. Lithium cells age faster that way: stored full at 25 °C for a year they keep about 80 %,
  at 40 % charge about 96 % (Battery University). Samsung's charging rule also ends at a small current, and a running pod can hide that moment from the charger.
- **Rule: do not leave it plugged in for good.** The Pi reads the gauge and tells the user when to unplug, at about 90 %, and when to plug in again. With the pod off, unplug when the
  charger's light turns green. Optional extra, not in the plan: a mains plug that the Pi switches by itself.
- **The gauge** measures the current in or out of the cells, up to 3.2 A. Nearly empty with everything busy, 3.3 A is possible: it then shows too little.
- **After a complete discharge** the UPS may give no output until its BOOT button is pressed (Waveshare). It is inside the pod. So the Pi must shut down in time (§4.4).

#### USB plan

| Pi's socket | Pod on the rover | Pod alone on a table | Pod opposite the arm on a table |
| --- | --- | --- | --- |
| Blue 1 | Gemini 2 | Gemini 2 | Gemini 2 |
| Black 1 | hub in the pod: Wi-Fi, voice board | the same | the same |
| Blue 2 | hub on the rover: ESP32, wrist camera, arm's servo adapter | free | arm's servo adapter |
| Black 2 | free | free | wrist camera |
| Current from the Pi, at the camera's peak, limit 1.6 A | 1.3 A | 1.3 A | 1.5 A |

- **One USB cable joins pod and rover.** Unplug it and undo the screws, and the pod comes off as a whole.
- **The rover's hub, for example StarTech ST4200USBM:** USB 2, four sockets, runs on 7 to 24 V, so it needs no converter. A replacement needs three sockets, 1 A together, an input of
  9 to 12.6 V, and room under the base plate. It has its own 2 A fuse. Keep motor wires 20 away.
  - **Test 1, backward supply:** hub on, its cable out of the Pi. Between the power contacts of the cable's plug there must be less than 0.5 V.
  - **Test 2, rover off:** the hub may then run from the Pi. Allowed: 0.3 A or less, with the wrist camera's picture closed.
  - If one test fails, take another hub.
- **Wrist camera:** compressed video (MJPEG). Uncompressed 1080p at 30 fps is too much for USB 2.
- **If USB is lost,** the ESP32 must stop the motors by itself.
- **Wi-Fi extensions:** ask for 24 AWG power wires. At 0.5 A, 1.5 m there and back loses about 0.13 V with 24 AWG and 0.32 V with 28.

#### The arm's supply

**ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.** Another arm may need another voltage, adapter and fuse. What follows is the plan for the SO-ARM101.

**The arm has its own servo adapter** (a second Waveshare Bus Servo Adapter (A), jumper in position B for USB). It sits with the arm's fuse in a printed box at the right of the
arm's base (`arm_adapter_box`, one cable tie) and stays there, on the rover and on a table. Three leads leave the arm: 12 V, the adapter's USB and the wrist camera's USB.

| | On the rover | On a table |
| --- | --- | --- |
| 12 V lead | rover's battery, behind the two relays (§4.3) | 12 V mains supply, for example Mean Well GST120A12-P1M (7.5 A at its plug), on a switched socket strip |
| USB | hub on the rover | the pod's Pi, or a laptop for first tests |
| Stop | the rover's button | the switch of the socket strip, on the table within reach |

- **One plug for the 12 V lead,** the same on the rover and on the mains supply, so that only one can be connected. Proposed: XT30, as ready-made 16 AWG leads, with the female, covered
  side on the supply. It sits tight, fits one way only and carries 15 A. It does not fit the pack's XT60 or the charging plug.
- **One 5 A blade fuse in the box, proposed,** then the adapter's screw terminal. It also protects the arm on a table. The plug's lead and the fuse holder's lead meet in a 2-way lever
  connector (WAGO 221-412) under the box's cover, levers down. So the cover stays tied to the box by these two wires: leave them long enough to turn it over. The fuse's cap comes through the cover, so it is changed from outside.
- **Both servo sockets of the adapter are used,** so no servo wire is cut. They share one bus and pass 6 A at most together (Waveshare's schematic).

  | Socket | Servos | 250 g at full reach (our estimate) |
  | --- | --- | --- |
  | 1 | 1 and 2 | 2.4 A |
  | 2 | 3 to 6 | 2.5 A |

  A servo's own lead and plug carry about 3 A, so one lead for all six would overload its first plug. The lead to servo 3 needs about 500 with its loops: take a
  ready-made one of 900 (`ARM_ORDER.md`, A3). Its wire size is not published, 22 AWG would be right: check that it stays cool under load.
- **The adapter's round 12 V jack stays covered by the box.** Unlike the screw terminal, it has no protection against reversed polarity, and two supplies could meet there.
- **The mains supply's round plug fits too many jacks.** So an adapter from 5.5 × 2.1 socket to XT30 female goes onto it once and is covered with heat shrink, so that it never comes off.
- **Why the switch is on the mains side:** few small switches may break 5 A DC. The supply goes on for a moment after switching off. **Test:** the arm must be limp within 1 s. If it is
  not, it needs a switch rated for DC in the 12 V lead.
- **What the fuse does:** it protects the wires, not a stalled servo, which takes 2.7 A. DFRobot's page for the ST3215 says that it switches its output off after 2 s
  above 2 A. VERIFY on ours, and set the torque limits.

| Arm current (our estimate: 0.18 A per servo, plus 0.09 A for each kg·cm) | |
| --- | --- |
| Parked | about 1.5 A if every servo holds; near 0 with torque off |
| 250 g at full reach | about 4.8 A (forbidden, §9.7: beyond 350 it carries nothing) |
| All six stalled | 16 A: the servos' limits must prevent it |

- **On the rover** the motors share the battery. Keep the arm's wires apart from theirs. Lifting and driving at the same time stays forbidden (§8.8).

#### Bench test, before the camera and the hub are built in

Everything runs from the pod's own UPS, the battery side through the 2 A fuse as in `POD_BUY_FIRST.md` 4. **No other 12 V supply is needed.** Use a USB-C power meter for 5 A in the Pi's lead. Shut
the Pi down and switch the UPS off before each change.

1. UPS alone, nothing in its sockets: set the I²C selector to 3V3 with the UPS off. Then switch on and find the header's 5 V and GND pins with the meter. Mark the hub lead's plug: reversed, it puts 5 V in the
   wrong place. Measure SDA and SCL against GND: **3.3 V at most.** More could damage the Pi: then do not connect the gauge, and tell us.
2. Servos, one at a time, before both are connected together. `scripts/arm_servos.py new` has written the registers above. Hold the horn still with a lever, command a move, and read the current from
   register 69, without its bit 15: that bit only shows the direction. Pass: tilt 0.8 A or less, pan 0.4 A or less, and the servo gives up after about 2 s.
   Then raise register 48 to **500, not 1000,** for a moment: register 28 must switch the servo off after 0.5 s. At 50 % a stalled servo takes about 1.4 A. That is above both protection currents
   and still below the socket's 2 A. Then let tilt hold 3.4 kg·cm for 10 minutes, for example 340 g on the lever, 100 from the shaft.
   **This step needs the program for pan and tilt, which is not written yet** (§13). `arm_servos.py` cannot do it.
3. Put a ready-made USB load of about 1.3 A (5 V, 10 W or more; it gets hot) on a blue socket. Run the Pi at full load with SSD, Wi-Fi, display and sound for 30 minutes.
4. Pass: all plugs at most warm, `get_throttled` = `0x0`, `EXT5V_V` at least 4.9 V, no USB drop-out, at least 4.75 V at the Wi-Fi adapter.
5. Repeat with the real camera, depth and colour at 30 fps, at 5 Gbit/s. There the lead's 10-minute average must stay at 3.0 A or less.

Never put the UT33D in series at full load: its 10 A input allows under 10 s.

**Sources:** [UPS page](https://www.waveshare.com/wiki/UPS_Module_3S), [UPS schematic](https://files.waveshare.com/wiki/UPS%20Module%203S/Ups01.pdf),
[Pi 5 USB power white paper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf),
[JST XH](https://pcb.mit.edu/labs/lab_01_KiCAD/eXH.pdf),
[servo registers](https://docs.waveshare.com/Memory_Map_Explanation/ST_Servo_Memory_Map_Explanation),
[ageing of full cells](https://batteryuniversity.com/article/bu-808-how-to-prolong-lithium-based-batteries).

### 4.3 The rover's power

#### Battery: 3S2P (decided by the user)

**Order nothing until the arm is chosen** (2026-12-31). A stronger arm changes the currents below, the fuses, the relays and the wires, and perhaps the voltage. The welded pack cannot be changed later.
The motor currents are estimates. The pod does not draw from this battery.

| Situation | Total |
| --- | --- |
| Standing, arm working | 5.5 A |
| Driving, arm parked | 6.2 A |
| Speeding up, arm parked | 10.2 A |
| Driving or speeding up with the arm working | 9.5 to 13.5 A |
| One wheel stalled, arm working | 14 A |
| All four wheels stalled | 24 A |

- **Order text for the pack builder, proposed. Do not send it yet,** it was written for the SO-ARM101:

  > Lithium-ion pack 3S2P, six new cells Molicel INR18650-P30B of one batch, 10.8 V nominal, 6.0 Ah. Welded nickel strips, no spring contacts. At most 80 × 70 × 45 mm, in a
  > hard or well wrapped insulated case.
  > Protection board with balancing: 20 A continuous or more; overcurrent 30 to 40 A; short-circuit protection; charge stop at 4.25 V per cell or less.
  > Discharge stop at 2.8 V per cell after about 1 s, back on only above 3.2 V per cell or when a charger is connected. No charging below 0 °C.
  > Output: 14 AWG, 150 mm, XT60 female. Charging lead, separate: 16 AWG, 450 mm, Anderson Powerpole finger-proof, red and black side by side, with a holder for a
  > 5 A blade fuse in the plus wire, 100 mm from the pack. Both leads leave at the top of one corner.
  > **Required:** the charging lead gives out no voltage while no charger is connected (below 1 V with 1 kΩ across it). Please say how you do this, and how much voltage it takes from the charger.
  > It is charged with 12.6 V, 3.3 A (Mascot 4041). Please test the pack with this charger, with one load of 20 A for 10 s, and send the data sheet of the board.

  So the pack's own lead is the rover's charging plug, with no joint between. It must be dead without a charger, because the dock of version 2 has bare pins and the welded pack cannot be changed later (§10.2).
  If a builder can only do it with a plain diode, the pack stops at about 90 % (our estimate), and its board may no longer balance the cells: ask us first.
- **Why not 35E cells:** two strings give 16 A, enough on paper, but with about three times the resistance of the 30 A cells. They hold about 10 % more.
- **Place:** on the base plate, X 3 to 83, Y ±35, Z 73 to 118. Its leads leave at the rear right corner, at the top: the ESP32's USB plug stands behind the middle.
- **Holding it:** the printed `battery_tray`, on the plate with four M3 screws from below into brass inserts. One strap goes round the tray and the pack.
- **Charger, proposed:** Mascot 4041 for three cells: 12.6 V, 3.3 A, 131 × 57.5 × 36. It stands on the floor or a table. About 2 h to nearly full, at most 1 h more to the end. Each cell
  gets 1.7 A of the 3 A that Molicel gives as standard.
  - It stops when less than 0.3 A flows, or after 1 h at full voltage. It starts again at 12.3 V.
  - A rover that is on takes about 0.7 A, so it would be topped up again and again. **So charge with the rover's button pressed** (§8.8): then it takes nothing, and
    the charger can finish. The rover cannot read its battery then. The charger's light shows when it is full (VERIFY on ours), and the Pi reminds after 3 h.
  - **Never use it for the pod,** whose cells take 2 A at most. Its plug does not fit the pod's jack.
- **Charging:** by the plug in the front of the dock bracket. It goes only to the pack's charging lead, never to the motors, through the 5 A fuse. **No dock pins in version 1** (§10.2).
- **Bench tests until then:** 8 A at most, one string of 35E, and the cells **not** in the UPS's holder. The only rating we found for such spring
  contacts is 3 A.

#### Circuit E: one button, two relays

**Decided by the user: one button for stop, start and emergency, and it cuts the arm too.** The circuit is proposed. It replaces the main
switch, START, the load switch and circuit C. Buy and wire nothing yet.

```
pack + ─ fuse 20 A ─┬─ relay 1 ─ relay 2 ─┬─ 4 x BTS7960
                    │                     ├─ arm (one 5 A fuse, on the arm)
                    │                     ├─ fuse 2 A ─ USB hub (ESP32, wrist camera, arm's servo adapter)
                    │                     └─ 33 kΩ ─ ESP32 pin 1 ─ 10 kΩ ─ pack −   (battery voltage)
                    └─ fuse 1 A ─┬─ button, contact 1 ─ coil of relay 1 ─ pack −
                                 └─ button, contact 2 ─ coil of relay 2 ─ pack −
```

**The wire that measures the battery** has only the 20 A fuse in front of it. So its 33 kΩ resistor sits with one leg **in the lever connector itself.** Then at most 0.4 mA can flow in the thin wire behind it, wherever it
touches. The 10 kΩ sits at the ESP32. 12.6 V becomes 2.9 V. Proposed; measure before pin 1 is connected.

**Press: both relays open. Twist or pull the button: everything on the rover comes on.** The Pi and the display run from the pod and do not notice.

| Checked on paper | Result |
| --- | --- |
| One relay welded, or one button contact stuck or bridged | the button still cuts |
| One coil or button wire loose | power goes off, or does not come on |
| Both relays welded | **the button fails** |
| Current through each button contact | 0.15 A, 0.30 A for both relays: 3.6 W while the rover is on |
| Drain when off | only the pack's own protection board |
| Peak at switch-on | 100 to 230 A for less than 1 ms (estimate). TE rates the relay for 40 A with a plain load, and gives nothing for this. **Test it** |

- **Why not the button alone:** a normal 22 mm contact block may carry 10 A, but is rated for switching only 0.5 A at 24 V DC with a coil or motor
  as load (Schneider ZBE102). So it switches the two coils.
- **Why not one big switch:** the Albright ED125 (125 A) is 62 wide with its bolts. It would close the way of the rear motor cables, and its maker says
  not to use it for regular switching.
- **Finding a welded relay:** the ESP32 has no power when the button is pressed, so it cannot see it. **Once a month, and after every blown fuse,** pull
  out one relay at a time, with the wheels lifted. The rover must go dead each time.
- **Relay, for example** TE V23134-B0052-X270 (order number 1-1414099-0): 12 V car type, 40 A at 14 V DC, coil 90 Ω with a resistor across it. It pulls
  in at 7.2 V or less at 23 °C, about 8.3 V with a coil at 60 °C (copper, our calculation), and releases at 1.6 V. A diode across the coil would slow
  it, and TE says that it shortens the contact's life.
- **The button:** one piece, or one whose contacts open when the contact block comes off its back. It stays pressed until it is twisted or pulled. Two
  normally closed contacts, marked as positive opening (IEC 60947-5-1, appendix K), that stand the coil's short spike of about 95 V.
- **The motors must not twitch at switch-on.** Motor power now arrives while the ESP32 is still starting. So one ESP32 pin switches the enable inputs
  of all four drivers, and 10 kΩ to ground keeps them off until the program runs (§7.2).
- **When the button is released, power returns at once.** Nothing may move by that alone: see the rule in §8.8.
  The ESP32 may stay awake through the hub while the button is pressed. So when the voltage behind the relays is gone, it switches the enable pin off and forgets every speed
  command. It drives again only after a new command that was given after the release.
- **The wheels roll on:** without power the motors do not brake. Measure the stopping distance at full speed.
- **Still to test:** pressing and releasing while the wheels are still turning. The motors work as generators then.
- **E-stop: in the middle of the back, below the upper plate, facing back** (decided by the user, 2026-12-29).
  - Button face at `(−178, 0)`, its middle 90 above the floor, between the two rear drivers. The Wi-Fi mast stands at the right rear corner,
    its nearest part more than 100 from the button's middle.
  - **There the arm can touch the button.** It can lean back over the pod beside the display's tower, and down behind it. Closest distances
    found by a search over many poses, with the display in any position, a few mm on the safe side. Whether the arm can travel to that pose is not checked.

    | The shoulder may lean back to | Arm to the button | Arm to a hand 60 behind it |
    | --- | --- | --- |
    | −100, its full range | **4**, so count it as touching | 30 |
    | −85 | 33 | 63 |
    | −76, for a moment in a hard fall (§9.7) | 59 | 90 |
    | −70 | 86 | 115 |
    | −55 | 149 | 178 |
    | −100, button 60 to the right (earlier place) | 47 | 63 |

  - **Agreed by the user:** the shoulder leans back to −70 at most. Parking (16) and the furthest reach (75) stay far from that.
    **Not yet agreed:** −70 is where the arm first touches the stop. In a fall the soft rubber gives, and the arm may go on for a moment, to about −76 at most
    (the drawn block without any rubber, VERIFY). This is on the user's review list.
    On paper only places in the air within about 100 of the arm's turning axis are lost. It needs both of these:
    1. **A printed stop at the shoulder.** A candidate is drawn (`shoulder_stop`, test in §9.7). It must be fitted to the real arm. It is the only one that also works when the button cuts the
       power: the arm then falls, and a servo without power holds no limit. A wrong zero cannot defeat it either.
    2. **The angle limit inside the shoulder servo** (registers 9 and 11). By the memory table from Waveshare, it is kept after power-off if the
       lock, register 55, is 0 while it is written. VERIFY on the real servo that it refuses a target beyond the limit after a restart.
  - **Calibrating removes the servo's limit:** LeRobot's calibration sets the full range, then writes the range that the arm was moved through by hand. And its zero is the middle of that range,
    so the printed stop must be **off** while calibrating, or the zero moves by about 15°. A trained model needs the same zero. Calibrate on a table, put the stop back on, and
    then write our limits with `scripts/arm_servos.py limits`. **Without the stop the arm never stands on the rover with power.** Check the limits at every start of the arm's program.
  - Without the stop the arm **can come near a hand there**. Pressing the button cuts the arm's supply, and the arm then falls.
  - A limit in the robot's program helps, but does not count: the button is for when software fails.
  - The printed `estop_bracket` holds it, with two M3 from below at (−143, ±37.5). A guard on each side ends 1 behind the button's face, so a flat wall
    cannot press it. Between the guards are 96 for a palm. The button's body may be 50 × 60 × 38.
  - Not needed before the arm is fitted, but the decision is needed before anything is cut.

**What the button does to the arm. Decided by the user: it cuts the arm too.**

| | Arm loses power | Arm keeps power |
| --- | --- | --- |
| Danger | it falls, and the gripper lets go: up to about 3.5 J with 250 g (our estimate) | it can go on pressing or pinching: about 30 N at 100 mm from a joint at stall (our estimate) |
| Someone is caught | the arm goes limp and can be moved by hand | they need the software to let go |
| If the software hangs | still stops | does not stop |

A fall is short and over quickly. An arm that keeps pushing is not, and a hung program is exactly when the
button is needed. The normal stop stays a software "hold", which does not drop anything. The button does
**not** stop the display's two servos or the Pi: they run from the pod's own UPS.

**Parts, nothing to be bought yet.**

| Part | Example | A replacement must have |
| --- | --- | --- |
| Two relays | TE V23134-B0052-X270 (1-1414099-0), 26 × 26 × 25 without pins | 12 V coil with a resistor across it, 40 A at 14 V DC, normally open, "mini ISO" pins |
| Two relay sockets | Picker SC792-1-5PIN-4WIRE, with ready-made leads: 14 AWG for the load, 18 AWG for the coil, 305 long | "mini ISO", ready-made leads, 14 AWG or thicker for the load, a hole or rail for fixing |
| Button | Eaton M22-PVT-K02, panel hole 22.5 | two normally closed, positive opening contacts; stays pressed; screw terminals |
| Main fuse holder | Littelfuse FHAC0002ZXJ, 12 AWG leads, 25 × 15 × 33 | blade fuse (ATO), 30 A, ready-made leads, cap |
| Three small fuse holders | Littelfuse FHAC0001ZXJ, 16 AWG leads, same size | blade fuse (ATO), 20 A, ready-made leads, cap. One of them goes to the pack builder, for the charging lead |
| Blade fuses | 20 A main, 10 A for the first tests, 5 A charging, 2 A hub, 1 A coils, and spares | ATO, 32 V |
| Lever connectors | nine WAGO 221-415, three 221-413 | 32 A, 0.2 to 4 mm² |
| Charging plug | Anderson Powerpole PP15-45, finger-proof, silver contacts, on the pack's own charging lead | covered contacts, one way only, 5 A, thousands of matings, pulls apart when someone trips |
| Plug to the pack | XT60, ready-made lead | not the same as the arm's or the charging plug |
| Hub | StarTech ST4200USBM, 115 × 57.3 × 26.3 | §4.2 |
| Spike protection | 1.5KE16A across + and − | works above 13.6 V, limits to about 23 V |
| ESP32 expansion board | for the 44-pin DevKitC-1 form, a signal, 3.3 V and ground pin for each GPIO | must fit the MKE-K01: compare the pin rows first |

- **No solder and no special tool:** ready-made leads, screw terminals and lever connectors. Signal leads need 24 AWG or thicker, because the lever connectors do not hold thinner ones.
- **Wires:** pack, main fuse, relays and the plus and minus connectors 14 AWG; motors, drivers, arm and charging 16 AWG; hub and coils 20 AWG; signals 24 AWG.
- **Sockets:** the relays must stay easy to pull out, one at a time, for the monthly check.

Sources: [relay sockets, TE](https://www.farnell.com/datasheets/1717922.pdf),
[Littelfuse holders](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/652/FHA_FHAC_Series.pdf),
[StarTech hub](https://media.startech.com/cms/pdfs/st4200usbm_datasheet.pdf), [Powerpole](https://www.farnell.com/datasheets/2702880.pdf),
[Mascot 4041](https://www.farnell.com/datasheets/4790157.pdf), [Molicel P30B](https://fsaeonline.com/content/INR-18650-P30B-80111.pdf),
[Eaton M22-PVT](https://docs.rs-online.com/2086/A700000008072686.pdf), [Schneider ZBE102](https://cdn.erply.com/files/396198/ZBE102-en-US.pdf),
[TE V23134](https://mouser.com/datasheet/2/418/9/ENG_DS_V23134X0000A001_2303-3451170.pdf).

### 4.4 Low battery

Proposed. Software acts first, and the pack's own cut-off comes last. The voltages are for both batteries.

| Level | Rover | Pod |
| --- | --- | --- |
| 11.4 V, averaged | drive to the dock and say so | say so |
| 10.2 V for 5 s | stop the wheels, park the arm, then torque off | say so again, look straight ahead, then pan and tilt torque off |
| 9.9 V for 30 s, motors and arm off | say that the button should be pressed | the Pi shuts itself down |
| 8.4 V (2.8 V per cell) | the pack switches itself off | the UPS switches itself off; Waveshare gives no voltage |

- **Press the button after a low-battery stop.** With everything stopped, the rover still takes about 0.7 A (estimate), and a pod whose Pi has
  shut down still feeds its display and hub. Left on, the battery drains to its cut-off.
- **If the ESP32 hangs,** its own watchdog must stop the motors. Without a battery reading for 2 minutes, the Pi stops all driving and says so.
- **Little room for the dip:** measure the voltage while driving with the arm working, before setting the limits for good.
- **Who measures:** the ESP32 through two resistors behind the relays (§4.3), for the rover. The Pi through the UPS's gauge (§4.2), for the pod. Each publishes
  `sensor_msgs/BatteryState`: the ESP32 on `/battery_state` at 1 Hz, which drives docking and the spoken warning.

## 5. Pi 5 interfaces

Every single connection, pod and rover, is in [`wiring.json`](wiring.json) with its pins, status and open
conflicts. The 3D viewer (`cad/webview.py`) shows the pod's cables.

| Interface | Used for | Notes |
| --- | --- | --- |
| PCIe FPC | NVMe SSD on the (D) adapter **on top of** the Pi in `pod_base` | the board is open beside the 40-pin header, so jumper wires leave past its edge |
| USB 3.0 (a blue port, middle pair) | the depth and colour camera | proposed (§4.2). Full depth at 30 fps alone is about 430 Mbit/s or more, too much for USB 2 |
| USB 2.0 | wrist camera | through the rover's hub, or straight into the Pi on a table. Flex loop across the wrist joints |
| USB-C | **5 V / 5 A power in** (from UPS Module 3S) | one lead, for the Pi and the Gemini 2 only (§4.2) |
| USB ×4 | Gemini 2 (blue), rover's hub (blue), hub in the pod; one free | Add `usb_max_current_enable=1`: without a 5 A USB-C handshake the Pi gives all ports together 600 mA, with it 1.6 A. Expected 1.3 A at the camera's peak, 1.5 A with the arm on a table (§4.2) |
| USB hubs | one in the pod, one on the rover | the rover's cable leaves through the floor opening. Neither may feed 5 V into the Pi (§4.2) |
| micro-HDMI ×2 | display, on the socket **away from** USB-C (`HDMI-A-2`) | thin round HDMI cable, up the display mast to `display_housing`. Its plug may be 18 wide, and `HDMI-A-1` is only 14.6 from USB-C |
| 40-pin header | pod-UPS gauge on I²C (GPIO 2, 3), servo adapter on UART0 (GPIO 14, 15) | no pin is used twice; no HAT. The header never feeds the Pi. For the first sound tests on the desk also the microphone and the amplifier, on I²S (GPIO 18–21). Ordinary jumper plugs fit on both rows with the M.2 board on (user's photo) |
| I²S (overlay) | desk tests only: mic capture (left channel) and amplifier | `snd_rpi_googlevoicehat_soundcard` overlay, see §6 |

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
- **Battery gauge:** the UPS's own, on pins 3, 5 and 14, built by the user, and it works. Set the UPS's I²C selector to 3V3, and measure SDA and SCL first: 3.3 V at most (§4.2, bench test 1).
- **When the voice board comes** (§6), the microphone and the amplifier go, and with them pins 1, 2, 12, 34, 35, 38, 39 and 40.

**The pod's servo adapter on UART,** for pan and tilt. The arm's own adapter uses USB (§4.2).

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

## 6. Audio

**Decision:** one speaker and the round microphone board of §6.1, both inside the stationary `pod_base`, so no sound wiring passes the moving
joints. There is no audio HAT board in this build.

**First tests, on the desk:** the owned INMP441 and MAX98357A on the Pi's header (§5), outside the pod. The pod has no place for them any more: without the
voice board, a finished pod has no microphone.

- **Microphone for the tests:** INMP441, left channel only, `snd_rpi_googlevoicehat_soundcard`, `ROBOT_REC_GAIN=8`.
- **Speaker (1× only):** a single enclosed 3 W 8 Ω mini speaker (`31 × 70 × 16.65 mm`)
  stands on its long edge behind the front-left grille of `pod_base` (`POD_SPEAKER_LOCAL`),
  held by four M3 screws through its ears with a foam ring between it and the wall.
  The voice board drives it.
- **Amp for the tests:** MAX98357A board, 20 × 18 mm. Leave its SD pin unconnected: the 1 MΩ resistor on the board (marked 105) selects
  the mix of left and right, as printed on its back. The overlay's on/off signal on GPIO 16 stays unused:
  its 3.3 V would select the left channel only. The amp is therefore always on.
- **One speaker, not stereo.** A second 31 × 70 × 16.65 speaker does not fit in the pod: no
  wall has a free place that keeps the plugs, vents and cables clear. Two at the front
  would sit only about 85 apart, too close for much stereo effect.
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

### 6.1 The target: a round microphone board

**The user requires:** interrupting the robot while it speaks, less background noise, and knowing from where a voice comes, all around. One microphone cannot do the last.
So the INMP441 and the MAX98357A above serve only the first tests. **Proposed:** reSpeaker Flex XVF3800 with the **circular** microphone board (Seeed). Not bought.

| Part | Size | Connects to |
| --- | --- | --- |
| Microphone ring, four microphones | outside 72.5, inside 52.5, 3 thick; three 3.3 holes on a radius of 31.2 | main board, by its 200 ribbon |
| Main board | 70.5 × 54.2 × 12.2, plus 25 for the plug on the USB side and 12 for the wires and the ribbon on the other; four 3.3 holes | hub in the pod by USB; its 12 V terminal to the BAT lead behind the 2 A fuse (§4.2) |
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
- **The board's 3.5 mm socket stays empty:** a plug in it switches the speaker off. Seeed tested the speaker output with 4 Ω, 5 W; ours has 8 Ω, 3 W: `VOICE_TEST.md` tests it.
- **Limit the volume before the first loud test.** The board's amplifier (TPA3139D2) gives about 9 W into 8 Ω at 12 V, our speaker takes 3 W. Set a fixed upper limit at every start, which no program can raise. Aim for 2 W, that is 4 V at the speaker.
  Begin at the lowest volume, go up in small steps, and stop as soon as it sounds harsh. Filter out everything below about 300 Hz: the speaker hardly plays it, it only strains it.
- **What the owned speaker is good for:** talking. Its lowest frequency is not known; one of the same size, Same Sky CES-703116-28PM, is listed from 710 Hz (search extract, VERIFY). Music and the left hand of a piano (middle C is 262 Hz) sound thin.
  Nothing clearly better fits: the space is about 70 × 31 × 20. Seeed's own 4 Ω, 5 W box is 50 × 45 × 22 and starts at about 500 Hz.
- **Later, for music (optional):** one passive speaker outside the pod **in place of** the inner one, its two wires through the opening in the floor. `pod_base` stays as it is. It must be a closed box, 4 to 8 Ω, 10 W or more, from 100 Hz or lower, without Bluetooth or its own amplifier. **Interrupting the robot with it is not proven:** test it (`VOICE_TEST.md`).
  A Bluetooth speaker does not work for this: its sound does not go through the board, so the board cannot subtract it.
- **Direction is not precise:** the maker gives no figure, and the display's tower stands beside it. [`VOICE_TEST.md`](VOICE_TEST.md) tests it, and compares two places under the lid with this head. **The place is final only after that.**
- **Lowest voltage of the 12 V terminal:** not stated. Its amplifier chip allows 3.5 to 14.4 V. Test the whole board at 9 V.
- **Software still needed:** listen all the time, stop speaking when a voice starts, and drop the old answer. Today `speak()` waits until the end and nothing listens.
- Sources: [Seeed wiki](https://wiki.seeedstudio.com/respeaker_flex_introduction/), the maker's STEP files.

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
| MPU6050, I²C | SDA 8, SCL 9 | 2 |
| Battery voltage behind the relays (§4.3) | 1, through a divider | 1 |
| All drivers on (`EN`), with 10 kΩ to ground | 36 | 1 |
| Motor current (`IS`), kept free, **not connected** (§8.4) | 4, 5, 6, 7 | 4 |
| Arm + display servos | — | 0 (Pi-owned via Bus Servo Adapter (A), §9.5) |
| micro-ROS | native USB (19/20) | 0 |
| **Total** | 2, 35 and 37 stay free | **24** |

**The pins are proposed.** 35 to 37 are free only on the N4. Compare the list with the labels on the real MKE-K01 before wiring.

Avoid: 19/20 (USB), 26–32 (flash), 33/34 (not brought out), 48 (LED), 0/3/45/46 (strapping),
43/44 (UART0 console).

**The drivers' enable inputs, proposed:** join `R_EN` and `L_EN` of all four boards in a lever connector, with 10 kΩ to ground, and switch them from pin 36.
With one button, motor power and the ESP32 start together. Tied to 3.3 V, the drivers could be on while the PWM pins are still undefined, and the
wheels could twitch. The program sets all PWM outputs to zero first, then pin 36 high. By its data sheet, pin 36 has no pull-up at start
and is not in the list of pins with a short pulse at power-up. VERIFY with a meter that it stays low from switch-on until then, and also while the ESP32 is being programmed. RPWM and LPWM alone set the direction.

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
| Current sense | `IS` pin could give rough stall/jam detection, not connected yet (§8.4) |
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
- **Current limit, not in version 1:** leave the BTS7960's `IS` pins **unconnected.** They give a voltage that grows with the current, and it can pass the ESP32's 3.3 V: with 10 kΩ on the board and a
  ratio of 8500 to 1, already at about 2.8 A ([a seller's formula](https://envistiamall.com/blogs/learn/bts7960-double-43a-high-power-motor-driver-module-user-guide), read as a search extract, not Infineon's data
  sheet). In a fault it can be higher still. First measure the resistor on the real board and plan a divider. Until then a stall shows in the encoders: power on, wheel not turning.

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
| Confirm | "charger is on" signal from the rover's charging lead (§10.2) |

Framework: `opennav_docking` with the `SimpleChargingDock` plugin
(`use_battery_status: true`, `staging_x_offset: -0.7`,
`controller.dock_collision_threshold: 0.3`). Camera detection feeds
`detected_dock_pose`; battery state feeds `isCharging()`.

Sequence: battery < 20 % → cancel task → navigate to staging → dock action (creep
at 0.04 m/s) → current detected → docked. Undock only above 95 %.

**Never decide "docked" from a pose** — only from the charging itself. Handle: dock pushed
away, missed contacts, 10 s timeout → back off 0.3 m and retry.

### 8.8 Safety limits

- Speed cap in firmware, not only in Nav2.
- `/cmd_vel` timeout stop.
- One button on the rover cuts the wheels and the arm through two relays (§4.3).
- Tilt cutoff: if the IMU shows > 30° for 0.5 s, stop.
- Low battery: stop at 10.2 V, in software; the pack's own cut-off is the last limit (§4.4).
- **Coming back after a stop (rule):** releasing the button, or power coming back in any way, moves nothing. This holds for the rover, the arm and the pod.
  - The ESP32 starts in the state "stopped", with all PWM outputs at zero. It enters the same state whenever the motor
    voltage goes away, the USB link is lost, or commands stop arriving.
  - The arm's software starts with the servos' torque off. Before switching it on, it reads where each joint is and
    makes that the target. If a joint cannot be read, torque stays off.
  - Commands from before the stop are thrown away. The robot leaves "stopped" only after a person clears it in
    the program **and** a new command arrives. The model may not clear it by itself.
  - Test with the wheels lifted and the arm resting on the table: hold a drive command, press the button,
    release it. Nothing may move. VERIFY on our servos that they stay limp when their power returns, also while the program still sends positions.
- **Driving with the arm (rule):** drive only with the arm parked, or with anything it holds kept close to the body.
  - **Exception:** slow driving with the arm stretched forward, only while it is working: at most **0.15 m/s** and
    **1 m/s²** when starting or braking, on a flat floor. VERIFY on the real robot. On paper the rover tips forward at
    0.35 g with 250 g held far out, and when it hits a fixed edge at about 0.4 m/s.
  - Do not lift and drive at the same time: the battery's voltage may dip too far (§4.4).
  - Parked, it tips at 0.71 g when braking and 0.88 g sideways, and its most loaded servo holds 3.7 of its rated 10 kg·cm
    while braking at 0.35 g. All of this uses estimated masses.
- **Reversing (rule):** nothing sees behind the robot. The Wi-Fi mast sticks out 26 behind the plates and the guards of the e-stop 29,
  so turn to face the way before driving. Only backing away from the dock is allowed: straight, slowly, and with the space behind checked first.
- **Places the moving arm can hit (rule):** the Wi-Fi mast, the charge jack, the power switch and the e-stop. The program must keep the
  arm away from all of them, and from the display. This is a software limit, so nobody reaches in while the arm has power.
- **Charging on the rover (rule):** park the arm, press the button, then plug in. **The button stays pressed until both plugs are out again.** The front sockets are inside the arm's reach. The button
  cuts wheels and arm, but not the charging, the Pi or the display: the robot can still talk.
  - **Second barrier, in software:** arm and wheels stay locked when the pod's gauge shows charging, or when its current jumps by more than 1 A towards charging within 2 s. Only a person clears the lock,
    after both plugs are out. A busy pod can hide the charging, so the button comes first. Not programmed yet.
  - **The lead from the front to the pod stays in,** also while the arm works, as long as no charger is connected.
- **Charging the pod on a table:** the arm may work meanwhile, if the pod stands out of its reach (§9.7).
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
| Overall, wheels included | about **346 × 317 mm**, from the dock bracket to the guards of the e-stop. With dock pins, later, 357 (wheel width 37.4 mm per hshop drawing) |
| Base plate underside above floor | 67 mm |
| Upper deck top above floor | 132 mm |
| Display top / camera top | 438 mm / 476 mm above floor |
| Ground clearance | **20.0 mm under the bracket faces — the lowest point**; 21.5 mm under the motor bodies |
| Mass | ≈ 6.2 kg without arm, the pod included (estimate, §9.3) |

### 9.2 Frame

Two flat plates, four steel brackets, four standoffs. The frame itself has no
printed part. On the pod, the pan tower, the mast and the yoke are printed and do
carry load (§9.8).

- The four 37 mm L-brackets bolt to the **underside** of the base plate and hang
  down, so the motors sit below the deck and the wheel flanges reach the floor.
  This is what puts the deck at 67 mm instead of below the axle.
- The motor bodies reach to within 4 mm of the centreline, so **track width is
  set by motor length, not by layout preference**. 280 mm between wheel planes
  is the minimum that clears the 95 mm motor bodies; the design has 8 mm of
  slack at the centre.
- Bracket feet mount through 8 mm slots, not round holes, so the axles can be
  squared after assembly.
- **No electronics are fastened directly to a plate.** Each part sits in a printed
  holder, and only the holders have holes in the base plate. So another board costs a
  small reprint, not a new plate. The 20 mm grid of M3 holes stays in both plates for
  later parts and cable ties. (The
  Pi stands on standoffs in the pod's floor, §9.6.)
  See §9.10.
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
| The rover's parts: battery, ESP32, drivers, relays, fuses, connectors, button | §9.10 | on printed holders on the base plate |
| (`pod_base` houses Pi 5, pod UPS, speaker, mic, servo adapter, one small converter for the display) | — | all pod compute/power/audio in `pod_base` |
| Wiring harness and the 12 V bus | — | two 22 holes in the base plate at (46, −49) and (−20, −48), and the round pass at (52, −50) in the upper plate |

The gap is open on all four sides, which keeps it cool and easy to wire, but it
also collects dust and a child can reach the fuse and switch through it. A
printed side shroud for the gap itself remains a later phase, not the plate cut.

Fabrication files, cut list, and the 1:1 fit-check template live in `cad/`
(see `cad/README.md`). The plate geometry is defined in `cad/params.py`; the
DXF and the PDF drawing set are rendered by `cad/build.py`; what it needs installed
is in `cad/README.md`. An optional 3D assembly (`cad/model.py`) uses CadQuery and exists only
for visual checking before anything is cut.

### 9.3 Mass budget (estimate)

These are the figures that the checks use (`ROVER_MASS_EST` in `cad/params.py`). All are estimates except the display.

| Rover | Mass | Pod | Mass |
| --- | --- | --- | --- |
| Both plates | 950 g | Pi, cooler, SSD, M.2 board | 130 g |
| L-brackets, standoffs, screws | 260 g | UPS module with its cells | 210 g |
| Printed holders | 320 g | Shell, lid, holders, speaker, servo adapter, converter, fuse, screws | 700 g |
| Four motors | 800 g | Voice board and USB hub | 110 g |
| Four wheels | 280 g | Microphone head | 50 g |
| Rover battery, 3S2P (with an arm) | 350 g | Display (230 g, weighed by the user), its housing and yoke | 450 g |
| Four motor drivers | 264 g | Display mast with pan parts, two servos, two bearings | 470 g |
| Rover's hub with its tray | 207 g | Camera with rail and adapter (Gemini 2: 97 g) | 135 g |
| Relays, fuses, button, wires | 300 g | Wi-Fi adapter and mast | 200 g |
| **Rover** | **3.73 kg** | **Pod** | **2.46 kg** |

- **Together 6.2 kg without an arm.** The SO-ARM101 would add about 0.82 kg (on hold, §9.7).
- The pod is about 750 g heavier than earlier versions of this page said: its prints, servos and bearings were counted too light.
  **VERIFY: weigh it when it is built,** then correct the list and run the checks again.

Steel L-brackets and aluminium plate add about 500 g over a printed frame. In
exchange the frame does not creep, the wheels stay square, and the motor
mounts do not crack at the screw holes — the two failure modes that end most
first builds.

### 9.4 Sensor and component placement

| Item | Placement | Reason |
| --- | --- | --- |
| (lidar removed) | — | camera-only navigation: RGB-D depth on the display replaces the 2D lidar |
| `pod_base` stand | `160 × 184 × 70 mm` PETG on upper deck rear `X=−120..+40` (or desktop) | holds Pi 5, UPS 3S, 1× speaker, voice board with its microphone ring, USB hub, Bus Servo Adapter (A), 5 V converter; the Wi-Fi adapter is on a mast at its right rear corner |
| SO-ARM101 arm (**on hold**) | base straight on the upper plate, pan axis at `(122, 50)`: in front of the pod, 50 left of the middle; shoulder joint `Z=251` | leaves the camera a free view past the arm (§9.7) |
| Display mast (pan+tilt module) | `pan_tower` screwed to the `pod_base` lid at `X=−45`, two 6808-2RS bearings; ID8 pan servo inside + ID7 tilt servo in the mast cradle | decoupled from arm, on VESA `75×75`. Pan: commanded `±90°`, cables free to `±110°`, printed stop `±112°`. Tilt: commanded `−25°..+40°` (`−30°` for arm work), free `−30°..+45°`, printed stops `−33.5°` and `+48.5°` |
| Display | `177 × 132 × 22 mm` housing, plus a cable cover 28 wide on its left side, at `X=24..46, Z=306..438` | Waveshare 7" LCD only; no Pi/UPS inside; parked arm folds below its bottom edge |
| Depth and colour camera | on the rail on the display's top edge, lenses at `Z≈464`, top 476 | navigation, obstacles and "look and …"; pans/tilts with the display |
| Wrist camera | 32 × 32 board in the official mount on the gripper | sees the last few centimetres, which the display camera cannot; moves with the gripper |
| Battery (rover) | base plate, X 3 to 83, Y ±35, Z 73 to 118, §9.10 | powers the motors, the arm, the ESP32 and the USB hub. It does not charge `pod_ups`: the pod charges through its own jack (§10) |
| Drivers (BTS7960 ×4) | base plate trays at `(111, ±50)` and `(−77, ±65)`, §9.10 | one per motor, short 16 AWG runs |
| ESP32-S3 + IMU | base plate, behind the battery, §9.10 | flashed over its USB cable through the hub; the IMU sits on the same printed tray |
| E-stop | in the printed `estop_bracket`, middle of the back, below the upper plate, button face at `(−178, 0)`, 90 above the floor | §4.3. One button for stop, start and emergency. It cuts the wheels and the arm |
| Charging plug + dock | both in the printed dock bracket at the front; no hole for the plug in the base plate | both feed the pack's charging input only, never the motor bus |

### 9.5 SO-ARM101 + Display Pan-Tilt Kinematics

Canonical numbers live in `cad/params.py` (`SO101_*`, `STS3215_*`,
`DISPLAY_*`, `VESA_*`, `DEPTH_CAM_*`, `WRIST_CAM_*`); the CAD model is
`so101_arm_parts()` and `display_mast_parts()` in `cad/model.py`, and
`params.check()` sweeps the panning/tilting display + top cameras over
pan `±110°` × tilt `−30°..+45°` in 3D.

- **Decoupled pan/tilt display.** The Waveshare 7-inch display no longer
  rides on the arm. It stands on its own printed mast, screwed to the pod's lid at `X=−45`,
  and stays there: an **ID8 pan servo**
  in the tower turns it `±90°` soft (`±110°` mech) to face the user
  while talking, and an **ID7 tilt servo** in the cradle tilts it
  independently. Neither motion moves the arm, and the arm's parked fold
  stays below the display's bottom edge (`Z=306`) so the screen remains
  visible.
- **Mast servos.** The mast's cradle (tilt axis `45 mm` ahead of the
  pan axis and `170 mm` above `pod_base` top, i.e. `Z=372`) holds the
  tilt servo (`sts3215_servo_7_display_tilt`, horizontal Y-axis shaft);
  both its horns bolt to the printed **VESA 75×75 mm** yoke
  (`vesa_bracket`), which attaches via 4× M4 screws to brass inserts on
  the back of `display_housing`. The pan servo
  (`sts3215_servo_8_display_pan`, vertical Z shaft) sits in `pan_tower`
  and only turns `pan_hub`; two ball bearings carry the weight. Cables
  run in a loop behind the tower and mast (no continuous rotation).
  All of them, the thin round HDMI cable too, run as one bundle of about 11
  over the clamp bars (`cable_bar`), in a black sleeve that ends in `display_cable_cover`. The camera's cable may stay visible behind the display (decided by the user). Free lengths: 130 while turning, 128
  while tilting. A mock-up with the real cables comes before the clamps are final.
- **Arm on the plate, 50 to the left (on hold, §9.7).** Pan axis at `(122, 50)`, shoulder joint `Z=251`. Why, and what it can carry: §9.7.
- **Parked:** the arm is folded and turned to the left, below the display's bottom edge, so the screen stays visible.
- **Clearances & torque.** Over the full pan × tilt sweep, the display +
  top cameras clear `pod_base` top by about **90 mm** and keep about 24 mm to the parked arm. The
  swept bottom stays at `Z≈292` (arm base top `Z=204`). Worst-case static tilt load (`~819 g` with a 100 g camera, looking
  down 30° ≈ `3.4 kg·cm`, with the display counted at 397 g) is **~34 %** of the 12 V
  STS3215 C018's rated `10 kg·cm`. Pan gravity torque is ~0 (vertical axis).
- **Control & power.** Two separate servo buses, each with its own **Waveshare Bus
  Servo Adapter (A)**: the one in `pod_base` (UART to the Pi) drives pan and tilt from the
  pod's UPS, the one on the arm (USB) drives the arm's six servos from the rover's battery or a 12 V mains supply (§4.2).
- **Cameras (two).** They are the main inputs of the planned model that drives the base and the arm
  from pictures and a command, so both need a rigid mount, a repeatable position and, where possible,
  fixed focus. One **depth and colour camera** on top of the display serves navigation,
  obstacle distance, arm target localization and the "look and …" functions. A small **RGB wrist camera** sits in the official
  mount on the gripper, for final-grasp alignment (cable along the arm: VERIFY).

### 9.6 Pod Base Stand, Display Mast & Slim VESA Display Housing

Canonical numbers live in `cad/params.py` (`POD_BASE_*`, `DISPLAY_*`,
`VESA_*`); the printed parts are in
`cad/pod_parts.py` and `cad/model.py` places them.

- **Pod Base (`pod_base_shell` + `pod_base_lid`, printed PETG):**
  `160 × 184 × 70 mm`, walls and floor 3, lid 4 with ribs 6 deep. Five posts each hold a
  M3 insert for a lid screw and a captive M4 nut. The rover bolts to the four corner posts
  from below (`POD_BASE_BOLTS`: `X = −112` and `+32`, `Y = ±84`). The fifth post was for the table foot, which is no longer used. Fix each nut
  with a drop of glue before the boards go in. The bolts are M4 × 16 knurled thumb screws (head at most 16 wide and 10 high) with a spring washer each,
  turned by hand, no tool. Snug only, about 0.5 N·m: they squeeze the 5 mm of plastic under the nut.
- **Inside, in four storeys** (pod frame: from the pod's centre, +X front, +Y left, z from the pod's underside):

  | Storey | What lies there |
  | --- | --- |
  | Floor | Right: `pi5_board` with `nvme_ssd` on top, USB sockets to the rear, HDMI and USB-C to the middle. Left: `pod_ups`, its four sockets to the rear. Between them `servo_bus_adapter`. Left rear corner: fuse and two 5-way lever connectors, wires up. Beside the UPS at the left wall: one 2-way connector for BAT. Left front: `pod_buck` on its edge. Front wall: `speaker_driver`, and two 2-way connectors for the display's 5 V beside the Pi |
  | `pod_cable_tray`, z 24 to 38 | over the servo adapter. Holds the HDMI cable's spare: one turn round its rib is 137, four fit. Beside it a channel for the power wires |
  | `pod_middle_plate`, z 38 to 40 | covers the bare cells. Carries the voice board, holds the four cables to the display side by side, and stores the spare of the camera's cable round a drum. In front of it, above the speaker, the USB hub on `pod_hub_holder` |
  | `pod_inner_cover`, z 57 to 59 | one flat plate over everything, four M2.5 screws. It comes off without unplugging a cable. `pod_cover_door` lifts out by a tab of black cloth tape: fuse and lever connectors lie under it, the cells stay covered. **The lid lies over it,** so the lid must come off first; the door only saves the cover's four screws |

- **The USB hub's sockets** (x 31.5 to 63.5, y −52 to 55), VERIFY on the hub:

  | Socket | Use |
  | --- | --- |
  | side, y −30 | Wi-Fi extension, straight plug |
  | side, y −5 and y 21 | free |
  | end, left | voice board |
  | end, right | the hub's own cable and its micro-USB input |

- **Air:** in through five slots in the front wall, above the Pi's boards, to the hole in the M.2 board over the cooler's fan. Out through nine slots in the right wall, below that board.
  Six slots in the left wall, near the front, let air in for the UPS and the converter; the nearest is 74 from a sound hole. No fan blows on the microphone's side. **Check once with a strip of paper** that air really goes in there, and read the UPS's temperature in the bench test. **Not measured:** the owned cooler is not the drawn one. Check the Pi's
  temperature at full load with the lid on (`python scripts/ups_status.py` and `vcgencmd measure_temp`).
- **Charging jack and switch** sit straight in the 3 thick walls: the jack in the rear wall (hole 8.2, y 59.5, z 28), the switch in the left wall (hole 12.2, x −55.5, z 33).
  **Test the fit before the shell is printed:** we do not know yet if either part has a thread and nut.
- **Cables to the outside:** to the display up through the lid's slot, under the slit collar `pod_lid_collar`; Wi-Fi through a slot in the right wall behind the mast (below); to the rover down
  through an opening in the floor.
- `wifi_adapter` outside, on the Wi-Fi mast (below).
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
- **Fixing the Pi:** the M.2 board already uses the Pi's four holes, so the stack stands on
  four M2.5 standoffs. The stack never comes apart:
  1. Turn the stack over. Replace the four screws under the Pi, **one at a time**, with M2.5
     male-female standoffs, 6 mm body and 6 mm thread. The thread goes up through the Pi and
     4.4 into the brass spacer.
  2. With the pod off the rover, stand the stack on the shell's floor, over the four holes.
  3. From below, start four M2.5 × 6 flat-head screws by hand, then tighten. They hold 3.1
     in the standoffs and end flush with the floor.
- **Order for taking out:** inner cover, voice board, hub, hub holder, middle plate, cable tray, UPS. Then the Pi, the servo adapter and the converter are free. Each lifts straight up. Before the cable tray: servo adapter's two wires out of the lever connectors, they run through a hole in the tray.
- **Opening the pod, also for the fuse:** Pi shut down, pod switched off, charger unplugged, arm moved clear of the pod. The cells stay live. **Hold or support the display
  and lid the whole time:** tipped back, their weight pulls the open pod over backwards on a
  table (estimate). On the rover they reach 289 behind the pod. Lift the
  microphone head off its tape first: it covers a lid screw. It hangs on its cord, and its ribbon stays plugged in. Undo
  five M3 screws, lift the lid 12, then tip it back over the rear wall. This uses 34 of the
  40 spare length stored in each cable. The ribbon needs 113 of its free 156.
  To go deeper: peel the ribbon's tape off the inner cover, undo its four screws, and slide ribbon and cables out through its opening. Unplug the ribbon at the voice board only if the lid must come off completely.
  Only the rover's USB cable goes down through the floor, so unplug nothing else for this.
- **Display housing (`display_housing`, `display_housing_back`, `display_cable_cover`):** `177 × 132 × 22 mm`, printed PETG.
  - The Waveshare 7inch HDMI LCD (H) goes in from behind and hangs on its four ears. Thin
    washers under the ears bring its glass level with the bezel.
  - The back carries four M4 brass inserts on a **75 × 75 mm VESA pattern**. They are pressed
    in from inside against a shoulder, so the screws cannot pull them out.
  - The cables come from behind to the left side. HDMI and the power plug sit there under
    `display_cable_cover`, which comes off with two screws while the display is in place.
    The sockets are marked on the back. The display's VGA socket has a mini HDMI shape; it is
    not used, and the housing covers it.
    The HDMI plug must be **straight**, and with its sleeve at most 22 × 12 and 28 long beyond the
    socket. At the Pi: straight too, at most 18 × 10 and 30 long. Angled plugs do not fit.
  - The five buttons are reached through holes in the right side.
- **Camera rail (`display_top_rail`) and adapter (`display_camera_adapter`):** the rail bolts to
  the housing's top edge with four M3 screws and fits any camera. The adapter is made for the
  Orbbec Gemini 2, so another camera needs only another adapter. **Keep both unprinted until the
  real camera is measured.**
  - Two narrow posts hold the camera by the M3 threads in its rear face. They leave most of its
    cooling fins open. Fit rail and adapter first, then the camera.
  - The cable needs about 680 from the Pi, with part of a turn round the drum and 40 spare for the lid. 0.8 m leaves about one turn more (101), 1 m three.
    It leaves the sleeve right before the cable cover and runs up openly.
  - The cable leaves at the left end and runs down behind the housing. Tie it to the slots in the
    back: that is its strain relief. The camera also has two M2 threads, 15 apart, for a plug with
    locking screws.
  - The datasheet's pictures disagree on which end the socket is. If it is the right end, turn the
    camera over and rotate the picture in software.
  - Space of 132 × 36 × 51 above the housing is kept free for another model, and the Wi-Fi mast
    clears it.
- **The camera is the only obstacle sensor, and it turns with the display.** It sees only where
  the face points, 91° wide. Nothing sees the sides or the rear.
  - Floor ahead of the plates that it cannot see, over the rover's whole width: 620 with the
    display level, 340 at 15° down, 160 at 30° down. The parked arm hides nothing of it.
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

### 9.7 Arm (SO-ARM101), on hold

**ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.**
This section stays as a record, for comparing another arm with it. **Both plates wait too.** The upper one has four holes for the arm and two for `arm_nut_frame`. The base plate's battery tray depends on the battery, and that on the arm.

Not owned. The parts and the assembly are in `ARM_ORDER.md` and `ARM_ASSEMBLY.md`, both on hold. All shapes and masses come from the official files (commit `141aea7`). We compared them with the
files to print: the same shapes. So the sizes are settled; what still has to be measured or tested is sorted in `ARM_ORDER.md` 6.

**On the rover.** The base stands on the upper plate, pan axis at `(122, 50)`. Four M4 × 25 screws go down through its own
holes and the plate, into nuts in `arm_nut_frame` under the plate. `ARM_DOCK_Y` in `cad/params.py` is the only number
that sets the 50.

- **Why to the left:** in the middle, the arm hides its own working area from the display camera.

| Arm's base, display tilt −30° | Depth sees the target | Colour sees it | Gripper is seen |
| --- | --- | --- | --- |
| In the middle | 30 % | 19 % | 41 % |
| 50 to the right | 53 % | 43 % | 62 % |
| **50 to the left** | **57 %** | **38 %** | **81 %** |
| 60 to the left | 56 % | 45 % | 88 % |

  Share of 272 calculated target places on the floor in front, each row with its best display pan. "Gripper is seen" means
  at least a tenth of it. 60 leaves no room at the plate's edge.
- **One fixed position is enough:** the figures for 50 to the left all belong to pan −20°, tilt −30°. 5° more or less pan
  costs at most 10 points. At tilt −25° they are clearly worse: 40, 19 and 54 % at the best pan.
- **What the camera does not see:** the gripper just above the floor. That is the wrist camera's job.
- **Tilt −30° changes no part.** It is only the servo's limit; the stops are at −33.5°.
- **After every refit** calibrate again where the camera is relative to the arm.

**What it can carry.** Recalculated on 2026-12-31 for the arm as we print it (PETG, four walls, 20 % infill). VERIFY: weigh the built arm, then calculate again.

- **Weight: about 810 to 840 g** with servos and wrist camera, not the 667 g of the official simulation file. That file matches the maker's light print (PLA, 15 % infill). The CAD
  checks still use 667 g; we repeated them with the higher weight, and they pass.

| Gripper's distance from the pan axis | Gripper level to 45° down | Steeper, up to straight down |
| --- | --- | --- |
| 220 | 130 g | 90 g |
| 250 | 130 g | 20 g |
| 280 | 90 g | nothing |
| 300 | 60 g | nothing |
| 325 | 20 g | nothing |
| 350 | nothing | nothing |

- The table holds for every height between the rover's floor and the shoulder, and stays within the servo's rated 10 kg·cm. The angle is that of the line from the wrist's axis to the gripper's tip.
- **In plain words:** as designed, the arm picks up a pen, an empty paper or plastic cup or an empty drink can, from the floor or from a table, up to about 300 from the pan axis with the gripper
  at most 45° down, or up to 250 straight down. A phone or an apple (about 200 g) is too much to rely on, and a full can (about 350 g) is too heavy.
- **So plan for about 100 g, close to the base.** 200 g works only closer than about 180, with the gripper pointing down steeply. The 250 g in the tipping figures is a safety case, not a promise.
- "Nothing" also means: in some of these poses even the empty arm is over 10, for example 10.9 at 350 with the gripper 60° down.
- **Stretched out to 440, the shoulder needs about 12 kg·cm for the empty arm,** 16 with 100 g and 20 with 200 g.
- **Our limit of 50 % gives about 15 kg·cm** at 12 V while standing still, about 12.4 with the rover's battery at 9.9 V, and less the faster the joint turns. So the empty
  arm can just lift itself from full reach on the table supply, slowly. On a low battery it cannot be relied on.
- **What happens then:** the overload protection should not trip, because it starts at 80 %, above our limit. The arm stops or sags instead, and the servo gets hot. By Waveshare's table it may switch
  off at 70 °C, and then the arm drops. VERIFY.
- **Rule for our program, proposed:**
  1. It calculates the load on every joint from the pose and what the gripper holds (as `joint_loads` in `cad/so101.py` does), and refuses every pose above **10 kg·cm**. A move that lowers the load is always allowed, or the arm could not come back from too far out. If it holds something of unknown weight, it counts 100 g.
  2. As a simple outer limit on top, the gripper stays within **350** of the pan axis. Further out only empty, on a table, for tests.
  3. The shoulder lifts at 10° per second at most. At 9.9 V about 11.3 kg·cm is then left; at 20° per second it would be only 10.2.
- **If it does hang far out:** draw the elbow in first (that needs only about 6 kg·cm), then lift the shoulder.
- **The limit stays at 50 %.** 65 % would carry the empty arm, but it would press on a caught hand with about 19 N instead of 15, 100 mm from the joint. It changes nothing in a fall, because
  then the power is off.
- **Test on the built arm:** empty, gripper level at 350 (about 9 kg·cm), hold for 5 minutes. Pass, proposed: servo 2 stays below 60 °C (register 63) and does not sag.

**Finding: a stronger servo in the shoulder is not enough either** (user, 2026-12-31). We looked at the Feetech STS3250: same size, plug and voltage as the STS3215, 74.5 g, 16 kg·cm rated and 50 at a stall. With it
in the shoulder the arm would lift about 130 g up to 300 from the pan axis at every angle of the gripper, with a second one in the elbow 120 to 200 g there. A full can (350 g) stays out of reach. It would need a torque
limit of 40 %, so it presses on a caught hand with about 20 N instead of 15 at 100 mm from the shoulder, and it takes four M2 machine screws, not the self-tapping ones. Calculated, never tried.
Sources: [Feetech's specification](https://evelta.com/content/datasheets/501-STS3250.pdf), [Robonine's test](https://robonine.com/feetech-sts3250-smart-actuator-evaluation-of-accuracy-torque-and-backlash/).

**Parked:** `SO101_PARK` in `cad/params.py`. Folded, turned 87° to the left, everything within the wheels and behind the
dock bracket, top at 379. It keeps about 24 to the moving display and 16 to the pod. At the charge jack and the power switch a hand has
100 free.

**Leads.** The servo leads leave the base through two windows at its rear, into a gap of 21 (16 at the motor holder) in front of
the pod, and turn right into the arm's box. Tie them down at once, or they rub on the speaker's grille. VERIFY that a servo plug and its bend fit in the gap.
The three leads of the arm go down through the round pass at `(52, −50)`: both USB leads on through the hole below it to the rover's hub, the 12 V lead to the lever connectors at the right.
`arm_socket`, a printed clip on the upper plate, holds the rover's XT30. The arm's plug goes in from the front.

- **Speaker:** the arm's base stands about 21 in front of it. Try the sound with a 111 × 72 box there.

**On a table, for tests and training.** Never on the pod (decided by the user, 2026-12-29). The arm is clamped to the table like a normal SO101. It brings its own servo adapter, its 12 V
lead from a mains supply on a switched socket strip, and the wrist camera (§4.2).

- **First tests:** servo adapter and wrist camera plug into a laptop.
- **Training with both cameras:** the user stands the pod opposite the arm, so that the Gemini 2 on the display sees it. No stand and no mount. Servo adapter and wrist camera then
  plug into the pod's Pi (§4.2).
- **From there the camera sees the arm from another side than on the rover.** So data for the rover's final model should be recorded with the arm on the rover.
- **Keep the pod out of the arm's reach:** 600 or more from the arm's pan axis, proposed; the arm reaches 440. Then it may also charge while the arm works (§8.8).
- **After every setup** calibrate again where the camera is relative to the arm.
- **Not proven:** Orbbec lists tested ARM computers, and we found no Pi 5 among them. Test the Gemini 2 on the Pi 5 while it can still be returned.

**Wrist camera.** A 32 × 32 USB camera board (UVC), for example InnoMaker U20CAM, in the arm's official "Hex-Nut 32x32 UVC" mount on the gripper. 640 × 480 at 30 fps, compressed (MJPEG).
Set the focus by hand, then fix it with a drop of glue. Its own USB cable runs along the arm with a free loop at every joint: about 700
to the base (estimate), so 1.5 m on the rover, and 2 m or an extension on a table. Nothing may hang into the jaw.

**Limits inside the servos, proposed.** They hold when our program fails, but not without power. Write each one with the servo alone on the bus, and check all of them at every start.

| Joint | Torque limit (register 16) | Angle |
| --- | --- | --- |
| 1 pan | 40 % | ±90 |
| 2 shoulder | 50 %, that is 15 kg·cm and about 1.5 A at 12 V | −65 at the back, 5 before the printed stop (§4.3) |
| 3 elbow | 50 % | as calibrated |
| 4 wrist flex, 5 wrist roll | 30 % | as calibrated |
| 6 gripper | 25 %, about 0.7 A | as calibrated |

- These are starting values from our estimates. VERIFY on the real arm.
- **`scripts/arm_servos.py` writes and checks them** (tried on a simulated bus only). First calibrate **without** the shoulder stop: LeRobot's zero is the middle of the recorded range, and the stop would shift it by about 15°.
- **LeRobot compares the angle limits with its calibration file at every start.** They differ now, so its own commands ask, and Enter puts its limits back. Our program must call
  `connect(calibrate=False)`, and then write and check ours.
- **LeRobot also sets the acceleration to its maximum** (254, register 41) at every connect, for smooth following of a leader arm. Our program sets a gentle value again.
- **LeRobot writes its own gripper limits at every connect** (torque 50 %, protection current 250, overload 25 %; `configure()` in `so_follower.py`). So our program writes ours again
  after that, and reads them back.

**Start, with the torque off** (rule in §8.8):

1. Power returns. The servos must be limp. VERIFY on ours.
2. The program reads all six angles. If one cannot be read, it stops here.
3. It writes these angles as the targets.
4. LeRobot connects. Its `configure()` switches the torque **on** at its end, so step 3 must come before it, or the arm may jump to an old target.
5. It writes our limits again and checks them.

**First test of this:** the arm lying on the table, a hand at the switch, one joint after the other.

**Testing the shoulder stop** (`shoulder_stop`, a candidate until the real arm is here). It stands behind the shoulder's motor holder, turns with it, and is held by two cable ties. On top are 4 of soft
rubber. The arm first touches at about −70. In a fall the rubber gives way, and the arm may swing on for a moment, to about −76 at most in the drawing. There it still stays 59 from the stop button (§4.3). If the stop breaks, nothing keeps the arm off the button. By our estimate a falling arm brings up to 1.6 J with 250 g in the gripper and 0.75 J without; gear friction will take some of it. It lands close to the shoulder's axis, so the force is high, and
the arm's own printed shoulder may break first. So:

1. No load. Lean the arm back by hand until it touches. Measure the angle: about −70.
2. Torque off, let it fall from 5° before the stop, then from 10°, 20° and upright. Look for cracks after each fall, at the stop and at the shoulder.
3. Only then with a weight. Keep hands and the pod away.

### 9.8 Printed parts and fabrication

The rover's frame is not printed: its plates are cut. Three printed parts do carry bending load: the pan tower, the display's mast and its
yoke. The order's settings for them (walls, infill, print direction) are therefore part of the design.

| Part | How | Material / why |
| --- | --- | --- |
| Base plate | laser or waterjet | aluminium 5052, 2 mm — stiffness for the motor mounts |
| Upper plate | laser or waterjet | aluminium 5052, 3 mm — arm reaction and pan-tilt loads |
| L-brackets | bought | 3 mm steel, 37 mm motor pattern |
| Board adapters, masts, battery retainer | printed | PETG — tough, cheap, forgiving |
| Pan-tilt, dock bracket, display frames | printed | PETG; ASA if a part sits near the motor heat. The dock bracket **must be insulating PETG** (§10) — it keeps the charging wires clear of the aluminium plate |
| Arm: official SO-101 files (**on hold, print nothing**) | printed | PETG, decided by the user (the maker prints in PLA+), gauges first (`ARM_ORDER.md` 2) |
| Never | | PLA — creeps under load and in a warm room |

Tooling these parts require: digital calipers, an M3 fastener assortment, and a
filament dryer if printing PETG in this climate. Heat-set inserts are needed
only in printed adapters, not in the plates.

### 9.9 Assembly order

**The robot is built in this order: pod, rover, arm last** (decided by the user, 2026-12-30). The pod: `POD_BUY_FIRST.md`, then `POD_ORDER.md`. The arm is on hold (§9.7), and both of the rover's plates and
its battery wait for it. This is the rover:

1. Print `cad/out/template.pdf` at 1:1 and check it against the real motor,
   bracket, wheel, Pi 5, and UPS module. Correct `cad/params.py` if anything
   disagrees.
2. Cut the two plates from the DXF files, **both only when the arm is chosen** (§9.7). Bolt the four L-brackets to the underside of
   the base plate.
3. Mount the motors and wheels; verify the L/R pattern before wiring.
4. Screw the printed holders to the base plate from below, the hub's tray last. Wire the rover's
   supply (§4.3) and the drivers **before the upper plate goes on**: their screw terminals cannot be reached later.
   **All fuse holders are wired in now, still without fuses.** Then follow "First power" below.
5. Bring up one motor with the ESP32, with the 10 A fuse of "First power"; confirm encoder
   direction and PID sign.
6. Add the remaining three; confirm mecanum kinematics by hand test.
7. Stand off the upper plate; mount the finished pod; install ROS 2 Jazzy.
8. Add the depth camera; confirm image/depth topics and USB bandwidth/power. The wrist camera comes with the arm.
9. Calibrate odometry; run camera-based navigation; then Nav2.
10. Only then: the arm, once one is chosen.

**First power: no fuse is missing, and none is bigger than written.**

| Fuse | Protects | It must be there |
| --- | --- | --- |
| 2 A slow, pod | everything on the UPS's battery output | from the first desk test on (`POD_BUY_FIRST.md` 4) |
| 5 A, charging | the pack's charging lead. The pack builder puts the holder in | look for it before the charger is connected the first time |
| 20 A, main | all of the rover's wires | behind the pack's plug, before anything else. For the first tests **10 A** |
| 1 A | button and relay coils | before the main fuse goes in |
| 2 A, hub | the rover's hub | before the hub is connected |
| 5 A, arm | the arm's leads and adapter | comes with the arm, on the arm. **Until then the arm's 12 V lead is not connected to the rover's plus connector** |

1. Pack unplugged, button pressed, all fuses out, motors unplugged from the drivers, wheels off the ground.
2. Meter on resistance, between plus and minus behind the main fuse: no lasting beep. A short one is only the drivers' capacitors filling.
3. Plug the pack in. In front of the main fuse 9 to 12.6 V, + where it should be. Behind it nothing.
4. Unplug the pack. Put in 1 A and, as main fuse, **10 A**. Pack in again, button released: both relays click, and the voltage is there behind them. Button pressed: it goes to nothing.
5. The hub's 2 A fuse, then the ESP32. Then one motor, then all four, still with the wheels lifted.
6. Only when all this works, put in the 20 A main fuse for driving.

**Before every change:** press the button and unplug the pack. If a fuse blows, find the reason first. The switch-on peak (§4.3) might blow the 10 A fuse; if it does so twice with nothing else wrong, tell us.

### 9.10 Between-decks layout (paper design, before cutting)

Every part sits on a printed PETG holder (`cad/rover_parts.py`). The holders stand on the base plate, and M3 screws go in from below into brass inserts. For them the base
plate has holes of its own; the 20 mm grid stays for later parts and cable ties. Coordinates are plate coordinates: origin at the plate's centre, +X front, +Y left, Z from the
floor. The base plate's top is at Z 69, the upper plate's underside at Z 129. `python cad/check_rover.py` checks overlaps, screws and the room for hands and plugs.
**Nothing of this is measured. Print no holder before its part is here (`POD_MEASUREMENTS.md`, 17 and 18).**

| Item | Space | Held by | Notes |
| --- | --- | --- | --- |
| Rover battery | X 3…83, Y ±35, Z 73…118 | `battery_tray`, 4 screws, one strap | §4.3 |
| Two relays in sockets | X −51…23, Y 35…118, Z 76…114 | `relay_rack`, a cable tie each | 22 at the inner end for the wires. The relays pull out to the left |
| Four fuses | X −50…18, Y −100…−75, Z 71…104 | `fuse_rack` | From the front: main 20 A, coils 1 A, charging 5 A, hub 2 A. 25 above them to pull a cap, 15 at each end for the wires |
| Lever connectors, supply (6) | X 47…66, Y −115…−60, Z 71…101 | `lever_rack_right`, one cable tie | Wires to the front, 18 free. To open a lever, lift the connector out |
| Lever connectors, others (6, room for 8) | X 47…66, Y 43…115, Z 71…101 | `lever_rack_left`, one cable tie | same |
| ESP32 on its expansion board | X −93…−21, Y ±34, Z 76…107 | `esp32_tray`, one strap | Its USB plug points to the front and has only 22 before the battery: use a cable with an **angled** plug |
| MPU6050 | X −50…−33, Y −59…−34 | tab on `esp32_tray`, 2× M2.5 | X arrow forward |
| Four motor drivers | centres (111, ±50) and (−77, ±65) | two `driver_tray_front`, two `driver_tray_rear` | **Heat sink down, plugs up.** See below |
| USB hub | **under** the plate, X ±58, Y 0…58, Z 35…62 | `rover_hub_tray`, 4 screws | Plugs to the right, 45 free. Lowest printed part 32 above the floor |
| E-stop | X −153…−93, Y ±25, Z 71…109; button face X −178, Z 90 | `estop_bracket`, hole 22.5 | Place decided by the user (§4.3). The pod's cables pass over it, with 20 to spare. Fit the button after those cables |
| Charging plug | Y 0, Z 59, front face X 166.5 | `dock_bracket` and `dock_cover` | §10.1. No hole in the plate |
| `arm_nut_frame` (**on hold**) | under the upper plate, X 62…148, Y 12…88, Z 121…129 | 2× M3 flat from above | Holds the arm's four M4 nuts against the metal |
| Cables of the motors | slots in the base plate at (110, ±8) and (−110, ±31) | – | The rear ones come up between the e-stop and the drivers |
| Cable opening under the pod | upper plate (−102, 0), slot 48 × 24 | – | The pod's own opening is 32 × 18. Only the rover's USB cable passes here. Glue an edge strip, 2 thick at most, on the cut edge only: a lip on top would sit under the pod's floor |
| Pod | upper plate, four 4.5 holes at `(−112, ±84)` and `(32, ±84)` | thumb screws from below | A free lane from the side to each screw. Keep wires out of it |

**The motor drivers (BTS7960, "IBT-2").**

- The heat sink is under the board; capacitor, screw terminals and pin header are on top.
- **Count the heat sink as live.** It lies on copper that is joined to the motor outputs, with only its paint between. So it stands on closed plastic, never touches a plate, a
  bracket or a loose wire, and has 3 of air to other metal. Hold the board with nylon spacers or printed posts, not with a metal strap.
- Each board stands on four nylon M3 spacers, as long as the heat sink is high, about 25 (VERIFY), with nylon screws, or on plastic cable ties through the tray's slots. Under the heat sink are 1.5 to 2 of closed plastic.
- **The front boards have their pin header at the front end, X 124 to 136.** Only there can its wires bend up ahead of the arm's nut frame. Their power terminals then point back, to the lever connectors.
- **Little height is left:** with the heat sink taken as 25, the board as 1.6, header and plug as 17 and 7 for the bend, about 2 to 3 stay free. If the real board with its plug is more than 2 higher,
  the trays or the plugs must change.
- The heat sink's two open ends stay free for air.
- Its size is not measured. Shops say 50 × 50, and 32 to 43 high.
- Sources: [seller's page with pictures](https://www.nznelectronics.co.nz/products/bts7960-ibt-2-h-bridge-dc-motor-driver-module), [a user who took the heat sink off](https://forum.arduino.cc/t/bts7960-btn7960n-ibt-2-motor-drive-module/1142926).

**Ways of the cables.**

- **Pack to main fuse:** behind the battery on the right. **Fuse to the relays:** over the ESP32's plug, X −20…2, Z 106…128.
- **Relays to the right connectors:** the same way back, then Y −58…−47. Not over the battery: the arm's nut frame is there.
- **From the right connectors:** 16 AWG to each driver.
- **Driver signals:** from the front boards back between them, then over the battery at Y −20…9, beside the nut frame.
- **Hub cables:** through the two 22 holes in the base plate.
- **Charging lead:** from the fuse down through the hole at (46, −49), round the hub's tray, over the front motors (7 free) to the dock bracket. About 330 long, so 450 has some to spare.
- Cables go through the holes in their black sleeve. Take the sharp edge off every hole first. Tie them down so that nothing touches a wheel, a motor or a heat sink.

### 9.11 What comes apart

| Unit | Stays together as | Comes off by |
| --- | --- | --- |
| Pod | `pod_base`, pan and tilt, display, Gemini 2, Wi-Fi mast | four M4 thumb screws from below, by hand, one USB cable to the rover's hub and the charging lead |
| Arm | arm, wrist camera, its box with servo adapter and fuse | four M4 bolts, two USB plugs and its 12 V plug |
| Rover | plates, wheels, battery, hub, ESP32 | – |

| Combination | Use |
| --- | --- |
| Pod alone on a table | chat, "look and …" (the camera's colour image) |
| Pod opposite the clamped arm on a table (§9.7) | tests and training with both cameras |
| Arm and a laptop | first tests and calibration |
| Pod and arm on the rover | mobile manipulation (current CAD assembly) |

- **The display module stays on the pod.** The pattern that holds it (four M3 at `(±30, ±30)`, two pins, at X −45 on the lid) is now only for building and repair, no longer for
  swapping. The cables go through the open 18 × 32 slot, without a connector block or ports.
- **The arm on the rover:** pan axis `(122, 50)` on the upper plate, its own base, four M4 into `arm_nut_frame`.
- **On a table** the pod stands without a foot: about 2.46 kg by our estimate (§9.3). It tips over at a push of about 5 N at the top of the display when that is turned far to the side,
  or 5.5 to 7 N when it looks straight ahead; or when the pod is tilted by about 28°. Hold it when you press on the screen.
- **Before lifting the pod off:** switch it off, press the rover's button, and unplug the USB cable and the charging lead. The loose plug goes into its clip on the upper plate.
- **Never plug or unplug a servo lead with the power on.**
- **Which arm profile to load:** the arm's adapter shows up on USB. Whether it stands on the rover or on a table follows from the ESP32: it answers only on the rover.

## 10. Charging on the rover, and the dock later

**Decided by the user:** version 1 has two charging plugs side by side at the front. Version 2 has pins, and the robot drives to a dock by itself.

| Version 1 | Rover | Pod |
| --- | --- | --- |
| Charger | Mascot 4041, 12.6 V, 3.3 A (§4.3) | the UPS's own, 12.6 V, 2 A (§4.2) |
| Socket at the front | Powerpole in the dock bracket | round, 5.5 × 2.1, the end of the extension lead |
| Way | the pack's own charging lead, 5 A fuse | extension lead between the decks, to the pod's charge jack |
| Can be mixed up? | no, the shapes differ | another supply with the same round plug fits: **label "POD, 12.6 V ONLY"** at the front and at the pod |

- **The two circuits never join,** not even their minus wires. Joined, one pack could push current into the other, and a charger's minus could go round the pack's protection board.
- **The ground through the USB cable** is no problem: each charger's current returns to its own charger, because their outputs are separate from the mains. The Mascot is one of that kind (class II).
  **Check** the double square on the label of the pod's charger. If it is missing, use only one charger at a time.
- **Places, approved by the user (2026-12-30):** the pod's socket directly above the rover's plug, the pod's jack in its rear wall. The lead runs between the decks, then up through a closed slot of 24 × 15 at the upper
  plate's rear edge, X = −134, under a printed cap. The way is about 440 from the socket to the jack (from the CAD), so 0.5 m is enough. Three stick-on clips hold the lead under the upper plate, at least 5 from the motor drivers' heat sinks.
- **Taking the pod off the rover:** arm parked, everything off. From behind, on the left beside the stop button, pull the lead's plug down out of the angled adapter: about 17 of the plug stands below the upper plate, with room to go down 25 (from the CAD, VERIFY). Grip it in front and behind: the stop button's bracket is 5 beside it. If it sits too tight, take off the cap instead (one screw) and pull adapter and plug out of the jack to the rear. Unplug the pod's USB cable from the rover's hub.
  Four thumb screws, then lift the pod with two people. The lead stays on the rover.
- **On a table the charger goes straight into the pod's jack.** Fit the angled adapter and `pod_charge_cap` (one screw) only when the pod goes on the rover: the adapter opens downwards, only 8 above the table.
- **The extension lead:** ready-made, 5.5 × 2.1 plug to socket, 0.5 m, 20 AWG or thicker, 3 A, for example Delock 83290 (straight plug, 18 AWG, 5 A), and an angled adapter at the pod's end, for example
  Delock 80794. VERIFY both plugs' sizes. It loses less than 0.1 V at 2 A. No fuse of its own: the charger gives 2 A, and the UPS has a 3 A resettable fuse at its input.
- **Not chosen:** one plug with four contacts (needs an adapter for the pod's charger, pulls out with up to 88 N, and both batteries come off together). A converter from the rover's battery
  (the pod would run longer, but by our estimate the rover drives about 40 instead of 55 minutes, and the converter's 12.6 V is set by hand).

### 10.1 Dock bracket (robot side) — attachment, material, electrics

Numbers: `DOCK_*` in `cad/params.py`. Shape: `dock_bracket` and `dock_cover` in `cad/rover_parts.py`.

- **Attachment:** a printed part over the base plate's front edge, with two M3 from below into inserts at (143, ±33). The block stands 0.5 in front of the plate, so a bump goes into the plate and
  not into the screws. Its lower edge is 50 above the floor.
- **Charging plug:** it sits in a pocket in the middle of the front face. A shoulder behind it takes the push when a charger is plugged in. For the pull, a cable tie round both wires sits behind a
  printed wall. Unplugging takes 13 to 22 N per contact (Anderson), so 44 N at most. **Test:** pull with 60 N, the plug must not move.
- **Cover:** `dock_cover` closes the wires from below with two M3 × 6.
- **Material:** PETG, **insulating. This is a safety property, not a preference.** The plate is aluminium. A metal bracket or conductive filament could short the charging wires.
- **The pins' place:** two 4.0 bores from the earlier plan, empty. Version 2 gets its own pin module (§10.2).

### 10.2 What version 1 must prepare for the dock

No dock is designed here. These points are cheap now and expensive later:

| What | Why | When |
| --- | --- | --- |
| **The pack's charging lead is dead without a charger** | bare pins must be safe to touch, and the welded pack cannot be changed | **now, in the pack's order** (§4.3) |
| The pod's jack is dead without a charger | the same for the pod's pins | test on the owned UPS (§4.2) |
| Two pairs of pins, four contacts, nothing joined | the pod must charge on the dock too, each pack with its own charger | the idea: a pin module that screws on in front and **plugs into the two sockets of version 1**. No wire changes, and pins and plugs cannot be used at the same time |
| About 40 free in front of both sockets, 82 wide, and two places for its screws | room for that module | in the bracket's drawing |
| A signal "charger is on" to the ESP32 | "button pressed" cannot hold when the robot docks by itself. A lead that is dead without a charger gives this signal for free, through a divider at the charging fuse | keep one free lever connector's place there, and pin 2, 35 or 37 (§7.2) |

- **The other lock, for version 2:** while the signal is on, the ESP32 keeps the wheels at zero, except for a slow, straight move away from the dock. The arm must be parked with its torque off before the robot drives to the dock.
  Whether software is enough for the arm there, or a relay of its own is needed, is decided with the dock.
- **Known limits then:** a busy pod does not fill up on its 2 A charger (§4.2), so on the dock it must rest with a dark display. A rover that is on takes about 0.7 A, so its charger does not finish.
- **Planned before, as a start:** spring pins such as INGUN HSS-150, 59 above the floor. Brass plates of 20 × 8 on the dock, a V-shaped guide that catches ±40, a weighted base against a wall, an AprilTag.

## 11. Rejected options

| Option | Why rejected |
| --- | --- |
| TT-motor chassis (MKE-R01, acrylic kits) | no encoders, 8.4 V ceiling, toy scale, no part transfers |
| MKE-M17 (L9110) | 0.8 A / 1.5 A peak, 6–9 V — dies on a 12 V motor |
| MKE-M18 (BD62130) | 3 A is adequate, but I²C, 8-bit duty, no encoder input, latching protection |
| LiPo pack | replaced by 18650 cells, in the UPS module and in a welded pack: safer, docks in place, no balance ritual |
| Arm on the pod | rejected by the user: too heavy, and it needs a bigger battery and more plugs |
| Bigger pod battery, ports on the pod | rejected by the user together with the arm on the pod |
| Motors or arm from the UPS module's battery output | 2 A at most |
| Albright ED125 as the rover's button | 62 wide with its bolts, too wide for its place; its maker says not to use it for regular switching |
| Load switch, START button and voltage monitor on the rover | replaced by circuit E (§4.3): fewer parts, one button |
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

- [ ] Pod's power: the bench test of §4.2, before the camera and the hub are built in. Write and test the limits of the two display servos first, each servo alone and held still.
- [ ] Pod's charge jack: is it dead without a charger (§4.2)? Does its charger have the double square on its label (§10)?
- [ ] Pod's run time and charging: measure with `scripts/ups_capacity_test.py` (§4.2).
- [ ] The pod's hub and the rover's hub, both proposed (§4.2): once bought, test both for 5 V fed back into the Pi.
- [ ] Rover battery: **do not order it until the arm is chosen.** Then check the currents of §4.3 again, correct the order text, send it to the pack builder and get the answers in writing. Until then, bench tests up to 8 A.
- [ ] Another arm: the user looks for a stronger one. It decides the upper plate's holes, the rover's battery, fuses and relays, the stop button's distance, and whether the rover needs a longer or heavier base.
- [ ] **Program for the pod's pan and tilt, not written yet.** It needs: the stall test of §4.2 (bench test 2), setting the real zero once the display is on, the display's angle limits, and the start sequence of §4.2. Until it exists the display stays limp and leans on its stop.
- [ ] Circuit E on the bench: peak at switch-on, one coil unplugged at a time, pressing and releasing while the wheels turn (§4.3).
- [ ] Drivers' enable pin: no twitch at switch-on and while programming the ESP32 (§7.2).
- [ ] On hold with the arm: shoulder stop for −70: fit the candidate to the real arm and test it (§9.7).
- [ ] Sound on the bench: play and record together at 48 kHz with the `googlevoicehat` overlay on the Pi 5, and look for the 100 kΩ on the microphone board (§6).
- [ ] Voice board: [`VOICE_TEST.md`](VOICE_TEST.md) before the lid is printed, and its work at 9 V (§6.1).
- [ ] Program: listen all the time, stop speaking when a voice starts (§6.1).
- [ ] Bench-test the Waveshare 7inch HDMI LCD (H) on the Pi 5: forced `video=HDMI-A-2:1024x600@60`, picture from power-on with nothing in `HDMI-A-1`, and TTS playback through the voice board and the single `3 W 8 Ω` speaker in `pod_base`.
- [ ] Measure the `VERIFY` numbers on the Waveshare 7" LCD, the two `STS3215 C018` servos, `Bus Servo Adapter (A)`, the voice board, the hub and the RGB-D depth camera, update `cad/params.py`, and re-run `python3 cad/build.py` + `cad/model.py` before printing final parts.
- [ ] Make the face renderer fullscreen/scaled at 1024 × 600 (`sparky/display/face.py`).
- [ ] Bench-integrate the RGB-D depth camera + wrist RGB camera (drivers, USB bandwidth/power on the Pi 5, extrinsic calibration) for camera-only navigation.
- [ ] Camera: once it is here, test depth and 1080p colour at 30 fps together on the Pi, on the Pi 5, with the real cable and Wi-Fi connected, while it can still be returned. Watch for USB drop-outs and `get_throttled` (§4.2), and check that its USB 3 cable does not disturb 2.4 GHz Wi-Fi.
- [ ] Measure the CF-922AC with its antennas up, and check its Wi-Fi strength on the mast.
- [ ] Test the servo adapter on the Pi's UART at 1 Mbit/s, with 1 kΩ in the RXD wire (§5).
- [ ] Buy the display's fixed 5 V converter and test it under load before connecting the display (§4.2).
- [ ] Rover, from the owned-parts check: coupling, motor length and ESP32 version (`POD_DESIGN_LOG.md`, round 2 update).
- [ ] Bench-flex the display's cables (`CABLE_TEST.md`) across the mast tilt sweep (`−30°..+45°`) (the wrist camera's cable waits with the arm).
- [ ] Weigh the finished pod (§9.3), tip-test it alone on a desk, and later on the rover under braking.
- [ ] Both plates: **do not cut them while the arm is on hold.** Upper plate: its arm holes fit only the SO-ARM101. Base plate: the holes of the battery tray depend on the battery, and that depends on the arm.
- [ ] On hold with the arm: arm on the rover's battery: measure the voltage dip with the arm lifting and the wheels driving (§4.4).
- [ ] Measure the tipping and braking limits of §8.8 on the real robot, starting at walking the arm out by hand with the power off.
- [ ] Base plate, **before cutting**: the 12 hole at (125, 0) is out of the drawing. Check once more in the file for the cutter that it is not there.
