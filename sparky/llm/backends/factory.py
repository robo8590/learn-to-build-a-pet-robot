"""Build the single LLM provider from :class:`RuntimeConfig`."""

from __future__ import annotations

import logging
from typing import Any, Optional, Tuple

from sparky.config.runtime import (
    DEFAULT_MODEL_READY_TIMEOUT,
    RuntimeConfig,
    resolve_runtime_config,
)
from sparky.llm.backends.base import LLMProvider
from sparky.llm.backends.remote_http import RemoteHTTPProvider
from sparky.llm.readiness import ServerNotReady, wait_for_server

logger = logging.getLogger(__name__)


def build_provider(config: RuntimeConfig) -> LLMProvider:
    return RemoteHTTPProvider(config)


def initialize_llm(
    args: Any = None, *, wait: bool = True, fallback_model: Optional[str] = None
) -> Tuple[LLMProvider, bool]:
    """Resolve runtime config and return ``(provider, vision_enabled)``.

    By default this waits briefly for the server to finish loading, so the first
    conversation turn does not race a cold start. Diagnostic probes pass
    ``wait=False`` to fail fast. ``fallback_model`` lets startup continue when
    the server cannot be queried for its model; the per-turn fallback then
    handles time, weather, and error replies.

    Kept under the old ``initialize_llm`` name so existing imports and test
    patches do not change. Vision support is assumed for the happy path and
    confirmed by ``--check-vision``.
    """
    config = resolve_runtime_config(
        args,
        ready_timeout=DEFAULT_MODEL_READY_TIMEOUT if wait else 0.0,
        fallback_model=fallback_model,
    )
    provider = build_provider(config)
    logger.info("Using LLM server %s (model: %s)", config.url, config.model)

    if wait:
        status = wait_for_server(provider)
        if not status.ok:
            raise ServerNotReady(config.url, status.detail)

    return provider, provider.capabilities.supports_vision
