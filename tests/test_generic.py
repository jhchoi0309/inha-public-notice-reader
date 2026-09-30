from pathlib import Path

from app.config import SOURCE_BY_ID
from app.sources.generic import GenericHtmlAdapter


class NoFetch:
    pass


def test_date_may_be_a_sibling_of_title_link() -> None:
    adapter = GenericHtmlAdapter(SOURCE_BY_ID["inha-ctlt"], NoFetch())  # type: ignore[arg-type]
    html = (Path(__file__).parent / "fixtures" / "generic_list.html").read_text()
    notices = adapter.parse_list(html, "https://ctlt.inha.ac.kr/ko/ctl_news/news")
    assert len(notices) == 1
    assert notices[0].published_at is not None
