# Private plugin integration

## Current release

The official Plugin Creator created this plugin once and metadata read-back confirmed its current release:

| Field | Value |
| --- | --- |
| Display name | Inha Public Notice Reader |
| Package name | `inha-public-notice-reader` |
| Version | `0.1.0` |
| Scope / discoverability | `USER` / `PRIVATE` |
| Plugin ID | `plugins_6abc90057d1c8191a3fa06d4d61ab120` |
| Release / current / latest release ID | `pluginrel_6abc90071ad88191b7cbd5389f65f0f9` |
| Plugin URL | https://chatgpt.com/plugins/plugins_6abc90057d1c8191a3fa06d4d61ab120 |
| MCP transport | `streamable-http` |
| Production endpoint | `https://inha-public-notice-reader-931874088638.asia-northeast3.run.app/mcp` |
| Cloud Run region / revision | `asia-northeast3` / `inha-public-notice-reader-00005-gm6` |

Creation and package validation passed. The user installed the plugin, after which all five `mcp__inha_public_notices__*` tools became available and were successfully executed in this conversation. **Installation, connection, and actual plugin-to-MCP execution are verified.** The plugin page also displays its one MCP server and one skill. No backend code or Cloud Run revision was changed during integration.

The plugin only reads public university information. It does not access I-Class, student accounts, credentials, private records, or university write operations. Search covers fetched recent list pages, not a complete historical index.

## Build and validation

```bash
python scripts/build_plugin_package.py \
  https://inha-public-notice-reader-931874088638.asia-northeast3.run.app/mcp
```

The generated archive is ignored under `plugin-dist/`. Inspection confirmed exactly one root with only `plugin.json`, `mcp.json`, and `skills/inha-public-notices/SKILL.md`. JSON parsing, semantic version, short-description length, matching skill frontmatter, exact HTTPS endpoint, and absence of symlinks, local absolute paths, unrelated code, and credentials were checked. Plugin Creator accepted the package and the stored release is `0.1.0`.

## Installation and acceptance

In the authenticated account, open the private plugin link, use **Open in desktop app**, and install/connect the plugin. Confirm discovery of `list_sources`, `check_sources`, `get_recent_notices`, `get_notice`, and `search_notices` through that installed integration.

Run these queries through the plugin and inspect actual tool calls, not only synthesized answers:

| Flow | Required evidence |
| --- | --- |
| All source health | `check_sources`: 17 meaningful statuses; report any non-OK coverage |
| Recent university briefing | `get_recent_notices`; structured notices and official URLs |
| Electrical / Electronic Engineering | Source filter `inha-ee` |
| Job Inha recruitment | Source filter `job-inha`; working normalized detail ID |
| Scholarships | `inha-scholarship` or `SCHOLARSHIP` category |
| AI competitions / programs | `search_notices`; inspect relevance without inventing matches |
| Future range | `since_date=2099-01-01`: zero notices, successful checks, separate failures |
| Selected detail | `get_notice`: body, metadata, official URL, attachment metadata when present |

Use recent lists before selectively fetching details. Source failures mean unavailable coverage, not no updates. Do not claim comprehensive coverage when sources fail. A direct MCP handshake and tool-call test is a separate backend check, not proof these plugin acceptance flows passed.

## Verified execution record

On 2026-09-30 (Asia/Seoul), after installation:

- All five tools were discoverable and actually called through **Inha Public Notice Reader**, rather than substituting direct HTTP requests.
- `list_sources` returned 17 sources; `check_sources` returned 17 `OK` statuses with successful HTTP and parser checks.
- The default recent briefing returned 5 notices with 17 checked sources. An initial call exposed a startup-source `TIMEOUT`; the selective startup retry and subsequent full briefing succeeded with zero failures.
- Source-filtered Electrical / Electronic Engineering, Job Inha, scholarship, and IPP queries each returned 3 notices without failures. Academic notices were also checked separately.
- AI search returned 5 results, including an AIoT exhibition, AI/data bootcamp, autonomous-driving SW course, and AI-POT support program; zero source failures. This verifies relevant programs, not that every result is a competition.
- The `2099-01-01` query returned 0 notices, 0 source failures, and 17 checked sources.
- All 17 sources passed list-to-detail retrieval through plugin tools, with non-empty bodies and official URLs. Scholarship detail returned 2 attachments (HWP/PDF); other sources also returned attachment metadata where present.
- Before installation, direct production MCP `initialize` and `tools/list` also passed; all five tools had read-only/non-destructive annotations.

Detail references are source-specific: K2Web and Job sources support returned normalized IDs, while generic sources and the library require their returned canonical URLs. Central-board canonical URLs can match several configured sources and therefore require the normalized ID to avoid ambiguity. Unsupported reference formats were rejected during testing; correct formats succeeded. Do not infer that every adapter accepts both formats.

Startup-source timeouts were intermittent and correctly represented as partial failures, not empty successful updates. Latest retries passed, but source availability is not guaranteed permanently. Search remains limited to fetched recent pages; I-Class and private university data remain excluded.

## Update procedure

Do not create another plugin for an update. Read metadata/files for the exact plugin ID above, increment the manifest version for package changes, rebuild and inspect the archive, then use Plugin Creator's update operation with this existing ID. Read back the new release and preserve `USER` / `PRIVATE` audience.

Backend-only changes require backend tests and remote verification before reconnecting/refreshing tool discovery. Package or skill changes require an updated plugin release and repeat affected installed-plugin flows. Do not redeploy Cloud Run merely for packaging changes. Diagnose endpoint, transport, installation/connection, handshake, and tool schemas before changing backend code.
