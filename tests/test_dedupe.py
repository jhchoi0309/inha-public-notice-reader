from datetime import datetime

from app.models import Notice
from app.services.dedupe import deduplicate, notice_fingerprint
from app.services.parser_utils import SEOUL


def notice(source: str, title: str, day: int = 29) -> Notice:
    return Notice(
        id=f"{source}:1",
        source=source,
        source_name=source,
        title=title,
        url=f"https://{source}.example/1",
        published_at=datetime(2026, 9, day, tzinfo=SEOUL),
    )


def test_fingerprint_ignores_notice_marker_and_punctuation() -> None:
    assert notice_fingerprint(notice("a", "[공지] 장학금 신청 안내")) == notice_fingerprint(
        notice("b", "장학금 신청 안내!")
    )


def test_dedupe_preserves_cross_post_source() -> None:
    merged = deduplicate([notice("a", "장학금 신청 안내"), notice("b", "장학금 신청 안내")])
    assert len(merged) == 1
    assert merged[0].also_seen_on == ["b"]


def test_dedupe_keeps_same_title_on_different_dates() -> None:
    assert len(deduplicate([notice("a", "행사 안내", 28), notice("b", "행사 안내", 29)])) == 2
