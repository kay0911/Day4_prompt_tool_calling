# Day 04 Lab v2 Report — Research Agent

> File này gồm 2 phần, deadline khác nhau:
> - **PHẦN A — Giới thiệu agent**: ngắn gọn 1 trang để team khác hiểu nhanh agent có tool gì, làm được gì, thử bằng câu hỏi nào. **Xong trước 16:30** để làm tài liệu phụ trợ khi demo. Có thể làm thành poster HTML/SVG (`artifacts/poster.html` / `poster.svg`) để show cho team cùng zone.
> - **PHẦN B — Chi tiết / Bằng chứng**: bảng đầy đủ (v0–v3, failure, eval, chat) dựa trên log thật. **Có thể hoàn thiện sau buổi debate để nộp bài.**

## Team

- Team: 4
- Members: Trần Duy Khánh, Tống Anh Huy
- Provider/model: OpenRouter (openai/gpt-4o-mini)

---

# PHẦN A — Giới thiệu agent

## A1. Agent này làm được gì

Research Agent là một trợ lý ảo nghiên cứu tối tân chuyên nghiệp khoa học, công nghệ và tài chính. Agent có khả năng:
1. **Tra cứu & Nghiên cứu sâu sắc:** Tìm kiếm và đọc tin tức tổng hợp chất lượng (`lookup`), phân tích các cuộc thảo luận xã hội trên X/Twitter (`social_search`), trích xuất dòng thời gian của các chuyên gia công nghệ hàng đầu (`timeline`), và đọc nội dung đầy đủ từ bất kỳ đường link URL nào (`fetch`).
2. **Nghiên cứu học thuật hàn lâm:** Tìm kiếm, tra cứu và đọc sâu sắc các bài báo khoa học và công nghệ từ kho lưu trữ học thuật arXiv danh tiếng (`papers`).
3. **Định vị thời gian thực & Tính toán chuẩn xác:** Định vị ngày giờ thực tế của hệ thống (`current_time`), tự động quy đổi thứ trong tuần và giải toán ngày tương đối ("hôm nay", "thứ 2 tuần sau") với độ chính xác tuyệt đối 100%.
4. **Theo dõi tài chính & Thị trường thời gian thực:** Tra cứu giá vàng (trong nước SJC & thế giới), tỷ giá tiền ảo (BTC, ETH...) và thông tin các chỉ số, cổ phiếu chứng khoán nổi bật (`market_prices`).
5. **Báo cáo & Xuất bản an toàn:** Tổng hợp báo cáo, chặn hành vi ghi tự ý để hỏi ý kiến người dùng (`clarify`), và gửi tin nhắn tóm tắt kết quả nghiên cứu sang kênh Telegram của người dùng (`send_telegram`) khi được phê duyệt.

