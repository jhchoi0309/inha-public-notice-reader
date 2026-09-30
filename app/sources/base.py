from __future__ import annotations

from abc import ABC, abstractmethod

from app.models import Notice, SourceConfig
from app.services.fetcher import Fetcher


class ParserError(RuntimeError):
    """The source responded, but its expected notice structure was absent."""


class SourceAdapter(ABC):
    def __init__(self, config: SourceConfig, fetcher: Fetcher) -> None:
        self.config = config
        self.fetcher = fetcher

    @abstractmethod
    async def list_recent(self, limit: int = 20) -> tuple[list[Notice], int, int]:
        """Return notices, HTTP status, and latency in milliseconds."""

    @abstractmethod
    async def get_notice(self, reference: str) -> Notice:
        """Return a full notice from a canonical URL or normalized notice id."""

    async def search(self, keyword: str, limit: int = 20) -> list[Notice]:
        notices, _, _ = await self.list_recent(limit=max(limit * 3, 20))
        needle = keyword.casefold().strip()
        return [
            notice
            for notice in notices
            if needle in f"{notice.title} {notice.content or ''}".casefold()
        ][:limit]
