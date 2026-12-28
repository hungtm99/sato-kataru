"""Đọc đường giữ chân của một tập và chỉ ra NGƯỜI XEM BỎ ĐI Ở CÂU NÀO (12/12/2026).

    python engine\\retention.py ep03                 # lấy đường giữ chân từ build\\yt_stats\\latest.json (chạy yt_stats.bat trước)
    python engine\\retention.py s02 --live           # gọi thẳng YouTube Analytics API (dùng quyền của yt_stats)
    python engine\\retention.py ep03 --csv file.csv  # file tải từ Studio: video > Số liệu > Mức độ tương tác > biểu đồ giữ chân > tải xuống
    python engine\\retention.py ep03 --video VIDEO_ID # chỉ rõ video nếu tự dò theo tiêu đề không ra

Kết quả: in ra màn hình + build\\retention\\<tập>.md

Báo cáo tách 3 vấn đề khác nhau (vì cách sửa khác nhau):
  MẤT ĐẦU   phần người xem mất trong 30 giây đầu -> sửa câu mở đầu, không sửa phần dựng
  VÁCH      chỗ tụt dốc đứng trong vài giây -> có một câu/khung cụ thể khiến người ta bỏ đi
  TRƯỢT     tốc độ mất người đều đều ở đoạn giữa -> vấn đề nhịp, cắt bớt chứ không viết lại
và thêm ĐIỂM XEM LẠI (đường đi lên: người xem tua lại) = khoảnh khắc hấp dẫn nên dùng làm Short.
Cuối báo cáo chỉ chốt MỘT việc cần sửa cho tập sau.

Ý tưởng và cách chia loại lấy từ youtube-agent-skill / yt-retention (MIT, (c) 2026 Jake Schincariol),
viết lại cho kênh: nối với yt_stats.py, dòng thời gian từng câu của bản render, tiếng Việt.
Không đọc thư mục secrets: khi --live, việc lấy mã truy cập do yt_stats.py tự làm trên máy.
"""
import csv, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)


