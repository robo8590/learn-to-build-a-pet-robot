# Pod design log

One entry per round: decision, reason, driver, reviewer, open items.
The two engineers' working rules, `POD_TEAM.md`, are not part of this repository.

## Round 0 — Audit

- **Date:** 2026-12-28
- **Driver:** integration
- **Reviewer:** mech
- **Status:** approved by mech

### Decision

No printed part is ready to order. Fix the problems below in six rounds. No CAD
or test files changed in this round.

### Baseline

- `cad/model.py` builds: 81 parts, STEP names intact.
- `params.check()` reports no `FAIL`. The 19 tests in `test_display_params`,
  `test_head_unit_params` and `test_pantilt_params` pass.
- These checks compare a few boxes and corner points, not the solids, so they miss
  the collisions below.

The three starting points in `POD_TEAM.md` are all confirmed: the model has no
board mounts, lid screws or per-part export; the lid has raised cylinders where
holes should be; the mast sits on the pan servo with no bearing.

### Ranked problems

"Measured" comes from the CAD solids, "vendor" from a drawing listed in
[`POD_MEASUREMENTS.md`](POD_MEASUREMENTS.md), and "estimate" uses assumed masses
or conditions.

**Blockers**

| # | Problem | Evidence | Round |
| --- | --- | --- | --- |
| 1 | The pan servo carries the whole display. Nothing holds the servo, and its shaft is modelled 12.5 mm out of place. | No bearing or horn joint at `cad/model.py:401-407`. Estimate: 0.7–0.9 kg with its centre 84–90 mm off the pan axis, so 0.6–0.8 N·m on a Ø19.2 horn. `_sts3215_box` (`:255`) centres the body on the shaft. Vendor: the shaft is 10.11 from the end of a 45.22 body. | 1 |
| 2 | The tilt cradle cannot be assembled or moved. | Measured overlap at tilt 0: mast and tilt servo 20.6 cm³, mast and VESA arm 3.4 cm³, mast and housing back 1.3 cm³. The VESA arm hits the mast at every tilt tried from −30° to +45°. | 1 |
| 3 | No printed part has fastening features. | No pod floor bolt holes, lid screws, board mounts, LCD posts, rail mounts or camera mounts. | all |
| 4 | Cables have no route between the pod and the display. | The Ø24 lid hole is covered by the dock plate, pan servo and mast, all solid there. `HARDWARE.md` 9.5 calls the post hollow; `cad/model.py:407` is solid. At the display, HDMI, touch and power face a solid side wall. Estimate: the straight-line route from the Pi to the depth camera is already about 370 mm, before plugs, bends and the pan and tilt loops; params allows 400. | 1, 3 |
| 5 | The LCD does not fit its housing. | Vendor: `DISPLAY_BODY_W` (148.9) is the gap between the mounting ears; the glass is about 164 wide. The vendor STEP placed in the model overlaps the housing by 8.1 cm³, because the glass is flush with the bezel's outer face. Measured gaps from the mounting ears to the housing are 0.55 mm across and 0.86 mm vertically, too tight for a printed part. The VESA hole is called both M4 clearance and insert hole, and can only be one. | 3 |
| 6 | The boards in the pod cannot be mounted or plugged in. | Pi power and HDMI are 12 mm from a solid wall. USB sockets are 0.5 mm from the rear wall, so cables leave the pod with no way back in. The (D) adapter board under the Pi is missing from the model. The UPS charge jack and switch have no openings. The UPS covers the rover bolts at (−100, −80) and (−20, −80), and one of its own holes is 5.1 mm from a bolt. | 2 |
| 7 | The lid, shell and dock plate occupy the same space. | Measured: lid and shell overlap 10.8 cm³ (`cad/model.py:181-184`, `:207`), lid and dock plate 3.3 cm³. Inserts and dowels are raised cylinders where holes should be. | 1, 2 |
| 8 | The arm dock does not fit the upper plate. | None of its six holes matches one in `geometry.upper_plate()`. One dowel is 3.0 mm from a grid hole's centre, so the two would merge. The pod floor covers one cable pass; the pod and arm base together cover about 55% of the other. | 5 |
| 9 | Camera mounts are placeholders. | No mounting holes. The modelled depth camera matches neither RealSense model it is based on, and the user's real camera models are unknown. | 4, 5 |
| 10 | The checks miss all of this. | `params.check()` compares boxes and display corners, not solids or cables. Its worst-case tilt torque, 1.72 kg·cm, ignores camera height. Estimate: up to 2.9 at −30°, still well below the STS3215's 30 kg·cm stall. | each round |

**Major**

| # | Problem | Evidence | Round |
| --- | --- | --- | --- |
| 11 | With the arm on a table, the pod is close to tipping. | Estimate, arm stretched out with 250 g: 7 mm margin forward, none sideways. Display alone has at least 53 mm. | 1, 5 |
| 12 | Power and USB are oversubscribed. | Vendor: the UPS battery output is 2 A (`HARDWARE.md` 4.3 says about 3 A); one stalled ST3215 draws 2.7 A. `HARDWARE.md` 5 lists up to 7 USB devices for 4 ports, with no hub in the layout. | 2 |
| 13 | The pod needs vents. | The only sizeable openings are the rear Pi window and the front speaker grille. The Active Cooler brief asks for good ventilation. Rough estimate: air inside about 20 °C above the room at 14 W if sealed; not a measurement. | 2 |
| 14 | The arm base is a placeholder and floats 4 mm above the plate. | Measured: underside at Z=136, plate top at 132. The published SO-101 base is about 110.9 × 87 × 72 against our 100 × 100 × 62, so it is wider than our 104 mm dock plate. | 5 |
| 15 | Docs disagree with `params.py`. | `HARDWARE.md:445` gives display/camera tops of 396/449, params gives 414/463. `cad/README.md` still describes MG90S and Camera Module 3. | 6 |

### Checked, not a problem

- The largest part is 184 × 160 mm, so nothing needs splitting for bed size.
- The modelled display clears the parked arm by at least 12.8 mm (measured in 10°
  pan steps). A moving arm has not been checked.

### Round order

Revised 2026-12-28, after the user said nothing has been cut or printed and asked
for the pod first (see "Interface agreement" below). This replaces the first order.

| Round | Subsystem | Driver | Reviewer |
| --- | --- | --- | --- |
| 1 | Pan/tilt mast, bearing, cable path and lid interface | mech | integration |
| 2 | Pod shell, lid, board mounts, openings, vents, floor bolts and rover cable pass | integration | mech |
| 3 | Display housing and LCD mount | mech | integration |
| 4 | Top camera rail and the two top camera mounts | integration | mech |
| 5 | Rover mounting, arm dock, upper-plate holes and wrist camera mount | mech | integration |
| 6 | Final export, order lists, assembly order, fit-test piece and laser DXF check | integration | mech |

- Pan/tilt goes first because its bearing, bolts and cable hole decide the shape of
  the lid.
- The top cameras follow the display because their rail sits on it. The wrist camera
  waits for the arm.
- The export script starts in round 1 and grows each round, so the pod can be
  fit-tested and printed after round 4, before the arm and plate work.
- Round 1 uses the 75 × 75 VESA pattern as its interface to round 3, and a weight
  allowance for the display and cameras.
- Each round adds a solid collision check for its own parts.
- Do not cut the upper plate until round 5 is done.

### Open items

- User answers to [`POD_MEASUREMENTS.md`](POD_MEASUREMENTS.md): all items except 10.
- Glass size: the vendor STEP gives 164.2 × 99.0; scaling the vendor photo gives
  about 167 wide. Camera perspective could explain it, but the user's display settles it.

## Interface agreement — rounds 1 and 2

- **Date:** 2026-12-28
- **Agreed by:** mech and integration
- **Status:** approved by mech as a paper proposal. Round 1 below built it and changed
  some of it; where they differ, round 1 is right.

Lengths in mm, measured on the pod itself: origin at the pod centre, +X to the front.
All sizes are our own design choices or estimates, except the standard bearing size.

| # | Agreed point | Value | Holds whatever the user answers? |
| --- | --- | --- | --- |
| A | Pan bearing | Two 6808-2RS ball bearings (40 bore × 52 outside × 7), 10 spacer between; housing 62 outside | Yes. Estimated load is about 50 N per bearing, about 300 N if someone pushes the display top with 20 N, against a published static rating of about 4,400 N. |
| B | Pan servo | In a fixed pocket under the bearings, body pointing to the front. It only turns the hub, through a coupler that leaves the horn free to float, so it carries no weight. Tower about 72 tall | The principle holds. Pocket, height and coupler depend on item 1. |
| C | Bolts, tower to lid | 4× M3 on a 60 × 60 square centred on the pan axis; flange 80 × 80 | Yes |
| D | Pan axis position | (−5, 0): 75 from the pod's rear edge, 40 further forward than today | The 75 changes only if the pod is resized (item 9). |
| E | Locating | Two dowels at (0, ±34) from the pan axis, one 6 and one 5 in diameter, so the mast cannot go on backwards | Yes |
| F | Cable path | Up through a 32 (across) × 18 slot in the lid, centred 52 behind the pan axis, then a small outside loop to a clamp on the back of the mast. Lower clamp on the tower's back wall | The route holds. Slot size depends on items 3 and 4. |
| G | Lid screws | 6× M3 from above, 8 in from the outer edges: four corners and the middle of the front and rear edges | The 8 rule holds. Coordinates move if the pod is resized (item 9). |
| H | Space to keep clear under the lid | Bosses and ribs: 10 deep inside a 90 × 90 square on the pan axis. Cable drop: X −66 to −48, Y −16 to 16, clear to the floor | Yes |

We also considered larger 60-bore bearings with the cables inside. On paper the cables
touched the servo at ±90° pan, and the design depended on plug sizes nobody has
measured. A quick-release display (item 2) would need a connector design we have not
started.

Points to prove in round 1 CAD and on a printed test:

- **Cable loop.** The straight distance from slot to mast clamp grows from 77 at pan 0
  to 89 at ±90° and 93 at ±110°. The cable has to go around the bearing housing, so
  allow about 20 to 45 spare plus bend room. Worst case for the display: at tilt −30°
  and pan ±110°, a slack cable rising straight up from the slot to 70 above the lid has
  16.5 to the modelled housing with the tilt offset at 45, or 21.5 at 55. If it rises to
  110 it touches the housing at 45 and has 7 at 55. So the lower clamp must lead the
  cables back to the mast. Led back that way, a bundle 16 thick clears the display by at
  least 54 over the positions checked. The loop across the tilt joint has not been
  checked.
- **Bearing play.** Two bearings 17 apart (centre to centre) should stop the mast
  rocking. The bearing seats go in the fit-test piece, because their fit depends on
  the print service (item 13).
