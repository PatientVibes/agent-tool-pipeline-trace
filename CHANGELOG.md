# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] — 2026-05-12

### Added

- Initial release. Extracted from
  [`agent-harness-card-extractor`](https://github.com/PatientVibes/agent-harness-card-extractor)
  `card_extractor/trace.py`.
- `PipelineTrace` class — append-only JSONL event log writer.
  - Generic `event(event_type, **fields)` writer (one JSON line per call,
    auto-stamps `timestamp`).
  - Typed convenience methods: `pipeline_start`, `pipeline_end`, `llm_call`,
    `error`.
  - Read-back helpers: `read_events()`, `summary()` (counts by event type).
- Auto-creates parent directory on init.

### Changed from source

- Card-specific shortcuts (`pdf_start`, `page_start`, `vlm_call`,
  `detection_result`, `verification_decision`, `extraction_result`,
  `fallback_triggered`, `audit_result`, `audit_skipped`, `wiki_update`,
  `review_flagged`) removed. Callers in card-extractor will swap to the
  generic `event()` writer or to the new generic shortcuts (`llm_call`,
  `pipeline_start/end`, `error`).
- Event-record key renamed from `event` to `event_type` (avoids shadowing
  the method name and reads better in aggregations).
- `latency_s` no longer rounded at write time — store full precision; round
  at read/render time if you want.
- `summary()` reduced to a generic `Counter`-by-`event_type` dict
  (pipeline-agnostic). Domain-specific aggregations belong in caller code.
- Public read method renamed from `_read_events` to `read_events`.
