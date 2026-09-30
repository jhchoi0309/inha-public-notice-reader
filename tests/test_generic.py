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


def test_startup_detail_supports_rich_text_body() -> None:
    adapter = GenericHtmlAdapter(SOURCE_BY_ID["inha-startup"], NoFetch())  # type: ignore[arg-type]
    notice = adapter.parse_detail(
        """
        <table class="base_Table_C"><thead><tr><th>창업 아이디어톤 안내</th></tr></thead></table>
        <div class="_bodyContent">전국 대학생을 대상으로 아이디어톤을 개최합니다.</div>
        """,
        "https://startup.inha.ac.kr/schedule/view.htm?menuId=510&id=1627",
    )
    assert notice.title == "창업 아이디어톤 안내"
    assert "아이디어톤을 개최" in (notice.content or "")


def test_startup_detail_falls_back_to_scoped_container() -> None:
    adapter = GenericHtmlAdapter(SOURCE_BY_ID["inha-startup"], NoFetch())  # type: ignore[arg-type]
    notice = adapter.parse_detail(
        """
        <div class="contbox">
          <table class="base_Table_C"><thead><tr><th>창업 프로그램 안내</th></tr></thead></table>
          <p>클라우드 환경에서도 공개 본문을 읽을 수 있습니다.</p>
        </div>
        """,
        "https://startup.inha.ac.kr/schedule/view.htm?menuId=510&id=1627",
    )
    assert notice.title == "창업 프로그램 안내"
    assert "공개 본문" in (notice.content or "")
