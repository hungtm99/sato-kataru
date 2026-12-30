"""Dựng một tập từ kịch bản rút gọn (.sk) hoặc một cảnh (.json) thành video MP4.

Cách dùng:  python render.py episodes/s1e1.sk out/s1e1.mp4
            python render.py episodes/s1e1.sk out/s1e1.mp4 --scenes 2-3   (dựng thử vài cảnh)

Quy trình: kịch bản -> director.py sinh chỉ đạo -> giọng từng dòng (voices.py) ->
mỗi khung hình ghép SVG (bối cảnh + nhân vật + camera + hiệu ứng + phụ đề) ->
PNG -> ffmpeg ghép hình và tiếng -> nối các cảnh thành một tập.
"""
import json, math, os, random, subprocess, sys, shutil, wave
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool

import numpy as np

# Bộ chuyển SVG -> PNG, chọn tự động theo thứ tự nhanh nhất:
#   skia  : skia-python (rất nhanh); chữ đổi thành đường nét vector bằng fontTools
#   cairo : cairosvg (cần thư viện Cairo, thường không có trên Windows)
#   resvg : chậm nhất nhưng luôn chạy được
import re, base64

_TEXT_RE = re.compile(r'<text\b([^>]*)>(.*?)</text>', re.S)
_FONTS = {}
_GLYPHS = {}


def _attr(attrs, name, default=None):
    m = re.search(r'(?<![\w-])' + re.escape(name) + r'="([^"]*)"', attrs)
    return m.group(1) if m else default


def _font(bold):
    """Font Noto Sans CJK JP đi kèm dự án (assets/fonts), giống nhau trên mọi máy."""
    key = "bold" if bold else "regular"
    if key not in _FONTS:
        from fontTools.ttLib import TTFont
        f = TTFont(os.path.join(_ROOT, "assets", "fonts",
                                "NotoSansCJK-Bold.ttc" if bold else "NotoSansCJK-Regular.ttc"), fontNumber=0)
        _FONTS[key] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm, f["hmtx"])
    return _FONTS[key]


_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLYPH_FILE = os.path.join(_ROOT, "build", "glyphs.json")
UPM = 1000   # đơn vị em của Noto Sans CJK


def _glyph(bold, ch_):
    """Nét chữ dạng path. Đọc từ build/glyphs.json (nhỏ, do prepare_glyphs tạo) để mỗi tiến trình vẽ
    không phải nạp cả bộ font CJK 20 MB vào RAM; thiếu chữ nào mới mở font."""
    if not _GLYPHS and os.path.exists(GLYPH_FILE):
        try:
            for key, v in json.load(open(GLYPH_FILE, encoding="utf-8")).items():
                _GLYPHS[(key[0] == "1", key[2:])] = tuple(v)
        except Exception:
            pass
    k = (bold, ch_)
    if k not in _GLYPHS:
        from fontTools.pens.svgPathPen import SVGPathPen
        f, gs, cmap, upm, hmtx = _font(bold)
        g = cmap.get(ord(ch_)) or cmap.get(0x3000 if ord(ch_) > 0x2E80 else 0x20) or ".notdef"
        pen = SVGPathPen(gs)
        gs[g].draw(pen)
        _GLYPHS[k] = (pen.getCommands(), hmtx[g][0])
    return _GLYPHS[k]


def prepare_glyphs(*texts):
    """Trích sẵn nét của mọi chữ có thể xuất hiện (kịch bản + chữ cố định trong code) ra file nhỏ."""
    chars = set(chr(c) for c in range(32, 127))
    for t in texts:
        chars.update(t)
    for f in ("backgrounds.py", "render.py", "chars.py", "director.py"):
        chars.update(open(os.path.join(HERE, f), encoding="utf-8").read())
    chars = {c for c in chars if c.isprintable()}
    old = {}
    if os.path.exists(GLYPH_FILE):
        try:
            old = json.load(open(GLYPH_FILE, encoding="utf-8"))
        except Exception:
            old = {}
    need = [(b, c) for b in (False, True) for c in chars if f"{int(b)}:{c}" not in old]
    if need:
        for b, c in need:
            old[f"{int(b)}:{c}"] = list(_glyph(b, c))
        os.makedirs(os.path.dirname(GLYPH_FILE), exist_ok=True)
        with open(GLYPH_FILE, "w", encoding="utf-8") as fh:
            json.dump(old, fh, ensure_ascii=False)
    _FONTS.clear()


def _unescape(t):
    return t.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&amp;", "&")


_PATH_CACHE = {}


def _text_to_path(m):
    key = m.group(0)
    if key not in _PATH_CACHE:
        if len(_PATH_CACHE) > 4000:
            _PATH_CACHE.clear()
        _PATH_CACHE[key] = _text_to_path_raw(m)
    return _PATH_CACHE[key]


def _text_to_path_raw(m):
    """Đổi <text> thành đường nét vector (để skia vẽ được, nét ở mọi mức zoom)."""
    attrs, content = m.group(1), _unescape(m.group(2))
    bold = _attr(attrs, "font-weight", "normal") in ("bold", "700", "800", "900")
    size = float(_attr(attrs, "font-size", "16"))
    x, y = float(_attr(attrs, "x", "0")), float(_attr(attrs, "y", "0"))
    ls = float(_attr(attrs, "letter-spacing", "0") or 0)
    upm = UPM
    k = size / upm
    parts, adv = [], 0.0
    for ch_ in content:
        d, w = _glyph(bold, ch_)
        if d:
            parts.append(f'<path transform="translate({adv:.1f},0)" d="{d}"/>')
        adv += w + ls / k
    width = adv * k
    anchor = _attr(attrs, "text-anchor", "start")
    x0 = x - (width / 2 if anchor == "middle" else width if anchor == "end" else 0)
    style = " ".join(f'{n}="{_attr(attrs, n)}"' for n in ("fill", "opacity", "stroke",
                                                          "fill-opacity", "transform") if _attr(attrs, n))
    if _attr(attrs, "stroke-width"):   # nét viền nằm trong nhóm đã thu nhỏ theo font -> bù lại
        style += f' stroke-width="{float(_attr(attrs, "stroke-width")) / k:.1f}" stroke-linejoin="round"'
    if "fill=" not in style:
        style += ' fill="#000"'
    return (f'<g {style}><g transform="translate({x0:.1f},{y:.1f}) scale({k:.5f},{-k:.5f})">'
            + "".join(parts) + "</g></g>")


try:
    import skia
    def svg_to_png(svg, path, scale=1.0):
        svg = _TEXT_RE.sub(_text_to_path, svg)
        dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(skia.Data.MakeWithCopy(svg.encode())))
        if dom is None:   # dự phòng: khung lỗi hiếm hoi thì vẽ bằng resvg
            import resvg_py
            with open(path, "wb") as f:
                f.write(bytes(resvg_py.svg_to_bytes(svg_string=svg, zoom=scale)))
            return
        w, h = int(W * scale), int(H * scale)
        surf = skia.Surface(w, h)
        canvas = surf.getCanvas()
        canvas.scale(scale, scale)
        dom.setContainerSize(skia.Size(W, H))
        dom.render(canvas)
        surf.makeImageSnapshot().save(path, skia.kPNG)
    BACKEND = "skia"
except Exception:
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=b'<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"/>')
        def svg_to_png(svg, path, scale=1.0):
            cairosvg.svg2png(bytestring=svg.encode(), write_to=path,
                             output_width=int(W * scale), output_height=int(H * scale))
        BACKEND = "cairosvg"
    except Exception:
        import resvg_py
        def svg_to_png(svg, path, scale=1.0):
            with open(path, "wb") as f:
                f.write(bytes(resvg_py.svg_to_bytes(svg_string=svg, zoom=scale)))
        BACKEND = "resvg"

def svg_to_rgba(svg, scale=1.0):
    """Vẽ SVG ra điểm ảnh RGBA thô (không nén PNG: nhanh hơn ~2 lần, đưa thẳng vào ffmpeg)."""
    if BACKEND == "skia":
        s2 = _TEXT_RE.sub(_text_to_path, svg)
        dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(skia.Data.MakeWithCopy(s2.encode())))
        if dom is not None:
            w, h = int(W * scale), int(H * scale)
            surf = skia.Surface(w, h)
            canvas = surf.getCanvas()
            canvas.clear(skia.ColorBLACK)
            canvas.scale(scale, scale)
            dom.setContainerSize(skia.Size(W, H))
            dom.render(canvas)
            return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()
    import io
    from PIL import Image
    tmp = io.BytesIO()
    p = os.path.join(os.environ.get("TEMP", "/tmp"), f"_f{os.getpid()}.png")
    svg_to_png(svg, p, scale)
    im = Image.open(p).convert("RGBA")
    if im.size != (int(W * scale), int(H * scale)):
        im = im.resize((int(W * scale), int(H * scale)))
    return im.tobytes()


