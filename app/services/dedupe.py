from __future__ import annotations

import hashlib

from app.models import Notice
from app.services.parser_utils import normalize_title


def notice_fingerprint(notice: Notice) -> str:
    date = notice.published_at.date().isoformat() if notice.published_at else "unknown-date"
    deadline = notice.deadline_at.date().isoformat() if notice.deadline_at else "no-deadline"
    material = "|".join((normalize_title(notice.title), date, deadline))
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:24]


def deduplicate(notices: list[Notice]) -> list[Notice]:
    by_fingerprint: dict[str, Notice] = {}
    for notice in notices:
        fingerprint = notice_fingerprint(notice)
        existing = by_fingerprint.get(fingerprint)
        if existing is None:
            by_fingerprint[fingerprint] = notice
            continue
        if notice.source != existing.source and notice.source not in existing.also_seen_on:
            existing.also_seen_on.append(notice.source)
        if not existing.content and notice.content:
            existing.content = notice.content
            existing.attachments = notice.attachments
    return list(by_fingerprint.values())
