# Day 13 demo script

This is the short demo for the four-person team. It exercises the complete story:

`request → JSON logs/PII → metrics → Langfuse trace → challenge root cause → fix → cost control`.

## Start

```bash
cd /home/linhkastner/Depth-Anything-3/Day13-K4-2A202601590
source /home/linhkastner/miniconda3/bin/activate depth
python -m uvicorn app.main:app --reload --env-file .env
```

In another terminal:

```bash
python scripts/demo.py
```

If the API uses another port:

```bash
python scripts/demo.py --base-url http://127.0.0.1:8001
```

## What to show while presenting

1. **Health and setup:** `/health` shows `ok: true`; point out `tracing_enabled`.
2. **Logging and security:** show the chat response `correlation_id`, then open `data/logs.jsonl`. The email/phone in the demo input is redacted; raw user ID is never logged.
3. **Metrics:** show `/metrics`: traffic, P95/P99 latency, errors, cost, tokens and quality.
4. **Trace:** open the latest Langfuse trace and show `chat-response` with `retrieve-context`, `resolve-prompt`, and `generate-response`; point out prompt label/version, token usage and cost.
5. **Challenge:** the script enables official `rag_slow`, sends the five official queries, prints latencies and the slowest correlation ID, then disables the incident. Explain: metrics detects the breach, the trace localizes `retrieve-context`, and the log explains the request.
6. **Bonus:** the script enables `cost_spike`; show the capped `tokens_out` values and cost. The measured before/after evidence is in [`submission/evidence/cost-optimization-before-after.md`](submission/evidence/cost-optimization-before-after.md).
7. **Quality gates:** show `validate_logs.py` = 100/100 and `validate_dashboard.py` = 6/6.

## Team speaking split

- **A — Logging:** correlation ID, context fields, response headers.
- **B — PII/Security:** recursive redaction, hashed user IDs, secret hygiene.
- **C — Metrics/Alerts:** six panels, SLOs, three symptom-based alerts and runbooks.
- **D — QA/CP3:** tests, Langfuse prompt/trace evidence, challenge chain and report.

## Closing sentence

“Metrics tells us that the user experience is degraded, the trace tells us where, and the correlated log tells us why. We fixed the incident, added an alert and a preventive control, and verified the result with automated gates.”

The script does not invent Langfuse IDs or screenshots. If credentials or the dashboard are unavailable, state that clearly and show the local validator/evidence files instead.