# ---------------- phần tính toán thuần (không gọi mạng, dễ kiểm thử) ----------------
def interp(curve, x):
    """curve: [(giây, % còn xem)] đã sắp xếp. Nội suy tuyến tính."""
    if x <= curve[0][0]:
        return curve[0][1]
    for (x0, y0), (x1, y1) in zip(curve, curve[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / ((x1 - x0) or 1)
    return curve[-1][1]


def analyse(curve, duration, window=5.0, outro=0.06):
    """curve: [(giây, % còn xem 0..100+)]. Trả về dict các chỉ số."""
    curve = sorted(curve)
    start = curve[0][1] or 100.0
    end_main = duration * (1 - outro)                     # bỏ phần cuối: người ta rời ở màn hình kết thúc là bình thường
    at = lambda t: interp(curve, t)
    r15, r30 = at(min(15, duration)), at(min(30, duration))
    hook_leak = max(0.0, start - r30)
    # vách: lượng tụt trong từng cửa sổ 'window' giây, lấy các cửa sổ không chồng nhau tụt nhiều nhất
    steps = []
    t = 30.0
    while t + window <= end_main:
        steps.append((at(t) - at(t + window), t))
        t += 1.0
    steps.sort(reverse=True)
    cliffs, used = [], []
    for d, t in steps:
        if d < 1.5 or len(cliffs) >= 5:
            break
        if any(abs(t - u) < window * 2 for u in used):
            continue
        used.append(t)
        cliffs.append({"t": t, "lost": round(d, 1), "from": round(at(t), 1), "to": round(at(t + window), 1)})
    cliffs.sort(key=lambda c: c["t"])
    # trượt: % mất mỗi phút ở đoạn giữa (30 giây -> trước phần kết), không tính các vách
    mid_len = max(1.0, end_main - 30.0)
    cliff_loss = sum(c["lost"] for c in cliffs)
    slide = max(0.0, (r30 - at(end_main) - cliff_loss)) / (mid_len / 60.0)
    # điểm xem lại: đường đi LÊN trong cửa sổ (tua lại)
    bumps, t = [], 30.0
    while t + window <= duration:
        g = at(t + window) - at(t)
        if g >= 1.0 and all(abs(t - b["t"]) > window * 2 for b in bumps):
            bumps.append({"t": t, "gain": round(g, 1)})
        t += 1.0
    bumps = sorted(bumps, key=lambda b: -b["gain"])[:3]
    return {"start": round(start, 1), "r15": round(r15, 1), "r30": round(r30, 1), "hook_leak": round(hook_leak, 1),
            "r50": round(at(duration * 0.5), 1), "end": round(at(end_main), 1), "cliffs": cliffs,
            "slide_per_min": round(slide, 2), "bumps": sorted(bumps, key=lambda b: b["t"]), "duration": duration}


def one_fix(a):
    """Chốt MỘT việc cần sửa: vấn đề nặng nhất theo thứ tự ưu tiên mất đầu > vách > trượt."""
    if a["hook_leak"] >= 40:
        return "MẤT ĐẦU nặng: viết lại 15 giây đầu (câu mở phải nói ngay lời hứa của tiêu đề/thumbnail và mở một câu hỏi chưa có lời đáp)."
    big = max(a["cliffs"], key=lambda c: c["lost"], default=None)
    if big and big["lost"] >= 4:
        return f"VÁCH lớn nhất ở {fmt(big['t'])} (-{big['lost']}%): xem câu đang nói ở đó, cắt hoặc đổi hình/nhịp đúng chỗ này ở tập sau."
    if a["hook_leak"] >= 25:
        return "MẤT ĐẦU vừa: làm câu mở mạnh hơn và đưa thẻ tiêu đề/cảnh hấp dẫn nhất lên sớm hơn."
    if a["slide_per_min"] >= 4:
        return "TRƯỢT nhanh ở đoạn giữa: rút gọn các câu giải thích, thêm câu hỏi treo mỗi 60–90 giây."
    return "Không có điểm yếu rõ rệt: giữ khuôn, thử một biến mới ở tiêu đề/thumbnail."


def fmt(t):
    t = int(round(t))
    return f"{t // 60}:{t % 60:02d}"


# ---------------- nguồn dữ liệu ----------------
def load_csv(path, duration):
    """File tải từ Studio: cột vị trí (% video hoặc giây) + cột % người xem còn lại."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        for r in csv.reader(fh):
            nums = []
            for c in r:
                c = c.strip().replace("%", "").replace(",", ".")
                try:
                    nums.append(float(c))
                except ValueError:
                    pass
            if len(nums) >= 2:
                rows.append((nums[0], nums[1]))
    if len(rows) < 8:
        sys.exit("Không đọc được ít nhất 8 điểm dữ liệu từ file CSV.")
    if max(x for x, _ in rows) <= 100.5:            # trục là % thời lượng
        rows = [(x / 100.0 * duration, y) for x, y in rows]
    if max(y for _, y in rows) <= 1.5:              # tỷ lệ 0..1 -> %
        rows = [(x, y * 100) for x, y in rows]
    return rows


def _norm(s):
    return re.sub(r"[\s【】\[\]「」『』…・|｜!！?？#]", "", s or "")


def find_video(ep_dir, latest):
    meta = json.load(open(os.path.join(ep_dir, "meta.json"), encoding="utf-8"))
    want = _norm(meta.get("title"))
    for v in latest.get("videos", []):
        if v.get("title") and (_norm(v["title"]) == want or want[:20] and want[:20] in _norm(v["title"])):
            return v
    return None


def curve_from_api(vid):
    import yt_stats as Y
    from datetime import date, timedelta
    end = (date.today() - timedelta(days=1)).isoformat()
    rows = Y._rows(Y._ana({"startDate": "2024-01-01", "endDate": end, "metrics": "audienceWatchRatio",
                           "dimensions": "elapsedVideoTimeRatio", "filters": f"video=={vid}"}))
    return [(float(r["elapsedVideoTimeRatio"]), float(r["audienceWatchRatio"])) for r in rows]


def lines_at(rows, t, before=1):
    """Câu đang nói tại giây t và câu ngay trước đó."""
    idx = [i for i, (a, b, txt) in enumerate(rows) if (txt or "").strip() and a <= t + 0.5]
    if not idx:
        return []
    k = idx[-1]
    spoken = [i for i in range(len(rows)) if (rows[i][2] or "").strip()]
    pos = spoken.index(k)
    return [(rows[i][0], re.sub(r"\s*[/\n]\s*", " ", rows[i][2]).strip()) for i in spoken[max(0, pos - before):pos + 1]]


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__); sys.exit(1)
    from lint import ep_dir_of
    ep_dir = ep_dir_of(argv[0])
    ep = os.path.basename(ep_dir).split("_")[0]
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
    latest_p = os.path.join(ROOT, "build", "yt_stats", "latest.json")
    latest = json.load(open(latest_p, encoding="utf-8")) if os.path.exists(latest_p) else {"videos": []}
    v = None
    if opt("--video"):
        v = next((x for x in latest["videos"] if x.get("id") == opt("--video")), {"id": opt("--video")})
    else:
        v = find_video(ep_dir, latest)
    # dòng thời gian từng câu của bản render (giọng lấy từ bộ nhớ, không cần VOICEVOX nếu đã render)
    rows, total = [], None
    try:
        import shorts
        rows, total = shorts._timeline(ep_dir, ep)
    except SystemExit as e:
        print(f"  ! Không dựng lại được dòng thời gian từng câu ({e}); báo cáo chỉ có mốc giây.")
    duration = float((v or {}).get("duration_s") or total or 0)
    if opt("--csv"):
        if not duration:
            sys.exit("Cần biết độ dài video: thêm --duration <giây>.") if not opt("--duration") else None
        duration = float(opt("--duration") or duration)
        curve = load_csv(opt("--csv"), duration)
        src = f"file {os.path.basename(opt('--csv'))}"
    else:
        if not v:
            sys.exit("Chưa tìm thấy video của tập này trong build\\yt_stats\\latest.json.\n"
                     "  Chạy yt_stats.bat để kéo số liệu mới, hoặc thêm --video <ID video>, hoặc dùng --csv.")
        ratio_curve = v.get("curve")
        if "--live" in argv or not ratio_curve:
            ratio_curve = curve_from_api(v["id"])
            src = "YouTube Analytics API (trực tiếp)"
        else:
            src = f"yt_stats {latest.get('generated', '')}"
        if not ratio_curve:
            sys.exit("YouTube chưa có đường giữ chân cho video này (video mới hoặc quá ít lượt xem). Thử lại sau 2–3 ngày.")
        if not duration:
            sys.exit("Không biết độ dài video. Thêm --duration <giây>.")
        curve = [(float(x) * duration, float(y) * 100) for x, y in ratio_curve]
    if total and abs(total - duration) > 3:
        print(f"  ! Độ dài bản render hiện tại ({fmt(total)}) khác video trên YouTube ({fmt(duration)}): "
              "kịch bản đã đổi sau khi đăng, câu ghi bên dưới có thể lệch.")
    a = analyse(curve, duration)
    title = (v or {}).get("title") or json.load(open(os.path.join(ep_dir, "meta.json"), encoding="utf-8")).get("title", "")
    views = ((v or {}).get("all") or {}).get("views")
    L = [f"# Giữ chân — {ep} 「{title}」", "",
         f"Nguồn: {src} · độ dài {fmt(duration)}" + (f" · {views} lượt xem" if views is not None else ""), ""]
    if views is not None and int(views) < 100:
        L += ["> Mẫu còn nhỏ (dưới 100 lượt xem): đường giữ chân dao động mạnh, chỉ coi là gợi ý.", ""]
    verdict = "tốt" if a["hook_leak"] < 25 else "đang rò" if a["hook_leak"] < 40 else "nặng"
    L += [f"**MẤT ĐẦU:** {a['hook_leak']}% trong 30 giây đầu [{verdict}] · còn {a['r15']}% ở giây 15, {a['r30']}% ở giây 30, "
          f"{a['r50']}% ở giữa video, {a['end']}% trước phần kết.", ""]
    if rows:
        L += ["Câu nói trong 15 giây đầu:"] + [f"- {fmt(s)} {t}" for s, t in
                                                ((r[0], re.sub(r"\s*[/\n]\s*", " ", r[2]).strip()) for r in rows if (r[2] or '').strip() and r[0] < 15)] + [""]
    L += ["**VÁCH** (chỗ tụt dốc đứng, cửa sổ 5 giây):"]
    if not a["cliffs"]:
        L += ["- Không có chỗ nào tụt quá 1,5% trong 5 giây: mất người là do trượt đều, không do một khoảnh khắc."]
    for c in a["cliffs"]:
        L += [f"- **{fmt(c['t'])}** −{c['lost']}% ({c['from']}% → {c['to']}%)"]
        for s, t in lines_at(rows, c["t"] + 2.5):
            L += [f"  - {fmt(s)} {t}"]
    L += ["", f"**TRƯỢT:** mất {a['slide_per_min']}% mỗi phút ở đoạn giữa (không tính các vách). "
              "Trượt nhanh là vấn đề nhịp: cắt bớt, đừng viết lại.", ""]
    if a["bumps"]:
        L += ["**ĐIỂM XEM LẠI** (đường đi lên = người xem tua lại; ứng viên cắt Short):"]
        for b in a["bumps"]:
            L += [f"- {fmt(b['t'])} +{b['gain']}%"] + [f"  - {fmt(s)} {t}" for s, t in lines_at(rows, b["t"] + 2.5)]
        L += [""]
    L += [f"## MỘT việc cần sửa cho tập sau", one_fix(a), ""]
    out = os.path.join(ROOT, "build", "retention")
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, f"{ep}.md")
    open(p, "w", encoding="utf-8").write("\n".join(L))
    json.dump(a, open(os.path.join(out, f"{ep}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(L))
    print(f"\nĐã lưu: {p}")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except SystemExit:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        print("\n[LỖI] Chụp hoặc chép đoạn chữ phía trên gửi Claude.")
        sys.exit(1)
