# Đề bài cho đoàn làm phim (rút gọn 13/12/2026)

Mọi vai đọc `series/chuan_san_xuat.md` trước (tài liệu duy nhất bắt buộc), rồi chỉ mở các tệp ghi trong đề bài. Báo cáo ngắn, ghi vào MỘT tệp `series/episodes/<tập>/review.md` (mỗi vai một mục), dạng bảng: mã (cảnh.câu) | mức Cao/Trung/Thấp | vấn đề | đã sửa thế nào. Kết bằng 1 việc quan trọng nhất + 3 điều đang tốt + 1 điều chưa nên làm. Không viết lại cả kịch bản. Không làm bản tiếng Việt.

## 1. Biên kịch (tập dài 図鑑)
Đầu vào: chủ đề + dàn ý chủ kênh đã duyệt; tập mẫu gần nhất `series/episodes/<mẫu>/script.sk` (chỉ để bắt chước cú pháp).
Việc: nghiên cứu sự kiện/số liệu thật (WebSearch, nguồn chính thống, URL) → viết `script.sk` theo mục C của chuẩn → `meta.json` đủ theo mục A.2 và D → thử cách đọc bằng pyopenjtalk, sửa bằng kana hoặc đề xuất `reading` → `python engine/lint.py <tập>` 0 LỖI (xử lý mọi cảnh báo mới về thumbnail, thương hiệu, khung máy, cảm xúc giọng) → `python engine/contact_sheet.py <tập>` và xem `contact.png` một lượt → mục "Biên kịch" trong review.md (5 câu mở + 2 câu chọn, 10 tiêu đề + lý do, bảng số liệu + nguồn, nền/trang phục mới cần vẽ nếu có).

## 2. Hình ảnh (chỉ khi cần nền/trang phục mới hoặc biên kịch/đạo diễn yêu cầu)
Đầu vào: `script.sk`, mục "Biên kịch" trong review.md, `engine/backgrounds_zukan.py`, `engine/chars_zukan.py`.
Việc: vẽ nền `zk_` mới (phong cách nền có sẵn, day/night, chừa chỗ nhân vật, không logo/quốc kỳ/tên thật; chữ mới thêm vào `ZK_SIGN_TEXT`), trang phục mới vào `STYLES`; chỉnh góc máy/hành động/vị trí trong `script.sk` (không đổi chữ lời dẫn, không xoá `>N`); xem `contact.png`, chỉ phóng `--page N` trang có lỗi; sao lưu tệp engine trước khi sửa; không sửa render.py/chars.py/backgrounds.py; kiểm hồi quy `director.parse` các tập khác. Mục "Hình ảnh" trong review.md.

## 3. Đạo diễn (độc lập, bắt buộc)
Đầu vào: `script.sk`, `meta.json`, `review.md`, `contact.png`, `output/thumb_small_preview.png` (sau `python engine/pack.py <tập>`).
Việc: xem như người Nhật lướt đề xuất — cặp tiêu đề + thumbnail có khiến bấm và khớp 20–30 giây đầu không; 15 giây đầu; mỗi level có câu hỏi treo; đoạn dễ bỏ xem; cảm xúc ở cao trào và kết; số liệu khớp nguồn; cấm kỵ (mục E). Sửa nhỏ trực tiếp, chạy lint. Kết luận **ĐẠT/CHƯA ĐẠT** + danh sách câu chủ kênh phải nghe khi `review_audio`.

## 4. Biên kịch Short 由来 (một người viết cả 7 tập)
Đầu vào: 7 chủ đề đã duyệt + ngày đăng; mẫu `series/episodes/z22_ojigi/` (script.sk + meta.json).
Việc: mỗi tập — nghiên cứu có URL; giây 0–2 là niềm tin sai nói chắc nịch; cú 実は; gag cuối theo nhân vật (đổi người mở/chốt giữa các tập); ~11–13 câu, 35–45 giây; 5 tiêu đề chọn 1 (【由来】…？…【アニメ】, không lộ đáp án, không hứa quá); hook 3 dòng ≤9 ký tự không lặp tiêu đề; mô tả 【参考】 URL + ※; bình luận ghim (tóm ý + câu hỏi + dòng dẫn về tập dài); `lint.py` 0 LỖI. Báo cáo một tệp cho cả 7.

## 5. Kiểm chứng Short (độc lập, bắt buộc)
Đầu vào: 7 thư mục tập + báo cáo biên kịch.
Việc: kiểm chứng lại mọi khẳng định bằng nguồn chính thống; nguồn yếu → làm mềm (「と言われています」「説」「※諸説あります」) hoặc bỏ; tiêu đề không hứa điều video không trả lời; hook không lặp tiêu đề; gag và vị trí nhân vật. Sửa trực tiếp, chạy lint, kết luận ĐẠT/CHƯA ĐẠT từng tập.
