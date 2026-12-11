"""OpenAI-compatible HTTP provider.

Supports non-streaming chat and vision plus SSE streaming. Startup readiness is
handled by ``sparky.llm.readiness``; retries remain a follow-up to be sequenced
from hands-on testing.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Iterator, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from sparky.config.runtime import RuntimeConfig, auth_headers, tls_context
from sparky.llm.backends.base import Capabilities, HealthStatus, LLMProvider

logger = logging.getLogger(__name__)

_ERROR_BODY_CHARS = 200


class ProviderError(RuntimeError):
    """Raised when the LLM server cannot complete a request."""


class ProviderUnavailable(ProviderError):
    """Raised when the server is unreachable or still loading its model."""


def _message_content(result: dict) -> str:
    try:
        content = result["choices"][0]["message"].get("content")
    except (KeyError, IndexError, TypeError) as exc:
        raise ProviderError("LLM server response did not contain a message.") from exc
    return (content or "").strip()


def _iter_sse_content(response) -> Iterator[str]:
    """Yield content deltas from an SSE response, stopping at ``[DONE]``."""
    for raw_line in response:
        line = raw_line.decode("utf-8", "replace").rstrip("\r\n")
        if not line or line.startswith(":"):
            continue
        if not line.startswith("data:"):
            continue
        data = line[len("data:") :].strip()
        if data == "[DONE]":
            return
        try:
            event = json.loads(data)
            delta = event["choices"][0]["delta"]
        except (json.JSONDecodeError, KeyError, IndexError, TypeError):
            continue
        if isinstance(delta, dict):
            content = delta.get("content")
            if content:
                yield content


class RemoteHTTPProvider(LLMProvider):
    name = "remote-http"
    capabilities = Capabilities(supports_vision=True, supports_streaming=True)

    def __init__(self, config: RuntimeConfig):
        self.config = config

    # -- transport ---------------------------------------------------------
    def _payload(
        self,
        messages,
        *,
        temperature: float,
        max_tokens: int,
        stream: bool,
        **kwargs,
    ) -> dict:
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream,
        }
        payload.update({key: value for key, value in kwargs.items() if value is not None})
        return payload

    def _open_completion(self, payload: dict):
        request = Request(
            f"{self.config.url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=auth_headers(self.config),
            method="POST",
        )
        started = time.monotonic()
        try:
            response = urlopen(
                request,
                timeout=self.config.timeout,
                context=tls_context(self.config),
            )
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:_ERROR_BODY_CHARS]
            error = ProviderUnavailable if exc.code == 503 else ProviderError
            raise error(
                f"LLM server returned HTTP {exc.code}: {detail}"
            ) from exc
        except URLError as exc:
            raise ProviderUnavailable(
                f"Could not reach the LLM server at {self.config.url}: {exc.reason}"
            ) from exc
        # Latency/status only — never the payload, headers, or response body.
        logger.debug(
            "POST /chat/completions -> %s in %.0fms",
            getattr(response, "status", "?"),
            (time.monotonic() - started) * 1000,
        )
        return response

    def _request(self, path: str, payload: Optional[dict] = None) -> dict:
        url = f"{self.config.url}{path}"
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        method = "GET" if payload is None else "POST"
        request = Request(url, data=data, headers=auth_headers(self.config), method=method)

        started = time.monotonic()
        status = "?"
        try:
            with urlopen(
                request,
                timeout=self.config.timeout,
                context=tls_context(self.config),
            ) as response:
                status = getattr(response, "status", "?")
                body = response.read().decode("utf-8")
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:_ERROR_BODY_CHARS]
            error = ProviderUnavailable if exc.code == 503 else ProviderError
            raise error(
                f"LLM server returned HTTP {exc.code}: {detail}"
            ) from exc
        except URLError as exc:
            raise ProviderUnavailable(
                f"Could not reach the LLM server at {self.config.url}: {exc.reason}"
            ) from exc

        logger.debug(
            "%s %s -> %s in %.0fms",
            method,
            path,
            status,
            (time.monotonic() - started) * 1000,
        )
        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise ProviderError("LLM server returned a non-JSON response.") from exc

    def _complete(
        self,
        messages,
        *,
        temperature: float,
        max_tokens: int,
        **kwargs,
    ) -> str:
        payload = self._payload(
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False,
            **kwargs,
        )
        return _message_content(self._request("/chat/completions", payload))

    def _stream_complete(
        self,
        messages,
        *,
        temperature: float,
        max_tokens: int,
        **kwargs,
    ) -> Iterator[str]:
        payload = self._payload(
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
            **kwargs,
        )
        response = self._open_completion(payload)
        with response:
            content_type = response.headers.get("Content-Type", "")
            if "application/json" in content_type:
                # Some servers ignore stream=true and return a normal reply.
                body = response.read().decode("utf-8")
                try:
                    result = json.loads(body)
                except json.JSONDecodeError as exc:
                    raise ProviderError(
                        "LLM server returned a non-JSON response."
                    ) from exc
                yield _message_content(result)
                return
            yield from _iter_sse_content(response)

    # -- LLMProvider interface --------------------------------------------
    def chat(self, messages, *, max_tokens: int, temperature: float = 0.7, **kwargs) -> str:
        return self._complete(
            messages, temperature=temperature, max_tokens=max_tokens, **kwargs
        )

    def stream_chat(
        self, messages, *, max_tokens: int, temperature: float = 0.7, **kwargs
    ) -> Iterator[str]:
        yield from self._stream_complete(
            messages, temperature=temperature, max_tokens=max_tokens, **kwargs
        )

    def vision_chat(
        self, messages, *, max_tokens: int, temperature: float = 0.25, **kwargs
    ) -> str:
        return self._complete(
            messages, temperature=temperature, max_tokens=max_tokens, **kwargs
        )

    def health(self) -> HealthStatus:
        try:
            self._request("/models")
        except ProviderError as exc:
            return HealthStatus(False, str(exc))
        return HealthStatus(True, "ok")
