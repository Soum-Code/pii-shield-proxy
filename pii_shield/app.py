import asyncio
import json
import time
import uuid
from collections.abc import AsyncIterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager, suppress
from typing import Annotated, Any, Literal

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from redis.asyncio import Redis
from redis.exceptions import RedisError

from pii_shield.config import Settings
from pii_shield.detector import Detector
from pii_shield.redactor import StreamRestorer, redact, restore, restore_text
from pii_shield.telemetry import RequestRecord, configure_logging
from pii_shield.vault import Vault

FORWARDED_HEADERS = ("authorization", "openai-organization", "openai-project")
RETURNED_HEADERS = ("content-type", "retry-after")


class Message(BaseModel):
    model_config = ConfigDict(extra="allow")
    role: Literal["system", "developer", "user", "assistant", "tool", "function"]
    content: str | list[dict[str, Any]] | None = None


class ChatRequest(BaseModel):
    """The fields the proxy relies on. Others are allowed, scanned and forwarded."""

    model_config = ConfigDict(extra="allow")
    model: str
    messages: Annotated[list[Message], Field(min_length=1)]
    stream: bool = False


class ProxyError(Exception):
    def __init__(self, status: int, code: str, message: str, cause: Exception | None = None):
        super().__init__(code)
        self.status = status
        self.code = code
        self.message = message
        self.error_type = type(cause).__name__ if cause else None


def error_body(code: str, message: str) -> dict[str, Any]:
    return {"error": {"code": code, "message": message}}


async def read_body(request: Request, limit: int) -> dict[str, Any]:
    body = bytearray()
    async for part in request.stream():
        body += part
        if len(body) > limit:
            raise ProxyError(413, "body_too_large", f"The body is over {limit} bytes.")
    try:
        payload: dict[str, Any] = json.loads(body)
        parsed = ChatRequest.model_validate(payload)
    except ValidationError as error:
        # Report where, never what: Pydantic's own message includes the input.
        fields = sorted({".".join(map(str, e["loc"][:3])) for e in error.errors()})
        raise ProxyError(
            422, "invalid_request", f"Missing or invalid: {', '.join(fields) or 'body'}."
        ) from None
    except (ValueError, RecursionError):
        raise ProxyError(422, "invalid_request", "The body is not valid JSON.") from None
    for message in parsed.messages:
        for item in message.content if isinstance(message.content, list) else []:
            if item.get("type") not in ("text", "refusal"):
                raise ProxyError(
                    422, "unsupported_content", "Only text content can be checked for PII."
                )
    return payload


async def sse_lines(response: httpx.Response) -> AsyncIterator[str]:
    """Split on newlines only. `aiter_lines` also splits on characters such as
    U+2028, which are legal inside JSON strings."""
    pending = b""
    async for part in response.aiter_bytes():
        *lines, pending = (pending + part).split(b"\n")
        for line in lines:
            yield line.rstrip(b"\r").decode("utf-8", "replace")
    if pending:
        yield pending.decode("utf-8", "replace")


def sse(chunk: dict[str, Any]) -> str:
    return f"data: {json.dumps(chunk)}\n\n"


async def restored_stream(response: httpx.Response, mapping: dict[str, str]) -> AsyncIterator[str]:
    restorer = StreamRestorer(mapping)
    async for line in sse_lines(response):
        if not line.startswith("data:"):
            if line:
                yield f"{restore_text(line, mapping)}\n"
            continue
        data = line[5:].strip()
        if not data:
            continue
        if data == "[DONE]":
            for chunk in restorer.finish():
                yield sse(chunk)
            yield "data: [DONE]\n\n"
            continue
        for chunk in restorer.feed(json.loads(data)):
            yield sse(chunk)
    for chunk in restorer.finish():
        yield sse(chunk)


