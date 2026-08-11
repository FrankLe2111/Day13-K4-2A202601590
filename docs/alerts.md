# Alert Runbook

Các alert dưới đây dựa trên triệu chứng người dùng hoặc SLO của dịch vụ
`day13-observability-lab`. Khi điều tra, luôn đi theo chuỗi
**Metrics → Trace → Log** và ghi lại time window, trace ID cùng correlation ID.

## Alert 1

- **Tên:** `high_latency_p95`
- **Severity:** `warning`
- **SLI/SLO liên quan:** `latency_p95_ms`; P95 ≤ 3000 ms, mục tiêu đạt 99.5% trong cửa sổ 28 ngày.
- **Điều kiện kích hoạt:** `latency_p95 > 3000 ms` liên tục trong 5 phút.
- **Ảnh hưởng tới người dùng:** Phản hồi `/chat` chậm, có thể gây timeout, người dùng gửi lại request và làm traffic tăng thêm.
- **Ba bước kiểm tra đầu tiên:**
  1. Mở panel **Latency percentiles**, xác nhận P95 vượt 3000 ms, ghi time window và so sánh P50/P99 để biết phạm vi ảnh hưởng.
  2. Trong đúng time window, mở một trace chậm trên Langfuse; so sánh duration của các span `retrieve` và `generate`, đồng thời ghi trace ID.
  3. Lấy `correlation_id` từ trace, tìm các event `request_received`, `response_sent` hoặc `request_failed` tương ứng trong `data/logs.jsonl`; kiểm tra `latency_ms`, `feature`, `model` và lỗi liên quan.
- **Mitigation tạm thời:** Tắt incident nếu đang bật; giảm concurrency/rate, chuyển sang prompt hoặc model ổn định, và tạm thời bỏ qua dependency chậm bằng fallback đã được phê duyệt.
- **Owner:** `on-call-engineer`

## Alert 2

- **Tên:** `elevated_error_rate`
- **Severity:** `critical`
- **SLI/SLO liên quan:** `error_rate_pct`; SLO error rate ≤2%, mục tiêu đạt 99% trong cửa sổ 28 ngày.
- **Điều kiện kích hoạt:** `error_rate_pct > 5%` liên tục trong 3 phút. Rule page ở 5%, trong khi dashboard vẫn phải cảnh báo vi phạm SLO từ 2%.
- **Ảnh hưởng tới người dùng:** Request `/chat` trả lỗi hoặc không có câu trả lời, phiên làm việc bị gián đoạn và có nguy cơ mất niềm tin vào dịch vụ.
- **Ba bước kiểm tra đầu tiên:**
  1. Mở panel **Error rate and breakdown**, xác nhận tỷ lệ lỗi, time window và nhóm `error_type` chiếm ưu thế.
  2. Mở một trace lỗi trong cùng time window; xác định span lỗi (`retrieve`, `generate` hoặc `run`) và ghi trace ID cùng correlation ID.
  3. Tìm event `request_failed` có cùng `correlation_id` trong `data/logs.jsonl`; đối chiếu timestamp, `error_type`, `feature`, `model` và các event trước đó.
- **Mitigation tạm thời:** Tắt incident/config vừa bật, rollback thay đổi gần nhất, chuyển sang dependency hoặc prompt ổn định; nếu cần, giới hạn traffic cho feature lỗi trong khi giữ `/health` hoạt động.
- **Owner:** `on-call-engineer`

## Alert 3

- **Tên:** `cost_budget_exceeded`
- **Severity:** `warning`
- **SLI/SLO liên quan:** `daily_cost_usd`; tổng chi phí ≤2.5 USD/ngày, mục tiêu đạt 100% trong cửa sổ 28 ngày.
- **Điều kiện kích hoạt:** `daily_cost_usd > 2.5 USD` trong ngày hiện tại.
- **Ảnh hưởng tới người dùng:** Chưa chắc gây lỗi ngay, nhưng có thể buộc dịch vụ giảm quota, đổi model hoặc dừng feature, từ đó làm giảm khả dụng/chất lượng.
- **Ba bước kiểm tra đầu tiên:**
  1. Mở panel **Cost over time**, xác nhận tổng cost vượt 2.5 USD và xác định phút/time window có mức tăng bất thường.
  2. So sánh panel **Request traffic** và **Input and output tokens** để phân biệt tăng cost do traffic hay do token trên mỗi generation; mở trace có generation lớn nhất và ghi trace ID.
  3. Lấy correlation ID từ trace, tìm `response_sent` tương ứng trong `data/logs.jsonl`; kiểm tra `cost_usd`, `tokens_in`, `tokens_out`, `feature` và `model`.
- **Mitigation tạm thời:** Tắt incident cost spike, giới hạn output token/rate, chuyển traffic sang model rẻ hơn hoặc tạm dừng feature gây chi phí cao sau khi được owner phê duyệt.
- **Owner:** `team-lead`

## Tự kiểm

- [ ] Có đúng 3 alert và tên khớp `config/alert_rules.yaml`.
- [ ] Severity, điều kiện kích hoạt và owner khớp `config/alert_rules.yaml`.
- [ ] SLI, objective và target khớp `config/slo.yaml`.
- [ ] Mỗi alert mô tả ảnh hưởng tới người dùng.
- [ ] Mỗi alert có đúng ba bước kiểm tra đầu tiên theo Metrics → Trace → Log.
- [ ] Mỗi alert có mitigation tạm thời khả thi và có owner rõ ràng.
- [ ] Link runbook trong rule trỏ đúng các heading `#alert-1`, `#alert-2`, `#alert-3`.
- [ ] Không có API key, PII hoặc raw prompt trong tài liệu/evidence.
