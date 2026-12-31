# Sparky Architecture

This document describes the current chosen solution to the mission defined in
[`PROJECT_MISSION.md`](PROJECT_MISSION.md): one codebase in which **every
deployment talks to an OpenAI-compatible LLM server over HTTP** when full
answers are available. On the Jetson that server runs on the same machine over
loopback; on the Pi it runs on a LAN or cloud host. Only the server URL, model
name, and credentials differ between deployments. The app itself contains no
in-process LLM. Without a reachable server, Sparky still runs: time and weather
questions are answered locally and everything else gets a friendly error.

Architecture, hardware, and models are means to the mission, not the mission
itself. Revise them when they no longer serve it. For installation and
operations, see [`SETUP.md`](SETUP.md).

This is a design document. The in-process LLM path has been removed; remaining
work is hardening and validation. Work proceeds from the current code and
hands-on (user-acceptance) testing: implement the happy path first, then update
this document only as real gaps surface.

## 1. Goals and Non-Goals

### Goals
- One inference code path: a single HTTP provider for all deployments.
- One test surface: contract tests against the HTTP API cover everything.
- ASR, TTS, camera capture, display, and real-time audio stay **local** on both
  deployments.
- The LLM server is a **first-class component** with its own build, version,
  health check, warm-up, restart policy, and logs.
- Responsive interaction: stream tokens, speak per sentence, keep the face
  animating during inference and server startup.
- New capabilities (piano, singing, stories, calls, movement) are pluggable
  skills.
- Family privacy: in-memory state only, no recordings by default, no content in
  logs.
- Parent-controlled access: per-child permissions, explicit and default-deny.

### Non-goals
- No in-process LLM (no `llama-cpp-python`) in the robot app.
- No AI HAT+ / Hailo backend.
- No per-device configuration profiles.
- No `local`/`remote` backend switch — all deployments use HTTP.
- No local-model fallback when the server is unavailable; time and weather come
  from local helpers, not a model.
- No cloud dependency by default.

> The `LLMProvider` interface remains as the extension seam. If an in-process
> provider is ever needed again, it can be added without changing callers.

### 1.1 Solution principles

These principles constrain the current solution; they are not the mission.

- **Privacy by default.** Prefer local processing. No voice, photos, or room data
  is stored by default; conversation memory is RAM-only. Neither client nor
  server logs content. Cloud use is explicit opt-in and documented as sending
  data off-device.
- **Safety first.** Child-appropriate content and language, with deterministic
  safeguards for calls and movement that do not depend on the LLM.
- **Parent-controlled.** Parents are the primary users and decide what each child
  may do. Permissions are explicit, per-child, and default-deny.
- **Responsive.** Waits are visible and intentional; the face keeps animating so
  inference or server startup never looks like a frozen robot.
- **Graceful degradation.** If the LLM server or network is unavailable, Sparky
  says so clearly and keeps safe local functions working. No substitute model is
  loaded.
- **Adaptable.** The architecture, target hardware, and model choices are
  revisable. Change them when a better approach serves the mission.

### 1.2 Users, roles, and permissions

- **Parent (primary operator).** Full command set: settings, content, skills,
  contacts, child permissions, and calls. Parents issue most commands.
- **Per-child profiles.** Each child has a parent-defined permission profile.
  The default is minimal or none; anything not explicitly granted to that child
  is unavailable.
- **Allowed child interactions** may include basic questions in limited areas,
  dancing, simple movement where supported, and — only if enabled — calling a
  parent or another approved family contact.
- **Example policy.** A parent may allow one child to call them while the parent
  is away. The call stays limited to an allowlist, encrypted, parent-configurable,
  and unrecorded.
- **Identity is a mechanism, not the policy.** Voice ID or face ID may select the
  active parent/child profile, but should be backed by an explicit fallback such
  as parent mode or a PIN. Store templates on-device only; never store raw audio
  or images.
- **Parent-only changes.** Only a parent can create, edit, or remove a child's
  permissions. Changes take effect immediately.
- **Deterministic enforcement.** Permission checks are enforced by the app, not
  delegated to the LLM.

### 1.3 Product behavior this architecture serves

**Personality and companion.** Warm, encouraging, playful, gentle, child-friendly,
and safe. English interaction. Spoken answers are short and natural to hear.

**Educational tutor for kids.**

- *Math mentorship*: break problems into fun, bite-sized steps; use storytelling,
  analogies, and quizzes suitable for children.
- *Music and piano guidance*: teach notes, rhythm, keys, and basic ear training;
  encourage practice with interactive games and positive feedback.
