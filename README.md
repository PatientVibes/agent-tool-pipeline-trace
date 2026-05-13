# agent-tool-pipeline-trace

JSONL structured event log for agent pipelines — one JSON line per event,
typed convenience methods plus a generic `event()` writer, with read-back
and summary helpers.

Extracted from
[`agent-harness-card-extractor`](https://github.com/PatientVibes/agent-harness-card-extractor)'s
`PipelineTrace`. Card-specific shortcuts were dropped; the generic
`event()` writer and three pipeline-agnostic shortcuts (`pipeline_start`,
`pipeline_end`, `llm_call`, `error`) remain.

## Install

```bash
uv tool install --editable D:/agent-tool-pipeline-trace
# or, from a project:
uv add --editable D:/agent-tool-pipeline-trace
```

## Use

```python
from pathlib import Path
from pipeline_trace import PipelineTrace

trace = PipelineTrace(Path("./run.jsonl"))

# Lifecycle
trace.pipeline_start(name="batch-2026-05-12", n_items=42)

# LLM call accounting
trace.llm_call(
    source="extract",
    model="gemini-2.5-pro",
    input_tokens=500,
    output_tokens=200,
    latency_s=1.8,
    summary="doc-123.pdf",
)

# Errors
trace.error(stage="render", ref="doc-7.pdf", message="failed to rasterize")

# Arbitrary structured event
trace.event("verification", crop="page-3-box-0", verdict="ok")

trace.pipeline_end(name="batch-2026-05-12", duration_s=185.2)

# Read back
events = trace.read_events()
print(trace.summary())
# → {"pipeline_start": 1, "llm_call": 1, "error": 1, "verification": 1, "pipeline_end": 1}
```

## Output format

Each line is one JSON object with at minimum:

```json
{"event_type": "llm_call", "timestamp": 1715520000.123, "...": "..."}
```

Append-only — safe to tail during a long run.

## API

| Method | Notes |
|---|---|
| `PipelineTrace(output_path: Path)` | Auto-creates parent dir. |
| `event(event_type, **fields)` | Generic writer — one JSON line, stamps `timestamp`. |
| `pipeline_start(name, **fields)` | Convenience for `event("pipeline_start", ...)`. |
| `pipeline_end(name, duration_s, **fields)` | Convenience. |
| `llm_call(source, model, input_tokens=0, output_tokens=0, latency_s=0.0, summary="")` | Convenience. |
| `error(stage, ref, message, **fields)` | Convenience. |
| `read_events() -> list[dict]` | Read all events. Returns `[]` if file missing. |
| `summary() -> dict[str, int]` | Counts by `event_type`. |

## Dev

```bash
cd D:/agent-tool-pipeline-trace
uv venv
uv pip install -e ".[dev]"
uv run pytest tests/ -v
```

## Why extract this?

A few agent pipelines in the [PatientVibes](https://github.com/PatientVibes)
ecosystem want the same thing: an audit trail of what the agent did and
which LLM calls cost what. Rather than copy-paste the writer, pull it out
once and depend on it.

## License

MIT. See [LICENSE](LICENSE).
