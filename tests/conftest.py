import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
import pytest
from fakeredis import FakeAsyncRedis

from mock_upstream.app import app as mock_app
from mock_upstream.app import captured
from pii_shield.app import create_app
from pii_shield.config import Settings
from pii_shield.detector import Detector


@pytest.fixture(scope="session")
def detector() -> Detector:
    return Detector(Settings().spacy_model)


@pytest.fixture
def redis() -> FakeAsyncRedis:
    return FakeAsyncRedis()


@pytest.fixture
def proxy(detector, redis):
    """Start the proxy against the mock LLM, or against `upstream` if given."""
    captured.clear()

    @asynccontextmanager
    async def start(upstream=None, **overrides) -> AsyncIterator[httpx.AsyncClient]:
        app = create_app(
            Settings(**overrides.pop("settings", {})),
            **{
                "detector": detector,
                "redis": redis,
                "transport": upstream or httpx.ASGITransport(app=mock_app),
                **overrides,
            },
        )
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://p"
            ) as client,
        ):
            yield client

    return start


def chat(text, **extra) -> dict:
    return {"model": "mock", "messages": [{"role": "user", "content": text}], **extra}


def streamed_text(body: str) -> str:
    """Join the content of every chunk in an SSE body."""
    chunks = [json.loads(line[6:]) for line in body.splitlines() if line.startswith("data: {")]
    return "".join(
        choice["delta"].get("content") or "" for chunk in chunks for choice in chunk["choices"]
    )