- *Singing*: pitch and rhythm feedback, call-and-response, and sing-along.
- *Reading*: read books and stories aloud with matching on-screen text.
- *General advice*: gentle life habits, curiosity prompts, and daily
  encouragement.
- The parent-facing mode can explain how to teach a concept; the child-facing
  mode gives age-appropriate guided help.

**Display and expression.** A small screen shows a robot face with emotions
(`idle`, `listening`, `thinking`, `waking`, `speaking`, `happy`, `encouraging`,
`curious`, `error`) and on-screen text for lessons, stories, lyrics, and captions.
The face animates continuously, hiding inference and server-startup latency and
making waits feel intentional.

**Vision ("look and ...").** One-shot photo understanding when the user says
"look and <task>", for example "look and solve this math" or "look and read
this". Camera capture is always local; vision inference runs inside the LLM
server (on-device on the Jetson, LAN/cloud on the Pi deployment). Photos are
processed in memory and are not saved by default.

**Family communication (planned).** Parents can allow a child to call an approved
family member. Calls require an allowlist, parental controls, and encrypted
transport; call audio is not stored. This is the only network-dependent function;
the rest of the AI stack can remain local.

**Physical mobility (optional, future).** Stationary first. If movement is added,
a small MCU handles low-level actuation while path planning runs on the main
computer. Perception acceleration for movement is a separate decision and is not
part of the current plan. The selected mobile platform, its parts, power, and body
are documented in [`README.md`](README.md).

## 2. Deployment Modes

### 2.1 Pi 5 client (LAN/cloud server)

```text
┌──────────────────────────── Raspberry Pi 5 ────────────────────────────┐
│  microphone ─► Whisper (local) ─► skill router ──────────────────┐     │
│                                                                  │     │
│  camera ─────► JPEG capture (local) ─────────────────────────────┤     │
│                                                                  ▼     │
│  display ◄──── face/text UI ◄──── response ◄──── HTTP client ───────────────► LAN / cloud
│                                                                  │     │      OpenAI-compatible
│  speaker ◄──── Piper + DSP (local) ◄──── sentence stream ◄───────┘     │      /v1/chat/completions
│                                                                        │
│  audio DSP (pitch/onset/AEC) — local, independent of the network       │
└────────────────────────────────────────────────────────────────────────┘
```

- Only LLM/VLM requests cross the network.
- No local model is loaded; a server outage yields local time/weather answers
  or a spoken error, never model inference.
- The server binds to a LAN address only when an API key and TLS are enabled;
  otherwise it binds to loopback.

### 2.2 Jetson Orin Nano Super (standalone, server on device)

```text
┌──────────────────────── Jetson Orin Nano Super ────────────────────────┐
│                                                                        │
│  ┌── llama.cpp server (127.0.0.1:8080, CUDA -ngl 99) ─────────────┐    │
│  │  GGUF model + mmproj projector; /health; warm-up                │    │
│  └───────────────────────────▲────────────────────────────────────┘    │
│                              │ loopback HTTP                           │
│  microphone ─► Whisper ─► skill router ─► HTTP client ─────────────────┘
│  camera ─────► JPEG ─────────────────────► VLM request (image_url)
│  speaker ◄──── Piper + DSP ◄──────────── streamed tokens
│  display ◄──── face/text UI
│  audio DSP (pitch/onset/AEC) — local
└────────────────────────────────────────────────────────────────────────┘
```

- Fully offline. The only "remote" call is to localhost.
- GPU offload is configured once on the server (`-ngl 99`); the Python app has
  no GPU flags and keeps its CPU cores free for audio and UI.

### 2.3 Target hardware and bill of materials

This is the current hardware choice, not a mission requirement.

| Role | Hardware | Local work | Remote work | Notes |
|---|---|---|---|---|
| Pi 5 client | Raspberry Pi 5, **8 GB recommended**; 4 GB only for OS Lite + no navigation | Whisper ASR, Piper TTS, camera, face/text display, audio DSP, navigation/motor control, local time/weather answers | LLM/VLM over HTTP to a LAN or cloud server | No local LLM and **no model fallback**; without the server, only time and weather are answered locally |
| Standalone brain | Jetson Orin Nano Super, 8 GB | Everything, including the local LLM server | None | Fully offline; llama.cpp server on `127.0.0.1` |

Shared requirements and decisions:

- **LLM server**: a version-pinned OpenAI-compatible HTTP server. `llama.cpp
  server` is the primary choice on the Jetson and for a local LAN server;
  Ollama is an optional dev/LAN convenience. The robot app contains **no
  in-process LLM**.
