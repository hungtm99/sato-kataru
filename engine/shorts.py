"""Cắt Shorts dọc 1080x1920 từ tập đã render + soạn sẵn chữ đăng YouTube Shorts và X.

    python engine\\shorts.py ep01

meta.json -> "shorts": [
  {"from": "câu thoại bắt đầu (một đoạn chữ)", "to": "câu thoại kết thúc",
   "hook": "chữ to phía trên|dòng 2",          # 2 dòng, mỗi dòng ≤ 9 chữ
   "cliff": "câu hỏi bỏ lửng|dòng 2",        # hiện 3 giây cuối; "to" phải dừng TRƯỚC câu trả lời
   "title": "tiêu đề Shorts (≤ 40 chữ, tự thêm #Shorts)",
   "x": "nội dung bài X (≤ 100 chữ, link tự thêm)"}
]
Thời điểm cắt được tính đúng theo dòng thời gian của bản render (cùng code, cùng giọng đã lưu),
nên không cần mở video tìm giây. Kết quả: output/shorts/epNN_s1.mp4 … + output/shorts/posts.txt
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
import voices
import director
from lint import ep_dir_of

SW, SH = 1080, 1920
VID_Y = 560                     # video 16:9 rộng 1080 -> cao 608, đặt hơi trên giữa


def _timeline(ep_dir, ep):
    """[(giây bắt đầu, giây kết thúc, chữ)] của từng câu trong bản render 1080p."""
    # Giọng lấy từ bộ nhớ từng câu của lần render -> không cần bật VOICEVOX.
    # Nếu câu nào chưa có trong bộ nhớ mà phải dùng giọng nháp, thời điểm cắt sẽ lệch -> dừng và báo.
    fallback = []
    orig = voices._openjtalk
    def _spy(*a, **k):
        fallback.append(a[0]); return orig(*a, **k)
    if voices.cfg().get("engine") == "voicevox":
        voices._openjtalk = _spy
    scenes = director.parse(open(os.path.join(ep_dir, "script.sk"), encoding="utf-8").read(), seed=ep)
    fps = R.QUALITY["final"]["fps"]
    t0, rows = 0.0, []
    for sc in scenes:
        lines, dur, _ = R.build_timeline(sc)
        for ln in lines:
            rows.append((t0 + ln["start"], t0 + ln["start"] + ln["dur"], ln.get("text") or ""))
        t0 += R.scene_frames(dur, "final") / fps
    voices._openjtalk = orig
    if fallback:
        sys.exit(f"[DỪNG] {len(fallback)} câu chưa có giọng VOICEVOX đã lưu (vd: {fallback[0]}). "
                 "Bật VOICEVOX rồi chạy lại.")
    return rows, t0


def _norm(t):
    return t.replace("/", "").replace("\n", "").replace("|", "")


def _find(rows, needle, after=0.0):
    for a, b, txt in rows:
        if a >= after - 0.01 and _norm(needle) in _norm(txt):
            return a, b
    sys.exit(f"Không tìm thấy câu chứa '{needle}' trong kịch bản")


MIN_S, MAX_S = 20.0, 58.0


def _fit(rows, a, b, total, k, cliff=False):
    """Co/giãn đoạn cắt về 20–58 giây, luôn dừng ở ranh giới câu -> không cắt ngang lời thoại."""
    if cliff and b - a < 26:      # có câu hỏi bỏ lửng: KHÔNG nối về sau (sẽ lộ lời giải), lùi điểm đầu về trước
        st = [x for x, _, t in rows if x < a and t and b - x <= MAX_S]
        ok = [x for x in st if b - x >= 26]
        na = max(ok) if ok else (min(st) if st else a)
        print(f"  ~ Short {k}: {b-a:.0f}s < 26s -> lùi điểm đầu, thành {b-na:.0f}s")
        a = max(0, na - 0.1)
    if b - a > MAX_S:
        ends = [y for _, y, _ in rows if a < y <= a + MAX_S]
        nb = (max(ends) + 0.4) if ends else (a + MAX_S)
        print(f"  ~ Short {k}: {b-a:.0f}s > {MAX_S:.0f}s -> rút bớt cuối, còn {nb-a:.0f}s")
        b = nb
    elif b - a < MIN_S:
        ends = [y for _, y, _ in rows if y > b and y - a <= MAX_S]
        ok = [y for y in ends if y - a >= MIN_S]
        if ends:
            nb = (min(ok) if ok else max(ends)) + 0.4
            print(f"  ~ Short {k}: {b-a:.0f}s < {MIN_S:.0f}s -> nối thêm câu, thành {nb-a:.0f}s")
            b = nb
        else:
            print(f"  ! Short {k} chỉ {b-a:.0f}s: không còn câu để nối thêm")
    return a, min(b, total)


def _overlay(png, hook, sub):
    """Lớp chữ trong suốt 1080x1920: câu móc phía trên, tên kênh + 'xem bản đầy đủ' phía dưới."""
    import skia
    L = [x for x in hook.split("|") if x][:3]
    size = min(118, int(980 / max(len(x) for x in L)))
    y0 = 300 - (len(L) - 1) * size * 0.6
    t = ""
    for i, line in enumerate(L):
        y = y0 + i * size * 1.25
        col = "#ffe14d" if i == len(L) - 1 else "#ffffff"
        a = f'x="540" y="{y:.0f}" font-size="{size}" font-weight="bold" text-anchor="middle"'
        t += (f'<text {a} fill="#111" stroke="#111" stroke-width="{size//5}">{R.esc(line)}</text>'
              f'<text {a} fill="{col}">{R.esc(line)}</text>')
    yb = VID_Y + 608 + 130
    t += (f'<rect x="190" y="{yb-78}" width="700" height="112" rx="56" fill="#d62d20"/>'
          f'<path d="M{330} {yb-46} L{330} {yb+6} L{376} {yb-20} Z" fill="#fff"/>'
          f'<text x="575" y="{yb}" font-size="56" font-weight="bold" text-anchor="middle" fill="#fff">{R.esc(sub)}</text>'
          f'<text x="540" y="{yb+120}" font-size="50" font-weight="bold" text-anchor="middle" fill="#fff" '
          f'stroke="#111" stroke-width="8">佐藤くんが語る</text>'
          f'<text x="540" y="{yb+120}" font-size="50" font-weight="bold" text-anchor="middle" fill="#fff">佐藤くんが語る</text>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}">{t}</svg>'
    svg = R._TEXT_RE.sub(R._text_to_path, svg)
    dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(skia.Data.MakeWithCopy(svg.encode())))
    if dom is None:   # skia không đọc được SVG này -> vẽ bằng resvg (nền vẫn trong suốt)
        import resvg_py
        with open(png, "wb") as f:
            f.write(bytes(resvg_py.svg_to_bytes(svg_string=svg)))
        return
    surf = skia.Surface(SW, SH)
    c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    dom.setContainerSize(skia.Size(SW, SH)); dom.render(c)
    surf.makeImageSnapshot().save(png, skia.kPNG)


CTA_S = 3.0   # thẻ kêu gọi hiện trong số giây cuối của mỗi Short


def _overlay_cta(png, cliff=""):
    """Thẻ cuối Short: câu hỏi CHƯA có lời giải (meta "cliff", tối đa 2 dòng ngăn bằng |) + chỉ tới tên kênh.
    (28/12: link trong bình luận/mô tả Short KHÔNG bấm được, tên kênh và "Video có liên quan" thì bấm được)"""
    import skia
    def tx(y, size, s_, fill, sw=10):
        a_ = f'x="540" y="{y}" font-size="{size}" font-weight="bold" text-anchor="middle"'
        return (f'<text {a_} fill="#111" stroke="#111" stroke-width="{sw}">{R.esc(s_)}</text><text {a_} fill="{fill}">{R.esc(s_)}</text>')
    L = [x for x in cliff.split("|") if x][:2] or ["この続きは？"]
    size = min(92, int(960 / max(len(x) for x in L)))
    t = f'<rect x="0" y="{VID_Y}" width="{SW}" height="608" fill="#000" fill-opacity="0.72"/>'
    y = VID_Y + (150 if len(L) == 2 else 200)
    for x in L:
        t += tx(y, size, x, "#ffe14d", 14); y += int(size * 1.3)
    t += (f'<rect x="120" y="{VID_Y+330}" width="840" height="130" rx="65" fill="#d62d20"/>'
          f'<path d="M190 {VID_Y+363} L190 {VID_Y+427} L246 {VID_Y+395} Z" fill="#fff"/>'
          f'<text x="585" y="{VID_Y+417}" font-size="62" font-weight="bold" text-anchor="middle" fill="#fff">答えは本編で</text>'
          + tx(VID_Y + 540, 46, "@kaisha_no_sato をタップ", "#ffffff", 9))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}">{t}</svg>'
    svg = R._TEXT_RE.sub(R._text_to_path, svg)
    dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(skia.Data.MakeWithCopy(svg.encode())))
    if dom is None:
        import resvg_py
        with open(png, "wb") as f:
            f.write(bytes(resvg_py.svg_to_bytes(svg_string=svg)))
        return
    surf = skia.Surface(SW, SH)
    c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    dom.setContainerSize(skia.Size(SW, SH)); dom.render(c)
    surf.makeImageSnapshot().save(png, skia.kPNG)


def main(arg):
    ep_dir = ep_dir_of(arg)
    ep = os.path.basename(ep_dir).split("_")[0]
    m = json.load(open(os.path.join(ep_dir, "meta.json"), encoding="utf-8"))
    cfg = m.get("shorts") or []
    if not cfg:
        sys.exit('meta.json chưa có mục "shorts"')
    src = os.path.join(ep_dir, "output", f"{ep}_1080p.mp4")
    if not os.path.exists(src):
        sys.exit(f"Chưa có {src}: render tập trước")
    out = os.path.join(ep_dir, "output", "shorts")
    os.makedirs(out, exist_ok=True)
    rows, total = _timeline(ep_dir, ep)
    R.prepare_glyphs("".join(s.get("hook", "") + s.get("cliff", "") for s in cfg) + "この続きは？答えは本編で続きは本編で佐藤くんが語る本編はチャンネルで@kaisha_no_satoをタップチャンネル登録もぜひ")
    ep_title = m.get("title", "")
    posts = [f"# Shorts + X — {ep}  (tập chính: {ep_title})\n",
             "Cách đăng Shorts: YouTube Studio > Tạo > Tải video lên (điện thoại hoặc máy tính), dán tiêu đề + mô tả,\n"
             "mục 'Video có liên quan' chọn tập chính. X: đăng video + chữ bên dưới, thay LINK bằng link tập chính.\n"]
    for k, s in enumerate(cfg, 1):
        a, _ = _find(rows, s["from"])
        _, b = _find(rows, s["to"], after=a)
        a, b = max(0, a - 0.25), min(total, b + (0.0 if s.get("cliff") else 0.4))
        a, b = _fit(rows, a, b, total, k, bool(s.get("cliff")))
        png = os.path.join(out, f"_ov{k}.png")
        _overlay(png, s.get("hook", ""), "続きは本編で")
        cta_png = os.path.join(out, f"_cta{k}.png")
        _overlay_cta(cta_png, s.get("cliff", ""))
        t_cta = max(0.0, (b - a) - CTA_S)
        mp4 = os.path.join(out, f"{ep}_s{k}.mp4")
        fc = (f"[0:v]split[a][b];[a]crop=iw:ih*0.68:0:0,scale=-2:{SH},crop={SW}:{SH},boxblur=30:2,eq=brightness=-0.3[bg];"   # nền mờ lấy phần trên khung: không lộ phụ đề nhoè
              f"[b]scale={SW}:-2[fg];[bg][fg]overlay=0:{VID_Y}[v1];[v1][1:v]overlay=0:0[v2];"
              f"[v2][2:v]overlay=0:0:enable='gte(t,{t_cta:.2f})',format=yuv420p,"
              f"fade=t=in:st=0:d=0.2,fade=t=out:st={b-a-0.3:.2f}:d=0.3[v];"
              f"[0:a]afade=t=in:d=0.1,afade=t=out:st={b-a-0.4:.2f}:d=0.4[aud]")
        subprocess.run([R.FFMPEG, "-y", "-loglevel", "error", "-ss", f"{a:.3f}", "-t", f"{b-a:.3f}", "-i", src,
                        "-i", png, "-i", cta_png, "-filter_complex", fc, "-map", "[v]", "-map", "[aud]",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", "30",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
        os.remove(png); os.remove(cta_png)
        title = s.get("title", "").strip()
        if "#Shorts" not in title:
            title = (title + " #Shorts").strip()
        tags = m.get("shorts_tags") or "#佐藤くんが語る #アニメ #スカッと #会社あるある"   # 12/12: meta.json có thể đổi hashtag theo tập
        posts.append(f"\n━━━━ Short {k}: {os.path.basename(mp4)}  ({b-a:.0f} giây, từ {int(a//60)}:{int(a%60):02d}) ━━━━\n"
                     f"【YouTube Shorts タイトル】\n{title}\n\n"
                     f"【説明】\n{s.get('desc', s.get('x', ''))}\n本編はこちら → 関連動画から\n"
                     f"{tags}\n\n"
                     f"【X 投稿】\n{s.get('x', '')}\n\n▶本編（{m.get('title_jp') or m.get('title', '')}）\nLINK\n\n{tags}\n")
        print(f"  Short {k}: {mp4}  {b-a:.1f}s")
    with open(os.path.join(out, "posts.txt"), "w", encoding="utf-8") as f:
        f.write("".join(posts))
    print(f"Xong: {out}  (chữ đăng: posts.txt)")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except SystemExit:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        print("\n[LỖI] Chụp hoặc chép đoạn chữ phía trên gửi Claude.")
        sys.exit(1)
