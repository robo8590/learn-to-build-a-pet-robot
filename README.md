# Sparky — Family Companion & Tutor Robot

Sparky is an English-speaking family companion and tutor robot. Its primary users
are parents: it helps them teach their children and keeps a child learning while
a parent is busy. Speech is transcribed locally with `faster-whisper`, answered by
an OpenAI-compatible LLM server when it is available, and spoken back through
`piper-tts` with a robot voice effect. ASR, TTS, camera capture, and display stay
on the robot; only LLM requests cross the network. Without a server, Sparky still
runs: time and weather are answered locally and other questions get a friendly
error.

```text
microphone → faster-whisper → LLM server (HTTP) → Piper TTS → speaker
                                   ▲
camera ────── JPEG data URL ───────┘
```

Every chat prompt also carries the local time and a cached current-weather
line, so questions like "what should I do today?" can be answered with both in
mind. Weather is looked up with the device's public IP and reused for hours;
if the lookup fails, Sparky answers without it. When the LLM server is down,
that cached line is used to answer weather questions directly.

## Requirements

- Python 3.11+ (tested with 3.12.6)
- A microphone and speaker
- macOS on Apple Silicon, or 64-bit Linux (Raspberry Pi OS)
- An OpenAI-compatible LLM server (`llama.cpp`) — optional; without it Sparky
  runs in limited mode

## Quick start

1. Install the client dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -U pip
   pip install faster-whisper piper-tts sounddevice numpy opencv-python-headless
   ```

   On Linux or a Pi, install PortAudio first:

   ```bash
   sudo apt install -y libportaudio2
   ```

2. Install `llama.cpp`:

   ```bash
   curl -LsSf https://llama.app/install.sh | sh
   ```

3. Download the models:

   ```bash
   python download_models.py
   ```

4. For full answers, start the LLM server as a background service (optional —
   Sparky runs in limited mode without it):

   ```bash
   ./scripts/llm-server.sh start qwen35-2b
   ```

   It waits until the server reports healthy. Follow its output, inspect the
   state, or stop it with:

   ```bash
   ./scripts/llm-server.sh logs -f    # follows logs/llm-server.log
   ./scripts/llm-server.sh status
   ./scripts/llm-server.sh stop
   ```

   Machine-local settings (model, LAN/TLS, API-key path) live in
   `scripts/llm-server.conf` — copy `scripts/llm-server.conf.example` to
   start one. Then `./scripts/llm-server.sh start` needs no arguments or env
   vars (shell `LLAMA_ARG_*` exports are ignored).

5. Run Sparky:

   ```bash
   export ROBOT_REMOTE_URL=http://127.0.0.1:8080/v1
   export ROBOT_REMOTE_MODEL=qwen35-2b
   python offline_robot.py
   ```

   Sparky starts immediately. If the server is unreachable, time and weather
   are answered locally and other questions get a friendly error; restart after
   starting the server to enable full answers. Say **"Hey Sparky"** to wake it
   (a request can follow in the same sentence,
   e.g. "Hey Sparky, what's 2 + 2?"), then just talk — follow-ups need no wake
   phrase. Say **"sleep"**, **"stop"**, or **"bye"** to put it back to sleep
   (it also sleeps after 30 seconds of silence), or **"exit"**/**"quit"** to
   quit.

To run Sparky in the background and follow its logs:

```bash
mkdir -p logs
ROBOT_LOG_LEVEL=DEBUG nohup python -u offline_robot.py > logs/sparky-console.out 2>&1 &
tail -F logs/sparky.log
```

Logs are written to `logs/sparky.log` (rotated at 1 MiB × 3) as well as the
console. The default `INFO` level excludes conversation text; `DEBUG`
includes it, so only enable DEBUG for a debugging session. See
[`docs/SETUP.md`](docs/SETUP.md#logs-and-running-in-the-background).

## Verify the setup

Without a microphone, check the server's vision path:

```bash
python offline_robot.py --remote-model qwen35-2b --check-vision
```

## Raspberry Pi

The Pi runs the app locally and sends only LLM/VLM requests to a LAN server. See
[`docs/SETUP.md`](docs/SETUP.md#pi-5-client-with-a-lan-server) for API keys, TLS,
and CA setup.

## Documentation

- [`docs/README.md`](docs/README.md) — the robot in one page: pod, rover, arm
- [`docs/pod/README.md`](docs/pod/README.md) — the pod, to review
- [`docs/PROJECT_MISSION.md`](docs/PROJECT_MISSION.md) — what Sparky is for
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — design, deployment, hardware
- [`docs/SETUP.md`](docs/SETUP.md) — full setup, configuration, and troubleshooting
