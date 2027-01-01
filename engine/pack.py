"""Gói đăng YouTube kiểu @sorotani: tiêu đề 1 dòng + thumbnail ô chữ dọc.

Chạy sau khi render (render_episode.bat tự gọi):  python engine\\pack.py ep01
Chạy lại riêng lúc nào cũng được (không cần render lại): đọc mốc chương + ghi nguồn
từ output/youtube.txt mà render.py đã tạo, rồi ghi đè youtube.txt và thumbnail.png.

meta.json -> "thumbnail": {
   "find":  câu thoại để lấy khung hình (tìm trong mọi cảnh),
   "two":   [nhân vật trái, nhân vật phải]   (cảnh hai người),
   "zoom":  1.6,
   "panel": ["cột 1", "cột 2", ...]          (chữ dọc, đọc từ phải sang trái),
   "red":   [chỉ số cột tô đỏ]               (tuỳ chọn)
}
meta.json -> "thumbnail_b": {"panel": [...], "red": [...]}   (tuỳ chọn) -> output/thumbnail_b.png
   bản B cho "Thử nghiệm A/B" của YouTube: cùng khung hình, chữ khác. Quy tắc: chữ thumbnail
   KHÔNG nhắc lại tiêu đề — cùng lời hứa nhưng chữ khác (lint.py kiểm tra).
"""
import os, re, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
import voices
from PIL import Image


def _old_pack(path):
    """Lấy mốc chương và dòng ghi nguồn giọng từ youtube.txt do render.py viết."""
    if not os.path.exists(path):
        return "", ""
    t = open(path, encoding="utf-8").read()
    chap = "\n".join(l for l in t.splitlines() if re.match(r"^\d+:\d\d ", l))
    cred = next((l for l in t.splitlines() if l.startswith("音声:")), "")
    return chap, cred


def _tw(txt, size, bold=True):
    """Bề ngang của một chuỗi khi vẽ bằng font dự án."""
    adv = 0.0
    for ch_ in txt:
        _, w = R._glyph(bold, ch_)
        adv += w
    return adv * size / R.UPM


def _runs(line, hi):
    """Cắt câu thành các đoạn [(chữ, có_tô_đỏ)] theo danh sách từ cần tô."""
    out, i = [], 0
    while i < len(line):
        for h in hi:
            if h and line.startswith(h, i):
                out.append((h, True)); i += len(h); break
        else:
            if out and not out[-1][1]:
                out[-1] = (out[-1][0] + line[i], False)
            else:
                out.append((line[i], False))
            i += 1
    return out


def _quote_line(line, hi, y, size, fill, stroke_w):
    """Một dòng thoại nằm ngang, canh giữa, viền đen dày, từ khóa tô đỏ."""
    runs = _runs(line, hi)
    total = sum(_tw(t, size) for t, _ in runs)
    x = (R.W - total) / 2
    under, over = "", ""
    for t, red in runs:
        a = f'x="{x:.0f}" y="{y}" font-size="{size}" font-weight="bold"'
        under += f'<text {a} fill="#111" stroke="#111" stroke-width="{stroke_w}">{R.esc(t)}</text>'
        over += f'<text {a} fill="{"#ff2b2b" if red else fill}">{R.esc(t)}</text>'
        x += _tw(t, size)
    return under + over


def _fit(line, max_w, start, floor=52):
    size = start
    while size > floor and _tw(line, size) > max_w:
        size -= 2
    return size


