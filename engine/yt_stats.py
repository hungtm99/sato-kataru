"""Kéo số liệu kênh từ YouTube Analytics API và Reporting API về máy, ghi ra build/yt_stats/latest.md + latest.json.

    python engine\\yt_stats.py auth     # chạy MỘT lần: mở trình duyệt để bạn bấm cho phép (chỉ đọc số liệu)
    python engine\\yt_stats.py pull     # kéo số liệu mới (chạy hằng ngày, tự làm mới quyền truy cập)

Cần: secrets\\client_secret.json (tải từ Google Cloud Console, loại "Desktop app"), xem huong_dan_yt_api.md.
Chỉ dùng thư viện chuẩn của Python (không cần pip install). Quyền xin: yt-analytics.readonly + youtube.readonly
(chỉ ĐỌC, không sửa được video hay kênh). Mã truy cập lưu ở secrets\\yt_token.json, KHÔNG gửi đi đâu khác
ngoài máy chủ Google; tác vụ tự động chỉ nên đọc build\\yt_stats\\latest.md, không đọc thư mục secrets.

Lấy được: lượt xem, giờ xem, thời lượng xem trung bình, đăng ký mới, nguồn lưu lượng, đường giữ chân (kể cả tại giây 15
và 30) qua Analytics API; lượt hiển thị và CTR ảnh bìa qua Reporting API (báo cáo channel_reach_basic_a1, tạo 1 lần,
dữ liệu xuất hiện sau khoảng 1–2 ngày rồi cập nhật hằng ngày).
"""
import base64, csv, gzip, hashlib, http.server, io, json, os, secrets as _sec, sys, threading, time
import urllib.parse, urllib.request, urllib.error, webbrowser
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECRETS = os.path.join(ROOT, "secrets")
CLIENT = os.path.join(SECRETS, "client_secret.json")
TOKEN = os.path.join(SECRETS, "yt_token.json")
OUT = os.path.join(ROOT, "build", "yt_stats")
SCOPES = ["https://www.googleapis.com/auth/yt-analytics.readonly", "https://www.googleapis.com/auth/youtube.readonly"]
ANALYTICS = "https://youtubeanalytics.googleapis.com/v2/reports"
REPORTING = "https://youtubereporting.googleapis.com/v1"
DATA = "https://www.googleapis.com/youtube/v3"
REACH_TYPE = "channel_reach_basic_a1"


# ---------------- OAuth (cổng loopback + PKCE, chỉ thư viện chuẩn) ----------------
def _client():
    if not os.path.exists(CLIENT):
        sys.exit(f"Thiếu {CLIENT}. Làm theo huong_dan_yt_api.md (bước tải client_secret.json) rồi chạy lại.")
    d = json.load(open(CLIENT, encoding="utf-8"))
    return d.get("installed") or d.get("web") or sys.exit("client_secret.json không đúng dạng (cần loại Desktop app)")


def _post(url, data):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Google từ chối ({e.code}): {e.read().decode(errors='replace')[:300]}")


def auth():
    c = _client()
    verifier = base64.urlsafe_b64encode(os.urandom(48)).rstrip(b"=").decode()
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = _sec.token_urlsafe(16)
    got = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write("<h3>Xong. Bạn có thể đóng tab này và quay lại cửa sổ lệnh.</h3>".encode())
        def log_message(self, *a): pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    redirect = f"http://127.0.0.1:{srv.server_port}"
    url = c["auth_uri"] + "?" + urllib.parse.urlencode({
        "client_id": c["client_id"], "redirect_uri": redirect, "response_type": "code", "scope": " ".join(SCOPES),
        "access_type": "offline", "prompt": "consent", "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256"})
    print("Đang mở trình duyệt. Đăng nhập đúng tài khoản chủ kênh và bấm Cho phép (chỉ đọc số liệu).")
    print("Nếu trình duyệt không tự mở, dán địa chỉ này vào:\n" + url)
    threading.Thread(target=lambda: webbrowser.open(url), daemon=True).start()
    srv.timeout = 5
    deadline = time.time() + 300           # chờ tối đa 5 phút; các yêu cầu lặt vặt (favicon) không làm dừng
    while "code" not in got and "error" not in got and time.time() < deadline:
        srv.handle_request()
    srv.server_close()
    if got.get("state") != state or "code" not in got:
        sys.exit(f"Không nhận được mã cho phép ({got.get('error', 'hết thời gian')}).")
    tok = _post(c["token_uri"], {"code": got["code"], "client_id": c["client_id"], "client_secret": c.get("client_secret", ""),
                                 "redirect_uri": redirect, "grant_type": "authorization_code", "code_verifier": verifier})
    if "refresh_token" not in tok:
        sys.exit("Google không trả refresh_token. Vào myaccount.google.com/permissions gỡ quyền của ứng dụng rồi chạy lại auth.")
    os.makedirs(SECRETS, exist_ok=True)
    tok["obtained"] = int(time.time())
    json.dump(tok, open(TOKEN, "w", encoding="utf-8"))
    print(f"Đã lưu quyền truy cập vào {TOKEN}. Giờ chạy: python engine\\yt_stats.py pull")


