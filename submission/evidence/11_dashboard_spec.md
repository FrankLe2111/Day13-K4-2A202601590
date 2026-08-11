# Dashboard 6-panel evidence

- Công cụ: dashboard dạng spec.
- Nguồn: `data/logs.jsonl`.
- Time range: 60 phút.
- Refresh: 30 giây.
- Validator: `HỢP LỆ: 6/6 panel có trong dashboard contract.`

| Panel | Aggregation | Unit | Threshold/SLO |
|---|---|---|---|
| Latency percentiles | P50, P95, P99 của `latency_ms` | ms | P95 ≤3000 ms |
| Request traffic | count và rate theo phút | requests/minute | ≥1 request/phút |
| Error rate and breakdown | error rate và count theo `error_type` | percent | ≤2% |
| Cost over time | tổng theo phút và tổng cửa sổ | USD | ≤2.5 USD |
| Input and output tokens | tổng `tokens_in`, `tokens_out` | tokens | ≤50,000 tokens |
| Quality proxy | mean `quality_score` | score 0–1 | ≥0.75 |

Nguồn chuẩn: `config/dashboard.yaml`, `docs/dashboard-spec.md`.
