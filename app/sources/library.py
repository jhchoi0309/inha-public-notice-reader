from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from app.models import Attachment, Notice
from app.services.parser_utils import (
    classify_category,
    clean_text,
    extract_deadline,
    parse_local_datetime,
)
from app.sources.base import ParserError, SourceAdapter


class LibraryAdapter(SourceAdapter):
    def parse_list(self, payload: dict[str, Any], limit: int = 20) -> list[Notice]:
        records = payload.get("data", {}).get("list", []) if payload.get("success") else []
        notices = [
            self._notice_from_record(record, include_content=False) for record in records[:limit]
        ]
        if not notices:
            raise ParserError("inha-library: public API returned no notice records")
        return notices

    def parse_detail(self, payload: dict[str, Any]) -> Notice:
        record = payload.get("data") if payload.get("success") else None
        if not isinstance(record, dict) or not record.get("content"):
            raise ParserError("inha-library: public detail API returned no content")
        return self._notice_from_record(record, include_content=True)

    async def list_recent(self, limit: int = 20) -> tuple[list[Notice], int, int]:
        url = f"{self.config.list_url}?onlyNoticableBulletin=false&onlyWriter=false&max={limit}"
        result = await self.fetcher.get(url, accept="application/json")
        return (
            self.parse_list(json.loads(result.text), limit),
            result.status_code,
            result.elapsed_ms,
        )

    async def get_notice(self, reference: str) -> Notice:
        if reference.startswith(f"{self.config.id}:"):
            record_id = reference.split(":", 1)[1]
        elif reference.startswith(("https://", "http://")):
            if urlparse(reference).hostname != "lib.inha.ac.kr":
                raise ValueError("notice URL must belong to lib.inha.ac.kr")
            record_id = reference.rstrip("/").rsplit("/", 1)[-1]
        else:
            raise ValueError("use a normalized library notice id or canonical URL")
        if not record_id.isdigit():
            raise ValueError("invalid library notice id")
        result = await self.fetcher.get(
            f"https://lib.inha.ac.kr/pyxis-api/1/bulletins/1/{record_id}?nameOption=",
            accept="application/json",
        )
        return self.parse_detail(json.loads(result.text))

    def _notice_from_record(self, record: dict[str, Any], *, include_content: bool) -> Notice:
        record_id = str(record["id"])
        raw_content = record.get("content") or ""
        content = clean_text(BeautifulSoup(raw_content, "lxml").get_text(" ", strip=True))
        published_at = parse_local_datetime(record.get("dateCreated"))
        updated_at = parse_local_datetime(record.get("lastUpdated"))
        attachments = [
            Attachment(
                name=attachment.get("logicalName") or "attachment",
                url="https://lib.inha.ac.kr/pyxis-api" + attachment.get("originalImageUrl", ""),
                content_type=attachment.get("fileType"),
            )
            for attachment in record.get("attachments", [])
            if attachment.get("originalImageUrl")
        ]
        title = clean_text(record.get("title"))
        return Notice(
            id=f"{self.config.id}:{record_id}",
            source=self.config.id,
            source_name=self.config.name,
            title=title,
            url=f"https://lib.inha.ac.kr/guide/bulletins/notice/{record_id}",
            category=classify_category(title, content),
            published_at=published_at,
            updated_at=updated_at,
            content=content if include_content else None,
            summary=content[:280] if include_content and content else None,
            attachments=attachments,
            deadline_at=extract_deadline(
                content or title, reference_year=published_at.year if published_at else None
            ),
        )
