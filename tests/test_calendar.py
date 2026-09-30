from pathlib import Path

from app.config import SOURCE_BY_ID
from app.models import Category
from app.sources.calendar import CalendarAdapter


class NoFetch:
    pass


def test_parse_calendar_entries() -> None:
    adapter = CalendarAdapter(SOURCE_BY_ID["inha-calendar"], NoFetch())  # type: ignore[arg-type]
    html = (Path(__file__).parent / "fixtures" / "calendar.html").read_text()
    notices = adapter.parse_list(html, "https://www.inha.ac.kr/kr/912/subview.do")
    assert len(notices) == 2
    assert notices[0].title == "수강신청 변경"
    assert notices[0].category == Category.ACADEMIC
    assert notices[0].published_at is not None and notices[0].published_at.month == 9
