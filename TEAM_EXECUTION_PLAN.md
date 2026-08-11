# Kế hoạch thực hiện Day 13 — Nhóm 4 người

Mục tiêu: hoàn thiện observability cho API, có evidence kiểm chứng được, và nộp repo GitHub sạch. Đây là **một repo Git độc lập** (`Day13-K4-2A202601590`), remote `origin` đã trỏ tới GitHub; toàn bộ lệnh Git phải chạy trong thư mục này, không chạy ở thư mục cha `Depth-Anything-3`.

## 1. Definition of Done

Chỉ coi là hoàn thành khi đồng thời đạt các điều kiện sau:

- `python -m pytest -q` xanh.
- API `/health` trả `ok: true`; load test sinh log JSONL.
- `python scripts/validate_logs.py` đạt từ `80/100` trở lên (mục tiêu nhóm: `100/100`).
- Có ít nhất 10 trace thật trên Langfuse, hai prompt version, và một bằng chứng đổi label hoặc rollback.
- `python scripts/validate_dashboard.py` in `HỢP LỆ: 6/6 panel`; ảnh dashboard có đủ 6 panel, time range 60 phút, đơn vị và threshold.
- `config/slo.yaml`, `config/alert_rules.yaml`, `docs/alerts.md`, `submission/REPORT.md` hoàn chỉnh; `submission/evidence/` có evidence được report dẫn tới.
- Challenge chính thức được điều tra bằng chuỗi **Metrics → Trace → Log → root cause → fix → preventive measure**.
- Git không có `.env`, key, `.venv`, cache, log runtime hoặc PII; `main` đã push lên `origin` và có SHA/tag nộp bài.

## 2. Phân vai và ranh giới file

| Người | Owner | Sửa chính | Bàn giao bắt buộc | Không làm |
|---|---|---|---|---|
| A | Logging | `app/middleware.py`, `app/main.py` | correlation ID xuyên request, context log đầy đủ, header response | Không sửa PII regex hay alert |
| B | PII / Security | `app/pii.py`, `app/logging_config.py`, `.gitignore` nếu thiếu | redaction chạy trước khi ghi JSON; kiểm tra secret/PII | Không đổi contract dashboard/challenge |
| C | Metrics / Dashboard / Alerts | `config/slo.yaml`, `config/alert_rules.yaml`, `docs/alerts.md`, dashboard runtime | 6 panel runtime, 3 alert symptom-based, runbook | Không đổi `config/dashboard.yaml` để qua validator |
| D | QA / CP3 / Trace evidence | `tests/` khi cần, `submission/REPORT.md`, `submission/evidence/` | test gate, prompt v1/v2 và trace evidence, challenge CP3, báo cáo, tích hợp Git | Không sửa `config/challenge.json` |

D nhận thêm phần thao tác Langfuse/prompt version vì code trace đã có sẵn và đây là phần kiểm chứng tích hợp; không cần tách vai trò thứ năm.

### Handoff bắt buộc

- A gửi B/D: một response `x-request-id`, hai dòng log cùng `correlation_id`, và danh sách field context.
- B gửi D: output test PII và một dòng JSON chứng minh email/điện thoại/CCCD/thẻ đã bị che.
- C gửi D: ảnh 6 panel, output validator, ba alert và link heading runbook.
- D chỉ mở CP3 khi A, B, C đã pass các gate tương ứng; sau CP3, D gửi cả nhóm trace ID, correlation ID và kết luận root cause để mọi người chuẩn bị demo.

## 3. Chu kỳ làm việc chung

Mỗi cycle ngắn (25–40 phút) dùng cùng một quy tắc:

1. **Chọn một đầu ra kiểm chứng được.** Ví dụ: “mọi API log có `correlation_id`, `user_id_hash`, `session_id`, `feature`, `model`, `env`”.
2. **Một owner sửa trong nhánh riêng**; không chạm file thuộc owner khác.
3. **Tự kiểm tra nhỏ nhất**: test liên quan hoặc lệnh validator có thể thất bại nếu thay đổi sai.
4. **Review chéo 5 phút**: một người khác đọc diff, kiểm tra dữ liệu nhạy cảm và requirement gốc.
5. **Commit độc lập, push nhánh, rồi merge**; ghi SHA vào bảng đóng góp của report.
6. **Cập nhật evidence ngay khi có kết quả**, không đợi tới cuối buổi.