def _thumb_quote(th, frame_png):
    """Kiểu 'quote' của ngách スカッと: câu khiêu khích ở trên, câu phản đòn ở dưới, đè lên tranh."""
    top, bottom = th.get("top", ""), th.get("bottom", "")
    hi = th.get("hi", []) or []
    MAXW = R.W - 60
    s1 = _fit(top, MAXW, th.get("size_top", 104))
    s2 = _fit(bottom, MAXW, th.get("size_bottom", 100))
    body = ""
    if top:
        body += _quote_line(top, hi, th.get("y_top", 104), s1, "#ffffff", max(12, int(s1 * 0.17)))
    if bottom:
        body += _quote_line(bottom, hi, th.get("y_bottom", R.H - 34), s2, "#ffe14d",
                            max(12, int(s2 * 0.17)))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{R.W}" height="{R.H}" '
           f'viewBox="0 0 {R.W} {R.H}">{body}</svg>')
    tmp = os.path.join(R.ROOT, "build", "thumb_quote.png")
    R.svg_to_png(svg, tmp, 1.0)
    over = Image.open(tmp).convert("RGBA")
    out = Image.open(frame_png).convert("RGBA")
    out.alpha_composite(over)
    return out.convert("RGB")


LAST_MIN_FONT = [0]       # cỡ chữ nhỏ nhất (px, ảnh 1280x720) của ảnh bìa vừa dựng
SMALL_W, SMALL_H = 168, 94   # cỡ thanh đề xuất trên điện thoại
MIN_FONT_SMALL = 9.5      # chữ cao dưới mức này (px) ở cỡ nhỏ là khó đọc


# ── kiểu "level" (28/12/2026): học công thức bìa của ngách "leo cấp bậc" ──
# tên nghề vàng rất to góc trên trái + một câu ngắn trắng/đỏ + nhân vật áp sát ống kính, đạo cụ chìa về phía người xem.
# meta: {"style":"level","job":"白バイ","taunt":"1日560円","badge":"全8段","hi":["560円"],"prop":"ticket","bgcol":["#17305f","#0a1430"],"cast":[...]}
def _rays(c1, c2, cx, cy):
    import math
    g = (f'<defs><radialGradient id="lv" cx="{cx/R.W:.2f}" cy="{cy/R.H:.2f}" r="0.9"><stop offset="0" stop-color="{c1}"/>'
         f'<stop offset="1" stop-color="{c2}"/></radialGradient></defs><rect width="{R.W}" height="{R.H}" fill="url(#lv)"/>')
    for i in range(46):
        a = i * 2 * math.pi / 46 + (i * 37 % 11) * 0.006
        w = 0.012 + (i * 53 % 7) * 0.0045
        r0 = 330 + (i * 71 % 9) * 22
        p = [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + 1500 * math.cos(a - w), cy + 1500 * math.sin(a - w)),
             (cx + 1500 * math.cos(a + w), cy + 1500 * math.sin(a + w))]
        g += f'<polygon points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in p)}" fill="#fff" opacity="{0.10 + (i % 3) * 0.07:.2f}"/>'
    return g


