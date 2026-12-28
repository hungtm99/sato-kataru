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

## Công thức leo cấp bậc (người dùng yêu cầu 28/12/2026, dạng chính của tập dài)
Bằng chứng: kênh Việt Cỏ Khong Ngu (cơ động 506K, CSGT 263K, phi công 146K). Ở Nhật đã có kênh rất nhỏ thắng lớn cùng dạng: 自衛官16段 449K, 相撲番付 325K, 二等兵から元帥 271K, 警察官の階級 226K (kênh 994–3.640 người đăng ký). Chỉ học CẤU TRÚC; không chép câu, tình tiết, hình, tên series của họ.
- **Chọn nghề**: đồng phục/quyền lực, ai cũng từng gặp hoặc từng nghi ngờ, có tiền (lương, nợ, phụ cấp) để nói. Nghề chung chung (điều dưỡng, luật sư…) yếu.
- **Tiêu đề**: 「[bậc thấp]から[bậc cao]まで、N段のぼってみた…[con số/nghi ngờ/câu hỏi]【アニメ】」. Đổi vế sau mỗi tập; không hai tập liền dùng cùng kiểu vế sau.
- **Bìa**: `"style":"level"` trong `engine/pack.py`: `top` = tên nghề vàng thật to, `bottom` = 1 câu ≤ 9 chữ có từ đỏ, nhân vật áp sát ống kính, `prop` (ticket/meter; vẽ thêm khi cần), `badge` 全N段. Bìa B, C nói một tình huống khác. Dòng dưới của bìa A nên kết bằng **？** (người dùng chốt 28/12): con số/chi tiết thật nhưng nghe khó tin (「月給、36万円？」「手当、1日560円？」) hoặc tình huống bỏ lửng (「腹痛、どうする？」). Số phải đúng và video phải giải đáp. **Bìa không được trả lời câu hỏi của tiêu đề** (lỗi s03: tiêu đề hỏi lương bao nhiêu, bìa ghi luôn 36万円). Bìa đưa con số sốc, tiêu đề mở câu hỏi khác; 10 giây đầu phải nhắc đúng con số trên bìa, 30 giây đầu phải mở câu hỏi của tiêu đề.
- **Kịch bản 95–105 câu, 7–10 bậc**:
  1. 10 giây đầu: MỘT lỗi/sự cố cụ thể của "bạn" (không giới thiệu nghề). Rồi mới tới thẻ tiêu đề.
  2. Mỗi bậc: tuổi + chức danh + tiền (bảng `!show doc`, có nguồn) + một sự cố nhỏ phải chọn + cái giá mang sang bậc sau.
  3. Một người đối chiếu (bạn cùng khóa/bạn cũ) hỏi ĐÚNG MỘT câu lặp lại ở 3 chỗ; câu trả lời cuối cùng làm người xem hả dạ.
  4. Một vật nhỏ đi suốt tập (trang sổ, chiếc đồng hồ…).
  5. Người kể chen 1–2 câu thật lòng, hài khô (「正直に言うと、僕なら帰っている」).
  6. Khoảng 55–65% tập: cảnh căng nhất, có chương riêng.
  7. Kết: trả món nợ của lỗi mở đầu, tính tổng được/mất bằng bảng, hỏi một câu khó chọn để bình luận.
- Mỗi tập phải khác nhau ở: loại lỗi mở đầu, vật xuyên suốt, vai người đối chiếu, kiểu kết. Đây cũng là điều giữ kênh khỏi quy định "nội dung lặp khuôn".
- Lương: ghi rõ của tỉnh/năm nào, trung bình hay khởi điểm. Điều chỉ là lời đồn: 「と言われる」.
- Mẫu: `s04_kenji` (một vụ án xuyên suốt), `s05_shirobai` (nợ một lần bỏ qua), `s06_shinkansen` (nợ một phút).
- Người dùng dặn 28/12/2026: không ngại dựng lại, biết chưa tốt thì phải sửa. Trước khi đưa duyệt phải tự hỏi: bỏ hết số liệu đi thì còn câu chuyện nào khiến người ta xem tới cuối không? Không có thì viết lại.

## Giọng kể và cách dẫn (28/12/2026, học từ kênh mẫu)
- Kênh mẫu dùng MỘT người kể: câu nối câu liền mạch (~205 chữ/phút), tự đổi giọng khi nhại lời nhân vật, xưng "bạn" với người xem.
- Máy đã tự làm (`narration` trong `engine/voices.json`): xuống dòng phụ đề không còn thành chỗ lấy hơi; dấu phẩy sau cụm ngắn đọc liền; câu 「…」 đứng riêng được diễn giọng khác; sau câu thoại nghỉ lâu hơn; nhạc nền có hoà âm. Câu 「…」 của ai thì ghi `>Tên` người đó ĐẦU TIÊN trong dòng N.
- Khi viết: câu nên nối nhau (だから/ところが/そして), đừng toàn cụm danh từ cụt; tối đa 2 dấu 、 mỗi câu; chỗ cần lặng thì dùng `!pause`, không dùng dấu phẩy.
- Mỗi tập phải có: 1 câu nói rõ số liệu thật/nhân vật hư cấu (trong 30 giây đầu); giải thích ngay từ khó bằng lời thường khi nó xuất hiện (切符とは…); 2–4 câu ý kiến riêng của người kể (僕なら…); 1 lần xin 高評価 ở khoảng 40–50%, gắn với câu hỏi đang bỏ ngỏ; 1 câu nhắc "đã mất bao nhiêu năm rồi" ở giữa.
- Người dùng đã chọn cách B (một người kể, tự đổi giọng) ngày 28/12/2026. Chỗ nghỉ tự tính theo dấu câu: sau でも/そして rất ngắn, phẩy ~0,2–0,27 s, chấm ~0,5 s, … ~0,75 s, hết cảnh dài hơn; không câu nào nghỉ y hệt câu nào.
- Đọc liền mạch làm tập ngắn đi ~15%: viết 95–105 câu để giữ ≥ 8:20.

## Short cắt từ tập dài: dừng trước lời giải
- `to` là câu ngay TRƯỚC câu trả lời; đoạn cắt 25–45 giây. `cliff` = câu hỏi bỏ lửng, 2 dòng, mỗi dòng ≤ 10 chữ, hiện 3 giây cuối trên thẻ 「答えは本編で」. Câu trả lời phải có thật trong tập dài.
- Sau khi tải lên: gắn "Video có liên quan" bằng tay trong Studio (mục Việc tay trên web).

## Mỗi lần tác vụ viết kịch bản chạy
1. `git pull`. Đọc: tệp này, `series/bible.md`, `series/chuan_san_xuat.md`, `series/stats/latest.md` + `videos.md`, `series/topics.json`, `series/auto_queue.json`.
2. Đếm hàng chờ tính từ hôm nay (mọi status trừ skipped/failed): đủ **3 tập dài** và **7 Short 由来** phía trước thì không viết thêm, chỉ làm bước 6.
3. Thiếu thì viết: tối đa 1 tập dài + 4 Short mỗi lần chạy (chất lượng trước số lượng).
   - Tìm nguồn trên web TRƯỚC (cơ quan nhà nước, hiệp hội nghề, báo lớn). Mỗi con số có URL trong 【参考】. Không chắc thì viết 「と言われています」 hoặc bỏ. Không bịa số.
   - Mẫu tập dài: `series/episodes/s05_shirobai` và `s06_shinkansen`. Mẫu Short: `z39`–`z45`.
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
