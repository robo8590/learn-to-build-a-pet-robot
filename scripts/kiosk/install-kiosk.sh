#!/usr/bin/env bash
# Install the Sparky Cage kiosk on the Pi. Run with sudo:
#   sudo /home/nam/robot/scripts/kiosk/install-kiosk.sh
#
# Idempotent: safe to re-run after changing sparky-face.service or cage.pam.
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "Run this with sudo: sudo $0" >&2
  exit 1
fi

here=$(cd "$(dirname "$0")" && pwd)

echo "== Installing Cage and GTK 4 / Cairo dependencies =="
apt-get -o Acquire::ForceIPv4=true -o Acquire::Retries=6 update
# gir1.2-gtk-4.0: GTK 4 typelib for the face window.
# python3-gi-cairo + python3-cairo: Cairo drawing and PangoCairo text.
# libgl1-mesa-dri: Mesa EGL drivers (v3d_dri.so) for GTK's GL renderer.
# libwayland-egl1: Wayland EGL support (kept in case GTK's GL path uses it).
apt-get -o Acquire::ForceIPv4=true -o Acquire::Retries=6 install -y \
  --no-install-recommends \
  cage gir1.2-gtk-4.0 python3-gi-cairo python3-cairo \
  libwayland-egl1 libgl1-mesa-dri

echo "== Installing PAM session and systemd unit =="
install -m 0644 "$here/cage.pam" /etc/pam.d/cage
install -m 0644 "$here/sparky-face.service" /etc/systemd/system/sparky-face.service

systemctl daemon-reload
# tty7 must be free for Cage; tty1 is left alone for console debugging.
systemctl disable --now getty@tty7.service 2>/dev/null || true
systemctl enable sparky-face.service

if systemctl restart sparky-face.service; then
  sleep 2
  echo "== Service status =="
  systemctl --no-pager --full status sparky-face.service || true
else
  echo "== Service failed to start ==" >&2
  systemctl --no-pager --full status sparky-face.service || true
  echo
  echo "Inspect the failure with:"
  echo "  journalctl -u sparky-face -b --no-pager"
  exit 1
fi
echo
echo "If the screen is not showing the face, inspect:"
echo "  journalctl -u sparky-face -b --no-pager"
echo
echo "Useful commands:"
echo "  sudo systemctl restart sparky-face   # restart Sparky on the LCD"
echo "  sudo systemctl stop sparky-face      # return to the text console"
echo "  sudo systemctl disable sparky-face   # keep it off at boot"
