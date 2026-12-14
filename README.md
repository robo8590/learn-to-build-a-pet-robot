# Sparky — Family Companion & Tutor Robot

Sparky is an English-speaking family companion and tutor robot. Its primary users
are parents: it helps them teach their children and keeps a child learning while
a parent is busy. Speech is transcribed locally with `faster-whisper`, answered by
an OpenAI-compatible LLM server, and spoken back through `piper-tts` with a robot
voice effect. ASR, TTS, camera capture, and display stay on the robot; only LLM
requests cross the network.

```text
microphone → faster-whisper → LLM server (HTTP) → Piper TTS → speaker
                                   ▲
camera ────── JPEG data URL ───────┘
```

Every chat prompt also carries the local time and a cached current-weather
line, so questions like "what should I do today?" can be answered with both in
mind. Weather is looked up with the device's public IP and reused for hours;
if the lookup fails, Sparky answers without it.

## Requirements

- Python 3.11+ (tested with 3.12.6)
- A microphone and speaker
- macOS on Apple Silicon, or 64-bit Linux (Raspberry Pi OS)
- An OpenAI-compatible LLM server (`llama.cpp`)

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

4. Start the LLM server in a separate terminal:

   ```bash
   ./scripts/start-llm-server.sh qwen35-2b
   ```

   Wait until it reports healthy:

   ```bash
   curl -s http://127.0.0.1:8080/health
   ```

5. Run Sparky:

   ```bash
   export ROBOT_REMOTE_URL=http://127.0.0.1:8080/v1
   export ROBOT_REMOTE_MODEL=qwen35-2b
   python offline_robot.py
   ```

   Sparky waits up to 30 seconds for the server to become healthy, then starts.
   Say **"Hey Sparky"** to wake it (a request can follow in the same sentence,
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

- [`docs/PROJECT_MISSION.md`](docs/PROJECT_MISSION.md) — what Sparky is for
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — design, deployment, hardware
- [`docs/SETUP.md`](docs/SETUP.md) — full setup, configuration, and troubleshooting
