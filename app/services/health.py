from __future__ import annotations

from app.config import SOURCES
from app.models import SourceHealth


class HealthStore:
    def __init__(self) -> None:
        self._items = {source.id: SourceHealth(source=source.id) for source in SOURCES}

    def get(self, source_id: str) -> SourceHealth:
        return self._items[source_id]

    def all(self) -> list[SourceHealth]:
        return list(self._items.values())
