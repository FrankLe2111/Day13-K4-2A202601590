"""One-command demo for the Day 13 observability lab."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parents[1]


def post(client: httpx.Client, path: str, payload: dict) -> dict:
    response = client.post(path, json=payload)
    response.raise_for_status()
    return response.json()


def run_validators() -> None:
    python = sys.executable
    for name in ("validate_logs.py", "validate_dashboard.py"):
        result = subprocess.run(
            [python, str(REPO_ROOT / "scripts" / name)],
            cwd=REPO_ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        print(f"\n$ python scripts/{name}\n{result.stdout.strip()}")
        if result.returncode:
            print(result.stderr.strip())


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the complete Day 13 demo")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    args = parser.parse_args()

    payload = {
        "user_id": "demo-user-01",
        "session_id": "demo-session-01",
        "feature": "monitoring",
        "message": "Explain metrics, traces and logs. Contact demo@example.com at 0901234567.",
    }
    challenge_payloads = [
        {
            "user_id": item["user_id"],
            "session_id": item["session_id"],
            "feature": "monitoring",
            "message": item["message"],
        }
        for item in json.loads((REPO_ROOT / "config/challenge.json").read_text())["queries"]
    ]

    try:
        with httpx.Client(base_url=args.base_url, timeout=30.0) as client:
            print("=== 1. HEALTH ===")
            print(client.get("/health").json())

            print("\n=== 2. CHAT + CORRELATION + PII REDACTION ===")
            response = post(client, "/chat", payload)
            print(json.dumps(response, indent=2))
            print("x-request-id:", response["correlation_id"])

            print("\n=== 3. BASELINE METRICS ===")
            baseline = client.get("/metrics").json()
            print(json.dumps(baseline, indent=2))

            print("\n=== 4. OFFICIAL CHALLENGE: rag_slow ===")
            post(client, "/incidents/rag_slow/enable", {})
            try:
                challenge_results = [post(client, "/chat", item) for item in challenge_payloads]
                latencies = [item["latency_ms"] for item in challenge_results]
                print("latencies_ms:", latencies)
                print("p95_sample_ms:", max(latencies))
                slow = challenge_results[latencies.index(max(latencies))]
                print("slowest_correlation_id:", slow["correlation_id"])
            finally:
                post(client, "/incidents/rag_slow/disable", {})

            print("\n=== 5. BONUS: COST SPIKE + TOKEN CAP ===")
            before_cost = client.get("/metrics").json()["total_cost_usd"]
            post(client, "/incidents/cost_spike/enable", {})
            try:
                cost_results = [
                    post(
                        client,
                        "/chat",
                        {**payload, "session_id": f"cost-demo-{index}"},
                    )
                    for index in range(5)
                ]
                after_cost = client.get("/metrics").json()["total_cost_usd"]
                print("cost_before_window_usd:", before_cost)
                print("cost_after_window_usd:", round(after_cost - before_cost, 4))
                print("tokens_out:", [item["tokens_out"] for item in cost_results])
                print("MAX_OUTPUT_TOKENS is enforced by app/mock_llm.py")
            finally:
                post(client, "/incidents/cost_spike/disable", {})

            print("\n=== 6. FINAL METRICS ===")
            print(json.dumps(client.get("/metrics").json(), indent=2))
    except httpx.HTTPError as exc:
        print(f"Cannot reach {args.base_url}: {exc}", file=sys.stderr)
        return 1

    print("\n=== 7. CONTRACT VALIDATORS ===")
    run_validators()
    print("\nDemo complete. Open Langfuse to show the trace waterfall and prompt metadata.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
