"""Conversational text responses from the local LLM."""

import re

from sparky.config.settings import LLM_MAX_TOKENS
from sparky.llm.prompts import SYSTEM_PROMPT


def generate_response(llm, user_text, conversation=None):
    """Generate a reply, optionally using and updating a Conversation.

    When ``conversation`` is provided, its remembered turns are sent to the
    model before the new user text, and the resulting exchange is appended to
    the history. A failed generation leaves the history untouched.
    """
    try:
        if conversation is None:
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text},
            ]
        else:
            messages = conversation.messages()
            messages.append({"role": "user", "content": user_text})

        raw_text = llm.chat(
            messages=messages,
            temperature=0.7,
            max_tokens=LLM_MAX_TOKENS,
        ).strip()
        # Clean markdown asterisks or quotes for clean speech
        cleaned_text = re.sub(r"[\*\#\_`]", "", raw_text)
        if conversation is not None:
            conversation.add_exchange(user_text, cleaned_text)
        return cleaned_text
    except Exception as e:
        print(f"LLM Generation Error: {e}")
        return "Oops! My circuits got tangled for a second. Can you say that again?"
