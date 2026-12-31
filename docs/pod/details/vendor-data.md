# Pod: sizes from makers' drawings

You do not need to measure these.

| Part | Values | Source |
| --- | --- | --- |
| Raspberry Pi 5 | 85 × 56; holes 58 × 49, Ø2.7, 3.5 from the edges; USB sockets overhang 3 | [Mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf) |
| Pi 5 Active Cooler | 63.5 × 42.5 × 13.7 (height includes the pins); maker asks for a well ventilated case | [Product brief](https://datasheets.raspberrypi.com/cooling/raspberry-pi-active-cooler-product-brief.pdf) |
| PCIe-to-M.2 Board (D) | 85 × 56.5; holes 58 × 49; SSD post overhangs 3 | [Drawing](https://www.waveshare.com/img/devkit/accBoard/PCIe-TO-M.2-Board-D/PCIe-TO-M.2-Board-D-details-size.jpg) |
| UPS Module 3S | 93 × 60; holes 86 × 46, Ø3.0 (3.1 in the STEP); holder and board 23.1 high, without the parts underneath | [Drawing](https://www.waveshare.com/img/devkit/accBoard/UPS-Module-3S/UPS-Module-3S-details-size.jpg), [STEP](https://files.waveshare.com/upload/3/38/UPS_Module_3Sstep.zip) |
| UPS connectors | four XH2.54 sockets on one short end; battery output 2 A; jack and switch on ~15 cm leads | [Wiki](https://www.waveshare.com/wiki/UPS_Module_3S), [product page](https://www.waveshare.com/ups-module-3s.htm) |
| 7inch HDMI LCD (H) | outline 164.9 × 124.27; holes 156.9 × 114.96, Ø3.2 in the STEP; glass 164.2 × 99.0 in the STEP (caliper check in item 12); 6.88 thick, 13.8 with the HDMI socket | [Drawing](https://www.waveshare.com/img/devkit/LCD/7HP/Exterior-Size.jpg), [STEP](https://files.waveshare.com/upload/9/9b/7inch_HDMI_LCD_%28H%29_drawing.zip), [wiki FAQ](https://www.waveshare.com/wiki/7inch_HDMI_LCD_(H)) |
| Bus Servo Adapter (A) | 42 × 33; holes 37 × 28, Ø2.5; 14.6 high (STEP) | [Product page](https://www.waveshare.com/bus-servo-adapter-a.htm), [STEP](https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)_3D.zip) |
| ST3215 / STS3215 servo | 45.22 × 24.72 × 35 (37.25 over both horns); shaft 10.11 from one end; horn Ø19.95 with 4 holes on a 14 mm circle; case holes 20.5 × 24.45 on one face, 20.5 × 20.7 on the other. 12 V 30 kg version: 55 g, rated torque 10 kg·cm at 900 mA, stall 30 kg·cm at 2.7 A | [2D drawing](https://files.waveshare.com/upload/0/08/ST3215-2D.zip), [Feetech's specification ST-3215-C018](https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772519923113075854851.pdf) |
| Mini speaker 3 W 8 Ω | 31 × 70 × 16.65, body behind the ears 66 long; ears 1.7 thick, 2.7 from the front to their back; four holes Ø4.2; lead 300 with PH2.0 plug | [Shop page and drawing](https://hshop.vn/loa-mini-speaker-3w-8ohm) |
| MAX98357A amp, electrical | 1.4 W into 8 Ω at 5 V (1 % distortion), 92 % efficient; SD pin: right channel from 0.77 to 1.4 V, left above that, mix from 0.16 to 0.77 V | [Datasheet](https://www.makerguides.com/wp-content/uploads/2026/01/Datasheet_MAX98357A.pdf) |
| Bus Servo Adapter (A), electrical | logic at 3.3 V; UART with the jumper in position A | [Schematic](https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)-Sch.pdf), [wiring](https://docs.waveshare.com/Bus_Servo_Adapter_A/Product-Wiring-Example) |
| Bus Servo Adapter (A), power | round 5.5 × 2.1 power jack and a screw terminal, either one | [Product page](https://www.waveshare.com/bus-servo-adapter-a.htm) |
| Orbbec Gemini 2 | see item 3 | [Datasheet v1.7](https://files.seeedstudio.com/products/Orbbec/Orbbec_Gemini_2_Series_Datasheet_V1.7_20240316.pdf) |
| USB 3 cable, A to C, 1.0 m, EFB EBUSBC-USBC5GAK.1 (example) | 4.5 thick, smallest bend 12; one plug is angled | [Product page](https://www.efb-elektronik.de/en/detail/8fda9c264b064e1c8be39c2a7a8efe5d), read as a summary, not checked word for word |
| Flexible USB 3 cable, A to C, L-com U3A00015 (example) | 4.2 thick, 26 AWG power wires, at least 10,000 bends, bend radius not given; 0.75 and 1.0 m | [Product page and drawing](https://l-com.com/usb-usb-30-high-flex-type-a-male-to-type-c-male-cable-1m) |
| 5-way lever connector, WAGO 221-415 | 30 × 8.4 × 18.6; strip 11 | data sheet, read only as a search extract |
| Lexar 2280 SSD | 22 × 80 (the 2280 format); thickness not published by the shop | [Shop page](https://hshop.vn/o-cung-ssd-m-2-2280-nvme-pcie-lexar-raspberry-pi-jetson-nano) |
| Pi 5 USB supply | 1.6 A for all ports with a 5 A supply or `usb_max_current_enable=1`, else 600 mA | [White paper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf) |

The cooler you own is not the Raspberry Pi one in this table. The shop gives no size for
it. It fits under your M.2 board, so it fits in the pod.
