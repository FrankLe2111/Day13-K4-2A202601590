# Báo cáo Day 13 — AI Observability

## 1. Thông tin nhóm

- Tên nhóm: **VinCourse**
- Repository: <https://github.com/FrankLe2111/Day13-K4-2A202601590>
- Commit SHA tại thời điểm hoàn thiện báo cáo: `7373dc1efcede969beb9505806b6f318aea70f84`
- Lưu ý: cập nhật SHA trên bằng `git rev-parse HEAD` sau commit cuối trước khi nộp.

| Thành viên | MSSV | Vai trò |
|---|---|---|
| Lê Ngô Thanh Toàn | 2A202601590 | Metrics / Dashboard / Alerts |
| Tạ Thị Thu Huyền | 2A202601782 | QA / Trace evidence / Challenge / Report |
| Nguyễn Đức Hưng | 2A202601936 | PII / Security |
| Giang Trung Quân | 2A202601098 | Logging / Correlation ID |

## 2. Kết quả kiểm tra kỹ thuật

- `validate_logs.py`: **100/100**, không thiếu schema/context và không phát hiện PII leak. Evidence: [ảnh](evidence/01_validate_logs.png), [output text](evidence/01_validate_logs.txt).
- Public tests: **25 passed**. Evidence: [ảnh pytest](evidence/17_pytest.png), [output text](evidence/17_pytest.txt).
- Dashboard validator: **HỢP LỆ 6/6 panel**. Evidence: [ảnh](evidence/11_validate_dashboard.png), [output text](evidence/11_validate_dashboard.txt).
- Dashboard runtime đọc từ `data/logs.jsonl`, time range 60 phút và refresh/cache 30 giây.

## 3. Logging, correlation ID và PII

- Middleware tạo và truyền correlation ID xuyên suốt request.
- Log JSON có các trường context: `user_id_hash`, `session_id`, `feature`, `model`, `env`.
- Evidence [correlation log](evidence/09_correlation_log.png) cho thấy `request_received` và `response_sent` dùng cùng correlation ID.
- PII được scrub trước khi serialize/ghi file. Email, số điện thoại Việt Nam và số thẻ thử nghiệm được thay bằng `[REDACTED_EMAIL]`, `[REDACTED_PHONE_VN]`, `[REDACTED_CREDIT_CARD]`.
- Evidence PII: [ảnh redaction](evidence/10_pii_redaction.png), [JSONL redacted](evidence/10_pii_redaction.jsonl).

## 4. Tracing và prompt versioning

### Tracing

- Langfuse có danh sách tối thiểu 10 traces: [trace list](evidence/02_trace_list_10.png).
- Trace có cây observation `run → retrieve → generate`: [trace waterfall](evidence/03_trace_waterfall.png).
- `run` bao phủ workflow; `retrieve` truy xuất tài liệu; `generate` biên dịch managed prompt và tạo câu trả lời.

### Prompt versioning

- Prompt name: `day13-chat`.
- Version 1 giữ contract `feature/docs/message`, labels `baseline` và `production`: [prompt v1](evidence/04_prompt_v1.png).
- Version 2 bổ sung yêu cầu trả lời ngắn gọn, có căn cứ và thiếu dữ liệu thì nói rõ; label `candidate`: [prompt v2](evidence/05_prompt_v2.png).
- Trace v1:
  - Trace ID: `e2cf450002f34ac5d98955c5b2bd1c19`
  - Correlation ID: `req-0878efef`
  - Metadata: `prompt_source=langfuse`, `prompt_name=day13-chat`, `prompt_label=baseline`, `prompt_version=1`
  - Evidence: [trace prompt v1](evidence/06_trace_prompt_v1.png)
- Trace v2:
  - Trace ID: `b37b3b3b3f98e156b89ef79dfa96f6ac`
  - Correlation ID: `req-1cef15a3`
  - Metadata: `prompt_source=langfuse`, `prompt_name=day13-chat`, `prompt_label=candidate`, `prompt_version=2`
  - Evidence: [trace prompt v2](evidence/07_trace_prompt_v2.png)
- Sau kiểm thử, label `production` được rollback về version 1; version 2 giữ label `candidate`: [rollback evidence](evidence/08_prompt_rollback.png).

## 5. Dashboard, SLO, alerts và runbook

Dashboard runtime có đủ sáu nhóm chỉ số: latency percentiles, request traffic, error rate, cost, input/output tokens và quality proxy. Evidence: [dashboard 6 panel](evidence/12_dashboard_6_panels.png).

| SLI | Ngưỡng/SLO | Ý nghĩa |
|---|---:|---|
| Latency P95 | ≤ 3000 ms | Kiểm soát tail latency |
| Error rate | ≤ 2% | Giới hạn lỗi người dùng nhìn thấy |
| Daily cost | ≤ 2.5 USD | Kiểm soát ngân sách |
| Mean quality | ≥ 0.75 | Tránh tối ưu latency/cost làm giảm chất lượng |

Alert rules:

- `high_latency_p95`: warning khi P95 >3000 ms trong 5 phút.
- `elevated_error_rate`: critical khi error rate >5% trong 3 phút.
- `cost_budget_exceeded`: warning khi daily cost >2.5 USD.
- Evidence tổng hợp rule và runbook: [alert rules/runbook](evidence/13_alert_rules_runbook.png), [bản tóm tắt](evidence/10_alert_rules_runbook.md).

Runbook sử dụng luồng kiểm tra Metrics → Trace → Log, sau đó mitigation, xác nhận phục hồi và ghi nhận owner.

## 6. Điều tra challenge

