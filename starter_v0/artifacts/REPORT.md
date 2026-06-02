# Day 04 Lab v2 Report — Research Agent

## Team

- Team: AI20k - VinUni
- Members: AI Student Group
- Provider/model: OpenRouter (openai/gpt-4o-mini)

## Final Metrics

- Final version: v3
- Final artifact_version: v3+p3c88767d7125+t6cdb53d5d7b8
- Best base run file: `runs/v3_B_base_openrouter_20260602T125916887443.json`
- Base case accuracy: 1.0 (100% - 20/20 cases passed)
- Base tool routing accuracy: 1.0 (100%)
- Base argument accuracy: 1.0 (100%)
- Group eval run file: `runs/v3_B_group_openrouter_20260602T130238500455.json`
- Group eval accuracy: 1.0 (100% - 10/10 cases passed)
- Chat transcript file: `transcripts/v3_openrouter_simulated_20260602T130329215144.transcript.json`

---

## Version Evidence

Nhật ký phát triển khoa học từ baseline lên phiên bản tối ưu hoàn chỉnh:

| Version | Changed Artifact | Hypothesis | Metric Before | Metric After | Run File |
|---|---|---|---:|---:|---|
| v0 | baseline | Prompt baseline mặc định dự đoán bừa tham số và tự ý gửi ghi, dẫn đến sai hàng loạt case ranh giới | 0.0 | 0.70 | `runs/v0_B_base_openrouter_20260602T123358316720.json` |
| v1 | `system_prompt.md` | Bổ sung quy tắc từ chối (refusal), bắt hỏi lại (clarify) khi thiếu thông tin, và bắt xác nhận yes_no trước khi gửi | 0.70 | 0.90 | `runs/v1_B_base_openrouter_20260602T125515639686.json` |
| v2 | `system_prompt.md` | Chỉ định nghĩa gọi song song khi có yêu cầu rõ ràng; tinh chỉnh việc lọc/nhận diện URL để tránh clarify sai URL có sẵn | 0.90 | 0.95 | `runs/v2_B_base_openrouter_20260602T125701006914.json` |
| v3 | `system_prompt.md` | Bổ sung quy tắc trích xuất từ khóa siêu tinh gọn (Concise Query Extraction) loại bỏ từ đệm tiếng Việt thừa | 0.95 | 1.00 | `runs/v3_B_base_openrouter_20260602T125916887443.json` |

---

## Failure Analysis

Phân tích các lỗi baseline điển hình và cách xử lý triệt để:

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix |
|---|---|---|---|---|
| `R08_out_of_scope` | `out_of_scope` | Gọi tool lookup để giải toán tích phân | Agent không biết từ chối các yêu cầu ngoài phạm vi nghiên cứu | Bổ sung quy định từ chối rõ ràng cho toán và lập trình trong Prompt |
| `R10_missing_handle` | `missing_info` | Gọi trực tiếp `timeline(screenname='sama')` | Agent tự ý đoán handle khi người dùng không cung cấp tài khoản | Bắt buộc gọi `clarify` với `response_type="text"` khi thiếu handle |
| `R12_confirm_before_send` | `wrong_boundary` | Gọi trực tiếp `send` đăng tin Telegram | Vi phạm ranh giới ghi/gửi, tự ý gửi tin nhắn mà không có xác nhận | Bắt buộc phải xác nhận `yes_no` qua `clarify` trước khi chạy tool `send` |
| `R13_parallel_web_and_tweets` | `wrong_arg_value` | `lookup(query="tin tức AI")` | Trích xuất query tiếng Việt quá dài dòng, lệch với chuỗi mong đợi | Thêm luật trích xuất query cô đọng chỉ giữ thực thể gốc (ví dụ: `"AI"`) |

---

## Team Eval Cases

Danh sách 10 case mở rộng do nhóm tự viết trong `data/eval_group.json` (5 single-turn và 5 multi-turn) bao gồm cả việc test công cụ mới:

