# Chuẩn sản xuất (bản ngắn cho đoàn) — 13/12/2026

Đây là tài liệu DUY NHẤT mỗi người trong đoàn phải đọc trước khi làm (thay cho việc đọc cẩm nang dài và báo cáo các tập trước). Chỉ mở thêm tệp được giao đích danh.

## A. Quy trình tập dài 〇〇になるまで図鑑 (3 người + máy)
1. **Chủ kênh duyệt chủ đề + dàn ý** (tiêu đề dự kiến, các level, ý thumbnail) trước khi viết. Chưa duyệt thì không viết.
2. **Biên kịch** (một người làm cả): nghiên cứu số liệu thật có nguồn → `script.sk` → `meta.json` đủ (tiêu đề, 3 thumbnail, mô tả + 【参考】, tags ≤15, queries 3, `shorts`, `shorts_tags`, `pinned_comment`) → kiểm cách đọc bằng pyopenjtalk → `lint.py` 0 LỖI → ghi mục "Biên kịch" trong `review.md` (≤1 trang). KHÔNG làm bản tiếng Việt.
3. **Máy:** `python engine/lint.py <tập>`, `python engine/contact_sheet.py <tập>` (1 ảnh tổng), `python engine/pack.py <tập>` (thumbnail + ảnh cỡ nhỏ).
4. **Hình ảnh** (chỉ gọi khi cần nền/trang phục mới): vẽ vào `backgrounds_zukan.py`/`chars_zukan.py`, chỉnh góc máy/hành động; xem `contact.png`, chỉ phóng `--page N` ở trang có lỗi. Ghi mục "Hình ảnh" trong `review.md`.
5. **Đạo diễn** (độc lập): đọc `script.sk`, `meta.json`, `review.md`, `contact.png`; sửa nhỏ trực tiếp; kết luận **ĐẠT/CHƯA ĐẠT** + danh sách câu chủ kênh cần nghe khi `review_audio`.
6. **Chủ kênh:** `review_audio.bat <tập>` nghe câu bị gắn cờ → `make_episode.bat <tập>` → xem → đăng.
7. **Sau 7 ngày:** `yt_stats.bat` → `retention.bat <tập>` → chốt MỘT việc sửa cho tập sau, ghi vào sổ học hỏi.

## B. Quy trình Short 由来 (2 người)
Chủ kênh duyệt 7 chủ đề → **1 biên kịch** viết cả 7 (nghiên cứu có URL, 5 tiêu đề chọn 1, hook 3 dòng) → **1 người kiểm chứng độc lập** (đúng sự thật + tiêu đề/ảnh bìa + gag) → `make_yurai.bat`.

## C. Định dạng tập 図鑑
- Toàn lời dẫn 佐藤 ngôi 「あなた」 (`!narration light` dưới @scene đầu); 佐藤 đóng vai 「あなた」; nhân vật khác chỉ diễn. Không cầm sổ: dùng `!act`/`!style`.
- Mở: cảnh level cuối + câu đối lập/câu hỏi treo; câu thoại trong tiêu đề nghe được trong ~20 giây đầu; 15 giây đầu: xác nhận lời hứa tiêu đề/thumbnail, mở câu hỏi, cho thấy phần thưởng. Viết 5 câu mở, giữ 2.
- Mỗi level: khó khăn → lựa chọn → kết quả + 1 số liệu thật + câu hỏi treo sang level sau. Một mạch nhân vật riêng của tập, khép ở cuối. Kết: trả lời câu hỏi mở đầu, hỏi "level mấy / level nào khó nhất", hẹn tập sau cụ thể. KHÔNG kêu gọi kiểu "đợt tuyển tới bạn có nộp không".
- 10–15 phút (~85–100 câu). Phụ đề ≤22 ký tự/dòng, ≤3 dòng.
- Giọng: `>N <cảm xúc>` cho ≥30% câu (câu then chốt deadpan, căng thẳng worry, vui happy, buồn sad hiếm); `!pause 0.6` trước cao trào.
- Hình: mỗi level ≥4 loại khung, không lặp một khung ≥3 câu liền, ≥1 tương tác đồ vật/người; trang phục đổi theo vai; chỉ nền `zk_` (danh sách trong `backgrounds_zukan.py`).

## D. Tiêu đề + thumbnail
- Tiêu đề: câu thoại gây ức chế/khoảng trống tò mò → mũi tên → 「〇〇になるまでの全Nレベル【アニメ】」, phần chính trong 40 ký tự đầu, không hứa điều video không trả lời.
- 3 thumbnail kiểu quote (chữ đè tranh, đỏ 1 từ): trước/sau 「LV.1 … →LV.N …」, câu nói gây ức chế, con số gây sốc có nguồn. Chữ thumbnail KHÔNG lặp từ khoá chính của tiêu đề (lint kiểm). Đọc được ở 168×94. Mặc định là bản ghép với tiêu đề thành trọn ý.

## E. Cấm kỵ (lint kiểm một phần)
Người thật (kể cả người nổi tiếng trong nghề), công ty/thương hiệu/sản phẩm thật (cả chữ vẽ trên nền), logo, quốc kỳ, phim có bản quyền, bạo lực, tự hại, tình dục, cầu thang/sân thượng/非常口 trong cảnh tuyệt vọng. Số liệu không có nguồn thì không dùng. Không đọc thư mục `secrets`.

## F. Cú pháp hay dùng
`@scene zk_xxx day 佐藤:640 権田:330 | chương` · `!style 佐藤 rookie` · `!act 佐藤 desk` · `N 佐藤 worry document close >N worry: câu/xuống dòng` · `N >権田 smirk arms_crossed two: …` · `!show doc tiêu đề|dòng|dòng` · `!caption 2008年9月` · `!title …` · `!react 佐藤 shock close` · `!pause 0.6`. Góc: wide/close/two/ots/push/shake/front. Hành động: stand book study desk type document box clipboard bag handshake present podium raise clap. Trang phục: base student rookie mid manager exec president flight spacesuit spacesuit_helmet.

## G. Tiết kiệm token
Mỗi tập/tuần Short mở cuộc trò chuyện mới, bắt đầu bằng "làm <tập> theo Chuẩn sản xuất". Người trong đoàn chỉ đọc tệp này + tệp được giao; báo cáo ngắn (bảng mã → sửa → lý do), không viết lại cả kịch bản; xem 1 ảnh tổng thay vì nhiều trang; lỗi nào người phải bắt mà máy bắt được thì thêm vào `lint.py`.
