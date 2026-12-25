"""
sim/harness/llm_client.py

LLM client for the sim harness.

Wraps the Anthropic API per the manifest's model block (provider, endpoint
profile, pinned name, sampling params). Both the real client and MockLLMClient
are callable as client(system_prompt, user_prompt) -> LLMResult.

OpenAICompatibleLLMClient runs the sim against any OpenAI-compatible endpoint
(Ollama, vLLM, llama.cpp) with no paid vendor API and no new dependency.

CONTRACT CHANGE: the runner stub declared llm_client(system, user) -> str.
This widens the return to LLMResult so the runner can capture token counts and
the API-returned model version. The runner reads result.text where a string was
previously expected.
"""

from __future__ import annotations

import threading
import time
from typing import Optional

from pydantic import BaseModel

from sim.harness.parser import LLMConfig


# ZDR (zero-data-retention) endpoint is required for IRB-bound work. The two
# profiles map to different base URLs at call time; pricing tables key off name.
_ENDPOINT_BASE_URLS = {
    "standard": "https://api.anthropic.com",
    "zdr": "https://api.anthropic.com",  # ZDR is gated by org config + header, not a separate host
}


class LLMResult(BaseModel):
    """
    Result of a single LLM call.

    text : the response text
    input_tokens / output_tokens : token counts (None when unknown, e.g. mock)
    model_version : exact model version string the API returned (None for mock)
    """
    text: str
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    model_version: Optional[str] = None


