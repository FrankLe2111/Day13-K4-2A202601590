# Yêu cầu dashboard

Contract có thể kiểm tra bằng máy nằm tại `config/dashboard.yaml`. Hướng dẫn dựng và kiểm tra runtime nằm tại [DASHBOARD_SETUP.md](DASHBOARD_SETUP.md).

Dashboard chính cần đủ 6 nhóm thông tin:

1. Latency P50/P95/P99.
2. Traffic: request count hoặc QPS.
3. Error rate và breakdown theo loại lỗi.
4. Cost theo thời gian.
5. Tổng token input/output.
6. Quality proxy.

Tiêu chuẩn trình bày:

- Khoảng thời gian mặc định: 1 giờ.
- Tự refresh mỗi 15–30 giây nếu công cụ hỗ trợ.
- Có threshold hoặc SLO line.
- Ghi rõ đơn vị.
- Chỉ giữ 6–8 panel quan trọng ở lớp chính.
- Screenshot phải nhìn được tên panel và khoảng thời gian.

Kiểm tra contract trước khi chụp evidence:

```bash
python scripts/validate_dashboard.py
```

## Công cụ và nguồn dữ liệu

- Công cụ sử dụng: dashboard dạng spec (không phụ thuộc Grafana hoặc Langfuse).
- Nguồn dữ liệu: `data/logs.jsonl`.
- Contract kiểm tra bằng máy: `config/dashboard.yaml`.
- Khoảng thời gian mặc định: 60 phút gần nhất.
- Tự động làm mới: 30 giây.
- Langfuse được dùng cho trace waterfall và prompt version, không phải nguồn dữ liệu của sáu panel này.

## Đặc tả 6 panel

| Panel | Dữ liệu và phép tổng hợp | Đơn vị | Khoảng thời gian | Threshold/SLO line |
|---|---|---|---|---|
| Latency percentiles | `response_sent.latency_ms`; P50, P95, P99 | ms | 60 phút | P95 ≤ 3000 ms; hiển thị SLO line tại 3000 ms |
| Request traffic | Số `request_received` và rate theo phút | requests/phút | 60 phút | Rate ≥ 1 request/phút |
| Error rate and breakdown | Tỷ lệ `request_failed` trên `request_received`; phân nhóm theo `error_type` | % | 60 phút | Error rate ≤ 2%; hiển thị threshold line tại 2% |
| Cost over time | Tổng `response_sent.cost_usd` theo phút và tổng toàn khoảng | USD | 60 phút | Tổng cost ≤ 2.5 USD |
| Input and output tokens | Tổng riêng `tokens_in` và `tokens_out` từ `response_sent` | tokens | 60 phút | Tổng theo field ≤ 50,000 tokens |
| Quality proxy | Trung bình `response_sent.quality_score` | điểm 0–1 | 60 phút | Mean ≥ 0.75; hiển thị threshold line tại 0.75 |

## Evidence

Phương án evidence hiện tại là đặc tả đầy đủ trong file này, đối chiếu với
`config/dashboard.yaml`. Kết quả validator phải được lưu tại
`submission/evidence/10-validate-dashboard.txt` và phải có dòng
`HỢP LỆ: 6/6 panel có trong dashboard contract.`

Nếu nhóm dựng dashboard runtime bằng Grafana hoặc Langfuse, bổ sung ảnh
`submission/evidence/09-dashboard-6-panels.png`. Ảnh phải nhìn thấy đủ tên sáu
panel, time range 60 phút, đơn vị và các threshold/SLO line nêu trên.