Nếu gate chưa pass thì lặp lại cùng cycle; không chuyển checkpoint chỉ vì code đã “trông hợp lý”.

## 4. Checkpoint theo 4 giờ

| Mốc | Thời gian | Owner dẫn | Gate để qua mốc | Evidence |
|---|---:|---|---|---|
| CP0 — Setup/baseline | 00:00–00:30 | D | môi trường, `/health`, baseline test/validator | ảnh health, output baseline, `.env` không lộ key |
| CP1 — Logging + PII | 00:30–01:30 | A, B | correlation/context/redaction đúng; validator log ≥80 | log JSON, header request ID, output validator, test PII |
| CP2 — Metrics + trace + dashboard | 01:30–02:30 | C, D | 10 trace; v1/v2/rollback; 6/6 dashboard; 3 alerts | trace IDs, ảnh prompt/rollback/dashboard, alert/runbook |
| CP3 — Challenge/QA | 02:30–03:30 | D | điều tra được bằng ba lớp evidence, fix/prevention rõ | metric, trace waterfall, log correlation ID, kết luận |
| Final — Report/Git/demo | 03:30–04:00 | D, cả nhóm review | test/preflight xanh, report và GitHub hoàn chỉnh | repo URL, SHA/tag, report, demo flow |

## 5. CP0 — Khởi động và baseline

Tất cả mở terminal trong repo lab:

```bash
cd /home/linhkastner/Depth-Anything-3/Day13-K4-2A202601590
git status --short
git pull --ff-only origin main
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python -m pytest -q
```

Chỉ chạy `git pull --ff-only` khi `git status --short` rỗng. Điền Langfuse credentials do Lab Coach cấp vào `.env`; không paste key vào chat, report, screenshot, terminal recording hoặc Git.

Terminal 1:

```bash
uvicorn app.main:app --reload --env-file .env
```

Terminal 2:

```bash
python scripts/load_test.py
python scripts/validate_logs.py
python scripts/validate_dashboard.py
```

D lưu screenshot `/health` và output baseline. Baseline có thể fail vì TODO; đây là bằng chứng trước khi sửa, không phải lỗi cần che đi.

## 6. CP1 — A: Logging

### Mục tiêu kỹ thuật

A hoàn thiện đúng luồng `request → middleware → structlog contextvars → response header`:

1. Trong `CorrelationIdMiddleware.dispatch`, gọi `clear_contextvars()` trước mỗi request.
2. Dùng `x-request-id` nếu client gửi; nếu không, sinh `req-<8-hex>` bằng `uuid.uuid4().hex[:8]`.
3. `bind_contextvars(correlation_id=...)`, gán cùng giá trị vào `request.state.correlation_id`.
4. Sau `call_next`, trả `x-request-id` và `x-response-time-ms` trong response headers.
5. Trong `/chat`, bind **trước** log `request_received`: `user_id_hash`, `session_id`, `feature`, `model=agent.model`, `env=os.getenv("APP_ENV", "dev")`.

Không log `body.user_id` thô. `user_id_hash` phải dùng `hash_user_id(body.user_id)` đã có sẵn.

### Tự kiểm tra A

```bash
python -m pytest -q tests/test_chat_observability.py tests/test_metrics.py
python scripts/load_test.py --concurrency 5
python scripts/validate_logs.py
```

Kiểm tra một response có `x-request-id`, rồi kiểm tra `request_received` và `response_sent` có cùng `correlation_id` và các field context. A commit riêng:

```text
feat(logging): propagate request correlation and context
```

## 7. CP1 — B: PII / Security

### Mục tiêu kỹ thuật

1. Giữ các detector email, điện thoại Việt Nam, CCCD và thẻ trong `app/pii.py`; thêm regex chỉ khi có requirement/evidence thật, không thêm detector suy đoán.
2. Trong `configure_logging`, đặt `scrub_event` **trước** `JsonlFileProcessor` và `JSONRenderer` để file JSONL chỉ nhận dữ liệu đã che.
3. Bảo đảm payload string được đi qua `scrub_text`; dùng `summarize_text` cho preview, không ghi full prompt/answer hay raw user ID.
4. Xác nhận `.gitignore` chứa ít nhất `.env`, `.venv/`, `data/logs.jsonl`, `data/audit.jsonl`, cache. Không commit log runtime dù đã redact.

### Tự kiểm tra B

```bash
python -m pytest -q tests/test_pii.py tests/test_validate_logs.py
python scripts/validate_logs.py
git ls-files .env data/logs.jsonl data/audit.jsonl
```

