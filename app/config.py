from __future__ import annotations

import os

from app.models import SourceConfig

USER_AGENT = os.getenv(
    "INHA_NOTICE_USER_AGENT",
    "InhaPublicNoticeReader/0.1 (+read-only public notice aggregator)",
)
REQUEST_TIMEOUT_SECONDS = float(os.getenv("INHA_NOTICE_TIMEOUT", "15"))
MAX_CONCURRENCY = int(os.getenv("INHA_NOTICE_MAX_CONCURRENCY", "4"))

MAIN_NOTICE = "https://www.inha.ac.kr/bbs/kr/8/artclList.do"


SOURCES: tuple[SourceConfig, ...] = (
    SourceConfig(
        "inha-academic",
        "인하대학교 학사 공지",
        "https://www.inha.ac.kr/kr/950/subview.do",
        f"{MAIN_NOTICE}?bbsClSeq=77",
        "P0",
        notes="K2Web 공지사항의 학사 분류",
    ),
    SourceConfig(
        "inha-calendar",
        "인하대학교 학사일정",
        "https://www.inha.ac.kr/kr/912/subview.do",
        "https://www.inha.ac.kr/kr/912/subview.do",
        "P0",
        adapter="calendar",
        notes="연도별 학사일정 페이지",
    ),
    SourceConfig(
        "inha-ee",
        "인하대학교 전기전자공학부",
        "https://ee.inha.ac.kr/eee/index.do",
        "https://ee.inha.ac.kr/bbs/eee/3918/artclList.do",
        "P0",
        notes="통합 전기전자공학부 학부 공지",
    ),
    SourceConfig(
        "job-inha",
        "Job Inha",
        "https://job.inha.ac.kr/",
        "https://job.inha.ac.kr/Main/default.aspx",
        "P0",
        adapter="job",
        notes="공개 메인 페이지의 추천·일반채용·일경험 카드",
    ),
    SourceConfig(
        "inha-ipp",
        "인하대학교 IPP",
        "https://www.inha.ac.kr/kr/950/subview.do",
        f"{MAIN_NOTICE}?srchColumn=all&srchWrd=IPP",
        "P0",
        notes="독립 공개 도메인이 없어 대학 공지의 IPP 검색을 사용",
    ),
    SourceConfig(
        "inha-scholarship",
        "인하대학교 장학 공지",
        "https://www.inha.ac.kr/kr/950/subview.do",
        f"{MAIN_NOTICE}?bbsClSeq=215",
        "P0",
        notes="K2Web 공지사항의 장학 분류",
    ),
    SourceConfig(
        "inha-student",
        "인하대학교 학생지원",
        "https://www.inha.ac.kr/kr/950/subview.do",
        f"{MAIN_NOTICE}?srchColumn=all&srchWrd=%ED%95%99%EC%83%9D%EC%A7%80%EC%9B%90%ED%8C%80",
        "P1",
        notes="대학 공지의 학생지원팀 검색",
    ),
    SourceConfig(
        "inha-sw",
        "인하대학교 SW중심대학사업단",
        "https://swuniv.inha.ac.kr/swuniv/index.do",
        "https://swuniv.inha.ac.kr/bbs/swuniv/3113/artclList.do",
        "P1",
    ),
    SourceConfig(
        "inha-startup",
        "인하대학교 창업지원",
        "https://startup.inha.ac.kr/index.htm",
        "https://startup.inha.ac.kr/schedule/list.htm?menuId=510",
        "P1",
        adapter="generic",
        notes="공식 사이트가 메타 리프레시를 사용함; 게시판 경로 재검증 필요",
    ),
    SourceConfig(
        "inha-international",
        "인하대학교 국제처",
        "https://internationalcenter.inha.ac.kr/internationalcenter/index.do",
        "https://internationalcenter.inha.ac.kr/bbs/internationalcenter/2507/artclList.do",
        "P1",
    ),
    SourceConfig(
        "inha-rise",
        "인하대학교 RISE",
        "https://www.inha.ac.kr/kr/950/subview.do",
        f"{MAIN_NOTICE}?srchColumn=all&srchWrd=RISE",
        "P1",
        notes="공식 독립 사이트 확인 전 대학 공지 검색을 사용",
    ),
    SourceConfig(
        "inha-linc",
        "인하대학교 LINC",
        "http://linc.inha.ac.kr/",
        f"{MAIN_NOTICE}?srchColumn=all&srchWrd=LINC",
        "P1",
        notes="기존 사이트는 외부 iframe이므로 대학 공지 검색을 사용",
    ),
    SourceConfig(
        "inha-aix",
        "인하대학교 인공지능융합연구센터",
        "https://aix.inha.ac.kr/",
        "https://aix.inha.ac.kr/news/notice/",
        "P1",
        adapter="generic",
    ),
    SourceConfig(
        "inha-fvt",
        "인하대학교 미래자동차 사업단",
        "https://fvt.inha.ac.kr/fvt",
        "https://fvt.inha.ac.kr/fvt/board/5/1",
        "P1",
        adapter="generic",
    ),
    SourceConfig(
        "inha-semiconductor",
        "인하대학교 반도체 프로그램",
        "https://www.inha.ac.kr/kr/950/subview.do",
        f"{MAIN_NOTICE}?srchColumn=all&srchWrd=%EB%B0%98%EB%8F%84%EC%B2%B4",
        "P1",
        notes="현재 확인 가능한 대학 공지 검색을 사용",
    ),
    SourceConfig(
        "inha-ctlt",
        "인하대학교 교수학습개발센터",
        "https://ctlt.inha.ac.kr/",
        "https://ctlt.inha.ac.kr/ko/ctl_news/news",
        "P2",
        adapter="generic",
    ),
    SourceConfig(
        "inha-library",
        "정석학술정보관",
        "https://lib.inha.ac.kr/",
        "https://lib.inha.ac.kr/pyxis-api/1/bulletin-boards/1/bulletins",
        "P2",
        adapter="library",
    ),
)


SOURCE_BY_ID = {source.id: source for source in SOURCES}
