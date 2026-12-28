"""Tìm video NỔI TRỘI trong ngách: xếp theo số lần vượt trung vị của CHÍNH kênh đó (12/12/2026).

    python engine\\outliers.py "社長になるには" "CTO 年収" "出世 レベル"   # tìm theo từ khoá
    python engine\\outliers.py s03                                          # dùng "queries" trong meta.json của tập
    python engine\\outliers.py "会社あるある アニメ" --days 365 --min 3 --short
    python engine\\outliers.py --json danh_sach.json                        # danh sách tự thu thập, không gọi mạng

Kết quả: in ra màn hình + build\\outliers\\<ngày>_<từ khoá>.md (bảng + điểm chung của tiêu đề).

Vì sao không xếp theo lượt xem: 40 vạn lượt ở kênh 200 vạn đăng ký là chuyện thường; 40 vạn lượt ở kênh
trung vị 3 vạn mới là ý tưởng đáng học. Mỗi video được chấm = lượt xem / trung vị lượt xem các video gần đây
của kênh đó (cần ≥4 video để trung vị có nghĩa; kênh ít hơn bị bỏ qua và được ghi rõ).

Đặc điểm tiêu đề được nhận diện theo kiểu tiêu đề tiếng Nhật (「」, →, 【】, con số, câu hỏi, 全Nレベル...).
Đó là nhận xét về chữ trên tiêu đề, KHÔNG phải lý do video thắng.

Gọi YouTube Data API bằng quyền chỉ-đọc của yt_stats.py (mã truy cập do yt_stats tự lấy trên máy, công cụ
này không đọc thư mục secrets). Hạn mức: mỗi từ khoá tốn ~100 đơn vị tìm kiếm + ~1–3 đơn vị mỗi kênh
(hạn mức ngày 10.000). Trung vị kênh được nhớ 7 ngày ở build\\outliers\\channels.json.

Ý tưởng lấy từ youtube-agent-skill / yt-viral (MIT, (c) 2026 Jake Schincariol), viết lại cho kênh.
"""
import json, os, re, statistics, sys, time
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "build", "outliers")
sys.path.insert(0, HERE)

FEATURES = [   # (tên, mẫu) — đặc điểm chữ của tiêu đề tiếng Nhật
    ("câu thoại 「」", r"「[^」]+」"),
    ("mũi tên →", r"→|⇒|➡"),
    ("nhãn 【】", r"【[^】]+】"),
    ("con số", r"[0-9０-９]+|[一二三四五六七八九十百千万億]+(?:人|円|年|倍|割|社|歳|%|％)"),
    ("tiền/lương", r"年収|月収|給料|給与|万円|億円|報酬|ボーナス"),
    ("câu hỏi", r"[?？]|なぜ|どうして|何が|とは$"),
    ("bỏ lửng …", r"…|\.\.\.|結果|瞬間|その後"),
    ("cấp bậc/các bước", r"レベル|段階|ステップ|まで|全\d+"),
    ("đối lập/đảo ngược", r"逆転|まさか|実は|なのに|だったのに|ざまぁ|スカッと"),
    ("ngôi 'bạn/tôi'", r"あなた|君|僕|私|俺"),
]


def features(title):
    return [n for n, p in FEATURES if re.search(p, title or "")]


def iso_secs(s):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m:
        return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def rank(videos, medians, lo):
    """videos: [{id,title,channel_id,channel,views,published,duration}]; medians: {channel_id: (median, n)}."""
    out, skipped = [], set()
    for v in videos:
        med, n = medians.get(v["channel_id"], (None, 0))
        if not med or n < 4:
            skipped.add(v["channel"]); continue
        mult = v["views"] / max(1.0, med)
        if mult >= lo:
            out.append(dict(v, median=int(med), multiple=round(mult, 1), features=features(v["title"])))
    out.sort(key=lambda x: -x["multiple"])
    return out, sorted(skipped)


# ---------------- YouTube Data API (qua yt_stats) ----------------
def _api():
    import yt_stats as Y
    return lambda path, params: Y._get(Y.DATA + path, params)


def search(get, q, days, short, n=25):
    after = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    p = {"part": "snippet", "q": q, "type": "video", "maxResults": n, "regionCode": "JP",
         "relevanceLanguage": "ja", "order": "viewCount", "publishedAfter": after}
    p["videoDuration"] = "short" if short else "medium"   # medium = 4–20 phút (khớp tập dài của kênh)
    ids = [it["id"]["videoId"] for it in get("/search", p).get("items", [])]
    return details(get, ids)


def details(get, ids):
    res = []
    for k in range(0, len(ids), 50):
        for it in get("/videos", {"part": "snippet,statistics,contentDetails", "id": ",".join(ids[k:k + 50])}).get("items", []):
            res.append({"id": it["id"], "title": it["snippet"]["title"], "channel_id": it["snippet"]["channelId"],
                        "channel": it["snippet"]["channelTitle"], "published": it["snippet"]["publishedAt"][:10],
                        "views": int(it.get("statistics", {}).get("viewCount", 0)),
                        "duration": iso_secs(it["contentDetails"].get("duration"))})
    return res


