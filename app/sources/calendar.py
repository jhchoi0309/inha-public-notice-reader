from __future__ import annotations

import hashlib
import re
from datetime import datetime

from bs4 import BeautifulSoup

from app.models import Category, Notice
from app.services.parser_utils import SEOUL, clean_text, extract_deadline
from app.sources.base import ParserError, SourceAdapter

MONTH_DAY_RE = re.compile(r"(\d{1,2})\.(\d{1,2})\.")


class CalendarAdapter(SourceAdapter):
    def parse_list(self, html: str, base_url: str, limit: int = 100) -> list[Notice]:
        soup = BeautifulSoup(html, "lxml")
        year_node = soup.select_one("#year")
        year = int(year_node.get("value")) if year_node and year_node.get("value") else None
        if year is None:
            raise ParserError("inha-calendar: current schedule year not found")
        notices: list[Notice] = []
        for month_block in soup.select("#timeTableList > ul > li"):
            heading_node = month_block.select_one("h3")
            month_heading = clean_text(
                heading_node.get_text(" ", strip=True) if heading_node else ""
            )
            item_year = year - 1 if str(year - 1) in month_heading else year
            dates = month_block.select("dl > dt")
            descriptions = month_block.select("dl > dd")
            for date_node, description_node in zip(dates, descriptions, strict=False):
                date_text = clean_text(date_node.get_text(" ", strip=True))
                title = clean_text(description_node.get_text(" ", strip=True))
                start_match = MONTH_DAY_RE.search(date_text)
                if not title or not start_match:
                    continue
                month, day = map(int, start_match.groups())
                try:
                    starts_at = datetime(item_year, month, day, tzinfo=SEOUL)
                except ValueError:
                    continue
                identifier = hashlib.sha256(
                    f"{item_year}|{date_text}|{title}".encode()
                ).hexdigest()[:20]
                notices.append(
                    Notice(
                        id=f"{self.config.id}:{identifier}",
                        source=self.config.id,
                        source_name=self.config.name,
                        title=title,
                        url=base_url,
                        category=Category.ACADEMIC,
                        published_at=starts_at,
                        content=date_text,
                        summary=date_text,
                        deadline_at=extract_deadline(f"{date_text}까지", reference_year=item_year),
                    )
                )
        if not notices:
            raise ParserError("inha-calendar: no schedule entries found")
        notices.sort(key=lambda notice: notice.published_at or datetime.min.replace(tzinfo=SEOUL))
        return notices[:limit]

    async def list_recent(self, limit: int = 100) -> tuple[list[Notice], int, int]:
        result = await self.fetcher.get(self.config.list_url)
        return (
            self.parse_list(result.text, result.url, limit),
            result.status_code,
            result.elapsed_ms,
        )

    async def get_notice(self, reference: str) -> Notice:
        notices, _, _ = await self.list_recent(limit=500)
        for notice in notices:
            if reference in {notice.id, notice.url}:
                return notice
        raise ValueError("calendar entry was not found in the current academic year")
