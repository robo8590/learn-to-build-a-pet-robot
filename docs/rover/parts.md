# Rover: parts

**DO NOT CUT, ARM ON HOLD: neither of the two plates, and do not order the battery, until an arm is chosen.** Buy nothing from this page yet, except to replace what you own.

## Base, wheels and control

| Part | Qty | Spec |
| --- | --- | --- |
| GB37-520 gearmotor | 4 | 12 V, 333 RPM, 30:1, Hall AB encoder |
| Mecanum wheel | 4 | 80 mm Ø × **37.4 mm wide** (hshop drawing), L+R pairs, 6.7 mm hex bore |
| Motor bracket | 4 | 37 mm, 3 mm steel L-bracket (hshop drawing matches `cad/rover/params/frame.py`) |
| Coupling | 4 | 6 mm bore × 12 mm hex × 18 mm long (hshop 12×18 listing). **Does not match the part owned**, which is 6.7 mm hex × 19 mm long like the wheel's bore; to fix with the rover work |
| Base plate | 1 | 300 × 236 × 2 mm aluminium. **Do not cut it while the arm is on hold:** its battery tray and battery depend on the arm ([arm body](../arm/body.md)) |
| Upper plate | 1 | 300 × 236 × 3 mm aluminium. **Do not cut it while the arm is on hold:** its holes for the arm belong to the SO-ARM101 ([arm body](../arm/body.md)) |
| Standoff | 4 | M3, 60 mm, aluminium |
| BTS7960 H-bridge module | 5 | one spare |
| MKE-K01 ESP32-S3 dev kit | 2 | N4, DevKitC-1 compatible, one spare |
| MPU6050 | 1 | 6-axis IMU, I²C |

## Supply and charging

| Part | Qty | Spec |
| --- | --- | --- |
| USB hub on the rover | 1 | proposed: 9 to 12.6 V input, for the ESP32, the wrist camera and the arm's servo adapter ([rover power](details/power.md)). Not bought |
| Rover battery | 1 | 3S2P of 30 A cells, welded by a pack builder ([rover power](details/power.md)). **Do not order it until the arm is chosen** |
| Rover charger | 1 | proposed: Mascot 4041, 12.6 V, 3.3 A, for the rover only ([rover power](details/power.md)). Not bought |
| Relays with sockets | 2 | 12 V, 40 A, in series behind the rover's button ([stop button](details/stop-button.md)). Buy nothing yet |
| Rover button, Ø22 mushroom | 1 | stop, start and emergency in one: one piece, two normally closed contacts, at the rear between the plates ([stop button](details/stop-button.md)). Buy nothing yet |
| Pod's charging lead on the rover | 1 | ready-made extension 5.5 × 2.1, 0.5 m, 20 AWG or thicker, with an angled adapter at the pod's end, from the front to the jack in the pod's rear wall ([charging and dock](details/dock.md)). Not bought |
| Rover charging plug | 1 | Powerpole on the pack's own charging lead, in the printed dock bracket ([rover power](details/power.md)). Charging input **only** (5 A fuse), never the motor supply |
| TVS diode | 1 | 1.5KE16A on the 12 V bus, for the motors' voltage spikes ([rover power](details/power.md)) |

Fuses, all proposed: 20 A, 2 A, 1 A, and 5 A for charging.

## Parts of the button circuit, nothing to be bought yet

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
| Hub | StarTech ST4200USBM, 115 × 57.3 × 26.3 | [rover power](details/power.md) |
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
