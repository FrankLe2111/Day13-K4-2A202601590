from __future__ import annotations

import json
from pathlib import Path

from app import logging_config
from app.incidents import STATE
from app.mock_llm import FakeLLM
from scripts.detect_anomalies import analyze


def test_cost_spike_is_capped_by_max_output_tokens(monkeypatch) -> None:
    monkeypatch.setenv("MAX_OUTPUT_TOKENS", "180")
    monkeypatch.setattr("app.mock_llm.random.randint", lambda _start, _end: 150)
    monkeypatch.setitem(STATE, "cost_spike", True)

    response = FakeLLM.generate.__wrapped__(FakeLLM(), "short prompt")

    assert response.usage.output_tokens == 180


def test_audit_processor_writes_only_allowlisted_events(tmp_path: Path, monkeypatch) -> None:
    audit_path = tmp_path / "audit.jsonl"
    monkeypatch.setattr(logging_config, "AUDIT_LOG_PATH", audit_path)
    processor = logging_config.AuditFileProcessor()

    processor(None, "info", {"event": "request_received", "payload": {}})
    processor(None, "warning", {"event": "incident_enabled", "payload": {"name": "rag_slow"}})

    records = [json.loads(line) for line in audit_path.read_text(encoding="utf-8").splitlines()]
    assert records == [{"event": "incident_enabled", "payload": {"name": "rag_slow"}}]


def test_anomaly_detector_finds_latency_and_pii(tmp_path: Path) -> None:
    log_path = tmp_path / "logs.jsonl"
    slo_path = tmp_path / "slo.yaml"
    log_path.write_text(
        "\n".join(
            [
                json.dumps({"event": "request_received", "payload": {"message": "email user@example.com"}}),
                json.dumps({"event": "response_sent", "correlation_id": "req-12345678", "latency_ms": 3500}),
            ]
        ),
        encoding="utf-8",
    )
    slo_path.write_text(
        "slis:\n  latency_p95_ms:\n    objective: 3000\n  error_rate_pct:\n    objective: 2\n",
        encoding="utf-8",
    )

    result = analyze(log_path, slo_path)

    assert result["slow_request_count"] == 1
    assert result["pii_leak_count"] == 1
    assert result["pii_hits"][0]["type"] == "email"
    assert "user@example.com" not in json.dumps(result)
