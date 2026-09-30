from app.config import SOURCE_BY_ID
from app.models import Category
from app.sources.library import LibraryAdapter


class NoFetch:
    pass


def adapter() -> LibraryAdapter:
    return LibraryAdapter(SOURCE_BY_ID["inha-library"], NoFetch())  # type: ignore[arg-type]


def test_parse_library_list_and_attachment() -> None:
    payload = {
        "success": True,
        "data": {
            "list": [
                {
                    "id": 1845,
                    "title": "연구동향분석 포스터 경진대회 안내",
                    "dateCreated": "2026-09-28 09:21:22",
                    "lastUpdated": "2026-09-29 15:52:29",
                    "attachments": [
                        {
                            "logicalName": "안내.pdf",
                            "fileType": "application/pdf",
                            "originalImageUrl": "/attachments/BULLETIN/file-id",
                        }
                    ],
                }
            ]
        },
    }
    notice = adapter().parse_list(payload)[0]
    assert notice.id == "inha-library:1845"
    assert notice.category == Category.COMPETITION
    assert notice.attachments[0].content_type == "application/pdf"


def test_parse_library_detail_strips_html() -> None:
    payload = {
        "success": True,
        "data": {
            "id": 1848,
            "title": "논문 작성 교육",
            "content": "<div>신청 기한: <b>2026년 10월 2일까지</b></div>",
            "dateCreated": "2026-09-29 15:14:07",
            "lastUpdated": "2026-09-29 15:14:07",
            "attachments": [],
        },
    }
    notice = adapter().parse_detail(payload)
    assert notice.content == "신청 기한: 2026년 10월 2일까지"
    assert notice.deadline_at is not None and notice.deadline_at.day == 2
