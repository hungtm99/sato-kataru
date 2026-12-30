# -*- coding: utf-8 -*-
"""Tải video lên YouTube bằng YouTube Data API (28/12/2026) — dùng cho quy trình tự động.

    python engine\\yt_upload.py auth                      cấp quyền MỘT LẦN (mở trình duyệt)
    python engine\\yt_upload.py main s04_kenji --at 2026-12-31T18:00+07:00     video dài, hẹn giờ
    python engine\\yt_upload.py shorts s04_kenji --main-id <ID> --at 2027-01-03T18:00+07:00
    thêm --dry-run để chỉ in ra nội dung sẽ gửi, không tải lên.

- Dùng lại khoá secrets\\client_secret.json của yt_stats.py, nhưng lưu mã quyền RIÊNG ở secrets\\yt_upload_token.json
  (quyền quản lý kênh: tải video, đặt ảnh bìa, thêm vào danh sách phát). Không gửi hai tệp này cho ai.
- Video được tải lên ở chế độ Riêng tư + giờ công khai (publishAt): trước giờ đó vẫn kịp xem lại và gỡ trong Studio.
- API KHÔNG làm được: thử nghiệm A/B ảnh bìa, "Video có liên quan" của Shorts, ghim bình luận. Ba việc này làm trong Studio nếu muốn.
"""
import json, os, re, sys, time, glob, urllib.request, urllib.error, urllib.parse
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yt_stats as Y  # dùng lại luồng OAuth

Y.SCOPES = ["https://www.googleapis.com/auth/youtube"]
Y.TOKEN = os.path.join(Y.SECRETS, "yt_upload_token.json")
ROOT = Y.ROOT
EPS = os.path.join(ROOT, "series", "episodes")
API = "https://www.googleapis.com/youtube/v3"
UP = "https://www.googleapis.com/upload/youtube/v3"
CATEGORY = {"映画とアニメ": "1", "エンターテインメント": "24", "教育": "27"}
CHUNK = 8 * 1024 * 1024


# ------------------------------------------------------------------ tiện ích
def ep_dir(ep):
    d = os.path.join(EPS, ep)
    if os.path.isdir(d):
        return d
    c = [p for p in glob.glob(os.path.join(EPS, ep + "*")) if os.path.isdir(p)]
    if len(c) != 1:
        sys.exit(f"Không tìm thấy tập {ep}")
    return c[0]


