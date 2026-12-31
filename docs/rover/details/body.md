# Rover: plates, and what lies between them

**DO NOT CUT, ARM ON HOLD: neither of the two plates, and do not order the battery, until an arm is chosen.**

## Dimensions

All values are rendered from `cad/rover/params/`; the drawing set and the DXF are generated from the same numbers.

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
| Mass | ≈ 6.2 kg without arm, the pod included (estimate) |

## Frame

Two flat plates, four steel brackets, four standoffs. The frame itself has no
printed part. On the pod, the pan tower, the mast and the yoke are printed and do
carry load ([printed parts](../../pod/prints.md)).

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
  Pi stands on standoffs in the pod's floor, [pod body](../../pod/details/body.md).)
  See below.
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
| The rover's parts: battery, ESP32, drivers, relays, fuses, connectors, button | below | on printed holders on the base plate |
| (`pod_base` houses Pi 5, pod UPS, speaker, mic, servo adapter, one small converter for the display) | — | all pod compute/power/audio in `pod_base` |
| Wiring harness and the 12 V bus | — | two 22 holes in the base plate at (46, −49) and (−20, −48), and the round pass at (52, −50) in the upper plate |

The gap is open on all four sides, which keeps it cool and easy to wire, but it
also collects dust and a child can reach the fuse and switch through it. A
printed side shroud for the gap itself remains a later phase, not the plate cut.

Fabrication files, cut list, and the 1:1 fit-check template live in `cad/`
(see `cad/README.md`). The plate geometry is defined in `cad/rover/plates.py`; the
DXF come from `python3 cad/make.py rover plates`, the PDF drawing set from `python3 cad/make.py robot paper`; what they need installed
is in `cad/README.md`. The 3D model (`cad/rover/model.py`) needs CadQuery. The checks
run on its solids, so it is needed before anything is cut or printed.

| Plate, bracket, print | How | Material / why |
| --- | --- | --- |
| Base plate | laser or waterjet | aluminium 5052, 2 mm — stiffness for the motor mounts |
| Upper plate | laser or waterjet | aluminium 5052, 3 mm — arm reaction and pan-tilt loads |
| L-brackets | bought | 3 mm steel, 37 mm motor pattern |
| Holders between the plates, dock bracket | printed | PETG. The dock bracket **must be insulating PETG** ([charging and dock](dock.md)): it keeps the charging wires clear of the aluminium plate |

## Weight (estimate)

| Part | Mass |
| --- | --- |
| Both plates | 950 g |
| L-brackets, standoffs, screws | 260 g |
| Printed holders | 320 g |
| Four motors | 800 g |
| Four wheels | 280 g |
| Rover battery, 3S2P (with an arm) | 350 g |
| Four motor drivers | 264 g |
| Rover's hub with its tray | 207 g |
| Relays, fuses, button, wires | 300 g |
| **Rover** | **3.73 kg** |

With the pod (2.46 kg, [pod body](../../pod/details/body.md)) 6.2 kg, without an arm. The SO-ARM101 would add about 0.82 kg (on hold, [arm body](../../arm/body.md)). The checks use these figures (`ROVER_MASS_EST` in `cad/rover/params/__init__.py`, `POD_MASS_EST` in `cad/pod/params/movement.py`).

Steel L-brackets and aluminium plate add about 500 g over a printed frame. In
exchange the frame does not creep, the wheels stay square, and the motor
mounts do not crack at the screw holes — the two failure modes that end most
first builds.

## Between the plates (paper design, before cutting)

Every part sits on a printed PETG holder (`cad/rover/parts.py`). The holders stand on the base plate, and M3 screws go in from below into brass inserts. For them the base
plate has holes of its own; the 20 mm grid stays for later parts and cable ties. Coordinates are plate coordinates: origin at the plate's centre, +X front, +Y left, Z from the
floor. The base plate's top is at Z 69, the upper plate's underside at Z 129. `.venv-cad/bin/python cad/make.py rover check` checks overlaps, screws and the room for hands and plugs.
**Nothing of this is measured. Print no holder before its part is here ([rover open items](../open.md) 17 and 18).**

