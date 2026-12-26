#!/usr/bin/env bash
# Run the llama.cpp server for Sparky as a background service.
#
#     ./scripts/llm-server.sh start [model]   # default: config, last used, else registry default
#     ./scripts/llm-server.sh stop
#     ./scripts/llm-server.sh restart [model]
#     ./scripts/llm-server.sh status
#     ./scripts/llm-server.sh logs [-f]       # tail -F with -f
#
# The server's output goes to logs/llm-server.log. PID, last-used model and
# runtime state are kept in logs/llm-server.{pid,model,state}.
#
# Settings come only from scripts/llm-server.conf (see
# scripts/llm-server.conf.example). Environment variables are ignored, and
# any exported LLAMA_ARG_* values are stripped before llama.cpp starts.
# A CLI model argument may still choose the model for one command. Defaults
# keep the standalone/loopback behavior; a LAN bind requires a key file and
# TLS.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="$ROOT/logs"
LOG_FILE="$LOG_DIR/llm-server.log"
PID_FILE="$LOG_DIR/llm-server.pid"
MODEL_FILE="$LOG_DIR/llm-server.model"
STATE_FILE="$LOG_DIR/llm-server.state"
CONFIG_FILE="$ROOT/scripts/llm-server.conf"
LOG_MAX_BYTES=$((5 * 1024 * 1024))
STOP_TIMEOUT=20   # half-second ticks, so 10 seconds

COMMAND="${1:-help}"
if (( $# > 0 )); then
    shift
fi

CFG_MODEL=""
CFG_HOST=""
CFG_PORT=""
CFG_API_KEY_FILE=""
CFG_TLS_CERT=""
CFG_TLS_KEY=""
CFG_NGL=""
CFG_CTX=""
CFG_START_TIMEOUT=""

HOST=""
PORT=""
API_KEY_FILE=""
TLS_CERT=""
TLS_KEY=""
NGL=""
CTX=""
START_TIMEOUT=""

die() {
    echo "Error: $*" >&2
    exit 1
}

usage() {
    cat <<EOF
Usage: $0 COMMAND [MODEL]

Commands:
  start [model]     start the server in the background (model defaults to
                    MODEL in scripts/llm-server.conf, then the last started
                    model, then the registry default)
  stop              stop the server
  restart [model]   stop, then start (same model rules as start)
  status            show running state, PID, model, URL and log path
  logs [-f]         show the last 50 log lines; -f follows the log
  help              show this message

Config:
  scripts/llm-server.conf (copy scripts/llm-server.conf.example). Keys:
  MODEL, HOST, PORT, API_KEY_FILE, TLS_CERT, TLS_KEY, NGL, CTX, START_TIMEOUT.
  Relative paths resolve from the repo root. Environment variables do not
  change these settings.
EOF
}

# Trim leading/trailing whitespace and a trailing CR from a config value.
trim() {
    local v="$1"
    v="${v%$'\r'}"
    v="${v#"${v%%[![:space:]]*}"}"
    v="${v%"${v##*[![:space:]]}"}"
    printf '%s' "$v"
}

load_config() {
    [[ -f "$CONFIG_FILE" ]] || return 0
    local line key value trimmed lineno=0
    while IFS= read -r line || [[ -n "$line" ]]; do
        lineno=$((lineno + 1))
        line="${line%$'\r'}"
        trimmed="$(trim "$line")"
        [[ -z "$trimmed" || "$trimmed" == \#* ]] && continue
        if [[ "$trimmed" != *=* ]]; then
            die "$CONFIG_FILE:$lineno: expected KEY=VALUE"
        fi
        key="$(trim "${trimmed%%=*}")"
        value="$(trim "${trimmed#*=}")"
        case "$value" in
            \"*\") value="${value#\"}"; value="${value%\"}" ;;
            \'*\') value="${value#\'}"; value="${value%\'}" ;;
        esac
        case "$key" in
            MODEL) CFG_MODEL="$value" ;;
            HOST) CFG_HOST="$value" ;;
            PORT) CFG_PORT="$value" ;;
            API_KEY_FILE) CFG_API_KEY_FILE="$value" ;;
            TLS_CERT) CFG_TLS_CERT="$value" ;;
            TLS_KEY) CFG_TLS_KEY="$value" ;;
            NGL) CFG_NGL="$value" ;;
            CTX) CFG_CTX="$value" ;;
            START_TIMEOUT) CFG_START_TIMEOUT="$value" ;;
            "") die "$CONFIG_FILE:$lineno: empty setting name" ;;
            *) die "$CONFIG_FILE:$lineno: unknown setting '$key' (supported: MODEL, HOST, PORT, API_KEY_FILE, TLS_CERT, TLS_KEY, NGL, CTX, START_TIMEOUT)" ;;
        esac
    done < "$CONFIG_FILE"
}

