"""Offline stand-in for an OpenAI-compatible API.

It repeats the last user message, so a restored reply proves the round trip. It keeps
the payloads it received in memory at GET /captured, so tests can check for leaks.
"""

import asyncio
import json
from collections import deque
from collections.abc import AsyncIterator
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse

app = FastAPI(title="Mock LLM API")
captured: deque[str] = deque(maxlen=1000)

CHUNK_SIZE = 3  # Small enough to split every placeholder across chunks.


def _last_user_text(payload: dict[str, Any]) -> str:
    for message in reversed(payload["messages"]):
        if message["role"] == "user":
            content = message.get("content") or ""
            if isinstance(content, str):
                return content
            return " ".join(part.get("text", "") for part in content)
    return ""


def _chunk(delta: dict[str, Any], finish_reason: str | None = None) -> str:
    choice = {"index": 0, "delta": delta, "finish_reason": finish_reason}
    body = {
        "id": "mock-1",
        "object": "chat.completion.chunk",
        "created": 0,
        "model": "mock",
        "choices": [choice],
    }
    return f"data: {json.dumps(body)}\n\n"


async def _stream(text: str) -> AsyncIterator[str]:
    yield _chunk({"role": "assistant", "content": ""})
    for start in range(0, len(text), CHUNK_SIZE):
        yield _chunk({"content": text[start : start + CHUNK_SIZE]})
        await asyncio.sleep(0)
    yield _chunk({}, "stop")
    yield "data: [DONE]\n\n"


@app.post("/v1/chat/completions")
async def chat_completions(request: Request) -> Response:
    raw = await request.body()
    headers = json.dumps(dict(request.headers))
    captured.append(f"{request.url} {headers} {raw.decode()}")
    payload = json.loads(raw)
    text = f"You said: {_last_user_text(payload)}"
    if payload.get("stream"):
        return StreamingResponse(_stream(text), media_type="text/event-stream")
    message = {"role": "assistant", "content": text}
    return JSONResponse(
        {
            "id": "mock-1",
            "object": "chat.completion",
            "created": 0,
            "model": "mock",
            "choices": [{"index": 0, "message": message, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        }
    )


@app.get("/captured")
async def get_captured() -> list[str]:
    return list(captured)


@app.delete("/captured")
async def clear_captured() -> None:
    captured.clear()


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}