def _prop(kind, x, y, label=""):
    """Đạo cụ chìa thẳng về phía người xem (vẽ to hơn thật để có phối cảnh)."""
    glove = "#f1f3f6"
    st = 'stroke="#111" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"'
    if kind == "ticket":
        lines = "".join(f'<path d="M-70,{yy} H{70 - (yy % 3) * 12}" stroke="#7d8aa3" stroke-width="7"/>' for yy in (-34, -8, 18, 44))
        return (f'<g transform="translate({x},{y}) rotate(-12) scale(1.35)">'
                f'<path d="M150,120 L78,92 L96,40 L176,60 Z" fill="#2f62b8" {st}/>'
                f'<rect x="-105" y="-128" width="210" height="250" rx="10" fill="#eaf2ff" {st}/>'
                f'<rect x="-105" y="-128" width="210" height="58" rx="10" fill="#3d78d8" {st}/>'
                f'<text x="0" y="-84" font-size="42" font-weight="bold" text-anchor="middle" fill="#fff">{R.esc(label)}</text>{lines}'
                f'<circle cx="58" cy="76" r="24" fill="none" stroke="#e0322f" stroke-width="8"/>'
                f'<path d="M112,10 q-58,-14 -62,14 q0,20 34,20 q-40,4 -34,28 q6,16 36,12 q-26,8 -16,28 q14,18 62,-2 Z" fill="{glove}" {st}/></g>')
    if kind == "udon":      # bát mì ăn dở, đũa gắp miếng cuối chìa ra trước
        return (f'<g transform="translate({x},{y})"><path d="M-170,0 Q-150,128 -66,138 L66,138 Q150,128 170,0 Z" fill="#2f4f8f" {st}/>'
                f'<path d="M-142,50 Q0,84 142,50" stroke="#fff" stroke-width="11" fill="none"/><ellipse cx="0" cy="0" rx="170" ry="42" fill="#f6efdf" {st}/>'
                f'<ellipse cx="0" cy="4" rx="140" ry="28" fill="#b5763a"/><path d="M-20,8 Q-34,-60 6,-104 M6,10 Q-8,-60 26,-104 M30,8 Q20,-56 44,-102" stroke="#111" stroke-width="25" fill="none" stroke-linecap="round"/>'
                f'<path d="M-20,8 Q-34,-60 6,-104 M6,10 Q-8,-60 26,-104 M30,8 Q20,-56 44,-102" stroke="#fff6e0" stroke-width="15" fill="none" stroke-linecap="round"/>'
                f'<path d="M-30,-92 L210,-178 M-26,-116 L204,-210" stroke="#111" stroke-width="22" stroke-linecap="round"/><path d="M-30,-92 L210,-178 M-26,-116 L204,-210" stroke="#d8342b" stroke-width="12" stroke-linecap="round"/></g>')
    if kind == "meter":
        import math
        t = ""
        for i in range(11):
            a = math.radians(150 + i * 24)
            t += f'<path d="M{118*math.cos(a):.0f},{118*math.sin(a):.0f} L{142*math.cos(a):.0f},{142*math.sin(a):.0f}" stroke="{"#ff4a3d" if i > 7 else "#fff"}" stroke-width="9"/>'
        a = math.radians(150 + 9.4 * 24)
        return (f'<g transform="translate({x},{y})"><circle r="172" fill="#151a26" stroke="#111" stroke-width="22"/>'
                f'<circle r="164" fill="none" stroke="#c9d2e0" stroke-width="9"/>{t}'
                f'<path d="M0,0 L{112*math.cos(a):.0f},{112*math.sin(a):.0f}" stroke="#ff4a3d" stroke-width="13" stroke-linecap="round"/><circle r="17" fill="#ff4a3d"/>'
                f'<text x="0" y="92" font-size="74" font-weight="bold" text-anchor="middle" fill="#fff">{R.esc(label)}</text>'
                f'<text x="0" y="128" font-size="30" font-weight="bold" text-anchor="middle" fill="#c9d2e0">km/h</text></g>')
    return ""


def _left_line(line, hi, x, y, size, fill):
    under = over = ""
    for t, red in _runs(line, hi):
        a = f'x="{x:.0f}" y="{y}" font-size="{size}" font-weight="bold"'
        under += f'<text {a} fill="#111" stroke="#111" stroke-width="{int(size*0.19)}" stroke-linejoin="round">{R.esc(t)}</text>'
        over += f'<text {a} fill="{"#ff3b30" if red else fill}">{R.esc(t)}</text>'
        x += _tw(t, size)
    return under + over


