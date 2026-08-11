from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterator

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.cli import configure_utf8_stdio
from app.pii import PII_PATTERNS


def string_values(value: Any, path: str = "$") -> Iterator[tuple[str, str]]:
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for key, nested in value.items():
            yield from string_values(nested, f"{path}.{key}")
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            yield from string_values(nested, f"{path}[{index}]")


def analyze(log_path: Path, slo_path: Path) -> dict[str, Any]:
    slo = yaml.safe_load(slo_path.read_text(encoding="utf-8"))
    latency_limit = float(slo["slis"]["latency_p95_ms"]["objective"])
    error_limit = float(slo["slis"]["error_rate_pct"]["objective"])
    records = [
        json.loads(line)
        for line in log_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    slow_requests: list[dict[str, Any]] = []
    pii_hits: list[dict[str, Any]] = []
    error_types: Counter[str] = Counter()
    request_count = 0

    for line_number, record in enumerate(records, start=1):
        event = record.get("event")
        if event == "request_received":
            request_count += 1
        elif event == "request_failed":
            error_types[str(record.get("error_type", "unknown"))] += 1
        if event == "response_sent" and float(record.get("latency_ms", 0)) > latency_limit:
            slow_requests.append(
                {
                    "line": line_number,
                    "correlation_id": record.get("correlation_id"),
                    "latency_ms": record.get("latency_ms"),
                }
            )
        for field_path, text in string_values(record):
            if "[REDACTED_" in text:
                continue
            for pii_type, pattern in PII_PATTERNS.items():
                if re.search(pattern, text):
                    pii_hits.append(
                        {"line": line_number, "field": field_path, "type": pii_type}
                    )

    error_count = sum(error_types.values())
    total_attempts = request_count + error_count
    error_rate = round(error_count / total_attempts * 100, 2) if total_attempts else 0.0
    return {
        "records_analyzed": len(records),
        "thresholds": {"latency_ms": latency_limit, "error_rate_pct": error_limit},
        "slow_request_count": len(slow_requests),
        "slow_requests": slow_requests,
        "error_rate_pct": error_rate,
        "error_rate_breach": error_rate > error_limit,
        "error_breakdown": dict(error_types),
        "pii_leak_count": len(pii_hits),
        "pii_hits": pii_hits,
    }


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Phát hiện latency, error-rate và PII anomaly")
    parser.add_argument("--logs", type=Path, default=REPO_ROOT / "data" / "logs.jsonl")
    parser.add_argument("--slo", type=Path, default=REPO_ROOT / "config" / "slo.yaml")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--fail-on-anomaly", action="store_true")
    args = parser.parse_args()

    result = analyze(args.logs, args.slo)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    print(rendered)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    has_anomaly = bool(
        result["slow_request_count"]
        or result["error_rate_breach"]
        or result["pii_leak_count"]
    )
    if args.fail_on_anomaly and has_anomaly:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
