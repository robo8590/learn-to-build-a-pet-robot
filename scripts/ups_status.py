#!/usr/bin/env python3
"""Read the Waveshare UPS Module 3S battery gauge (INA219 @ 0x41).

Derived from the vendor demo (UPS_Module_3S_Code/RaspberryPi),
rewritten for smbus2 so it runs with the packages already on the Pi.

Rough SoC from resting voltage is a sanity check, not a fuel gauge.

Sign convention on this module (from the schematic): R2 sits between EB+
(charger + 5 V buck/load node) and the battery+. INA219 IN+ is on EB+,
IN- on the battery. Positive current = current INTO the battery =
charging. Negative = battery supplying the system (discharging). While a
charger is connected the Pi load is fed straight from EB+ and does NOT
appear in the reading; only the net battery current does.

Current scale: the board's shunt reads as 0.01 ohm in practice even
though the vendor demo calibrates for 0.1 ohm, so the demo's current and
power are 10x too low. Cross-checked against the Pi 5 rail telemetry
(idle vs CPU load): measured delta -29.6 mA where +258 mA was expected,
~8.7x, plus the Pi's unmonitored rails, consistent with 10x. Voltage is
unaffected. Values below are scaled by 10 (Current_LSB 1 mA, Power_LSB
20 mW).

Usage:
    python3 ups_status.py [--bus 1] [--addr 0x41] [--samples 5]
"""

from __future__ import annotations

import argparse
import time

from smbus2 import SMBus

# INA219 registers
_REG_CONFIG = 0x00
_REG_SHUNTVOLTAGE = 0x01
_REG_BUSVOLTAGE = 0x02
_REG_POWER = 0x03
_REG_CURRENT = 0x04
_REG_CALIBRATION = 0x05

# Calibration 4096 with a 0.01 ohm effective shunt (32 V range, 2 A expected)
_CAL_VALUE = 4096
_CURRENT_LSB_MA = 1.0   # mA per bit (0.1 mA x 10 correction)
_POWER_LSB_W = 0.02     # W per bit (0.002 W x 10 correction)


class INA219:
    def __init__(self, bus: int = 1, addr: int = 0x41) -> None:
        self.bus = SMBus(bus)
        self.addr = addr
        # 32 V bus, gain /8 (320 mV), 12-bit, continuous shunt+bus
        config = 0x01 << 13 | 0x03 << 11 | 0x03 << 7 | 0x03 << 3 | 0x07
        self._write(_REG_CONFIG, config)
        self._write(_REG_CALIBRATION, _CAL_VALUE)

    def _read(self, reg: int) -> int:
        data = self.bus.read_i2c_block_data(self.addr, reg, 2)
        return (data[0] << 8) | data[1]

    def _write(self, reg: int, value: int) -> None:
        self.bus.write_i2c_block_data(self.addr, reg, [(value >> 8) & 0xFF, value & 0xFF])

    def shunt_mv(self) -> float:
        raw = self._read(_REG_SHUNTVOLTAGE)
        if raw > 32767:
            raw -= 65536
        return raw * 0.01  # 10 uV per bit

    def bus_v(self) -> float:
        return (self._read(_REG_BUSVOLTAGE) >> 3) * 0.004

    def current_ma(self) -> float:
        raw = self._read(_REG_CURRENT)
        if raw > 32767:
            raw -= 65536
        return raw * _CURRENT_LSB_MA

    def power_w(self) -> float:
        raw = self._read(_REG_POWER)
        if raw > 32767:
            raw -= 65536
        return raw * _POWER_LSB_W

    def close(self) -> None:
        self.bus.close()


def soc_percent(pack_v: float) -> float:
    """Very rough 3S Li-ion state of charge from resting voltage.

    This is *not* a coulomb counter. Under load the pack sags, so the
    estimate reads low; treat it as a sanity check only.
    """
    points = [
        (12.60, 100.0), (12.30, 90.0), (12.00, 80.0), (11.80, 70.0),
        (11.60, 60.0), (11.40, 50.0), (11.20, 40.0), (11.00, 30.0),
        (10.80, 20.0), (10.50, 10.0), (10.20, 5.0), (9.90, 0.0),
    ]
    if pack_v >= points[0][0]:
        return 100.0
    for (v_hi, p_hi), (v_lo, p_lo) in zip(points, points[1:]):
        if v_lo <= pack_v <= v_hi:
            return p_lo + (pack_v - v_lo) * (p_hi - p_lo) / (v_hi - v_lo)
    return 0.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bus", type=int, default=1)
    ap.add_argument("--addr", type=lambda s: int(s, 0), default=0x41)
    ap.add_argument("--samples", type=int, default=5)
    args = ap.parse_args()

    ina = INA219(args.bus, args.addr)
    try:
        volts, amps, watts = [], [], []
        for i in range(args.samples):
            volts.append(ina.bus_v())
            amps.append(ina.current_ma() / 1000.0)
            watts.append(ina.power_w())
            if i + 1 < args.samples:
                time.sleep(0.2)

        pack_v = sum(volts) / len(volts)
        current = sum(amps) / len(amps)
        power = sum(watts) / len(watts)
        cell_v = pack_v / 3.0
        soc = soc_percent(pack_v)

        print(f"Pack voltage : {pack_v:.3f} V   ({cell_v:.3f} V/cell)")
        print(f"Current      : {current:+.3f} A")
        print(f"Power        : {power:.3f} W")
        print(f"Rough SoC    : {soc:.0f} %")
        print()

        if pack_v >= 12.55:
            state = "full / near full"
        elif pack_v >= 11.4:
            state = "healthy"
        elif pack_v >= 10.8:
            state = "getting low"
        elif pack_v >= 10.2:
            state = "LOW - dock soon"
        else:
            state = "CRITICAL - below hardware UVLO"
        print(f"Assessment   : {state}")

        if current > 0.03:
            print("Direction    : charging (current into the battery)")
        elif current < -0.03:
            print("Direction    : discharging (battery supplying the Pi)")
        else:
            print("Direction    : idle / below 30 mA")
        print()
        print("Note: INA219 sits between EB+ (charger/load) and the battery.")
        print("With the charger on, only battery charge current is read; the")
        print("Pi load is supplied directly from EB+ and is not included.")
        print("Current is scaled 10x vs the vendor demo (0.01 ohm shunt).")
        return 0
    finally:
        ina.close()


if __name__ == "__main__":
    raise SystemExit(main())