def channel_medians(get, cids, cache):
    now = time.time()
    for cid in cids:
        c = cache.get(cid)
        if c and now - c["at"] < 7 * 86400:
            continue
        try:
            ch = get("/channels", {"part": "contentDetails,statistics", "id": cid}).get("items", [])
            if not ch:
                continue
            up = ch[0]["contentDetails"]["relatedPlaylists"]["uploads"]
            items = get("/playlistItems", {"part": "contentDetails", "playlistId": up, "maxResults": 30}).get("items", [])
            vids = details(get, [i["contentDetails"]["videoId"] for i in items])
            week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
            views = [v["views"] for v in vids if v["published"] <= week_ago]   # bỏ video dưới 7 ngày (chưa đủ lượt)
            cache[cid] = {"at": now, "median": statistics.median(views) if views else None, "n": len(views),
                          "subs": int(ch[0].get("statistics", {}).get("subscriberCount", 0) or 0)}
        except Exception as e:
            print(f"  ! Không lấy được kênh {cid}: {e}")
    return {cid: (c.get("median"), c.get("n", 0)) for cid, c in cache.items()}


def report(found, skipped, queries, lo):
    L = [f"# Video nổi trội — {' / '.join(queries)}", "",
         f"{time.strftime('%Y-%m-%d %H:%M')} · ngưỡng ≥{lo}× trung vị kênh · {len(found)} video", ""]
    if not found:
        L += ["Không có video nào vượt ngưỡng. Thử từ khoá rộng hơn, --days lớn hơn hoặc --min thấp hơn.", ""]
    else:
        L += ["| × kênh | Lượt xem | Trung vị kênh | Tiêu đề | Kênh | Ngày | Đặc điểm tiêu đề |", "|---|---|---|---|---|---|---|"]
        for v in found[:25]:
            t = v["title"].replace("|", "｜")
            L += [f"| **{v['multiple']}×** | {v['views']:,} | {v['median']:,} | [{t}](https://youtu.be/{v['id']}) | "
                  f"{v['channel']} | {v['published']} | {', '.join(v['features']) or '—'} |"]
        top = found[:10]
        cnt = {}
        for v in top:
            for f in v["features"]:
                cnt[f] = cnt.get(f, 0) + 1
        common = sorted(cnt.items(), key=lambda x: -x[1])
        L += ["", "## Điểm chung của 10 video đứng đầu (chỉ là nhận xét về chữ tiêu đề)"]
        L += [f"- {f}: {n}/{len(top)}" for f, n in common[:6]] or ["- Không có đặc điểm chung rõ."]
        L += ["", "## Câu hỏi cho đoàn làm phim",
              "Trong 5 video đầu, video nào kênh mình làm được trong tuần này, bằng giọng 佐藤, với dàn nhân vật hiện có?",
              "Không sao chép tiêu đề hay kịch bản: chỉ học cấu trúc (lời hứa, khoảng trống tò mò, con số)."]
    if skipped:
        L += ["", f"_Bỏ qua (kênh có dưới 4 video đủ 7 ngày, trung vị không có nghĩa): {', '.join(skipped[:15])}_"]
    return "\n".join(L)


def main(argv):
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
    lo = float(opt("--min", 2.0))
    days = int(opt("--days", 180))
    short = "--short" in argv
    skip_vals = {opt(k) for k in ("--min", "--days", "--json")}
    args = [a for a in argv if not a.startswith("--") and a not in skip_vals]
    os.makedirs(OUT, exist_ok=True)
    if opt("--json"):                                     # chế độ không gọi mạng
        rows = json.load(open(opt("--json"), encoding="utf-8"))
        rows = rows.get("videos", rows) if isinstance(rows, dict) else rows
        by = {}
        for r in rows:
            by.setdefault(r.get("channel_id") or r["channel"], []).append(int(r["views"]))
        vids = [dict(r, id=r.get("id", ""), channel_id=r.get("channel_id") or r["channel"], views=int(r["views"]),
                     published=r.get("published", "")) for r in rows]
        meds = {k: (statistics.median(v), len(v)) for k, v in by.items()}
        queries = [os.path.basename(opt("--json"))]
    else:
        queries = args
        if len(args) == 1 and re.match(r"^[a-z]\d+", args[0]):   # mã tập -> lấy "queries" trong meta.json
            from lint import ep_dir_of
            m = json.load(open(os.path.join(ep_dir_of(args[0]), "meta.json"), encoding="utf-8"))
            queries = m.get("queries") or []
        if not queries:
            print(__doc__); sys.exit(1)
        get = _api()
        vids, seen = [], set()
        for q in queries:
            print(f"Tìm: {q} ...", flush=True)
            for v in search(get, q, days, short):
                if v["id"] not in seen:
                    seen.add(v["id"]); vids.append(v)
        cache_p = os.path.join(OUT, "channels.json")
        cache = json.load(open(cache_p, encoding="utf-8")) if os.path.exists(cache_p) else {}
        meds = channel_medians(get, sorted({v["channel_id"] for v in vids}), cache)
        json.dump(cache, open(cache_p, "w", encoding="utf-8"), ensure_ascii=False)
    found, skipped = rank(vids, meds, lo)
    md = report(found, skipped, queries, lo)
    slug = re.sub(r"[^\w]+", "_", "_".join(queries))[:40].strip("_") or "ketqua"
    p = os.path.join(OUT, f"{time.strftime('%Y%m%d')}_{slug}.md")
    open(p, "w", encoding="utf-8").write(md)
    json.dump(found, open(p[:-3] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(md)
    print(f"\nĐã lưu: {p}")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except SystemExit:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        print("\n[LỖI] Chụp hoặc chép đoạn chữ phía trên gửi Claude. Nếu báo 403/quyền: chạy yt_stats.bat auth.")
        sys.exit(1)
