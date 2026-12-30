# -*- coding: utf-8 -*-
"""Đổi giờ đăng / công khai ngay các video đã tải lên, chạy trên GitHub Actions (28/12/2026).

Đọc series/yt_ops.json: {"ops": [{"video_id": "...", "action": "publish_now" | "schedule", "at": "2026-12-29T18:00+07:00",
"done": false}]}. Việc nào xong thì ghi "done": true và "result". Dùng khoá của yt_upload (quyền quản lý kênh).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yt_upload as U

OPS = os.path.join(U.ROOT, "series", "yt_ops.json")


def set_status(video_id, privacy, publish_at=None):
    st = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False, "embeddable": True}
    if publish_at:
        st["privacyStatus"] = "private"
        st["publishAt"] = U.to_utc(publish_at)
    _, _, r = U._req("PUT", f"{U.API}/videos?part=status", {"id": video_id, "status": st})
    s = r.get("status", {})
    return f"{s.get('privacyStatus')} {s.get('publishAt', '')}".strip()


def unschedule(video_id):
    """Huỷ giờ đăng, giữ Riêng tư. Video đã công khai thì để nguyên."""
    _, _, r = U._req("GET", f"{U.API}/videos?part=status&id={video_id}")
    if not r.get("items"):
        return "không còn trên YouTube"
    if r["items"][0]["status"]["privacyStatus"] != "private":
        return "đang công khai, để nguyên"
    return "đã huỷ giờ đăng: " + set_status(video_id, "private")


def set_banner(png):
    """Đổi ảnh bìa kênh (2560x1440, <6 MB). Giữ nguyên mọi thiết lập nhận diện khác."""
    _, _, r = U._req("POST", f"{U.UP}/channelBanners/insert?uploadType=media", raw=open(os.path.join(U.ROOT, png), "rb").read(),
                     headers={"Content-Type": "image/png"})
    _, _, c = U._req("GET", f"{U.API}/channels?part=brandingSettings&mine=true")
    ch = c["items"][0]
    b = ch["brandingSettings"]
    b.setdefault("image", {})["bannerExternalUrl"] = r["url"]
    U._req("PUT", f"{U.API}/channels?part=brandingSettings", {"id": ch["id"], "brandingSettings": b})
    return "đã đổi ảnh bìa kênh"


def update_video(video_id, title=None, thumb=None, desc_replace=None):
    """Đổi tiêu đề và/hoặc ảnh bìa video đã tải lên; giữ nguyên mô tả, thẻ, lịch đăng."""
    out = []
    if title:
        _, _, r = U._req("GET", f"{U.API}/videos?part=snippet&id={video_id}")
        sn = r["items"][0]["snippet"]
        keep = {k: sn[k] for k in ("description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage") if k in sn}
        U._req("PUT", f"{U.API}/videos?part=snippet", {"id": video_id, "snippet": dict(keep, title=title)})
        out.append("đã đổi tiêu đề")
    if desc_replace:
        _, _, r = U._req("GET", f"{U.API}/videos?part=snippet&id={video_id}")
        sn = r["items"][0]["snippet"]
        keep = {k: sn[k] for k in ("title", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage") if k in sn}
        d = sn.get("description", "")
        U._req("PUT", f"{U.API}/videos?part=snippet", {"id": video_id, "snippet": dict(keep, description=d.replace(*desc_replace))})
        out.append(f"đã thay {d.count(desc_replace[0])} chỗ trong mô tả")
    if thumb:
        U._req("POST", f"{U.UP}/thumbnails/set?videoId={video_id}&uploadType=media",
               raw=open(os.path.join(U.ROOT, thumb), "rb").read(), headers={"Content-Type": "image/jpeg"})
        out.append("đã đổi ảnh bìa")
    return ", ".join(out)


def delete_video(video_id):
    """Xoá hẳn 1 video. Chỉ khi: đang Riêng tư VÀ không phải video đang dùng trong hàng chờ. Người dùng phải xác nhận trong chat trước."""
    jobs = json.load(open(os.path.join(U.ROOT, "series", "auto_queue.json"), encoding="utf-8"))["jobs"]
    if any(video_id == j.get("main_id") or video_id in j.get("short_ids", []) for j in jobs):
        return "KHÔNG xoá: video đang dùng trong hàng chờ"
    _, _, r = U._req("GET", f"{U.API}/videos?part=snippet,status&id={video_id}")
    if not r.get("items"):
        return "không còn trên YouTube"
    it = r["items"][0]
    if it["status"]["privacyStatus"] != "private" or it["status"].get("publishAt"):
        return "KHÔNG xoá: video không ở trạng thái Riêng tư/đang hẹn giờ"
    U._req("DELETE", f"{U.API}/videos?id={video_id}")
    return "đã xoá: " + it["snippet"]["title"][:60]


def main():
    if not os.path.exists(OPS):
        return
    d = json.load(open(OPS, encoding="utf-8"))
    changed, bad = False, 0
    for op in d.get("ops", []):
        if op.get("done"):
            continue
        try:
            if op["action"] == "publish_now":
                op["result"] = set_status(op["video_id"], "public")
            elif op["action"] == "schedule":
                op["result"] = set_status(op["video_id"], "private", op["at"])
            elif op["action"] == "delete":
                op["result"] = delete_video(op["video_id"])
            elif op["action"] == "unschedule":          # huỷ giờ đăng, giữ Riêng tư (không xoá)
                op["result"] = set_status(op["video_id"], "private")
            elif op["action"] == "playlist":
                U.add_to_playlist(op["video_id"], op["name"]); op["result"] = "đã thêm vào danh sách phát"
            elif op["action"] == "update":
                op["result"] = update_video(op["video_id"], op.get("title"), op.get("thumb"), op.get("desc_replace"))
            elif op["action"] == "banner":
                op["result"] = set_banner(op["file"])
            else:
                op["result"] = "không rõ action"
            op["done"] = True
        except SystemExit as e:
            op["result"] = f"lỗi: {str(e)[:200]}"; bad += 1
        print(op.get("video_id", ""), op["action"], "->", op["result"], flush=True)
        changed = True
    if changed:
        json.dump(d, open(OPS, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
