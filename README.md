# 佐藤くんが語る — tự render và tự đăng

Repo này chứa engine hoạt hình và kịch bản đã duyệt. GitHub Actions (`.github/workflows/auto_render.yml`) tự chạy khi
`series/auto_queue.json` có tập `"status": "approved"`: dựng VOICEVOX → lint → giọng → render → thumbnail → Short
→ tải lên YouTube (Riêng tư + giờ công khai). Trạng thái: `build/auto/status.md`. Video tải về được ở tab Actions (7 ngày).

Secrets cần có: `YT_CLIENT_SECRET`, `YT_UPLOAD_TOKEN`. Không bao giờ đưa thư mục `secrets/` vào repo.
Bản làm việc chính vẫn ở laptop: D:\Project\video2d\sakuragawa.
