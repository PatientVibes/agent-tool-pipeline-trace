"""JSONL structured event log for agent pipelines.

Each call to a method writes one JSON object as a line to the output
file. Use typed convenience methods for common event types; use
`event(event_type, **fields)` for arbitrary structured records.

Source: card-extractor's PipelineTrace. Generic event() preserved;
card-specific shortcut methods (e.g., `detection_result`) replaced
with generic agent shortcuts (`llm_call`, `pipeline_start/end`,
`error`).
"""
from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path
from typing import Any, Optional


class PipelineTrace:
    """Append-only JSONL trace writer.

    Each method writes one JSON line:
        {"event_type": "<type>", "timestamp": <epoch>, ...fields}

    Usage:
        trace = PipelineTrace(Path("./run.jsonl"))
        trace.pipeline_start(name="batch-2026-05-12", n_items=42)
        trace.llm_call(source="extract", model="gemini-2.5-pro",
                       input_tokens=500, output_tokens=200, latency_s=1.8,
                       summary="doc-123.pdf")
        trace.pipeline_end(name="batch-2026-05-12", duration_s=185.2)
    """

    def __init__(self, output_path: Path) -> None:
        self.output_path = output_path
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

    def event(self, event_type: str, **fields: Any) -> None:
        """Write one event as a JSON line."""
        record = {
            "event_type": event_type,
            "timestamp": time.time(),
            **fields,
        }
        with self.output_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, default=str) + "\n")

    def pipeline_start(self, name: str, **fields: Any) -> None:
        self.event("pipeline_start", name=name, **fields)

    def pipeline_end(self, name: str, duration_s: float, **fields: Any) -> None:
        self.event("pipeline_end", name=name, duration_s=duration_s, **fields)

    def llm_call(
        self,
        source: str,
        model: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        latency_s: float = 0.0,
        summary: str = "",
    ) -> None:
        self.event(
            "llm_call",
            source=source,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_s=latency_s,
            summary=summary,
        )

    def error(self, stage: str, ref: str, message: str, **fields: Any) -> None:
        self.event("error", stage=stage, ref=ref, message=message, **fields)

    def read_events(self) -> list[dict]:
        """Read back all events from the trace file."""
        if not self.output_path.exists():
            return []
        events = []
        with self.output_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    events.append(json.loads(line))
        return events

    def summary(self) -> dict[str, int]:
        """Aggregate counts by event_type."""
        events = self.read_events()
        return dict(Counter(e["event_type"] for e in events))
