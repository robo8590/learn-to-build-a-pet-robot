# Sparky Setup & Operations

Detailed installation, configuration, deployment, and troubleshooting. For
product intent see [`PROJECT_MISSION.md`](PROJECT_MISSION.md); for design and
hardware see [`ARCHITECTURE.md`](ARCHITECTURE.md).

For the shortest path to a running robot, use the [README](../README.md).

## Requirements

- Python 3.11+ (tested with 3.12.6)
- A microphone and speaker for the voice loop
- macOS on Apple Silicon, or 64-bit Linux (Raspberry Pi OS)
- An OpenAI-compatible LLM server: `llama.cpp` locally, or a reachable LAN host
  (optional — without it Sparky runs in limited mode)

## 1. Install the client dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip

pip install faster-whisper piper-tts sounddevice numpy opencv-python-headless
```

The robot face (`sparky/display/face.py`) uses GTK 4 + PyGObject + Cairo/Pango
to draw natively at the panel resolution, shows conversation state and
captions in a window thread, and disables itself when GTK or a display is
unavailable. On Debian/Raspberry Pi OS install the bindings first:

```bash
sudo apt install --no-install-recommends gir1.2-gtk-4.0 python3-gi-cairo python3-cairo
```

Preview it alone with `python -m sparky.display.face` on a machine with a
local Wayland or X11 session; it cycles through every state. Set
`ROBOT_DISPLAY=0` to run without a face.

On the Pi's 7" HDMI touchscreen the face runs fullscreen at native 1024x600
under a minimal Cage Wayland kiosk on tty7 (tty1 stays as a text console;
no X server or `ssh -Y` is needed):

```bash
sudo /home/nam/robot/scripts/kiosk/install-kiosk.sh   # idempotent
sudo systemctl restart sparky-face                    # restart Sparky on the LCD
sudo systemctl stop sparky-face                       # return to the text console
journalctl -u sparky-face -b --no-pager
```

The installer adds `cage`, `gir1.2-gtk-4.0`, `python3-gi-cairo`,
`python3-cairo`, `libwayland-egl1` and `libgl1-mesa-dri` (Mesa `v3d_dri.so`),
then installs `/etc/pam.d/cage` and
`/etc/systemd/system/sparky-face.service`. No `/boot/firmware/config.txt`
changes are needed — Pi 5 KMS + EDID already selects 1024x600. The service
sets `ROBOT_FACE_FULLSCREEN=1` (set it to `0` to force a window for debugging);
the face draws vector graphics and Pango text directly on a 1024x600 canvas
instead of scaling a smaller bitmap. The service uses `Restart=on-failure`, so
Sparky's voice `exit`/`quit` stops it until the next start; change to `always`
for unattended operation.

`sounddevice` bundles PortAudio on macOS. On Linux or a Pi, install it first:

```bash
sudo apt install -y libportaudio2
```

## 2. Install llama.cpp

```bash
curl -LsSf https://llama.app/install.sh | sh
llama --version
```

Homebrew also works if you prefer it:

```bash
brew install llama.cpp
```

## 3. Download the models

```bash
python download_models.py
```

This downloads the Whisper STT model, the default LLM and its vision projector
(mmproj), and the English Piper voice into `models/`.

The Pi only needs the client assets (Whisper + Piper). The LLM and mmproj belong
to the server. Use the downloader options to provision a specific machine:

```bash
python download_models.py                     # default set for this machine
python download_models.py --list-llms         # keys, sizes, download status
python download_models.py --llm qwen35-4b     # weights + mmproj
python download_models.py --mmproj qwen35-4b  # projector only
python download_models.py --llm all           # every registered model
```

| Asset | Client (Pi) | Server (Jetson/Mac/LAN) |
|---|---|---|
| Whisper STT | yes | yes (for the app) |
| Piper voice | yes | yes (for the app) |
| GGUF LLM | no | yes |
| mmproj projector | no | yes, for vision |

| Key | Model | Size | Notes |
|---|---|---|---|
| `qwen35-2b` *(default)* | Qwen3.5 2B Instruct | 1.28 GB | Best speed/quality balance; vision. |
| `gemma4-e2b` | Gemma 4 E2B IT (QAT) | 2.62 GB | Highest Pi-tier quality; vision. |
| `qwen35-4b` | Qwen3.5 4B Instruct | 2.74 GB | Best tutoring quality; vision. |
| `qwen25-1.5b` | Qwen2.5 1.5B Instruct | 1.00 GB | Fast, text-only. |
| `llama32-1b` | Llama 3.2 1B Instruct | 0.81 GB | Lowest latency, text-only. |

## 4. Start the LLM server

The server runs as a background service, logging to `logs/llm-server.log`:

```bash
./scripts/llm-server.sh start qwen35-2b
```

`start` launches `llama serve` detached and waits until `/health` responds.
Settings live in `scripts/llm-server.conf`, so no shell-profile exports are
needed or read:

```bash
cp scripts/llm-server.conf.example scripts/llm-server.conf   # once, then edit
./scripts/llm-server.sh start                # uses MODEL, HOST, PORT, TLS, ...
```

`scripts/llm-server.conf` is gitignored and machine-local. Keys are `MODEL`,
`HOST`, `PORT`, `API_KEY_FILE`, `TLS_CERT`, `TLS_KEY`, `NGL`, `CTX` and
`START_TIMEOUT`; relative paths resolve from the repo root, `#` comments and
blank lines are ignored, and values are parsed rather than sourced. The model
falls back to the last started model, then the registry default. Environment
variables (`LLAMA_ARG_*`, `LLM_START_TIMEOUT`, …) are ignored, and any exported
`LLAMA_ARG_*` vars are stripped before `llama` starts, so the config file is
the only source of server settings. A CLI model argument may still choose the
model for one invocation.

