from __future__ import annotations

import hashlib
import re
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from app.models import Attachment, Notice
from app.services.parser_utils import (
    classify_category,
    clean_text,
    extract_deadline,
    parse_local_datetime,
)
from app.sources.base import ParserError, SourceAdapter

DATE_TEXT_RE = re.compile(r"20\d{2}[.\-/년]\s*\d{1,2}[.\-/월]\s*\d{1,2}")

DETAIL_SELECTORS = {
    "inha-startup": (".base_Table_C thead th", ".html_cont, ._bodyContent, .contbox"),
    "inha-aix": (".aix-post__title", ".aix-post__body"),
    "inha-fvt": (".board-view-title h4", "#IContents_divView"),
    "inha-ctlt": ("article[data-role='post'] .header h5", "#ModuleBoardunivBodyPrintBox"),
}


class GenericHtmlAdapter(SourceAdapter):
    def parse_list(self, html: str, base_url: str, limit: int = 20) -> list[Notice]:
        soup = BeautifulSoup(html, "lxml")
        notices: list[Notice] = []
        seen: set[str] = set()
        board_links = soup.select("#tablelist tbody tr a[href]")
        links = board_links or soup.select("a[href]")
        for link in links:
            href = link.get("href")
            title = clean_text(link.get_text(" ", strip=True))
            if not isinstance(href, str) or len(title) < 4:
                continue
            container = link.find_parent(["li", "tr", "article", "dl", "div"])
            context = clean_text(container.get_text(" ", strip=True) if container else title)
            if not DATE_TEXT_RE.search(context):
                continue
            url = urljoin(base_url, href)
            if url in seen or urlparse(url).hostname != urlparse(base_url).hostname:
                continue
            published_at = parse_local_datetime(context)
            identifier = hashlib.sha256(url.encode()).hexdigest()[:20]
            notices.append(
                Notice(
                    id=f"{self.config.id}:{identifier}",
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
            seen.add(url)
            if len(notices) >= limit:
                break
        if not notices:
            raise ParserError(
                f"{self.config.id}: response contained no recognizable dated notice links"
            )
        return notices

    def parse_detail(self, html: str, url: str) -> Notice:
        soup = BeautifulSoup(html, "lxml")
        selectors = DETAIL_SELECTORS.get(self.config.id)
        if selectors:
            title_node = soup.select_one(selectors[0])
            content_node = soup.select_one(selectors[1])
        else:
            title_node = soup.select_one(
                ".entry-title, .board-title, h1, h2, h3, .title, .subject"
            )
            content_node = soup.select_one(
                ".entry-content, .board-content, article, .content, .contents, "
                ".view-content, .board-view, .fr-view"
            )
        title = clean_text(title_node.get_text(" ", strip=True) if title_node else "")
        content = clean_text(content_node.get_text(" ", strip=True) if content_node else "")
        if content_node and not content:
            images = [
                f"{clean_text(image.get('alt', '이미지 공지'))}: {urljoin(url, image['src'])}"
                for image in content_node.select("img[src]")
            ]
            content = "\n".join(images)
        if not title or not content:
            raise ParserError(f"{self.config.id}: detail structure not recognized")
        attachments: list[Attachment] = []
        for link in soup.select('a[href*="download"], a[href*="file"]'):
            href = link.get("href")
            if isinstance(href, str):
                attachments.append(
                    Attachment(
                        clean_text(link.get_text(" ", strip=True)) or "attachment",
                        urljoin(url, href),
                    )
                )
        published_at = parse_local_datetime(soup.get_text(" ", strip=True))
        return Notice(
            id=f"{self.config.id}:{hashlib.sha256(url.encode()).hexdigest()[:20]}",
            source=self.config.id,
            source_name=self.config.name,
            title=title,
            url=url,
            category=classify_category(title, content),
            published_at=published_at,
            content=content,
            summary=content[:280],
            attachments=attachments,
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
            raise ValueError("generic source details require a canonical URL")
        if urlparse(reference).hostname != urlparse(self.config.official_url).hostname:
            raise ValueError("notice URL must belong to its configured official host")
        result = await self.fetcher.get(reference)
        return self.parse_detail(result.text, result.url)