def _thumb_level(th):
    import chars as ch
    c1, c2 = th.get("bgcol", ["#2a56a8", "#0b1533"])
    if th.get("bg"):
        import backgrounds as bg
        g = getattr(bg, th["bg"])(th.get("time", "day")) + f'<rect width="{R.W}" height="{R.H}" fill="{c2}" opacity="{th.get("dim", 0.45)}"/>'
    else:
        g = _rays(c1, c2, th["cast"][0][1] if th.get("cast") else 900, 330)
    for c in th.get("cast", []):
        name, x, face, pose, turn = c[:5]
        fx = c[5] if len(c) > 5 else []
        o = c[6] if len(c) > 6 else {}
        s_ = o.get("s", th.get("scale", 2.0))
        _, hy = ch._head(ch.CAST[name], "normal", 0, 0, False)
        ty = th.get("head_y", 330) + o.get("dy", 0) - hy * s_
        g += f'<g transform="translate({x},{ty:.1f}) scale({s_})">{ch.draw(name, face=face, pose=pose, turn=turn, fx=fx)}</g>'
    pr = th.get("prop")
    if pr:
        g += _prop(pr[0], pr[1], pr[2], pr[3] if len(pr) > 3 else "")
    hi = th.get("hi", []) or []
    job, taunt = th.get("top", ""), th.get("bottom", "")
    s1 = _fit(job, th.get("w_top", 700), th.get("size_top", 210))
    s2 = _fit(taunt, th.get("w_bottom", 1220), th.get("size_bottom", 130))
    LAST_MIN_FONT[0] = min(s1, s2)
    g += _left_line(job, [], 34, 34 + int(s1 * 0.88), s1, "#ffe11a")
    g += _left_line(taunt, hi, 34, R.H - 40, s2, "#ffffff")
    if th.get("badge"):
        bx, by = th.get("badge_xy", [1165, 105])
        g += (f'<g transform="translate({bx},{by}) rotate(8)"><circle r="88" fill="#e0322f" stroke="#fff" stroke-width="10"/>'
              f'<text x="0" y="{int(_fit(th["badge"],146,64)*0.36)}" font-size="{_fit(th["badge"],146,64)}" font-weight="bold" text-anchor="middle" fill="#fff">{R.esc(th["badge"])}</text></g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{R.W}" height="{R.H}" viewBox="0 0 {R.W} {R.H}">{g}</svg>'


def thumbnail(ep_dir, m, scenes, variant=""):
    th = dict(m["thumbnail"], **(m.get("thumbnail_" + variant, {}) if variant else {}))
    if th.get("style") == "level":
        p = os.path.join(ep_dir, "output", f"thumbnail{'_' + variant if variant else ''}.png")
        R.svg_to_png(_thumb_level(th), p, 1.0)
        return p
    # 1) khung hình. Cách A (nên dùng): tự dàn cảnh bằng "cast" -> mặt to, rõ, không ai che.
    #    Cách B: lấy một khung trong phim bằng "find".
    if th.get("cast"):
        import chars as ch, backgrounds as bg
        sc_ = th.get("scale", 1.45)
        g = getattr(bg, th.get("bg", "meeting_room"))(th.get("time", "day"))
        for c in th["cast"]:   # [tên, x, mặt, tư thế, hướng(-1..1), [hiệu ứng]]
            name, x, face, pose, turn = c[:5]
            fx = c[5] if len(c) > 5 else []
            _, hy = ch._head(ch.CAST[name], "normal", 0, 0, False)
            opt = c[6] if len(c) > 6 else {}   # tuỳ chọn riêng từng người: {"dy": dời dọc px, "s": tỉ lệ riêng}
            s_ = opt.get("s", sc_)
            ty = th.get("head_y", 250) + opt.get("dy", 0) - hy * s_
            g += f'<g transform="translate({x},{ty:.1f}) scale({s_})">{ch.draw(name, face=face, pose=pose, turn=turn, fx=fx)}</g>'
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{R.W}" height="{R.H}" viewBox="0 0 {R.W} {R.H}">{g}</svg>'
    else:
        si, j = 0, 0
        for k, sc in enumerate(scenes):
            hit = [n for n, l in enumerate(sc["lines"]) if th.get("find", "\x00") in (l.get("text") or "")]
            if hit:
                si, j = k, hit[0]
                break
        sc = scenes[si]
        lines, total, _ = R.build_timeline(sc)
        if th.get("two"):
            cam = {"focus": "two:" + ":".join(th["two"]), "zoom": th.get("zoom", 1.6)}
            lines = [dict(l, camera=cam) if k in (j, j - 1) else l for k, l in enumerate(lines)]
        svg = R.frame_svg(sc, lines, min(total - 0.05, lines[j]["start"] + th.get("offset", 0.8)))
        svg = re.sub(r'<g opacity="[\d.]+"><rect x="150".*?</g>(?=</svg>)', "", svg, flags=re.S)  # bỏ phụ đề
    tmp = os.path.join(R.ROOT, "build", "thumb_frame.png")
    R.svg_to_png(svg, tmp, 1.0)
    frame = Image.open(tmp).convert("RGB")

    if th.get("style") == "quote":          # kiểu ngách スカッと: chữ đè lên tranh, không có hộp trắng
        LAST_MIN_FONT[0] = min(_fit(th.get("top", ""), R.W - 60, th.get("size_top", 104)) if th.get("top") else 999,
                               _fit(th.get("bottom", ""), R.W - 60, th.get("size_bottom", 100)) if th.get("bottom") else 999)
        out = _thumb_quote(th, tmp)
        p = os.path.join(ep_dir, "output", f"thumbnail{'_' + variant if variant else ''}.png")
        out.save(p)
        return p

    # 2) ô chữ dọc bên trái (kiểu sorotani): nền trắng, viền đen, chữ đen đậm
    cols = th.get("panel", [])
    red = set(th.get("red", []))
    PX0, PY0, PX1, PY1 = 22, 22, 470, 698
    n = max(1, len(cols))
    maxlen = max([len(c) for c in cols] or [1])
    size = int(min((PX1 - PX0 - 40) / n * 0.9, (PY1 - PY0 - 50) / maxlen))
    step = (PX1 - PX0 - 40) / n
    txt = ""
    for ci, col in enumerate(cols):
        x = PX1 - 20 - step * (ci + 0.5)
        color = "#d8262e" if ci in red else "#111"
        y0 = PY0 + 25 + size * 0.88 + ((PY1 - PY0 - 50) - size * len(col)) * (0.0 if ci == 0 else 0.0)
        for k, chx in enumerate(col):
            txt += (f'<text x="{x:.0f}" y="{y0 + k*size:.0f}" font-size="{size}" font-weight="bold" '
                    f'text-anchor="middle" fill="{color}">{R.esc(chx)}</text>')
    over = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{R.W}" height="{R.H}" viewBox="0 0 {R.W} {R.H}">'
            f'<rect width="{R.W}" height="{R.H}" fill="#f6c94a"/>'
            f'<rect x="{PX0}" y="{PY0}" width="{PX1-PX0}" height="{PY1-PY0}" rx="18" fill="#fff" stroke="#111" stroke-width="9"/>'
            f'{txt}</svg>')
    tmp2 = os.path.join(R.ROOT, "build", "thumb_panel.png")
    R.svg_to_png(over, tmp2, 1.0)
    panel = Image.open(tmp2).convert("RGB")

    # 3) ghép: khung hình (lấy phần giữa, nơi hai nhân vật đứng) đặt sang phải
    LAST_MIN_FONT[0] = size
    out = Image.new("RGB", (R.W, R.H))
    w = R.W - PX1 - 8
    if th.get("cast"):   # cảnh tự dàn đã đặt sẵn ở nửa phải
        out.paste(frame.crop((PX1 + 8, 0, R.W, R.H)), (PX1 + 8, 0))
    else:
        cx = R.W // 2
        out.paste(frame.crop((cx - w // 2, 0, cx - w // 2 + w, R.H)), (PX1 + 8, 0))
    out.paste(panel.crop((0, 0, PX1 + 8, R.H)), (0, 0))
    p = os.path.join(ep_dir, "output", f"thumbnail{'_' + variant if variant else ''}.png")
    out.save(p)
    return p


def _small_sheet(ep_dir, made):
    """Bảng xem trước các ảnh bìa ở cỡ thanh đề xuất (phóng 3 lần để nhìn), lưu output/thumb_small_preview.png."""
    if not made:
        return
    z = 3
    sheet = Image.new("RGB", (SMALL_W * z * len(made) + 12 * (len(made) + 1), SMALL_H * z + 24), (30, 30, 30))
    for i, (_, p_) in enumerate(made):
        im = Image.open(p_).convert("RGB").resize((SMALL_W, SMALL_H), Image.LANCZOS).resize((SMALL_W * z, SMALL_H * z), Image.NEAREST)
        sheet.paste(im, (12 + i * (SMALL_W * z + 12), 12))
    sheet.save(os.path.join(ep_dir, "output", "thumb_small_preview.png"))


def pack(ep_dir):
    m = json.load(open(os.path.join(ep_dir, "meta.json"), encoding="utf-8"))
    yt = os.path.join(ep_dir, "output", "youtube.txt")
    os.makedirs(os.path.dirname(yt), exist_ok=True)
    chap, cred = _old_pack(yt)
    if not cred:
        cred = voices.credits()
    draft = ("Open JTalk" in cred) or ("HTS" in cred) or ("VOICEVOX" not in cred and "AivisSpeech" not in cred)
    if draft:
        print("⚠ Credit giọng đang là bản nháp (không phải VOICEVOX/AivisSpeech). Render bản chính bằng render_episode.bat rồi mới đăng!")
    desc = m.get("description", "").replace("{CHAPTERS}", chap or "（レンダー後に自動で入ります）").replace("{CREDITS}", cred)
    with open(yt, "w", encoding="utf-8") as f:
        if draft:
            f.write("※※ 注意：音声クレジットが下書き（VOICEVOX以外）です。render_episode.bat で本番レンダー後に再生成してから投稿すること ※※\n\n")
        f.write(f"【タイトル】\n{m.get('title','')}\n\n【説明】\n{desc}\n\n【タグ】\n{', '.join(m.get('tags', []))}\n\n"
                f"【再生リスト】\n{m.get('playlist','')}\n\n"
                f"【設定】\n子ども向け: いいえ\n改変・合成コンテンツ: {m.get('altered_content','いいえ')}\n"
                f"カテゴリ: {m.get('category','映画とアニメ')}\n言語: 日本語\n")
    th0 = m.get("thumbnail", {})
    if th0.get("panel") or th0.get("style") in ("quote", "level"):   # 12/12: kiểu quote cũng phải dựng lại (render.py ghi đè thumbnail.png bằng kiểu cũ)
        vc = voices.cfg()
        if vc.get("engine") == "voicevox" and not voices.engine_ok():
            vc["engine"] = "openjtalk"   # thumbnail chỉ cần khung hình, giọng nháp là đủ
        import director
        src = open(os.path.join(ep_dir, "script.sk"), encoding="utf-8").read()
        extra = ""
        for k in ("thumbnail", "thumbnail_b", "thumbnail_c"):
            v = m.get(k) or {}
            extra += "".join(v.get("panel", [])) + v.get("top", "") + v.get("bottom", "") + v.get("badge", "") + "".join(map(str, (v.get("prop") or []))) + "km/h0123456789"
        R.prepare_glyphs(src + extra)
        scenes = director.parse(src, seed=os.path.basename(ep_dir).split("_")[0])
        made = []
        for v in ("", "b", "c"):
            if v and not m.get("thumbnail_" + v):
                continue
            p_ = thumbnail(ep_dir, m, scenes, v)
            made.append((v or "a", p_))
            px = LAST_MIN_FONT[0] * SMALL_W / R.W
            if px < MIN_FONT_SMALL:
                print(f"⚠ Ảnh bìa {(v or 'a').upper()}: chữ nhỏ nhất chỉ cao ~{px:.1f}px ở cỡ thanh đề xuất ({SMALL_W}x{SMALL_H}) "
                      f"— khó đọc trên điện thoại, nên tăng cỡ chữ hoặc rút chữ")
        _small_sheet(ep_dir, made)
    print(f"Gói đăng YouTube: {yt} + thumbnail.png" + ("".join(f" + thumbnail_{v}.png" for v in ("b", "c") if m.get("thumbnail_" + v))))


if __name__ == "__main__":
    ep = sys.argv[1]
    if not os.path.isdir(ep):
        hit = sorted(glob.glob(os.path.join("series", "episodes", os.path.basename(ep) + "*")))
        if not hit:
            sys.exit(f"Không tìm thấy tập '{ep}'")
        ep = hit[0]
    pack(ep)
