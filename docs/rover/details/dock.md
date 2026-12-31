# Rover: charging plugs now, dock later

**Decided by the user:** version 1 has two charging plugs side by side at the front. Version 2 has pins, and the robot drives to a dock by itself.

| Version 1 | Rover | Pod |
| --- | --- | --- |
| Charger | Mascot 4041, 12.6 V, 3.3 A ([rover power](power.md)) | the UPS's own, 12.6 V, 2 A ([pod power](../../pod/details/power.md)) |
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

## Dock bracket on the robot

Numbers: `DOCK_*` in `cad/rover/params/holders.py`. Shape: `dock_bracket` and `dock_cover` in `cad/rover/parts.py`.

- **Attachment:** a printed part over the base plate's front edge, with two M3 from below into inserts at (143, ±33). The block stands 0.5 in front of the plate, so a bump goes into the plate and
  not into the screws. Its lower edge is 50 above the floor.
- **Charging plug:** it sits in a pocket in the middle of the front face. A shoulder behind it takes the push when a charger is plugged in. For the pull, a cable tie round both wires sits behind a
  printed wall. Unplugging takes 13 to 22 N per contact (Anderson), so 44 N at most. **Test:** pull with 60 N, the plug must not move.
- **Cover:** `dock_cover` closes the wires from below with two M3 × 6.
- **Material:** PETG, **insulating. This is a safety property, not a preference.** The plate is aluminium. A metal bracket or conductive filament could short the charging wires.
- **The pins' place:** two 4.0 bores from the earlier plan, empty. Version 2 gets its own pin module.

## What version 1 must prepare for the dock

No dock is designed here. These points are cheap now and expensive later:

| What | Why | When |
| --- | --- | --- |
| **The pack's charging lead is dead without a charger** | bare pins must be safe to touch, and the welded pack cannot be changed | **now, in the pack's order** ([rover power](power.md)) |
| The pod's jack is dead without a charger | the same for the pod's pins | test on the owned UPS ([pod power](../../pod/details/power.md)) |
| Two pairs of pins, four contacts, nothing joined | the pod must charge on the dock too, each pack with its own charger | the idea: a pin module that screws on in front and **plugs into the two sockets of version 1**. No wire changes, and pins and plugs cannot be used at the same time |
| About 40 free in front of both sockets, 82 wide, and two places for its screws | room for that module | in the bracket's drawing |
| A signal "charger is on" to the ESP32 | "button pressed" cannot hold when the robot docks by itself. A lead that is dead without a charger gives this signal for free, through a divider at the charging fuse | keep one free lever connector's place there, and pin 2, 35 or 37 ([wheels and control](drive.md)) |

- **The other lock, for version 2:** while the signal is on, the ESP32 keeps the wheels at zero, except for a slow, straight move away from the dock. The arm must be parked with its torque off before the robot drives to the dock.
  Whether software is enough for the arm there, or a relay of its own is needed, is decided with the dock.
- **Known limits then:** a busy pod does not fill up on its 2 A charger ([pod power](../../pod/details/power.md)), so on the dock it must rest with a dark display. A rover that is on takes about 0.7 A, so its charger does not finish.
- **Planned before, as a start:** spring pins such as INGUN HSS-150, 59 above the floor. Brass plates of 20 × 8 on the dock, a V-shaped guide that catches ±40, a weighted base against a wall, an AprilTag.

## Driving to the dock (version 2)

| Layer | Method |
| --- | --- |
| Coarse | Nav2 to staging pose 0.7 m in front of the dock |
| Fine | AprilTag on dock + RGB-D depth camera |
| Confirm | "charger is on" signal from the rover's charging lead |

Framework: `opennav_docking` with the `SimpleChargingDock` plugin
(`use_battery_status: true`, `staging_x_offset: -0.7`,
`controller.dock_collision_threshold: 0.3`). Camera detection feeds
`detected_dock_pose`; battery state feeds `isCharging()`.

Sequence: battery < 20 % → cancel task → navigate to staging → dock action (creep
at 0.04 m/s) → current detected → docked. Undock only above 95 %.

**Never decide "docked" from a pose** — only from the charging itself. Handle: dock pushed
away, missed contacts, 10 s timeout → back off 0.3 m and retry.
