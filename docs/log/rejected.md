# Rejected options, and the wish list

## Rejected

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
| Load switch, START button and voltage monitor on the rover | replaced by circuit E ([stop button](../rover/details/stop-button.md)): fewer parts, one button |
| Waveshare UPS HAT (E) | 4S = 16.8 V, wrong for 12 V motors; consumes the 40-pin |
| Geekworm X750 | 5 V / 2.5 A, below Pi 5 needs; Pi 4 form factor |
| ESP32-S3-WROOM-1 bare module | SMD component, needs a custom PCB |
| ESP32-S3-EYE | camera demo board, wrong form factor |
| Camera Module 3 Wide (120°) | RGB-D on the display mast covers the workspace; a wide RGB-only module adds no depth |
| 2D lidar (RPLIDAR C1M1 / STL-19P / A1M8) | removed in the camera-only redesign: RGB-D depth on the display replaces it for obstacle distance; saves mass, power and the rear mast |

## Not building

| Deferred | Reason |
| --- | --- |
| Balancing 2-wheel | balance loop must run on an MCU; separate project |
| Legs / wheel-legged | large effort, unrelated to ROS 2 learning |
| Ackermann steering | no benefit indoors |
| Suspension chassis (M3 Pro class) | not reproducible locally; rigid base is fine |

## Wish list (not in the CAD or in any list)

- [ ] **Lift column under the arm/display pod** — a telescoping/scissor lift
  that raises the SO-ARM101 shoulder (currently `Z=251`) for high shelves
  and counters, instead of lengthening the arm links (which costs payload
  torque and stiffness). Revisit when a household task needs targets above
  ~600 mm; then check column stiffness, tip-over stability with the arm
  raised/extended, cable/harness flex, and re-run the reach + torque
  checks in the CAD. Deliberately **not** modelled in CAD yet.

## Answered questions about the pod

- **How is the display held, and may the arm stand on the pod?** (2026-12-28) The display is bolted on. The arm may stand on the pod for table use. **Changed by the user (2026-12-29):** the arm never stands on the pod; on a table it is clamped to the table.
- **May the pod get bigger?** Everything first fitted in 160 × 184 × 56. Since round 6 it is 70 high, for the voice board and the USB hub. Length and width stay.
- **Has the upper plate been cut?** (2026-12-28) No, nothing has been cut or printed.
- **Earlier cameras, dropped:** Camera Module 3 (its 500 ribbon is too short), then Waveshare OV5640 (B) beside a separate depth camera.
- **A flat HDMI ribbon** was replaced by a thin, round cable.
