"""Bounded startup wait for the LLM server.

The server can take tens of seconds to load a model and its vision projector.
Sparky polls ``/v1/models`` through the provider's ``health`` check so the first
user turn does not fail against a server that is still waking up.
"""

from __future__ import annotations

import time

from sparky.llm.backends.base import HealthStatus, LLMProvider

DEFAULT_READY_TIMEOUT = 30.0
DEFAULT_POLL_INTERVAL = 0.5


class ServerNotReady(RuntimeError):
    """Raised when the LLM server does not become healthy within the wait."""

    def __init__(self, url: str, detail: str = ""):
        self.url = url
        self.detail = detail
        message = f"LLM server at {url} is not ready"
        if detail:
            message = f"{message}: {detail}"
        super().__init__(message)


def wait_for_server(
    provider: LLMProvider,
    *,
    timeout: float = DEFAULT_READY_TIMEOUT,
    interval: float = DEFAULT_POLL_INTERVAL,
    clock=time.monotonic,
    sleep=time.sleep,
) -> HealthStatus:
    """Poll ``provider.health()`` until it succeeds or ``timeout`` elapses.

    Returns the last health status. Callers decide whether an unhealthy result
    is fatal; ``initialize_llm`` turns it into ``ServerNotReady``.
    """
    status = provider.health()
    if status.ok:
        return status

    print(f"Waiting up to {timeout:.0f}s for the LLM server to become ready...")
    deadline = clock() + timeout
    while clock() < deadline:
        sleep(min(interval, max(0.0, deadline - clock())))
        status = provider.health()
        if status.ok:
            print("LLM server is ready.")
            return status
    return status