- **Tilt offset.** The tilt axis moves from 68 to between 45 and 55 ahead of the pan
  axis, to win back tipping margin. The modelled housing clears the tower by 17 at
  offset 45 and tilt −30°, but the new tilt cradle is not included.
- **Tipping, display only.** Moving the pan axis forward lowers the forward margin.
  Estimates:

| Pan axis | Tilt offset | Forward margin | Sideways margin at 90° pan |
| --- | --- | --- | --- |
| Today's place | 68 | 72 | 56 |
| New place | 68 | 49 | 56 |
| New place | 55 | 55 | 61 |
| New place | 45 | 59 | 66 |

An arm on the pod (item 2) would use the same four bolts through its own adapter, and
needs a wider foot.

**Unanswered items that stop round 1 edits:** only 1.

- Item 1 (servos) stops the servo pocket, coupler and tilt cradle.
- Item 2 (dock) does not stop round 1. Answered since: the display is held by four
  screws, and the arm can also mount on the pod for table use.
- Items 3, 4 and 5 can start as `VERIFY` allowances, but round 1 parts are not ready to
  print until they and item 13 are answered.

## Round 1 — Pan/tilt mast, bearing, cable path and lid interface

- **Date:** 2026-12-28
- **Driver:** mech
- **Reviewer:** integration
- **Status:** CAD approved by integration. This approves the shapes; no part is released
  for ordering.

### Decision

Seven pan/tilt parts and a cable clamp bar replace the placeholder dock plate, post and
bracket. Heights are above the lid.

| Part | What it does |
| --- | --- |
| `pan_tower` | Screws to the lid. Holds two 6808-2RS bearings, the pan stops (±112°) and the lower cable clamp. |
| `pan_tray` | Holds the pan servo inside the tower, on four lugs screwed from below. |
| `pan_hub`, `pan_spacer`, `pan_coupler` | Turn in the bearings and join the servo to the mast. |
| `display_mast` | Post, cradle for the tilt servo (tilt axis 45 ahead, 170 up) and upper cable clamp. |
| `vesa_bracket` | Yoke on both horns of the tilt servo; carries the display on 4× M4. |
| `cable_bar` (2) | Lies between ribbon and strap, so the strap cannot crease the ribbon. |

The lid has four M3 insert bosses, two steel pins and the 18 × 32 cable slot. Dimensions
are in `cad/params.py`, solids in `cad/pod_parts.py`. `cad/check_pod.py` tests them and
`cad/export_parts.py` writes one STL and one STEP per part.

### Reasons

- **Bearings carry the display, the servo only turns it.** Estimate: 1.0 kg turning,
  centred 69 ahead of the pan axis, so 0.68 N·m, or about 40 N per bearing.
- **Rigid coupler, not flexing arms.** The arms came out near 30 MPa at servo stall, too
  much for PETG. The servo is lined up at assembly instead: fit the four horn screws
  first, measure the gap above each tray lug, fill it with shims in 0.1 steps, then
  tighten.
- **Upper cable clamp close to the pan axis.** Further out, the loop bent far too sharply.
  Now panning mostly twists the cables.
- **Two cable lanes.** The user prefers a flat FPV-style HDMI ribbon. It runs under the
  clamp bars, over the cradle and through a notch in the top of the yoke plate, so the
  tilt joint bends it only the easy way. The round cables go around the +Y side. The check
  still uses a 16 round bundle, so a round HDMI cable remains the fallback.
- **The arm parks with its base turned 40°.** Folded straight back on the deck it runs
  through the tower (7.4 cm³ overlap). At 40° it clears the tower by 30.9 and the moving
  display by 14.2. The arm software needs a limit so it never folds straight back.

### Changes from the interface agreement

| # | Was | Now |
| --- | --- | --- |
| A | Tower about 72 tall | 75.5; stop posts reach 82 |
| B | Coupler lets the horn float | Rigid coupler, servo lined up with shims |
| C | Flange thickness not set | 6 thick, still 80 × 80 |
| E | Pin height not set | Pins stand 4.5 above the lid |
| F | Upper clamp on the back of the mast, 40 behind the axis | On a sloping face close to the axis |
| H | Cable drop clear to the floor | Same, and nothing directly under the slot: the cables must hang straight there |

### Checks

- `cad/model.py` builds 91 parts. `params.check()` has no `FAIL`. All 22 parameter tests
  pass. The export has no mesh errors.
- `cad/check_pod.py`: 0 failures and 3 open points, all about the ribbon.
- Known overlaps left: lid and shell, 10.75 cm³ (round 2); housing and LCD, 9.99 cm³
  (round 3).
- Sweep: pan ±110° in 10° steps, tilt −30° to +45° in 5° steps.

| Smallest gap | mm |
| --- | --- |
| Display and yoke to pod and tower | 15.1 |
| Display and yoke to parked arm | 14.2 |
| Display to mast and cradle | 8.1 |
| Yoke to mast | 7.1 |
| Round cables to display | 6.0 |

- Tilt torque, worst case: 3.54 of 30 kg·cm, with a 397 g display and 135 g of cameras.
- Tipping, display only (estimate): 53 margin forward, 60 sideways at 90° pan. A push of
  about 3 to 4 N at the top of the display tips the pod on a table.

### Cable mock-up, needed before the clamps are final

`check_pod.py` settles each cable loop on its own. These shapes are estimates.

| Lane | Loop | Free length | Smallest radius | Our own target |
| --- | --- | --- | --- | --- |
| Round | Slot to tower clamp | – | 23 | 20 |
| Round | Pan | 135 | 22 | 20 |
| Round | Tilt | 120 | 22 | 20 |
| Ribbon | Pan | 150 | 10.0 | 15, never under 5 |
| Ribbon | Tilt | 130 | 15.9 | 15, never under 5 |

The two lanes also want the same space: they overlap by 8.1 in the pan loop and 8.0 in
the tilt loop. Changing the free lengths did not fix it. The model uses one solid rod
where there are really several loose cables, so this does not prove the ribbon will be
pinched, but it could be.

1. Make draft prints of the tower, hub, mast, both bars and yoke. Use a screen or a dummy
   of the right size.
2. Fit every cable, not only the ribbon, under loose straps. Start with 140 free length
   for the ribbon and 145 for the round cables, then adjust.
3. Move by hand through the full pan (±110°) and tilt (−30° to +45°). Look for pinching,
   creases, and rubbing at the hub lug and cradle roof.
4. Run about 200 full pan and tilt cycles with the picture on. The 200 is our own number,
   not a rating.
5. **Pass:** no picture dropouts, no crease in the ribbon, no cable pulled tight.
   **Fail:** put a round HDMI cable in the 16 bundle and repeat the test.

### Arm on the pod, for table use

- The lid's four screws and two pins also take the arm. Estimated pull per lid screw is
  about 24 N at shoulder stall.
- **Not ready for table use.** Stretched out with 250 g, the arm needs support out to about
  97 from the pan axis. The pod reaches 85 in front, 92 at the sides and 75 behind.
- A foot can work. Reaching 125 gives 1.5 times the needed resistance and 145 gives 2
  times. It would bolt to the four rover bolt points in the pod floor. With 500 g the
  foot must reach about 126 just to balance.
- Round 2 (integration) makes the floor bolt points and lid ribs strong enough. Round 5
  (mech) designs the foot and the arm adapter. Arm weights are estimates, because the arm
  is not confirmed.

### Open items

**Not ready to print:** all eight parts. The numbers are items in
[`POD_MEASUREMENTS.md`](POD_MEASUREMENTS.md).

| Waits for | Parts |
| --- | --- |
| Item 1, compare with the real servo | tower, tray, coupler, mast, yoke |
| Item 4, cables and the mock-up | tower, mast, bar, yoke |
| Items 3 and 5, camera and display weights | mast, yoke |
| Item 13, fit test: bearings, pins, inserts, screws | all eight |

**Still `VERIFY`**

- Servo sizes, including the round rear horn, screw types, centre-screw heads and the
  plug. The tilt servo's plug has only 0.4 beside the idler arm.
- Both cable clamp heights, all free lengths and bend targets, and the ribbon and bundle
  sizes.
- Bearing, pin and insert fits.
- Display weight (397 g or about 230 g) and camera weights.

**For later rounds**

- **Before first power-up:** set the servos' own angle limits. Nothing stops the tilt joint
  before it hits the mast at about −46° and +96°.
- **Round 2:** lid ribs, lid screws and the shell fit; keep the space under the cable slot
  clear.
- **Round 3:** the ribbon enters at the top centre of the housing, but the LCD's HDMI socket
  seems to be at one side edge. It needs an end piece facing up, or one 45° turn around a
  rounded former, and probably a deeper housing.
- **Round 4:** main camera not settled (settled since, see round 2). The user picked Camera Module 3, but its ribbon
  should not run through pan and tilt: the route needs about 502 to 557, the longest found
  is 500, and we found no flex rating.
- **Round 5:** recheck the 40° park pose with the real arm. The arm adapter must be thicker
  than today's 4, or have through holes for the pins.
- **Round 6 fit test:** include a bearing seat, and check the ledge above the lower bearing,
  which may sag when printed.
- The yoke's idler groove leaves slivers about 0.2 thick beside two screw holes. Trim them
  after printing.

## Round 2 — Shell, lid, board mounts, openings and power

- **Date:** 2026-12-28
- **Driver:** integration
- **Reviewer:** mech
- **Status:** approved by mech. This approves the shapes only. No part is released for
  ordering.

### Decision

- **Size:** the pod stays 160 × 184 × 56. Walls and floor are 3, the lid is 4.
- **Layout:** the Pi stack stands at the right, turned so its USB sockets face the rear.
  The UPS stands at the left. The servo adapter is between them.
- **Posts:** five, at (±72, ±84) and (72, 0) from the pod's centre. Each takes one M3 lid
  screw from above and holds one M4 nut near the bottom.
- **Bolting down:** the rover uses the four corner posts, from below. The table foot (round
  5) uses all five.
- **Lid:** rests on the walls, with a lip 0.3 inside them and ribs 8 deep.
- **Jack and switch:** in a small separate plate, `pod_power_panel`, on the left wall.
- **Main camera (user):** Waveshare OV5640 (B), USB, turning with the display. Camera Module
  3 is dropped, because its 500 ribbon is too short to be safe.

### Reasons

- A captive nut survives the foot coming on and off. An insert could be pulled out.
- The rear middle post in the first plan stood in the cable slot, so it was dropped.
- The front middle post has no room for a tool on the rover: the rover's UPS is 4 below.
- Hex-head M4 bolts, because a normal hex key does not fit in the 19 free at the rear corners.
- The adapter's plug edges first faced the UPS and the speaker, 2 to 4 away. In the middle
  lane it has 30 free in front and 14 behind.
- The jack and switch sizes are unknown. A separate plate keeps them from holding up the
  shell's shape.