- **Storage**: 32 GB+ NVMe SSD via PCIe HAT, or USB 3.0 SSD. MicroSD only for
  bootstrap. The Pi needs local Whisper + Piper assets; the Jetson needs those
  **and** the server's GGUF model and mmproj projector.
- **Network (Pi deployment)**: wired Ethernet or strong Wi-Fi; the server is on
  the critical path. The server binds to loopback on the Jetson; any
  non-loopback bind requires an API key and TLS. For a self-signed LAN
  certificate, set `ROBOT_REMOTE_CA_FILE` on the client or terminate TLS at a
  reverse proxy. Ollama's auth is limited, so prefer llama.cpp server beyond
  loopback.
- **Cooling**: active cooling for sustained inference.
- **Audio**: a round four-microphone board (proposed: reSpeaker Flex XVF3800) in the
  pod, on USB. It also drives the single speaker, so that it can subtract the robot's own
  voice. Until it arrives, tests run on the desk with the INMP441 I2S microphone (left
  channel only: the right slot of the `snd_rpi_googlevoicehat_soundcard` overlay carries
  impulse garbage that must not be downmixed in) and the MAX98357A I²S amplifier. HDMI
  sound is not used ([sound](pod/details/sound.md)).
- **Cameras**: RGB-D depth camera on the display mast (USB3), later an RGB wrist
  camera on the arm (USB, on hold with it), on the Pi (picamera2/OpenCV fallbacks where
  applicable); exact depth-camera model is VERIFY before purchase.
- **Display**: HDMI or SPI/I²C screen for the face and teaching text. The mobile
  platform uses a Waveshare 7inch HDMI LCD (H) over micro-HDMI (1024×600).
  Its touch is not used. Its own speaker amp is not used. In the finished pod the 40-pin
  header carries only the UPS gauge and the servo adapter; the microphone and the
  amplifier hang on it for the desk tests only ([pod wiring](pod/details/wiring.md)).
- **Expansion**: the Pi owns the display mast's two STS3215 servos via
  the Waveshare Bus Servo Adapter (A) in `pod_base`, on its UART. An arm gets an adapter
  of its own, on USB; the SO-ARM101 is on hold ([arm](arm/README.md)). The
  ESP32-S3 is the chassis-only real-time layer (motors, odometry) reached
  over micro-ROS/USB — see [wheels and control](rover/details/drive.md).
- **Not used**: AI HAT+ / Hailo accelerators, per-device config profiles, an
  in-process LLM in the robot app, or a `local`/`remote` backend switch.

### 2.4 Memory budgets

**Pi 5 client (ASR/TTS local, LLM remote):**

| Component | Approx. RAM |
|---|---|
| Raspberry Pi OS Lite + system | 0.5–0.8 GB |
| Python + dependencies | 0.3–0.5 GB |
| Whisper tiny.en (int8) | ~0.3 GB |
| Piper voice + audio buffers | 0.15–0.2 GB |
| Face/UI (GTK 4 + Cairo) | 0.1–0.2 GB |
| Camera capture buffers | 0.1–0.2 GB |
| Audio DSP (pitch/AEC) | 0.1–0.2 GB |
| Headroom | 0.3–0.5 GB |
| **Typical total** | **~1.8–2.8 GB** |

Additions: navigation stack 0.3–0.8 GB; browser kiosk UI 0.3–0.5 GB; full
desktop 0.5–0.8 GB. Worst case approaches 4 GB, so 4 GB is viable only for the
minimal configuration (OS Lite, no navigation); 8 GB is recommended.

**Jetson Orin Nano Super (fully local, two processes):**

| Component | Approx. RAM |
|---|---|
| JetPack/Ubuntu + system | 1.0–1.5 GB |
| Whisper tiny.en (int8) | ~0.3 GB |
| Piper voice | ~0.15 GB |
| LLM **server** process, 4B Q4_K_M | 2.74 GB |
| Server KV cache (n_ctx 4096) | 0.4–0.6 GB |
| Vision projector (mmproj) | ~0.68 GB |
| App process + HTTP client | 0.2–0.4 GB |
| CUDA buffers + headroom | ~1 GB |
| **Typical total** | **~6.5–7 GB** |

### 2.5 Implementation stack

- **STT**: `faster-whisper` tiny.en with int8, run **locally** on both
  deployments (`base.en` optional for child-speech accuracy).
