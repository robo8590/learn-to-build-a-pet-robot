"""Streamed conversational text responses from the LLM server."""

import logging
import re

from sparky.commands import is_time_command, is_weather_command
from sparky.config.settings import LLM_MAX_TOKENS
from sparky.llm.backends.remote_http import ProviderUnavailable
from sparky.llm.prompts import SYSTEM_PROMPT
from sparky.llm.sentences import SentenceBuffer
from sparky.time_context import spoken_time, time_context
from sparky.weather_context import weather_context

logger = logging.getLogger(__name__)

_FALLBACK_REPLY = (
    "Oops! My circuits got tangled for a second. Can you say that again?"
)
_SERVER_DOWN_REPLY = (
    "I can't reach my thinking server right now. "
    "Please check that it is running."
)
_WEATHER_DOWN_REPLY = "I can't check the weather right now. Please try again later."


def _local_reply(user_text):
    """Answer a time or weather question locally when the server is down.

    These answers stay out of conversation memory: a stored timestamp or
    forecast would go stale and confuse later turns.
    """
    if is_time_command(user_text):
        return f"It's {spoken_time()}."
    if is_weather_command(user_text):
        return weather_context() or _WEATHER_DOWN_REPLY
    return _SERVER_DOWN_REPLY


def _messages(user_text, conversation):
    # The server's chat template requires exactly one system message at the
    # start, so the clock and cached weather are folded into that prompt rather
    # than sent as extra system messages. Recomputed per turn: never stored.
    prompt = f"{SYSTEM_PROMPT}\n{time_context()}\n{weather_context()}"
    if conversation is None:
        return [
            {"role": "system", "content": prompt},
            {"role": "user", "content": user_text},
        ]
    messages = conversation.messages(system_prompt=prompt)
    messages.append({"role": "user", "content": user_text})
    return messages


def _clean(text):
    """Remove markdown symbols the model sometimes emits despite the prompt."""
    return re.sub(r"[\*\#\_`]", "", text).strip()


def stream_response(llm, user_text, conversation=None):
    """Yield complete sentences as the model streams a reply.

    When ``conversation`` is provided, its remembered turns are sent to the
    model before the new user text, and the completed exchange is appended to
    the history. A failed generation leaves the history untouched.
    """
    messages = _messages(user_text, conversation)
    buffer = SentenceBuffer()
    full_text = []
    emitted = False

    try:
        for chunk in llm.stream_chat(
            messages=messages,
            temperature=0.7,
            max_tokens=LLM_MAX_TOKENS,
        ):
            full_text.append(chunk)
            for sentence in buffer.feed(chunk):
                emitted = True
                yield _clean(sentence)
    except ProviderUnavailable as e:
        logger.warning("LLM Server Unavailable: %s", e)
        if not emitted:
            yield _local_reply(user_text)
        return
    except Exception:
        logger.exception("LLM Generation Error")
        if not emitted:
            yield _FALLBACK_REPLY
        return

    remainder = buffer.flush()
    if remainder:
        yield _clean(remainder)

    if conversation is not None:
        conversation.add_exchange(user_text, _clean("".join(full_text)))


def generate_response(llm, user_text, conversation=None):
    """Return the full reply, assembled from the streamed sentences."""
    return " ".join(stream_response(llm, user_text, conversation))
