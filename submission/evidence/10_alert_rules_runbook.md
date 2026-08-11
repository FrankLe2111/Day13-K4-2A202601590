# Alert rules và runbook evidence

Nguồn chuẩn: `config/alert_rules.yaml`, `config/slo.yaml`, `docs/alerts.md`.

| Alert | Severity | Điều kiện | Owner | Runbook |
|---|---|---|---|---|
| `high_latency_p95` | warning | P95 >3000 ms trong 5 phút | `on-call-engineer` | `docs/alerts.md#alert-1` |
| `elevated_error_rate` | critical | Error rate >5% trong 3 phút | `on-call-engineer` | `docs/alerts.md#alert-2` |
| `cost_budget_exceeded` | warning | Daily cost >2.5 USD | `team-lead` | `docs/alerts.md#alert-3` |

Mỗi runbook có SLI/SLO liên quan, ảnh hưởng người dùng, đúng ba bước kiểm tra
Metrics → Trace → Log, mitigation tạm thời và owner.
