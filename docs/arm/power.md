# Arm (SO-ARM101): supply, on hold

**ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.** Another arm may need another voltage, adapter and fuse. What follows is the plan for the SO-ARM101.

**The arm has its own servo adapter** (a second Waveshare Bus Servo Adapter (A), jumper in position B for USB). It sits with the arm's fuse in a printed box at the right of the
arm's base (`arm_adapter_box`, one cable tie) and stays there, on the rover and on a table. Three leads leave the arm: 12 V, the adapter's USB and the wrist camera's USB.

| | On the rover | On a table |
| --- | --- | --- |
| 12 V lead | rover's battery, behind the two relays ([stop button](../rover/details/stop-button.md)) | 12 V mains supply, for example Mean Well GST120A12-P1M (7.5 A at its plug), on a switched socket strip |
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
  ready-made one of 900 ([arm parts](parts.md), A3). Its wire size is not published, 22 AWG would be right: check that it stays cool under load.
- **The adapter's round 12 V jack stays covered by the box.** Unlike the screw terminal, it has no protection against reversed polarity, and two supplies could meet there.
- **The mains supply's round plug fits too many jacks.** So an adapter from 5.5 × 2.1 socket to XT30 female goes onto it once and is covered with heat shrink, so that it never comes off.
- **Why the switch is on the mains side:** few small switches may break 5 A DC. The supply goes on for a moment after switching off. **Test:** the arm must be limp within 1 s. If it is
  not, it needs a switch rated for DC in the 12 V lead.
- **What the fuse does:** it protects the wires, not a stalled servo, which takes 2.7 A. DFRobot's page for the ST3215 says that it switches its output off after 2 s
  above 2 A. VERIFY on ours, and set the torque limits.

| Arm current (our estimate: 0.18 A per servo, plus 0.09 A for each kg·cm) | |
| --- | --- |
| Parked | about 1.5 A if every servo holds; near 0 with torque off |
| 250 g at full reach | about 4.8 A (forbidden, [arm body](body.md): beyond 350 it carries nothing) |
| All six stalled | 16 A: the servos' limits must prevent it |

- **On the rover** the motors share the battery. Keep the arm's wires apart from theirs. Lifting and driving at the same time stays forbidden ([safety rules](../rover/details/safety.md)).
