---
name: inha-public-notices
description: Use when the user asks for current public Inha University notices, academic schedules, scholarships, recruitment, internships, competitions, or public university programs.
---

# Inha public notices

Use the connected Inha Public Notice Reader MCP instead of generic web search when the request concerns supported official Inha University public notices.

1. Call `check_sources` before concluding that there are no new notices.
2. Use `get_recent_notices` first for a briefing or recent-update request.
3. Keep list calls concise. Call `get_notice` only for notices that need full details or attachment metadata.
4. Treat `source_failures` as unavailable coverage, not as evidence that a source has no updates.
5. Preserve original official university URLs when presenting results.
6. Use `search_notices` for a topic, source, category, or date-filtered request.
7. Do not use this plugin for I-Class, credentials, personalized student records, or any write operation.