- **TTS**: `piper-tts` en_US-lessac-medium, run **locally** on both deployments,
  with pitch shift and robot DSP.
- **LLM**: an OpenAI-compatible HTTP server on every deployment. `llama.cpp
  server` runs on the Jetson over loopback with CUDA offload, and on the LAN
  server for the Pi. The robot app uses only an HTTP client.
- **Vision**: VLM plus mmproj projector loaded by the LLM server, so vision works
  identically in both deployments.
- **Audio I/O**: `sounddevice` + `numpy`; 16 kHz capture, 22.05 kHz playback.
- **Configuration**: only the LLM server URL, model name, and credentials differ
  between deployments. No device profiles and no backend switch in the app.

### 2.6 Model selection guidance

- Default to the smallest model that meets the current capability need.
- **Jetson server**: `qwen35-2b` by default; `qwen35-4b` for the best tutoring
  quality when its slower replies are acceptable. Both support vision via
  mmproj.
- **Pi 5**: no local language model. The server-side model is chosen on the
  server; the Pi only needs its name and endpoint.
- `download_models.py` provisions **client assets** (Whisper + Piper) and
  **server assets** (GGUF + mmproj). The Pi needs client assets only; the Jetson
  needs both, because it is both client and server.
- Keep spoken answers short; use the screen for detailed steps and stories.

## 3. Current Code Layout (as of this writing)

```text
offline_robot.py            entry point + main conversation loop
download_models.py          model downloader (Whisper, GGUF, mmproj, Piper)

sparky/
  asr/
    microphone.py           energy-based VAD recording (sounddevice)
    whisper.py              faster-whisper load + transcribe
  tts/
    speaker.py              Piper synthesis, robot DSP, playback
    voice.py                cached voice loading
    effects.py              pitch shift + robot DSP
    text.py                 text cleanup for speech
  llm/
    conversation.py         bounded in-memory conversation history
    text_llm.py             streamed sentence responses
    sentences.py            incremental sentence buffering
    vision_llm.py           VLM chat completion
    prompts.py              system prompts
  vision/
    camera.py               still capture (picamera2 / OpenCV)
    turn.py                 one-shot photo turn
    check.py                projector diagnostic
  config/
    settings.py             env-driven runtime settings
    paths.py                model paths
    llm_registry.py         GGUF/mmproj inventory for server provisioning
  commands.py               wakeword / sleep / exit / "look and ..." parsing
  cli.py                    argument parsing and model listing

tests/
  test_conversation.py      (mocks the LLMProvider interface)
  test_streaming.py         (SSE parsing, sentence buffering)
  test_vision.py
```

The app now talks to the HTTP provider described below; the local GGUF path is
gone.

## 4. Target Module Layout

New or substantially changed modules are marked with `*`.

```text
sparky/
  config/
    runtime.py          * resolved RuntimeConfig (CLI → env → default)
    settings.py           low-level env helpers and defaults
    paths.py              model paths
    llm_registry.py       * GGUF/mmproj inventory for server provisioning
  llm/
    backends/
      base.py           * LLMProvider interface + capabilities
      remote_http.py    * OpenAI-compatible HTTP client (only provider)
      factory.py        * builds the single provider from RuntimeConfig
    conversation.py       unchanged (text-only memory)
    prompts.py            updated for dual speech/screen output
    text_llm.py         * calls provider.chat / stream_chat
    vision_llm.py       * calls provider.vision_chat
    loader.py             removed after the vision gate passes (§14)
  display/              * face + text rendering thread
  skills/               * intent router, event bus, skill base class
  audio/                * low-latency capture, pitch/onset detection, AEC
  vision/                 camera / turn / check (calls provider)
  navigation/           * optional motor + planner (conditional)
  diagnostics.py        * --status doctor command (incl. server health)

scripts/
  llm-server.sh         * llama.cpp server service (start/stop/status/logs)
  sparky.service        * systemd unit example for the Jetson
```

## 5. Configuration

Resolved once at startup into a `RuntimeConfig`. Precedence:

**CLI flag → environment variable → built-in default.**

There is no backend switch and no device profile. Both deployments use the
same variables; only the URL, model name, and credentials differ. The
`ROBOT_REMOTE_*` prefix means "over HTTP": on the Jetson the server is on
loopback, so "remote" does not imply off-device.

### 5.1 Core settings

