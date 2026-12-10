"""Incremental sentence splitting for streamed replies."""

import re

_BOUNDARY = re.compile(r"(?<=[.!?])\s+|\n+")


class SentenceBuffer:
    """Accumulate streamed text and emit complete sentences as they form."""

    def __init__(self):
        self._pending = ""

    def feed(self, chunk: str) -> list[str]:
        self._pending += chunk
        sentences = []
        while True:
            match = _BOUNDARY.search(self._pending)
            if match is None:
                break
            sentence = self._pending[: match.start()].strip()
            self._pending = self._pending[match.end() :]
            if sentence:
                sentences.append(sentence)
        return sentences

    def flush(self) -> str:
        sentence = self._pending.strip()
        self._pending = ""
        return sentence
