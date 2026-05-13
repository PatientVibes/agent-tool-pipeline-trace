"""Tests for pipeline_trace."""
from pathlib import Path

from pipeline_trace import PipelineTrace


def test_event_writes_one_jsonl_line(tmp_path: Path):
    p = tmp_path / "trace.jsonl"
    trace = PipelineTrace(p)
    trace.event("custom", foo="bar", n=42)
    events = trace.read_events()
    assert len(events) == 1
    assert events[0]["event_type"] == "custom"
    assert events[0]["foo"] == "bar"
    assert events[0]["n"] == 42
    assert "timestamp" in events[0]


def test_pipeline_start_end(tmp_path: Path):
    p = tmp_path / "trace.jsonl"
    trace = PipelineTrace(p)
    trace.pipeline_start("run-1", n_items=10)
    trace.pipeline_end("run-1", duration_s=12.5)
    events = trace.read_events()
    assert events[0]["event_type"] == "pipeline_start"
    assert events[0]["n_items"] == 10
    assert events[1]["event_type"] == "pipeline_end"
    assert events[1]["duration_s"] == 12.5


def test_llm_call(tmp_path: Path):
    p = tmp_path / "trace.jsonl"
    trace = PipelineTrace(p)
    trace.llm_call(source="extract", model="m", input_tokens=10, output_tokens=20, latency_s=0.5)
    events = trace.read_events()
    assert events[0]["event_type"] == "llm_call"
    assert events[0]["input_tokens"] == 10
    assert events[0]["model"] == "m"


def test_error(tmp_path: Path):
    p = tmp_path / "trace.jsonl"
    trace = PipelineTrace(p)
    trace.error(stage="render", ref="doc.pdf", message="failed to rasterize")
    events = trace.read_events()
    assert events[0]["event_type"] == "error"
    assert events[0]["message"] == "failed to rasterize"


def test_summary_aggregates_by_event_type(tmp_path: Path):
    p = tmp_path / "trace.jsonl"
    trace = PipelineTrace(p)
    trace.llm_call(source="a", model="m")
    trace.llm_call(source="b", model="m")
    trace.error(stage="x", ref="y", message="z")
    s = trace.summary()
    assert s == {"llm_call": 2, "error": 1}


def test_read_events_empty_file(tmp_path: Path):
    p = tmp_path / "absent.jsonl"
    trace = PipelineTrace(p)
    assert trace.read_events() == []


def test_creates_parent_dir(tmp_path: Path):
    p = tmp_path / "nested" / "deeper" / "trace.jsonl"
    trace = PipelineTrace(p)
    trace.event("test")
    assert p.exists()
