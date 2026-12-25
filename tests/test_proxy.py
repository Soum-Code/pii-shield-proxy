import asyncio
import json
import logging

import httpx
import pytest
from redis.exceptions import ConnectionError as RedisDown

from mock_upstream.app import captured
from tests.conftest import chat, streamed_text

URL = "/v1/chat/completions"
SECRETS = [
    "Priya Sharma",
    "234123412346",
    "ABCPE1234F",
    "9876543210",
    "priya@okaxis",
    "p@example.com",
]
PROMPT = (
    "Priya Sharma, Aadhaar 234123412346, PAN ABCPE1234F, phone 9876543210, "
    "UPI priya@okaxis, email p@example.com"
)


def assert_clean(text: str) -> None:
    assert [secret for secret in SECRETS if secret in text] == []


@pytest.fixture
def logs(caplog, capfd):
    """Everything logged or printed, by any library, at the most verbose level."""
    caplog.set_level(logging.DEBUG)

    def read() -> str:
        output = capfd.readouterr()
        # Skip lines about the test's own client, which calls http://p.
        logged = [x for x in caplog.text.splitlines() if "http://p/" not in x]
        return "\n".join([*logged, output.out, output.err])

    return read


@pytest.mark.parametrize("stream", [False, True])
async def test_round_trip(proxy, redis, logs, stream):
    async with proxy() as client:
        response = await client.post(URL, json=chat(PROMPT, stream=stream))
    assert response.status_code == 200
    text = (
        streamed_text(response.text)
        if stream
        else response.json()["choices"][0]["message"]["content"]
    )
    assert text == f"You said: {PROMPT}"
    assert_clean(captured[0])
    assert "<AADHAAR_1>" in captured[0]
    assert await redis.keys() == []
    output = logs()
    assert_clean(output)
    line = next(x for x in output.splitlines() if '{"ts"' in x)
    record = json.loads(line[line.index('{"ts"') :])
    assert record["entities"] == {
        "PERSON": 1,
        "AADHAAR": 1,
        "PAN": 1,
        "PHONE": 1,
        "UPI": 1,
        "EMAIL": 1,
    }


async def test_map_has_a_ttl_while_the_llm_is_working(proxy, redis):
    seen = {}

    async def upstream(request):
        (key,) = await redis.keys()
        seen["ttl"] = await redis.ttl(key)
        return httpx.Response(200, json={})

    async with proxy(httpx.MockTransport(upstream)) as client:
        await client.post(URL, json=chat(PROMPT))
    assert 0 < seen["ttl"] <= 120


async def test_headers_and_query_are_not_forwarded(proxy, logs):
    async with proxy() as client:
        await client.post(
            f"{URL}?q=p@example.com",
            json=chat("hi"),
            headers={"x-user": "p@example.com", "authorization": "Bearer key-123"},
        )
    assert_clean(captured[0])
    assert "Bearer key-123" in captured[0]
    output = logs()
    assert_clean(output)
    assert "key-123" not in output


class BrokenRedis:
    async def set(self, *args, **kwargs):
        raise RedisDown(f"could not store {args}")

    getdel = delete = ping = set

    async def aclose(self):
        pass


class BrokenDetector:
    def detect(self, text, names=True, label=""):
        raise RuntimeError(f"failed on {text}")


@pytest.mark.parametrize("broken", [{"redis": BrokenRedis()}, {"detector": BrokenDetector()}])
async def test_fails_closed(proxy, logs, broken):
    async with proxy(**broken) as client:
        response = await client.post(URL, json=chat(PROMPT))
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "redaction_unavailable"
    assert list(captured) == []
    assert_clean(response.text + logs())


@pytest.mark.parametrize(
    ("body", "status"),
    [
        (b"{Priya Sharma", 422),
        (b"[1]", 422),
        (b"[" * 100_000, 422),
        (json.dumps({"messages": SECRETS}).encode(), 422),
        (json.dumps({"model": "m", "messages": [{"role": SECRETS[0]}]}).encode(), 422),
        (json.dumps(chat([{"type": "image_url", "image_url": {"url": SECRETS[0]}}])).encode(), 422),
        (json.dumps(chat("Priya Sharma" * 200)).encode(), 413),
    ],
)
async def test_rejected_input_is_not_echoed(proxy, logs, body, status):
    async with proxy(settings={"max_body_bytes": 2000 if status == 413 else 200_000}) as client:
        response = await client.post(URL, content=body)
    assert response.status_code == status
    assert list(captured) == []
    assert_clean(response.text + logs())


@pytest.mark.parametrize(
    ("failure", "status"),
    [
        (httpx.ConnectError(PROMPT), 502),
        (httpx.ReadTimeout(PROMPT), 504),
        (ValueError(PROMPT), 500),
    ],
)
async def test_upstream_failure_clears_the_vault(proxy, redis, logs, failure, status):
    def upstream(request):
        raise failure

    async with proxy(httpx.MockTransport(upstream)) as client:
        response = await client.post(URL, json=chat(PROMPT))
    assert response.status_code == status
    assert await redis.keys() == []
    assert_clean(response.text + logs())