### Changes from earlier rounds

| Was | Now |
| --- | --- |
| Six lid screws | Five |
| Rover bolts in four existing M3 grid holes | Four new M4 holes, added to the upper plate in round 5 |
| Foot on the four rover bolt points | Foot on the five posts |
| Pod UPS feeds all eight servos | It feeds the two display servos. The arm has its own 12 V supply |

### Checks

- `check_pod.py`: 0 failures, and the same 3 ribbon open points as round 1. It now also
  checks the room inside the pod. All 24 parameter tests pass, `params.check()` has no
  `FAIL`, and the export has no mesh errors.
- The lid and shell no longer overlap. Known overlap left: housing and LCD, 9.99 cm³ (round 3).

| Check | Result |
| --- | --- |
| Lid and ribs to the tallest board | 4.1 |
| Round cables turning up into the slot | radius 21, target 20 |
| Tipping the lid back | pulls 28 of cable, 40 stored |
| Lid turn, arm holding 250 g (estimate) | 0.14° forward, 0.13° sideways; our own limit 0.25° |
| 60 N pull on one post (estimate) | about 5 MPa |

- The two estimates are mech's, with PETG stiffness assumed at 2000 MPa. The ribs were joined
  to the lip after the lid run, which had made no difference in the forward case.
- **Post requirement:** 60 N pull per post, and 60 N sideways for the whole lid. All of that
  sideways load on one post would give 20 to 30 MPa beside the nut, which is not acceptable.

### Power

The figures are estimates until tested. Details are in `HARDWARE.md` 4.2.

- **5 V is tight:** about 4.5 to 4.9 A of the UPS's 5 A, and the Pi's lead may exceed its
  plug's 3 A.
- **Display lead:** from the UPS's separate 5 V pins, with a 2 A fuse at the UPS end and
  fine-stranded wire of 24 AWG or thicker. The earlier idea of cutting a thin USB cable is
  dropped as unsafe. The pins' rating is not published.
- **Servos:** the battery output is 2 A and one stalled servo draws 2.7 A, so both display
  servos need a torque limit in firmware.

### Assembly notes

1. Press in the inserts, then push in the five M4 nuts, each with a drop of glue. The boards
   cover some of them later.
2. Fit the boards, then the plugs, then the lid.
3. Tighten the M4 bolts until snug only, about 0.5 N·m.
4. To open the pod: servos off, arm moved clear, display and lid held the whole time. On a
   table the pod falls over backwards if you let go.

### Tilt stop, for round 3

Agreed: a physical stop is needed. The servo's own limits do nothing before they are set, or
when someone tilts the display by hand with the power off. Solid blocks about 20 or more from
the tilt axis, sized for servo stall (2.94 N·m, about 150 N at 20), meeting at about −32 to
−35° and +47 to +50°. Check both cable lanes out to the stops. Set the servo limits before the
first power-up anyway.

### Open items

**Not ready to print:** the three parts of this round, and the eight from round 1.

| Waits for | Parts |
| --- | --- |
| Items 6 and 7, Pi stack and UPS heights | shell, lid |
| Item 7, jack and switch sizes | jack plate |
| Item 8, speaker, amp and microphone | shell |
| Item 4, cables and the mock-up | shell, lid |
| Item 13, fit test and PETG strength across the layers | all three |
| Round 5, foot and upper plate | shell |

**For later rounds**

- **Bench test before relying on the UPS:** the 5 V load, the Pi's plug temperature, and
  whether the display's touch cable feeds 5 V back.
- **USB:** four devices on a table fill the Pi's ports. The full robot has six and needs a
  powered hub. The pod has no space reserved for one.
- **HDMI ribbon former:** its space and screw hole are reserved. The part is drawn once the
  ribbon is here.
- **Round 3 (mech):** the tilt stop, the HDMI ribbon's corner to the LCD socket, and the
  housing and LCD overlap.
- **Round 4 (integration):** redraw the camera mount for the 62 wide OV5640 board. Its depth,
  holes, lens position, plug and cable are `VERIFY`.
- **Round 5 (mech):** four M4 holes and a cable opening in the upper plate, the foot on five
  posts, the arm adapter, the arm's 12 V supply on the rover, and the 40° park pose.
- **Round 6:** `cad/README.md` still mentions Camera Module 3.

## Round 2 update — Real parts

- **Date:** 2026-12-28
- **Driver:** integration
- **Reviewer:** mech
- **Status:** approved by mech. This approves the shapes only. No part is released for
  ordering, and `pod_wifi_holder` will be replaced (see "Still open").

The user sent the list of parts they own, with some sizes. Where this entry differs from
round 2 above, this entry counts.

### Decision

