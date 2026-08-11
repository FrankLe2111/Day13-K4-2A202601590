# Báo cáo Day 13 Observability

## 1. Thông tin nhóm

- Tên nhóm: **VinCourse**
- Repository URL: <https://github.com/FrankLe2111/Day13-K4-2A202601590>
- Commit SHA hiện tại: [`5ba64725aaf0b5b4d51c28772973373d98d0f149`](https://github.com/FrankLe2111/Day13-K4-2A202601590/commit/5ba64725aaf0b5b4d51c28772973373d98d0f149)
- Lưu ý: SHA trên là HEAD nền; cập nhật lại bằng `git rev-parse HEAD` sau commit/push cuối.

| Thành viên | MSSV | Vai trò |
|---|---|---|
| Lê Ngô Thanh Toàn | 2A202601590 | Metrics / Dashboard / Alerts |
| Tạ Thị Thu Huyền | 2A202601782 | QA / CP3 / Trace evidence / Bonus |
| Nguyễn Đức Hưng | 2A202601936 | PII / Security |
| Giang Trung Quân | 2A202601098 | Logging |

## 2. Kết quả kỹ thuật

- Điểm `validate_logs.py`: **100/100**.
- Tổng traces: **50 root traces / khoảng 100 observations** trong [danh sách traces](evidence/03_tracing.png), vượt yêu cầu tối thiểu 10 traces.
- PII leak còn lại: **0**.
- Pytest: **25 passed**.
- Dashboard validator: **HỢP LỆ: 6/6 panel**.
- Dashboard source/contract: `data/logs.jsonl` / [dashboard.yaml](../config/dashboard.yaml).

## 3. Logging và tracing

- Evidence correlation ID: [ảnh correlation ID](<evidence/02_correlation ID.png>), [log JSONL](evidence/08_logging_pii.jsonl).
- Correlation mẫu: `req-8c7e0a38` xuất hiện trong `request_received`, `response_sent` và metadata trace.
- Metadata log: `session_id=s09`, `feature=qa`, `model=claude-sonnet-4-5`, `env=dev`, `user_id_hash=4d14d5d4f719`.
- Evidence PII: [08_logging_pii.jsonl](evidence/08_logging_pii.jsonl) có `[REDACTED_EMAIL]`, `[REDACTED_PHONE_VN]`, `[REDACTED_CREDIT_CARD]`; validator không phát hiện dữ liệu thô.
- Danh sách traces: [03_tracing.png](evidence/03_tracing.png).
- Waterfall hiện có: [05_waterfall.png](evidence/05_waterfall.png); trace ID `f30e9dfd7cfed43334715754210f5052`, correlation ID `req-8c7e0a38`, duration khoảng 1.37 giây.
- Giải thích span: `run` bao phủ toàn bộ agent workflow. Ảnh hiện có chưa hiển thị sub-span `retrieve` và `generate`, vì vậy chưa đạt yêu cầu waterfall đầy đủ sau khi gắn decorator span.

## 4. Prompt versioning

- Prompt name: `day13-chat`.
- Evidence hiện tại: `prompt_version=local-v1`, `prompt_label=production`, `prompt_source=local-fallback` trong `05_waterfall.png`.
- Baseline managed prompt: **chưa có evidence**.
- Candidate managed prompt: **chưa có evidence**.
- Trace ID của baseline/candidate: **chưa có**.
- Bằng chứng đổi label/rollback: **chưa có**.
- Cần hoàn tất: tạo v1/v2 trên Langfuse, chạy cùng input với `baseline`/`candidate`, chuyển `production` sang v2 rồi rollback v1 và lưu trace ID/ảnh thật.

## 5. Dashboard, SLO và alerts

- Kết quả `validate_dashboard.py`: **HỢP LỆ: 6/6 panel có trong dashboard contract**.
- Evidence dashboard dạng spec: [11_dashboard_spec.md](evidence/11_dashboard_spec.md), [dashboard-spec.md](../docs/dashboard-spec.md), [dashboard.yaml](../config/dashboard.yaml).
- Evidence metrics runtime: [04_dashboard 6 panels.png](<evidence/04_dashboard 6 panels.png>) (ảnh này là JSON `/metrics`, không phải UI sáu biểu đồ).
- SLO latency: P95 ≤3000 ms, target 99.5%; dùng để bảo vệ response time và phát hiện tail latency.
- SLO error rate: ≤2%, target 99%; dùng để giới hạn lỗi người dùng nhìn thấy.
- SLO daily cost: ≤2.5 USD, target 100%; dùng để kiểm soát ngân sách/cost spike.
- SLO quality: mean ≥0.75, target 95%; dùng để tránh tối ưu cost/latency làm giảm chất lượng.
- Alerts: `high_latency_p95` (warning, >3000 ms/5 phút), `elevated_error_rate` (critical, >5%/3 phút), `cost_budget_exceeded` (warning, >2.5 USD/ngày).
- Runbook: [alerts.md](../docs/alerts.md); evidence tổng hợp: [10_alert_rules_runbook.md](evidence/10_alert_rules_runbook.md).

## 6. Điều tra challenge

- Challenge ID: `day13-k4-observability-v1`; incident `rag_slow`; feature `monitoring`.
- Triệu chứng: `/metrics` ghi nhận `latency_p95=4098 ms`, vượt SLO 3000 ms và threshold challenge 2000 ms. Trong time window `2026-08-11T09:30:51Z–09:31:11Z`, năm request challenge có latency 3878–4130 ms; P95 tập challenge là 4130 ms.
- Trace ID liên quan: **chưa có trace CP3 hợp lệ**; cần lọc Langfuse theo `metadata.correlation_id=req-830f6999`.
- Vị trí dự kiến: span `retrieve` chậm khoảng 2.5 giây và chiếm phần lớn span `run`; chưa có waterfall CP3 để xác nhận.
- Log/correlation ID: `incident_enabled`, `payload.name=rag_slow`, ID `req-3a46ca16`; request đại diện `req-830f6999` có `response_sent`, `latency_ms=4130`. Evidence: [09_challenge_logs.jsonl](evidence/09_challenge_logs.jsonl).
- Root cause: metrics và log nhất quán với retrieval của feature `monitoring` bị tăng latency. Chỉ coi là kết luận cuối khi trace cùng correlation ID xác nhận span `retrieve` là vị trí chậm.
- Fix action: tắt incident; kiểm tra vector-store latency; thêm timeout/fallback; tối ưu index/query hoặc cache; giới hạn retry; chạy lại năm query và xác nhận P95 ≤3000 ms.
- Preventive measure: thêm metric retrieval duration, alert P95 retrieval/overall latency, giữ sub-span `retrieve`, test regression timeout/fallback và diễn tập `rag_slow` định kỳ.

## 7. Đóng góp cá nhân

Git history local hiện chưa chứa đầy đủ các nhánh remote của thành viên. Các đóng góp đã có trên remote được dẫn trực tiếp theo branch/commit; các owner còn lại cần bổ sung URL commit/PR thật trước khi nộp.

| Thành viên | Phần việc | Commit/PR | Điều đã học |
|---|---|---|---|
| Lê Ngô Thanh Toàn | Dashboard spec, SLO, alert rules và runbook | Chưa có commit/PR riêng | Thiết kế symptom-based alerts gắn với SLO |
| Tạ Thị Thu Huyền | Test gate, Langfuse evidence, challenge CP3, report | Chưa có commit/PR riêng | Điều tra Metrics → Trace → Log |
| Nguyễn Đức Hưng | PII regex, scrub processor và Git hygiene | [`aff4f19`](https://github.com/FrankLe2111/Day13-K4-2A202601590/commit/aff4f19) | Redact PII trước khi serialize/ghi file |
| Giang Trung Quân | Middleware, correlation ID và logging context | [CP1/A.Logging](https://github.com/FrankLe2111/Day13-K4-2A202601590/tree/CP1/A.Logging) | Propagate context xuyên request/trace/log |

## 8. Bonus

- Cost optimization: `MAX_OUTPUT_TOKENS=180`; cost của 10 request `cost_spike` giảm từ 0.0722 USD xuống 0.0280 USD (61.2%). Evidence: [cost_before.json](evidence/cost_before.json), [cost_after.json](evidence/cost_after.json).
- Audit log: `AuditFileProcessor` ghi riêng `data/audit.jsonl`, chỉ nhận incident/config events và chạy sau PII scrub.
- Automation: `scripts/detect_anomalies.py` phát hiện latency/error-rate breach và raw PII. Evidence: [06_anomaly_detection.txt](evidence/06_anomaly_detection.txt).
- Hướng dẫn: [BONUS.md](../docs/BONUS.md).

## 9. Checklist evidence

- [x] `validate_logs.py` cuối: [ảnh output](evidence/01_validate_logs_output.png), [output text](evidence/07_validate_logs_final.txt).
- [x] Danh sách ≥10 traces: [03_tracing.png](evidence/03_tracing.png).
- [ ] Waterfall đầy đủ `run → retrieve → generate`: [05_waterfall.png](evidence/05_waterfall.png) hiện chỉ có `run`.
- [x] Log JSON có correlation ID và metadata: [08_logging_pii.jsonl](evidence/08_logging_pii.jsonl).
- [x] Log chứng minh PII đã redact: [08_logging_pii.jsonl](evidence/08_logging_pii.jsonl).
- [x] Dashboard sáu nhóm theo spec: [11_dashboard_spec.md](evidence/11_dashboard_spec.md); validator 6/6.
- [x] Alert rules/runbook: [evidence](evidence/10_alert_rules_runbook.md), [rules](../config/alert_rules.yaml), [runbook](../docs/alerts.md).
- [x] Challenge metrics/log: [metrics](<evidence/04_dashboard 6 panels.png>), [logs](evidence/09_challenge_logs.jsonl).
- [ ] Challenge trace: cần waterfall của `req-830f6999` và trace ID thật.
- [ ] Prompt v1/v2 và rollback: chưa có evidence.
- [ ] Commit/PR riêng của các owner và SHA cuối sau push.
