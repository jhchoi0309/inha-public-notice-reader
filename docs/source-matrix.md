# Source matrix

Verified date: 2026-09-30 (Asia/Seoul)

Status terms are intentionally precise:

- **live-verified**: list and first-item detail parsing ran successfully against the public source during development.
- **inspected**: official page/domain and retrieval mechanism were examined, but the adapter has not completed the full list/detail live test.
- **fallback**: uses a scoped search on the official university notice board until a separate current official board is confirmed.

| Source | Priority | Official/list URL | Retrieval | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| `inha-academic` | P0 | `www.inha.ac.kr`, board 8 category 77 | K2Web HTML | live-verified | Public list has article IDs, dates, detail links, attachments |
| `inha-calendar` | P0 | `www.inha.ac.kr/kr/912/subview.do` | HTML | live-verified | Calendar-specific parser |
| `inha-ee` | P0 | `ee.inha.ac.kr`, board `eee/3918` | K2Web HTML | live-verified | Current integrated School of Electrical and Electronic Engineering |
| `job-inha` | P0 | `job.inha.ac.kr/Main/default.aspx` | server-rendered HTML | live-verified | Public recruitment list and public modal detail |
| `inha-ipp` | P0 | main university notice search `IPP` | K2Web HTML | live-verified fallback | `ipp.inha.ac.kr` does not resolve; official main notices are used |
| `inha-scholarship` | P0 | board 8 category 215 | K2Web HTML | live-verified | Dedicated category on main notice board |
| `inha-student` | P1 | main university notice search `학생지원팀` | K2Web HTML | live-verified fallback | No current independent public domain confirmed |
| `inha-sw` | P1 | `swuniv.inha.ac.kr`, board `3113` | K2Web HTML | live-verified | Current SW-centered university program board |
| `inha-startup` | P1 | `startup.inha.ac.kr/schedule/list.htm?menuId=510` | HTML | live-verified | Public schedule/notice list and detail |
| `inha-international` | P1 | `internationalcenter.inha.ac.kr`, board `2507` | K2Web HTML | live-verified | Current international office notice board |
| `inha-rise` | P1 | main university notice search `RISE` | K2Web HTML | live-verified fallback | Independent official board not confirmed |
| `inha-linc` | P1 | `linc.inha.ac.kr` plus main notice search | K2Web HTML | live-verified fallback | Legacy site embeds an external iframe; main official notices are used |
| `inha-aix` | P1 | `aix.inha.ac.kr/news/notice/` | WordPress-like HTML | live-verified | Source-scoped title and body selectors |
| `inha-fvt` | P1 | `fvt.inha.ac.kr/fvt/board/5/1` | HTML | live-verified | Public board list and detail pages |
| `inha-semiconductor` | P1 | main university notice search `반도체` | K2Web HTML | live-verified fallback | `semi.inha.ac.kr` currently exposes no notice application |
| `inha-ctlt` | P2 | `ctlt.inha.ac.kr/ko/ctl_news/news` | HTML | live-verified | Public notice list and detail |
| `inha-library` | P2 | `lib.inha.ac.kr` | public JSON API | live-verified | Bulletin list/detail; no login used |

I-Class is not configured and must remain a separate authenticated project.
