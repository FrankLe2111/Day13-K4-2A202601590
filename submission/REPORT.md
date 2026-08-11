# Báo cáo Day 13 Observability

## 1. Thông tin nhóm

- Tên nhóm: K4 — Day13-K4-2A202601590
- Repository URL: https://github.com/FrankLe2111/Day13-K4-2A202601590
- Commit SHA cuối: cập nhật sau khi commit thay đổi local
- Thành viên và vai trò: A (Logging), B (PII/Security), C (Metrics/Alerts), D (QA/CP3)

## 2. Kết quả kỹ thuật

- Điểm `validate_logs.py`: 100/100 (81 records, 0 PII leak)
- Tổng số traces: cần chạy với Langfuse credentials thật để ghi nhận
- Số PII leak còn lại: 0 trong log fixture đã kiểm tra
- Link/đường dẫn dashboard: dashboard runtime theo `config/dashboard.yaml`; contract 6/6 hợp lệ

## 3. Logging và tracing

- Evidence correlation ID: `data/logs.jsonl` và response header `x-request-id`
- Evidence PII redaction: `tests/test_pii.py`, `scripts/validate_logs.py`
- Evidence trace waterfall: cần bổ sung trace ID sau khi chạy Langfuse cloud/local
- Giải thích một span đáng chú ý: trace gồm `retrieve-context`, `resolve-prompt`, `generate-response`; input/output được tóm tắt và đã scrub PII.

## 4. Prompt versioning

- Prompt name: `day13-chat` (mặc định)
- Version/label baseline: cấu hình qua `LANGFUSE_PROMPT_LABEL=baseline`
- Version/label candidate: cấu hình qua `LANGFUSE_PROMPT_LABEL=candidate`
- Trace ID của mỗi version: cần bổ sung sau khi chạy Langfuse credentials thật
- Bằng chứng đổi label hoặc rollback: thực hiện theo `docs/PROMPT_VERSIONING.md`

## 5. Điều tra challenge

- Challenge ID: `day13-k4-observability-v1` — incident chính thức `rag_slow`.
- Triệu chứng từ metrics: 5/5 requests có `latency_ms` trên ngưỡng challenge 2.000 ms: **3.450–4.843 ms**; P95 theo mẫu 5 request là **4.843 ms**. Không có request lỗi (error rate 0%), nên đây là latency incident.
- Trace ID liên quan: `ddd3199c025c61bcba07becbce997f50` (session `k4-challenge-s02`, correlation ID `req-e4e773ed`). Root span `chat-response` có latency **3.778 s**; observation `retrieve-context` (`0f1fc87c6bea9c9f`) mất **2.503 s**, trong khi `generate-response` chỉ **0.151 s**.
- Log line/correlation ID liên quan: `data/logs.jsonl`, event `response_sent`, `correlation_id=req-e4e773ed`, `latency_ms=3777`, `session_id=k4-challenge-s02`; cùng request có `request_received` lúc `2026-08-11T09:29:29.212546Z`. Log response chứa `langfuse_trace_id=ddd3199c025c61bcba07becbce997f50`.
- Root cause: incident flag `rag_slow` làm `app/mock_rag.py::retrieve()` gọi `time.sleep(2.5)`. Metrics cho thấy tail latency vượt ngưỡng, trace định vị chính xác `retrieve-context`, và log nối trace với request; ba lớp bằng chứng nhất quán.
- Fix action: đã tắt incident bằng `python scripts/inject_incident.py --disable`; production sẽ rollback/tắt đường truy hồi chậm, áp timeout/circuit breaker cho vector store, sau đó xác nhận P95 trở lại dưới 2.000 ms trước khi mở traffic.
- Preventive measure: alert `latency_p95_breach` (P95 > 3.000 ms trong 5 phút), dashboard latency P50/P95/P99, timeout + fallback cho RAG, và runbook bắt buộc truy theo chuỗi metrics → trace → `correlation_id` log.

## 6. Dashboard, SLO và alerts

- Kết quả `validate_dashboard.py`: `HỢP LỆ: 6/6 panel`
- Evidence dashboard: runtime screenshot cần bổ sung khi dashboard được dựng
- SLO đã chọn và lý do: P95 latency ≤ 3000 ms (99.5%), error rate ≤ 2%, daily cost ≤ 2.5 USD.
- Alert rules và runbook: `config/alert_rules.yaml`, `docs/alerts.md`

## 7. Đóng góp cá nhân

Với mỗi thành viên, ghi rõ nhiệm vụ và link commit/PR tương ứng.

| Thành viên | Phần việc | Commit/PR | Điều đã học |
|---|---|---|---|
| A | Logging | local changes | correlation ID và contextvars |
| B | PII/Security | local changes | redaction trước JSONL và secret hygiene |
| C | Metrics/Alerts | local changes | SLO, symptom alerts và runbook |
| D | QA/CP3 | local changes | tests, validators và trace integration |

## 8. Bonus — Cost Optimization

- Incident: `cost_spike`.
- Before: `total_cost_usd=0.0378`, `tokens_out_total=2492` trên 5 requests.
- Optimization: giới hạn completion bằng `MAX_OUTPUT_TOKENS=180` trong `app/mock_llm.py`.
- After: `total_cost_usd=0.0139`, `tokens_out_total=900` trên 5 requests.
- Kết quả: giảm **63.2%** chi phí; output token giảm **63.9%**.
- Evidence chi tiết: [cost-optimization-before-after.md](evidence/cost-optimization-before-after.md).
