# Yêu cầu dashboard

Contract có thể kiểm tra bằng máy nằm tại `config/dashboard.yaml`. Hướng dẫn dựng và kiểm tra runtime nằm tại [DASHBOARD_SETUP.md](DASHBOARD_SETUP.md).

Dashboard chính cần đủ 6 nhóm thông tin:

1. Latency P50/P95/P99.
2. Traffic: request count hoặc QPS.
3. Error rate và breakdown theo loại lỗi.
4. Cost theo thời gian.
5. Tổng token input/output.
6. Quality proxy.

Chi tiết panel bắt buộc:

| Panel | Đơn vị | Khoảng thời gian mặc định | Threshold/SLO line | Công cụ |
| --- | --- | --- | --- | --- |
| Latency percentiles | ms | 60 phút | P95 <= 3000 ms | Grafana/Streamlit/spec từ `data/logs.jsonl`; Langfuse để drill-down trace |
| Request traffic | requests_per_minute | 60 phút | rate_per_minute >= 1 | Grafana/Streamlit/spec từ `data/logs.jsonl` |
| Error rate and breakdown | percent | 60 phút | error_rate_pct <= 2% | Grafana/Streamlit/spec từ `data/logs.jsonl` |
| Cost over time | usd | 60 phút | total <= 2.5 USD | Grafana/Streamlit/spec từ `data/logs.jsonl` |
| Input and output tokens | tokens | 60 phút | sum_by_field <= 50000 tokens | Grafana/Streamlit/spec từ `data/logs.jsonl` |
| Quality proxy | score_0_to_1 | 60 phút | mean >= 0.75 | Grafana/Streamlit/spec từ `data/logs.jsonl`; Langfuse để kiểm tra prompt/trace |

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