Manage the service with:

```bash
./scripts/llm-server.sh status      # running/stopped, PID, model, URL, health
./scripts/llm-server.sh logs -f     # follow logs/llm-server.log (tails by name)
./scripts/llm-server.sh restart     # re-read config; reuse model or pass a new one
./scripts/llm-server.sh stop
```

PID, last-used model and runtime state live in `logs/llm-server.pid`,
`logs/llm-server.model` and `logs/llm-server.state`; `status` and `stop` use the
saved state (so they still show the right URL and health after the config is
edited), falling back to `scripts/llm-server.conf` before the first start. The log
rotates to `llm-server.log.1` when a new start finds it over 5 MiB.

The script starts `llama serve` with:

- model key → GGUF + mmproj resolved from `sparky/config/llm_registry.py`
- alias set to the model key (`qwen35-2b`)
- defaults `127.0.0.1:8080`, `-ngl 99`, `-c 4096` (override via config)
- reasoning disabled (`-rea off`), so Qwen3.5 answers directly instead of
  spending the short spoken-reply budget on `reasoning_content`

Other registry models: `qwen35-4b`, `gemma4-e2b`, `qwen25-1.5b`, `llama32-1b`.

## 5. Run Sparky

In the first terminal:

```bash
export ROBOT_REMOTE_URL=http://127.0.0.1:8080/v1
export ROBOT_REMOTE_MODEL=qwen35-2b

python offline_robot.py
```

Sparky starts immediately, without waiting for the server. With the server up,
every question — including time and weather — is answered by the LLM. With no
server reachable, time questions are answered from the device clock, weather
questions from the cached local-weather line, and everything else gets a
friendly "can't reach my thinking server" message. Local microphone, speaker,
and wakeword handling keep working; failed turns are not added to memory.
Restart Sparky after starting the server so it can auto-detect the model and
resume full answers.

Say **"Hey Sparky"** to wake Sparky. A request in the same sentence works too
("Hey Sparky, what's 2 + 2?"), and a bare "Hey Sparky" gets a short spoken
"Hi! How can I help?" While awake, follow-ups need no wake phrase, until you
say **"sleep"**, **"stop"**, **"bye"**, or **"goodbye"** (back to sleep; the
process stays up) or 30 seconds pass without a completed turn. **"exit"** and
**"quit"** quit while awake. Speech heard while asleep is transcribed locally
but discarded — it never reaches the LLM server or conversation memory.

If exactly one model is advertised by the server, `ROBOT_REMOTE_MODEL` can be
omitted and Sparky will adopt that id. If the server cannot be queried, Sparky
uses the placeholder model `unavailable` and starts in limited mode. Diagnostic
probes such as `--check-vision` still fail fast.

## Logs and running in the background

