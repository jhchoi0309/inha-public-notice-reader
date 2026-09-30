# Inha Public Notice Reader

Read-only MCP server that retrieves and normalizes public notices from official Inha University websites. It is designed for a daily briefing flow and explicitly excludes I-Class, credentials, private student data, and write operations.

## Current scope

The registry represents all 17 requested public sources. Dedicated parsers cover:

- `inha-academic`: Inha K2Web academic notices
- `inha-ee`: current School of Electrical and Electronic Engineering K2Web notices
- `job-inha`: public server-rendered Job Inha recruitment cards
- `inha-calendar`: the university academic calendar
- `inha-library`: the public library bulletin JSON API

Other K2Web sources reuse the tested K2Web parser. The startup, AIX, future-vehicle, and teaching-and-learning sites use source-scoped selectors over their public HTML. Unexpected markup reports `PARSER_ERROR` rather than silently returning an empty list. See [docs/source-matrix.md](docs/source-matrix.md) for per-source verification state.

## Architecture

```text
ChatGPT / briefing
  -> Streamable HTTP MCP (/mcp)
  -> NoticeService (failure isolation, filtering, dedupe)
  -> source registry and adapters
  -> shared bounded async HTTP client
  -> official public Inha websites
```

There is no database in this initial version. `published_at` comes from the source page. A future persistence implementation may add `first_seen_at`, `last_seen_at`, and NEW/UPDATED/KNOWN state without changing the MCP tool surface.

## MCP tools

- `list_sources`
- `check_sources`
- `get_recent_notices`
- `get_notice`
- `search_notices`

All tools are marked read-only and open-world because they retrieve public internet data. Every aggregate response includes `source_failures`, so “no new notices” is distinguishable from “a source could not be checked.”

## Local development

Requires Python 3.12+.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
pytest -m live
inha-public-notice-reader
```

The MCP endpoint is `http://localhost:8080/mcp`. The server reads `PORT` for Cloud Run compatibility.

Environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `PORT` | `8080` | HTTP listen port |
| `LOG_LEVEL` | `INFO` | application log level |
| `INHA_NOTICE_TIMEOUT` | `15` | per-request timeout in seconds |
| `INHA_NOTICE_MAX_CONCURRENCY` | `4` | maximum simultaneous public-site requests |
| `INHA_NOTICE_USER_AGENT` | project identifier | polite HTTP user agent |

## Tests

`pytest` uses stored fixtures and does not require university sites to be online. It covers normalization, dates, deadlines, category rules, fingerprints, cross-source dedupe, K2Web list/detail/attachments, Job Inha cards, malformed markup, and the complete source registry.

`pytest -m live` is intentionally separate. It checks the three critical list flows and a list-to-detail path for all 17 real public sources.

## Docker

```bash
docker build -t inha-public-notice-reader .
docker run --rm -p 8080:8080 inha-public-notice-reader
```

The image uses a non-root user and does not include a browser runtime.

## Cloud Run

The production service is deployed from source with Cloud Build:

| Setting | Value |
| --- | --- |
| Project | `inha-public-notice-reader` |
| Region | `asia-northeast3` |
| Service | `inha-public-notice-reader` |
| Service URL | `https://inha-public-notice-reader-931874088638.asia-northeast3.run.app` |
| MCP endpoint | `https://inha-public-notice-reader-931874088638.asia-northeast3.run.app/mcp` |

```bash
gcloud run deploy inha-public-notice-reader \
  --source . \
  --region asia-northeast3 \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --concurrency 20 \
  --max-instances 3
```

The endpoint was verified with MCP `initialize`, `tools/list`, every read-only tool, and list-to-detail checks for all 17 sources. See [docs/deployment.md](docs/deployment.md) for the deployment and verification record.

The private **Inha Public Notice Reader** plugin (`0.1.1`) now binds a connected registered ChatGPT MCP app instead of a Desktop-only raw MCP declaration. Its existing identity and skill are preserved. See [docs/plugin.md](docs/plugin.md) for separate desktop and web runtime evidence. Rebuild the private package with:

```bash
python scripts/build_plugin_package.py \
  https://inha-public-notice-reader-931874088638.asia-northeast3.run.app/mcp
```

The script accepts only the verified production endpoint because the registered app dependency is bound to it; rebuilding does not create or reconfigure that app.

## ChatGPT connection

Open the [private plugin](https://chatgpt.com/plugins/plugins_6abc90057d1c8191a3fa06d4d61ab120) in the authenticated account, connect its required **Inha Public Notices MCP** app, and use **Try in chat** to start a fresh Work conversation with the plugin selected. The package references the registered app via `.app.json`. Confirm actual tool calls and representative queries in [docs/plugin.md](docs/plugin.md). A direct MCP client or local desktop execution does not prove web/cloud plugin binding.

## Adding an adapter

1. Add a `SourceConfig` entry in `app/config.py`.
2. Reuse `K2WebAdapter` only for the verified K2Web structure; otherwise add a source-specific adapter behind `SourceAdapter`.
3. Treat an unexpected zero-result parse as `ParserError`.
4. Add stored list and detail fixtures, including malformed HTML.
5. Add an opt-in live test and update `docs/source-matrix.md` only after running it.

## Known limitations

- No persistent first-seen/update history yet.
- Search is currently deterministic over recently fetched list pages, not a full historical index.
- Some requested organizations do not expose a current independent public board; their documented fallback is a scoped search of the official central notice board.
- The future-vehicle site omits its TLS intermediate certificate. Only requests to `fvt.inha.ac.kr` use the bundled official Thawte intermediate; it must be revalidated before its 2027-11-02 expiry.
- Public sites can time out intermittently; source failures must be surfaced even when other sources return notices.
- Detail references are source-specific: use normalized IDs for K2Web/Job sources and returned canonical URLs for generic/library sources. Central-board URLs can be ambiguous across configured sources.
