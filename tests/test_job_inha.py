from pathlib import Path

import pytest

from app.config import SOURCE_BY_ID
from app.models import Category
from app.sources.base import ParserError
from app.sources.job_inha import JobInhaAdapter


class NoFetch:
    pass


FIXTURES = Path(__file__).parent / "fixtures"


def adapter() -> JobInhaAdapter:
    return JobInhaAdapter(SOURCE_BY_ID["job-inha"], NoFetch())  # type: ignore[arg-type]


def test_parse_public_recruitment_card() -> None:
    notices = adapter().parse_list(
        (FIXTURES / "job_list.html").read_text(), "https://job.inha.ac.kr/Main/default.aspx"
    )
    assert len(notices) == 1
    assert notices[0].category == Category.INTERNSHIP
    assert (
        notices[0].url == "https://job.inha.ac.kr/Recruit/RecruitView.aspx?rcdx=abc123&modalChk=Y"
    )


def test_malformed_job_page_is_parser_error() -> None:
    with pytest.raises(ParserError):
        adapter().parse_list("<html></html>", "https://job.inha.ac.kr/")
