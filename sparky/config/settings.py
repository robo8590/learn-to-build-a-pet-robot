"""Environment-driven runtime settings shared by Sparky modules."""

import os


def env_int(name: str, default: int) -> int:
    """Read an integer environment variable, falling back to a default."""
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


def env_float(name: str, default: float) -> float:
    """Read a float environment variable, falling back to a default."""
    try:
        return float(os.getenv(name, str(default)))
    except ValueError:
        return default


# Robot Voice Effect Profile:
#   - "cute_companion": pitch shift + subtle robot DSP (default, kid-friendly)
#   - "robot_droid": pitch shift + stronger robot DSP
#   - "natural": pure, unmodified Piper voice (no pitch shift, no DSP)
ROBOT_VOICE_STYLE = os.getenv("ROBOT_VOICE_STYLE", "cute_companion").strip().lower()

# Keep spoken replies short; see the latency targets in docs/ARCHITECTURE.md §12.
LLM_MAX_TOKENS = env_int("ROBOT_LLM_MAX_TOKENS", 96)

# In-memory conversation memory: number of recent user/assistant turns to keep
# so Sparky can refer back to earlier parts of the session. Nothing is saved.
LLM_MEMORY_MAX_TURNS = env_int("ROBOT_MEMORY_MAX_TURNS", 8)

# Vision replies (math step-by-step) need more room than casual chat.
VISION_MAX_TOKENS = env_int("ROBOT_VISION_MAX_TOKENS", 256)

# Wakeword ("Hey Sparky") is always on: Sparky ignores speech until it
# hears the wake phrase, then stays awake for follow-ups until a sleep
# word or this many seconds without a completed turn.
ROBOT_AWAKE_TIMEOUT_SEC = env_float("ROBOT_AWAKE_TIMEOUT_SEC", 30.0)

# Weather context: current conditions for the device's location are fetched
# with its public IP and cached for a few hours, then folded into the chat
# prompt alongside the clock so questions like "what should I do today?" can
# be answered sensibly. A failed lookup never blocks a turn.
WEATHER_CACHE_SEC = env_float("ROBOT_WEATHER_CACHE_SEC", 21600)
WEATHER_TIMEOUT = env_float("ROBOT_WEATHER_TIMEOUT", 10)
