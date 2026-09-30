# Cloud Run deployment

Verified: 2026-09-30 (Asia/Seoul)

## Production service

| Setting | Value |
| --- | --- |
| Google Cloud project | `inha-public-notice-reader` |
| Project number | `931874088638` |
| Region | `asia-northeast3` |
| Cloud Run service | `inha-public-notice-reader` |
| Verified revision | `inha-public-notice-reader-00005-gm6` |
| Traffic | 100% to the verified revision |
| Service URL | `https://inha-public-notice-reader-931874088638.asia-northeast3.run.app` |
| Cloud Run status URL alias | `https://inha-public-notice-reader-vaawjl36aa-du.a.run.app` |
| MCP endpoint | `https://inha-public-notice-reader-931874088638.asia-northeast3.run.app/mcp` |

The service is public because it exposes only public, read-only university information. I-Class, credentials, and private student data remain excluded.

## Deployment method

Required APIs:

- `run.googleapis.com`
- `cloudbuild.googleapis.com`
- `artifactregistry.googleapis.com`

The service is built remotely from the repository Dockerfile because local Docker is not required:

```bash
gcloud config set project inha-public-notice-reader
gcloud run deploy inha-public-notice-reader \
  --source . \
  --region asia-northeast3 \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --concurrency 20 \
  --max-instances 3 \
  --min-instances 0
```

Cloud Build uses `931874088638-compute@developer.gserviceaccount.com` with `roles/run.builder`. This role was added after the initial build failed because the default build account could not read the uploaded source object.

## Remote verification

The production `/mcp` endpoint passed:

- MCP `initialize` with server name `inha-public-notice-reader`, version `0.1.0`, and server instructions
- `tools/list` with all five tools
- `readOnlyHint=true`, `destructiveHint=false`, and `openWorldHint=true` on every tool
- `list_sources`: 17 configured sources
- `check_sources`: all 17 sources reported `OK`
- `get_recent_notices`: successful for each source
- `get_notice`: non-empty title and content for the first returned notice from each source
- `search_notices`: five results for the verification query and zero source failures
- future-date query: zero notices, zero source failures, and all 17 sources checked

The last check proves that “no new notices” is represented separately from source failures.

The five priority paths were explicitly verified:

- `inha-academic`
- `inha-ee`
- `job-inha`
- `inha-ipp`
- `inha-scholarship`

## Source-specific production notes

- `job-inha` normalized IDs retain the public recruitment token so `get_notice` can resolve them without server-side state.
- `inha-linc` is a fallback over the central university board; normalized detail IDs resolve against the list host.
- `inha-startup` has multiple public detail layouts, all scoped under its own adapter selectors.
- `fvt.inha.ac.kr` does not send the `Thawte TLS RSA CA G1` intermediate certificate. The application bundles that official intermediate and applies it only to a dedicated client for this hostname. TLS verification remains enabled. Revalidate or remove this workaround before the certificate expires on 2027-11-02.

## Plugin status

The private plugin was created after deployment. Version 0.1.0 passed local desktop tool tests, which did not establish web/cloud binding. Version 0.1.1 replaces its raw MCP declaration with a verified registered ChatGPT app dependency while preserving the plugin identity and skill. Backend deployment was not changed. See [plugin.md](plugin.md) for the separate runtime evidence, release identity, limitations, and update procedure.
