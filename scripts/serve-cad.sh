#!/usr/bin/env bash
# Serve cad/out over the LAN so a phone, tablet or another machine can open
# the 3D viewer (and download the PDF, DXFs and STEP) without copying files.
#
#     ./scripts/serve-cad.sh              # build the viewer if stale, then serve
#     ./scripts/serve-cad.sh --rebuild    # always regenerate first
#     CAD_PORT=8001 ./scripts/serve-cad.sh
#
# Stop with Ctrl-C. The server is read-only and LAN-scoped by the network it
# is on: there is no authentication, and nothing in cad/out is secret.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HOST="${CAD_HOST:-0.0.0.0}"
PORT="${CAD_PORT:-8000}"
OUT="$ROOT/cad/out"
VIEWER="$OUT/viewer.html"
CAD_PY="$ROOT/.venv-cad/bin/python"

usage() {
    echo "Usage: $0 [--rebuild]"
    echo "  --rebuild   regenerate cad/out/viewer.html even if it looks current"
    echo "  CAD_HOST    bind address, default 0.0.0.0"
    echo "  CAD_PORT    port, default 8000"
}

REBUILD=0
for arg in "$@"; do
    case "$arg" in
        --rebuild) REBUILD=1 ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Unknown argument: $arg" >&2; usage >&2; exit 2 ;;
    esac
done

# The viewer is built from cad/*.py and cad/vendor/, so it is stale whenever
# one of those is newer. The page is gitignored, so a fresh checkout has none.
needs_build() {
    [[ -f "$VIEWER" ]] || return 0
    [[ -n "$(find "$ROOT/cad" -maxdepth 1 -name '*.py' -newer "$VIEWER" -print -quit)" ]] && return 0
    [[ -n "$(find "$ROOT/cad/vendor" -type f -newer "$VIEWER" -print -quit)" ]] && return 0
    return 1
}

if (( REBUILD )) || needs_build; then
    if [[ ! -x "$CAD_PY" ]]; then
        echo "Error: $CAD_PY not found." >&2
        echo "Create the CAD venv first; see 'The 3D view' in cad/README.md." >&2
        exit 1
    fi
    echo "Building cad/out/viewer.html ..."
    (cd "$ROOT/cad" && "$CAD_PY" webview.py)
fi

# Non-loopback IPv4 addresses, minus link-local. en0 first when present.
lan_ipv4s() {
    local iface addr
    local -a ifaces
    ifaces=($(ifconfig -l 2>/dev/null || true))
    for iface in en0 ${ifaces[@]+"${ifaces[@]}"}; do
        [[ -n "$iface" && "$iface" != lo* ]] || continue
        addr="$(ipconfig getifaddr "$iface" 2>/dev/null || true)"
        [[ -n "$addr" ]] || continue
        [[ "$addr" == 169.254.* ]] && continue
        echo "$addr"
    done | awk '!seen[$0]++'
}

if command -v lsof >/dev/null 2>&1 && lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "Error: port $PORT is already in use; try CAD_PORT=$((PORT + 1))." >&2
    exit 1
fi

echo "Serving $OUT"
echo
if [[ "$HOST" != "0.0.0.0" && "$HOST" != "::" ]]; then
    echo "  http://$HOST:$PORT/viewer.html"
else
    echo "  http://localhost:$PORT/viewer.html"
    while IFS= read -r addr; do
        echo "  http://$addr:$PORT/viewer.html"
    done < <(lan_ipv4s)
fi
echo
echo "Open a LAN URL on any device on the same network. Ctrl-C to stop."
echo

exec python3 -m http.server "$PORT" --bind "$HOST" --directory "$OUT"
