import pytest

from app.config import SOURCES
from app.service import NoticeService

pytestmark = pytest.mark.live


@pytest.mark.parametrize("source_id", ["inha-academic", "inha-ee", "job-inha"])
async def test_critical_source_returns_public_notices(source_id: str) -> None:
    service = NoticeService()
    try:
        result = await service.get_recent_notices(since_hours=None, source_ids=[source_id], limit=3)
    finally:
        await service.close()
    assert result["notices"]
    assert not result["source_failures"]


async def test_every_source_supports_public_list_to_detail() -> None:
    service = NoticeService()
    try:
        for source in SOURCES:
            notices, _, _ = await service.adapters[source.id].list_recent(1)
            assert notices, source.id
            detail = await service.adapters[source.id].get_notice(notices[0].url)
            assert detail.title, source.id
            assert detail.content, source.id
    finally:
        await service.close()