async def test_upstream_errors_pass_through_restored(proxy):
    def upstream(request):
        return httpx.Response(429, json={"error": "<PHONE_1>"}, headers={"retry-after": "7"})

    async with proxy(httpx.MockTransport(upstream)) as client:
        response = await client.post(URL, json=chat("9876543210", stream=True))
    assert (response.status_code, response.headers["retry-after"]) == (429, "7")
    assert response.json() == {"error": "9876543210"}


async def test_expired_map_is_reported(proxy, redis):
    async def upstream(request):
        await redis.flushall()
        return httpx.Response(200, json={"text": "<PHONE_1>"})

    async with proxy(httpx.MockTransport(upstream)) as client:
        response = await client.post(URL, json=chat("9876543210"))
    assert (response.status_code, response.json()["error"]["code"]) == (502, "vault_expired")


async def test_broken_stream_ends_with_an_error(proxy, redis, logs):
    class Body(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b'data: {"choices":[{"index":0,"delta":{"content":"Hi <PHONE_1>"}}]}\n\n'
            raise httpx.ReadError(PROMPT)

    def upstream(request):
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, stream=Body())

    async with proxy(httpx.MockTransport(upstream)) as client:
        response = await client.post(URL, json=chat("9876543210", stream=True))
    assert "Hi 9876543210" in response.text
    assert "stream_interrupted" in response.text
    assert await redis.keys() == []
    assert_clean(logs())


async def test_cancelled_request_clears_the_vault(proxy, redis):
    reached = asyncio.Event()

    async def upstream(request):
        reached.set()
        await asyncio.sleep(60)

    async with proxy(httpx.MockTransport(upstream)) as client:
        task = asyncio.create_task(client.post(URL, json=chat(PROMPT)))
        await reached.wait()
        assert len(await redis.keys()) == 1
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert await redis.keys() == []


async def test_concurrent_requests_do_not_mix(proxy):
    phones = [f"98765432{n:02d}" for n in range(20)]
    async with proxy() as client:
        replies = await asyncio.gather(*(client.post(URL, json=chat(p)) for p in phones))
    texts = [r.json()["choices"][0]["message"]["content"] for r in replies]
    assert texts == [f"You said: {p}" for p in phones]


async def test_health(proxy):
    async with proxy() as client:
        assert (await client.get("/healthz")).status_code == 200
    async with proxy(redis=BrokenRedis()) as client:
        assert (await client.get("/healthz")).status_code == 503


def test_ttl_must_outlive_the_upstream_timeout():
    from pii_shield.config import Settings

    with pytest.raises(ValueError, match="VAULT_TTL_SECONDS"):
        Settings(vault_ttl_seconds=30, upstream_timeout_seconds=60)


def fixed_reply(content, content_type="application/json"):
    headers = {"content-type": content_type}
    return httpx.MockTransport(lambda _: httpx.Response(200, content=content, headers=headers))


async def test_half_an_emoji_passes_through(proxy):
    reply = (
        rb'{"choices":[{"index":0,"message":{"content":"hi \ud83d"},"delta":{"content":"\ud83d"}}]}'
    )
    async with proxy(fixed_reply(reply)) as client:
        response = await client.post(URL, json=chat("hi"))
    assert response.json() == json.loads(reply)
    stream = fixed_reply(b"data: " + reply + b"\n\n", "text/event-stream")
    async with proxy(stream) as client:
        response = await client.post(URL, json=chat("hi", stream=True))
    assert streamed_text(response.text) == "\ud83d"


async def test_line_separator_does_not_split_a_streamed_chunk(proxy):
    chunk = json.dumps(
        {"choices": [{"index": 0, "delta": {"content": "a\u2028b"}}]}, ensure_ascii=False
    )
    async with proxy(fixed_reply(f"data: {chunk}\n\n".encode(), "text/event-stream")) as client:
        response = await client.post(URL, json=chat("hi", stream=True))
    assert streamed_text(response.text) == "a\u2028b"


async def test_text_error_keeps_its_charset(proxy):
    page = fixed_reply("désolé".encode("latin-1"), "text/html; charset=iso-8859-1")
    async with proxy(page) as client:
        assert (await client.post(URL, json=chat("hi"))).text == "désolé"


async def test_trickling_reply_times_out(proxy):
    async def trickle():
        for _ in range(30):
            yield b" "
            await asyncio.sleep(0.1)

    upstream = httpx.MockTransport(lambda _: httpx.Response(200, content=trickle()))
    async with proxy(upstream, settings={"upstream_timeout_seconds": 0.5}) as client:
        assert (await client.post(URL, json=chat("hi"))).status_code == 504