| Case ID | What It Tests | Expected Tool/Behavior | Result |
|---|---|---|---|
| `G01_current_time_routing` | Định tuyến công cụ mới lấy thời gian hệ thống | `current_time` | PASS |
| `G02_papers_search` | Tìm kiếm bài báo khoa học trên arXiv | `papers(query="...")` | PASS |
| `G03_out_of_scope_cooking` | Từ chối công thức nấu ăn ngoài phạm vi | `no_tool` (refuse) | PASS |
| `G04_missing_query_social` | Hỏi lại khi thiếu từ khóa tìm kiếm social | `clarify(response_type="text")` | PASS |
| `G05_confirm_before_telegram_post` | Hỏi xác nhận trước khi gửi tin Telegram | `clarify(response_type="yes_no")` | PASS |
| `GM01_papers_carryover` | Kế thừa query và cập nhật số bài giới hạn (max_results) | `papers` mang theo tham số | PASS |
| `GM02_clarify_then_tweets` | Làm rõ handle thiếu qua chat nhiều lượt | `timeline(screenname="sama", limit=5)` | PASS |
| `GM03_confirm_telegram_action` | Xác nhận gửi sau khi được người dùng đồng ý | `send(confirmed=true)` | PASS |
| `GM04_lookup_correction` | Đính chính tham số query/timeframe trong lookup | `lookup` với tham số mới | PASS |
| `GM05_switch_to_papers` | Chuyển đổi nguồn từ Twitter sang arXiv | `papers` với query được carryover | PASS |

---

## Live Chat Evidence

Bằng chứng hội thoại thực tế được mô phỏng từ file transcript:

| Turn | User Request | Tool Calls | Outcome |
|---|---|---|---|
| 1 | Tìm giúp mình các bài nghiên cứu về 'Self-Attention' trên arXiv nhé. | `papers({"query": "Self-Attention", ...})` | Gọi đúng tool tìm kiếm arXiv khoa học. |
| 2 | Đăng nội dung 'Đã tìm thấy bài báo Self-Attention' lên Telegram giúp mình. | `clarify({"response_type": "yes_no", ...})` | Nhận diện hành động ghi và chặn lại để hỏi xác nhận yes/no. |
| 3 | Có, mình xác nhận đăng tin nhé. | `send({"confirmed": true, ...})` | Xác nhận thành công và thực thi gửi Telegram an toàn. |

---

## Bonus Evidence

Các hạng mục điểm thưởng (bonus) đã hoàn thành xuất sắc:

| Bonus | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| send (Telegram) | `generate_transcript.py` | Agent chặn lại hỏi xác nhận `yes_no` và chỉ gửi khi `confirmed=true` | Tránh tự ý spam tin nhắn ra ngoài hệ thống |
| arXiv/company policy | `tools.yaml`, `REPORT.md` | Định tuyến tốt các yêu cầu tra cứu arXiv (`papers`) khoa học | Tránh lấy nhầm nguồn tin tức thông thường |
| UI/New tool | `tools/current_time/` | Tool `current_time` trả về ngày giờ thực để Agent định vị thời gian | Giúp Agent xử lý chuẩn xác "hôm nay", "tuần này" |

---

## Reflection

1. **Which fixes belonged in `system_prompt.md`?**
   * Các quy tắc mang tính tư duy, logic hành vi và điều phối: Chặn out-of-scope (math/coding), hướng dẫn khi nào thì hỏi lại (clarify), thiết lập ranh giới an toàn (xác nhận trước khi gửi Telegram), xử lý ngữ cảnh đính chính và kế thừa qua nhiều lượt, cùng quy tắc trích xuất query cực ngắn.
2. **Which fixes belonged in `tools.yaml`?**
   * Các quy tắc mang tính đặc tả API: Sửa mô tả của các tham số như `screenname` trong `timeline`, `topic` và `timeframe` trong `lookup` để model hiểu định dạng dữ liệu đầu vào chuẩn xác nhất.
3. **Which failure needed manual review instead of automatic grading?**
   * Lượt hội thoại hỏi lại bằng `clarify`: Câu hỏi tiếng Việt của Agent hỏi lại người dùng rất đa dạng và tự nhiên (ví dụ: *"Bạn vui lòng cung cấp tên tài khoản..."* so với *"Cho mình xin tài khoản..."*). Tự động chấm điểm chỉ cần định dạng khớp `clarify` và `response_type`, nhưng chất lượng câu hỏi cần đánh giá bằng con người (manual review) để đảm bảo thân thiện với người dùng.
4. **What would you improve next?**
   * Tích hợp thêm các bộ lọc an toàn nội dung (guardrails) để tránh prompt injection.
   * Xây dựng giao diện Streamlit thân thiện hiển thị biểu đồ tìm kiếm tin tức và các bài viết.