| Part | Was | Now |
| --- | --- | --- |
| Pi stack | M.2 board under the Pi | M.2 board on top, as the user built it. The supplied 40 ribbon fits only that way |
| Fixing the Pi | spacers and inserts | four M2.5 standoffs, 6 body + 6 thread, up through the Pi into the brass spacers; four M2.5 × 6 flat-head screws from below |
| HDMI at the Pi | second socket | first socket, next to USB-C |
| UPS | 26 high, bare cells | 24 high, on inserts, with 25 long standoffs carrying a printed cover |
| Speaker | foam tape | four M3 screws through its ears, with a foam ring |
| Microphone | foam tape | round pocket for 18 across, foam ring, screwed cap |
| Amp | 20 × 15 | 20 × 18, in heat-shrink on foam tape (user) |
| Stereo | not planned | checked at the user's request: no, one speaker stays |
| Wi-Fi adapter | not planned | required (user's test). In a holder outside the rear wall |
| Servo adapter | USB | the Pi's UART. This frees a USB port |
| Display power | UPS 5 V pins | its own small 5 V converter in the pod |
| USB hub | open | on the rover only, fed by the rover UPS |

New printed parts: `pod_ups_cover`, `pod_mic_cap`, `pod_wifi_holder`. The pod's size and the
lid's dock are unchanged.

### Reasons

- **Standoffs under the Pi:** the user swaps the four lower screws one at a time, so the
  stack never comes apart. Long screws straight through the floor would need all four out
  at once, with nothing holding the Pi to the spacers.
- **UPS cover:** without the acrylic panels the cells and contacts are bare, and cables run
  above them.
- **Wi-Fi outside at the rear:** away from the plates, the display and the Pi's USB 3 sockets,
  which make noise at 2.4 GHz. The holder is a separate part because the published sizes
  disagree (136 or 79 long).
- **UART:** the adapter's schematic shows 3.3 V logic, and its pins are not used by the
  microphone, amp or gauge. A 1 kΩ resistor protects the Pi when it is off.
- **Display converter:** with Wi-Fi, the UPS's 5 V output would need 5.0–5.4 A of its 5 A. A
  second UPS does not fit in the pod and would not relieve the Pi's one lead.
- **One speaker:** a search of all four walls and the lid found no free place for a second
  one. Two at the front would need a longer pod, a new place for the microphone, and
  0.3–0.4 A more. Details and the wiring for a later pair are in `HARDWARE.md` 6.

### Checks

- `check_pod.py`: 0 failures and the same 3 ribbon open points. All 24 tests pass,
  `params.check()` has no `FAIL`, and the exports have no mesh errors.
- Smallest gap under the lid 2.3 (microphone cap). The Wi-Fi adapter is 91 from the moving
  display and does not block the lid when it tips back.
- The stack ends 35 high and the ribs start at 44, so longer brass spacers still fit.

### Still open

- **Wi-Fi mast, round 4 (integration):** `pod_wifi_holder` is superseded by a tall, separate
  mast, by the user's decision, for a better signal. Do not print the holder. The mast's
  position waits for the adapter's measured size (item 14) and for the display's sweep after
  round 3.
- **5 V lead:** the Pi's lead may carry 4.1–4.5 A through a plug rated 3 A. This needs the
  bench test in `HARDWARE.md` 4.2 before the pod is relied on.
- **UART at 1 Mbit/s** is not tested. The fallback is the adapter's USB socket plus a hub.
- **Cooler:** the user's is not the one modelled, and the shop gives no size. It fits under
  the M.2 board, so it fits here.
- **Estimated from photos or similar parts:** speaker hole spacing, brass spacer
  length. They are in the "measure now" list of `POD_MEASUREMENTS.md`.

### Rover parts that do not match the design

For the later rover work. Nothing on the rover was changed.

| Part | Design | Owned part (shop data) |
| --- | --- | --- |
| Wheel coupling | 12 hex, 18 long | 6.7 hex, 19 long. The wheel's bore is 6.7 hex, so the design is wrong |
| Motor length | 95, shaft 17 | not given. The shop's photo suggests about 60 plus an 18 shaft. The track width follows from this |
| ESP32 board | N4 | sold as N4, N16 or N16R8; version unknown. On N16R8, GPIO 33–37 are not free |
| Motor drivers | 5 | number owned not stated |
| UPS Module 3S | 2 | 1 |
| XL4015 converter | not used | spare. Adjustable, so not used for the display |
| MG90S servos | not used | too weak for the display. They do not replace the STS3215 |

Matching: motor speed, gear ratio and 6 mm shaft, bracket foot holes, wheel size, cells.

## Round 3 — Display housing, cable bay and tilt stops

- **Date:** 2026-12-28
- **Driver:** mech
- **Reviewer:** integration
- **Status:** approved by integration. This approves the shapes only. No part is released for
  printing.

### Decision

| Part | What it does |
| --- | --- |
| `display_housing` | Bezel and walls, 177 × 132 × 22 with the back. The display goes in from behind and hangs on its four ears. Four M3 inserts in the top edge, at 22 and 60 either side of the middle, take the camera rail (round 4). |
| `display_housing_back` | Six M3 screws to the housing, four M4 inserts for the yoke, vents, and the slot and clamp seat for the HDMI ribbon. |
| `display_ribbon_clamp` | Holds the ribbon inside the back. |
| `display_cable_cover` | Covers the HDMI and USB plugs on the left side. Two M3 screws from behind. |
| `display_mast` (changed) | Has the tilt stops: two columns on the cradle roof and a nose on the post. The servo's seat is 0.25 wider. |
| `fit_test_block`, `fit_test_ring` | Not part of the robot. They hold the pod's bearing seat, insert, screw, nut and pin sizes. Print them first. |

- **Tilt stops:** −33.5° and +48.5°. Working range is still −30° to +45°.
- **Print settings:** layer height, wall lines, solid layers and infill for each part are in
  `POD_PRINT_SETTINGS`, and `cad/export_parts.py` prints them for the order. They are our
  choice, for a 0.4 nozzle; the service has not confirmed them.
- **Servo sizes** now follow Feetech's specification for the 12 V 30 kg version. Loads are
  compared with its rated torque, 10 kg·cm, not only with stall.

### Reasons

- **Ribbon inside the housing,** where it is protected. It folds at 45° behind the middle of
  the display, runs to the left side, folds down in the cable bay, then folds back into the
  HDMI end piece. A round HDMI cable, up to 6.5 thick, can leave through the bay instead.
- **Straight HDMI end piece only,** "A1" in the user's listing. The first version of this
  round was meant for angled ones. The reviewer checked real shapes: on the angled ones that
  send the ribbon to the front or rear (A2, A3) the board lies across the plug and hits the
  housing or its back. The ones that send it up or down (A5, A6) hit too, and turn the ribbon
  on edge. The bay is 10.5 wider for the straight one.
- **Separate cable cover.** Plugs can be reached with the display in place, and the housing
  prints without supports. It makes the left side 28 wider; the right side stays at 88.5.
- **M4 inserts pressed in from inside,** against a shoulder, so the display's weight cannot
  pull them out.
- **Two columns for the upper stop.** One column gave an estimated 14 to 24 MPa across the
  layers at servo stall. Two give 14 to 15 MPa at one inside corner. The service publishes no
  strength across the layers, so the servo limits must still keep the yoke off the stops.
- **Glass gap 1.2 all round.** The design uses the vendor's 164.2 × 99.0. The user measured
  165 × 100 by hand, and the vendor's photo shows the glass up to 0.75 off centre. All of
  that still fits, with the ear screws giving 0.35 of adjustment.
- **Display weight:** 230 g, weighed twice by the user. Loads use the shop's 397 g, so there
  is a reserve.
- **Sockets marked** "HDMI", "USB" and "5V" on the back. The VGA socket looks like a small
  HDMI socket; the housing covers it. The five buttons stay reachable, for the menu; the
  display does not need its Power button.
- **Servo seat:** the case is 31.8 to its flat face, not 31.55, which is only a recess round
  the screw holes.

### Checks

- `check_pod.py`: 0 failures and the same 3 ribbon open points. It now moves the display and both
  cable lanes to the tilt stops, not only through the working range.
- All 24 tests pass, `params.check()` has no `FAIL`, and the exports have no mesh errors.
- The overlap between housing and LCD is gone. No known overlaps are left.
- Tilting weight from the CAD: 303 g printed (as solid) and 875 g in all, with 40 allowed for
  plugs and screws. Tilt load, worst case: 3.81 kg·cm, 38 % of the rated torque.
- Pan bearings (estimate): 1.09 kg turning, 68 ahead of the pan axis, about 43 N each.

| Smallest gap | mm |
| --- | --- |
| Display and yoke to pod and tower | 13.0 |
| Display and yoke to parked arm | 14.7 |
| Display to mast and cradle, at the lower stop | 4.2 |
| Yoke to mast, in the working range | 2.1 |
| Round cables to display | 5.6 |
| Back and ribbon clamp to the display's parts | 1.3 |

**Reach of the moving display at the rear corners,** for the Wi-Fi mast in round 4: radius
from the pan axis, by height above the lid, up to the pan and tilt stops. The cameras are
still stand-ins, so repeat this after the rail is drawn.

| Height | Right rear | Left rear |
| --- | --- | --- |
| 80 to 100 | 122 | 122 |
| 100 to 120 | 140 | 140 |
| 120 to 140 | 149 | 149 |
| 140 to 160 | 153 | 153 |
| 160 to 180 | 153 | 155 |
| 180 to 200 | 150 | 164 |
| 200 to 220 | 163 | 165 |
| 220 to 240 | 174 | 170 |
| 240 to 260 | 172 | 163 |
| 260 to 280 | 158 | 148 |
| 280 to 300 | 136 | 121 |

The mast position agreed on paper (adapter at world X −155, Y −140, 54 to 190 above the lid)
stays 19 clear of the display, also at the stops. We want at least 15. The cable cover is on
the other side and never comes near it.

### HDMI ribbon length

By the model, along the middle line. The planned ribbon is 800 long. The 500 in rounds 1 and 2
was the camera ribbon, which is no longer used.

| Section | Length |
| --- | --- |
| In the pod: Pi, first fold, to the lid slot | 121 |
| Up through the slot to the tower clamp | 59 |
| Pan loop, tower clamp to mast clamp | 150 |
| Under the mast clamp | 12 |
| Tilt loop, mast clamp to the yoke | 130 |
| Yoke, slot and clamp, to the first fold in the display | 33 |
| Inside the housing to the cable bay | 108 |
| Down and back into the end piece | 22 |
| **Route** | **636** |
| Slack for opening the lid (28 is used) | 40 |
| Other spare | 124 |
| **Ribbon** | **800** |

The slack and the spare, 164 together, lie in the pod as a flat S under the lid, on the
ribbon's straight run from the Pi to the slot. That space is 81 long and 12 high, and nothing
else is in it. It holds about 174 with bends of 5, so it is nearly full. If the shop has a
length between 700 and 750, that is easier to stow. When the lid opens, the S unfolds.

### Assembly order

1. Press in the inserts. Housing: four M2.5 (4 long at most, with the bezel on a flat metal
   plate), six M3 for the back, four in the top edge, two in the lugs. Back: four M4, from
   inside.
2. Lay the bezel face down and put the display in. Add or remove washers under the ears until
   the glass is level with the bezel. Start four M2.5 × 5 screws, centre the glass in its
   opening, then tighten.
3. Use a separate ribbon with its end pieces off. Pass one end in through the slot in the
   back, fit the clamp with two M2 screws, make the first fold and lay the ribbon to the left
   side.
4. Close the back with six M3 × 10 flat-head screws. The ribbon comes out through the side,
   which is open to the rear. Make the two folds beside the housing, fit the straight end
   piece and plug it in. Do steps 1 to 4 on the bench: the mast blocks the lower middle
   screw later.
5. On the mast: tilt servo into the cradle, yoke over both horns, four M3 screws in each horn.
   **Then fit the centre screw of the driven horn. It must not be left out.** The rear horn's
   own centre screw is not used.
6. Bolt the display to the yoke with four M4 × 10. Lay the ribbon in the yoke's top notch and
   under the two clamp bars. Pass its other end down through the lid slot, lay the spare in a
   flat S in the pod, then fit the Pi's end piece.
7. Plug in the USB cables, tie them to the back, then fit the cable cover.

### Still open

- **Not ready to print:** the four display parts wait for item 12 (caliper check, plugs),
  item 4 (ribbon and cables) and item 13 (fits). The housing also waits for the camera rail.
  The two fit-test pieces wait for nothing.
- **HDMI end piece (`VERIFY`):** the straight one, A1 in the listing. The listing gives no
  size, so we use 27.5 × 17.3 × 5 from Adafruit 3548. The last fold has 0.7 to the cable
  cover, so measure the real part first.
- **Heat (reviewer's estimate):** the display's 4.25 W warms the housing about 9 K above the
  room, or 20 K if only the front gives off heat. Check on the bench.
- **Glass:** check with calipers before ordering (item 12): size, and glass edge to hole
  centre on all four sides.
- **Mock-up:** the ribbon now has one more bend, radius 6, and three 45° folds in the display.
  None of them moves, but the folds are creases, tighter than our limit of 5 for bends. The
  mock-up must prove that the picture survives them. The three open points about the moving
  loops are unchanged.
- **Set the servo limits** to −30° and +45° before the first power-up.

## Round 4 — Camera rail, Wi-Fi mast, ribbon tray and Pi power study

- **Date:** 2026-12-29
- **Driver:** integration
- **Reviewer:** mech
- **Status:** approved by mech. This approves the shapes only. No part is released for
  ordering.

### Decision

| Part | What it does |
| --- | --- |
| `display_top_rail` | On the housing's four M3 inserts. Four M3 inserts on top take the adapter of any camera. |
| `display_camera_adapter` | Holds the Orbbec Gemini 2. The only part made for this camera. |
| `wifi_mast_bracket` | Stays on the pod's right rear corner, four M3 screws into the corner post. |
| `wifi_mast_post` | Holds the CF-922AC upright, two straps. Comes off with two screws, lid closed. |
| `wifi_table_foot` | Holds the same post beside the pod while the arm is on it. Not part of the rover. |
| `pod_ribbon_tray` | Carries the HDMI ribbon and its spare over the servo adapter. |
| `pod_power_panel` (changed) | Jack hole 8.2, switch hole 12.2, plate 2 thick behind the jack. |
| `pod_base_shell`, `pod_mic_cap`, `pod_ups_cover` (changed) | Speaker holes 64.5 × 25.0, microphone step, rib for the lever connectors, opening over the UPS's 8-pin header. The ribbon former and the old Wi-Fi pad are gone. |
| `fit_test_block` (changed) | One more M3 insert, sideways, for a pull test. |

- **Camera:** one camera for depth and colour, the Orbbec Gemini 2. The user's choice at about
  234 US dollars, if we find a seller at that price. Not ordered. It uses a 1 m USB 3 cable through
  both joints and a blue Pi port.
- **HDMI:** the ribbon plugs into `HDMI-A-2`. The servo adapter gets its power at its screw
  terminal; its round jack and USB-C are not used in the pod.
- **Pi header:** ordinary jumper plugs (user's test). A soldered strip is the fallback.
- **Pi power:** paper study in `HARDWARE.md` §4.2. Not proven, not to be built yet.

### Reasons

- **HDMI-A-2:** the straight end piece is 17.3 wide and `HDMI-A-1` is only 14.6 from USB-C. We
  found no USB-C plug of 10.9 or less with a published size. The end piece at `HDMI-A-2` takes the
  space of the adapter's round plug, so the adapter uses its terminal, which Waveshare documents.
- **Mast at the corner:** the display swings to 153 from the pan axis there, and the adapter must
  stay upright, away from metal and USB 3, and inside the wheels at the side.
- **Four corner screws at z 19 and 33 (side) and 26 and 40 (rear),** not 17/33 and 25/40 as first
  agreed. At 17 the insert's hole would come within 0.25 of the M4 bolt's hole in the same post.
- **Post screws 42 apart,** which lowers the pull on them from 182 to about 109 N at a 20 N push.
- **Mast off for table use.** The user needs this Wi-Fi adapter in every mode, and the arm needs
  the space. We chose one post for both places, so the adapter stays strapped in and there is no
  second holder. A clip on the pod would still be within the arm's reach.
- **Table foot clamped to the table** (reviewer). Post, adapter and foot weigh about 190 g, so no
  sensible size of foot stands on its own.
- **Steel nuts for the post's two screws,** because this joint is opened often and brass inserts
  wear. The two inserts in the bracket are gone.
- **Two extension leads:** 0.5 m from the Pi to the mast, which stays in the pod, and 1 m more
  for the table. 1.5 m together is well inside USB 2.0's 5 m.
- **One camera instead of two.** This round first had a rail for the OV5640 (B), with space above
  it for a depth camera. The user wants one mid-priced camera if its colour is good enough. By
  their makers' figures, two such models give 1080p at 30 fps. It also saves a cable and a part.
- **Adapter separate from the rail,** so another camera needs only a small new part.
- **Held by the rear threads,** as the datasheet gives their spacing. The tripod thread underneath
  has no published dimensions. Narrow posts leave the cooling fins open.
- **Camera front level with the glass,** so the display is never in its view.

### Checks

- `check_pod.py`, full: 0 failures (115 checks passed) and the same 3 ribbon open points. New
  checks: camera fit, cable, view, blind floor and plastic between holes; mast gaps, steel nuts,
  post in the table foot. It now takes about 45 minutes.
- All 24 tests pass, and the exports have no mesh errors.
- Tilting weight: 261 g printed (as solid), 818 g in all with a 100 g camera and 60 g for plugs,
  screws and moving cable ends. Tilt load, worst case: 3.37 kg·cm, 34 % of the servo's rated
  torque.
- The lid still lifts 12 and tips back past the mast.

| Smallest gap | mm |
| --- | --- |
| Moving display to the mast's post | 20.1 |
| Moving display to the plate | 25.2 |
| Moving display to the adapter | 19.0 |
| Mast to the rover | 10 |
| Mast to the parked arm | 84 |
| Ribbon tray to the lid's ribs | 1.5 |
| Camera's cable to the display's back | 0.8 |
| Plastic between two holes, camera rail | 4.8 |
| Plastic between two holes, camera adapter | 2.6 |

| Mast load (estimates, PETG at 1500 MPa) | |
| --- | --- |
| Push at the adapter's top that tips the pod on a table | 6.2 to 8.7 N with the display, 5.0 N without |
| At a 20 N push: post, at its strap slots and sloped top | at most 7.6 MPa |
| At a 20 N push: at the screw's counterbore, pessimistic | 11.6 MPa |
| At a 20 N push: plate behind the adapter | about 23 MPa, bends about 6 |
| At a 20 N push: pull on a corner insert (mech) | about 140 N |

**Reach of the moving display at the rear corners,** repeated with the camera: radius from the
pan axis, by height above the lid. It replaces the table in round 3. The mast gaps above
also count the space kept for another camera.

| Height | Right rear | Left rear |
| --- | --- | --- |
| 80 to 100 | 122 | 122 |
| 100 to 120 | 140 | 140 |
| 120 to 140 | 149 | 149 |
| 140 to 160 | 153 | 153 |
| 160 to 180 | 153 | 155 |
| 180 to 200 | 149 | 164 |
| 200 to 220 | 149 | 165 |
| 220 to 240 | 148 | 157 |
| 240 to 260 | 141 | 144 |
| 260 to 280 | 123 | 124 |
| 280 to 300 | 86 | 86 |

**Floor the camera cannot see** ahead of the plates, over the rover's whole width, facing forward:

| Display tilt | Arm away | Arm parked |
| --- | --- | --- |
| level | 600 | 600 |
| 15° down | 320 | 320 |
| 30° down | 160 | 200 |

### HDMI ribbon length

| Section | Length |
| --- | --- |
| In the pod: Pi, tray, to the lid slot | 133 |
| Slot to the end piece at the display (unchanged from round 3) | 515 |
| **Route** | **648** |
| Slack for opening the lid (28 is used) | 40 |
| Other spare | 112 |
| **Ribbon** | **800** |

The slack and spare, 152 together, lie in the tray as a flat S. It holds 182 with bends of 5.

### Assembly order

1. Glue the steel nuts into the bracket and the foot, each with a small drop. Keep glue off the
   thread.
2. Fit the UPS, its leads and `pod_ups_cover`. Then lay the UPS leads flat and fit
   `pod_ribbon_tray` over them. To reach the UPS cover later, take the tray off first.
3. Wire the servo adapter's terminal before the tray goes in.
4. Lay the ribbon's spare in the tray and plug its end piece into `HDMI-A-2`.
5. Screw the mast bracket to the pod, pass the 0.5 m extension through the rear notch, close the
   lid, then fit the post. Undo the lower cable strap if it covers the upper post screw.
6. Screw the camera rail to the housing with four M3 × 10, and the adapter to the rail with four
   M3 × 8 flat-head. Then put the camera on and fit two M3 × 8 from behind. Plug in the cable and tie
   it to the display's back.

### Still open

- **Wi-Fi adapter not measured (item 14).** The mast parts wait for it. Its weight, 50 g, is a
  guess.
- **Table foot:** bare, about 0.4 N at the adapter's top tips it; with 500 g on the plate, about 1.0 N
  (estimates). So clamp it at the front middle of its plate, or tape it down. Clamped, 20 N at the top
  gives 16 MPa and about 5 of bending (reviewer's estimate). It got 45° corners at the seat.
- **Pi power:** the fuse is undecided. The bench test must settle it before anything is built.
- **Range:** test the Wi-Fi with 1.5 m of extension before relying on it.
- **Charge jack and switch:** thread and nut not known. Try both in a test plate first (item 7).
- **Jumper wires** on the Pi header: the plugs fit on both rows (user's photo). In the pod the wires
  must turn up within 3 of the board's edge, tighter than in the photo. Try it in a dry fit (item 6).
- **SSD post:** its height is not known. It has 22.8 above the M.2 board (item 6).
- **HDMI end piece at the Pi (`VERIFY`),** and bench-test that the picture comes up on
  `HDMI-A-2` with nothing in `HDMI-A-1`.
- **Ribbon spare:** the mock-up must show that it unfolds and folds back when the lid opens and
  closes. The three open points about the moving loops are unchanged.
- **Insert pull test** on `fit_test_block` before the bracket is trusted (item 13).
- **Camera (item 3):** measure the real one before printing its adapter: size, socket end, depth of
  its threads. The M3 × 8 screws go about 3 into it, so check that they do not reach the bottom.
- **Camera's power:** its peak, up to 6.5 W, takes the Pi's USB ports to about 1.9 A of 1.6 A, and may
  take the UPS past 5 A for a moment. One idea is to feed the Wi-Fi adapter from the display's
  converter: 1.4 A on the USB ports. It is not proven, and the UPS battery output may rule it out. The camera
  is bought only after this is solved on the bench (`HARDWARE.md` §4.2).
- **USB 3 cable:** add it, with both plugs, to the cable mock-up. It replaces two camera cables, so
  the 16 bundle has not grown. With the flat ribbon the round bundle is four cables, about 11 thick, and
  still wants 5 to 6 of the ribbon's space at both joints. No cable is chosen. Test the data link at 5 Gbit/s while the joints move.
- **OPEN: where the USB 3 cable's spare goes.** A 1 m cable leaves about 280 (estimate). One place
  fits on paper: three flat turns, 36 across the middle of the cable, above the Pi's USB plugs. They
  hold up to 339 and clear the lid's ribs by 1.5 and the plug spaces by 1.9. But the 40 of slack of every
  round cable lies in the same place, and the Wi-Fi lead passes there. The mock-up must show that all fit,
  **before the shell is printed:** this is the one open point that could change the shell.
- **Lever connectors** block part of the left air slots. Check the pod's temperature on the bench.
- **Arm on the pod** still needs the wider foot (round 5).

### Decided by the user, for round 5

- **Driving:** the robot stops whenever its face turns to someone. So the camera may turn with the
  face, and there is no extra front sensor.
- **Control:** one model is planned to drive both the base and the arm, from camera pictures and a
  spoken or typed command. The display camera and the wrist camera are its main inputs. Both
  need fixed focus where possible, a rigid mount and a position that can be repeated.
- **Display camera:** stays the Gemini 2, for driving and for arm work. Not ordered. It is bought
  when the robot is ready to drive, and only after the USB power question is solved on the bench. Its fit
  stays `VERIFY`.
- **USB on the rover (reviewer's idea):** if the rover's powered hub and its link to the Pi are USB 3, the
  camera can go there. Then only table use still needs the power fix.

To check in round 5, with the arm docked on the rover:

1. Set two repeatable display positions, pan and tilt: one for driving, chosen with the floor table
   above, and one for arm work.
2. Does the camera see the gripper and the arm's working area at some tilt? What does the arm hide?
   Is that area more than 150 from the camera, its shortest depth range?
3. Wrist camera: the candidate is ArmDojo's `usb-camera-module-1080p-wide-angle-lerobot`. Not chosen
   or ordered. From the shop's page, all `VERIFY`: board 32 × 32 with four holes (spacing not given);
   1080p at 30 fps over USB 2; 5 V, 80 to 130 mA; 4-pin 2.0 plug with a 1 m USB cable. The M12 lens is
   focused by turning it, so lock it once set. Lenses of 60, 90, 110 or 140°: the seller suggests 110 or 140
   for a wrist and 90 for a view from above.
4. For the arm on a table, the display and its camera are off the pod. The same small camera then goes
   on a separate stand.

## Round 5 — Arm, rover and table use

- **Driver:** mech
- **Reviewer:** integration
- **Date:** 2026-12-29
- **Status:** approved by integration. Nothing here is released for cutting, printing or buying.

### Decision

- **Arm on the rover:** its own base straight on the upper plate, pan axis at X 122, **50 to the left**. One number sets the
  50: `ARM_DOCK_Y`. No adapter plate. Four nuts lie in `arm_nut_frame` under the plate.
- **Upper plate:** four holes for the pod, a slot under the pod's cable opening, four holes for the arm, two for the nut
  frame, and one cable pass at (50, 50). The old e-stop hole and the pass at (50, −50) are gone. **Not to be cut yet.**
- **Parked pose:** folded, turned 87° to the left.
- **Two display positions:** driving pan 0, tilt −15°; arm work pan −20°, tilt −30°.
- **Arm on the pod:** `arm_lid_adapter`, and a table foot of 12 mm plywood, 340 × 340, on all five posts.
- **Wrist camera:** in the arm's official 32 × 32 mount. `wrist_cam_stand` holds the same board on a table.
- **Arm's supply:** two fused feeds, proposed and unproven. Load limits, driving rule and hub requirements: `HARDWARE.md` §4.2, §8.8 and §9.7.
- **E-stop, START, relay, load switch:** only space is reserved. The user decides (C14).
- **Second stop on a cable:** proposed. It opens both paths, an empty socket stops the robot, and a shorting plug replaces it for
  driving (`HARDWARE.md` §4.3).

### Reasons

- In the middle, the arm hides its own working area. 50 to the left, the depth camera sees 59 % of the targets instead of 34 %, and
  the gripper 84 % instead of 42 %. The right side sees less of the gripper.
- A deck adapter would only raise the arm. The base's own holes reach the plate, and the frame lets one person fit the nuts.
- Plywood holds as much as 3 mm aluminium (3.6 against 3.5 times the tipping moment) and is easier to have cut.

### Corrected during the round

- **E-stop distance.** Earlier messages gave 74 and 125 to the arm. **Both were wrong:** they came from poses 10° apart, and
  the 125 belonged to a dock on the right. A finer search gives 20 for that place. The best place found is at the rear on the base plate: 30 from the
  button's edge, 62 from a hand behind it. No place that we searched, along the rear and at START, reaches 120.
- **All other distances from the coarse search,** searched again. Worst pose for a moving arm, measured for a parked one:

| Distance from the arm to | Before | Now |
| --- | --- | --- |
| Display, over its whole movement, arm parked | 16.8 | **19.5** (new parked pose) |
| Wi-Fi mast, arm parked | 191 | **191** |
| Wi-Fi mast, arm moving | not stated | **0: it can hit it** |
| Hand's room at charge jack and switch, arm parked | 75 further | **40 further**, but the room itself is now larger (60 out). 100 in all |
| Charge jack and switch, arm moving | "within reach" | **0** |
| Hand at START, arm parked | 166 | **115** (START has moved, exact shapes) |
| START, arm moving | 0 | **0** |
| E-stop, arm moving | 74 | **30** to its edge, 62 to a hand (new place) |
| Cabled stop, arm moving | 81 to the socket | **43** to the plug, 45 to the socket, 71 to the hanging cable, 101 to the cable on the floor |
| Rover tips forward, sideways, backward, 250 g far out | 0.33, 0.58, – g | **0.32, 0.55, 0.54 g** |

  My second search still missed poses: the reviewer found one at 61 from the plug where it said 81. The third one starts from 730 000
  random poses and repeats the reviewer's result. In the closest poses the arm's slightly enlarged shapes just graze the upper plate, so
  the real distances may be a little larger, not smaller, as far as this search can tell.
- **Load limits.** An earlier "500 g held close" is withdrawn. One table now, in §9.7.
- **Relay space** first took the spanner's room at a pod bolt. Moved 10 back, and `params.check()` now tests it.

### Changed after the review

- **E-stop circuit:** a second 1 A fuse in the holding path, and the holding current now comes from behind the load switch. Then a low battery
  or a short in the cabled stop cannot bring the power back without START. Proposed, to be tested.
- **Cable opening in the upper plate:** 48 × 24 instead of 44 × 20, for an edge strip. The plate program drops two bolt-down
  holes beside it, (−100, ±40): they lay under the pod and were of no use. 28 of metal to the nearest hole left.
- **Load switch's space:** 4 further left, so the present UPS and a bigger battery both fit.

### Where the USB hub could go (proposed, no holes)

| | Under the base plate, in the middle | Where the rover's UPS is now |
| --- | --- | --- |
| Room for plugs | 40 or more on both long sides | 48 and 50, in one narrow place |
| Height above the floor | 38, about 35 with a dust cover | 96, protected |
| The bigger battery | keeps its place between the plates | must go under the base plate, about 21 above the floor |
| Cable from the pod to the hub | about 220 | about 100, not worked out |
| Against it | dust, and motor wires about 45 from the USB 3 cable | the battery is the lowest and least protected part |

Recommended: under the base plate. The robot's ground clearance stays 20 with both.

### What the owned wheels and motors change

Not redesigned here. The parts are 6.7 hex, and the motors look shorter than the 95 in the design.

| Affected | How |
| --- | --- |
| Wheel coupling | must be redrawn: 6.7 hex, not 12 |
| Track, now 280 | follows from the motor's length. Shorter motors allow a narrower robot |
| Tipping sideways, 250 g at full reach to the left | 0.55 g at 280, 0.43 g at 240, 0.35 g at 210 (estimated masses) |
| Wi-Fi mast | ends 1 inside the wheels' outer faces today. With a narrower track it would stick out |
| Parked arm, START | placed between or inside the wheels: check again |

So a shorter motor is no reason to make the track narrower. Keep 280 if the shaft and brackets allow it.

### Behind the plates

The Wi-Fi mast sticks out 26 behind the plates and the proposed e-stop 28. The dock is at the front, so docking is not
affected. Backing away from the dock is blind: see the rule in §8.8.

### Checks

- `params.check()`, 25 tests, `build.py`, `model.py`, `export_parts.py` and `webview.py` run.
- `check_pod.py` tests the new parts, the parked arm, its loads while braking, tipping on the rover and on the table, and
  119 screws. The full check passes: 0 failures, and the same three open
  points for the cable mock-up as in round 4.
- The program is about ten times faster now: 4.5 instead of 45 minutes on the round 4 files. This round's files take about 10,
  because the arm has more surfaces. Its output is identical to the old
  program's, on the round 4 files and on files with clashes planted on purpose.
- Not tested by the program: the leads behind the arm's base, the sound of the covered speaker, and the real arm.

### Still open

- **User:** e-stop circuit C14 with its rear place, the second button on a cable, and START. Decided: the button cuts the arm's power,
  and the robot gets the wrist camera as well as the Gemini 2.
- **Before cutting the upper plate:** the real arm on sheet 2 (item 11), and the e-stop decision.
- **Base plate, must be fixed before cutting:** the charge inlet leaves only 1.0 of metal to two motor-cable slots. Older than this
  round, and not changed here.
- The supply's voltage dip, the servos' cut-out, all masses, and the 0.15 m/s limit: measure on the real parts.
- Wi-Fi adapter: cannot be measured before 2 January 2027.

### Put in by the reviewer

- **Cable test:** [`CABLE_TEST.md`](CABLE_TEST.md) and two paper sheets at full size, `cable_test_sheets.pdf`. It replaces the
  mock-up described in rounds 1 and 4.
- **Wiring table:** `wiring.json` is the only place to edit. `scripts/wiring_csv.py` checks it and writes `wiring.csv`.
- **Cables in the 3D viewer:** `cad/cables.py`. They are pictures only: no part, STEP file or check uses them.
  Stripes mean that a route is not proven.
- **Camera cable:** the drawn route is 615, or 655 with the slack for the lid, against 720 estimated in round 4.
  A 1 m cable then leaves up to 345, but the three turns hold only 339. So measure the route first.

### Corrected or settled

| Topic | Now |
| --- | --- |
| Sound | the I²S amplifier in the pod, in both documents. `ARCHITECTURE.md` still said HDMI |
| Pod charging on the rover | through the pod's own jack only. The dock charges the rover's UPS (agreed by both) |
| Fuse at the pod UPS's battery output | one, 2 A slow, before the wire splits (agreed by both). Place on paper: above the BAT socket, holder at most 32 × 12 × 12 |
| Old text on a third camera, a lid shoe and a "head umbilical" | removed |

### Proposed, nothing wired or bought

- **E-stop circuit C, waiting for the user:** the button holds a relay and enables the load switch behind it, a
  START button is needed after every stop (`HARDWARE.md` §4.3). That the button cuts the arm too is decided. The old plan sent 15 A
  through a contact rated for 10 A, and for switching 0.5 A at 24 V DC.
- **Header supplies, BTS7960 logic supply, encoder supply, no hold-up capacitor:** `HARDWARE.md` §3.3, §5 and §7.2.

### Waiting for a look at the real parts

- The I²C voltage of the UPS, and the pin labels on the ESP32 board.

## After round 5 — Power, USB and wiring (no parts changed)

**Status: written by integration, approved by mech (2026-12-29).** No part, drawing or hole changed; in `cad/params.py` only the battery's reserved space. Nothing is bought or wired. Proposed, waiting for the user:
the USB hub.

**Decided by the user (2026-12-29):** the bigger rover battery; no stop on a cable; the e-stop button in the middle of the back, below the upper
plate; nothing soldered to the UPS board, so plugs, screw terminals and lever connectors everywhere. These replace what round 5 says above.

| Topic | Now | Where |
| --- | --- | --- |
| Cameras | both on a powered USB hub; touch and Wi-Fi on the Pi. The hub is not chosen | `HARDWARE.md` §4.2 |
| Pi's supply | both 5 V outputs, or another supply: the user chooses after the power study. A wrong step in the two-output test is corrected | §4.2 |
| Samsung 35E | 8 A continuous, not 8 to 10. First bench limit 8 A | §3.5 |
| Rover battery | a welded 3S2P pack, at most 80 × 70 × 45, instead of the UPS module | §4.3 |
| E-stop circuit C | **not usable as drawn:** the review found four faults. TI's board cannot do it without changes and soldering, and we have found no ready-made board that can. A simpler circuit with two relays is studied next | §4.3 |
| ESP32 | N4, every pin named | §7.2 |
| USB sockets on the Pi | the middle pair is blue | `wiring.json`, C13 |
| UPS gauge | the user has built it, with its ground on pin 14 | §5 |

**Still open**

- The user's own sound pins. Pin 9 is in use there.
- The camera's cable to the hub: on the rover it fits on paper and needs 760 to 810 of 1000. On a table it must leave through the notch in the rear
  wall, not checked. It ties the display to the rover: unplug it at the hub first. The viewer still draws it to the Pi.
- The charge inlet's 1.0 of metal: at X 133 instead of 125 it would be 7.8. Check the jack's nut and the ears of the dock bracket first.
- The battery's space moved 2 forward, to X −26 to 54, so it clears the motion sensor. Its tray is proposed and not drawn.

## Small edit — E-stop in the middle of the back

**Status: edited by mech, approved by integration (2026-12-29).** Only reserved spaces and two slots in the base plate changed. No pod part changed. Nothing is cut or bought.

**Decided by the user (2026-12-29):** one button for stop, start and emergency; no stop on a cable; the bigger battery.

| Topic | Now |
| --- | --- |
| Button | middle of the back, 90 above the floor, face at X −178 |
| Removed | the spaces for START, the load switch, and the cabled stop's socket and plug; the rover's UPS module |
| New spaces | two relays in sockets, one block of fuses, the battery |
| ESP32 | turned across the plate, its USB to the right. The motion sensor stays X forward |
| Right rear driver | back at (−95, −58), like the other three |
| Base plate | the two rear slots for the motor cables moved from Y ±8 to ±31, because the button's body would cover them |

**Still open**

- **The arm can touch the button there.** If the shoulder leans back to −70 at most, the arm stays 86 away, and 115 from a hand. That needs a printed stop as well as
  the servo's own limit: without power the servo holds nothing, and calibrating rewrites its limit. The user decides (§4.3).
- No button, relay, socket or fuse holder is chosen: all sizes are our own allowances.
- The rear motors' cables must pass a gap of 11 beside the button's body. Try it with the real cables and plugs before cutting.
- The mass table still counts the UPS module's 210. The battery is heavier and sits lower, so the tipping figures should not get worse. Update them when a pack is chosen.

## Round 6 — Pod stays one device with its UPS, arm never on the pod; voice board and USB hub inside

**Status: CAD by mech, documents by integration.** Nothing is bought, wired or cut.

**Decided by the user (2026-12-29)**

- Pod, pan and tilt, and display are one device, never taken apart in use. It comes off the rover as a whole.
- The pod keeps the UPS Module 3S, its battery output for pan and tilt, its push switch and its charger. No bigger battery.
- The arm works on the rover, or clamped to a table on mains power for tests and training. Never on the pod.
- One stop button on the rover, in the middle of the back. The rover gets its own welded pack.
- A printed stop keeps the arm's shoulder from leaning back onto that button.
- One thin round HDMI cable instead of the flat ribbon; all moving cables in a black sleeve behind the mast.
- The sound pins are left to us. The user must be able to interrupt the robot, and it must know from where a voice comes.

| Topic | Now proposed | Replaces | Where |
| --- | --- | --- | --- |
| Pi's supply | the UPS's one USB-C lead, for Pi and Gemini 2 only | joining both 5 V outputs | `HARDWARE.md` §4.2 |
| Pod's shell | 160 × 184 × 70, flat lid | 56 high | §9.6 |
| Hub in the pod | USB 2, fed from the UPS's 8-pin header: Wi-Fi, touch, voice board | – | §4.2 |
| Gemini 2 | straight on the Pi | on a powered USB 3 hub under the rover | §4.2 |
| Hub on the rover | USB 2: ESP32, wrist camera, arm's servo adapter | USB 3 hub for both cameras | §4.2 |
| Arm's servo adapter | its own, fixed to the arm | a servo lead from the pod | §4.2 |
| Pan and tilt | torque limits 15 % and 30 % stored in the servos, and a start sequence | "set a torque limit" | §4.2 |
| Charging | the Pi tells the user when to unplug, at about 90 % | plugged in all the time | §4.2 |
| Rover's button | circuit E: two relays in series, no START button | circuit C, main switch, load switch | §4.3 |
| Low battery | software first, then the pack's own cut-off | load switch at 10.2 V | §4.4 |
| Sound | wired as before with settled pins, for first tests; then a round microphone board | – | §5, §6 |
| Voice board, microphone ring, hub | above the UPS; under the lid at the front right, place open again since round 10; above the speaker | INMP441, amplifier and microphone cap in the pod | §6.1, §9.6 |
| Pod on the rover | four M4 thumb screws, by hand | four M4 bolts | §9.6 |
| Arm on a table | clamped, with the pod standing opposite it (user) | arm on the pod's lid, plywood foot, camera stand | §9.7 |

**Rejected:** a bigger pod battery, ports on the pod's lid or rear wall, the arm on the pod (user: too heavy, too complicated). A stronger charger: Waveshare allows only 12.6 V / 2 A.
The voice board on the 5 V side: that side is the tighter one.

**For the user's review**

Decided by our recommendation while the user was away. Nothing is bought, so all of it can still be changed on paper.

| What | Why | The alternative | Changing it later |
| --- | --- | --- | --- |
| Pod 70 high instead of 56, with a flat lid | room for the hub, the voice board and the fuse; everything above moves up by 14 | without voice board and hub, 56 is enough | hard after printing: new shell |
| Microphone ring at the front right of the lid, four holes | the only place clear of the tower that the ribbon reaches | another place, with a worse view for the sound | new lid |
| Four thumb screws hold the pod on the rover | off by hand, no tool, no new parts | hex bolts, or a quick clamp | easy |
| Lid's ribs 6 deep instead of 8, its pins 12 long instead of 16 | room for the voice board | a higher pod | new lid |
| Camera's USB cable 0.8 to 1 m | shorter does not reach, longer leaves too much to store in the pod | – | easy |
| INMP441 and amplifier only for tests on the desk | the voice board replaces both, and there is no room for two microphones | first a pod without the voice board, with the old microphone hole | new shell |
| Display's converter: a model-making UBEC with ready leads (Hobbywing UBEC-3A) | no soldering, light, 3 A; but its jumper can also give 6 V, so tape it at 5 V and measure | a converter with fixed 5 V and screw terminals, usually bigger | easy before the shell is printed |
| Small USB hub in the pod (Tripp Lite U360-004-SLIM), on the UPS's second 5 V output | the Pi's lead would otherwise pass its 3 A, and the Pi has too few sockets | both 5 V outputs joined into one cable | easy before the shell is printed |
| Limit the Pi's clock speed, only if the bench test shows more than 3.0 A on its lead | needs no parts | the joined cable | easy, a setting |
| Servo limits: 30 % for tilt, 15 % for pan, stored in the servos | one stalled servo would pull more than the UPS's 2 A | limits only in our program | easy, a setting |
| The Pi says when to unplug the charger | no extra part | a mains plug that the Pi switches | easy, at any time |
| Run time about 1 h with new cells, about 50 minutes with old ones | meets the target with the UPS | a bigger battery and a bigger pod | hard: new shell |
| Arm on a table at least 600 from the pod | the pod can then charge while the arm works | closer, and never charging meanwhile | easy, a rule |
| Rover: relays in sockets with ready-made leads, blade fuses in holders with leads, lever connectors | no solder, no crimping tool | relays with a bracket and push-on terminals, which need a tool | easy before the plates are cut |
| Rover's charger Mascot 4041, and the rover asks to be unplugged when it is full | the charger stops by itself, and the pack is not held full | an adjustable supply held at 12.3 V | easy |
| Rover's charging plug: Powerpole, in the printed dock bracket | no hole in the metal plate, cannot fit the pod, pulls apart when someone trips | a round jack in the base plate | easy, printed part |
| Dock pins: **decided by the user in round 10**, version 2 | version 1 has two plugs at the front | – | `HARDWARE.md` §10.2 |
| Pack's charging lead is itself the plug in the bracket, with its 5 A fuse in line | no joints in between | a short lead and two more connectors | easy before the pack is ordered |
| Own holes in the base plate for the printed holders (about 35) | the grid does not match where the parts must go | adapters on the grid: bigger, and they collide | easy before the cut, then only drilling |
| Battery 29 further forward | room for the ESP32's plug behind it | battery in the middle, plug at the side | easy before the cut |
| Rover's hub in an open tray under the base plate | no room left on top | hub on the upper plate | new tray, same holes |
| Motor drivers with the heat sink down, on plastic | the plugs are on the other side, and the heat sink can be live | another driver board | measure the owned boards first |
| Rover's hub runs on the battery's voltage: StarTech ST4200USBM | no converter needed | a 5 V hub with a converter | easy before the plates are cut |
| Arm's plug: XT30, and its fuse sits on the arm | one plug and the same protection on the rover and on a table | a fuse on the rover and again at the table supply | easy |
| Arm: one 5 A fuse, and both servo sockets of its adapter | no servo wire is cut, one fuse less | two 3 A fuses and a cut wire: a fault is cleared sooner | easy, before the box is printed |
| Arm on a table: the stop is the switch of a mains socket strip | few small switches may break 5 A DC | a DC-rated switch in the 12 V lead, if the arm is not limp within 1 s | easy |
| Arm's cable pass at the right, (52, −50), no longer at (50, 50) | close to the arm's supply and straight above the way to the hub | at the left, as before | easy before the plate is cut |
| Shoulder stop, a **candidate**: first contact at −70 as you agreed, with 4 mm of soft rubber on it. In a hard fall the arm may swing to about −76 for a moment. It then still stays 59 from the stop button and 90 from a hand 60 behind it. **Nobody has proven that the printed stop or the arm's own shoulder survives a fall** | the rubber lowers the blow | the block about 6° further forward, first contact at about −64, so that even the bare block holds at −70: less room for the arm | easy, printed part. It stays a candidate until tested on the real arm (HARDWARE.md §9.7) |
| Limits inside the arm's servos (§9.7) | they hold when the program fails | limits in the program only | easy, but calibrate again |
| Voice board: reSpeaker Flex XVF3800, circular | hears all around, and its microphone ring is separate from the main board | the one-piece board of 99 across | easy before the lid is printed |

**Still open**

- The arm's box, plug clip and shoulder stop are drawn from the maker's files. Measure the real arm before printing them, and test the stop on it (§9.7).
- **Pod's order list:** `POD_ORDER.md`, candidate, not released. The hub and the converter now fit in the CAD.
- The pod's hub and converter are examples too, and must pass their tests first. The rover's parts are examples (§4.3); nothing is bought.
- All currents and run times are calculated. Measure them first (§4.2).

## Round 10 — Two charging plugs, no touch, microphone ring, tidy cables

**Status: text by integration. The new inside of the pod is approved by the user from mech's pictures; its CAD and its description in `HARDWARE.md` §9.6 follow.** Nothing is bought, wired or cut.

**Decided by the user (2026-12-30)**

- Version 1: two charging plugs at the rover's front, one for the rover, one for the pod.
- Version 2: charging pins, and the robot drives to a dock by itself when a battery gets low.
- No touch: the touch cable goes. The user talks to the robot.
- The new inside of the pod, from mech's pictures. The pod's charging socket sits above the rover's plug, its jack at the pod's back.
- The camera's cable need not be hidden: the sleeve ends in `display_cable_cover`, no extra printed part.
- The Wi-Fi cable goes through an opening at the pod's corner straight into its holder, without a duct outside.

| Topic | Now | Before | Where |
| --- | --- | --- | --- |
| Pod's charging on the rover | extension lead from the front to the pod's jack, the pod's own charger | only at the pod itself | `HARDWARE.md` §10 |
| Rule while charging | arm parked, rover's button pressed until both plugs are out | arm parked, its supply off | §8.8 |
| Pack's charging lead | **must** be dead without a charger | wanted | §4.3, §10.2 |
| Hub in the pod | Wi-Fi and voice board, two sockets free | with touch | §4.2 |
| Ring's place | B, a low head on the lid's left rear corner, goes into the model. The user has the last word on seeing the pictures; the voice test still checks it | front right | `VOICE_TEST.md` |

**For the user's review**

| What | Why | The alternative | Changing it later |
| --- | --- | --- | --- |
| Button pressed while charging | the sockets are inside the arm's reach, and only the button works without software | a software lock only | easy, a rule |
| Rover full: the charger's light, and the Pi reminds after 3 h | the rover cannot read its battery with the button pressed | charging with the rover on, but then the charger never finishes | easy |
| Pod's plug at the front has the usual round shape | the owned charger and jack have it | another plug that nothing else fits, with an adapter for the charger | easy |
| **Microphone ring: B in a low head on the lid's left rear corner, 32 beyond the walls**, drawn into the model while the user was away (the user prefers B but wants to see it) | B is 160 from the fan instead of 62, 108 from the speaker instead of 90. A head wholly outside would stick out 68, and an early version covered the lid's corner | A: nothing sticks out, ring and ribbon protected. The arm can reach B's head, though not when parked (160 away) | easy until lid and inner cover are printed |

## Round 11 — The arm: print files, order list, assembly

**Status: text and a small tool by integration, a candidate.** Nothing is ordered, printed or tried on a real servo.

**Decided by the user (2026-12-30):** the arm's parts are printed from files in PETG, the user buys the motors and builds the arm. No leader arm.

- Build order: pod, rover, arm last. The two display servos are bought first, the arm's six later in one order.
- The arm's 12 V lead on the table has its fuse from the first day, and comes with the arm. Every fuse of the rover is in place before its first power (`HARDWARE.md` §9.9).
- The first purchase for the pod is only the list in `POD_BUY_FIRST.md`, once both engineers have approved it.

| Topic | Result | Where |
| --- | --- | --- |
| Print files | the official SO-101 follower, one file with all 11 parts, two gauges first, the camera's mount. Our `so101_…` shapes are never printed | `ARM_ORDER.md` 2 |
| Our model against these files | the same shapes: 0.02 at most in length, 0.1 % in volume | `ARM_ORDER.md` 5 |
| "VERIFY" | sorted in three classes, with the wording for the model | `ARM_ORDER.md` 6 |
| Setting up the servos | `scripts/arm_servos.py`: test, number, our limits, first movement; with a test on a simulated bus | `ARM_ASSEMBLY.md` |
| Leads | adapter to servos 1 and 3, none between 2 and 3, from one ready-made set | `ARM_ASSEMBLY.md` 5 |

**For the user's review**

| What | Why | The alternative | Changing it later |
| --- | --- | --- | --- |
| Four walls and 20 % infill for the arm | PETG is softer than the maker's PLA+ | the maker's 15 % with thin walls: about 160 g lighter, but softer | hard: print again |
| **The arm carries less than planned: about 100 g close to the base** (table in `HARDWARE.md` §9.7), instead of 200 g. The program refuses every pose that loads a joint above 10 kg·cm, and keeps the gripper within 350 of the pan axis (it can reach 440) | our PETG arm weighs about 810 to 840 g instead of 667 g, and the old table counted only the best angle of the gripper. Stretched out, even empty, the shoulder needs about 12 kg·cm: 10 is its rating, 15 our limit | a higher torque limit: it presses harder on a caught hand. Or thinner walls: lighter, but softer | easy: numbers in the program. The built arm is weighed first |
| A stronger servo in the shoulder, Feetech STS3250 (**settled in round 13: not enough for the user, the arm is on hold**) | it would lift about 130 g up to 300 away | – | – |
| The pod's UPS feeds the first servo tests, through its 2 A fuse | nothing extra to buy, and it is the final wiring | a 12 V mains supply | easy |
| 10 A main fuse for the rover's first tests, then 20 A | a wiring fault then does less harm | 20 A at once | easy |
| `shoulder_stop` is printed together with the arm, before its test | the official files settle its shape, so one order is enough | print it after the arm is built | easy: a small part |
| The rover's upper plate is cut before the arm exists (**withdrawn in round 13: do not cut it**) | the arm was to be the SO-ARM101, and its files give the four holes | wait for the arm | hard: a new plate |
| `arm_adapter_box`, `arm_box_cover` and `arm_socket` wait for the bought parts in the hand | their sizes come from drawings and photos only | print now and risk a second print | easy |

## Round 12 — The pod's new inside in the CAD, microphone head on the lid

**Status: CAD by mech, text and review by integration.** Nothing is bought, printed or cut.

| Topic | Now | Before |
| --- | --- | --- |
| Inside | four storeys under one flat inner cover: floor, cable tray, middle plate, cover with a small door for the fuse | covers and holders of their own for UPS, voice board and microphone |
| Printed parts gone | – | `pod_power_panel`, `pod_ups_cover`, `pod_voice_holder`, `pod_mic_cover` |
| Printed parts new | `pod_middle_plate`, `pod_inner_cover`, `pod_cover_door`, `pod_lid_collar`, `pod_charge_cap`, `mic_head_top`, `mic_head_floor` | – |
| Microphones | flat head on the lid's left rear corner | under the lid, front right |
| Charging | jack in the rear wall; on the rover a socket at the front above the rover's plug | jack in the left wall |
| Wi-Fi cable | slot in the right wall straight into the mast | notch in the rear wall |
| Sleeve | from the lid's collar over tower and mast straight into the display's cable cover, no strap at the yoke | also fixed at the yoke |
| Air | in at the front, out at the right | – |
| Assembly | the display goes on last, so nobody holds it while the pod is open | lid with display held upright by a second person |

**For the user's review**

| What | Why | The alternative | Changing it later |
| --- | --- | --- | --- |
| The microphone head sticks out 32 at the rear left corner | wholly outside it would stick out 68; under the lid it is much closer to the fan | under the lid (A) | easy until lid and inner cover are printed |
| Angled charging adapter and its cap only on the rover | on a table the adapter would open 8 above the table | the pod on feet | easy |
| One inner cover, held by four screws | the open pod shows one plate, and nobody touches wires or cells | no cover: one part less, 44 cm³ of plastic | easy |
| Air slots in the left wall stay, 74 from the nearest microphone hole | they let air to the UPS and the converter; no fan blows there | tape them shut if the voice test is better without | easy |
| Head held by one square of hook-and-loop tape, with a safety cord | off by hand without a tool, no special parts, soft | screws, or ball studs with rubber | a new lid for studs, else easy |
| Middle plate joins four parts in one flat print | fewer prints | separate holders | easy |
| Wi-Fi slot in the right wall, open to the top | any plug passes | a closed hole of 20 × 12 | new shell |
| Closed slot of 24 × 15 in the rover's upper plate for the charging lead | stiffer | an open notch | hard: new plate |
| Air in at the front, out at the right | the fan does not draw its own warm air, and blows away from the microphones | slots in the lid | new shell |
| Small door over fuse and lever connectors, no screw, held by foam under the lid | quick | a screw, or no door at all: one part less | easy |
| Printed cap over the angled plug at the pod's rear, one screw | hides plug and lead | none | easy |
| Ribbon with one flat fold of 45° | the shortest hidden way | a longer loop | easy |
| Inner cover closed over the Pi; the approved picture had slots there | cool air comes in at the front under the cover, and no warm air goes up under the lid | slots over the Pi, as in that picture | easy: one flat part |
| The owned speaker stays, for talking | nothing clearly better fits in the pod | later one passive speaker outside, in its place, for music and piano | easy: `pod_base` stays as it is |
| 84 of battery wire lie in front of the 2 A fuse, before 33 | a lever connector joins BAT lead and fuse holder without soldering, and there is only room beside the UPS | a ready-made lead with the fuse holder already crimped to the XH2.54 plug | easy: one lead |
| The tower goes onto the closed pod, its lead plugged in from below | its socket cannot be reached when the tower stands | – | – |

## Round 13 — Review of the pull request, arm on hold, a safer way to the first power

(In the team's messages this is "round 12"; this log already had a round 12.)

**Status: texts, wiring table and servo tool by integration; CAD, checks and exports by mech.** Nothing is bought, printed or cut.

**Decided by the user (2026-12-31):** the SO-ARM101 is on hold. It is too weak for what they want, also with an STS3250. Nothing is bought, printed or cut for it.

**What the review found out about our checks.** Earlier rounds say "0 failures". **That meant less than it sounded.** We planted 23 faults on copies, one at a time, and 12 passed every program that we ran on them:
standoff holes 3 mm off, bracket slots 4 mm off, holes cut through a plate's edge, inserts 0.8 off, walls of 1 mm instead of 3, and others. The checks were good at finding parts that hit each other, and bad at finding holes that do not meet and walls that are
too thin. A separate, stricter look at today's screw holes found none out of place. The checks are made stricter in this round. Still, "0 failures" only ever means: none of the faults that we thought of.

| Topic | Now | Why |
| --- | --- | --- |
| Arm pages | the same hold note on each; `ARM_ORDER.md` is a record, not an order list. The STS3250 is one paragraph, as a finding | the page could be used to buy six servos |
| Both rover plates | not to be cut until an arm is chosen. The files say so: `sheet_1_base_plate_DO_NOT_CUT_ARM_ON_HOLD.dxf`, `sheet_2_upper_plate_DO_NOT_CUT_ARM_ON_HOLD.dxf` | the upper plate has holes that fit only the SO-ARM101; the base plate's battery tray depends on the battery, and that on the arm |
| Rover's battery | not to be ordered until an arm is chosen | currents, fuses, relays, perhaps the voltage depend on it, and the pack is welded |
| Assembly of the pod (`POD_ORDER.md` 4) | every part alone first; leads into the UPS one step after the measuring; a full test with the pod open; only then lid and display | before, the first real start came with the pod closed, and no step said when the 5 V leads go into the UPS. mech followed the steps on the CAD: the cable tray has to go on before the servo adapter's wires are connected |
| I²C selector at 3V3, hub's back-feed, converter's jumper | tests 1, 2, 5 and 6, before anything is connected | a wrong one can damage the Pi or the display |
| Changing the pod's fuse | said plainly: microphone head and lid come off first | the text said that the small door is enough, but it lies under the lid |
| Bench test of the servos | from the pod's UPS and its fuse; register 48 goes to 500 only | it asked for a 12 V supply that is on no list; at 1000 a stalled servo takes 2.7 A from a 2 A socket |
| Next list for the pod | wires, stripper, USB load, polyimide tape and a resistor added: C13 to C17. **The eight parts in `POD_BUY_FIRST.md` are unchanged** | they were missing |
| Wiring table | tilt servo straight from the adapter; 22 AWG for the battery leads; the rover's measuring wire has its resistor in the lever connector; the motor drivers' `IS` pins stay unconnected | the table disagreed with the CAD, or left a thin wire behind 20 A |
| `scripts/arm_servos.py` | every command is tried up to four times. A connection that drops while the number is set gives a clear message, and the same command repairs it. The current is read without its direction bit. Old angle limits are no longer called a broken servo | one lost packet ended in a raw error, perhaps with the new number but without the limits |
| `scripts/wiring_csv.py` | names every fault and writes nothing then | its checks vanished under `python -O` |
| Weight of the pod | about 2.46 kg, not 1.71. It tips when tilted by 28°, or at a push of 4.9 N at the top of the display | prints, servos and bearings were counted too light. To be weighed |
| Checks and exports | `params.py` ends with an error when a check fails, and `build.py` then writes no file. New: least thickness of walls, plastic round the inserts, holes in the plates. Parts of the arm are exported only with `--arm` | a failed check could be missed, and its files still sent out |
| ESP32 tray and relay rack | 1 higher | too little plastic over the inserts |

**Still open:** the program for pan and tilt (`HARDWARE.md` §13). Without it the display stays limp, and the servos' stall test cannot be done.