| Variable | Values | Default | Meaning |
|---|---|---|---|
| `ROBOT_REMOTE_URL` | URL | `http://127.0.0.1:8080/v1` | LLM server base URL |
| `ROBOT_REMOTE_MODEL` | string | — | Server-side model name |
| `ROBOT_REMOTE_API_KEY` | string | — | Bearer token (required for non-loopback) |
| `ROBOT_REMOTE_TIMEOUT` | seconds | `60` | Per-request timeout |
| `ROBOT_REMOTE_MAX_RETRIES` | int | `2` | Retries on transient failures |
| `ROBOT_REMOTE_VERIFY_TLS` | bool | `true` | TLS certificate verification |
| `ROBOT_REMOTE_CA_FILE` | path | — | PEM CA bundle for the LLM server (ignored when verification is disabled) |
| `ROBOT_LLM_MAX_TOKENS` | int | `96` | Spoken reply cap |
| `ROBOT_MEMORY_MAX_TURNS` | int | `8` | Conversation turns kept in RAM |
| `ROBOT_VISION_MAX_TOKENS` | int | `256` | Vision reply cap |
| `ROBOT_IMAGE_MAX_DIM` | int | `768` | Max image side sent to the VLM |
| `ROBOT_WEATHER_CACHE_SEC` | seconds | `21600` | How long the current-weather context is reused (6 h) |
| `ROBOT_WEATHER_TIMEOUT` | seconds | `10` | Per-request timeout for weather lookups |

If `ROBOT_REMOTE_MODEL` is unset and the server advertises exactly one model at
`/v1/models`, the client may adopt that id automatically. If the server cannot
be queried at startup, the robot uses the placeholder model `unavailable` so it
can start in limited mode; restart it once the server is up to auto-detect the
real model.

Removed from app config (they now belong to the server, §7):
`ROBOT_LLM_BACKEND`, `ROBOT_LLM_GPU_LAYERS`, `ROBOT_LLM_THREADS`.

### 5.2 Validation rules
- `ROBOT_REMOTE_MODEL` is required unless the client can auto-detect a single
  model from `/v1/models`.
- A non-loopback `ROBOT_REMOTE_URL` requires an API key and HTTPS. For a
  self-signed LAN certificate, set `ROBOT_REMOTE_CA_FILE` to the server's CA
  (or self-signed leaf certificate) PEM on the client; the app loads it
  directly into its TLS context, so no OS-level CA install is needed.
  Alternatively, terminate TLS at a reverse proxy. Ollama's auth is limited, so
  prefer llama.cpp server when binding beyond loopback.
- Secrets come from the environment and are never logged.
- Invalid values fail fast at startup with a clear message.

### 5.3 Client assets vs server assets
- **Pi client**: Whisper tiny.en + Piper voice only. The Pi never downloads or
  loads a GGUF model.
- **Jetson**: both sets — Whisper + Piper for the app, GGUF + mmproj for the
  on-device server.
- **Dedicated LAN server**: GGUF + mmproj only.
- `download_models.py` provisions whichever sets are needed; see §7.

## 6. LLM Provider

```python
# sparky/llm/backends/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterator

@dataclass(frozen=True)
class Capabilities:
    supports_vision: bool
    supports_streaming: bool

@dataclass(frozen=True)
class HealthStatus:
    ok: bool
    detail: str = ""

class LLMProvider(ABC):
    name: str
    capabilities: Capabilities

    @abstractmethod
    def chat(self, messages, *, max_tokens, temperature, **kwargs) -> str: ...

    @abstractmethod
    def stream_chat(self, messages, *, max_tokens, temperature, **kwargs) -> Iterator[str]: ...

    @abstractmethod
    def vision_chat(self, messages, *, max_tokens, temperature, **kwargs) -> str: ...

    @abstractmethod
    def health(self) -> HealthStatus: ...

    def close(self) -> None:
        return None
```

Messages use the OpenAI chat shape already produced by
`sparky/llm/conversation.py` and `sparky/llm/vision_llm.py`. Vision messages use
`{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,..."}}`.

### 6.1 RemoteHTTPProvider (the only provider)
- `POST {ROBOT_REMOTE_URL}/chat/completions` with `model`, `messages`,
  `max_tokens`, `temperature`, `stream`.
- Non-streaming: `choices[0].message.content`.
- Streaming: SSE `data: {...}` lines ending with `data: [DONE]`. The parser
  handles split multi-byte UTF-8, keep-alive comments, and `reasoning_content`
  fields. If a server ignores `stream=true`, fall back to a non-streaming
  request — this is a **transport** fallback, not a model fallback.
- Vision: same `image_url` data-URL messages as before.
- Auth: `Authorization: Bearer <key>` when configured.
- Retries transient errors (timeouts, 503 while loading, 5xx) with backoff;
  does not retry 4xx.
