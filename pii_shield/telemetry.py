import json
import logging
import sys
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime

from pii_shield.redactor import PLACEHOLDER

logger = logging.getLogger("pii_shield.telemetry")


def configure_logging() -> None:
    """Write telemetry to stdout as bare JSON, and turn off the access log,
    which would record query strings."""
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").disabled = True


@dataclass
class RequestRecord:
    """One log line. Holds counts, timings and codes, never text from a request."""

    request_id: str
    stream: bool = False
    status: int = 0
    outcome: str = "ok"
    error_type: str | None = None
    entities: dict[str, int] = field(default_factory=dict)
    redact_ms: float = 0.0
    upstream_ms: float = 0.0
    total_ms: float = 0.0

    def count(self, mapping: Mapping[str, str]) -> None:
        kinds = (PLACEHOLDER.fullmatch(token) for token in mapping)
        self.entities = dict(Counter(kind[1] for kind in kinds if kind))

    def emit(self) -> None:
        logger.info(json.dumps({"ts": datetime.now(UTC).isoformat(), **asdict(self)}))
