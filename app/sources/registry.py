from __future__ import annotations

from app.config import SOURCES
from app.services.fetcher import Fetcher
from app.sources.base import SourceAdapter
from app.sources.calendar import CalendarAdapter
from app.sources.generic import GenericHtmlAdapter
from app.sources.job_inha import JobInhaAdapter
from app.sources.k2web import K2WebAdapter
from app.sources.library import LibraryAdapter


def build_registry(fetcher: Fetcher) -> dict[str, SourceAdapter]:
    adapter_types: dict[str, type[SourceAdapter]] = {
        "calendar": CalendarAdapter,
        "generic": GenericHtmlAdapter,
        "job": JobInhaAdapter,
        "k2web": K2WebAdapter,
        "library": LibraryAdapter,
    }
    return {source.id: adapter_types[source.adapter](source, fetcher) for source in SOURCES}
