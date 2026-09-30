from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

from app.models import Category

SEOUL = ZoneInfo("Asia/Seoul")
SPACE_RE = re.compile(r"\s+")
DATE_RE = re.compile(r"(?<!\d)(20\d{2})[.\-/년]\s*(\d{1,2})[.\-/월]\s*(\d{1,2})")
SHORT_DATE_RE = re.compile(r"(?<!\d)(\d{1,2})[.\-/]\s*(\d{1,2})(?!\d)")
DEADLINE_MARKER_RE = re.compile(r"(?:마감|접수|신청|모집|~|까지)", re.IGNORECASE)


def clean_text(value: str | None) -> str:
    return SPACE_RE.sub(" ", unicodedata.normalize("NFKC", value or "")).strip()


def normalize_title(title: str) -> str:
    value = clean_text(title).casefold()
    value = re.sub(r"\[(?:공지|안내|재공지|수정|필독)\]", " ", value)
    value = re.sub(r"[^0-9a-z가-힣]+", " ", value)
    return SPACE_RE.sub(" ", value).strip()


def parse_local_datetime(value: str | None, *, default_year: int | None = None) -> datetime | None:
    text = clean_text(value)
    match = DATE_RE.search(text)
    if match:
        year, month, day = map(int, match.groups())
    else:
        short = SHORT_DATE_RE.search(text)
        if not short or default_year is None:
            return None
        year = default_year
        month, day = map(int, short.groups())
    time_match = re.search(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)", text)
    hour, minute = map(int, time_match.groups()) if time_match else (0, 0)
    try:
        return datetime(year, month, day, hour, minute, tzinfo=SEOUL)
    except ValueError:
        return None


def extract_deadline(text: str, *, reference_year: int | None = None) -> datetime | None:
    normalized = clean_text(text)
    if not DEADLINE_MARKER_RE.search(normalized):
        return None
    candidates: list[datetime] = []
    for match in DATE_RE.finditer(normalized):
        parsed = parse_local_datetime(match.group(0), default_year=reference_year)
        if parsed:
            candidates.append(parsed)
    if not candidates and reference_year is not None:
        for match in SHORT_DATE_RE.finditer(normalized):
            parsed = parse_local_datetime(match.group(0), default_year=reference_year)
            if parsed:
                candidates.append(parsed)
    return max(candidates) if candidates else None


CATEGORY_RULES: tuple[tuple[Category, tuple[str, ...]], ...] = (
    (Category.SCHOLARSHIP, ("장학", "학자금")),
    (Category.INTERNSHIP, ("인턴", "현장실습", "ipp", "일학습병행")),
    (Category.SEMICONDUCTOR, ("반도체", "fab", "공정실습")),
    (Category.AI_SW, ("인공지능", " ai ", "sw", "소프트웨어", "데이터")),
    (Category.COMPETITION, ("공모전", "경진대회", "해커톤", "대회")),
    (Category.STARTUP, ("창업", "스타트업")),
    (Category.INTERNATIONAL, ("교환학생", "국제", "해외", "유학")),
    (Category.CAREER, ("채용", "취업", "모집공고", "기업설명회")),
    (Category.ACADEMIC, ("수강", "졸업", "학사", "등록", "시험", "학점")),
    (Category.EDUCATION, ("교육", "특강", "워크숍", "세미나")),
    (Category.INDUSTRY_COOP, ("산학", "기업연계", "linc", "rise")),
    (Category.STUDENT_SUPPORT, ("학생지원", "복지", "상담")),
    (Category.RESEARCH, ("연구", "논문", "학술")),
    (Category.EVENT, ("행사", "축제", "캠프")),
)


def classify_category(title: str, content: str | None = None) -> Category:
    haystack = f" {clean_text(title).casefold()} {clean_text(content).casefold()} "
    for category, keywords in CATEGORY_RULES:
        if any(keyword in haystack for keyword in keywords):
            return category
    return Category.OTHER