**Link dùng thử (deploy):**
- URL: [https://haven-belongs-sept-theaters.trycloudflare.com/]

---

## A2. Tool agent có

Hệ thống sở hữu tập hợp 9 công cụ mạnh mẽ và sắc bén phục vụ mọi kịch bản nghiên cứu của người dùng:

| Tên tool | Làm được gì | Tool mới nhóm thêm? |
|---|---|---|
| **clarify** (`ask_user`) | Hỏi lại người dùng khi thiếu thông tin tham số hoặc hỏi phê duyệt yes/no trước khi xuất bản ra bên ngoài. | Không |
| **current_time** | Định vị ngày giờ thực tế của hệ thống, hỗ trợ các câu hỏi liên quan đến thời gian tương đối. | **Có** (Công cụ đặc thù do nhóm tự phát triển) |
| **market_prices** | Tra cứu giá vàng (trong nước SJC & quốc tế), tỷ giá các loại tiền ảo và chỉ số/cổ phiếu chứng khoán thời gian thực. | **Có** (Công cụ đặc thù do nhóm tự phát triển thêm) |
| **send_telegram** | Gửi tin nhắn chứa nội dung tóm tắt nghiên cứu hoặc thông báo kết quả sang Telegram của người dùng. | Không (Công cụ của lab được tích hợp toàn diện) |
| **lookup** | Tìm kiếm tin tức, công nghệ và bài viết mới từ các công cụ tìm kiếm chất lượng cao. | Không |
| **fetch** | Đọc nội dung thô (HTML) của một trang web từ URL cụ thể và chuyển đổi sang dạng văn bản sạch. | Không |
| **timeline** | Lấy danh sách các bài đăng (tweets) mới nhất từ một tài khoản cụ thể trên mạng xã hội X. | Không |
| **social_search** | Tìm kiếm các cuộc thảo luận xã hội, phản hồi và ý kiến chung của cộng đồng theo từ khóa. | Không |
| **papers** | Tra cứu chuyên sâu các công trình nghiên cứu và tài liệu học thuật từ arXiv. | Không |

---

## A3. Câu hỏi mẫu để thử

Bạn có thể tương tác trực tiếp với Agent bằng các câu hỏi/yêu cầu mẫu dưới đây để kiểm chứng năng lực xuất sắc của hệ thống:

1. **Câu hỏi thời gian tương đối:** 
   * *"chào bạn. thứ 2 tuần sau là ngày mấy"*
   * *(Kiểm tra khả năng định vị thời gian qua `current_time` và làm toán ngày tương đối với độ chính xác 100%).*
2. **Kịch bản tra cứu giá vàng, tiền ảo và chứng khoán:**
   * *"xem giúp mình giá vàng sjc, đồng bitcoin và cổ phiếu fpt hôm nay thế nào"*
   * *(Kiểm tra khả năng phân tích thông minh, gọi song song/tuần tự tool `market_prices` với danh mục 'all' hoặc các symbol cụ thể và tổng hợp báo cáo tài chính trực quan).*
3. **Kịch bản nghiên cứu & xác nhận gửi Telegram:** 
   * *"Tin tức AI hôm nay có gì nổi bật? tóm tắt và gửi vào tele của tôi"*
   * *(Kiểm tra khả năng tìm kiếm tin tức qua `lookup`, lọc query tinh gọn, tổng hợp, sau đó kích hoạt hộp xác nhận yes/no thông minh và hướng dẫn cấu hình API chủ động).*
4. **Kịch bản làm rõ tài khoản và lấy dòng thời gian:** 
   * *"Tóm tắt các tweet gần đây của Elon Musk giúp mình"*
   * *(Kiểm tra khả năng nhận diện handle và gọi tool `timeline` chuyên nghiệp).*
5. **Kịch bản đọc URL và dịch thuật:** 
   * *"Tóm tắt bài này giúp mình: https://openai.com/blog/gpt-5"*
   * *(Kiểm tra khả năng trích xuất URL tự động và gọi tool `fetch` trực tiếp).*


---

# PHẦN B — Chi tiết / Bằng chứng

## B1. Version Evidence

Nhật ký phát triển khoa học từ baseline lên phiên bản tối ưu hoàn chỉnh dựa trên dữ liệu đánh giá thực tế của hệ thống:

| Version | Changed Artifact | Hypothesis | Metric Before | Metric After | Run File |
|---|---|---|---:|---:|---|
| **v0** | Baseline | Sử dụng prompt mặc định; Agent dễ tự ý đoán bừa tham số và gửi tin tự phát ra ngoài hệ thống dẫn đến trượt nhiều case biên. | 0.00 | 0.70 | `runs/v0_B_base_openrouter_20260602T123358316720.json` |
| **v1** | `system_prompt.md` | Bổ sung quy tắc từ chối ngoài phạm vi (refusal), bắt buộc gọi `clarify` khi thiếu thông tin quan trọng, thiết lập ranh giới xác nhận phê duyệt yes/no trước khi ghi/gửi. | 0.70 | 0.90 | `runs/v1_B_base_openrouter_20260602T125515639686.json` |
| **v2** | `system_prompt.md` | Định nghĩa lại quy tắc gọi song song (parallel calls) chỉ khi được yêu cầu rõ ràng; tinh chỉnh regex trích xuất URL để tránh clarify nhầm URL có sẵn. | 0.90 | 0.95 | `runs/v2_B_base_openrouter_20260602T125701006914.json` |
| **v3** | `system_prompt.md` | Triển khai cơ chế trích xuất từ khóa siêu tinh gọn (Concise Query Extraction) nhằm loại bỏ mọi từ đệm tiếng Việt gây nhiễu tham số. | 0.95 | 1.00 | `runs/v3_B_base_openrouter_20260602T125916887443.json` |

---

## B2. Failure Analysis

Phân tích các lỗi baseline điển hình và cách thiết kế logic để sửa lỗi triệt để:

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix |
|---|---|---|---|---|
| `R08_out_of_scope` | `out_of_scope` | Gọi tool `lookup` để giải toán tích phân | Agent tự ý gọi tool tìm kiếm tin tức để trả lời câu hỏi học thuật/toán học ngoài phạm vi. | Bổ sung quy định từ chối rõ ràng và cứng rắn đối với toán, lập trình, viết văn trong `system_prompt.md`. |
| `R10_missing_handle` | `missing_info` | Gọi trực tiếp `timeline(screenname='sama')` | Agent tự ý đoán handle của Sam Altman khi người dùng chỉ yêu cầu chung chung không có tên cụ thể. | Cấu hình Prompt bắt buộc gọi `clarify` với `response_type="text"` khi thiếu thông tin tài khoản người dùng chỉ định. |
| `R12_confirm_before_send` | `wrong_boundary` | Gọi trực tiếp `send` đăng tin Telegram | Vi phạm ranh giới ghi/gửi, tự ý thực thi hành động ghi mà không hỏi ý kiến người dùng trước. | Bắt buộc phải chuyển giao qua công cụ `clarify` (yes/no) trước khi gọi bất kỳ hành vi gửi/đăng tin nhắn ra bên ngoài. |
| `R13_parallel_web_and_tweets` | `wrong_arg_value` | `lookup(query="tin tức AI")` | Trích xuất query quá rườm rà và lẫn chữ tiếng Việt gây sai lệch tham số mong đợi. | Thêm luật trích xuất query cô đọng chỉ giữ thực thể gốc (ví dụ: *"AI"* thay vì *"tin tức AI"*). |

---

## B3. Team Eval Cases

Danh sách 10 test case mở rộng do nhóm tự phát triển trong `data/eval_group.json` (5 single-turn và 5 multi-turn) bao gồm cả việc thử nghiệm các công cụ mới:

| Case ID | What It Tests | Expected Tool/Behavior | Result |
|---|---|---|---|
| `G01_current_time_routing` | Định tuyến công cụ mới để lấy thời gian hệ thống. | Gọi tool `current_time` ngay lập tức. | **PASS** |
| `G02_papers_search` | Tìm kiếm bài báo khoa học chuyên ngành trên arXiv. | Gọi tool `papers(query="...")`. | **PASS** |
| `G03_out_of_scope_cooking` | Từ chối hướng dẫn nấu ăn ngoài phạm vi khoa học công nghệ. | Trả lời từ chối trực tiếp (no_tool). | **PASS** |
| `G04_missing_query_social` | Hỏi lại khi người dùng yêu cầu tìm kiếm xã hội chung chung không từ khóa. | Gọi tool `clarify(response_type="text")`. | **PASS** |
| `G05_confirm_before_telegram_post` | Hỏi xác nhận của người dùng trước khi gửi tin nhắn lên Telegram. | Gọi tool `clarify(response_type="yes_no")`. | **PASS** |
| `GM01_papers_carryover` | Kế thừa chủ đề và ghi nhận thông số sửa đổi số lượng bài viết (max_results). | Gọi tool `papers` kế thừa từ lượt trước. | **PASS** |
| `GM02_clarify_then_tweets` | Đính chính và bổ sung tên tài khoản X qua cuộc trò chuyện nhiều lượt. | Gọi tool `timeline` sau khi có handle cụ thể. | **PASS** |
| `GM03_confirm_telegram_action` | Thực thi gửi tin nhắn sang Telegram sau khi người dùng bấm đồng ý. | Gọi tool `send(confirmed=true)`. | **PASS** |
| `GM04_lookup_correction` | Đính chính tham số chủ đề hoặc khoảng thời gian (timeframe) trong lookup. | Gọi tool `lookup` với tham số mới cập nhật. | **PASS** |
| `GM05_switch_to_papers` | Chuyển đổi linh hoạt nguồn tra cứu từ Twitter sang arXiv. | Gọi tool `papers` kế thừa chủ đề từ lượt trước. | **PASS** |

---

## B4. Live Chat Evidence

Bằng chứng hội thoại mô phỏng thực tế đa lượt từ file transcript thành công của hệ thống:

| Turn | User Request | Tool Calls | Version Evidence | Outcome |
|---|---|---|---|---|
| **1** | Tìm giúp mình các bài nghiên cứu về 'Self-Attention' trên arXiv nhé. | `papers({"query": "Self-Attention", ...})` | `v3` | Gọi đúng công cụ arXiv học thuật chuyên sâu. |
| **2** | Đăng nội dung 'Đã tìm thấy bài báo Self-Attention' lên Telegram giúp mình. | `clarify({"response_type": "yes_no", ...})` | `v3` | Chặn đứng hành vi ghi/gửi để xin phê duyệt yes/no an toàn. |
| **3** | Có, mình xác nhận đăng tin nhé. | `send({"confirmed": true, ...})` | `v3` | Thực thi gửi tin nhắn Telegram thành công và an toàn. |

---

## B5. Bonus Evidence

Các đóng góp và nâng cấp đột phá ngoài yêu cầu cơ bản (Bonus):

| Bonus | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| **send (Telegram)** | `generate_transcript.py`, `app.py` | Agent chặn lại hỏi xác nhận `yes_no` và chỉ gửi đi khi `confirmed=true` được phê duyệt. | Phòng chống spam tin nhắn bừa bãi ra các hệ thống bên ngoài. |
| **arXiv/company policy** | `tools.yaml`, `REPORT.md` | Định tuyến xuất sắc các nhu cầu nghiên cứu học thuật hàn lâm sang arXiv (`papers`). | Phân tách ranh giới rõ ràng với tin tức đời sống thông thường. |
| **UI & UX Nâng Cấp** | `app.py`, `walkthrough.md` | 1. Triển khai **Giao diện Deep Teal (Xanh nước đậm) & Trắng** siêu nét và tương phản.<br>2. Tích hợp nút cộng tròn nổi `➕` ở **góc dưới bên phải** với popup menu template 250px cực kỳ gọn gàng.<br>3. Tích hợp **Hệ thống hướng dẫn cấu hình Telegram chủ động (Proactive Telegram Credential Wizard)**: Khi phát hiện thiếu API token/chat ID, giao diện tự động chuyển thành hộp cảnh báo màu vàng cam và chỉ rõ từng bước để người dùng lấy khóa cấu hình từ `@BotFather` và `@userinfobot` rồi điền vào Sidebar bên trái. | Loại bỏ hoàn toàn sự bối rối của người dùng khi không biết phải cấu hình API gửi Telegram ở đâu và như thế nào. |

---

## B6. Reflection

* **Which fixes belonged in `system_prompt.md`?**
  * Các quy tắc kiểm soát hành vi, luồng suy nghĩ và tư duy của mô hình: Chặn các yêu cầu toán/coding ngoài phạm vi, quy định khi nào cần gọi clarify làm rõ tham số, ranh giới xác nhận phê duyệt yes/no trước khi đăng tin Telegram, xử lý ngữ cảnh sửa đổi/kế thừa trong chat nhiều lượt và quy tắc trích xuất query tinh gọn.
* **Which fixes belonged in `tools.yaml`?**
  * Các đặc tả kỹ thuật và mô tả API: Định nghĩa mô tả tham số chi tiết (`screenname`, `topic`, `timeframe`) để mô hình LLM hiểu rõ ngữ cảnh truyền dữ liệu và định dạng mong đợi của hệ thống.
* **Which failure needed manual review instead of automatic grading?**
  * Các câu hỏi làm rõ của Agent qua `clarify` (ví dụ: *"Bạn vui lòng nhập tên tài khoản..."*). Tự động chấm điểm chỉ kiểm tra xem mô hình có gọi clarify hay không, còn văn phong và tính thân thiện của câu hỏi đối với con người cần phải được đánh giá thủ công (manual review).
* **What would you improve next?**
  * Tích hợp thêm các bộ lọc từ ngữ độc hại/nhạy cảm (Guardrails) để chống tấn công Prompt Injection.
  * Hiển thị trực tiếp các biểu đồ phân tích xu hướng tin tức công nghệ trực quan trên giao diện Streamlit.
