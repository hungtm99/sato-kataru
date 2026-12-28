"""Kiểm tra kịch bản TỰ ĐỘNG trước khi gửi người đánh giá / trước khi render (không cần VOICEVOX, chạy vài giây).

    python engine\\lint.py ep04

Máy bắt hết lỗi "cơ học" để người đánh giá (và token) chỉ dành cho câu chuyện, diễn xuất, cảm xúc.
LỖI  -> phải sửa (lệnh make_episode dừng lại)
CẢNH BÁO -> nên xem; chuyên gia tiếng Nhật quyết định
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import director
import voices

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KANJI_NUM = re.compile(r"[一二三四五六七八九十百千]+(枚|件|円|人)")
SAFE_NAMES = {"佐藤", "部長", "健太"}   # VOICEVOX đọc đúng sẵn
COUNTER_OK = ("一人", "一つ", "一度", "一番", "一言", "一気", "一緒", "一応", "一杯", "一本締め", "一行", "十五年", "三ヶ月",
              "一日", "二人", "一回", "一枚")   # cách viết kanji tự nhiên trong văn nói


def ep_dir_of(arg):
    if os.path.isdir(arg):
        return arg
    hit = sorted(glob.glob(os.path.join(ROOT, "series", "episodes", arg + "*")))
    if not hit:
        sys.exit(f"Không tìm thấy tập {arg}")
    return hit[0]



# --- Luật mở đầu (bài học từ số liệu tập 1, 3/12/2026) ---
HOOK_S = 15.0          # trong 15 giây đầu chỉ có xung đột, không có lời dẫn
TITLE_MAX_S = 35.0     # thẻ tiêu đề không nên để muộn hơn mốc này
CPS = 6.0              # ước lượng: 6 ký tự tiếng Nhật mỗi giây
GAP = 0.6              # khoảng nghỉ trung bình sau mỗi câu


def _secs(text):
    """Ước lượng thời lượng một câu thoại, không cần VOICEVOX."""
    return len(text.replace("/", "")) / CPS + GAP


def _check_hook(scenes):
    """Mở đầu vào thẳng xung đột, không lời dẫn trong 15 giây đầu, tiêu đề không ra muộn."""
    errs, warns, t, first_spoken, titled = [], [], 0.0, None, False
    for sc in scenes:
        for ln in sc["lines"]:
            if ln.get("title_card"):
                if t > TITLE_MAX_S:
                    warns.append(f"mở đầu: thẻ tiêu đề ở giây ~{t:.0f} (>{TITLE_MAX_S:.0f}s) — "
                                 "đoạn móc đang dài, cắt bớt trước khi vào tiêu đề")
                titled = True
                break
            if ln.get("text"):
                if first_spoken is None:
                    first_spoken = ln
                if (ln.get("speaker") or "") == "N" and t < HOOK_S:
                    warns.append(f"mở đầu: lời dẫn của N ở giây ~{t:.0f} — "
                                 f"{HOOK_S:.0f} giây đầu chỉ nên có xung đột, lời dẫn để sau")
                t += _secs(ln["text"])
            else:
                t += ln.get("duration", 1.5)
        if titled:
            break
    if first_spoken is None:
        return errs, warns
    if (first_spoken.get("speaker") or "") == "N":
        errs.append("mở đầu: câu đầu tiên là lời dẫn của N — "
                    "vào thẳng câu thoại xung đột mạnh nhất, lời dẫn để sau")
    if len(first_spoken["text"].replace("/", "")) < 8:
        warns.append("mở đầu: câu đầu quá ngắn để thành câu móc")
    return errs, warns


# --- Nhịp 30 giây đầu (nâng cấp 6/12/2026): người xem quyết định ở nửa phút đầu ---
PACE_S = 30.0          # cửa sổ kiểm tra
LONG_LINE_S = 5.5      # một câu thoại dài hơn mức này trong cửa sổ là chậm
MONO_S = 12.0          # một người nói liền quá lâu trong cửa sổ = độc thoại
MIN_TURNS = 3          # trong cửa sổ phải có ít nhất ngần này lần đổi người nói (có đối đáp)


def _check_pacing(scenes):
    """Cảnh báo nhịp chậm trong 30 giây đầu: câu quá dài, độc thoại dài, thiếu đối đáp."""
    warns, t, last, run, turns = [], 0.0, None, 0.0, 0
    for sc in scenes:
        for ln in sc["lines"]:
            if t >= PACE_S or ln.get("title_card"):
                break
            if ln.get("text"):
                d, spk = _secs(ln["text"]), (ln.get("speaker") or "")
                if d > LONG_LINE_S:
                    warns.append(f"nhịp: câu ở giây ~{t:.0f} dài ~{d:.1f}s (>{LONG_LINE_S}s) — tách bằng '/' hoặc cắt ngắn: "
                                 f"{ln['text'].replace('/', '')[:24]}…")
                if spk == last:
                    run += d
                else:
                    turns += 1 if last is not None else 0
                    run = d
                if run > MONO_S:
                    warns.append(f"nhịp: {spk} nói liền ~{run:.0f}s trong {PACE_S:.0f} giây đầu — chen phản ứng/đối đáp của người khác")
                    run = 0.0
                last = spk
                t += d
            else:
                t += ln.get("duration", 1.5)
        else:
            continue
        break
    if turns < MIN_TURNS and t >= 8:
        warns.append(f"nhịp: {PACE_S:.0f} giây đầu chỉ có {turns} lần đổi người nói (<{MIN_TURNS}) — thiếu đối đáp, dễ nhàm")
    return warns


# ---- quy tắc thêm 13/12/2026: những lỗi đoàn từng phải bắt bằng tay ----
# Tên thương hiệu/công ty/sản phẩm có thật hay lọt vào thoại, chữ trên nền, tiêu đề, thumbnail.
# (Phần 【参考】 của mô tả được phép nêu tên nguồn nên không quét.) Thêm từ mới khi gặp.
BRANDS = ["日経平均", "ソニー", "トヨタ", "ホンダ", "パナソニック", "ケンタッキー", "KFC", "不二家", "明治屋",
          "コカ・コーラ", "コカコーラ", "スタバ", "スターバックス", "マクドナルド", "マック", "セブンイレブン", "ローソン",
          "ファミマ", "ユニクロ", "LINE", "ライン株式会社", "Google", "グーグル", "iPhone", "アイフォン", "Amazon",
          "アマゾン", "楽天", "メルカリ", "NHK", "紅白歌合戦", "SpaceX", "スペースX", "クルードラゴン", "ソユーズ", "NASA",
          "ディズニー", "ジブリ", "ポケモン", "任天堂", "ドコモ", "ソフトバンク", "au", "NTT", "JR東日本", "JR東海"]
_TITLE_STOP = {"アニメ", "レベル", "なるまで", "になるまで", "由来"}


def _brand_hits(text):
    hits = []
    for b in BRANDS:
        if re.fullmatch(r"[A-Za-z]+", b):
            if re.search(r"(?<![A-Za-z])" + re.escape(b) + r"(?![A-Za-z])", text):
                hits.append(b)
        elif b in text:
            hits.append(b)
    return hits


def _thumb_texts(m):
    out = []
    for k in ("thumbnail", "thumbnail_b", "thumbnail_c"):
        v = m.get(k) or {}
        t = "".join(v.get("panel", [])) + v.get("top", "") + v.get("bottom", "")
        if t:
            out.append((k, t))
    if m.get("hook"):
        out.append(("hook", m["hook"].replace("|", "")))
    return out


def _check_extra(ep_dir, src, scenes, narr):
    errs, warns = [], []
    m = {}
    mp = os.path.join(ep_dir, "meta.json")
    if os.path.exists(mp):
        m = json.load(open(mp, encoding="utf-8"))
    # 1) thumbnail/hook lặp TỪ KHOÁ CHÍNH của tiêu đề (cụm kanji/katakana ≥3 chữ), kể cả khi trùng dưới 50%
    t = re.sub(r"【[^】]*】", "", m.get("title", ""))
    keys = {w for w in re.findall(r"[一-鿿々ァ-ヴー]{3,}", t) if w not in _TITLE_STOP}
    for k, tt in _thumb_texts(m):
        dup = sorted(w for w in keys if w in tt)
        if dup:
            warns.append(f"meta: chữ {k} lặp từ khoá tiêu đề {dup} — thumbnail phải nói điều tiêu đề không nói")
    # 1b) Short phải dừng TRƯỚC lời giải để kéo người sang tập dài (28 ngày tới 27/12: 22.000 lượt Short -> 2 lượt tập dài)
    for i, sh in enumerate(m.get("shorts") or [], 1):
        for kk in ("from", "to"):
            nn = lambda t: re.sub(r"[/\n|]", "", t or "")
            if not any(nn(sh.get(kk)) and nn(sh.get(kk)) in nn(l.get("text")) for sc in scenes for l in sc["lines"]):
                errs.append(f"meta: Short {i}: không câu nào chứa '{sh.get(kk)}' ({kk})")
        if not sh.get("cliff"):
            warns.append(f"meta: Short {i} thiếu 'cliff' (câu hỏi bỏ lửng) — 'to' phải dừng trước câu trả lời")
    # 1c) góc kể: tiêu đề chỉ có "làm sao để thành…" không có video nào nổi trội trong ngách (khảo sát 28/12)
    if narr and re.search(r"になるには|になるまでの\d+つのステップ", m.get("title", "")) and not re.search(r"「|→|…|リアル|24時間|裏側", m.get("title", "")):
        warns.append("meta: tiêu đề chỉ nói các bước — thêm cuộc sống thật/hậu trường/cái kết")
    # 2) tên thương hiệu thật: thoại/chữ trên màn hình, tiêu đề, thumbnail, mô tả (trừ phần 【参考】), chữ vẽ trên nền
    body = "\n".join(l.split(":", 1)[1] if ":" in l and not l.lstrip().startswith(("#", "@")) else
                     (l if l.lstrip().startswith("!") else "") for l in src.splitlines())
    desc = m.get("description", "").split("【参考】")[0]
    for where, txt in [("kịch bản", body), ("tiêu đề", m.get("title", "")), ("mô tả", desc),
                       ("thumbnail", " ".join(x for _, x in _thumb_texts(m)))]:
        for b in _brand_hits(txt):
            warns.append(f"{where}: có tên thương hiệu/tổ chức có thật 「{b}」 — đổi sang tên chung (bible cấm)")
    try:
        sign = re.search(r"ZK_SIGN_TEXT[^\n]*", open(director.__file__, encoding="utf-8").read())
        for b in _brand_hits(sign.group(0) if sign else ""):
            warns.append(f"nền zk_: chữ vẽ trên nền có 「{b}」 (ZK_SIGN_TEXT) — đổi chữ trên nền")
    except Exception:
        pass
    if narr:
        # 3) cùng một khung máy ≥3 câu liền trong một cảnh
        for si, sc in enumerate(scenes, 1):
            run, prev = 0, None
            for ln in sc["lines"]:
                if not ln.get("text"):
                    continue
                cam = ln.get("camera") or {}
                key = (str(cam.get("focus", "")).split(":")[0], cam.get("zoom"), bool(cam.get("ots")))
                run = run + 1 if key == prev else 1
                prev = key
                if run == 3:
                    warns.append(f"cảnh {si}: cùng một khung máy 3 câu liền — đổi góc (wide/close/two/ots/push/front)")
        # 4) tỷ lệ câu lời dẫn có cảm xúc giọng (>N cảm_xúc); thấp = đọc đều đều
        nl = [ln for sc in scenes for ln in sc["lines"] if ln.get("text") and ln.get("effect") == "narration_light"]
        if nl:
            share = sum(1 for ln in nl if (ln.get("faces") or {}).get("N")) / len(nl)
            if share < 0.3:
                warns.append(f"lời dẫn: chỉ {share:.0%} câu có cảm xúc giọng (>N worry/deadpan/happy/sad) — nên ≥30%, "
                             "nhất là 15 giây đầu và cao trào")
        # 5) seri 図鑑: 佐藤 không cầm cuốn sổ đen (tư thế hold/idle cũ), kể cả trong thumbnail
        bad = sum(1 for sc in scenes for ln in sc["lines"] if (ln.get("poses") or {}).get("sato") in ("hold", "idle"))
        if bad:
            warns.append(f"佐藤 có {bad} câu ở tư thế hold/idle (cầm sổ) — seri 図鑑 dùng !act/!style (zk_)")
        for k in ("thumbnail", "thumbnail_b", "thumbnail_c"):
            for c in (m.get(k) or {}).get("cast", []):
                if c and c[0] == "sato" and len(c) > 3 and not str(c[3]).startswith("zk_"):
                    warns.append(f"meta {k}: 佐藤 dùng tư thế '{c[3]}' (có sổ) — dùng 'zk_<hành động>|<trang phục>'")
    return errs, warns


def lint(ep_dir):
    errs, warns = [], []
    src_path = os.path.join(ep_dir, "script.sk")
    src = open(src_path, encoding="utf-8").read()
    try:
        scenes = director.parse(src, seed="lint")
    except Exception as e:
        return [f"Không đọc được kịch bản: {e}"], []
    chars = voices.cfg()["characters"]
    reading = voices.cfg().get("reading", {})
    alias = getattr(director, "ALIASES", {})
    names_jp = [k for k in alias if re.search(r"[一-鿿]", k)]
    for no, raw in enumerate(src.splitlines(), 1):
        l = raw.strip()
        if not l or l.startswith(("#", "!", "@")) or ":" not in l:
            continue
        head, text = l.split(":", 1)
        text = text.strip()
        spk = head.split()[0]
        key = alias.get(spk, spk)
        if key not in chars and spk not in chars:
            errs.append(f"dòng {no}: người nói '{spk}' không có trong voices.json")
        for seg in text.split("/"):
            n = len(seg.strip())
            if n > 24:
                warns.append(f"dòng {no}: phụ đề {n} ký tự (>24) — nên tách bằng '/': {seg.strip()}")
        if text.count("「") != text.count("」") or text.count("『") != text.count("』"):
            errs.append(f"dòng {no}: ngoặc 「」/『』 không khớp: {text}")
        if "分か" in text:
            warns.append(f"dòng {no}: dùng 'わかる' (kana) cho thống nhất: {text}")
        for m in KANJI_NUM.finditer(text):
            if m.group(0)[0] != "一" or len(m.group(0)) > 2:
                warns.append(f"dòng {no}: số kanji '{m.group(0)}' — số lượng/giá/giờ nên viết số Ả Rập")
        for nm in names_jp:
            if nm in text and nm not in reading and nm not in SAFE_NAMES:
                warns.append(f"dòng {no}: tên '{nm}' chưa có cách đọc trong voices.json → reading")
        if re.search(r"[０-９]", text):
            warns.append(f"dòng {no}: số toàn góc (０-９) — dùng số thường")
        if re.search(r"[!?]", text):
            warns.append(f"dòng {no}: dấu !/? nửa góc — dùng ！／？")
    meta_p = os.path.join(ep_dir, "meta.json")
    if os.path.exists(meta_p):
        m = json.load(open(meta_p, encoding="utf-8"))
        t = m.get("title", "")
        if not t:
            errs.append("meta: thiếu title")
        elif len(t) > 100:
            errs.append(f"meta: title {len(t)} ký tự (>100)")
        if "【アニメ】" not in t:
            warns.append("meta: title nên kết thúc bằng 【アニメ】 (công thức kênh)")
        if re.search(r"第\d+話|#\d+", t):
            warns.append("meta: title không nên có số tập")
        def bigr(x):
            x = re.sub(r"[\s　、。！？!?「」『』【】・…]", "", x)
            return {x[i:i + 2] for i in range(len(x) - 1)}
        th = m.get("thumbnail", {})
        for nm, var in [("A", th), ("B", dict(th, **m.get("thumbnail_b", {})) if m.get("thumbnail_b") else None)]:
            if var and var.get("panel") and not (nm == "B" and m.get("thumbnail_b", {}).get("control")):
                pb, tb = bigr("".join(var["panel"])), bigr(t.replace("【アニメ】", ""))
                ov = len(pb & tb) / max(1, len(pb))
                if ov > 0.5:
                    warns.append(f"meta: chữ thumbnail {nm} lặp {ov:.0%} tiêu đề — cùng lời hứa nhưng phải dùng chữ khác "
                                 "(câu thoại đắt, cảm xúc, chi tiết gây tò mò)")
        if th.get("panel") and not m.get("thumbnail_b"):
            warns.append('meta: chưa có "thumbnail_b" — nên có bản B để chạy Thử nghiệm A/B trên YouTube')
        qs = m.get("queries", [])
        if len(qs) < 3:
            warns.append('meta: cần 3 "queries" — 3 cụm từ người Nhật sẽ gõ tìm mà video này phải thắng')
        top = t + "\n".join(m.get("description", "").splitlines()[:2])
        for q in qs:
            miss = [w for w in q.split() if w not in top]
            if miss:
                warns.append(f"meta: truy vấn 「{q}」 thiếu {miss} trong tiêu đề + 2 dòng đầu mô tả (chỗ YouTube đọc nhiều nhất)")
        tags = m.get("tags", [])
        if len(tags) > 15:
            warns.append(f"meta: {len(tags)} tag — tag là tín hiệu yếu, 15 là đủ; dồn từ khoá vào tiêu đề + 2 dòng đầu mô tả")
        if len(", ".join(tags)) > 500:
            errs.append("meta: tổng tag > 500 ký tự")
        if len(set(tags)) != len(tags):
            warns.append("meta: tag bị trùng")
        d = m.get("description", "")
        if "{CREDITS}" not in d:
            errs.append("meta: description thiếu {CREDITS} (bắt buộc ghi VOICEVOX)")
        if "{CHAPTERS}" not in d:
            warns.append("meta: description thiếu {CHAPTERS}")
        if re.search(r"[“”]", d):
            warns.append("meta: dùng 「」『』 thay cho ngoặc kép “ ”")
    else:
        errs.append("thiếu meta.json")
    for k, sh in enumerate((json.load(open(meta_p, encoding="utf-8")).get("shorts", []) if os.path.exists(meta_p) else []), 1):
        h = sh.get("hook", "")
        if len(h.split("|")) > 2 or any(len(x) > 9 for x in h.split("|")):
            warns.append(f"Short {k}: câu móc tối đa 2 dòng, mỗi dòng ≤ 9 chữ")
        if not sh.get("x"):
            warns.append(f"Short {k}: thiếu chữ đăng X")
        if not sh.get("title"):
            warns.append(f"Short {k}: thiếu tiêu đề YouTube Shorts")
    narr = any(ln.get("effect") == "narration_light" for sc in scenes for ln in sc["lines"])
    errs_h, warns_h = _check_hook(scenes)
    if narr:   # video toàn lời kể (!narration light): bỏ các quy tắc dành cho phim đối thoại
        errs_h = [e for e in errs_h if "lời dẫn của N" not in e]
        warns_h = [w for w in warns_h if "lời dẫn của N" not in w]
    errs += errs_h; warns += warns_h
    warns += [w for w in _check_pacing(scenes) if not (narr and ("đổi người nói" in w or "nói liền" in w))]
    errs_x, warns_x = _check_extra(ep_dir, src, scenes, narr)
    errs += errs_x; warns += warns_x
    n_lines = sum(1 for sc in scenes for ln in sc["lines"] if ln.get("text"))
    if len(scenes) < 8:
        warns.append(f"chỉ có {len(scenes)} cảnh — tập 12 phút thường cần 15–20 cảnh")
    return errs, warns, len(scenes), n_lines


def main(arg):
    ep_dir = ep_dir_of(arg)
    r = lint(ep_dir)
    errs, warns = r[0], r[1]
    print(f"Kiểm tra kịch bản {os.path.basename(ep_dir)}" + (f": {r[2]} cảnh, {r[3]} câu" if len(r) > 2 else ""))
    for e in errs:
        print("  LỖI      " + e)
    for w in warns:
        print("  CẢNH BÁO " + w)
    print("=> " + ("CHƯA ĐẠT (sửa LỖI rồi chạy lại)" if errs else f"ĐẠT ({len(warns)} cảnh báo)"))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
