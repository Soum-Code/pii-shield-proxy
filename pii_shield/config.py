from typing import Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Read from environment variables of the same name."""

    upstream_base_url: str = "http://127.0.0.1:9000"
    redis_url: str = "redis://127.0.0.1:6379/0"
    vault_ttl_seconds: int = Field(default=120, gt=0)
    upstream_timeout_seconds: float = Field(default=60, gt=0)
    # Detection can take about 5 s for 100,000 characters, and other requests wait.
    max_body_bytes: int = Field(default=100_000, gt=0)
    spacy_model: str = "en_core_web_lg"

    @model_validator(mode="after")
    def ttl_outlives_upstream(self) -> Self:
        if self.vault_ttl_seconds <= self.upstream_timeout_seconds:
            raise ValueError("VAULT_TTL_SECONDS must be longer than UPSTREAM_TIMEOUT_SECONDS")
        return self