Sparky logs to the console (stderr) and to `logs/sparky.log` in the project
directory at the same time. The file handler flushes every record and rotates
at 1 MiB with 3 backups (~4 MiB max), so it is safe to leave running and to
follow with `tail -F` (by name, so it survives rotation):

```bash
mkdir -p logs
nohup python -u offline_robot.py > logs/sparky-console.out 2>&1 &
tail -F logs/sparky.log
grep -E "WARNING|ERROR" logs/sparky.log   # failures only
```

- The default level is `INFO`: startup, listening state, server/model, and
  warnings/errors with tracebacks — **no conversation text**.
- `ROBOT_LOG_LEVEL=DEBUG` (or `--log-level DEBUG`) additionally logs the
  `You said: …` / `Robot: …` transcript lines plus per-request LLM
  latency/status and camera/open failures. Treat a DEBUG log file as
  containing spoken conversation; delete it when the debugging session ends.
- Secrets, prompts, and image/audio data are never logged at any level.
- `python -u` keeps any non-logger output (native libraries, the console
  redirect above) unbuffered; Sparky's own log lines flush either way.
- Override the location with `ROBOT_LOG_FILE` / `--log-file PATH` if the
  project directory is not writable.

## Verify without a microphone

```bash
# One tiny synthetic image through the server's vision path
python offline_robot.py --remote-model qwen35-2b --check-vision

# One camera photo, answer, speak, exit (needs camera permission)
python offline_robot.py --remote-model qwen35-2b --look "solve this math"
```

`--model KEY` is accepted as an alias for `--remote-model KEY`, but both now mean
the **server-side model id**, not a local file.

`--list-models` still lists the local download inventory (what is available under
`models/`); it does not query the server. Use `curl /v1/models` for the server's
ids.

## Deployments

### Standalone (Jetson or Mac)

Everything runs on one machine. The server binds to loopback, so HTTP is fine and
no API key is needed.

```text
Sparky app → 127.0.0.1:8080 → llama.cpp server
```

### Pi 5 client with a LAN server

On the LAN host, create an API-key file (one key per line; `#` starts a comment),
then put the LAN settings in `scripts/llm-server.conf`:

```bash
mkdir -p ~/.config/sparky
printf '%s\n' 'your-token' > ~/.config/sparky/llm-api-keys
chmod 600 ~/.config/sparky/llm-api-keys

cat >> scripts/llm-server.conf <<'EOF'
HOST=0.0.0.0
API_KEY_FILE=~/.config/sparky/llm-api-keys
TLS_CERT=/path/to/server.crt
TLS_KEY=/path/to/server.key
EOF
./scripts/llm-server.sh start qwen35-2b
```

`llama.cpp` must be built with OpenSSL support (`-DLLAMA_OPENSSL=ON`) for the
TLS flags to work. The launcher refuses a non-loopback bind unless it has a
readable key file and a PEM cert/key pair; only the key-file path is passed to
the server, so the key itself never appears in the process list. Environment
variables do not override these settings — edit the config and `restart`.

Then point the Pi at the server:

```bash
export ROBOT_REMOTE_URL=https://llm-host.local:8080/v1
export ROBOT_REMOTE_API_KEY=your-token
python offline_robot.py
```

A non-loopback URL requires **HTTPS and an API key**; Sparky fails fast
otherwise. The client key must match one line in the server's key file. For a
self-signed LAN certificate, copy the server's CA (or its self-signed leaf
certificate) to the client and point Sparky at it — no OS-level or Python-level
CA install is needed:

```bash
scp <user>@llm-host.local:/path/to/server-ca.pem ~/robot-ca.pem
export ROBOT_REMOTE_CA_FILE=~/robot-ca.pem    # or --remote-ca-file
```