def _access_token():
    if not os.path.exists(TOKEN):
        sys.exit("Chưa cấp quyền. Chạy: python engine\\yt_stats.py auth")
    t = json.load(open(TOKEN, encoding="utf-8"))
    if t.get("access_token") and time.time() < t.get("obtained", 0) + t.get("expires_in", 0) - 120:
        return t["access_token"]
    c = _client()
    r = _post(c["token_uri"], {"client_id": c["client_id"], "client_secret": c.get("client_secret", ""),
                               "refresh_token": t["refresh_token"], "grant_type": "refresh_token"})
    t.update(access_token=r["access_token"], expires_in=r.get("expires_in", 3600), obtained=int(time.time()))
    json.dump(t, open(TOKEN, "w", encoding="utf-8"))
    return t["access_token"]


def _get(url, params=None, raw=False):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + _access_token()})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    return body if raw else json.loads(body)


def _post_json(url, obj):
    req = urllib.request.Request(url, data=json.dumps(obj).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + _access_token(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


# ---------------- phần tính toán thuần (không gọi mạng, dễ kiểm thử) ----------------
def retention_at(curve, ratio):
    """curve: [(tỷ lệ thời gian 0..1, tỷ lệ còn xem)]. Nội suy tuyến tính tại 'ratio'."""
    pts = sorted(curve)
    if not pts:
        return None
    if ratio <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / ((x1 - x0) or 1)
    return pts[-1][1]


def parse_iso_duration(s):
    """'PT13M5S' -> 785 giây."""
    import re
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m:
        return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def aggregate_reach(csv_texts):
    """Gộp các báo cáo channel_reach_basic_a1 -> {video_id: {impressions, ctr_percent}} (CTR trung bình có trọng số)."""
    rows = []
    for txt in csv_texts:
        rows += list(csv.DictReader(io.StringIO(txt)))
    seen, agg, fractional = set(), {}, True
    for r in rows:
        key = (r.get("date"), r.get("video_id"))
        if key in seen:        # cùng ngày + video xuất hiện ở nhiều báo cáo thì chỉ tính một lần
            continue
        seen.add(key)
        try:
            imp, ctr = float(r["video_thumbnail_impressions"]), float(r["video_thumbnail_impressions_ctr"])
        except (KeyError, ValueError):
            continue
        fractional &= ctr <= 1.0
        a = agg.setdefault(r["video_id"], [0.0, 0.0])
        a[0] += imp; a[1] += imp * ctr
    scale = 100.0 if fractional else 1.0
    return {v: {"impressions": int(a[0]), "ctr_percent": round(scale * a[1] / a[0], 2) if a[0] else None} for v, a in agg.items()}


# ---------------- kéo dữ liệu ----------------
def _ana(params):
    return _get(ANALYTICS, dict(params, ids="channel==MINE"))


def _rows(resp):
    heads = [h["name"] for h in resp.get("columnHeaders", [])]
    return [dict(zip(heads, r)) for r in resp.get("rows", [])]


def pull():
    os.makedirs(OUT, exist_ok=True)
    today = date.today()
    end = (today - timedelta(days=1)).isoformat()
    start_all, start_28 = "2024-01-01", (today - timedelta(days=28)).isoformat()
    notes, vids = [], {}
    base_m = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained"
    for label, st in (("all", start_all), ("d28", start_28)):
        try:
            for r in _rows(_ana({"startDate": st, "endDate": end, "metrics": base_m, "dimensions": "video",
                                 "sort": "-views", "maxResults": 50})):
                vids.setdefault(r["video"], {"id": r["video"]})[label] = {k: v for k, v in r.items() if k != "video"}
        except Exception as e:
            notes.append(f"Analytics ({label}) lỗi: {e}")
    ids = list(vids)
    if ids:                                  # tên + độ dài video (YouTube Data API v3)
        try:
            for it in _get(DATA + "/videos", {"part": "snippet,contentDetails,status", "id": ",".join(ids[:50])}).get("items", []):
                v = vids[it["id"]]
                v["title"] = it["snippet"]["title"]; v["published"] = it["snippet"]["publishedAt"][:10]
                v["duration_s"] = parse_iso_duration(it["contentDetails"]["duration"])
                v["privacy"] = it["status"]["privacyStatus"]
        except Exception as e:
            notes.append(f"Data API lỗi (đã bật YouTube Data API v3 chưa?): {e}")
    for vid, v in vids.items():              # nguồn lưu lượng + đường giữ chân từng video
        try:
            v["traffic"] = {r["insightTrafficSourceType"]: r["views"] for r in _rows(_ana(
                {"startDate": start_all, "endDate": end, "metrics": "views", "dimensions": "insightTrafficSourceType",
                 "filters": f"video=={vid}", "sort": "-views"}))}
        except Exception as e:
            notes.append(f"Nguồn lưu lượng {vid} lỗi: {e}")
        try:
            curve = [(r["elapsedVideoTimeRatio"], r["audienceWatchRatio"]) for r in _rows(_ana(
                {"startDate": start_all, "endDate": end, "metrics": "audienceWatchRatio",
                 "dimensions": "elapsedVideoTimeRatio", "filters": f"video=={vid}"}))]
            if curve:
                v["curve"] = sorted((round(float(x), 4), round(float(y), 4)) for x, y in curve)   # cho retention.py
            if curve and v.get("duration_s"):
                d = v["duration_s"]
                v["retention"] = {f"{s}s": round(retention_at(curve, min(1.0, s / d)) * 100, 1) for s in (15, 30, 60) if s < d}
                v["retention"].update({f"{int(p*100)}%": round(retention_at(curve, p) * 100, 1) for p in (0.25, 0.5, 0.75)})
        except Exception as e:
            notes.append(f"Giữ chân {vid} lỗi: {e}")
    reach, reach_note = _reach()
    for vid, v in vids.items():
        if vid in reach:
            v["reach"] = reach[vid]
    if reach_note:
        notes.append(reach_note)
    out = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "range_end": end, "videos": list(vids.values()), "notes": notes}
    json.dump(out, open(os.path.join(OUT, "latest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(OUT, "latest.md"), "w", encoding="utf-8").write(_md(out))
    print(f"Xong: {os.path.join(OUT, 'latest.md')}  ({len(vids)} video, {len(notes)} ghi chú)")
    for n in notes:
        print("  ! " + n)


def _reach():
    """Báo cáo lượt hiển thị + CTR: tạo job một lần, lấy các báo cáo đã sinh."""
    try:
        jobs = _get(REPORTING + "/jobs").get("jobs", [])
        job = next((j for j in jobs if j.get("reportTypeId") == REACH_TYPE), None)
        if not job:
            _post_json(REPORTING + "/jobs", {"reportTypeId": REACH_TYPE, "name": "kaisha reach"})
            return {}, "Đã tạo báo cáo lượt hiển thị/CTR lần đầu; dữ liệu có sau khoảng 1–2 ngày, chạy pull lại sau."
        reps = _get(f"{REPORTING}/jobs/{job['id']}/reports").get("reports", [])
        if not reps:
            return {}, "Báo cáo lượt hiển thị/CTR chưa có dữ liệu (mới tạo), thử lại sau."
        texts = []
        for r in sorted(reps, key=lambda x: x.get("endTime", ""))[-45:]:
            texts.append(_get(r["downloadUrl"], raw=True).decode("utf-8", errors="replace"))
        return aggregate_reach(texts), ""
    except Exception as e:
        return {}, f"Reporting API lỗi (đã bật YouTube Reporting API chưa?): {e}"


def _md(o):
    L = [f"# Số liệu kênh (YouTube API), kéo lúc {o['generated']}, đến hết {o['range_end']}", ""]
    L.append("Giữ chân là % người còn xem tại mốc thời gian. CTR/hiển thị lấy từ Reporting API nên có thể trễ 1–2 ngày.")
    L.append("")
    for v in sorted(o["videos"], key=lambda x: -(x.get("all", {}).get("views") or 0)):
        a, d = v.get("all", {}), v.get("d28", {})
        L.append(f"## {v.get('title', v['id'])}  ({v['id']}, {v.get('duration_s', '?')}s, đăng {v.get('published', '?')}, {v.get('privacy', '?')})")
        L.append(f"- Toàn thời gian: {a.get('views', 0)} lượt xem, {a.get('estimatedMinutesWatched', 0)} phút xem, xem trung bình "
                 f"{a.get('averageViewDuration', 0)}s ({a.get('averageViewPercentage', 0)}%), +{a.get('subscribersGained', 0)} đăng ký")
        if d:
            L.append(f"- 28 ngày: {d.get('views', 0)} lượt xem, {d.get('estimatedMinutesWatched', 0)} phút, +{d.get('subscribersGained', 0)} đăng ký")
        if v.get("reach"):
            L.append(f"- Hiển thị ảnh bìa: {v['reach']['impressions']}, CTR {v['reach']['ctr_percent']}%")
        if v.get("retention"):
            L.append("- Giữ chân: " + ", ".join(f"{k} {x}%" for k, x in v["retention"].items()))
        if v.get("traffic"):
            L.append("- Nguồn: " + ", ".join(f"{k} {x}" for k, x in list(v["traffic"].items())[:6]))
        L.append("")
    if o["notes"]:
        L.append("## Ghi chú lỗi/thiếu\n" + "\n".join("- " + n for n in o["notes"]))
    return "\n".join(L)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pull"
    {"auth": auth, "pull": pull}.get(cmd, lambda: sys.exit("Dùng: auth hoặc pull"))()