resolve_config_path() {
    local p="$1"
    [[ -n "$p" ]] || return 0
    case "$p" in
        "~") printf '%s' "$HOME" ;;
        "~/"*) printf '%s/%s' "$HOME" "${p#\~/}" ;;
        /*) printf '%s' "$p" ;;
        *) printf '%s/%s' "$ROOT" "$p" ;;
    esac
}

load_state_into_cfg() {
    local state_host="" state_port="" state_cert="" state_key=""
    {
        IFS= read -r state_host || true
        IFS= read -r state_port || true
        IFS= read -r state_cert || true
        IFS= read -r state_key || true
    } < "$STATE_FILE"
    CFG_HOST="$state_host"
    CFG_PORT="$state_port"
    CFG_TLS_CERT="$state_cert"
    CFG_TLS_KEY="$state_key"
}

configure() {
    # start/restart read the user config. status/stop prefer the snapshot of
    # the last successful start (so an edited config cannot misreport or
    # mis-identify the running server), falling back to the config if none.
    if [[ "$COMMAND" == "status" || "$COMMAND" == "stop" ]]; then
        if [[ -f "$STATE_FILE" ]]; then
            load_state_into_cfg
        else
            load_config
        fi
    elif [[ "$COMMAND" == "start" || "$COMMAND" == "restart" ]]; then
        load_config
    fi

    # Config/state values only; environment variables are ignored.
    HOST="${CFG_HOST:-127.0.0.1}"
    PORT="${CFG_PORT:-8080}"
    API_KEY_FILE="$(resolve_config_path "$CFG_API_KEY_FILE")"
    TLS_CERT="$(resolve_config_path "$CFG_TLS_CERT")"
    TLS_KEY="$(resolve_config_path "$CFG_TLS_KEY")"
    # Intel Macs (Iris/HD Graphics) abort in ggml-metal at load; set NGL=0
    # in scripts/llm-server.conf to run on CPU there.
    NGL="${CFG_NGL:-99}"
    CTX="${CFG_CTX:-4096}"
    START_TIMEOUT="${CFG_START_TIMEOUT:-120}"

    [[ "$PORT" =~ ^[0-9]+$ ]] || die "PORT must be a number: '$PORT'"
    [[ "$NGL" =~ ^[0-9]+$ ]] || die "NGL must be a non-negative integer: '$NGL'"
    [[ "$CTX" =~ ^[0-9]+$ && "$CTX" -gt 0 ]] || die "CTX must be a positive integer: '$CTX'"
    [[ "$START_TIMEOUT" =~ ^[0-9]+$ ]] || die "START_TIMEOUT must be a number of seconds: '$START_TIMEOUT'"
}

configure

SCHEME=http
if [[ -n "$TLS_CERT" ]]; then
    SCHEME=https
fi

# Address to probe locally: a wildcard bind is reached via loopback.
health_host() {
    case "$HOST" in
        0.0.0.0|localhost|127.*) echo "127.0.0.1" ;;
        ::|\[::\]|::1|\[::1\]) echo "[::1]" ;;
        *) echo "$HOST" ;;
    esac
}

HEALTH_HOST="$(health_host)"
HEALTH_URL="$SCHEME://$HEALTH_HOST:$PORT/health"
SERVER_URL="$SCHEME://$HEALTH_HOST:$PORT/v1"

# Only addresses that are definitely local count as loopback. Anything else
# (0.0.0.0, a LAN IP, an unrecognized host) must be authenticated and encrypted.
is_loopback_bind() {
    local addr
    local -a addrs=()
    IFS=',' read -r -a addrs <<< "$1"
    [[ ${#addrs[@]} -gt 0 ]] || return 1
    for addr in "${addrs[@]}"; do
        case "$addr" in
            localhost|127.*|::1|\[::1\]|*.sock) ;;
            *) return 1 ;;
        esac
    done
    return 0
}

# Echo the running server's PID if the PID file points at a live llama server
# for this checkout. A recycled PID from an unrelated process does not count
# as running. The port is intentionally not matched, so stop still works after
# llm-server.conf changes.
running_pid() {
    [[ -f "$PID_FILE" ]] || return 1
    local pid cmd
    pid="$(tr -dc '0-9' < "$PID_FILE" 2>/dev/null || true)"
    [[ -n "$pid" ]] || return 1
    kill -0 "$pid" 2>/dev/null || return 1
    cmd="$(ps -p "$pid" -o command= 2>/dev/null || true)"
    [[ "$cmd" == *llama* ]] || return 1
    [[ "$cmd" == *"$ROOT/models/"* ]] || return 1
    echo "$pid"
}

port_in_use() {
    if command -v lsof >/dev/null 2>&1; then
        lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1
        return $?
    fi
    if command -v ss >/dev/null 2>&1; then
        ss -ltn 2>/dev/null | awk -v p=":$PORT" '$4 ~ p"$" {found=1} END {exit !found}'
        return $?
    fi
    python3 - "$HEALTH_HOST" "$PORT" <<'PY'
import socket, sys
host, port = sys.argv[1].strip("[]"), int(sys.argv[2])
try:
    with socket.create_connection((host, port), 0.5):
        pass
except OSError:
    raise SystemExit(1)
PY
}

server_healthy() {
    curl -kfsS --max-time 2 "$HEALTH_URL" >/dev/null 2>&1
}

rotate_log_if_needed() {
    [[ -f "$LOG_FILE" ]] || return 0
    local size
    size="$(wc -c < "$LOG_FILE" | tr -d '[:space:]')"
    if (( size > LOG_MAX_BYTES )); then
        mv -f "$LOG_FILE" "$LOG_FILE.1"
    fi
}

last_model() {
    if [[ -f "$MODEL_FILE" ]]; then
        tr -d '[:space:]' < "$MODEL_FILE"
    fi
}

save_state() {
    {
        printf '%s\n' "$HOST"
        printf '%s\n' "$PORT"
        printf '%s\n' "$TLS_CERT"
        printf '%s\n' "$TLS_KEY"
    } > "$STATE_FILE"
}

cmd_start() {
    local model="${1:-}"
    if [[ -z "$model" ]]; then
        model="$CFG_MODEL"
    fi
    if [[ -z "$model" ]]; then
        model="$(last_model || true)"
    fi

    # TLS is all-or-nothing, even for a loopback bind.
    if [[ -n "$TLS_CERT" || -n "$TLS_KEY" ]]; then
        [[ -n "$TLS_CERT" && -n "$TLS_KEY" ]] || die "Set both TLS_CERT and TLS_KEY in scripts/llm-server.conf, or neither."
        [[ -r "$TLS_CERT" ]] || die "TLS certificate is not readable: $TLS_CERT"
        [[ -r "$TLS_KEY" ]] || die "TLS private key is not readable: $TLS_KEY"
    fi

    if ! is_loopback_bind "$HOST"; then
        [[ -n "$API_KEY_FILE" ]] || die "Non-loopback bind ($HOST) requires API_KEY_FILE in scripts/llm-server.conf (a file with one API key per line)."
        [[ -r "$API_KEY_FILE" ]] || die "API key file is not readable: $API_KEY_FILE"
        [[ -n "$TLS_CERT" ]] || die "Non-loopback bind ($HOST) requires HTTPS: set TLS_CERT and TLS_KEY in scripts/llm-server.conf."

        # Surface loose key-file permissions without blocking the happy path.
        local perms
        perms="$(stat -f '%Lp' "$API_KEY_FILE" 2>/dev/null || stat -c '%a' "$API_KEY_FILE" 2>/dev/null || true)"
        if [[ -n "$perms" ]] && (( 8#$perms & 077 )); then
            echo "Warning: API key file $API_KEY_FILE is group/world-accessible ($perms); chmod 600 it." >&2
        fi
    fi

    local resolved key gguf mmproj
    resolved="$(PYTHONPATH="$ROOT" python3 - "$model" <<'PY'
import sys
from sparky.config.llm_registry import llm_path, mmproj_path, resolve_llm_key

try:
    key = resolve_llm_key(sys.argv[1])
except KeyError as exc:
    print(exc.args[0], file=sys.stderr)
    raise SystemExit(2)

projector = mmproj_path(key)
print(key, llm_path(key), projector or "", sep="\t")
PY
)" || exit 1
    IFS=$'\t' read -r key gguf mmproj <<< "$resolved"

    [[ -n "$key" ]] || die "Could not resolve model key from '$model'."
    if [[ ! -f "$gguf" ]]; then
        echo "Error: model '$key' is not downloaded: $gguf" >&2
        echo "Download it with: python download_models.py --llm $key" >&2
        exit 1
    fi
    [[ -z "$mmproj" || -f "$mmproj" ]] || mmproj=""

    command -v llama >/dev/null 2>&1 || die "'llama' not found in PATH; install llama.cpp first."

    local existing_pid
    if existing_pid="$(running_pid)"; then
        echo "LLM server is already running (PID $existing_pid, model $(last_model || echo "unknown"))." >&2
        echo "Use '$0 restart [model]' to apply config changes or replace it." >&2
        exit 1
    fi
    if [[ -f "$PID_FILE" ]]; then
        rm -f "$PID_FILE"
    fi

    if port_in_use; then
        die "port $PORT is already in use by another process; stop it or set PORT in scripts/llm-server.conf."
    fi

    local -a ARGS=(
        serve
        -m "$gguf"
        --alias "$key"
        -ngl "$NGL"
        -c "$CTX"
        --host "$HOST"
        --port "$PORT"
        -rea off
    )
    if [[ -n "$mmproj" ]]; then
        ARGS+=(--mmproj "$mmproj")
    fi
    if [[ -n "$API_KEY_FILE" ]]; then
        # Only the path goes into argv; the key itself stays in the file.
        ARGS+=(--api-key-file "$API_KEY_FILE")
    fi
    if [[ -n "$TLS_CERT" && -n "$TLS_KEY" ]]; then
        ARGS+=(--ssl-cert-file "$TLS_CERT" --ssl-key-file "$TLS_KEY")
    fi

    mkdir -p "$LOG_DIR"
    rotate_log_if_needed
    printf '\n=== %s starting LLM server (model: %s) ===\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$key" >> "$LOG_FILE"

    local prev_model=""
    if [[ -f "$MODEL_FILE" ]]; then
        prev_model="$(last_model || true)"
    fi

    # The config file is the only source of settings: drop any exported
    # LLAMA_ARG_* vars so llama.cpp cannot pick them up from the shell either.
    local var
    for var in $(compgen -e); do
        case "$var" in
            LLAMA_ARG_*) unset "$var" ;;
        esac
    done

    nohup llama "${ARGS[@]}" >> "$LOG_FILE" 2>&1 < /dev/null &
    local pid=$!
    printf '%s\n' "$pid" > "$PID_FILE"
    rm -f "$MODEL_FILE"

    echo "Starting LLM server (model $key, PID $pid); waiting for $HEALTH_URL ..."
    local deadline=$(( $(date +%s) + START_TIMEOUT ))
    while true; do
        if ! kill -0 "$pid" 2>/dev/null; then
            rm -f "$PID_FILE"
            if [[ -n "$prev_model" ]]; then
                printf '%s\n' "$prev_model" > "$MODEL_FILE"
            fi
            echo "Error: LLM server exited during startup. Last log lines:" >&2
            tail -n 30 "$LOG_FILE" >&2 || true
            exit 1
        fi
        if server_healthy; then
            printf '%s\n' "$key" > "$MODEL_FILE"
            save_state
            echo "LLM server started: $SERVER_URL (model: $key, PID: $pid)"
            echo "Log: $LOG_FILE"
            return 0
        fi
        if (( $(date +%s) >= deadline )); then
            printf '%s\n' "$key" > "$MODEL_FILE"
            save_state
            echo "Error: LLM server did not become healthy within ${START_TIMEOUT}s (PID $pid is still running)." >&2
            echo "It may still be loading; check the log: $0 logs -f" >&2
            tail -n 15 "$LOG_FILE" >&2 || true
            exit 1
        fi
        sleep 1
    done
}

cmd_stop() {
    local pid
    if ! pid="$(running_pid)"; then
        if [[ -f "$PID_FILE" ]]; then
            rm -f "$PID_FILE"
            echo "LLM server is not running (removed stale PID file)."
        else
            echo "LLM server is not running."
        fi
        return 0
    fi

    kill -TERM "$pid" 2>/dev/null || true
    local i=0
    while kill -0 "$pid" 2>/dev/null && (( i < STOP_TIMEOUT )); do
        sleep 0.5
        i=$((i + 1))
    done
    if kill -0 "$pid" 2>/dev/null; then
        echo "Server did not stop after SIGTERM; sending SIGKILL." >&2
        kill -KILL "$pid" 2>/dev/null || true
        sleep 0.5
    fi
    if kill -0 "$pid" 2>/dev/null; then
        die "could not stop LLM server (PID $pid)."
    fi
    rm -f "$PID_FILE"
    echo "LLM server stopped (PID $pid)."
}

cmd_restart() {
    local model="${1:-}"
    cmd_stop
    cmd_start "$model"
}

cmd_status() {
    local pid
    if pid="$(running_pid)"; then
        local model="unknown"
        if [[ -f "$MODEL_FILE" ]]; then
            model="$(last_model)"
            [[ -n "$model" ]] || model="unknown"
        fi
        local health="unhealthy"
        if server_healthy; then
            health="healthy"
        fi
        echo "LLM server: running"
        echo "  PID:   $pid"
        echo "  Model: $model"
        echo "  URL:   $SERVER_URL"
        echo "  Health: $health"
        echo "  Log:   $LOG_FILE"
        return 0
    fi
    if [[ -f "$PID_FILE" ]]; then
        rm -f "$PID_FILE"
        echo "LLM server: not running (removed stale PID file)"
    else
        echo "LLM server: not running"
    fi
    return 3
}

cmd_logs() {
    mkdir -p "$LOG_DIR"
    local follow="${1:-}"
    case "$follow" in
        -f|--follow)
            touch "$LOG_FILE"
            tail -n 50 -F "$LOG_FILE"
            ;;
        "")
            if [[ ! -f "$LOG_FILE" ]]; then
                echo "No log file yet: $LOG_FILE"
                return 0
            fi
            tail -n 50 "$LOG_FILE"
            ;;
        *)
            die "unknown logs option: $follow (use -f to follow)"
            ;;
    esac
}

case "$COMMAND" in
    start) cmd_start "$@" ;;
    stop) cmd_stop "$@" ;;
    restart) cmd_restart "$@" ;;
    status) cmd_status "$@" ;;
    logs) cmd_logs "$@" ;;
    help|-h|--help) usage ;;
    *) echo "Error: unknown command: $COMMAND" >&2; usage >&2; exit 2 ;;
esac