- Challenge ID: `day13-k4-observability-v1`.
- Incident: `rag_slow`.
- Feature bị ảnh hưởng: `monitoring`.
- Challenge threshold: latency `2000 ms`.

### Metrics — xác định triệu chứng

Lần chạy challenge gồm 5 requests, có P50 `2652 ms`, P95/P99 `3888 ms`, error rate `0%` và quality trung bình `0.84`. P95 vượt threshold challenge `1888 ms`, cho thấy đây là sự cố latency chứ không phải error-rate incident. Evidence: [challenge metrics](evidence/14_challenge_metrics.png).

### Trace — khoanh vùng span bất thường

- Trace ID: `4bc55d59b74cfbe1aa73ccef7b742389`
- Correlation ID: `req-9954ae45`
- Session ID: `k4-challenge-final`
- Tổng duration: khoảng `3.79 s`.
- Span `retrieve`: khoảng `2.51 s`, chiếm phần lớn tổng duration.
- Span `generate`: khoảng `0.16 s`.
- Evidence: [challenge trace waterfall](evidence/15_challenge_trace_waterfall.png).

### Logs — chứng minh cùng request

Log của `req-9954ae45` ghi `feature=monitoring`, `session_id=k4-challenge-final`, event `request_received` và `response_sent`, với `latency_ms=3780`. Correlation ID trùng với trace, xác nhận request bị chậm trong cùng incident. Evidence: [challenge log](evidence/16_challenge_log.png).

### Root cause, fix và phòng ngừa

- Root cause: incident `rag_slow` làm retrieval tăng latency; trace chứng minh `retrieve` là span chiếm ưu thế, trong khi `generate` chỉ khoảng 0.16 giây.
- Fix action: tắt incident; kiểm tra vector-store/index/query; thêm retrieval timeout và fallback; giới hạn retry; cân nhắc cache cho truy vấn lặp lại.
- Xác nhận phục hồi: chạy lại cohort và kiểm tra P95 trở về ≤3000 ms, đồng thời error rate và quality không suy giảm.
- Preventive measures: xuất metric riêng cho retrieval duration, alert retrieval P95, giữ sub-span `retrieve`, thêm regression test cho timeout/fallback và diễn tập `rag_slow` định kỳ.

## 7. Đóng góp cá nhân

| Thành viên | Phần việc | Commit/branch | Điều đã học |
|---|---|---|---|
| Lê Ngô Thanh Toàn | Dashboard runtime/spec, SLO, alert rules và runbook | [`889a1e0`](https://github.com/FrankLe2111/Day13-K4-2A202601590/commit/889a1e02022b14eec96274e69424f7d5ac719cd9) | Thiết kế alert dựa trên triệu chứng và SLO |
| Tạ Thị Thu Huyền | Test gate, Langfuse evidence, prompt versioning, challenge và report | [`7373dc1`](https://github.com/FrankLe2111/Day13-K4-2A202601590/commit/7373dc1efcede969beb9505806b6f318aea70f84) | Điều tra Metrics → Trace → Log |
| Nguyễn Đức Hưng | PII regex, scrub processor và Git hygiene | [`aff4f19`](https://github.com/FrankLe2111/Day13-K4-2A202601590/commit/aff4f19) | Redact PII trước khi ghi log |
| Giang Trung Quân | Middleware, correlation ID và logging context | [CP1/A.Logging](https://github.com/FrankLe2111/Day13-K4-2A202601590/tree/CP1/A.Logging) | Propagate context xuyên request, trace và log |

## 8. Bonus

- Cost optimization: bật incident `cost_spike` và chạy cùng 10 requests cho hai phiên. Baseline không giới hạn output (`MAX_OUTPUT_TOKENS=0`) dùng 4748 output tokens và tốn `0.0722 USD`; sau khi giới hạn `MAX_OUTPUT_TOKENS=180`, output giảm còn 1800 tokens và chi phí còn `0.0280 USD`. Chi phí giảm khoảng **61.2%**, output tokens giảm khoảng **62.1%**. Evidence: [ảnh before/after](evidence/18_cost_optimization.png), [before JSON](evidence/cost_before.json), [after JSON](evidence/cost_after.json).
- Automation: `scripts/detect_anomalies.py` phát hiện latency/error-rate breach và PII; evidence: [anomaly output](evidence/06_anomaly_detection.txt).
- Audit log: `AuditFileProcessor` ghi riêng các sự kiện allowlist `incident_enabled`, `incident_disabled`, `config_changed` vào `data/audit.jsonl` sau bước PII scrub. Evidence runtime cho thấy các sự kiện enable/disable của `cost_spike` và `rag_slow`, có timestamp và correlation ID: [audit log](evidence/19_audit_log.png).

## 9. Checklist evidence

- [x] Validate logs 100/100.
- [x] Tối thiểu 10 traces.
- [x] Waterfall `run → retrieve → generate`.
- [x] Prompt v1/v2 và trace gắn đúng managed version/label.
- [x] Rollback `production` về version 1.
- [x] Correlation ID và metadata log.
- [x] Email, phone và credit card đã redact.
- [x] Dashboard validator 6/6.
- [x] Dashboard runtime đủ sáu panel.
- [x] Alert rules và runbook.
- [x] Challenge Metrics → Trace → Log với trace ID và correlation ID cụ thể.
- [x] Pytest 25 passed.
- [x] Commit/branch đóng góp của từng thành viên.
- [x] Bonus cost optimization có before/after và số liệu giảm chi phí.
- [x] Bonus audit log tách riêng các sự kiện quan trọng.
