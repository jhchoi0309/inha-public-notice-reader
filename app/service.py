from __future__ import annotations

import asyncio
import logging
from datetime import date, datetime, timedelta
from urllib.parse import urlparse

import httpx

from app.config import SOURCE_BY_ID, SOURCES
from app.models import Category, Notice, SourceStatus
from app.services.dedupe import deduplicate
from app.services.fetcher import Fetcher
from app.services.health import HealthStore
from app.services.parser_utils import SEOUL
from app.sources.base import ParserError
from app.sources.registry import build_registry

logger = logging.getLogger(__name__)


class NoticeService:
    def __init__(self, fetcher: Fetcher | None = None) -> None:
        self.fetcher = fetcher or Fetcher()
        self.adapters = build_registry(self.fetcher)
        self.health = HealthStore()

    async def close(self) -> None:
        await self.fetcher.close()

    def list_sources(self) -> list[dict[str, object]]:
        result = []
        for config in SOURCES:
            item = self.health.get(config.id)
            result.append(
                {
                    "id": config.id,
                    "name": config.name,
                    "official_url": config.official_url,
                    "priority": config.priority,
                    "status": item.status.value,
                    "last_successful_at": (
                        item.last_successful_at.isoformat() if item.last_successful_at else None
                    ),
                    "notes": config.notes,
                }
            )
        return result

    async def check_sources(self, source_ids: list[str] | None = None) -> list[dict[str, object]]:
        selected = self._select_sources(source_ids)
        await asyncio.gather(*(self._list_one(source_id, limit=3) for source_id in selected))
        return [self.health.get(source_id).to_dict() for source_id in selected]

    async def get_recent_notices(
        self,
        *,
        since_hours: int | None = 48,
        since_date: date | None = None,
        source_ids: list[str] | None = None,
        categories: list[Category] | None = None,
        limit: int = 50,
        include_content: bool = False,
    ) -> dict[str, object]:
        selected = self._select_sources(source_ids)
        per_source_limit = min(max(limit, 10), 100)
        batches = await asyncio.gather(
            *(self._list_one(source_id, per_source_limit) for source_id in selected)
        )
        notices = [notice for batch in batches for notice in batch]
        threshold: datetime | None = None
        if since_date:
            threshold = datetime.combine(since_date, datetime.min.time(), tzinfo=SEOUL)
        elif since_hours is not None:
            threshold = datetime.now(SEOUL) - timedelta(hours=max(1, since_hours))
        if threshold:
            notices = [
                notice
                for notice in notices
                if notice.published_at and notice.published_at >= threshold
            ]
        if categories:
            accepted = set(categories)
            notices = [notice for notice in notices if notice.category in accepted]
        notices = deduplicate(notices)
        notices.sort(
            key=lambda notice: notice.published_at or datetime.min.replace(tzinfo=SEOUL),
            reverse=True,
        )
        notices = notices[:limit]

        if include_content:
            notices = await self._hydrate(notices)

        failures = [
            self.health.get(source_id).to_dict()
            for source_id in selected
            if self.health.get(source_id).status != SourceStatus.OK
        ]
        return {
            "notices": [notice.to_dict(include_content=include_content) for notice in notices],
            "checked_sources": selected,
            "source_failures": failures,
        }

    async def get_notice(self, reference: str) -> Notice:
        if ":" in reference and not reference.startswith(("https://", "http://")):
            source_id = reference.split(":", 1)[0]
            adapter = self.adapters.get(source_id)
            if not adapter:
                raise ValueError(f"unknown source in notice id: {source_id}")
            return await adapter.get_notice(reference)
        hostname = urlparse(reference).hostname
        matches = [
            adapter
            for adapter in self.adapters.values()
            if urlparse(adapter.config.official_url).hostname == hostname
        ]
        if len(matches) != 1:
            raise ValueError("URL is ambiguous; pass the normalized notice id")
        return await matches[0].get_notice(reference)

    async def search_notices(
        self,
        keyword: str,
        *,
        source_ids: list[str] | None = None,
        categories: list[Category] | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        limit: int = 30,
    ) -> dict[str, object]:
        if not keyword.strip():
            raise ValueError("keyword must not be blank")
        selected = self._select_sources(source_ids)
        batches = await asyncio.gather(
            *(self._search_one(source_id, keyword, max(limit, 20)) for source_id in selected)
        )
        notices = deduplicate([notice for batch in batches for notice in batch])
        if categories:
            accepted = set(categories)
            notices = [notice for notice in notices if notice.category in accepted]
        if date_from:
            notices = [
                notice
                for notice in notices
                if notice.published_at and notice.published_at.date() >= date_from
            ]
        if date_to:
            notices = [
                notice
                for notice in notices
                if notice.published_at and notice.published_at.date() <= date_to
            ]
        notices.sort(
            key=lambda notice: notice.published_at or datetime.min.replace(tzinfo=SEOUL),
            reverse=True,
        )
        failures = [
            self.health.get(source_id).to_dict()
            for source_id in selected
            if self.health.get(source_id).status != SourceStatus.OK
        ]
        return {
            "notices": [notice.to_dict(include_content=False) for notice in notices[:limit]],
            "source_failures": failures,
        }

    async def _list_one(self, source_id: str, limit: int) -> list[Notice]:
        adapter = self.adapters[source_id]
        health = self.health.get(source_id)
        health.last_attempted_at = datetime.now(SEOUL)
        health.failure_message = None
        try:
            notices, http_status, latency_ms = await adapter.list_recent(limit)
            if len(notices) < adapter.config.expected_minimum:
                raise ParserError(
                    "expected at least "
                    f"{adapter.config.expected_minimum} notices, got {len(notices)}"
                )
            health.status = SourceStatus.OK
            health.last_successful_at = datetime.now(SEOUL)
            health.http_status = http_status
            health.parser_result_count = len(notices)
            health.latency_ms = latency_ms
            logger.info(
                "source_check source=%s operation=list status=OK duration_ms=%s notices=%s",
                source_id,
                latency_ms,
                len(notices),
            )
            return notices
        except ParserError as exc:
            health.status = SourceStatus.PARSER_ERROR
            health.failure_message = str(exc)
        except httpx.TimeoutException as exc:
            health.status = SourceStatus.TIMEOUT
            health.failure_message = str(exc)
        except httpx.HTTPStatusError as exc:
            health.http_status = exc.response.status_code
            health.status = (
                SourceStatus.BLOCKED
                if exc.response.status_code in {401, 403, 429}
                else SourceStatus.HTTP_ERROR
            )
            health.failure_message = str(exc)
        except (httpx.TransportError, OSError) as exc:
            health.status = SourceStatus.HTTP_ERROR
            health.failure_message = str(exc)
        except Exception as exc:  # isolate unexpected source-specific failures
            health.status = SourceStatus.DEGRADED
            health.failure_message = f"{type(exc).__name__}: {exc}"
        logger.warning(
            "source_check source=%s operation=list status=%s error=%s",
            source_id,
            health.status.value,
            health.failure_message,
        )
        return []

    async def _search_one(self, source_id: str, keyword: str, limit: int) -> list[Notice]:
        notices = await self._list_one(source_id, max(limit * 2, 20))
        needle = keyword.casefold()
        return [notice for notice in notices if needle in notice.title.casefold()][:limit]

    async def _hydrate(self, notices: list[Notice]) -> list[Notice]:
        async def hydrate(notice: Notice) -> Notice:
            try:
                return await self.adapters[notice.source].get_notice(notice.url)
            except Exception as exc:
                logger.warning(
                    "source_detail source=%s status=DEGRADED error=%s", notice.source, exc
                )
                return notice

        return list(await asyncio.gather(*(hydrate(notice) for notice in notices)))

    @staticmethod
    def _select_sources(source_ids: list[str] | None) -> list[str]:
        selected = source_ids or list(SOURCE_BY_ID)
        unknown = sorted(set(selected) - set(SOURCE_BY_ID))
        if unknown:
            raise ValueError(f"unknown sources: {', '.join(unknown)}")
        return list(dict.fromkeys(selected))
