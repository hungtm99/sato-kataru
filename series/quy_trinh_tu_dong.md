# Luồng tự động của kênh 佐藤くんが語る (chốt 28/12/2026)

## Nhịp đăng (giờ Việt Nam; Nhật = +2)
- Tập dài: 2 ngày/tập, 18:00, tính từ 28/12/2026 (30/12, 1/1, 3/1, 5/1…).
- Short 由来 "Nguồn gốc của…": mỗi ngày 18:00.
- Short cắt từ tập dài: 20:00, tối đa 1 cái/ngày; từ s05 mỗi tập dài cắt đúng 2 Short.
- Video dài ≥ 8:30 (khoảng 78–100 câu) để có thể đặt quảng cáo giữa video khi bật kiếm tiền.

## Ai làm gì
1. Claude (tác vụ định kỳ, máy ảo) đọc số liệu, viết kịch bản, tự kiểm, đẩy lên repo với status `pending`.
2. Người dùng bấm **Duyệt** trên https://hungtm99.github.io/sato-kataru/ (mở sẵn một issue, bấm Submit). **Claude KHÔNG BAO GIỜ tự duyệt thay**: không tự mở issue `duyet:`, không tự đổi `pending` → `approved`, trừ khi người dùng vừa nói duyệt trong chat.
3. GitHub Actions render, tự chỉnh âm lượng, QA, tải lên hẹn giờ. QA trượt → `hold` (Riêng tư, chờ duyệt). Có lỗi → lần chạy báo đỏ, GitHub gửi email.
4. `stats` chạy 6:07 mỗi sáng → `series/stats/` (videos.md, latest.md: giữ chân; audience.md; niche/ ngày Chủ nhật).

## Góc kể tập dài (người dùng chốt 28/12/2026)
- Khảo sát ngách: tiêu đề kiểu "làm sao để thành…" (〇〇になるには) không có video nổi trội; "1 ngày thật / hậu trường / sau đó ra sao" thì có. Xem `series/stats/niche/`.
- Các bước vào nghề kể bằng hồi tưởng xen giữa, tối đa 1/3 tập. Phần chính là cuộc sống sau khi vào nghề: chi tiết lạ có thật, cái giá phải trả, một ngày cụ thể có biến cố.
- Tiêu đề: câu thoại hoặc chi tiết lạ nhất + tên nghề trong 40 ký tự đầu + 24時間/リアル/裏側/その後 (đổi luân phiên, không dùng một khung cho mọi tập). 30 giây đầu phải cho thấy đúng chi tiết đó.
- Mẫu: `s06_shinkansen`. Không lặp cấu trúc "24 giờ" hai tập liền nhau.

## Short cắt từ tập dài: dừng trước lời giải
- `to` là câu ngay TRƯỚC câu trả lời; đoạn cắt 25–45 giây. `cliff` = câu hỏi bỏ lửng, 2 dòng, mỗi dòng ≤ 10 chữ, hiện 3 giây cuối trên thẻ 「答えは本編で」. Câu trả lời phải có thật trong tập dài.
- Sau khi tải lên: gắn "Video có liên quan" bằng tay trong Studio (mục Việc tay trên web).

## Mỗi lần tác vụ viết kịch bản chạy
1. `git pull`. Đọc: tệp này, `series/bible.md`, `series/chuan_san_xuat.md`, `series/stats/latest.md` + `videos.md`, `series/topics.json`, `series/auto_queue.json`.
2. Đếm hàng chờ tính từ hôm nay (mọi status trừ skipped/failed): đủ **3 tập dài** và **7 Short 由来** phía trước thì không viết thêm, chỉ làm bước 6.
3. Thiếu thì viết: tối đa 1 tập dài + 4 Short mỗi lần chạy (chất lượng trước số lượng).
   - Tìm nguồn trên web TRƯỚC (cơ quan nhà nước, hiệp hội nghề, báo lớn). Mỗi con số có URL trong 【参考】. Không chắc thì viết 「と言われています」 hoặc bỏ. Không bịa số.
   - Mẫu tập dài: `series/episodes/s05_shirobai` và `s03_uchu`. Mẫu Short: `z39`–`z45`.
   - Nền mới vẽ trong `engine/backgrounds_zukan.py` (hàm `zk_…`, `@_reg`), trang phục trong `engine/chars_zukan.py`; chữ biển hiệu thêm vào `ZK_SIGN_TEXT` trong `director.py`.
   - Viết bản tiếng Việt đầy đủ `series/vi/<mã>.md` + mục trong `series/episodes_vi.json` (title_jp, title_vi, script_vi, shorts_vi).
4. Tự kiểm: `python engine/lint.py <mã>` ĐẠT; `python engine/contact_sheet.py <mã>` rồi NHÌN ảnh; `python engine/pack.py <mã>` để xem 3 ảnh bìa (tạo output/youtube.txt tạm); ghi `series/check.json` và đẩy lên → GitHub trả cách đọc thật ở `series/check/<mã>.md` → đọc hết, sai thì thêm vào `reading` của `engine/voices.json`.
5. Thêm vào `auto_queue.json` với `"status": "pending"`, đúng `publish_at` theo nhịp trên. Đẩy lên. Kiểm lại hàng chờ sau khi đẩy.
6. Đọc số liệu: ghi vào `series/stats/nhat_ky.md` 3–6 dòng (số nào thay đổi, ĐÚNG MỘT việc sẽ thử ở tập sau). Tập dài dưới 100 lượt xem thì ghi "chưa đủ mẫu".
7. Báo người dùng bằng tiếng Việt, ngắn: có bao nhiêu bài chờ duyệt, tên tiếng Việt, hạn duyệt, link web. Có `failed`/`hold` thì nói trước tiên và cách xử lý.

## Bài học từ số liệu 28/12/2026 (25.020 lượt xem, 5 đăng ký)
- 99% người xem ở Nhật, 25–54 tuổi, chủ yếu nam. Short trung vị ~1.100 lượt; tập dài 21–239 lượt.
- Tập 図鑑 (社長) giữ người tốt nhất: 81% ở giây 30, xem trung bình 46% (mẫu 21 lượt). Tập công sở 26–36%.
- Short 由来 giữ người tốt nhất (>90%): 仕事納め, クリスマスツリー, 忘年会: 41–47 giây, mở bằng niềm tin sai + cãi nhau, thứ đang diễn ra đúng tuần đó. Kém nhất: 鏡餅 (56 giây). → Giữ Short 40–48 giây.
- Trong 28 ngày Short chỉ đưa 2 lượt sang tập dài. Link trong mô tả/bình luận Short KHÔNG bấm được. Chỉ @tên kênh và "Video có liên quan" bấm được. Thẻ cuối Short đã đổi thành 「@kaisha_no_sato をタップ」.
- Tập dài nên đăng ngay trước sự kiện thật trong đời (駅伝, 出初式, cao điểm về quê…).

## Quy định phải giữ
- YouTube không cho kiếm tiền với nội dung sản xuất hàng loạt, lặp khuôn. Mỗi tập phải có nhân vật, cú lật, cảnh và nguồn riêng; không chép khung câu của tập trước; Short đổi người mở đầu và người chốt gag.
- Không người thật, công ty, thương hiệu, tên giải/tên trường trong lời thoại, tiêu đề, bìa. Có thể dựa vào con đường sự nghiệp thật nhưng không nêu tên.
- Không chữ Việt trong video. Không báo trước tập sau. Không hứa ở tiêu đề điều video không trả lời.
- Không đọc, chép, nhắc nội dung thư mục/secret khoá YouTube. Không sửa workflow để nới quyền.
