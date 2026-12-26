#!/usr/bin/env python3
"""Coarse runtime / capacity test for the Waveshare UPS Module 3S pack.

Charge with the 12.6 V / 2 A charger, then unplug. This script:
  1. logs the charge and detects full (pack held near CV, current small),
  2. waits for the charger to be unplugged (negative battery current),
  3. starts a steady 4-core CPU load on the Pi,
  4. integrates discharge current and energy until pack voltage falls to
     the cutoff (default 10.0 V, above the project's 9.9 V floor),
  5. stops the load and writes a summary.

Outputs (in <repo>/logs/):
  ups_capacity_<timestamp>.jsonl   one sample every 2 s
  ups_capacity_status.txt          human-readable current state
  ups_capacity_summary.txt         final numbers

Run detached:
  nohup python3 scripts/ups_capacity_test.py > logs/ups_capacity_test.out 2>&1 &
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ups_status import INA219  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(HERE, "logs")
STATUS_FILE = os.path.join(LOG_DIR, "ups_capacity_status.txt")
SUMMARY_FILE = os.path.join(LOG_DIR, "ups_capacity_summary.txt")


def write_status(text: str) -> None:
    tmp = STATUS_FILE + ".tmp"
    with open(tmp, "w") as f:
        f.write(text + "\n")
    os.replace(tmp, STATUS_FILE)


def read_temp_c() -> float:
    try:
        out = subprocess.run(["vcgencmd", "measure_temp"], capture_output=True, text=True, timeout=2).stdout
        return float(out.strip().split("=")[1].strip("'C"))
    except Exception:
        return float("nan")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--interval", type=float, default=2.0)
    ap.add_argument("--cutoff", type=float, default=10.0, help="pack cutoff voltage")
    ap.add_argument("--full-v", type=float, default=12.52)
    ap.add_argument("--full-i", type=float, default=0.12, help="charge current considered full")
    ap.add_argument("--full-hold", type=float, default=90.0)
    ap.add_argument("--unplug-hold", type=float, default=6.0)
    ap.add_argument("--cores", type=int, default=4)
    args = ap.parse_args()

    os.makedirs(LOG_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(LOG_DIR, f"ups_capacity_{stamp}.jsonl")
    logf = open(log_path, "a", buffering=1)

    ina = INA219(1, 0x41)

    def sample():
        v = ina.bus_v()
        i = ina.current_ma() / 1000.0   # + charging, - discharging
        return v, i

    v, i = sample()
    if i <= 0.05:
        msg = (f"ABORT: charger not charging at start (V={v:.3f}, I={i:+.3f} A). "
               "Plug the charger in first.")
        write_status(msg)
        print(msg)
        return 2

    state = "charging"
    full_hold = 0.0
    full_confirmed = False
    unplug_hold = 0.0
    cutoff_count = 0
    q_ah = 0.0
    e_wh = 0.0
    t0 = None
    last = time.time()
    procs: list[subprocess.Popen] = []

    def stop_load():
        for p in procs:
            try:
                p.terminate()
            except Exception:
                pass
        for p in procs:
            try:
                p.wait(timeout=5)
            except Exception:
                try:
                    p.kill()
                except Exception:
                    pass
        procs.clear()

    def start_load():
        for _ in range(args.cores):
            procs.append(subprocess.Popen(["yes"], stdout=subprocess.DEVNULL))

    def on_signal(signum, frame):
        stop_load()
        raise SystemExit(130)

    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)

    try:
        while True:
            now = time.time()
            dt = now - last
            last = now
            v, i = sample()
            p = v * i

            if state == "charging":
                if v >= args.full_v and abs(i) <= args.full_i:
                    full_hold += dt
                else:
                    full_hold = 0.0
                if full_hold >= args.full_hold:
                    full_confirmed = True
                    state = "full_waiting_unplug"
                # user may unplug before our full detection
                if i < -0.10:
                    unplug_hold += dt
                else:
                    unplug_hold = 0.0

            elif state == "full_waiting_unplug":
                if i < -0.10:
                    unplug_hold += dt
                else:
                    unplug_hold = 0.0

            if state in ("charging", "full_waiting_unplug") and unplug_hold >= args.unplug_hold:
                state = "discharging"
                t0 = now
                unplug_hold = 0.0
                start_load()
                q_ah = 0.0
                e_wh = 0.0
                cutoff_count = 0
                dt = 0.0  # start integration on next sample

            if state == "discharging":
                if i > 0.05:
                    stop_load()
                    state = "aborted_charger_reconnected"
                else:
                    # integrate only the portion since last sample (skip the handover sample)
                    if dt > 0:
                        q_ah += abs(i) * dt / 3600.0
                        e_wh += v * abs(i) * dt / 3600.0
                    if v <= args.cutoff:
                        cutoff_count += 1
                    else:
                        cutoff_count = 0
                    if cutoff_count >= 2:
                        stop_load()
                        state = "done"

            rec = {
                "t": datetime.now().isoformat(timespec="seconds"),
                "epoch": round(now, 2),
                "state": state,
                "v": round(v, 3),
                "i_a": round(i, 3),
                "p_w": round(p, 3),
                "q_ah": round(q_ah, 4),
                "e_wh": round(e_wh, 3),
                "full": full_confirmed,
            }
            logf.write(json.dumps(rec) + "\n")

            elapsed = (now - t0) / 3600.0 if t0 else 0.0
            temp = read_temp_c()
            if state == "charging":
                line = (f"STATE charging | V={v:.3f} V  I={i:+.3f} A  P={p:+.2f} W | "
                        f"full-hold={full_hold:.0f}/{args.full_hold:.0f}s | temp={temp:.1f}C")
            elif state == "full_waiting_unplug":
                line = (f"STATE FULL - waiting for unplug | V={v:.3f} V  I={i:+.3f} A | "
                        f"UNPLUG THE CHARGER NOW | temp={temp:.1f}C")
            elif state == "discharging":
                line = (f"STATE discharging | {elapsed:.2f} h | V={v:.3f} V  I={i:+.3f} A  P={p:+.2f} W | "
                        f"Q={q_ah:.3f} Ah  E={e_wh:.2f} Wh | temp={temp:.1f}C")
            else:
                line = f"STATE {state} | V={v:.3f} V  I={i:+.3f} A | Q={q_ah:.3f} Ah  E={e_wh:.2f} Wh"
            write_status(line)

            if state == "charging":
                print(f"[{rec['t']}] charging V={v:.3f} I={i:+.3f} full_hold={full_hold:.0f}s", flush=True)
            elif state == "full_waiting_unplug" and full_hold == args.full_hold:
                print(f"[{rec['t']}] FULL DETECTED V={v:.3f} I={i:+.3f}", flush=True)
            elif state == "discharging":
                print(f"[{rec['t']}] disch V={v:.3f} I={i:+.3f} Q={q_ah:.3f}Ah E={e_wh:.2f}Wh", flush=True)

            if state not in ("charging", "full_waiting_unplug", "discharging"):
                break
            time.sleep(args.interval)

        summary = [
            f"UPS capacity test finished: {datetime.now().isoformat(timespec='seconds')}",
            f"state: {state}",
            f"full_charge_confirmed: {full_confirmed}",
            f"cutoff_v: {args.cutoff:.2f} V",
            f"discharge_time_h: {(time.time() - t0) / 3600.0:.2f}" if t0 else "discharge_time_h: n/a",
            f"discharge_charge_ah: {q_ah:.3f} Ah",
            f"discharge_energy_wh: {e_wh:.2f} Wh",
            f"last_voltage_v: {v:.3f}",
            f"log: {log_path}",
        ]
        with open(SUMMARY_FILE, "w") as f:
            f.write("\n".join(summary) + "\n")
        print("\n".join(summary), flush=True)
        return 0 if state == "done" else 1
    finally:
        stop_load()
        ina.close()
        logf.close()


if __name__ == "__main__":
    raise SystemExit(main())
