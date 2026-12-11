"""Streamed conversational text responses from the LLM server."""

import logging
import re

from sparky.config.settings import LLM_MAX_TOKENS
from sparky.llm.backends.remote_http import ProviderUnavailable
from sparky.llm.prompts import SYSTEM_PROMPT
from sparky.llm.sentences import SentenceBuffer

logger = logging.getLogger(__name__)

_FALLBACK_REPLY = (
    "Oops! My circuits got tangled for a second. Can you say that again?"
)
_SERVER_DOWN_REPLY = (
    "I can't reach my thinking server right now. "
    "Please check that it is running."
)


def _messages(user_text, conversation):
    if conversation is None:
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
        ]
    messages = conversation.messages()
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
            yield _SERVER_DOWN_REPLY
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
