# The arm

**ARM ON HOLD (user, 2026-12-31): the SO-ARM101 is too weak for what the user wants, also with an STS3250. Buy, print and cut nothing for it.**

The user looks for a stronger arm. The pages here are a record of the SO-ARM101 plan, for comparing another arm with it. If another arm is chosen, its needs come first, and most of this can go.

## Why it is too weak

- As designed, plan for about **100 g, close to the base:** a pen, an empty cup or an empty can. A phone or an apple (about 200 g) is too much to rely on, a full can (about 350 g) too heavy.
- A stronger servo in the shoulder, the STS3250, is not enough either: about 130 g up to 300 from the base. Details: [arm body](body.md).

## What another arm decides

The holes and the thickness of the rover's upper plate, the rover's battery, fuses and relays, the distance to the stop button, and whether the rover needs a longer or heavier base.

## What stays decided (user)

- Built last: pod, rover, arm. On the rover or clamped to a table, **never on the pod.**
- The stop button cuts the arm's power too.
- PETG for all prints.
- A small colour camera at the wrist, on a table too.

## Pages

| Page | What |
| --- | --- |
| [body](body.md) | place on the rover and on a table, what it can carry, wrist camera |
| [limits](limits.md) | limits in the servos, start sequence, shoulder stop |
| [power](power.md) | its supply, adapter box and plug |
| [parts](parts.md) | files and parts. **Not an order list** |
| [assembly](assembly.md) | building and calibrating it |
| [`wiring.csv`](wiring.csv) | its wires, source [`wiring.json`](wiring.json) |

## Open, on hold with the arm

- [ ] On hold with the arm: shoulder stop for −70: fit the candidate to the real arm and test it ([arm limits](limits.md)).
- [ ] On hold with the arm: arm on the rover's battery: measure the voltage dip with the arm lifting and the wheels driving ([rover power](../rover/details/power.md)).
