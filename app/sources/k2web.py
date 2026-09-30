from __future__ import annotations

import hashlib
import re
from urllib.parse import parse_qsl, urljoin, urlparse, urlunparse

from bs4 import BeautifulSoup

from app.models import Attachment, Notice
from app.services.parser_utils import (
    classify_category,
    clean_text,
    extract_deadline,
    parse_local_datetime,
)
from app.sources.base import ParserError, SourceAdapter

ARTCL_RE = re.compile(r"/bbs/[^/]+/\d+/(\d+)/artclView\.do")


class K2WebAdapter(SourceAdapter):
    def parse_list(self, html: str, base_url: str, limit: int = 20) -> list[Notice]:
        soup = BeautifulSoup(html, "lxml")
        notices: list[Notice] = []
        seen_urls: set[str] = set()
        regular_links = soup.select('tr:not(.headline) a[href*="artclView.do"]')
        links = regular_links or soup.select('a[href*="artclView.do"]')
        for link in links:
            href = link.get("href")
            if not isinstance(href, str):
                continue
            url = urljoin(base_url, href)
            if url in seen_urls:
                continue
            title = clean_text(link.get_text(" ", strip=True))
            if not title:
                continue
            row = link.find_parent("tr")
            date_text = ""
            if row:
                date_node = row.select_one("._artclTdRdate")
                date_text = (
                    date_node.get_text(" ", strip=True)
                    if date_node
                    else row.get_text(" ", strip=True)
                )
            published_at = parse_local_datetime(date_text)
            identifier = self._notice_id(url)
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
            seen_urls.add(url)
            if len(notices) >= limit:
                break
        if not notices:
            raise ParserError(f"{self.config.id}: no K2Web notice links found")
        return notices

    def parse_detail(self, html: str, url: str) -> Notice:
        soup = BeautifulSoup(html, "lxml")
        title_node = soup.select_one("._artclViewTitle, .artclViewTitle, h1, h2")
        content_node = soup.select_one(
            "._artclViewContent, .artclViewContent, .view-con, .fr-view, .artclView, article"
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
            raise ParserError(f"{self.config.id}: notice detail structure not found")
        published_node = soup.select_one("._artclViewRdate, .artclViewRdate, .date, time")
        published_at = parse_local_datetime(
            published_node.get_text(" ", strip=True)
            if published_node
            else soup.get_text(" ", strip=True)
        )
        attachments: list[Attachment] = []
        for link in soup.select('a[href*="download.do"], a[href*="atchmnfl"], a[href*="fileDown"]'):
            href = link.get("href")
            if not isinstance(href, str):
                continue
            name = clean_text(link.get_text(" ", strip=True)) or "attachment"
            attachments.append(Attachment(name=name, url=urljoin(url, href)))
        return Notice(
            id=f"{self.config.id}:{self._notice_id(url)}",
            source=self.config.id,
            source_name=self.config.name,
            title=title,
            url=url,
            category=classify_category(title, content),
            published_at=published_at,
            content=content,
            summary=content[:280] if content else None,
            attachments=attachments,
            deadline_at=extract_deadline(
                content, reference_year=published_at.year if published_at else None
            ),
        )

    async def list_recent(self, limit: int = 20) -> tuple[list[Notice], int, int]:
        parsed = urlparse(self.config.list_url)
        form_data = dict(parse_qsl(parsed.query))
        if form_data:
            plain_url = urlunparse(parsed._replace(query=""))
            result = await self.fetcher.post_form(plain_url, form_data)
        else:
            result = await self.fetcher.get(self.config.list_url)
        return (
            self.parse_list(result.text, result.url, limit),
            result.status_code,
            result.elapsed_ms,
        )

    async def get_notice(self, reference: str) -> Notice:
        url = self._reference_url(reference)
        result = await self.fetcher.get(url)
        return self.parse_detail(result.text, result.url)

    def _reference_url(self, reference: str) -> str:
        if reference.startswith(("https://", "http://")):
            parsed = urlparse(reference)
            allowed_hosts = {
                urlparse(self.config.official_url).hostname,
                urlparse(self.config.list_url).hostname,
            }
            if parsed.hostname not in allowed_hosts:
                raise ValueError("notice URL must belong to its configured official host")
            return reference
        prefix = f"{self.config.id}:"
        if reference.startswith(prefix):
            article_id = reference.removeprefix(prefix)
            list_path = urlparse(self.config.list_url).path
            match = re.match(r"(/bbs/[^/]+/\d+)/", list_path + "/")
            if match and article_id.isdigit():
                return urljoin(
                    self.config.official_url, f"{match.group(1)}/{article_id}/artclView.do"
                )
        raise ValueError("use a normalized notice id or canonical source URL")

    @staticmethod
    def _notice_id(url: str) -> str:
        match = ARTCL_RE.search(url)
        if match:
            return match.group(1)
        return hashlib.sha256(url.encode("utf-8")).hexdigest()[:20]
