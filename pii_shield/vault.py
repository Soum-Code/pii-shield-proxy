import json

from redis.asyncio import Redis


class Vault:
    """Short-lived placeholder maps. Every key has a TTL and is read at most once."""

    def __init__(self, redis: Redis, ttl_seconds: int) -> None:
        self._redis = redis
        self._ttl = ttl_seconds

    @staticmethod
    def _key(request_id: str) -> str:
        return f"pii:{request_id}"

    async def put(self, request_id: str, mapping: dict[str, str]) -> None:
        await self._redis.set(self._key(request_id), json.dumps(mapping), ex=self._ttl)

    async def take(self, request_id: str) -> dict[str, str] | None:
        """Read and delete in one atomic step. None means the map has expired."""
        raw = await self._redis.getdel(self._key(request_id))
        return None if raw is None else json.loads(raw)

    async def delete(self, request_id: str) -> None:
        await self._redis.delete(self._key(request_id))

    async def ping(self) -> None:
        await self._redis.ping()
