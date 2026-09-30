from __future__ import annotations

import hashlib
import re
from urllib.parse import quote, urljoin, urlparse

from bs4 import BeautifulSoup

from app.models import Notice
from app.services.parser_utils import (
    classify_category,
    clean_text,
    extract_deadline,
    parse_local_datetime,
)
from app.sources.base import ParserError, SourceAdapter

DETAIL_RE = re.compile(r"RecruitDetailView\('([^']+)'\)")


class JobInhaAdapter(SourceAdapter):
    def parse_list(self, html: str, base_url: str, limit: int = 20) -> list[Notice]:
        soup = BeautifulSoup(html, "lxml")
        notices: list[Notice] = []
        for card in soup.select(".post-list .post-item"):
            link = card.select_one("a[href]")
            title_node = card.select_one(".post-item-title")
            date_node = card.select_one(".post-item-reg-date")
            if not link or not title_node:
                continue
            href = link.get("href", "")
            match = DETAIL_RE.search(str(href))
            if not match:
                continue
            token = match.group(1)
            url = urljoin(base_url, f"/Recruit/RecruitView.aspx?rcdx={quote(token)}&modalChk=Y")
            title = clean_text(title_node.get_text(" ", strip=True))
            published_at = parse_local_datetime(
                date_node.get_text(" ", strip=True) if date_node else ""
            )
            notices.append(
                Notice(
                    id=f"{self.config.id}:{hashlib.sha256(token.encode()).hexdigest()[:20]}",
                    source=self.config.id,
                    source_name=self.config.name,
                    title=title,
                    url=url,
                    category=classify_category(title),
                    published_at=published_at,
                    deadline_at=extract_deadline(
                        title, reference_year=published_at.year if published_at else None
                    ),
                )
            )
            if len(notices) >= limit:
                break
        if not notices:
            raise ParserError("job-inha: no public recruitment cards found")
        return notices

    def parse_detail(self, html: str, url: str) -> Notice:
        soup = BeautifulSoup(html, "lxml")
        title_node = soup.select_one("#Title, h1, h2, .view-title, .recruit-title, .title")
        content_node = soup.select_one(
            "#ALLTEXT, .view-content, .recruit-content, .content, article, #contents"
        )
        title = clean_text(title_node.get_text(" ", strip=True) if title_node else "")
        content = clean_text(content_node.get_text(" ", strip=True) if content_node else "")
        if not title or not content:
            raise ParserError("job-inha: detail page requires login or its structure changed")
        identifier = hashlib.sha256(url.encode()).hexdigest()[:20]
        published_at = parse_local_datetime(soup.get_text(" ", strip=True))
        return Notice(
            id=f"{self.config.id}:{identifier}",
            source=self.config.id,
            source_name=self.config.name,
            title=title,
            url=url,
            category=classify_category(title, content),
            published_at=published_at,
            content=content,
            summary=content[:280],
            deadline_at=extract_deadline(
                content, reference_year=published_at.year if published_at else None
            ),
        )

    async def list_recent(self, limit: int = 20) -> tuple[list[Notice], int, int]:
        result = await self.fetcher.get(self.config.list_url)
        return (
            self.parse_list(result.text, result.url, limit),
            result.status_code,
            result.elapsed_ms,
        )

    async def get_notice(self, reference: str) -> Notice:
        if not reference.startswith(("https://", "http://")):
            raise ValueError("Job Inha details require the canonical URL returned by list/search")
        if urlparse(reference).hostname != "job.inha.ac.kr":
            raise ValueError("notice URL must belong to job.inha.ac.kr")
        result = await self.fetcher.get(reference)
        return self.parse_detail(result.text, result.url)