| Item | Space | Held by | Notes |
| --- | --- | --- | --- |
| Rover battery | X 3…83, Y ±35, Z 73…118 | `battery_tray`, 4 screws, one strap | [rover power](power.md) |
| Two relays in sockets | X −51…23, Y 35…118, Z 76…114 | `relay_rack`, a cable tie each | 22 at the inner end for the wires. The relays pull out to the left |
| Four fuses | X −50…18, Y −100…−75, Z 71…104 | `fuse_rack` | From the front: main 20 A, coils 1 A, charging 5 A, hub 2 A. 25 above them to pull a cap, 15 at each end for the wires |
| Lever connectors, supply (6) | X 47…66, Y −115…−60, Z 71…101 | `lever_rack_right`, one cable tie | Wires to the front, 18 free. To open a lever, lift the connector out |
| Lever connectors, others (6, room for 8) | X 47…66, Y 43…115, Z 71…101 | `lever_rack_left`, one cable tie | same |
| ESP32 on its expansion board | X −93…−21, Y ±34, Z 76…107 | `esp32_tray`, one strap | Its USB plug points to the front and has only 22 before the battery: use a cable with an **angled** plug |
| MPU6050 | X −50…−33, Y −59…−34 | tab on `esp32_tray`, 2× M2.5 | X arrow forward |
| Four motor drivers | centres (111, ±50) and (−77, ±65) | two `driver_tray_front`, two `driver_tray_rear` | **Heat sink down, plugs up.** See below |
| USB hub | **under** the plate, X ±58, Y 0…58, Z 35…62 | `rover_hub_tray`, 4 screws | Plugs to the right, 45 free. Lowest printed part 32 above the floor |
| E-stop | X −153…−93, Y ±25, Z 71…109; button face X −178, Z 90 | `estop_bracket`, hole 22.5 | Place decided by the user ([stop button](stop-button.md)). The pod's cables pass over it, with 20 to spare. Fit the button after those cables |
| Charging plug | Y 0, Z 59, front face X 166.5 | `dock_bracket` and `dock_cover` | [charging and dock](dock.md). No hole in the plate |
| `arm_nut_frame` (**on hold**) | under the upper plate, X 62…148, Y 12…88, Z 121…129 | 2× M3 flat from above | Holds the arm's four M4 nuts against the metal |
| Cables of the motors | slots in the base plate at (110, ±8) and (−110, ±31) | – | The rear ones come up between the e-stop and the drivers |
| Cable opening under the pod | upper plate (−102, 0), slot 48 × 24 | – | The pod's own opening is 32 × 18. Only the rover's USB cable passes here. Glue an edge strip, 2 thick at most, on the cut edge only: a lip on top would sit under the pod's floor |
| Pod | upper plate, four 4.5 holes at `(−112, ±84)` and `(32, ±84)` | thumb screws from below | A free lane from the side to each screw. Keep wires out of it |

## The motor drivers (BTS7960, "IBT-2")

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

## Ways of the cables

- **Pack to main fuse:** behind the battery on the right. **Fuse to the relays:** over the ESP32's plug, X −20…2, Z 106…128.
- **Relays to the right connectors:** the same way back, then Y −58…−47. Not over the battery: the arm's nut frame is there.
- **From the right connectors:** 16 AWG to each driver.
- **Driver signals:** from the front boards back between them, then over the battery at Y −20…9, beside the nut frame.
- **Hub cables:** through the two 22 holes in the base plate.
- **Charging lead:** from the fuse down through the hole at (46, −49), round the hub's tray, over the front motors (7 free) to the dock bracket. About 330 long, so 450 has some to spare.
- Cables go through the holes in their black sleeve. Take the sharp edge off every hole first. Tie them down so that nothing touches a wheel, a motor or a heat sink.