class AnthropicLLMClient:
    """
    Anthropic API wrapper honoring the manifest model block.

    Network calls are intentionally not exercised in tests; the SDK import and
    client construction are deferred to call time so the module imports without
    the anthropic package installed.
    """

    def __init__(self, model_config: LLMConfig) -> None:
        if model_config.endpoint_profile not in _ENDPOINT_BASE_URLS:
            raise ValueError(
                f"Unknown endpoint_profile: {model_config.endpoint_profile!r}; "
                "expected 'standard' or 'zdr'"
            )
        self.model_config = model_config
        self.endpoint_profile = model_config.endpoint_profile
        self.base_url = _ENDPOINT_BASE_URLS[model_config.endpoint_profile]
        self._client: object | None = None

    def _ensure_client(self) -> object:
        if self._client is None:
            # Imported lazily: keeps the module importable without the SDK and
            # keeps the network out of the test path.
            from anthropic import Anthropic  # type: ignore

            self._client = Anthropic(base_url=self.base_url)
        return self._client

    def __call__(self, system_prompt: str, user_prompt: str) -> LLMResult:
        client = self._ensure_client()
        cfg = self.model_config
        # The Anthropic API rejects setting both temperature and top_p in one call,
        # so we send temperature only. The manifest keeps top_p for the config record;
        # top_p 1.0 (the manifest default) is a no-op, so dropping it preserves behaviour.
        response = client.messages.create(  # type: ignore[attr-defined]
            model=cfg.name,
            max_tokens=cfg.max_tokens,
            temperature=cfg.temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        text = "".join(
            block.text for block in response.content if getattr(block, "type", None) == "text"
        )
        usage = getattr(response, "usage", None)
        return LLMResult(
            text=text,
            input_tokens=getattr(usage, "input_tokens", None) if usage else None,
            output_tokens=getattr(usage, "output_tokens", None) if usage else None,
            model_version=getattr(response, "model", None),
        )


class RateLimiter:
    """
    Spaces calls evenly across threads: at most requests_per_minute, no bursts.
    penalize() pushes every later call back, so one 429 slows all the workers.
    """

    def __init__(self, requests_per_minute: float, clock=time.monotonic, sleep=time.sleep) -> None:
        if requests_per_minute <= 0:
            raise ValueError("requests_per_minute must be positive")
        self.interval = 60.0 / requests_per_minute
        self._clock, self._sleep = clock, sleep
        self._lock = threading.Lock()
        self._next = 0.0

    def wait(self) -> None:
        with self._lock:
            now = self._clock()
            slot = max(now, self._next)
            self._next = slot + self.interval
        if slot > now:
            self._sleep(slot - now)

    def penalize(self, seconds: float) -> None:
        with self._lock:
            self._next = max(self._next, self._clock() + seconds)


class OpenAICompatibleLLMClient:
    """
    Client for any OpenAI-compatible chat endpoint (Ollama, vLLM, llama.cpp,
    LM Studio). No paid vendor API: point base_url at a local server and the sim
    runs at zero marginal cost. Uses only the standard library (urllib), so the
    harness needs no new dependency.

    The sim has no human subjects (synthetic documents, LLM agents), so it is not
    ZDR/IRB-bound and is free to run against a local open-weight model. Using an
    open, locally-run model also strengthens the methods paper's reproducibility.

    base_url example (Ollama): http://localhost:11434/v1
    The manifest's model.name is sent as the model id (e.g. "qwen2.5:7b-instruct").
    Token counts come from the endpoint's usage block when present.

    A hosted endpoint needs a key and has a rate limit. Both are optional, and without them the
    request is the one the archived runs sent. api_key is sent as a bearer token, only over https
    or to this machine, and never through a redirect. requests_per_minute spaces the calls. With
    either set, a 429 or 503 is retried after Retry-After, or after a doubling delay without one.
    """

    MAX_ATTEMPTS = 6
    MAX_DELAY_S = 120.0

    def __init__(self, base_url: str, model_config: LLMConfig, timeout_s: int = 300,
                 api_key: Optional[str] = None,
                 requests_per_minute: Optional[float] = None) -> None:
        from urllib.parse import urlsplit

        url = urlsplit(base_url)
        if api_key and url.scheme != "https" and url.hostname not in ("localhost", "127.0.0.1", "::1"):
            raise ValueError("refusing to send an API key over plain http to a remote host")
        self._api_key = api_key
        self._hosted = bool(api_key or requests_per_minute)
        self._limiter = RateLimiter(requests_per_minute) if requests_per_minute is not None else None
        self.base_url = base_url.rstrip("/")
        self.model_config = model_config
        self.timeout_s = timeout_s
        self.max_tokens_override = None  # per-call override (reasoning-budget experiment)

    def __call__(self, system_prompt: str, user_prompt: str) -> LLMResult:
        import json

        cfg = self.model_config
        payload = {
            "model": cfg.name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": cfg.temperature,
            "top_p": cfg.top_p,
            "max_tokens": (self.max_tokens_override or cfg.max_tokens),
            "stream": False,
        }
        body = json.loads(self._post(json.dumps(payload).encode("utf-8")).decode("utf-8"))
        # A reasoning model splits its output, and when reasoning fills max_tokens the
        # answer field comes back null. Returning "" records a trial with no decision,
        # which is how the pre-registration already scores an unparseable response: its
        # decision is not accept, so it counts as a flag. Raising instead ended a 768
        # trial arm at trial 0 on 2026-12-05.
        #
        # Deliberately no fallback to a 'reasoning' or 'thinking' field. That text is the
        # model's scratchpad, and feeding it to the span check would hand the verified
        # measure 8-word overlaps with the source that the reviewer never wrote. The
        # verified share is the thing this benchmark exists to measure, so inflating it
        # to avoid an empty string would be the worse trade.
        text = (body["choices"][0]["message"] or {}).get("content") or ""
        usage = body.get("usage") or {}
        return LLMResult(
            text=text,
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=usage.get("completion_tokens"),
            model_version=body.get("model"),
        )

    def _post(self, data: bytes) -> bytes:
        import urllib.error
        import urllib.request

        headers = {"Content-Type": "application/json"}
        opener = urllib.request.build_opener()
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"

            class _NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, *args, **kwargs):
                    return None  # urllib would carry the key to the new host

            opener = urllib.request.build_opener(_NoRedirect)

        for attempt in range(self.MAX_ATTEMPTS):
            if self._limiter:
                self._limiter.wait()
            req = urllib.request.Request(f"{self.base_url}/chat/completions", data=data,
                                         headers=headers, method="POST")
            try:
                with opener.open(req, timeout=self.timeout_s) as resp:
                    return resp.read()
            except urllib.error.HTTPError as exc:
                last = attempt == self.MAX_ATTEMPTS - 1
                if not self._hosted or exc.code not in (429, 503) or last:
                    raise
                delay = self._retry_delay(exc.headers.get("Retry-After"), attempt)
                exc.close()
                if self._limiter:
                    self._limiter.penalize(delay)
                else:
                    time.sleep(delay)
        raise AssertionError("unreachable")

    @classmethod
    def _retry_delay(cls, retry_after: Optional[str], attempt: int) -> float:
        try:
            delay = float(retry_after)
        except (TypeError, ValueError):  # absent, or the HTTP-date form
            delay = 5.0 * 2 ** attempt
        return min(max(delay, 1.0), cls.MAX_DELAY_S)


class MockLLMClient:
    """
    Test double with the same interface as AnthropicLLMClient. Returns a fixed,
    realistically shaped response and never touches the network. Token counts and
    model_version stay None, matching what a mock run honestly knows.
    """

    DEFAULT_RESPONSE = (
        "Decision: revise. The suggestion is plausible, but the source coverage "
        "looks thin; I would check the second citation before accepting."
    )

    def __init__(self, response_text: Optional[str] = None) -> None:
        self.response_text = response_text or self.DEFAULT_RESPONSE
        self.calls: list[tuple[str, str]] = []

    def __call__(self, system_prompt: str, user_prompt: str) -> LLMResult:
        self.calls.append((system_prompt, user_prompt))
        return LLMResult(text=self.response_text)
