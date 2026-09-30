from pathlib import Path

import pytest

from app.config import SOURCE_BY_ID
from app.models import Category
from app.sources.base import ParserError
from app.sources.k2web import K2WebAdapter


class NoFetch:
    pass


FIXTURES = Path(__file__).parent / "fixtures"


def adapter() -> K2WebAdapter:
    return K2WebAdapter(SOURCE_BY_ID["inha-academic"], NoFetch())  # type: ignore[arg-type]


def test_parse_list() -> None:
    notices = adapter().parse_list(
        (FIXTURES / "k2_list.html").read_text(), "https://www.inha.ac.kr/kr/950/subview.do"
    )
    assert [notice.id for notice in notices] == ["inha-academic:45660", "inha-academic:45653"]
    assert notices[0].category == Category.ACADEMIC
    assert notices[1].category == Category.SCHOLARSHIP
    assert notices[0].published_at is not None


def test_parse_detail_and_attachment() -> None:
    notice = adapter().parse_detail(
        (FIXTURES / "k2_detail.html").read_text(),
        "https://www.inha.ac.kr/bbs/kr/8/45653/artclView.do",
    )
    assert notice.title == "국가장학금 신청 안내"
    assert notice.attachments[0].name == "신청서.hwp"
    assert notice.attachments[0].url.startswith("https://www.inha.ac.kr/")
    assert notice.deadline_at is not None and notice.deadline_at.day == 15


def test_empty_html_is_parser_error() -> None:
    with pytest.raises(ParserError):
        adapter().parse_list("<html><body>maintenance</body></html>", "https://www.inha.ac.kr/")


def test_detail_rejects_missing_body() -> None:
    with pytest.raises(ParserError):
        adapter().parse_detail("<h1>Title only</h1>", "https://www.inha.ac.kr/notice/1")


async def test_filtered_k2_list_uses_post_form() -> None:
    class FakeResult:
        text = (FIXTURES / "k2_list.html").read_text()
        url = "https://www.inha.ac.kr/bbs/kr/8/artclList.do"
        status_code = 200
        elapsed_ms = 1

    class FakeFetcher:
        received: tuple[str, dict[str, str]] | None = None

        async def post_form(self, url: str, data: dict[str, str]) -> FakeResult:
            self.received = (url, data)
            return FakeResult()

    fetcher = FakeFetcher()
    filtered_adapter = K2WebAdapter(SOURCE_BY_ID["inha-academic"], fetcher)  # type: ignore[arg-type]
    notices, _, _ = await filtered_adapter.list_recent(2)
    assert len(notices) == 2
    assert fetcher.received == (
        "https://www.inha.ac.kr/bbs/kr/8/artclList.do",
        {"bbsClSeq": "77"},
    )


def test_fallback_source_id_uses_list_host_for_detail() -> None:
    fallback_adapter = K2WebAdapter(SOURCE_BY_ID["inha-linc"], NoFetch())  # type: ignore[arg-type]
    assert fallback_adapter._reference_url("inha-linc:40620") == (
        "https://www.inha.ac.kr/bbs/kr/8/40620/artclView.do"
    )
