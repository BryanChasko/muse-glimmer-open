"""OpenAI-compatible client for the local glimmer endpoint plus metered-row math.

The supervisor owns the GPU: it serves llama-server on demand at
``http://127.0.0.1:8181`` behind ``/v1/*`` and tears the backend down after
idle. This module never manages that lifecycle. It builds chat requests,
parses replies, and derives the metered row (startup seconds, tokens per
second, cost) from values the caller measured. No live call happens here
unless the caller passes no runner and calls :func:`invoke`.
"""

from __future__ import annotations

import json
import time
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

DEFAULT_BASE_URL = "http://127.0.0.1:8181/v1"
DEFAULT_MODEL = "muse-glimmer-30b"
DEFAULT_MAX_TOKENS = 1024

# Sampling defaults from the model card best-practices section.
DEFAULT_TEMPERATURE = 1.0
DEFAULT_TOP_P = 0.95
DEFAULT_TOP_K = 64

# Reasoning strength is a system-prompt line, not a sampler field.
REASONING_STRENGTHS = ("low", "medium", "high", "xhigh")


class GlimmerError(RuntimeError):
    """One failed chat-completions attempt."""

    def __init__(self, message: str, *, status: int | None, body: str, retryable: bool):
        super().__init__(message)
        self.status = status
        self.body = body
        self.retryable = retryable


@dataclass(frozen=True)
class Reply:
    text: str
    usage: dict[str, Any]
    model: str
    seconds: float
    startup_s: float = 0.0
    stop_reason: str = ""

    @property
    def prompt_tokens(self) -> int | None:
        value = (self.usage or {}).get("prompt_tokens")
        return int(value) if value is not None else None

    @property
    def completion_tokens(self) -> int | None:
        value = (self.usage or {}).get("completion_tokens")
        return int(value) if value is not None else None


def build_chat_request(
    prompt: str,
    *,
    model: str = DEFAULT_MODEL,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    reasoning_strength: str = "high",
    temperature: float = DEFAULT_TEMPERATURE,
    top_p: float = DEFAULT_TOP_P,
    top_k: int = DEFAULT_TOP_K,
) -> dict[str, Any]:
    """Build an OpenAI chat-completions body for the local endpoint."""
    if reasoning_strength not in REASONING_STRENGTHS:
        raise ValueError(f"reasoning_strength must be one of {REASONING_STRENGTHS}")
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": f"Reasoning strength: {reasoning_strength}"},
            {"role": "user", "content": prompt},
        ],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "top_p": top_p,
        "top_k": top_k,
        "stream": False,
    }


def parse_chat_reply(
    payload: dict[str, Any], seconds: float = 0.0, startup_s: float = 0.0
) -> Reply:
    """Parse an OpenAI chat-completions body into a Reply."""
    choices = payload.get("choices") or []
    text = ""
    stop_reason = ""
    if choices:
        first = choices[0] or {}
        message = first.get("message") or {}
        content = message.get("content") or ""
        if isinstance(content, list):
            content = "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
        text = str(content).strip()
        stop_reason = str(first.get("finish_reason") or "")
    return Reply(
        text=text,
        usage=dict(payload.get("usage") or {}),
        model=str(payload.get("model", "")),
        seconds=seconds,
        startup_s=startup_s,
        stop_reason=stop_reason,
    )


def tokens_per_second(reply: Reply) -> float | None:
    """Generation throughput, or None when the attempt timed nothing."""
    gen_s = reply.seconds - reply.startup_s
    completion = reply.completion_tokens
    if gen_s <= 0 or not completion:
        return None
    return completion / gen_s


def retryable_status(status: int | None) -> bool:
    """Retry 429, 5xx, and connection failures. Never retry 4xx."""
    if status is None:
        return True
    if status == 429:
        return True
    return 500 <= status <= 599


def retryable_body(body: str) -> bool:
    """The supervisor serializes on the shared gpu lock with a 503; retry that."""
    return "gpu_lock" in body or "serialized, retry later" in body


def cost_usd(
    usage: dict[str, Any],
    *,
    input_rate_per_million: float,
    output_rate_per_million: float,
) -> float | None:
    """Token cost with caller-supplied rates. No default: local has no price.

    unknown token counts price as None, never a measured-looking zero.
    """
    usage = usage or {}
    prompt = usage.get("prompt_tokens")
    completion = usage.get("completion_tokens")
    if prompt is None or completion is None:
        return None
    return (
        prompt / 1_000_000 * input_rate_per_million
        + completion / 1_000_000 * output_rate_per_million
    )


def local_cost_usd(seconds: float, *, gpu_hourly_usd: float) -> float:
    """Imputed local cost from wall time and a caller-supplied GPU hour rate."""
    return max(0.0, seconds) / 3600 * gpu_hourly_usd


def metered_row(
    reply: Reply,
    *,
    gpu_memory_gb: float | None = None,
    cost_usd_value: float | None = None,
    context_sha256: str | None = None,
    passed: bool | None = None,
) -> dict[str, Any]:
    """Build one ledger-grade row. Unknown stays None, never zero."""
    reply_usage = reply.usage or {}
    raw_prompt = reply_usage.get("prompt_tokens")
    raw_completion = reply_usage.get("completion_tokens")
    return {
        "model": reply.model or None,
        "passed": passed,
        "wall_s": round(reply.seconds, 3) if reply.seconds > 0 else None,
        "startup_s": round(reply.startup_s, 3) if reply.startup_s > 0 else None,
        "input_tokens": int(raw_prompt) if raw_prompt is not None else None,
        "output_tokens": int(raw_completion) if raw_completion is not None else None,
        "tokens_per_second": tokens_per_second(reply),
        "gpu_memory_gb": gpu_memory_gb,
        "cost_usd": cost_usd_value,
        "context_sha256": context_sha256,
    }


def _post(url: str, body: dict[str, Any], timeout_s: float) -> tuple[int, str]:
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            return response.status, response.read().decode("utf-8", errors="replace")
    except OSError as exc:
        raise GlimmerError(
            f"glimmer request failed: {exc}",
            status=None,
            body=str(exc),
            retryable=True,
        ) from exc


def invoke(
    prompt: str,
    *,
    base_url: str = DEFAULT_BASE_URL,
    model: str = DEFAULT_MODEL,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    reasoning_strength: str = "high",
    timeout_s: float = 300.0,
    runner: Callable[..., tuple[int, str]] | None = None,
) -> Reply:
    """POST one chat-completions request. Pass a runner in tests, never touch net."""
    run = runner or _post
    body = build_chat_request(
        prompt, model=model, max_tokens=max_tokens, reasoning_strength=reasoning_strength
    )
    started = time.monotonic()
    status, text = run(f"{base_url}/chat/completions", body, timeout_s)
    seconds = time.monotonic() - started
    if status != 200:
        raise GlimmerError(
            f"glimmer returned {status}: {text[-500:]}",
            status=status,
            body=text,
            retryable=retryable_status(status) or retryable_body(text),
        )
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise GlimmerError(
            f"glimmer returned invalid json: {exc}",
            status=status,
            body=text,
            retryable=True,
        ) from exc
    return parse_chat_reply(payload, seconds)
