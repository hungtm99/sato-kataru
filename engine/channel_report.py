# -*- coding: utf-8 -*-
"""Số liệu kênh chạy trên GitHub Actions (28/12/2026): không cần laptop.

Dùng khoá đăng video có sẵn. Ghi series/stats/latest.md, latest.json, history.json (mỗi ngày 1 dòng tổng).
Tìm video nổi trội trong ngách: python engine/channel_report.py niche  (đọc series/stats/niche_queries.json).
"""
import json, os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yt_upload as U
import yt_stats as Y

OUT = os.path.join(U.ROOT, "series", "stats")


def public_numbers():
    _, _, c = U._req("GET", f"{U.API}/channels?part=statistics,contentDetails&mine=true")
    ch = c["items"][0]
    pl, tok, ids = ch["contentDetails"]["relatedPlaylists"]["uploads"], "", []
    while True:
        _, _, r = U._req("GET", f"{U.API}/playlistItems?part=contentDetails&maxResults=50&playlistId={pl}" + (f"&pageToken={tok}" if tok else ""))
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        tok = r.get("nextPageToken")
        if not tok:
            break
    vids = []
    for i in range(0, len(ids), 50):
        _, _, r = U._req("GET", f"{U.API}/videos?part=snippet,statistics,status,contentDetails&id={','.join(ids[i:i+50])}")
        for v in r["items"]:
            s = v.get("statistics", {})
            vids.append({"id": v["id"], "title": v["snippet"]["title"], "privacy": v["status"]["privacyStatus"],
                         "at": v["status"].get("publishAt") or v["snippet"]["publishedAt"],
                         "s": Y.parse_iso_duration(v["contentDetails"]["duration"]),
                         "views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)), "comments": int(s.get("commentCount", 0))})
    st = ch["statistics"]
    return {"subs": int(st.get("subscriberCount", 0)), "views": int(st.get("viewCount", 0)), "n": int(st.get("videoCount", 0))}, vids


def main():
    os.makedirs(OUT, exist_ok=True)
    ch, vids = public_numbers()
    ana, note = {}, ""
    try:                                   # Analytics: giữ chân, nguồn lưu lượng, CTR (nếu quyền cho phép)
        Y.OUT = OUT
        Y.pull()
        ana = json.load(open(os.path.join(OUT, "latest.json"), encoding="utf-8"))
        note = "\n".join(ana.get("notes", []))
    except BaseException as e:
        note = f"Analytics chưa đọc được: {str(e)[:300]}"
    now = time.strftime("%Y-%m-%d %H:%M")
    L = [f"# Kênh {now}: {ch['subs']} đăng ký, {ch['views']:,} lượt xem, {ch['n']} video công khai", "",
         "| Đăng | Dài | Lượt xem | Thích | Bình luận | Trạng thái | Tiêu đề | ID |", "|---|---|---|---|---|---|---|---|"]
    for v in sorted(vids, key=lambda x: x["at"], reverse=True):
        L.append(f"| {v['at'][:16]} | {v['s']//60}:{v['s']%60:02d} | {v['views']} | {v['likes']} | {v['comments']} | {v['privacy']} | {v['title'].replace('|','｜')} | {v['id']} |")
    open(os.path.join(OUT, "videos.md"), "w", encoding="utf-8").write("\n".join(L) + f"\n\nGhi chú: {note or 'đủ số liệu'}\n")
    json.dump({"generated": now, "channel": ch, "videos": vids, "note": note}, open(os.path.join(OUT, "videos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hp = os.path.join(OUT, "history.json")
    h = json.load(open(hp)) if os.path.exists(hp) else []
    h = [x for x in h if x["d"] != now[:10]] + [{"d": now[:10], **ch}]
    json.dump(h, open(hp, "w"), indent=0)
    print("\n".join(L)); print(note)


def niche():
    import outliers as O
    O.OUT = os.path.join(OUT, "niche"); os.makedirs(O.OUT, exist_ok=True)
    cfg = json.load(open(os.path.join(OUT, "niche_queries.json"), encoding="utf-8"))
    for g in cfg["groups"]:
        try:
            O.main(g["q"] + (["--short"] if g.get("short") else []) + ["--days", str(g.get("days", 365)), "--min", str(g.get("min", 2))])
        except BaseException:
            traceback.print_exc()


if __name__ == "__main__":
    niche() if "niche" in sys.argv[1:] else main()