- Typed errors on final failure; no local model is ever loaded.

### 6.2 Factory
```python
def build_provider(config: RuntimeConfig) -> LLMProvider:
    return RemoteHTTPProvider(config)
```

## 7. LLM Server Provisioning & Lifecycle

This is a first-class component, not a detail of the app.

### 7.1 Primary server: llama.cpp server
- Build llama.cpp with `GGML_CUDA=on` on the Jetson; pin the commit/version.
- **Flag verification is mandatory**: server flags differ between llama.cpp
  versions. Confirm `--mmproj`, `--jinja`, `--parallel`, prompt-cache, and
  mmproj GPU placement against the pinned version before use.
- Example launch (Jetson; verify flags for your pinned version):
  ```bash
  llama-server \
    -m models/qwen3.5-4b-instruct.Q4_K_M.gguf \
    --mmproj models/qwen3.5-4b-mmproj-F16.gguf \
    --jinja -ngl 99 -c 4096 --parallel 1 \
    --host 127.0.0.1 --port 8080
  ```
- Tuning: context must cover `Conversation` + reply (align
  `Conversation.context_tokens` with `-c`); `--parallel 1` avoids batching
  overhead for a single robot client; enable prompt caching if the pinned
  version supports it; CUDA offload all layers.
- Do **not** bind to `0.0.0.0` on the Jetson. For a LAN server, require an API
  key and TLS.
- `scripts/llm-server.sh` reads only `scripts/llm-server.conf`
  (`scripts/llm-server.conf.example` documents `MODEL`, `HOST`, `PORT`,
  `API_KEY_FILE`, `TLS_CERT`, `TLS_KEY`, `NGL`, `CTX`, `START_TIMEOUT`);
  exported `LLAMA_ARG_*` vars are stripped and ignored. It refuses a
  non-loopback bind unless a readable API-key file and a PEM cert/key pair are
  supplied. The key file contains one key per line (`#` comments); only its
  path is passed to `--api-key-file`, so the secret never appears in argv. The
  client's `ROBOT_REMOTE_API_KEY` must match one line in that file. TLS
  requires building llama.cpp with `-DLLAMA_OPENSSL=ON`.

### 7.2 Optional server: Ollama
- Convenient for development and LAN use; its `/v1` API is compatible.
- Vision depends on the model and Modelfile setup; validate in contract tests.
- Ollama's authentication options are limited; do not expose it beyond a
  trusted network. Use llama.cpp server when API-key protection is required.
- Not the Jetson target.

### 7.3 Lifecycle
- **Startup**: launch via `scripts/llm-server.sh start` (a background service
  logging to `logs/llm-server.log`) or wrap it in a `systemd` unit with
  `Restart=on-failure`; start ordering before Sparky.
- **Readiness**: `llama.cpp server` returns 503 to `/health` while loading. The
  app polls with a bounded wait and shows a `waking` face state.
- **Warm-up**: send one tiny text completion (and one tiny image for vision)
  after startup so the first user turn is fast.
- **Cold start**: 4B + mmproj can take 10–30 s; budget for it in UX and SLOs.
- **Restarts**: if the server crashes, `systemd` restarts it; the app detects
  the outage and recovers without a model fallback.
- **Logs**: rotate server logs; disable request-content and prompt logging in
  both server and client (verify the pinned llama.cpp version's verbosity and
  prompt-log flags) so no voice text/images are persisted.
- **Version pinning**: record the llama.cpp commit and the GGUF/mmproj hashes
  in deployment docs.

## 8. Data Flows

### 8.1 Chat turn
1. `record_audio()` captures an utterance (local).
2. `transcribe_audio()` runs Whisper (local).
2b. Wakeword gate (always on, "Hey Sparky"): while asleep, only an
    utterance starting with the wake phrase is accepted (any request after
    it rides along in the same turn; a bare wake phrase gets a short ack);
    other speech is discarded locally and never sent to the LLM or added to
    memory. While awake, follow-ups need no wake phrase (the prefix is
    stripped if present) until a sleep word (`sleep`/`stop`/`bye`/`goodbye`)
    or `ROBOT_AWAKE_TIMEOUT_SEC` (default 30 s) of silence puts Sparky back
    to sleep; `exit`/`quit` still quit the process. The v1
    detector is the Whisper transcript itself; a streaming openWakeWord
    model is the planned upgrade behind the same awake/asleep state.