Lệnh `git ls-files` cuối không được in file nào. B commit riêng:

```text
feat(security): redact PII before JSON logging
```

## 8. CP2 — C: Metrics, dashboard, SLO và alerts

### Contract không được thay đổi

`config/dashboard.yaml` hiện là contract hợp lệ. Không đổi source `data/logs.jsonl`, sáu panel, event/field, đơn vị, time range 60 phút, refresh 15–30 giây hoặc threshold chỉ để làm validator pass.

Dashboard runtime cần đúng sáu panel sau:

| Panel | Dữ liệu | Hiển thị |
|---|---|---|
| Latency | `response_sent.latency_ms` | P50, P95, P99; SLO line 3000 ms |
| Traffic | `request_received` | count và request/phút |
| Errors | request received/failed, `error_type` | error rate + breakdown; threshold 2% |
| Cost | `response_sent.cost_usd` | theo phút + tổng; threshold 2.5 USD |
| Tokens | `tokens_in`, `tokens_out` | tổng từng loại |
| Quality | `quality_score` | mean; threshold 0.75 |

Có thể dùng công cụ dashboard nhóm đã có; không cần thêm framework chỉ để vẽ sáu biểu đồ. Bất kể công cụ nào, ảnh evidence phải thấy tên panel, time range, đơn vị và threshold.

### SLO/alert tối thiểu

C thay các `TODO` trong `config/slo.yaml`, `config/alert_rules.yaml`, `docs/alerts.md`. Ba alert nên bám trực tiếp các SLO hiện có:

| Alert | Điều kiện gợi ý | Severity | Owner | Ba bước runbook đầu |
|---|---|---|---|---|
| `latency_p95_breach` | P95 > 3000 ms trong 5 phút | high | C | xem panel latency → mở trace chậm → tìm log cùng correlation ID |
| `error_rate_breach` | error rate > 2% trong 5 phút | high | C | xem breakdown → mở trace lỗi → đọc `request_failed` |
| `daily_cost_breach` | total cost > 2.5 USD trong ngày | medium | C | so traffic/tokens → mở generation lớn → kiểm tra incident/config |

Đây là alert theo triệu chứng/SLO, không alert theo tên nội bộ như `rag_slow`. Nếu nhóm chọn ngưỡng khác, cập nhật đồng nhất trong SLO, rule, runbook và giải thích trong report.

### Tự kiểm tra C

```bash
python scripts/validate_dashboard.py
python scripts/inject_incident.py --scenario rag_slow
python scripts/load_test.py --concurrency 5
python scripts/inject_incident.py --scenario rag_slow --disable
```

Sau khi test incident practice, C chụp dashboard khi P95 tăng. C commit riêng:

```text
feat(observability): define SLOs alerts and dashboard evidence
```

## 9. CP2 — D: Langfuse, prompt version và trace evidence

Trên Langfuse tạo prompt text `day13-chat` với đúng ba biến:

```text
Feature={{feature}}
Docs={{docs}}
Question={{message}}
```

Thực hiện tuần tự:

1. Tạo prompt version 1, gắn `baseline` và `production`.
2. Tạo version 2, chỉ đổi nhỏ format/độ dài trả lời, gắn `candidate`.
3. Trong `.env`, chạy cùng input với `LANGFUSE_PROMPT_LABEL=baseline`, sau đó `candidate`; khởi động lại API mỗi lần đổi `.env`.
4. Chụp hai trace có `prompt_name`, `prompt_label`, `prompt_version`, prompt link/waterfall.
5. Chuyển `production` sang v2, chạy một request, rồi rollback `production` về v1; chụp trước/sau.
6. Tổng số trace phải ≥10. Nếu metadata là `prompt_source=local` hoặc `local-fallback`, kiểm tra host/key/name/label; không giả version trong code.

D ghi trace IDs và tên ảnh vào report ngay sau khi chụp.

## 10. CP3 — D: Challenge, QA và root-cause cycle

`config/challenge.json` đã được release trong repo hiện tại. D chỉ dùng nó qua script và tuyệt đối không sửa, thay thế hoặc hard-code output.

### Quy trình điều tra

1. Ghi baseline dashboard và `/metrics`.
2. Bật incident chính thức, không truyền `--scenario`:

   ```bash
   python scripts/inject_incident.py
   python scripts/load_test.py --challenge --concurrency 5
   ```

