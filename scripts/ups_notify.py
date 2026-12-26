#!/usr/bin/env python3
"""Watch the UPS capacity test status and beep the Pi's voice HAT speaker.

- Full  -> repeating ascending beep until the charger is unplugged
- Done  -> repeating alarm until the charger is plugged back in
- Abort -> one alarm

Audio goes to the googlevoicehat soundcard (card 2).
"""

from __future__ import annotations

import fcntl
import os
import subprocess
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ups_status import INA219  # noqa: E402

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
STATUS_FILE = os.path.join(LOG_DIR, "ups_capacity_status.txt")
NOTIFY_LOG = os.path.join(LOG_DIR, "ups_notify.log")
LOCK_FILE = "/tmp/opencode/ups_notify.lock"
BEEP_FULL = "/tmp/opencode/beep_full.wav"
BEEP_DONE = "/tmp/opencode/beep_done.wav"
ALSA_DEV = "plughw:CARD=2,DEV=0"

FULL_REPEAT_S = 15
DONE_REPEAT_S = 20
POLL_S = 2


def log(msg: str) -> None:
    line = f"{datetime.now().isoformat(timespec='seconds')} {msg}"
    with open(NOTIFY_LOG, "a") as f:
        f.write(line + "\n")
    print(line, flush=True)


def play(path: str) -> None:
    try:
        r = subprocess.run(["aplay", "-q", "-D", ALSA_DEV, path],
                           capture_output=True, text=True, timeout=15)
        if r.returncode != 0:
            log(f"aplay failed rc={r.returncode}: {r.stderr.strip()}")
    except Exception as e:  # noqa: BLE001
        log(f"aplay error: {e}")


def read_status() -> str:
    try:
        with open(STATUS_FILE) as f:
            return f.read().strip()
    except OSError:
        return ""


def main() -> int:
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs("/tmp/opencode", exist_ok=True)

    lock = open(LOCK_FILE, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("another ups_notify instance is already running; exiting")
        return 0

    ina = None
    try:
        ina = INA219(1, 0x41)
    except Exception as e:  # noqa: BLE001
        log(f"INA219 unavailable at start ({e}); will retry when needed")

    last_full = 0.0
    last_done = 0.0
    in_full = False
    in_done = False
    in_abort = False
    log("watcher started")

    try:
        while True:
            st = read_status()
            is_full = "STATE FULL" in st or "STATE full_waiting_unplug" in st
            is_done = "STATE done" in st
            is_abort = "STATE aborted" in st

            if is_full:
                in_done = False
                if not in_full:
                    log("FULL detected -> beeping until charger is unplugged")
                now = time.time()
                if now - last_full >= FULL_REPEAT_S:
                    log("beep FULL")
                    play(BEEP_FULL)
                    last_full = now
                in_full = True
                in_abort = False
            elif is_done:
                in_full = False
                if ina is None:
                    try:
                        ina = INA219(1, 0x41)
                    except Exception:  # noqa: BLE001
                        pass
                charging = False
                if ina is not None:
                    try:
                        charging = ina.current_ma() / 1000.0 > 0.15
                    except Exception as e:  # noqa: BLE001
                        log(f"INA read error: {e}")
                        ina = None
                if charging and in_done:
                    log("charger plugged back in after done -> alarm cleared")
                    break
                if not in_done:
                    log("DONE detected -> beeping until charger is plugged back in")
                now = time.time()
                if now - last_done >= DONE_REPEAT_S:
                    log("beep DONE")
                    play(BEEP_DONE)
                    last_done = now
                in_done = True
                in_abort = False
            elif is_abort:
                in_full = False
                in_done = False
                if not in_abort:
                    log(f"capacity test ABORTED: {st}")
                    play(BEEP_DONE)
                in_abort = True
            else:
                in_full = False
                in_done = False
                in_abort = False

            time.sleep(POLL_S)
    except KeyboardInterrupt:
        pass
    finally:
        if ina is not None:
            ina.close()
        log("watcher stopped")
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
