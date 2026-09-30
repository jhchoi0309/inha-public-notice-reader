from datetime import datetime

from app.models import Category
from app.services.parser_utils import (
    SEOUL,
    classify_category,
    extract_deadline,
    normalize_title,
    parse_local_datetime,
)


def test_normalize_title_removes_punctuation_and_notice_marker() -> None:
    assert normalize_title("[공지]  2026-2학기, 수강 신청!") == "2026 2학기 수강 신청"


def test_parse_local_datetime_is_seoul_aware() -> None:
    assert parse_local_datetime("2026.09.29. 14:30") == datetime(2026, 9, 29, 14, 30, tzinfo=SEOUL)


def test_extract_deadline_from_korean_text() -> None:
    assert extract_deadline("접수: 2026.10.01. ~ 2026.10.15.까지") == datetime(
        2026, 10, 15, tzinfo=SEOUL
    )


def test_category_rules_are_deterministic() -> None:
    assert classify_category("2026 반도체 공정실습 참가자 모집") == Category.SEMICONDUCTOR
    assert classify_category("국가장학금 신청") == Category.SCHOLARSHIP
