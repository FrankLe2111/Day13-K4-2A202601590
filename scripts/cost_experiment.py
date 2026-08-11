from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.cli import configure_utf8_stdio

BASE_URL = "http://127.0.0.1:8000"
QUERIES = REPO_ROOT / "data" / "sample_queries.jsonl"
EVIDENCE_DIR = REPO_ROOT / "submission" / "evidence"


def load_payloads() -> list[dict]:
    return [
        json.loads(line)
        for line in QUERIES.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Đo cost delta khi bật incident cost_spike")
    parser.add_argument("--label", choices=["before", "after"], required=True)
    parser.add_argument("--concurrency", type=int, default=5)
    parser.add_argument("--base-url", default=BASE_URL)
    args = parser.parse_args()

    with httpx.Client(base_url=args.base_url, timeout=30.0) as client:
        before = client.get("/metrics").raise_for_status().json()
        client.post("/incidents/cost_spike/enable").raise_for_status()
        try:
            payloads = load_payloads()
            with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
                responses = list(executor.map(lambda payload: client.post("/chat", json=payload), payloads))
            for response in responses:
                response.raise_for_status()
        finally:
            client.post("/incidents/cost_spike/disable").raise_for_status()
        after = client.get("/metrics").raise_for_status().json()

    result = {
        "label": args.label,
        "requests": len(payloads),
        "total_cost_usd_before_run": before["total_cost_usd"],
        "total_cost_usd_after_run": after["total_cost_usd"],
        "run_cost_usd": round(after["total_cost_usd"] - before["total_cost_usd"], 6),
        "tokens_out_added": after["tokens_out_total"] - before["tokens_out_total"],
        "max_output_tokens": int(os.getenv("MAX_OUTPUT_TOKENS", "180")),
    }
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    evidence_path = EVIDENCE_DIR / f"cost_{args.label}.json"
    evidence_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Evidence: {evidence_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
