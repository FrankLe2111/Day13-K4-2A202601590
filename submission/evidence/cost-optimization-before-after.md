# Bonus — Cost Optimization Evidence

Date: 2026-08-11 09:59 (UTC)

## Before optimization

Command: `cost_spike` enabled, `MAX_OUTPUT_TOKENS=10000` (uncapped baseline), 5 requests.

```text
tokens_out_total: 2492
avg_cost_usd: 0.0076
total_cost_usd: 0.0378
correlation_ids: req-5175cb16, req-3810e57d, req-c5fd5143, req-0cd1439a, req-67edfbb3
```

## Optimization

Implemented an output-token budget in `app/mock_llm.py`:

```text
MAX_OUTPUT_TOKENS=180
output_tokens = min(output_tokens, MAX_OUTPUT_TOKENS)
```

This caps runaway completion usage while preserving the existing model behavior.

## After optimization

Command: `cost_spike` enabled, `MAX_OUTPUT_TOKENS=180`, 5 requests.

```text
tokens_out_total: 900
avg_cost_usd: 0.0028
total_cost_usd: 0.0139
correlation_ids: req-cdbe2931, req-28949e3e, req-6151b540, req-b9531bca, req-c692c19a
```

Result: total cost decreased from **$0.0378** to **$0.0139** (**63.2% reduction**); output tokens decreased from 2,492 to 900. The incident was disabled after collection.