def to_utc(s):
    """'2026-12-31T18:00+07:00' -> '2026-12-31T11:00:00Z'"""
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        sys.exit("Giờ phải có múi giờ, ví dụ 2026-12-31T18:00+07:00")
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _req(method, url, body=None, headers=None, raw=None):
    h = {"Authorization": "Bearer " + Y._access_token()}
    if body is not None:
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        h["Content-Type"] = "application/json; charset=UTF-8"
    h.update(headers or {})
    req = urllib.request.Request(url, data=raw, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
            return r.status, dict(r.headers), (json.loads(data) if data[:1] in (b"{", b"[") else data)
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        if e.code == 308:
            return 308, dict(e.headers), b""
        raise SystemExit(f"YouTube API lỗi {e.code}: {msg[:800]}")


def parse_youtube_txt(path):
    """Đọc output/youtube.txt (pack.py viết) -> title, description, tags, playlist."""
    t = open(path, encoding="utf-8").read()
    heads = r"タイトル|説明|タグ|再生リスト|設定"
    sec = dict(re.findall(rf"^【({heads})】\n(.*?)(?=^【(?:{heads})】|\Z)", t, re.S | re.M))
    tags = [x.strip() for x in sec.get("タグ", "").replace("\n", ",").split(",") if x.strip()]
    return {"title": sec.get("タイトル", "").strip(), "description": sec.get("説明", "").strip(),
            "tags": tags, "playlist": sec.get("再生リスト", "").strip()}


def _trim_tags(tags, limit=480):
    out, n = [], 0
    for t in tags:
        cost = len(t) + (2 if " " in t else 0) + 1
        if n + cost > limit:
            break
        out.append(t); n += cost
    return out


# ------------------------------------------------------------------ các lệnh API
def upload_video(path, title, description, tags, publish_at=None, category="1", privacy="private", dry=False):
    body = {"snippet": {"title": title[:100], "description": description[:5000], "tags": _trim_tags(tags),
                        "categoryId": category, "defaultLanguage": "ja", "defaultAudioLanguage": "ja"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": False, "embeddable": True}}
    if publish_at:
        body["status"]["privacyStatus"] = "private"
        body["status"]["publishAt"] = to_utc(publish_at)
    size = os.path.getsize(path)
    print(f"  tải lên: {os.path.basename(path)} ({size/1e6:.1f} MB) | {title[:40]} | công khai lúc {publish_at or privacy}")
    if dry:
        print(json.dumps(body, ensure_ascii=False, indent=1)[:1500]); return "DRYRUN"
    st, hd, _ = _req("POST", f"{UP}/videos?uploadType=resumable&part=snippet,status", body,
                     {"X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    loc = hd.get("Location") or hd.get("location")
    if not loc:
        sys.exit("Không nhận được địa chỉ tải lên (Location).")
    sent = 0
    with open(path, "rb") as f:
        while sent < size:
            chunk = f.read(CHUNK)
            end = sent + len(chunk) - 1
            for attempt in range(5):
                try:
                    st, hd, res = _req("PUT", loc, raw=chunk, headers={
                        "Content-Length": str(len(chunk)), "Content-Range": f"bytes {sent}-{end}/{size}"})
                    break
                except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                    print(f"    mạng lỗi ({e}), thử lại {attempt+1}/5"); time.sleep(5 * (attempt + 1))
            else:
                sys.exit("Tải lên thất bại sau 5 lần thử.")
            sent = end + 1
            print(f"    {sent*100//size}%", end="\r")
    if st not in (200, 201) or not isinstance(res, dict):
        sys.exit(f"Tải lên chưa xong (mã {st}).")
    print(f"  xong: https://youtu.be/{res['id']}")
    return res["id"]


def set_thumbnail(video_id, png, dry=False):
    if not os.path.exists(png) or dry:
        return
    if os.path.getsize(png) > 2 * 1024 * 1024:
        print("  bỏ qua ảnh bìa: lớn hơn 2 MB"); return
    _req("POST", f"{UP}/thumbnails/set?videoId={video_id}&uploadType=media",
         raw=open(png, "rb").read(), headers={"Content-Type": "image/png"})
    print("  đã đặt ảnh bìa")


_PL = None


def playlist_id(name):
    global _PL
    if _PL is None:
        _PL, tok = {}, ""
        while True:
            _, _, r = _req("GET", f"{API}/playlists?part=snippet&mine=true&maxResults=50" + (f"&pageToken={tok}" if tok else ""))
            for it in r.get("items", []):
                _PL[it["snippet"]["title"]] = it["id"]
            tok = r.get("nextPageToken")
            if not tok:
                break
    return _PL.get(name)


def add_to_playlist(video_id, name, dry=False):
    if not name or dry:
        return
    pid = playlist_id(name)
    if not pid:
        print(f"  không thấy danh sách phát 「{name}」, bỏ qua"); return
    _req("POST", f"{API}/playlistItems?part=snippet",
         {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": video_id}}})
    print(f"  đã thêm vào 「{name}」")


# ------------------------------------------------------------------ hai việc chính
def _guard():
    """Từ 28/12/2026 chỉ GitHub được đăng tự động. Laptop có tệp UPLOAD_ON_GITHUB_ONLY thì không đăng (tránh đăng trùng)."""
    if not os.environ.get("GITHUB_ACTIONS") and os.path.exists(os.path.join(ROOT, "UPLOAD_ON_GITHUB_ONLY")):
        raise SystemExit("Laptop không đăng: việc đăng chạy trên GitHub (xoá tệp UPLOAD_ON_GITHUB_ONLY nếu muốn đăng từ laptop).")


IGNORE = set()       # mã các bản cũ sắp bị thay


def find_existing(title):
    """ID của video trùng tiêu đề trong 60 video mới nhất của kênh (kể cả Riêng tư) -> không đăng trùng khi chạy lại."""
    _, _, c = _req("GET", f"{API}/channels?part=contentDetails&mine=true")
    pl = c["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    _, _, r = _req("GET", f"{API}/playlistItems?part=snippet&maxResults=50&playlistId={pl}")
    for it in r.get("items", []):
        if it["snippet"]["resourceId"]["videoId"] in IGNORE:
            continue
        if it["snippet"]["title"].strip() == title.strip()[:100]:
            return it["snippet"]["resourceId"]["videoId"]
    return None


def _extra(what, fn, *a):
    """Ảnh bìa / danh sách phát lỗi thì chỉ cảnh báo: video đã lên rồi, không được làm hỏng cả lần đăng."""
    try:
        fn(*a)
    except SystemExit as e:
        print(f"  [CẢNH BÁO] {what}: {str(e)[:200]}")


def _put(path, title, desc, tags, at, cat, dry):
    old = None if dry else find_existing(title)
    if old:
        print(f"  đã có trên kênh, không tải lại: https://youtu.be/{old}")
        return old
    return upload_video(path, title, desc, tags, at, cat, dry=dry)


def do_main(ep, at, dry=False, on_id=lambda v: None):
    _guard()
    d = ep_dir(ep)
    m = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    vids = sorted(glob.glob(os.path.join(d, "output", "*_1080p.mp4")))
    if not vids:
        sys.exit("Chưa có video *_1080p.mp4 trong output (chưa render?)")
    yt = parse_youtube_txt(os.path.join(d, "output", "youtube.txt"))
    vid = _put(vids[-1], yt["title"] or m["title"], yt["description"], yt["tags"] or m.get("tags", []),
               at, CATEGORY.get(m.get("category", ""), "1"), dry)
    on_id(vid)                       # ghi mã video NGAY, trước ảnh bìa
    _extra("ảnh bìa", set_thumbnail, vid, os.path.join(d, "output", "thumbnail.png"), dry)
    _extra("danh sách phát", add_to_playlist, vid, yt["playlist"] or m.get("playlist"), dry)
    return vid


def do_shorts(ep, main_id, ats, dry=False, done=None, on_id=lambda i, v: None):
    """ats: giờ công khai cho từng Short theo thứ tự s1, s2, s3… (None = bỏ qua). done: các ID đã đăng ở lần trước."""
    _guard()
    d = ep_dir(ep)
    m = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    files = sorted(glob.glob(os.path.join(d, "output", "shorts", "*_s[0-9].mp4")))
    url = f"https://youtu.be/{main_id}"
    ids = list(done or [])
    for i, s in enumerate(m.get("shorts", [])):
        if i < len(ids):
            continue
        if i >= len(files) or i >= len(ats):
            break
        desc = s.get("desc", "").replace("{MAIN_URL}", url)
        if url not in desc:
            desc = f"▶本編はチャンネルで公開中 @kaisha_no_sato\n{url}\n\n{desc}"      # trong Short chỉ @tên kênh là bấm được, URL thì không
        desc += "\n\n" + m.get("shorts_tags", "")
        tags = [t.lstrip("#") for t in m.get("shorts_tags", "").split()] + ["Shorts"]
        vid = _put(files[i], s["title"], desc, tags, ats[i], CATEGORY.get(m.get("category", ""), "1"), dry)
        ids.append(vid); on_id(i, vid)
        _extra("danh sách phát", add_to_playlist, vid, m.get("shorts_playlist", "本編の名場面（Short切り抜き）"), dry)
    return ids


def do_yurai(ep, at, dry=False, on_id=lambda v: None, promo=None):
    """Short độc lập (由来…): output/zNN_x.mp4. promo = (tiêu đề, id) tập dài mới nhất, chèn link vào mô tả."""
    _guard()
    d = ep_dir(ep)
    m = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    f = sorted(glob.glob(os.path.join(d, "output", "*_x.mp4")))
    if not f:
        sys.exit("Chưa có clip dọc *_x.mp4 trong output")
    yt = parse_youtube_txt(os.path.join(d, "output", "youtube.txt"))
    desc = yt["description"] or m["description"]
    if promo:
        desc = desc.rstrip() + f"\n\n▶長編アニメ「{promo[0]}」はチャンネルで公開中 @kaisha_no_sato\nhttps://youtu.be/{promo[1]}"
    vid = _put(f[-1], m["title"], desc, m.get("tags_yt", []), at, CATEGORY.get(m.get("category", ""), "1"), dry)
    on_id(vid)
    _extra("danh sách phát", add_to_playlist, vid, m.get("playlist"), dry)
    return vid


def main():
    a = sys.argv[1:]
    dry = "--dry-run" in a
    a = [x for x in a if x != "--dry-run"]
    if not a or a[0] == "auth":
        Y.auth(); return
    def opt(k, default=None):
        return a[a.index(k) + 1] if k in a else default
    if a[0] == "main":
        print(do_main(a[1], opt("--at"), dry))
    elif a[0] == "shorts":
        print(do_shorts(a[1], opt("--main-id"), opt("--at", "").split(","), dry))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