def create_app(
    settings: Settings | None = None,
    *,
    detector: Detector | None = None,
    redis: Redis | None = None,
    transport: httpx.AsyncBaseTransport | None = None,
) -> FastAPI:
    """Build the app. The keyword arguments let tests supply their own parts."""
    config = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        configure_logging()
        app.state.detector = detector or await asyncio.to_thread(Detector, config.spacy_model)
        client = redis or Redis.from_url(
            config.redis_url, socket_timeout=2, socket_connect_timeout=2
        )
        app.state.vault = Vault(client, config.vault_ttl_seconds)
        # One thread: detection holds the interpreter lock, so more threads only
        # slow each other down. Add processes to scale.
        with ThreadPoolExecutor(max_workers=1) as app.state.redaction_thread:
            async with httpx.AsyncClient(
                base_url=config.upstream_base_url,
                timeout=config.upstream_timeout_seconds,
                limits=httpx.Limits(max_connections=None),
                transport=transport,
            ) as app.state.upstream:
                yield
        await client.aclose()

    app = FastAPI(title="PII-Shield Proxy", lifespan=lifespan, docs_url=None, redoc_url=None)

    @app.get("/healthz")
    async def healthz() -> JSONResponse:
        try:
            await app.state.vault.ping()
        except (RedisError, OSError):
            return JSONResponse({"status": "vault unavailable"}, 503)
        return JSONResponse({"status": "ok"})

    async def handle(request: Request, record: RequestRecord) -> Response:
        vault: Vault = app.state.vault
        request_id = record.request_id
        payload = await read_body(request, config.max_body_bytes)
        record.stream = payload.get("stream") is True

        started = time.perf_counter()
        try:
            # Detection is CPU-bound, so keep it off the event loop.
            redacted, mapping = await asyncio.get_running_loop().run_in_executor(
                app.state.redaction_thread, redact, payload, app.state.detector
            )
            record.count(mapping)
            if mapping:
                await vault.put(request_id, mapping)
        except Exception as error:
            raise ProxyError(
                503,
                "redaction_unavailable",
                "PII could not be redacted, so nothing was forwarded.",
                error,
            ) from None
        record.redact_ms = _ms_since(started)

        async def take() -> dict[str, str]:
            if not mapping:
                return {}
            try:
                taken = await vault.take(request_id)
            except (RedisError, OSError) as error:
                raise ProxyError(
                    503, "vault_unavailable", "The reply could not be restored.", error
                ) from None
            if taken is None:
                raise ProxyError(502, "vault_expired", "The reply arrived too late to be restored.")
            return taken

        started = time.perf_counter()
        upstream: httpx.AsyncClient = app.state.upstream
        outgoing = upstream.build_request(
            "POST",
            "/v1/chat/completions",
            content=json.dumps(redacted, ensure_ascii=False).encode("utf-8", "replace"),
            headers={
                "content-type": "application/json",
                **{h: request.headers[h] for h in FORWARDED_HEADERS if h in request.headers},
            },
        )
        reply: httpx.Response | None = None
        streaming = False
        try:
            async with asyncio.timeout(config.upstream_timeout_seconds):
                reply = await upstream.send(outgoing, stream=True)
                streaming = reply.headers.get("content-type", "").startswith("text/event-stream")
                if not streaming:
                    await reply.aread()
            originals = await take()
        except (TimeoutError, httpx.TimeoutException) as error:
            raise ProxyError(504, "upstream_timeout", "The LLM API took too long.", error) from None
        except httpx.HTTPError as error:
            raise ProxyError(
                502, "upstream_error", "The LLM API could not be reached.", error
            ) from None
        except BaseException:
            streaming = False
            raise
        finally:
            if reply is not None and not streaming:
                await reply.aclose()
        record.upstream_ms = _ms_since(started)
        record.status = reply.status_code
        headers = {h: reply.headers[h] for h in RETURNED_HEADERS if h in reply.headers}

        if streaming:
            return StreamingResponse(
                _guarded(reply, restored_stream(reply, originals), record),
                reply.status_code,
                headers,
            )
        try:
            content = json.dumps(restore(reply.json(), originals)).encode()
        except ValueError:
            text = restore_text(reply.text, originals)
            content = text.encode(reply.encoding or "utf-8", "replace")
        return Response(content, reply.status_code, headers)

    @app.post("/v1/chat/completions")
    async def chat_completions(request: Request) -> Response:
        record = RequestRecord(request_id=uuid.uuid4().hex)
        started = time.perf_counter()
        response: Response | None = None
        try:
            response = await handle(request, record)
        except ProxyError as error:
            record.outcome, record.error_type = error.code, error.error_type
            response = JSONResponse(error_body(error.code, error.message), error.status)
        except Exception as error:
            # Caught here so that no traceback reaches the server log.
            record.outcome, record.error_type = "internal_error", type(error).__name__
            response = JSONResponse(error_body("internal_error", "Something went wrong."), 500)
        finally:
            if response is None:
                record.outcome = "cancelled"
            if record.entities and (response is None or record.outcome != "ok"):
                await _discard(app.state.vault, record.request_id)
            if response is not None:
                record.status = response.status_code
            record.total_ms = _ms_since(started)
            if not isinstance(response, StreamingResponse):
                record.emit()
        response.headers["x-pii-shield-request-id"] = record.request_id
        return response

    return app


def _ms_since(started: float) -> float:
    return round((time.perf_counter() - started) * 1000, 2)


async def _discard(vault: Vault, request_id: str) -> None:
    """Delete a map early. If Redis is down, the TTL removes it."""
    with suppress(RedisError, OSError):
        await asyncio.shield(vault.delete(request_id))


async def _guarded(
    reply: httpx.Response, chunks: AsyncIterator[str], record: RequestRecord
) -> AsyncIterator[str]:
    """Close the upstream reply and log once, however the stream ends."""
    started = time.perf_counter()
    try:
        async for chunk in chunks:
            yield chunk
    except Exception as error:
        record.outcome, record.error_type = "stream_interrupted", type(error).__name__
        yield sse(error_body("stream_interrupted", "The LLM API stream ended early."))
    except BaseException:
        record.outcome = "cancelled"
        raise
    finally:
        record.total_ms = round(record.total_ms + _ms_since(started), 2)
        record.emit()
        await reply.aclose()
