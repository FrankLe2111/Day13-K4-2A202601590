# Alert và Runbook

Mỗi alert phải dựa trên triệu chứng người dùng hoặc SLO, không dựa trực tiếp vào tên implementation nội bộ.

## Alert 1 — `latency_p95_breach`

- Tên: `latency_p95_breach`
- Severity: high
- SLI/SLO liên quan: `latency_p95_ms`, mục tiêu P95 ≤ 3000 ms, cửa sổ 28 ngày.
- Điều kiện và thời gian duy trì: P95 > 3000 ms liên tục 5 phút.
- Ảnh hưởng tới người dùng: chat phản hồi chậm hoặc timeout.
- Ba bước kiểm tra đầu tiên: xem panel latency → mở trace chậm nhất → tìm log cùng correlation ID.
- Mitigation tạm thời: tắt incident/tool chậm, giảm concurrency hoặc chuyển traffic về model/prompt ổn định.
- Owner: C (Metrics/Alerts).

## Alert 2 — `error_rate_breach`

- Tên: `error_rate_breach`
- Severity: high
- SLI/SLO liên quan: `error_rate_pct`, mục tiêu ≤ 2% trong cửa sổ 28 ngày.
- Điều kiện và thời gian duy trì: error rate > 2% liên tục 5 phút.
- Ảnh hưởng tới người dùng: request thất bại hoặc nhận HTTP 500.
- Ba bước kiểm tra đầu tiên: xem breakdown `error_type` → mở trace lỗi → đọc `request_failed`/`unhandled_exception`.
- Mitigation tạm thời: tắt scenario lỗi, rollback prompt candidate hoặc giảm tải.
- Owner: C (Metrics/Alerts), phối hợp D (QA/CP3).

## Alert 3 — `daily_cost_breach`

- Tên: `daily_cost_breach`
- Severity: medium
- SLI/SLO liên quan: `daily_cost_usd`, mục tiêu ≤ 2.5 USD/ngày.
- Điều kiện và thời gian duy trì: tổng cost ngày > 2.5 USD.
- Ảnh hưởng tới vận hành: chi phí tăng bất thường dù traffic có thể không tăng.
- Ba bước kiểm tra đầu tiên: so traffic với token totals → tìm generation có output lớn → kiểm tra prompt/model/incident.
- Mitigation tạm thời: giới hạn output tokens, tạm dừng traffic thử nghiệm, rollback prompt/model.
- Owner: C (Metrics/Alerts).
