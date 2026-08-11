# Template Alert và Runbook

Mỗi alert phải dựa trên triệu chứng người dùng hoặc SLO, không dựa trực tiếp vào tên implementation nội bộ.

## Alert 1: High Latency P95

- **Tên**: `high_latency_p95`
- **Severity**: `critical`
- **SLI/SLO liên quan**: `latency_p95_ms <= 3000ms` (Target 99.5%)
- **Điều kiện và thời gian duy trì**: `latency_p95_ms > 3000ms` kéo dài liên tục trên 5 phút
- **Ảnh hưởng tới người dùng**: Người dùng gặp độ trễ cao khi chờ AI phản hồi câu hỏi, trải nghiệm chat bị gián đoạn.
- **Ba bước kiểm tra đầu tiên**:
  1. **Metrics Panel**: Kiểm tra bảng điều khiển Latency P95 để xác định thời điểm bắt đầu xảy ra spike.
  2. **Langfuse Trace Waterfall**: Mở trace của các request bị chậm trong khung giờ đó, kiểm tra xem độ trễ nằm ở sub-span `retrieve` (RAG) hay `generate` (LLM).
  3. **Log Correlation ID**: Lấy `correlation_id` từ trace chậm, tra cứu trong `data/logs.jsonl` xem có log lỗi timeout hoặc retry không.
- **Mitigation tạm thời**:
  - Nếu RAG chậm: Tắt tạm thời RAG search hoặc chuyển sang cache/fallback mode bằng endpoint điều khiển incident.
  - Nếu LLM chậm: Chuyển hướng traffic sang model dự phòng hoặc tăng timeout limit.
- **Owner**: SRE / AI Team

---

## Alert 2: High Error Rate

- **Tên**: `high_error_rate`
- **Severity**: `critical`
- **SLI/SLO liên quan**: `error_rate_pct <= 2.0%` (Target 99.0%)
- **Điều kiện và thời gian duy trì**: `error_rate_pct > 2.0%` kéo dài liên tục trên 5 phút
- **Ảnh hưởng tới người dùng**: Câu hỏi bị trả về lỗi HTTP 500, người dùng không nhận được câu trả lời.
- **Ba bước kiểm tra đầu tiên**:
  1. **Errors Panel**: Kiểm tra tỷ lệ lỗi trên Dashboard và xem phân bố `error_type` (ví dụ: `RuntimeError`, `HTTPException`).
  2. **Trace Error Status**: Tìm các trace bị gắn nhãn Error trên Langfuse để xem điểm vỡ cụ thể.
  3. **Log Search**: Lọc log có `level="error"` và kiểm tra `payload.detail` cùng `correlation_id` liên quan.
- **Mitigation tạm thời**:
  - Tắt kịch bản sự cố bị bật nhầm (`/incidents/{name}/disable`).
  - Khởi động lại service API hoặc rollback phiên bản deployment trước đó.
- **Owner**: SRE / AI Team

---

## Alert 3: Cost Spike or Low Quality

- **Tên**: `high_token_cost_or_low_quality`
- **Severity**: `warning`
- **SLI/SLO liên quan**: `daily_cost_usd <= $2.5` và `quality_score_avg >= 0.75`
- **Điều kiện và thời gian duy trì**: `daily_cost_usd > $2.5` HOẶC `quality_score_avg < 0.75` kéo dài 15 phút
- **Ảnh hưởng tới người dùng**: Chất lượng câu trả lời bị giảm sút (chứa thông tin mờ nhạt) hoặc chi phí vận hành token tăng đột biến do prompt bị dài.
- **Ba bước kiểm tra đầu tiên**:
  1. **Tokens & Cost / Quality Panel**: Đánh giá lượng Token tiêu tốn per minute và chỉ số Quality Score bình quân.
  2. **Prompt Versioning**: Kiểm tra phiên bản Prompt (`prompt_version`, `prompt_label`) đang chạy trên sản xuất xem có thay đổi gần đây không.
  3. **Trace Metadata**: Kiểm tra `cost_usd` và `quality_score` của từng generation trên Langfuse.
- **Mitigation tạm thời**:
  - Rollback label `production` về phiên bản prompt trước đó (`v1` / `baseline`).
  - Giới hạn max output tokens của LLM.
- **Owner**: AI Engineering Team
