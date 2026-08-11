# Bonus Observability

## Cost optimization

Giải pháp giới hạn output token bằng biến `MAX_OUTPUT_TOKENS`. Giá trị `0` tắt
giới hạn để đo baseline; giá trị production mặc định là `180`. Khi incident
`cost_spike` nhân số output token lên bốn lần, `FakeLLM` áp dụng cap trước khi
tính cost và ghi metrics.

Phép đo dùng cùng 10 sample queries, concurrency 5 và một metrics process mới
cho mỗi phiên:

| Phiên | Token cap | Output tokens | Run cost (USD) |
|---|---:|---:|---:|
| Before | 0 (không giới hạn) | 4748 | 0.0722 |
| After | 180 | 1800 | 0.0280 |

Chi phí giảm khoảng **61.2%** và output token giảm khoảng **62.1%**. Evidence:

- `submission/evidence/cost_before.json`
- `submission/evidence/cost_after.json`

Để chụp lại evidence, restart API với từng giá trị `MAX_OUTPUT_TOKENS`, sau đó:

```bash
python scripts/cost_experiment.py --label before --concurrency 5
python scripts/cost_experiment.py --label after --concurrency 5
```

## Audit log

`AuditFileProcessor` ghi riêng vào đường dẫn `AUDIT_LOG_PATH` (mặc định
`data/audit.jsonl`) và chỉ nhận allowlist:

- `incident_enabled`
- `incident_disabled`
- `config_changed`

Processor chạy sau `scrub_event`, do đó audit log cũng được redact trước khi
ghi. File runtime này nằm trong `.gitignore` và không được nộp lên Git.

## Custom anomaly automation

Chạy:

```bash
python scripts/detect_anomalies.py
python scripts/detect_anomalies.py --output submission/evidence/06_anomaly_detection.txt
python scripts/detect_anomalies.py --fail-on-anomaly
```

Script đọc threshold từ `config/slo.yaml`, phát hiện response vượt latency SLO,
error rate vượt SLO và raw PII trong mọi string lồng trong dict/list. Báo cáo
chỉ ghi loại PII và vị trí field, không sao chép giá trị nhạy cảm vào output.
