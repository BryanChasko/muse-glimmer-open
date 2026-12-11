import pytest

from glimmer_lab import serving


def test_build_chat_request_shape():
    body = serving.build_chat_request("hello", max_tokens=32)
    assert body["model"] == serving.DEFAULT_MODEL
    assert body["max_tokens"] == 32
    assert body["stream"] is False
    assert body["temperature"] == 1.0
    assert body["top_p"] == 0.95
    assert body["top_k"] == 64
    system = body["messages"][0]
    assert system["role"] == "system"
    assert "Reasoning strength: high" in system["content"]
    assert body["messages"][1] == {"role": "user", "content": "hello"}


def test_build_chat_request_rejects_bad_strength():
    with pytest.raises(ValueError):
        serving.build_chat_request("hello", reasoning_strength="ultra")


def test_parse_chat_reply_fixture():
    payload = {
        "model": "muse-glimmer-30b",
        "choices": [
            {"message": {"role": "assistant", "content": "  hi  "}, "finish_reason": "stop"}
        ],
        "usage": {"prompt_tokens": 24, "completion_tokens": 8, "total_tokens": 32},
    }
    reply = serving.parse_chat_reply(payload, seconds=20.0, startup_s=8.0)
    assert reply.text == "hi"
    assert reply.stop_reason == "stop"
    assert reply.prompt_tokens == 24
    assert reply.completion_tokens == 8
    assert serving.tokens_per_second(reply) == pytest.approx(8 / 12.0)


def test_tokens_per_second_null_without_timing():
    reply = serving.parse_chat_reply({"usage": {"completion_tokens": 5}}, seconds=0.0)
    assert serving.tokens_per_second(reply) is None


def test_retryable_status():
    assert serving.retryable_status(None)
    assert serving.retryable_status(429)
    assert serving.retryable_status(503)
    assert not serving.retryable_status(200)
    assert not serving.retryable_status(400)


def test_retryable_body_gpu_lock():
    assert serving.retryable_body("gpu_lock held by 'fc-pool-job' - serialized, retry later")
    assert not serving.retryable_body("invalid request")


def test_cost_usd_uses_caller_rates():
    usage = {"prompt_tokens": 1000, "completion_tokens": 500}
    got = serving.cost_usd(usage, input_rate_per_million=1.0, output_rate_per_million=3.0)
    assert got == pytest.approx(0.0025)


def test_cost_usd_unknown_tokens_stay_none():
    got = serving.cost_usd({}, input_rate_per_million=1.0, output_rate_per_million=3.0)
    assert got is None


def test_null_usage_and_message_objects_stay_null():
    reply = serving.parse_chat_reply({"choices": [{"message": None}], "usage": None})
    assert reply.usage == {}
    assert reply.text == ""
    untimed = serving.Reply(text="x", usage=None, model="m", seconds=0.0)
    row = serving.metered_row(untimed)
    assert row["wall_s"] is None
    assert row["startup_s"] is None
    assert serving.cost_usd(None, input_rate_per_million=1.0, output_rate_per_million=1.0) is None


def test_local_cost_usd_from_wall_time():
    assert serving.local_cost_usd(360.0, gpu_hourly_usd=1.0) == pytest.approx(0.1)


def test_metered_row_nulls_not_zeros():
    reply = serving.parse_chat_reply({"model": "m", "usage": {}}, seconds=1.0)
    row = serving.metered_row(reply)
    assert row["input_tokens"] is None
    assert row["output_tokens"] is None
    assert row["tokens_per_second"] is None
    assert row["gpu_memory_gb"] is None
    assert row["cost_usd"] is None
    assert row["context_sha256"] is None


def test_invoke_uses_runner_not_network():
    payload = {
        "model": "muse-glimmer-30b",
        "choices": [{"message": {"role": "assistant", "content": "done"}}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 2},
    }

    def fake_runner(url, body, timeout_s):
        assert url == "http://127.0.0.1:8181/v1/chat/completions"
        assert body["messages"][-1]["content"] == "ping"
        return 200, __import__("json").dumps(payload)

    reply = serving.invoke("ping", runner=fake_runner)
    assert reply.text == "done"
    assert reply.completion_tokens == 2


def test_invoke_503_gpu_lock_is_retryable():
    def fake_runner(url, body, timeout_s):
        return 503, "gpu_lock held by 'x' - serialized, retry later"

    with pytest.raises(serving.GlimmerError) as excinfo:
        serving.invoke("ping", runner=fake_runner)
    assert excinfo.value.retryable
    assert excinfo.value.status == 503
