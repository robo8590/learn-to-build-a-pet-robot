"""Voice command parsing for Sparky."""

import re


def _clean_command(text: str) -> str:
    return re.sub(r"[^\w\s']", "", text or "").strip().casefold()


def is_exit_command(text: str) -> bool:
    """Return True when the whole utterance is an exit phrase.

    Uses whole-utterance matching so that ``"look and read this exit sign"``
    triggers vision instead of quitting the robot.
    """
    return _clean_command(text) in {"bye", "exit", "quit", "goodbye", "stop"}


def is_sleep_command(text: str) -> bool:
    """Return True when the whole utterance sends Sparky back to sleep.

    These phrases end the awake session without exiting the process;
    ``exit``/``quit`` remain the voice way to quit it.
    """
    return _clean_command(text) in {"sleep", "stop", "bye", "goodbye"}


_TIME_COMMANDS = {
    "what time is it",
    "what time is it now",
    "whats the time",
    "what is the time",
    "tell me the time",
    "do you know what time it is",
}


def is_time_command(text: str) -> bool:
    """Return True when the whole utterance asks for the current time."""
    return _clean_command(text).replace("'", "") in _TIME_COMMANDS


_WEATHER_COMMANDS = {
    "whats the weather",
    "whats the weather like",
    "what is the weather",
    "what is the weather like",
    "hows the weather",
    "how is the weather",
    "tell me the weather",
    "whats the temperature",
    "what is the temperature",
    "how hot is it",
    "how cold is it",
    "is it raining",
}


def is_weather_command(text: str) -> bool:
    """Return True when the whole utterance asks for the local weather."""
    return _clean_command(text).replace("'", "") in _WEATHER_COMMANDS


# Anchored wake phrase: optional greeting + "sparky", then any separator
# punctuation/space before the actual request.
WAKEWORD_RE = re.compile(
    r"^\s*(?:(?:hey|hi|okay|ok)[,.\s]+)?sparky\b[,.:!\s]*",
    re.IGNORECASE,
)


def parse_wakeword(text: str):
    """Return the request after a leading wake phrase, or ``None``.

    ``"Hey Sparky, what's 2 + 2?"`` -> ``"what's 2 + 2?"`` and a bare
    ``"Hey Sparky"`` -> ``""`` (wake only, no request yet). Utterances not
    starting with the wake phrase return ``None``. The remainder keeps its
    original casing for the LLM / look-command parsing.
    """
    match = WAKEWORD_RE.match(text or "")
    if not match:
        return None
    return (text or "")[match.end():].strip()


LOOK_RE = re.compile(
    r"""^\s*
    (?:(?:hey|hi|ok|okay)[, ]+)?
    (?:sparky[,\s]+)?
    (?:(?:can|could|would|will)\s+you\s+)?
    (?:please\s+)?
    (?:take\s+a\s+look|look)\b
    (?:
        (?:\s*(?:,|and)\s*|\s+at\s+(?:this|that)\b\s*(?:(?:,|and)\s*)?)
        (?P<instruction>.*)
      | \s*$
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)


def parse_look_command(text: str):
    """Return the task instruction when ``text`` is a "look and ..." request.

    Returns ``None`` when there is no look intent. The instruction may be empty
    (caller should default to describing the photo).
    """
    match = LOOK_RE.match(text or "")
    if not match:
        return None
    return (match.group("instruction") or "").strip()