Only the certificate is needed, never the private key. The file replaces the
default CA store for Sparky's LLM requests, so concatenate the system bundle if
other HTTPS traffic in the same process must keep working. Alternatively,
terminate TLS at a reverse proxy with a publicly trusted certificate. See
[`ARCHITECTURE.md` §10](ARCHITECTURE.md#10-privacy--security).

The Pi still downloads Whisper and Piper locally. It never loads the GGUF; the
GGUF and mmproj belong to the server.

## Configuration

Precedence is **CLI flag → environment variable → default**.

| Variable | CLI flag | Default | Meaning |
|---|---|---|---|
| `ROBOT_REMOTE_URL` | `--remote-url` | `http://127.0.0.1:8080/v1` | LLM server base URL |
| `ROBOT_REMOTE_MODEL` | `--remote-model` | auto-detect | Server-side model id |
| `ROBOT_REMOTE_API_KEY` | `--remote-api-key` | — | Bearer token |
| `ROBOT_REMOTE_TIMEOUT` | `--remote-timeout` | `60` | Request timeout (seconds) |
| `ROBOT_REMOTE_MAX_RETRIES` | `--remote-max-retries` | `2` | Retry count (reserved; retries are not implemented yet) |
| `ROBOT_REMOTE_VERIFY_TLS` | `--remote-verify-tls` / `--no-remote-verify-tls` | `true` | Verify TLS certificates |
| `ROBOT_REMOTE_CA_FILE` | `--remote-ca-file` | — | PEM CA bundle for the LLM server; ignored if verification is disabled |
| `ROBOT_LLM_MAX_TOKENS` | — | `96` | Spoken reply cap |
| `ROBOT_VISION_MAX_TOKENS` | — | `256` | Vision reply cap |
| `ROBOT_MEMORY_MAX_TURNS` | — | `8` | Conversation turns kept in RAM |
| `ROBOT_VOICE_STYLE` | — | `cute_companion` | Voice effect profile |
| `ROBOT_IMAGE_MAX_DIM` | — | `768` | Longest image side sent to the VLM |
| `ROBOT_IMAGE_JPEG_QUALITY` | — | `85` | JPEG quality for vision requests |
| `ROBOT_KEEP_CAPTURES` | — | `0` | Save captures under `captures/` for debugging |
| `ROBOT_CAMERA_INDEX` | — | `0` | OpenCV camera index |
| `ROBOT_CAMERA_BACKEND` | — | `auto` | `auto`, `picamera2`, or `opencv` |
| `ROBOT_LOG_LEVEL` | `--log-level` | `INFO` | Logging level (`DEBUG` also logs spoken transcript text) |
| `ROBOT_LOG_FILE` | `--log-file` | `logs/sparky.log` | Log file path; rotated at 1 MiB × 3 backups |
| `ROBOT_AWAKE_TIMEOUT_SEC` | — | `30` | Seconds without a completed turn before an awake Sparky goes back to sleep |
| `ROBOT_WEATHER_CACHE_SEC` | — | `21600` | Seconds to reuse the cached local-weather context (6 h) |
| `ROBOT_WEATHER_TIMEOUT` | — | `10` | Per-request timeout for IP geolocation and weather lookups |
| `ROBOT_REC_SILENCE_THRESHOLD` | — | `0.012` | RMS onset/endpoint threshold for recording (after `ROBOT_REC_GAIN`). The run script sets this authoritatively for the INMP441 |
| `ROBOT_REC_SILENCE_DURATION` | — | `1.0` | Seconds of trailing quiet that end a recording (the run script sets `1.0`) |
| `ROBOT_REC_GAIN` | — | `1.0` | Digital input gain applied to the left capture channel before VAD/Whisper. The run script sets `8` for the INMP441's −26 dBFS sensitivity |

Secrets come from the environment and are never logged.

### Voice style

```bash
ROBOT_VOICE_STYLE=robot_droid python offline_robot.py
```

| Style | Effect |
|---|---|
| `cute_companion` *(default)* | Pitch shift plus subtle robot resonance. |
| `robot_droid` | Pitch shift plus a stronger, more mechanical effect. |
| `natural` | Unmodified Piper voice, no pitch shift or DSP. |

### Conversation memory

Sparky remembers the most recent turns of the session, including "look and ..."
turns as short text questions and answers. Photos and image data are never
stored. Memory is RAM-only and cleared when the program exits. Set
`ROBOT_MEMORY_MAX_TURNS` to change the limit (default `8`).

### Weather context

Alongside the clock, Sparky folds a short line about the current weather at the
device's location into every chat prompt. It uses the device's public IP to find
the location, then Open-Meteo for current conditions. The result is cached for
`ROBOT_WEATHER_CACHE_SEC` seconds (6 hours by default), so ordinary turns make
no weather request. This helps with questions like **"How is the weather
today?"**, **"What activities should I do today?"**, or **"Give me a song"**
without any special command.

If the lookup fails, Sparky just answers without weather context — it never
fails a turn or stalls on repeated retries. The IP and weather data are never
logged, and nothing is stored to disk. Set `ROBOT_WEATHER_CACHE_SEC=86400` to
refresh only once a day.

### Camera (macOS only)

OpenCV needs camera permission before the **"look and ..."** feature works:

1. Open **System Settings → Privacy & Security → Camera**.
2. Enable access for your terminal app.
3. Quit and reopen the terminal.

Without permission, Sparky says *"I couldn't take a photo right now."*

## Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| `Could not reach the LLM server` | Sparky is in limited mode: only time and weather are answered locally. Start the server, check `curl http://127.0.0.1:8080/health`, and restart Sparky. |
| Sparky keeps saying it cannot reach its thinking server | The server is offline or its model is still loading. Check `./scripts/llm-server.sh logs` (or `logs/llm-server.log`) and `curl http://127.0.0.1:8080/health`, then restart Sparky. |
| `Configuration error: ... HTTPS` | A non-loopback URL requires HTTPS and an API key. |
| HTTP 404 / model not found | Check `curl /v1/models`; set `ROBOT_REMOTE_MODEL` to an id the server advertises, or use the script's alias. |
| Replies are empty (`Robot:` with no text) | The model spent `max_tokens` on reasoning. Launch the server with `-rea off` (the start script does this). |
| `--check-vision` fails | Server offline, model is text-only, or the mmproj is missing on the server. |
| `port 8080 already in use` | Stop the old server (`./scripts/llm-server.sh stop`) or change `PORT` in `scripts/llm-server.conf` and restart. |
| Server aborts at load with `GGML_ASSERT(buf_dst) failed` | Intel Macs with Iris/HD Graphics crash in `ggml-metal`. Set `NGL=0` in `scripts/llm-server.conf`, then `./scripts/llm-server.sh restart`. |
| `--list-models` shows "not downloaded" | That is local inventory; it does not mean the server lacks the model. |
| TLS certificate error | Set `ROBOT_REMOTE_CA_FILE` to the server's CA PEM (or self-signed leaf certificate), or use a reverse proxy with a trusted certificate. |
| No/empty `logs/sparky.log` in the background | Run from the project directory (or set `ROBOT_LOG_FILE`), check the directory is writable, and use `tail -F logs/sparky.log`. For detail, restart with `ROBOT_LOG_LEVEL=DEBUG` and `python -u`. |
| Sparky ignores me / does not answer | Sparky is asleep: start with "Hey Sparky". The log (INFO) says `No wakeword detected; ignoring utterance.` — check with `ROBOT_LOG_LEVEL=DEBUG` what Whisper heard. |
| Every recording is 15.300s / replies start ~5s after I stop | Recording is hitting the 15s cap instead of trailing silence (log warns `Recording hit the 15s cap`). Check the `Recorder config:` startup line, launch via `run-sparky.sh` (it sets the INMP441 recorder values authoritatively), and confirm the mic is wired as the left I2S channel — only the left channel is used, the googlevoicehat right slot carries impulse garbage. |
| Sparky can't hear me at all (empty transcripts) | Check the startup `Recorder config:` line for the effective threshold/gain, run via `run-sparky.sh`, and confirm speech is in the left channel (see above); with `ROBOT_LOG_LEVEL=DEBUG` Whisper VAD keeping no segments (`VAD filter removed` = everything) points at the capture channel/format, not the wakeword. |

## Quick reference

| Task | Command |
|---|---|
| Start server | `./scripts/llm-server.sh start qwen35-2b` |
| Stop server | `./scripts/llm-server.sh stop` |
| Server status / log | `./scripts/llm-server.sh status` / `./scripts/llm-server.sh logs -f` |
| Run voice loop | `ROBOT_REMOTE_MODEL=qwen35-2b python offline_robot.py` |
| One-shot vision | `python offline_robot.py --remote-model qwen35-2b --look "read this"` |
| Check server vision | `python offline_robot.py --remote-model qwen35-2b --check-vision` |
| List local assets | `python offline_robot.py --list-models` |
| List server models | `curl http://127.0.0.1:8080/v1/models` |
| Download models | `python download_models.py` |

Tested with: `faster-whisper 1.2.1`, `piper-tts 1.8.0`, `sounddevice 0.5.6`,
`numpy 2.5.4`, `opencv-python-headless 5.1.0`.