import chars as ch
import backgrounds as bg
import voices

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _find_ffmpeg():
    """ffmpeg trong PATH; nếu không có thì dùng bản đi kèm gói pip imageio-ffmpeg."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("Chưa có ffmpeg. Chạy: python -m pip install imageio-ffmpeg")


FFMPEG = _find_ffmpeg()
W, H, FPS, SR = 1280, 720, 24, 48000
CHAR_SCALE, FEET_Y = 0.98, 696
HEAD_Y = FEET_Y - 420 * CHAR_SCALE
FONT = "'Noto Sans CJK JP', 'Noto Sans JP', 'Yu Gothic', 'Meiryo', sans-serif"


# ================================================================ âm thanh
def _t(sec):
    return np.arange(int(SR * sec)) / SR


def _noise(n, seed=1):
    return np.random.default_rng(seed).normal(0, 1, n)


def se(name):
    """Thư viện hiệu ứng âm thanh tổng hợp. Có file assets/se/<tên>.wav thì dùng file đó."""
    f = os.path.join(ROOT, "assets", "se", f"{name}.wav")
    if os.path.exists(f):
        return load_wav(f)
    if name == "desk_slam":
        t = _t(0.6)
        return (0.6 * _noise(len(t)) * np.exp(-t * 28) + 0.9 * np.sin(2*np.pi*70*t) * np.exp(-t*9)) * 0.9
    if name == "chime":
        return np.concatenate([np.sin(2*np.pi*f*_t(0.45)) * np.exp(-_t(0.45)*3) * 0.35 for f in (784, 659, 523)])
    if name == "phone_ring":
        t = _t(0.4)
        ring = np.sin(2*np.pi*1300*t) * (np.sin(2*np.pi*20*t) > 0) * 0.25
        return np.concatenate([ring, np.zeros(int(SR*0.2)), ring])
    if name == "line_notify":
        return np.concatenate([np.sin(2*np.pi*f*_t(0.12)) * np.exp(-_t(0.12)*10) * 0.4 for f in (1568, 2093)])
    if name == "heartbeat":
        t = _t(0.25)
        beat = np.sin(2*np.pi*55*t) * np.exp(-t*18)
        one = np.concatenate([beat, np.zeros(int(SR*0.12)), beat*0.7, np.zeros(int(SR*0.5))])
        return np.concatenate([one, one]) * 1.2
    if name == "train":
        t = _t(3.0)
        env = np.sin(np.pi * t / 3.0) ** 2
        clack = (np.sin(2*np.pi*3*t) > 0.95) * 0.5
        return (_noise(len(t), 3) * 0.18 + clack * _noise(len(t), 4) * 0.3) * env
    if name == "paper":
        t = _t(0.35)
        return _noise(len(t), 5) * 0.25 * np.exp(-((t - 0.15) / 0.08) ** 2)
    if name == "whoosh":
        t = _t(0.5)
        return _noise(len(t), 6) * 0.3 * np.sin(np.pi * t / 0.5) ** 2
    if name == "impact":
        t = _t(2.5)
        return np.sin(2*np.pi*(48 + 20*np.exp(-t*4))*t) * np.exp(-t*1.6) * 0.9
    if name == "door":
        t = _t(0.5)
        return (_noise(len(t), 7) * np.exp(-t*20) * 0.5 + np.sin(2*np.pi*90*t) * np.exp(-t*12) * 0.6)
    if name == "clink":   # 乾杯: tiếng cụng ly
        t = _t(0.9)
        return sum(np.sin(2*np.pi*f*t) * np.exp(-t*k) for f, k in ((2350, 7), (3120, 9), (4180, 12))) * 0.22
    if name == "izakaya":   # tiếng ồn quán nhậu: lời nói rì rầm + chạm cốc lác đác
        t = _t(3.0)
        mur = np.convolve(_noise(len(t), 8), np.ones(60) / 60, mode="same") * 2.2
        mur *= 0.6 + 0.4 * np.sin(2*np.pi*0.7*t) ** 2
        ping = sum(np.sin(2*np.pi*2600*(t-a)) * np.exp(-np.clip(t-a, 0, None)*14) * (t > a) for a in (0.6, 1.7, 2.4)) * 0.08
        return (mur * 0.5 + ping) * np.sin(np.pi * t / 3.0) ** 0.5
    print(f"[se] chưa có âm '{name}', bỏ qua")
    return np.zeros(1)


def load_wav(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(axis=1)
        return voices._resample(x, w.getframerate())


def bgm(mood, n):
    """Nhạc nền theo cảm xúc. Có file assets/bgm/<mood>.wav (nhạc có giấy phép) thì lặp file đó;
    chưa có thì dùng bản tổng hợp tạm."""
    if mood in (None, "none", "silence"):
        return np.zeros(n, np.float32)
    f = os.path.join(ROOT, "assets", "bgm", f"{mood}.wav")
    if os.path.exists(f):
        x = load_wav(f)
        return np.tile(x, n // len(x) + 1)[:n] * 0.35
    t = np.arange(n) / SR

    def pad(freqs, amp):
        return sum(np.sin(2*np.pi*f*t) for f in freqs) * amp / len(freqs)

    if mood == "tension":
        pulse = 0.5 + 0.5 * np.sin(2*np.pi*0.5*t)
        return pad((55, 82.4, 110.3), 0.12) * (0.6 + 0.4 * pulse)
    if mood == "sad":
        swell = 0.6 + 0.4 * np.sin(2*np.pi*t/8)
        return pad((220, 261.6, 329.6, 110), 0.07) * swell          # La thứ
    if mood == "calm":
        return pad((261.6, 329.6, 392, 130.8), 0.05) * (0.8 + 0.2*np.sin(2*np.pi*t/6))
    if mood == "mystery":
        return pad((146.8, 207.7, 311.1), 0.06) * (0.7 + 0.3*np.sin(2*np.pi*t/5))
    if mood == "comedy":
        notes = (523.3, 659.3, 587.3, 784)
        idx = (t * 4).astype(int) % len(notes)
        ph = (t * 4) % 1
        return np.sin(2*np.pi*np.array(notes)[idx]*t) * np.exp(-ph*8) * 0.08
    if mood == "triumph":
        notes = (261.6, 329.6, 392, 523.3)
        idx = (t * 6).astype(int) % len(notes)
        ph = (t * 6) % 1
        arp = np.sin(2*np.pi*np.array(notes)[idx]*t) * np.exp(-ph*5) * 0.09
        return arp + pad((130.8, 196), 0.06)
    return np.zeros(n, np.float32)


_BAND = {}


def band(mood, n):
    """Nhạc nền cho tập kể chuyện (28/12/2026): vòng 8 ô nhịp có hoà âm, bass, gõ nhẹ — tự soạn, tự tổng hợp (không vướng bản quyền)."""
    if mood in (None, "none", "silence"):
        return np.zeros(n, np.float32)
    P = {  # nhịp độ, hợp âm (nốt MIDI, 1 hợp âm/ô), kiểu rải, trống
        "calm": (82, [(48, 55, 59, 64), (45, 55, 60, 64), (41, 57, 60, 64), (43, 53, 59, 62)], "arp", 0.35),
        "tension": (104, [(45, 57, 60, 64), (45, 57, 60, 65), (41, 57, 60, 65), (40, 56, 59, 64)], "ost", 0.8),
        "mystery": (74, [(38, 57, 62, 65), (46, 58, 62, 65), (43, 58, 62, 67), (45, 57, 61, 67)], "bell", 0.15),
        "sad": (66, [(45, 57, 60, 64), (41, 57, 60, 65), (48, 55, 60, 64), (43, 55, 59, 62)], "arp", 0.0),
        "triumph": (100, [(48, 55, 60, 64), (43, 55, 59, 62), (45, 57, 60, 64), (41, 57, 60, 65)], "arp", 0.9),
        "comedy": (112, [(48, 55, 60, 64), (45, 57, 60, 64), (50, 57, 60, 65), (43, 55, 59, 65)], "pizz", 0.6),
    }.get(mood)
    if P is None:
        return bgm(mood, n)
    if mood not in _BAND:
        bpm, chords, kind, dr = P
        beat = 60.0 / bpm
        N = int(beat * 32 * SR)                       # 8 ô x 4 phách
        y = np.zeros(N + SR * 3, np.float32)
        hz = lambda m: 440 * 2 ** ((m - 69) / 12)

        def put(at, sig):
            i = int(at * SR)
            y[i:i + len(sig)] += sig[: len(y) - i]

        def ep(m, d, a, k=3.0, bright=0.35):         # piano điện: cơ bản + bội âm tắt nhanh
            t = np.arange(int(d * SR)) / SR
            f = hz(m)
            w = np.sin(2*np.pi*f*t) + bright*np.sin(2*np.pi*2*f*t)*np.exp(-t*5) + 0.5*bright*np.sin(2*np.pi*4*f*t)*np.exp(-t*11)
            return (a * w * np.exp(-t*k) * np.minimum(1, t / 0.006) * np.minimum(1, (d - t) / 0.03)).astype(np.float32)

        rng = np.random.default_rng(3)
        for bar in range(8):
            c = chords[bar % 4]
            b0 = bar * 4 * beat
            up = c[1:]
            for q in ((0, 2) if kind != "ost" else (0, 1, 2, 3)):                                     # bass
                put(b0 + q * beat, ep(c[0], beat * (1.9 if kind != "ost" else 0.8), 0.30, 1.6, 0.25))
            if kind == "arp":
                pat = [0, 1, 2, 1, 0, 2, 1, 2] if bar % 2 == 0 else [2, 1, 0, 1, 2, 1, 0, 1]
                for k_, z in enumerate(pat):
                    put(b0 + k_ * beat / 2, ep(up[z] + (12 if (bar >= 4 and k_ in (0, 4)) else 0), 1.6, 0.15 if k_ % 2 else 0.19, 2.6))
                for m in up:
                    put(b0, ep(m, beat * 3.8, 0.06, 0.9, 0.15))
            elif kind == "ost":
                for k_ in range(8):
                    put(b0 + k_ * beat / 2, ep(up[0 if k_ % 3 else 2], 0.35, 0.13, 9, 0.5))
                for m in up:
                    put(b0, ep(m, beat * 3.8, 0.06, 0.7, 0.1))
            elif kind == "bell":
                for q, z in ((0, 2), (1.5, 1), (2.5, 0)):
                    put(b0 + q * beat, ep(up[z] + 12, 2.6, 0.12, 1.8, 0.6))
                for m in up:
                    put(b0, ep(m, beat * 3.9, 0.07, 0.6, 0.08))
            else:
                for q, z in ((0, 0), (0.5, 1), (1.5, 2), (2, 1), (3, 2), (3.5, 0)):
                    put(b0 + q * beat, ep(up[z] + 12, 0.3, 0.16, 14, 0.5))
            if dr:
                for q in range(4):
                    if q % 2 == 0:
                        t = np.arange(int(0.22 * SR)) / SR
                        put(b0 + q * beat, (0.34 * dr * np.sin(2*np.pi*(46*t + 5*(1-np.exp(-t*30)))) * np.exp(-t*17)).astype(np.float32))
                    for h in (0, 0.5):
                        t = np.arange(int(0.05 * SR)) / SR
                        nz = np.diff(rng.normal(0, 1, len(t) + 1))
                        put(b0 + (q + h) * beat, (0.022 * dr * (1.0 if h else 0.6) * nz * np.exp(-t*90)).astype(np.float32))
        tail = y[N:].copy()
        y = y[:N]
        y[: len(tail)] += tail                        # đuôi vòng trước gối lên đầu vòng sau: nối không hẫng
        d = int(0.19 * SR)                            # vang ngắn cho đỡ khô
        y = y + 0.22 * np.roll(y, d) + 0.10 * np.roll(y, 2 * d + 311)
        _BAND[mood] = (y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * 0.040).astype(np.float32)
    x = _BAND[mood]
    return np.tile(x, n // len(x) + 1)[:n]


# ================================================================ dòng thời gian
def build_timeline(script):
    lines, t, events = [], 0.0, []
    pace = voices.cfg().get("pace", {})
    for k, ln in enumerate(script["lines"]):
        item = dict(ln)
        if ln.get("text") and ln.get("speaker"):
            face = ln.get("faces", {}).get(ln["speaker"], "normal")
            light = ln.get("effect") == "narration_light" and voices.cfg().get("narration", {}).get("flow")
            if light:
                v = voices.narrate(ln["text"], face, ln.get("quote_by"), ln.get("quote_face"))
            else:
                v = voices.synth(ln["text"], ln["speaker"], face, ln.get("whisper", False))
            if ln.get("phone"):
                v = _phone_filter(v)
            item["voice"] = v
            gap = pace.get("gap_end", 0.7) if ln["text"].rstrip().endswith(("…", "。", "？", "！")) else pace.get("gap_mid", 0.5)
            if light:      # nhịp kể: câu nối câu nhanh; sau câu thoại hoặc dấu "…" thì để ngấm lâu hơn
                nv = voices.cfg()["narration"]
                tx = ln["text"].rstrip()
                gap = nv.get("gap_quote", 0.45) if tx.endswith(("」", "…", "？")) else nv.get("gap", 0.28)
                if len(tx) <= 14:                     # câu chốt ngắn: để người nghe ngấm
                    gap += 0.15
                if ln is script["lines"][-1]:         # hết đoạn/cảnh: nghỉ như lật trang
                    gap += nv.get("gap_scene", 0.35)
                nxt = script["lines"][k + 1].get("text", "") if k + 1 < len(script["lines"]) else ""
                if nxt.startswith(("でも", "だから", "しかも", "それが")):   # câu sau nối ý: vào nhanh hơn
                    gap *= 0.8
                gap *= 0.88 + 0.24 * ((sum(map(ord, tx)) % 97) / 96)      # không câu nào nghỉ y hệt câu nào
            hit = any(n in ("desk_slam", "impact") for n in ln.get("se_list", []) + [ln.get("se")])
            voff = 0.35 if hit else 0.12          # đập bàn / impact: để tiếng động vang xong rồi mới nói
            item["voff"] = voff
            dur = len(v) / SR + gap + (voff - 0.12)
            events.append((t + voff, v, "voice"))
        else:
            dur = ln.get("duration", 1.5)
            if ln.get("title_card"):
                dur = pace.get("title", dur)
            elif ln.get("show"):
                dur *= pace.get("show_scale", 1.0)
                if ln["show"]["kind"] == "doc":             # đủ thời gian để đọc hết thẻ (~11 chữ/giây + 1 giây tìm mắt)
                    dur = max(dur, min(7.5, 1.0 + sum(len(x) for x in ln["show"]["args"]) / 11))
            elif ln.get("caption"):
                dur = pace.get("caption", dur)
            elif ln.get("move"):
                dur = pace.get("move", dur)
            elif ln.get("faces") or ln.get("fx"):          # !react
                dur = pace.get("react", dur)
            elif ln.get("se") and not ln.get("text"):       # !se đứng riêng
                dur = pace.get("se_only", dur)
            else:                                            # !pause
                dur *= pace.get("pause_scale", 1.0)
        for name in ln.get("se_list", []) + ([ln["se"]] if ln.get("se") else []):
            events.append((t, se(name), "se"))
        if ln.get("title_card"):
            events.append((t, se("impact"), "se"))
        item["start"], item["dur"] = t, dur
        lines.append(item)
        t += dur
    return lines, t, events


def _phone_filter(x):
    """Giọng qua điện thoại: cắt bass/treble đơn giản."""
    y = x - np.convolve(x, np.ones(40) / 40, mode="same")       # bỏ tần thấp
    return np.convolve(y, np.ones(4) / 4, mode="same") * 1.3      # làm mờ tần cao


def mix_audio(lines, total, events, out_wav):
    n = int(total * SR) + SR
    music = np.zeros(n, np.float32)
    # nhạc nền theo từng đoạn mood, chuyển mượt 0,6 giây
    segs, cur, start = [], None, 0.0
    for ln in lines:
        m = "none" if ln.get("title_card") else ln.get("bgm", "tension")
        if m != cur:
            if cur is not None:
                segs.append((cur, start, ln["start"]))
            cur, start = m, ln["start"]
    segs.append((cur, start, total + 1))
    fade = int(SR * 0.6)
    use_band = voices.cfg().get("narration", {}).get("band") and any(l.get("effect") == "narration_light" for l in lines)
    for mood, a, b in segs:
        i, j = int(a * SR), min(n, int(b * SR) + fade)
        x = (band(mood, j - i) if use_band else bgm(mood, j - i)).astype(np.float32)
        env = np.ones(j - i, np.float32)
        k = min(fade, len(env) // 2)
        if k:
            env[:k] = np.linspace(0, 1, k); env[-k:] = np.linspace(1, 0, k)
        music[i:j] += x * env
    voice = np.zeros(n, np.float32)
    sfx = np.zeros(n, np.float32)
    for start, sig, kind in events:
        i = int(start * SR)
        tgt = voice if kind == "voice" else sfx
        seg = sig[: max(0, n - i)]
        tgt[i:i + len(seg)] += seg
    # tiếng động làm từ nhiễu trắng: lọc bớt tần rất cao (>~10 kHz) -> bớt chói, không vọt đỉnh khi mã hoá AAC
    sfx = np.convolve(sfx, np.ones(4, np.float32) / 4, mode="same").astype(np.float32)
    # hạ nhạc khi có người nói (ducking): vào nhanh 100 ms, nhả chậm ~400 ms để nhạc không "bơm" ở chỗ ngắt hơi
    env = np.convolve(np.abs(voice), np.ones(SR // 10) / (SR // 10), mode="same")
    hop = SR // 100
    e = np.clip(env[::hop] * 40, 0, 1)
    rel = np.exp(-1 / 40.0)                       # hằng số nhả 0,4 s (100 mẫu/giây)
    for k in range(1, len(e)):
        e[k] = max(e[k], e[k - 1] * rel)
    e = np.repeat(e, hop)[:n]
    if len(e) < n:
        e = np.pad(e, (0, n - len(e)), mode="edge")
    duck = 1 - 0.7 * e
    mix = music * duck + voice + sfx
    # giới hạn mềm cố định (không chuẩn hoá theo từng cảnh) -> độ to đều giữa các cảnh
    a = np.abs(mix)
    knee = 0.8
    mix = np.where(a <= knee, mix, np.sign(mix) * (knee + 0.19 * np.tanh((a - knee) / 0.19)))
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


# ================================================================ tiện ích hình
def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def blink_state(name, t):
    rng = random.Random(name)
    s = rng.uniform(0.5, 2.5)
    while s < t + 1:
        if 0 <= t - s < 0.18:
            k = (t - s) / 0.18
            return "closed" if 0.33 < k < 0.66 else "half"
        s += rng.uniform(3, 6)
    return "open"


def mouth_state(voice, local_t, whisper):
    i = int((local_t - 0.12) * SR)   # (lệch tiếng được xử lý ở chỗ gọi qua "voff")
    if voice is None or i < 0 or i >= len(voice):
        return 0.0
    win = voice[i:i + int(SR / FPS)]
    rms = float(np.sqrt(np.mean(win ** 2))) if len(win) else 0
    peak = 0.07 if whisper else 0.16
    return max(0.0, min(1.0, (rms - peak * 0.15) / peak))


def wrap(text, n=24):
    """Ngắt dòng phụ đề: chia đều, không để dấu câu đứng đầu dòng (禁則処理)."""
    NO_START = "。、！？…」）ー!?"
    out = []
    for para in text.split("\n"):
        k = max(1, math.ceil(len(para) / n))
        w = math.ceil(len(para) / k)
        lines, i = [], 0
        while i < len(para):
            j = min(len(para), i + w)
            while j < len(para) and para[j] in NO_START:
                j += 1
            while i + 1 < j < len(para) and para[j].isdigit() and para[j - 1].isdigit():   # không cắt đôi con số (24日)
                j -= 1
            lines.append(para[i:j]); i = j
        out.extend(lines or [""])
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def positions(script, ln):
    """Vị trí x của các nhân vật đang có mặt trong dòng này."""
    if "pos" in ln:
        return dict(ln["pos"])
    return {n: v["x"] for n, v in script["cast"].items()}


LIFT = 26   # lời kể: nâng nhân vật lên một chút để tay không nằm dưới phụ đề


def camera_target(script, ln):
    cam = ln.get("camera", {})
    focus = cam.get("focus", "wide")
    pos = positions(script, ln)
    if focus.startswith("two:"):
        a, b = focus[4:].split(":")
        if a in pos and b in pos:
            return (pos[a] + pos[b]) / 2, HEAD_Y + 20 + LIFT * bool(ln.get("effect") == "narration_light"), float(cam.get("zoom", 1.15))
    if focus == "wide" or focus not in pos:
        return 640.0, 360.0, 1.0
    z = float(cam.get("zoom", 1.4))
    x = float(pos[focus])
    other = cam.get("ots")
    if other in pos:   # góc qua vai: đẩy người nói sang phía đối diện người nghe
        x += (-1 if pos[other] > pos[focus] else 1) * -150 / z
    return x, HEAD_Y + 55 + LIFT * bool(ln.get("effect") == "narration_light"), z          # nhắm thấp hơn mặt một chút để thấy cả tay và cử chỉ


def facing_value(ln, pos, name):
    """-1 quay trái, 0 nhìn thẳng, 1 quay phải (theo người được nhìn)."""
    tgt = ln.get("look", {}).get(name, "front")
    if tgt == "front" or tgt not in pos or name not in pos or pos[tgt] == pos[name]:
        return 0.0
    return 1.0 if pos[tgt] > pos[name] else -1.0


def clamp_cam(fx, fy, z):
    hw, hh = 640 / z, 360 / z
    return min(max(fx, hw), W - hw), min(max(fy, hh), H - hh)


# ================================================================ lớp phủ màn hình
def speed_lines(seed):
    rng = random.Random(seed)
    parts = []
    for i in range(70):
        a = i / 70 * 2 * math.pi + rng.uniform(-0.03, 0.03)
        r0 = rng.uniform(330, 420); w = rng.uniform(0.006, 0.02)
        x0, y0 = 640 + math.cos(a) * r0, 360 + math.sin(a) * r0 * 0.75
        x1, y1 = 640 + math.cos(a - w) * 1200, 360 + math.sin(a - w) * 900
        x2, y2 = 640 + math.cos(a + w) * 1200, 360 + math.sin(a + w) * 900
        parts.append(f'<path d="M{x0:.0f},{y0:.0f} L{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f} Z" fill="#111" opacity="0.85"/>')
    return "".join(parts)


def speaker_info(sp):
    c = ch.CAST.get(sp)
    if c:
        return c["name_jp"].split()[0], c["accent"]
    return "ナレーション" if sp == "N" else sp, "#555"


def inner_voice(ln, appear):
    """Tiếng lòng: câu thoại bọc trong （…） -> nền tím, chữ to giữa khung, nhân vật vẫn thấy phía sau."""
    lines = wrap(ln["text"].strip("（）()"), 14)
    op = ease(appear / 0.2)
    size = 64 if len(lines) == 1 else 54
    y0 = 200 - (len(lines) - 1) * size * 0.6
    lines = [("（" if i == 0 else "") + l + ("）" if i == len(lines) - 1 else "") for i, l in enumerate(lines)]
    body = "".join(
        f'<text x="640" y="{y0 + i*size*1.25:.0f}" text-anchor="middle" font-family="{FONT}" font-size="{size}" '
        f'font-weight="900" fill="#fff" stroke="#2a0f3d" stroke-width="10">{esc(l)}</text>'
        f'<text x="640" y="{y0 + i*size*1.25:.0f}" text-anchor="middle" font-family="{FONT}" font-size="{size}" '
        f'font-weight="900" fill="#fff">{esc(l)}</text>' for i, l in enumerate(lines))
    return (f'<g opacity="{op:.2f}"><rect width="{W}" height="{H}" fill="url(#inner)"/>{body}</g>')


def is_inner(ln):
    t = (ln.get("text") or "").strip()
    return ln.get("speaker") not in (None, "N") and t.startswith("（") and t.endswith("）")


def subtitle(ln, appear):
    sp = ln.get("speaker")
    if not sp or not ln.get("text") or ln.get("effect") == "narration_dark" or ln.get("show") or is_inner(ln):
        return ""
    name, color = speaker_info(sp)
    if ln.get("whisper"):
        name += "（小声）"
    if ln.get("phone"):
        name += "（電話）"
    lines = wrap(voices.clean(ln["text"]) if "（" in ln["text"] else ln["text"])
    box_h = 40 + 46 * len(lines)
    y0 = min(560, 700 - box_h)            # phụ đề dài thì đẩy lên, không tràn mép dưới
    op = ease(appear / 0.15)
    if ln.get("effect") == "narration_light":      # 31/12/2026: lời kể dùng hộp gọn, không nhãn tên, sát mép dưới -> thấy tay và cử chỉ
        n = max(len(l) for l in lines)
        bw = min(1000, 36 * n + 84); bh = 22 + 43 * len(lines); by = 706 - bh
        return (f'<g opacity="{op:.2f}"><rect x="{640-bw/2:.0f}" y="{by}" width="{bw}" height="{bh}" rx="16" fill="white" opacity="0.88" '
                f'stroke="{color}" stroke-width="4"/>' + "".join(
                    f'<text x="640" y="{by + 43 + i*43}" text-anchor="middle" font-family="{FONT}" font-size="34" font-weight="bold" '
                    f'fill="#1b1b1f">{esc(l)}</text>' for i, l in enumerate(lines)) + '</g>')
    txt = "".join(
        f'<text x="640" y="{y0 + 58 + i*46}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="34" font-weight="bold" fill="{"#555" if ln.get("whisper") else "#1b1b1f"}">{esc(l)}</text>'
        for i, l in enumerate(lines))
    return (f'<g opacity="{op:.2f}">'
            f'<rect x="150" y="{y0}" width="980" height="{box_h}" rx="18" fill="white" opacity="0.86" '
            f'stroke="{color}" stroke-width="6"/>'
            f'<rect x="170" y="{y0-26}" width="{40+32*len(name)}" height="48" rx="12" fill="{color}"/>'
            f'<text x="190" y="{y0+8}" font-family="{FONT}" font-size="28" font-weight="bold" '
            f'fill="white">{esc(name)}</text>' + txt + '</g>')


def narration(ln, appear):
    lines = wrap(ln["text"], 30)
    op = ease(appear / 0.6)
    return (f'<rect width="{W}" height="{H}" fill="#000" opacity="{0.45*op:.2f}"/>'
            f'<rect y="480" width="{W}" height="240" fill="#000" opacity="{0.45*op:.2f}"/>' + "".join(
                f'<text x="640" y="{590 + i*56 - 28*(len(lines)-1)}" text-anchor="middle" font-family="{FONT}" '
                f'font-size="38" fill="white" opacity="{op:.2f}">{esc(l)}</text>' for i, l in enumerate(lines)))


def title_card(ln, local):
    a, b, c = (ln["title_card"] + ["", "", ""])[:3]
    o1, o2, o3 = (ease((local - d) / 0.5) for d in (0.0, 0.5, 1.0))
    bar = ease(local / 0.6) * 520
    return (f'<rect width="{W}" height="{H}" fill="#0d0d12"/>'
            f'<rect x="{640-bar/2:.0f}" y="372" width="{bar:.0f}" height="4" fill="#c8202b"/>'
            f'<text x="640" y="250" text-anchor="middle" font-family="{FONT}" font-size="40" '
            f'fill="#cfcfd6" letter-spacing="12" opacity="{o1:.2f}">{esc(a)}</text>'
            f'<text x="640" y="345" text-anchor="middle" font-family="{FONT}" font-size="54" '
            f'font-weight="bold" fill="#c8202b" opacity="{o2:.2f}">{esc(b)}</text>'
            f'<text x="640" y="470" text-anchor="middle" font-family="{FONT}" font-size="80" '
            f'font-weight="900" fill="white" opacity="{o3:.2f}">{esc(c)}</text>')


def caption(ln, local):
    op = ease(local / 0.25) * (1 - ease((local - ln["dur"] + 0.25) / 0.25))
    cw = 60 + 40 * len(ln["caption"])
    return (f'<g opacity="{op:.2f}"><rect x="0" y="60" width="{cw}" height="70" fill="#111" opacity="0.8"/>'
            f'<rect x="{cw}" y="60" width="8" height="70" fill="#c8202b"/>'
            f'<text x="36" y="108" font-family="{FONT}" font-size="36" font-weight="bold" '
            f'fill="white">{esc(ln["caption"])}</text></g>')


def show_overlay(ln, local):
    """Hình minh hoạ riêng của tập: tin nhắn LINE, thuộc tính file, giấy tờ, ảnh hồi tưởng."""
    kind, args = ln["show"]["kind"], ln["show"]["args"]
    k = ease(local / 0.35)
    dim = f'<rect width="{W}" height="{H}" fill="#000" opacity="{0.45*k:.2f}"/>'
    dy = (1 - k) * 200
    if kind == "line":
        sender, msg = (args + ["", ""])[:2]
        mine = sender.startswith("送信>")
        head = sender.split(">", 1)[1] if mine else sender
        lines = wrap(msg, 10)
        bh = 28 + 36 * len(lines)
        bx = 535 if mine else 546
        body = "".join(f'<text x="{bx+14}" y="{326+i*36}" font-family="{FONT}" font-size="23" fill="#1b1b1f">'
                       f'{esc(l)}</text>' for i, l in enumerate(lines))
        bubble = (f'<rect x="{bx}" y="290" width="255" height="{bh}" rx="18" fill="#8de07a"/>' + body +
                  f'<text x="{bx-8}" y="{290+bh-6}" text-anchor="end" font-family="{FONT}" font-size="16" fill="#2a3550">既読</text>'
                  if mine else
                  f'<circle cx="514" cy="300" r="26" fill="#f4b6c8" stroke="white" stroke-width="3"/>'
                  f'<rect x="{bx}" y="290" width="245" height="{bh}" rx="18" fill="white"/>' + body)
        return (dim + f'<g transform="translate(0,{dy:.0f})">'
                f'<rect x="460" y="90" width="360" height="600" rx="40" fill="#1b1b1f"/>'
                f'<rect x="476" y="130" width="328" height="530" rx="8" fill="#8cabd9"/>'
                f'<rect x="476" y="130" width="328" height="56" fill="#28344a"/>'
                f'<text x="640" y="168" text-anchor="middle" font-family="{FONT}" font-size="24" fill="white">{esc(head)}</text>'
                + bubble + '</g>')
    if kind == "post":
        acct, msg, note = (args + ["", "", ""])[:3]
        lines = wrap(msg, 17)
        body = "".join(f'<text x="420" y="{300+i*40}" font-family="{FONT}" font-size="27" fill="#1b1b1f">{esc(l)}</text>'
                       for i, l in enumerate(lines))
        h = 200 + 40 * len(lines)
        return (dim + f'<g transform="translate(0,{dy:.0f})">'
                f'<rect x="380" y="150" width="520" height="{h}" rx="22" fill="#fff" stroke="#c9ced6" stroke-width="3"/>'
                f'<circle cx="430" cy="205" r="26" fill="#2fbfae"/>'
                f'<text x="470" y="215" font-family="{FONT}" font-size="26" font-weight="bold" fill="#1b1b1f">{esc(acct)}</text>'
                f'<rect x="770" y="185" width="100" height="36" rx="18" fill="#eef0f3"/>'
                f'<text x="820" y="211" text-anchor="middle" font-family="{FONT}" font-size="20" fill="#667">下書き</text>'
                + body +
                f'<text x="420" y="{150+h-30}" font-family="{FONT}" font-size="20" fill="#7a8290">{esc(note)}</text></g>')
    if kind == "props":
        fname, author, created, editor = (re.sub(r"^(ファイル名|作成者|作成日時?|最終更新者)[：:]", "", a)
                                          for a in (args + ["", "", "", ""])[:4])
        rows = [("ファイル名", fname, False), ("作成者", author, True), ("作成日時", created, True),
                ("最終更新者", editor, False)]
        body = "".join(
            f'<text x="330" y="{290+i*62}" font-family="{FONT}" font-size="26" fill="#444">{esc(a)}</text>'
            f'<text x="520" y="{290+i*62}" font-family="{FONT}" font-size="26" font-weight="bold" fill="#1b1b1f">{esc(b)}</text>'
            + (f'<rect x="510" y="{256+i*62}" width="440" height="46" fill="none" stroke="#e0242c" stroke-width="5" '
               f'rx="6" opacity="{ease((local-0.8)/0.3):.2f}"/>' if hi else "")
            for i, (a, b, hi) in enumerate(rows))
        return (dim + f'<g transform="translate(0,{dy:.0f})">'
                f'<rect x="300" y="160" width="680" height="380" rx="8" fill="#f3f3f3" stroke="#555" stroke-width="3"/>'
                f'<rect x="300" y="160" width="680" height="50" rx="8" fill="#2b5797"/>'
                f'<text x="324" y="194" font-family="{FONT}" font-size="24" fill="white">プロパティ ― 詳細</text>'
                + body + '</g>')
    if kind == "doc":
        title, *items = args
        # chỉ giấy tờ nội bộ cần duyệt mới có dấu 承認 (không đóng lên email, kết quả thi, danh sách câu hỏi…)
        stamp = (any(k in title for k in ("申請", "お知らせ"))
                 and not any(t.strip().endswith(("？", "?")) for t in items))
        fs = min(26, int(470 / max(1, max(len(t) for t in items) if items else 1)))
        si = next((i for i, t in enumerate(items) if "承認" in t or "確認印" in t), len(items) - 1)
        op = f'{ease((local-0.9)/0.2):.2f}'
        body = "".join((f'<text x="390" y="{300+i*60}" font-family="{FONT}" font-size="{fs+4}" font-weight="bold" fill="#c8202b">{esc(t[1:])}</text>'
                        if t.startswith("★") else
                        f'<text x="390" y="{300+i*60}" font-family="{FONT}" font-size="{fs}" fill="#333">{esc(t)}</text>')
                       for i, t in enumerate(items))   # dòng bắt đầu bằng ★ = điểm mấu chốt, tô đỏ đậm
        sline = items[si] if items else ""
        sname = sline.replace("　", " ").split(" ")[-1] if ("承認" in sline or "確認印" in sline) else ""
        stxt = sname if 1 <= len(sname) <= 3 else "承認"   # dấu mang tên người duyệt (vd. 権田)
        if stamp and items:   # một con dấu 承認 duy nhất, ở dòng duyệt (hoặc cuối giấy), không đè chữ
            sy = 300 + si * 60 + 52
            body += (f'<circle cx="850" cy="{sy}" r="30" fill="none" stroke="#c8202b" stroke-width="4" opacity="{op}"/>'
                     f'<text x="850" y="{sy+8}" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="bold" '
                     f'fill="#c8202b" opacity="{op}">{esc(stxt)}</text>')
        return (dim + f'<g transform="translate(0,{dy:.0f}) rotate(-2 640 360)">'
                f'<rect x="360" y="140" width="560" height="460" fill="#fdfdf8" stroke="#999" stroke-width="2"/>'
                f'<text x="640" y="210" text-anchor="middle" font-family="{FONT}" font-size="{min(34, int(500 / max(1, len(title))))}" font-weight="bold" '
                f'fill="#1b1b1f">{esc(title)}</text><path d="M400,236 L880,236" stroke="#999" stroke-width="2"/>'
                + body + '</g>')
    if kind == "photo":
        label = args[0] if args else ""
        if "手帳" in label:      # cuốn sổ đen mở ra, chữ viết tay
            art = ('<rect x="440" y="170" width="400" height="290" rx="10" fill="#1a1a1a"/>'
                   '<rect x="456" y="184" width="180" height="262" fill="#fbf8ef"/><rect x="644" y="184" width="180" height="262" fill="#fbf8ef"/>'
                   + "".join(f'<text x="{x}" y="{216 + i*36}" font-family="{FONT}" font-size="{26 if len(t) <= 6 else 21}" font-weight="bold" fill="#2a2a7a">{esc(t)}</text>'
                             for x, col in ((468, label.split("｜")[-1].split("・")[:7]), (656, [])) for i, t in enumerate(col))
                   + '<path d="M656,214 q30,-6 60,0 t60,0 M656,248 q30,-6 60,0 t60,0 M656,282 q30,-6 60,0 t60,0" '
                     'stroke="#3a3a8a" stroke-width="3" fill="none"/>'
                   + '<rect x="826" y="300" width="26" height="8" fill="#e0a526"/>')
        elif "機械" in label or "練り" in label:   # máy trộn nhân cũ trong xưởng: chân máy, nồi tròn, cánh khuấy, bánh răng, bảng tên
            art = ('<rect x="420" y="150" width="440" height="330" fill="#cdb58c"/>'
                   '<rect x="420" y="430" width="440" height="50" fill="#9c8662"/>'
                   '<rect x="500" y="390" width="40" height="50" fill="#3d4448"/><rect x="740" y="390" width="40" height="50" fill="#3d4448"/>'
                   '<path d="M520,300 L760,300 L735,395 Q640,420 545,395 Z" fill="#a7b2b5" stroke="#3d4448" stroke-width="5"/>'
                   '<ellipse cx="640" cy="300" rx="120" ry="24" fill="#5b3a2a" stroke="#3d4448" stroke-width="5"/>'
                   '<rect x="630" y="190" width="20" height="110" fill="#6b7377" stroke="#3d4448" stroke-width="4"/>'
                   '<path d="M600,292 L680,300 M640,280 L640,310" stroke="#3d4448" stroke-width="6"/>'
                   '<rect x="560" y="170" width="160" height="40" rx="6" fill="#7d8a8f" stroke="#3d4448" stroke-width="5"/>'
                   '<circle cx="790" cy="230" r="34" fill="none" stroke="#3d4448" stroke-width="8" stroke-dasharray="10 7"/>'
                   '<circle cx="790" cy="230" r="10" fill="#3d4448"/>'
                   '<rect x="590" y="345" width="100" height="30" rx="4" fill="#e9dcae" stroke="#3d4448" stroke-width="3"/>'
                   f'<text x="640" y="368" text-anchor="middle" font-family="{FONT}" font-size="20" font-weight="bold" fill="#3d4448">ゲンさん</text>')
        else:
            art = ('<rect x="420" y="150" width="440" height="330" fill="#d9c29a"/>'
                   '<circle cx="640" cy="300" r="80" fill="#b89a6a"/>')
        return (dim + f'<g transform="translate(0,{dy:.0f}) rotate(3 640 360)">'
                f'<rect x="390" y="120" width="500" height="460" fill="#f6efe0"/>{art}'
                + "".join(f'<text x="640" y="{536 + i*28}" text-anchor="middle" font-family="{FONT}" font-size="23" fill="#5a4428">{esc(l)}</text>'
                          for i, l in enumerate(label.split("｜")[:1 if "手帳" in label else 2]))
                + f'<rect x="390" y="120" width="500" height="460" fill="#704214" opacity="0.10"/></g>')
    return ""


# ================================================================ dựng 1 khung hình
GESTURE_POSE = {"point": "point", "explain": "talk", "fist": "fist", "hand_chest": "hold",
                "head_scratch": "scratch", "bow": "bow", "arms_crossed": "arms_crossed", "phone": "phone",
                "cup": "cup", "shrug": "shrug", "hips": "hips", "facepalm": "facepalm", "hold": "hold",
                "beer": "beer", "oolong": "oolong",
                "bottle": "bottle", "envelope": "envelope", "tel": "tel"}


SCENE_IDLE = {"izakaya": {"gonda": "beer", "kurokawa": "beer", "sato": "oolong", "shiraishi": "oolong"}}   # 居酒屋: ai cũng cầm cốc của mình
_BG_NOW = [""]


def _idle(name):
    return SCENE_IDLE.get(_BG_NOW[0], {}).get(name) or ch.CAST[name].get("idle_pose", "idle")


def _pose(name, base, gesture, speaking, local, ln, t):
    """Tư thế: cử chỉ chỉ định > tư thế cảnh > đang nói thì vung tay > tư thế quen của nhân vật."""
    if str(base).startswith("zk_"):   # seri 出世図鑑: hành động cả cảnh (chars_zukan.py vẽ)
        if gesture and local < ln["dur"] - 0.25:
            return f"zk_g:{GESTURE_POSE.get(gesture, 'talk')}|{base}"
        return base
    if gesture:
        hold = local < ln["dur"] - 0.25
        return GESTURE_POSE.get(gesture, "talk") if hold else _idle(name)
    if base in ("arms_crossed", "phone", "cup", "hips", "beer", "oolong"):
        return base
    if speaking:
        # đổi tay theo nhịp câu nói cho đỡ cứng: lúc vung tay, lúc về tư thế quen
        return "talk" if int(local / 1.6) % 2 == 0 else _idle(name)
    return _idle(name)


def frame_svg(script, lines, t):
    li = max(i for i, l in enumerate(lines) if l["start"] <= t) if t >= 0 else 0
    ln = lines[li]
    local = t - ln["start"]
    if ln.get("title_card"):
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{title_card(ln, local)}</svg>'

    cast = script["cast"]
    state = {n: dict(face="normal", pose=v.get("pose", "stand"), fx=[]) for n, v in cast.items()}
    for prev in lines[: li + 1]:
        for n, f in prev.get("faces", {}).items():
            if n in state:
                state[n]["face"] = f
    for n, p in ln.get("poses", {}).items():
        if n in state:
            state[n]["pose"] = p
    for n, fx in ln.get("fx", {}).items():
        if n in state:
            state[n]["fx"] = fx

    tx, ty, tz = camera_target(script, ln)
    cam = ln.get("camera", {})
    tz += cam.get("slow_push", 0) * local
    if li > 0 and not lines[li - 1].get("title_card") and not cam.get("cut"):
        p = lines[li - 1]
        px, py, pz = camera_target(script, p)
        pz += p.get("camera", {}).get("slow_push", 0) * p["dur"]
        k = ease(local / 0.35)
        tx, ty, tz = px + (tx - px) * k, py + (ty - py) * k, pz + (tz - pz) * k
    tx, ty = clamp_cam(tx, ty, tz)
    shake = cam.get("shake", 0) * 22 * math.exp(-local * 5)
    rng = random.Random(int(t * FPS))
    sx, sy = rng.uniform(-shake, shake), rng.uniform(-shake, shake)

    bg_name, bg_time = script.get("background", "meeting_room"), script.get("time", "day")
    _BG_NOW[0] = bg_name
    world = [getattr(bg, bg_name, bg.meeting_room)(bg_time)]
    sp = ln.get("speaker")
    pos = positions(script, ln)
    prev = lines[li - 1] if li > 0 and not lines[li - 1].get("title_card") else None
    prev_pos = positions(script, prev) if prev else pos
    ots = cam.get("ots") if cam.get("ots") in pos else None
    for name in sorted(pos, key=lambda n: 0 if n == sp else -1):
        if name not in state or name == ots:
            continue
        s = state[name]
        x = pos[name]
        walk = 0.0
        # quay đầu mượt 0,25 giây từ hướng cũ sang hướng mới
        f_now = facing_value(ln, pos, name)
        f_old = facing_value(prev, prev_pos, name) if prev and name in prev_pos else f_now
        turn = f_old + (f_now - f_old) * ease(local / 0.25)
        mv = ln.get("move", {}).get(name)
        if mv:   # bước vào / bỏ đi
            k = ease(local / (ln["dur"] * 0.9))
            x = mv[0] + (mv[1] - mv[0]) * k
            turn = 1.0 if mv[1] > mv[0] else -1.0
            walk = -abs(math.sin(local * 9)) * 8 if k < 1 else 0
        speaking = sp == name and not ln.get("phone")
        mo = mouth_state(ln.get("voice"), local - (ln.get("voff", 0.12) - 0.12), ln.get("whisper")) if speaking and not is_inner(ln) else 0.0
        g = ln.get("gesture", {}).get(name)
        pose = _pose(name, s["pose"], g, speaking, local, ln, t)
        if mv:
            pose = "walk"
        bob = 2.2 * math.sin(2 * math.pi * t / 3.2 + sum(map(ord, name)) % 7)          # thở
        if speaking and local < 0.25:
            bob -= 9 * math.sin(local / 0.25 * math.pi)                               # nhấn khi bắt đầu nói
        look = ln.get("look", {}).get(sp) if sp else None
        if not speaking and sp and (look == name or ln.get("look", {}).get(name) == sp):
            nod = 0.4 < local < 1.3 and s["face"] not in ("angry", "shock")              # người nghe gật đầu
            bob += 5 * math.sin((local - 0.4) * 2 * math.pi / 0.45) if nod else 0
        if s["face"] == "shock" and ln.get("faces", {}).get(name) == "shock" and local < 0.3:
            bob -= 22 * math.sin(local / 0.3 * math.pi)                               # giật mình bật lên
        if s["face"] == "angry" and speaking:
            x += 2.5 * math.sin(t * 60)                                                # run vì giận
        fxs = list(s["fx"])
        sc = CHAR_SCALE * (1.02 if speaking else 1.0)
        world.append(f'<g transform="translate({x:.1f},{FEET_Y + walk:.1f}) scale({sc:.3f})">'
                     + ch.draw(name, face=s["face"], turn=turn, pose=pose, mouth_open=mo,
                               blink=blink_state(name, t) != "open", fx=fxs, walk_phase=local * 9, bob=bob)
                     + '</g>')
    fg = getattr(bg, bg_name + "_fg", None)
    if fg:
        world.append(fg(bg_time))

    view = (f'<g transform="translate({640+sx:.1f},{360+sy:.1f}) scale({tz:.3f}) '
            f'translate({-tx:.1f},{-ty:.1f})">' + "".join(world) + '</g>')

    overlay = ""
    if ots and sp in pos:
        left = pos[ots] < pos[sp]
        ox = 120 if left else 1160
        breath = math.sin(2 * math.pi * t / 3)
        overlay += (f'<g transform="translate({ox + sx:.0f},{1040 + sy:.0f}) scale(1.55)">'
                    + ch.draw_back(ots) + '</g>')
    eff = ln.get("effect")
    if eff == "speed_lines":
        overlay += speed_lines(li * 7 + int(local * 8))
    if eff == "dark_vignette":
        overlay += f'<rect width="{W}" height="{H}" fill="url(#vig)" opacity="{ease(local/0.5):.2f}"/>'
    if eff == "flash":
        overlay += f'<rect width="{W}" height="{H}" fill="white" opacity="{0.8*(1-ease(local/0.3)):.2f}"/>'
    if ln.get("show"):
        overlay += show_overlay(ln, local)
    if eff == "narration_dark":
        overlay += narration(ln, local)
    if ln.get("caption"):
        overlay += caption(ln, local)
    if is_inner(ln):
        overlay += inner_voice(ln, local)
    overlay += subtitle(ln, local)
    if ln.get("se") == "desk_slam" and local < 0.12:
        overlay += f'<rect width="{W}" height="{H}" fill="white" opacity="{0.7*(1-local/0.12):.2f}"/>'
    defs = ('<defs><radialGradient id="inner" cx="50%" cy="40%" r="75%"><stop offset="0%" stop-color="#5b2a86" '
            'stop-opacity="0.55"/><stop offset="100%" stop-color="#1c0b2b" stop-opacity="0.9"/></radialGradient>'
            '<radialGradient id="vig" cx="50%" cy="45%" r="70%">'
            '<stop offset="45%" stop-color="#000" stop-opacity="0"/>'
            '<stop offset="100%" stop-color="#000" stop-opacity="0.85"/></radialGradient></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{defs}'
            f'<rect width="{W}" height="{H}" fill="#222"/>{view}{overlay}</svg>')


_G = {}
# final: 1920x1080 cho YouTube | hq: 2560x1440 (YouTube cấp codec VP9/bitrate cao hơn -> nét hơn
# cả khi người xem chọn 1080p) | preview: bản nháp nhanh 640x360
QUALITY = {"final":   dict(scale=1.5, fps=24, crf="18", preset="medium", tune="animation"),
           "hq":      dict(scale=2.0, fps=24, crf="18", preset="medium", tune="animation"),
           "preview": dict(scale=0.5, fps=12, crf="28", preset="ultrafast", tune=None)}


def _init(script, lines, q):
    _G["script"], _G["lines"], _G["q"] = script, lines, q


def _render(i):
    q = _G["q"]
    return svg_to_rgba(frame_svg(_G["script"], _G["lines"], i / q["fps"]), q["scale"])


def _free_ram_mb():
    try:
        if os.name == "nt":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + \
                           [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tf", "af", "tv", "av", "ae")]
            m = MS(); m.len = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ap // 2**20
        return os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") // 2**20
    except Exception:
        return 4096


def _workers():
    """Số tiến trình vẽ: không quá số nhân CPU, mỗi tiến trình chừa khoảng 350 MB RAM."""
    env = os.environ.get("RENDER_WORKERS")
    if env:
        return max(1, int(env))
    free = _free_ram_mb()
    if free < 2200:
        return 0          # RAM ít: vẽ ngay trong tiến trình chính (chậm hơn nhưng không bị Windows giết tiến trình con)
    return max(1, min(os.cpu_count() or 2, (free - 1200) // 450))


def render_scene(script, out, workdir="build", quality="final", timeline=None):
    """Dựng phần HÌNH của một cảnh (mp4 không tiếng). Tiếng được trộn riêng cho cả tập ở render_episode."""
    q = QUALITY[quality]
    lines, total, events = timeline or build_timeline(script)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    n = scene_frames(total, quality)
    w, h = int(W * q["scale"]), int(H * q["scale"])
    workers = _workers()
    while True:
        enc = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                                "-s", f"{w}x{h}", "-framerate", str(q["fps"]), "-i", "-",
                                "-c:v", "libx264", "-preset", q["preset"], "-crf", q["crf"],
                                *(["-tune", q["tune"]] if q["tune"] else []),
                                "-g", str(q["fps"] * 2), "-bf", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                                "-color_primaries", "bt709", "-color_trc", "bt709", "-an", out + ".tmp.mp4"],
                               stdin=subprocess.PIPE)
        try:
            with ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(script, lines, q)) as ex:
                from collections import deque
                pend, nxt = deque(), 0
                ahead = workers * 3                      # tối đa vài khung chờ ghi -> RAM ổn định
                while nxt < n or pend:
                    while nxt < n and len(pend) < ahead:
                        pend.append(ex.submit(_render, nxt)); nxt += 1
                    enc.stdin.write(pend.popleft().result())
            enc.stdin.close()
            if enc.wait() != 0:
                raise RuntimeError("ffmpeg lỗi khi mã hoá cảnh")
            break
        except BrokenProcessPool:
            enc.kill(); enc.wait()
            if workers == 1:
                raise
            workers = max(1, workers // 2)   # thường do thiếu RAM: dựng lại cảnh với ít tiến trình hơn
            print(f"    (một tiến trình vẽ bị dừng, dựng lại cảnh với {workers} tiến trình)", flush=True)
    os.replace(out + ".tmp.mp4", out)
    return n


def scene_frames(total, quality):
    return max(1, int(total * QUALITY[quality]["fps"]))


def _timing_sig(lines, total):
    """Dấu vân tay của nhịp + giọng trong cảnh: khẩu hình phụ thuộc file giọng, nên giọng đổi thì cảnh đó dựng lại."""
    import hashlib
    h = hashlib.sha1(f"{total:.4f}".encode())
    for ln in lines:
        h.update(f"{ln['start']:.4f}|{ln['dur']:.4f}|{ln.get('voff',0)}".encode())
        v = ln.get("voice")
        if v is not None:
            h.update(np.asarray(v, np.float16).tobytes())
    return h.hexdigest()


AUDIO_FUNCS = {"se", "load_wav", "bgm", "_phone_filter", "mix_audio", "render_episode", "write_upload_pack",
               "_code_fingerprint", "_timing_sig", "_loudnorm_mux", "_measure_lufs", "_master", "_limit", "_free_ram_mb", "_workers"}
AUDIO_EXT = (".wav", ".mp3", ".ogg", ".flac", ".htsvoice")


def _code_fingerprint():
    """Dấu vân tay của phần HÌNH: code vẽ + ảnh. Sửa giọng, từ điển đọc, nhạc, trộn tiếng, độ to
    KHÔNG làm cảnh hết hạn (những thứ đó chỉ đổi file giọng -> _timing_sig lo, hoặc trộn lại rất nhanh)."""
    import hashlib, glob, ast
    h = hashlib.sha1(b"v2")
    for f in ["chars.py", "backgrounds.py", "motion.py", "living.py"]:
        with open(os.path.join(HERE, f), "rb") as fh:
            h.update(fh.read())
    src = open(os.path.join(HERE, "render.py"), encoding="utf-8").read()
    for node in ast.parse(src).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in AUDIO_FUNCS:
            continue
        h.update((ast.get_source_segment(src, node) or "").encode())
    for f in sorted(glob.glob(os.path.join(ROOT, "assets", "**", "*"), recursive=True)):
        if os.path.isfile(f) and not f.lower().endswith(AUDIO_EXT):
            h.update(f"{os.path.relpath(f, ROOT)}:{os.path.getsize(f)}:{int(os.path.getmtime(f))}".encode())
    return h.hexdigest()


def _measure_lufs(wav):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", wav, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    return float(m["input_i"]), float(m["input_tp"])


def _limit(x, ceiling, hop=48, look=4, release=0.08):
    """Bộ giới hạn đỉnh có nhìn trước (look-ahead): hạ ÂM LƯỢNG mượt quanh chỗ quá đỉnh, không bẻ méo dạng sóng."""
    n = len(x)
    nb = -(-n // hop)
    a = np.abs(np.pad(x, (0, nb * hop - n))).reshape(nb, hop).max(axis=1)
    need = np.minimum(1.0, ceiling / np.maximum(a, 1e-9))
    g = need.copy()
    for k in range(1, look + 1):                      # nhìn trước/sau vài ms: giảm trước khi đỉnh tới
        g[:-k] = np.minimum(g[:-k], need[k:]); g[k:] = np.minimum(g[k:], need[:-k])
    rel = np.exp(-hop / (SR * release))
    for k in range(1, nb):                            # nhả chậm, không "bơm"
        g[k] = min(g[k], 1 - (1 - g[k - 1]) * rel) if g[k] > g[k - 1] else g[k]
    gs = np.interp(np.arange(n), np.arange(nb) * hop + hop / 2, g)
    return x * gs


def _master(x, wav, target=-14.0, tp_max=-1.0):
    """Chuẩn độ to cả tập về ~-14 LUFS: đo -> tăng/giảm -> giới hạn đỉnh mượt -> đo lại (tối đa 4 lượt).
    Ghi ra wav, trả về (LUFS, true peak) của bản cuối."""
    def write(y):
        with wave.open(wav, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    g, ceil = 1.0, 0.75
    write(x)
    lufs, tp = _measure_lufs(wav)
    for _ in range(4):
        if abs(lufs - target) < 0.5 and tp <= tp_max:
            break
        g *= 10 ** ((target - lufs) / 20)
        if tp > tp_max and abs(lufs - target) < 0.5:
            ceil *= 10 ** ((tp_max - tp - 0.3) / 20)
        write(_limit(x * g, ceil))
        lufs, tp = _measure_lufs(wav)
    return lufs, tp


def _loudnorm_mux(video, wav, out):
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                    "-movflags", "+faststart", "-shortest", out], check=True)


def render_episode(ep_dir, quality="final", scene_range=None, draft_voice=False, adopt_last=False):
    """Dựng một tập: series/episodes/<tập>/script.sk -> series/episodes/<tập>/output/."""
    import hashlib
    src = os.path.join(ep_dir, "script.sk")
    ep = os.path.basename(os.path.normpath(ep_dir)).split("_")[0]
    outdir = os.path.join(ep_dir, "output")
    os.makedirs(outdir, exist_ok=True)
    os.makedirs("build/cache", exist_ok=True)
    vc = voices.cfg()
    if vc.get("engine") == "voicevox" and not voices.engine_ok():
        if draft_voice or quality == "preview":
            print("!! Không thấy VOICEVOX đang chạy -> dùng giọng nháp openjtalk (chỉ để xem thử).", flush=True)
            vc["engine"] = "openjtalk"
        else:
            print("\n[DỪNG] Chưa thấy VOICEVOX đang chạy (http://127.0.0.1:50021).\n"
                  "  Mở ứng dụng VOICEVOX, đợi nó khởi động xong rồi chạy lại.\n"
                  "  Chưa cài: chạy install_voicevox.bat.\n", flush=True)
            sys.exit(3)
    print(f"Tập: {ep} | bộ chuyển hình: {BACKEND} | chất lượng: {quality} | giọng: {vc.get('engine')}", flush=True)
    import director
    scenes = director.parse(open(src, encoding="utf-8").read(), seed=ep)
    idx = list(range(len(scenes)))
    if scene_range:
        a, _, b = scene_range.partition("-")
        idx = list(range(int(a) - 1, int(b or a)))
    fp = _code_fingerprint()
    prepare_glyphs(open(src, encoding="utf-8").read())
    _w = _workers()
    print(f"Tiến trình vẽ song song: {_w or 'không (RAM ít, vẽ tuần tự)'} (RAM trống {_free_ram_mb()} MB)", flush=True)
    if _free_ram_mb() < 3000:
        print("  Gợi ý: tắt Chrome/Claude/ứng dụng khác để có thêm RAM -> render nhanh hơn nhiều.", flush=True)
    fps = QUALITY[quality]["fps"]
    adopt = []
    if adopt_last and os.path.exists("build/concat.txt"):
        # NÂNG CẤP MỘT LẦN: lấy lại HÌNH của lần render trước (cache kiểu cũ) để khỏi vẽ lại 2 tiếng.
        # Chỉ dùng khi kịch bản và code vẽ không đổi kể từ lần render đó.
        adopt = [l.strip()[6:-1] for l in open("build/concat.txt", encoding="utf-8") if l.strip().startswith("file '")]
        if len(adopt) != len(scenes):
            print(f"!! build/concat.txt có {len(adopt)} cảnh, tập này có {len(scenes)} cảnh -> không dùng lại được", flush=True)
            adopt = []
    parts, total, chapters, reused, used, audio = [], 0.0, [], 0, set(), []
    os.makedirs("build/scene_audio", exist_ok=True)
    for i in idx:
        sc = scenes[i]
        voices._USED.clear()
        tl = build_timeline(sc)                       # giọng lấy từ bộ nhớ từng câu -> nhanh
        lines, dur_s, events = tl
        used |= set(voices._USED)
        sig = _timing_sig(lines, dur_s)
        key = hashlib.sha1((fp + quality + sig + json.dumps(sc, sort_keys=True, ensure_ascii=False, default=str)).encode()).hexdigest()[:16]
        seg = f"build/cache/v2_{key}.mp4"
        if not os.path.exists(seg) and adopt and os.path.exists(adopt[i]):
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", adopt[i], "-map", "0:v", "-c", "copy", seg + ".tmp.mp4"], check=True)
            r = subprocess.run([FFMPEG, "-hide_banner", "-i", seg + ".tmp.mp4", "-map", "0:v", "-f", "null", "-"],
                               capture_output=True, text=True)
            fr = re.findall(r"frame=\s*(\d+)", r.stderr)
            if fr and abs(int(fr[-1]) - scene_frames(dur_s, quality)) <= 1:
                os.replace(seg + ".tmp.mp4", seg)
            else:   # nhịp đã khác lần trước -> vẽ lại cảnh này cho chắc
                os.remove(seg + ".tmp.mp4")
        if os.path.exists(seg):
            reused += 1; status = "dùng lại hình"
            n = scene_frames(dur_s, quality)
        else:
            import scene_io   # dựng hình an toàn khi thiếu RAM (file riêng: không làm hết hạn cache hình)
            n = scene_io.render_scene_safe(sc, seg, quality=quality, timeline=tl)
            status = "đã dựng hình"
        # tiếng của cảnh: trộn lại mỗi lần (vài giây), cắt đúng bằng độ dài hình để không lệch tiếng
        wav = f"build/scene_audio/{i:03d}.wav"
        mix_audio(lines, dur_s, events, wav)
        a_ = load_wav(wav)
        need = int(round(n * SR / fps))
        a_ = a_[:need] if len(a_) >= need else np.pad(a_, (0, need - len(a_)))
        audio.append(a_)
        chapters.append((total, sc.get("chapter")))
        total += n / fps
        parts.append(seg)
        print(f"  cảnh {i+1}/{len(scenes)} {status} (tổng {total/60:.1f} phút)", flush=True)
    suffix = {"final": "1080p", "hq": "1440p", "preview": "preview"}[quality]
    out = os.path.join(outdir, f"{ep}_{suffix}.mp4")
    with open("build/concat.txt", "w") as f:
        f.writelines(f"file '{os.path.abspath(p).replace(os.sep, '/')}'\n" for p in parts)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "build/concat.txt",
                    "-c", "copy", "build/video_only.mp4"], check=True)
    full = np.concatenate(audio) if audio else np.zeros(SR, np.float32)
    lufs, tp = _master(full, "build/audio.wav")       # cả tập một dải tiếng liền -> không có tiếng "tách" ở chỗ nối cảnh
    print(f"Độ to: {lufs:.1f} LUFS, đỉnh {tp:.1f} dBTP", flush=True)
    _loudnorm_mux("build/video_only.mp4", "build/audio.wav", out)
    voices._USED.clear(); voices._USED.update(used)
    chap = "\n".join(f"{int(s_//60)}:{int(s_%60):02d} {name}" for s_, name in chapters if name)
    if quality != "preview" and not scene_range:   # bản nháp / dựng vài cảnh: không ghi đè gói đăng
        write_upload_pack(ep_dir, ep, chap, voices.credits(), scenes)
    print(f"\nOK {out}  {total/60:.1f} phút  {len(parts)} cảnh ({reused} cảnh dùng lại từ cache)")
    print(f"Gói đăng YouTube: {os.path.join(outdir, 'youtube.txt')} + thumbnail.png")


def write_upload_pack(ep_dir, ep, chapters, credits, scenes):
    """output/youtube.txt (tiêu đề, mô tả có mốc chương + ghi nguồn giọng, tag) và output/thumbnail.png."""
    mp = os.path.join(ep_dir, "meta.json")
    if not os.path.exists(mp):
        return
    m = json.load(open(mp, encoding="utf-8"))
    desc = m.get("description", "").replace("{CHAPTERS}", chapters).replace("{CREDITS}", credits)
    with open(os.path.join(ep_dir, "output", "youtube.txt"), "w", encoding="utf-8") as f:
        f.write(f"【タイトル】\n{m.get('title','')}\n\n【説明】\n{desc}\n\n【タグ】\n{', '.join(m.get('tags', []))}\n\n"
                f"【設定】\n子ども向け: いいえ\n改変・合成コンテンツ: {m.get('altered_content','いいえ')}\n"
                f"カテゴリ: {m.get('category','映画とアニメ')}\n言語: 日本語\n")
    th = m.get("thumbnail")
    if th:
        sc = scenes[min(int(th.get("scene", 1)) - 1, len(scenes) - 1)]
        lines, total, _ = build_timeline(sc)
        if th.get("find"):   # chọn dòng theo nội dung câu thoại
            j = next((k for k, l in enumerate(lines) if th["find"] in (l.get("text") or "")), 0)
        else:
            j = min(int(th.get("line", 1)) - 1, len(lines) - 1)
        if th.get("wide") or th.get("two"):
            cam = {"focus": "wide"} if th.get("wide") else {"focus": "two:" + ":".join(th["two"]), "zoom": th.get("zoom", 1.7)}
            lines = [dict(l, camera=cam) if k in (j, j - 1) else l for k, l in enumerate(lines)]
        svg = frame_svg(sc, lines, min(total - 0.05, lines[j]["start"] + th.get("offset", 0.8)))
        svg = re.sub(r'<g opacity="[\d.]+"><rect x="150".*?</g>(?=</svg>)', "", svg, flags=re.S)  # bỏ phụ đề

        def big(txt, y, color, size):
            if not txt:
                return ""
            size = min(size, int(1200 / max(1, len(txt))))
            a = f'x="640" y="{y}" font-size="{size}" font-weight="bold" text-anchor="middle"'
            return (f'<text {a} fill="#111" stroke="#111" stroke-width="{size//6}">{esc(txt)}</text>'
                    f'<text {a} fill="{color}">{esc(txt)}</text>')
        over = big(th.get("top", ""), 140, "#ffe14d", 118) + big(th.get("bottom", ""), 680, "#ffffff", 96)
        svg_to_png(svg.replace("</svg>", over + "</svg>"), os.path.join(ep_dir, "output", "thumbnail.png"), 1.0)


# lớp diễn xuất (31/12/2026): engine/motion.py. Tắt bằng SAKURA_ACTING=0
import motion
motion.install(sys.modules[__name__])
import living   # nền chuyển động: engine/living.py. Tắt bằng SAKURA_LIVING=0
living.install(sys.modules[__name__])


if __name__ == "__main__":
    args = sys.argv[1:]
    rng_arg = args[args.index("--scenes") + 1] if "--scenes" in args else None
    quality = "preview" if "--preview" in args else "hq" if "--hq" in args else "final"
    ep_dir = args[0]
    if not os.path.isdir(ep_dir):   # cho phép gõ tắt: ep01 -> series/episodes/ep01_...
        import glob
        hit = sorted(glob.glob(os.path.join("series", "episodes", os.path.basename(ep_dir) + "*")))
        if not hit:
            sys.exit(f"Không tìm thấy tập '{ep_dir}' trong series/episodes")
        ep_dir = hit[0]
    render_episode(ep_dir, quality, rng_arg, draft_voice="--draft-voice" in args, adopt_last="--adopt-last" in args)