3. The skill router classifies the text (chat, math, piano, story, call, ...).
   Time and weather questions are not short-circuited: when the server is
   available they are answered by the LLM like any other turn.
4. The active skill calls `provider.stream_chat(...)` (HTTP to local or remote
   server). A fresh local date/time line and a cached line with the current
   weather at the device's location are folded into the single chat system
   prompt every turn, so the model can answer clock-, weather-, and
   "what should I do today?" questions; neither is stored in memory. Weather is
   fetched using the device's public IP and reused for
   `ROBOT_WEATHER_CACHE_SEC` seconds; a failed lookup keeps the last line (or
   omits it) and never fails the turn. The server's template requires exactly
   one system message at the start.
   If the server is unavailable, the turn is answered locally: time from the
   device clock, weather from the cached line, and everything else with a
   friendly error. Local answers are not added to memory.
5. Tokens are buffered into sentences; each sentence goes to `speak()` and the
   text panel; the face shows `speaking`.
6. The exchange is appended to the in-memory `Conversation`.

### 8.2 Vision turn ("look and ...")
1. Router matches the look intent; `capture_jpeg()` runs locally.
2. The image becomes a base64 data URL.
3. `provider.vision_chat(...)` sends it to the server (same code on both
   deployments).
4. The answer is spoken and rendered on screen; only a short text summary is
   remembered (never image bytes).

### 8.3 Face state machine
```text
idle ──speech detected──► listening ──utterance done──► thinking
  ▲                                                         │
  │                                                 first sentence
  │                                                         ▼
  └──────── reply finished ◄──────── speaking ◄─────────────┘

thinking ──(server still loading)──► waking ──(ready)──► thinking
```
`waking` is a substate of `thinking`: while the server loads, the face shows
waking; it returns to thinking once the first tokens are requested. A call or
error moves to `error`/`thinking`. The face thread runs independently so
animation never blocks inference.

### 8.4 Real-time audio (piano, singing, calls)
- Lives in `sparky/audio/` and runs regardless of LLM state.
- Pitch/onset detection and echo cancellation are CPU DSP, local on both
  deployments, and never sent to the remote brain for timing-critical feedback.

## 9. Failure Handling & Degraded Mode

| Failure | Behavior |
|---|---|
| Server unreachable at startup | Start immediately in limited mode; log a warning; local ASR/TTS/wakeword and time/weather still work. Restart after the server is up to auto-detect its model |
| Server unreachable during a turn | Time and weather answered locally; every other question gets a friendly error; the turn is not added to memory |
| Server returns 503 (loading) | Treat as unavailable for this turn: local time/weather answer or friendly error |
| Server returns 4xx | Do not retry; log status only (no content); friendly message |
| Request timeout | Abort; friendly message; keep local UI/audio alive |
| Stream interrupted | Try a non-streaming request for the same turn (transport fallback only) |
| Vision unsupported by server | Speak "I can't see right now"; take no photo |
| Network drops mid-call | End call gracefully; return to idle |
| Local ASR/TTS failure | Report the specific failure; stay in the loop |

No local model is loaded. Local ASR/TTS/display/audio continue to work during
an outage.

## 10. Privacy & Security

- The server binds to loopback by default; non-loopback requires an API key and
  TLS with certificate verification.
- For a self-signed LAN certificate, set `ROBOT_REMOTE_CA_FILE` on the client
  (or terminate TLS at a reverse proxy). The CA file is a public path, not a
  secret, and replaces the default trust store only for LLM requests.
  Ollama's auth is limited; prefer llama.cpp server for any non-loopback bind.
- **Offline-first.** The Jetson runs fully offline. The Pi keeps ASR, TTS,
  camera capture, display, and audio DSP local and sends only LLM/VLM requests.
  A LAN server is the recommended remote target; cloud is opt-in and documented
  as sending audio/photo data off-device.
- No voice, photos, or room data is stored by default.
- Weather context sends the device's public IP to an IP-geolocation service and
  the resulting coordinates to a weather API. The IP, coordinates, and fetched
  data are held only in RAM and are never logged; a failed lookup simply omits
  the context rather than failing the turn.
- **Neither client nor server logs message content, images, or audio at the
  default level.** Log only latency, status codes, backend/server name, and
  model name. The one exception is an explicitly enabled `DEBUG` log, which
  includes the spoken transcript lines (`You said: …` / `Robot: …`) for
  diagnosing a session; such a file must be treated as containing conversation
  and deleted afterwards. Prompts, images, audio, and secrets are never logged
  at any level.
