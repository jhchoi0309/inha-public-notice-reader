from __future__ import annotations

from datetime import date

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from app.models import Category
from app.service import NoticeService

service = NoticeService()
mcp = MCPServer(
    "inha-public-notice-reader",
    version="0.1.0",
    instructions=(
        "Read-only access to public Inha University notices. Check source health before "
        "concluding there are no updates. Use get_recent_notices first and fetch full content "
        "only for relevant records. Preserve original university URLs. I-Class is excluded."
    ),
)
READ_ONLY_OPEN_WORLD = ToolAnnotations(
    readOnlyHint=True,
    destructiveHint=False,
    openWorldHint=True,
)


def _parse_categories(values: list[str] | None) -> list[Category] | None:
    if values is None:
        return None
    return [Category(value) for value in values]


@mcp.tool(
    title="List Inha notice sources",
    annotations=READ_ONLY_OPEN_WORLD,
    structured_output=True,
)
def list_sources() -> dict[str, object]:
    """List configured public sources with priority and last known health."""
    return {"sources": service.list_sources()}


@mcp.tool(
    title="Check Inha notice sources",
    annotations=READ_ONLY_OPEN_WORLD,
    structured_output=True,
)
async def check_sources(sources: list[str] | None = None) -> dict[str, object]:
    """Check source availability and parser health; failures are not treated as empty updates."""
    return {"sources": await service.check_sources(sources)}


@mcp.tool(
    title="Get recent Inha notices",
    annotations=READ_ONLY_OPEN_WORLD,
    structured_output=True,
)
async def get_recent_notices(
    since_hours: int | None = 48,
    since_date: str | None = None,
    sources: list[str] | None = None,
    categories: list[str] | None = None,
    limit: int = 50,
    include_content: bool = False,
) -> dict[str, object]:
    """Get recent normalized notices and separately report sources that could not be checked."""
    if limit < 1 or limit > 100:
        raise ValueError("limit must be between 1 and 100")
    parsed_date = date.fromisoformat(since_date) if since_date else None
    return await service.get_recent_notices(
        since_hours=since_hours,
        since_date=parsed_date,
        source_ids=sources,
        categories=_parse_categories(categories),
        limit=limit,
        include_content=include_content,
    )


@mcp.tool(
    title="Get an Inha notice",
    annotations=READ_ONLY_OPEN_WORLD,
    structured_output=True,
)
async def get_notice(reference: str) -> dict[str, object]:
    """Get a full notice by its returned canonical URL or a source-supported normalized id."""
    notice = await service.get_notice(reference)
    return {"notice": notice.to_dict(include_content=True)}


@mcp.tool(
    title="Search Inha notices",
    annotations=READ_ONLY_OPEN_WORLD,
    structured_output=True,
)
async def search_notices(
    keyword: str,
    sources: list[str] | None = None,
    categories: list[str] | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    limit: int = 30,
) -> dict[str, object]:
    """Search normalized recent notices by keyword, source, category, and date range."""
    if limit < 1 or limit > 100:
        raise ValueError("limit must be between 1 and 100")
    return await service.search_notices(
        keyword,
        source_ids=sources,
        categories=_parse_categories(categories),
        date_from=date.fromisoformat(date_from) if date_from else None,
        date_to=date.fromisoformat(date_to) if date_to else None,
        limit=limit,
    )