3. Từ metrics, nêu triệu chứng có số liệu và time window, ví dụ P95/error/cost/quality nào lệch SLO.
4. Mở một trace bất thường đúng time window, ghi trace ID, so sánh duration/span và prompt metadata.
5. Từ trace lấy correlation ID, tìm log JSON có cùng ID; ghi event, timestamp và field chứng minh nguyên nhân.
6. Kết luận root cause chỉ khi metric, trace và log nhất quán. Ghi fix action và preventive measure cụ thể.
7. Tắt incident sau khi lấy đủ evidence:

   ```bash
   python scripts/inject_incident.py --disable
   ```

### QA gate

```bash
python -m pytest -q
python scripts/validate_logs.py
python scripts/validate_dashboard.py
git diff --check
git status --short
```

Nếu test fail, D trả issue cho đúng owner; không tự sửa chéo file để “kịp deadline”, trừ khi owner đồng ý bàn giao.

## 11. Evidence và report

Lưu dưới `submission/evidence/` bằng tên dễ truy vết, ví dụ:

```text
01-health.png
02-validate-logs.txt
03-correlation-log.json
04-pii-redaction.json
05-traces-list.png
06-trace-waterfall.png
07-prompt-v1-v2.png
08-prompt-rollback.png
09-dashboard-6-panels.png
10-validate-dashboard.txt
11-cp3-metric.png
12-cp3-trace.png
13-cp3-log.json
```

Trong `submission/REPORT.md`, điền toàn bộ mục 1–7; đặc biệt:

- Liên kết ảnh bằng đường dẫn tương đối, ví dụ `submission/evidence/06-trace-waterfall.png`.
- Nêu trace ID/correlation ID/log line thật, không chỉ mô tả chung.
- Bảng đóng góp có một commit/PR của A, B, C, D tương ứng phần việc đã bàn giao.
- Không đưa API key, email, số điện thoại, CCCD, card number hoặc full raw prompt vào ảnh/report.

## 12. Cycle GitHub và commit cuối

Mỗi người làm trên clone/worktree hoặc nhánh riêng; không cùng checkout một thư mục khi làm song song.

```bash
git switch main
git pull --ff-only origin main
git switch -c feat/logging
```

Đổi tên nhánh tương ứng `feat/pii-security`, `feat/metrics-alerts`, `chore/qa-cp3`. Với mỗi phần việc:

```bash
git status --short
git diff --check
git add app/middleware.py app/main.py
git commit -m "feat(logging): propagate request correlation and context"
git push -u origin feat/logging
```

Thay danh sách file và message theo owner. Trước khi merge vào `main`, reviewer khác owner phải xác nhận test liên quan pass và diff không có secret/PII. Merge tuần tự A → B → C → D để D kiểm thử integration trên đủ thay đổi.

### Preflight ngay trước push `main`

```bash
git switch main
git pull --ff-only origin main
python -m pytest -q
python scripts/validate_logs.py
python scripts/validate_dashboard.py
git diff --check
git status --short
git ls-files .env data/logs.jsonl data/audit.jsonl
git log --oneline --decorate -10
```

`git status --short` chỉ được chứa file dự kiến sẽ commit; `git ls-files` không được in credential hay runtime log. Khi D đã cập nhật report/evidence, commit và push:

```bash
git add submission/REPORT.md submission/evidence TEAM_EXECUTION_PLAN.md
git commit -m "docs(submission): finalize report and evidence"
git tag -a submission-final -m "Day 13 final submission"
git push origin main --tags
git rev-parse HEAD
```

Ghi SHA output cuối và tag `submission-final` vào hệ thống Codelabs cùng URL repo. Dùng tag để cố định đúng commit nộp bài; không amend lặp lại chỉ để nhét SHA tự tham chiếu vào chính `REPORT.md`.

## 13. Kịch bản demo 3 phút

1. A gửi một `/chat`, chỉ ra `x-request-id` và JSON log cùng correlation ID/context.
2. B chỉ ra PII mẫu đã thành `[REDACTED_*]`, không xuất hiện raw trong log/Git.
3. C mở 6 panel, SLO line và một alert/runbook.
4. D tái hiện CP3: metric xấu → trace chậm/lỗi → log cùng ID → root cause/fix/prevention; sau đó chỉ report và tag GitHub.

Không mở `.env` trong demo. Mỗi người giải thích phần mình sở hữu để đáp ứng điểm cá nhân.