- Secrets come from the environment and are never printed.
- Conversation memory is RAM-only and cleared on exit.
- Calls use an allowlist, parental controls, encryption, and no recording.
- Content shown to children is filtered server-side and/or locally.

## 11. Testing Strategy

- **Unit**: config resolution precedence and validation, provider factory,
  sentence splitting, face transitions, startup readiness states.
- **Remote client (mock HTTP server, runs in CI)**: success, streaming, 401,
  500, 503-then-success, connection-refused-then-success, timeout, malformed
  SSE, split multi-byte tokens, `reasoning_content`, `[DONE]`, `/v1/models`
  parsing, and non-streaming fallback. Assert no content is logged at INFO
  (transcripts appear only at DEBUG).
- **Existing tests**: `test_conversation.py` / `test_vision.py` mock the
  `LLMProvider` interface.
- **Real contract test (manual/nightly, on the Jetson)**: run against a pinned
  llama.cpp server with the real GGUF + mmproj; verify chat, streaming, and a
  real image; this is the vision gate (§14).
- **Compatibility**: Ollama optional; vLLM/cloud if available.
- **Hardware smoke**: Pi 5 (ASR/TTS, memory, network failure, HTTP overhead)
  and Jetson (server build, 4B tokens/s, `--check-vision`).
- Pin the llama.cpp version used for contract tests.

### Compatibility matrix (target)

| Server | Chat | Streaming | Vision | Notes |
|---|---|---|---|---|
| llama.cpp server | yes | yes | must validate | Primary; same GGUF + mmproj; `/health` |
| Ollama | yes | yes | model-dependent | Optional dev/LAN; Modelfile for vision |
| vLLM | yes | yes | model-dependent | OpenAI-compatible |
| Cloud (OpenAI-style) | yes | yes | model-dependent | Opt-in only; TLS required |

## 12. Performance SLOs

| Metric | Pi 5 client | Jetson standalone |
|---|---|---|
| ASR (3 s utterance) | ≤ ~1 s | ≤ ~1 s |
| Server cold readiness | n/a (remote) | ≤ ~30 s |
| LLM time-to-first-token | server-dependent; LAN target ≤ ~1 s | ≤ ~0.5 s |
| Time-to-first-audio | ≤ ~3 s on LAN | ≤ ~2 s |
| TTS start | ≤ ~500 ms | ≤ ~500 ms |
| Vision turnaround | ≤ ~8 s on LAN | ≤ ~15 s |
| 4B decode | server-dependent | ~20–30 tok/s |

Time-to-first-audio is measured from the end of the user's utterance and
includes ASR. LAN figures assume a server at least as fast as the Jetson;
record the actual server class with results. HTTP/SSE overhead (including
base64 image payloads) is **measured** against the in-process baseline, not
assumed negligible.

On both deployments, stream tokens and speak per sentence; cap spoken replies at
roughly 64–96 tokens and put longer explanations on the screen. Benchmark every
change on the target board, not only on the development Mac.

## 13. Diagnostics

`offline_robot.py --status` reports in one screen:
- effective config (URL, model, timeouts) with secrets redacted,
- server health and model/vision capability,
- mic/camera availability,
- last known latency numbers.

`--list-models` queries `/v1/models` and accepts the OpenAI shape
`{"data": [{"id": ...}]}`; if the server is offline it reports that instead of
failing.

`--check-vision` is an HTTP probe: POST a tiny in-memory image and report one
of three outcomes — server unavailable (including model-load errors) / vision
unsupported by server / vision OK (with model name).

## 14. Migration Plan (gated)

The local in-process path has been removed. The sequence below records how the
migration was staged:

1. Documentation and baseline (this doc, mission, task list, tests).
2. `RuntimeConfig` and settings; no backend switch.
3. `LLMProvider` + factory.
4. Add `RemoteHTTPProvider` **alongside** the current local path.
5. Build and launch a pinned llama.cpp server on the Jetson.
6. **GATE**: prove chat, streaming, and **vision** against that server with the
   real GGUF + mmproj. If vision fails, keep the local path and revisit the
   server choice before deleting anything.
7. Wire callers behind the provider; rewrite existing test mocks.
8. Harden the server lifecycle (systemd, readiness, warm-up, tuning,
   version pin).
9. Remove `LocalGGUFProvider`, `llama-cpp-python`, and the in-process loader
   code (done; the legacy settings and local benchmark script went with it).
10. Validate on Pi and Jetson; update docs.
11. Add skills (piano, singing, stories, calls) behind the router.
12. Optional navigation.
