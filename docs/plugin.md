# Private plugin integration

## Current release

The official Plugin Creator created this plugin once and metadata read-back confirmed its current release:

| Field | Value |
| --- | --- |
| Display name | Inha Public Notice Reader |
| Package name | `inha-public-notice-reader` |
| Version | `0.1.1` |
| Scope / discoverability | `USER` / `PRIVATE` |
| Plugin ID | `plugins_6abc90057d1c8191a3fa06d4d61ab120` |
| Release / current / latest release ID | `pluginrel_6abc9fd4801c8191a59bdd4f18257017` |
| Plugin URL | https://chatgpt.com/plugins/plugins_6abc90057d1c8191a3fa06d4d61ab120 |
| MCP transport | `streamable-http` |
| Registered app name | Inha Public Notices MCP |
| App dependency ID | `asdk_app_6abc9e575500819186fe263b43ddcf51` |
| Registered app URL | https://chatgpt.com/plugins/plugin_asdk_app_6abc9e575500819186fe263b43ddcf51 |
| Production endpoint | `https://inha-public-notice-reader-931874088638.asia-northeast3.run.app/mcp` |
| Cloud Run region / revision | `asia-northeast3` / `inha-public-notice-reader-00005-gm6` |

The existing private plugin was updated in place with guarded release semantics; no duplicate package plugin was created. Its one required registered app is connected and its original skill is preserved. No backend code or Cloud Run revision was changed.

## Runtime-binding repair

Version 0.1.0 worked in the local desktop runtime, but that did not prove web/cloud execution. Its raw remote MCP declaration made the imported package Desktop-only, even though the endpoint was HTTPS. The manually configured `inha_public_notices_mcp` was a local Codex MCP entry, not a registered ChatGPT cloud app.

The current [official plugin-management documentation](https://learn.chatgpt.com/docs/enterprise/plugin-management) distinguishes raw MCP packages from registered app dependencies. A separate underlying MCP app was registered once with user approval and connected to the unchanged public endpoint (authentication: None). The dependency uses its verified `asdk_app_...` ID, not the page's `plugin_asdk_app_...` identifier.

The root manifest now declares `extensions.com.openai.apps: "./.app.json"`; the compatibility manifest declares `apps: "./.app.json"` and no `mcpServers`. Both legacy MCP files contain empty `mcpServers` objects, explicitly clearing stored declarations during an update rather than assuming omitted files are deleted. The [official package specification](https://developers.openai.com/plugins/build/plugins) states that raw MCP discovery is not disabled by an overlay and inline extensions replace overlay settings.

The plugin only reads public university information. It does not access I-Class, student accounts, credentials, private records, or university write operations. Search covers fetched recent list pages, not a complete historical index.

## Build and validation

```bash
python scripts/build_plugin_package.py \
  https://inha-public-notice-reader-931874088638.asia-northeast3.run.app/mcp
```

The generated versioned archive is ignored under `plugin-dist/`. It has one root containing `plugin.json`, `.app.json`, `.codex-plugin/plugin.json`, empty `mcp.json` and `.mcp.json`, and the original skill. JSON parsing, matching manifest versions/interface, required verified app ID, short-description length, skill frontmatter, and absence of symlinks, local absolute paths, unrelated code, and credentials were checked. Plugin Creator accepted 0.1.1 and metadata/files were read back. The builder accepts only the production endpoint because the registered app is fixed to that endpoint; it does not register apps or change their URLs. `tests/test_plugin_package.py` prevents reintroducing a nonempty raw MCP declaration.

## Installation and acceptance

In the authenticated account, open the private plugin link, confirm the required app is connected, and use **Try in chat** to start a fresh Work conversation with **@Inha Public Notice Reader** selected. Confirm discovery and actual execution of `list_sources`, `check_sources`, `get_recent_notices`, `get_notice`, and `search_notices`. The current page no longer redirects testing to a Desktop-only installation.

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

### Historical desktop verification (0.1.0)

On 2026-09-30 (Asia/Seoul), after desktop installation (not proof of cloud runtime binding):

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

### Actual web Work verification (0.1.1)

On 2026-09-30, the registered app first passed all five tools in a [direct cloud-app diagnostic Work conversation](https://chatgpt.com/c/6abc9ea7-d428-83ee-9101-33b49fd3236e). The updated **existing package plugin** was then explicitly selected from its **Try in chat** action in a separate [fresh web Work conversation](https://chatgpt.com/c/6abca10c-1774-83ee-bbdf-b7d3791bc55b). Expanded execution records show **Used Inha Public Notices MCP** and the list, health, recent, search, and detail operations. Generic web search and direct HTTP were not used as substitutes.

| Actual plugin flow | Observed result |
| --- | --- |
| `list_sources` | 17 sources |
| `check_sources` | 17/17 OK, HTTP 200 and meaningful parsed rows |
| `get_recent_notices`, default | 3 notices, 17 checked; initial startup TIMEOUT separately reported |
| Academic, EE, Job Inha, IPP, scholarship filters | Each returned 3 notices, 1 checked source, 0 failures |
| `search_notices`, AI | 5 results; initial startup TIMEOUT separately reported; response has no checked-source-count field |
| Startup-only selective retry | 3 notices, 1 checked, 0 failures |
| `get_notice`, scholarship | Normalized ID `inha-scholarship:45670` returned title, body, source, official URL and 2 HWPX attachment URLs |
| Future range `2099-01-01` | Initial response: 0 notices, 17 checked, 1 startup TIMEOUT; this is partial unavailable coverage, not a successful all-source empty result |

In the same actual plugin Work conversation, the affected aggregate flows were re-run once: default recent returned 3 notices and 17 checked sources with 1 startup TIMEOUT; AI search returned 5 notices with 1 startup TIMEOUT. **The full future-date re-query itself returned 0 notices, 17 checked sources, and `source_failures=[]`.** That successful empty result was not manufactured by merging selective retries. General recent/search availability remains intermittent even though source health and the no-results acceptance test passed.

The first scholarship detail call used an ambiguous central-board canonical URL and was rejected with `INVALID_ARGUMENT`; the supported source-specific normalized ID succeeded. This is not a cloud binding failure. The selected scholarship's body states an 18:00 deadline, while date-only normalized metadata was rendered as 00:00: preserve the body time and do not infer midnight. Image-only EE detail in the direct diagnostic returned image URLs rather than transcribed prose. These existing content limitations were documented, not changed during this packaging task.

Local deterministic tests: 25 passed, 4 live tests deselected. Package regression test and focused lint passed. Historical 17-source detail checks remain historical desktop/backend evidence; this fresh web test verifies current 17-source health and the representative detail path, not a repeated 17-detail cloud sweep.

## Update procedure

Do not create another plugin for an update. Read metadata/files for the exact plugin ID above, increment the manifest version for package changes, rebuild and inspect the archive, then use Plugin Creator's update operation with this existing ID. Read back the new release and preserve `USER` / `PRIVATE` audience.

Backend-only changes require backend tests and remote verification before reconnecting/refreshing tool discovery. Package or skill changes require an updated plugin release and repeat affected installed-plugin flows. Do not redeploy Cloud Run merely for packaging changes. Diagnose endpoint, transport, installation/connection, handshake, and tool schemas before changing backend code.
