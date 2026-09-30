from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any


class Category(StrEnum):
    ACADEMIC = "ACADEMIC"
    CAREER = "CAREER"
    INTERNSHIP = "INTERNSHIP"
    SCHOLARSHIP = "SCHOLARSHIP"
    COMPETITION = "COMPETITION"
    EDUCATION = "EDUCATION"
    AI_SW = "AI_SW"
    SEMICONDUCTOR = "SEMICONDUCTOR"
    STARTUP = "STARTUP"
    INTERNATIONAL = "INTERNATIONAL"
    INDUSTRY_COOP = "INDUSTRY_COOP"
    STUDENT_SUPPORT = "STUDENT_SUPPORT"
    EVENT = "EVENT"
    RESEARCH = "RESEARCH"
    OTHER = "OTHER"


class SourceStatus(StrEnum):
    UNKNOWN = "UNKNOWN"
    OK = "OK"
    DEGRADED = "DEGRADED"
    BLOCKED = "BLOCKED"
    PARSER_ERROR = "PARSER_ERROR"
    HTTP_ERROR = "HTTP_ERROR"
    TIMEOUT = "TIMEOUT"


@dataclass(slots=True)
class Attachment:
    name: str
    url: str
    content_type: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class Notice:
    id: str
    source: str
    source_name: str
    title: str
    url: str
    category: Category = Category.OTHER
    published_at: datetime | None = None
    updated_at: datetime | None = None
    content: str | None = None
    summary: str | None = None
    attachments: list[Attachment] = field(default_factory=list)
    deadline_at: datetime | None = None
    tags: list[str] = field(default_factory=list)
    first_seen_at: datetime | None = None
    last_seen_at: datetime | None = None
    also_seen_on: list[str] = field(default_factory=list)

    def to_dict(self, *, include_content: bool = True) -> dict[str, Any]:
        result = asdict(self)
        for key in ("published_at", "updated_at", "deadline_at", "first_seen_at", "last_seen_at"):
            value = result[key]
            result[key] = value.isoformat() if value else None
        result["category"] = self.category.value
        result["attachments"] = [attachment.to_dict() for attachment in self.attachments]
        if not include_content:
            result.pop("content")
        return result


@dataclass(slots=True, frozen=True)
class SourceConfig:
    id: str
    name: str
    official_url: str
    list_url: str
    priority: str
    adapter: str = "k2web"
    expected_minimum: int = 1
    notes: str = ""


@dataclass(slots=True)
class SourceHealth:
    source: str
    status: SourceStatus = SourceStatus.UNKNOWN
    last_attempted_at: datetime | None = None
    last_successful_at: datetime | None = None
    http_status: int | None = None
    parser_result_count: int | None = None
    failure_message: str | None = None
    latency_ms: int | None = None

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["status"] = self.status.value
        for key in ("last_attempted_at", "last_successful_at"):
            value = result[key]
            result[key] = value.isoformat() if value else None
        return result
