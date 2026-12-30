"""Giọng nói theo cấu hình (voices.json).

engine = "openjtalk": giọng HTS mở có sẵn trong assets/voices (offline, chất lượng nháp).
engine = "voicevox":  gọi VOICEVOX Engine (cổng 50021) hoặc AivisSpeech Engine (cổng 10101)
                      đang chạy trên máy. Chỉ cần ghi TÊN giọng trong voices.json, ví dụ
                      "voicevox": {"name": "青山龍星"}. Code tự tìm ID và tự chọn sắc thái
                      (giận/buồn/vui/thì thầm) theo cảm xúc của từng câu.

Lệnh:
  python voices.py --list               liệt kê giọng + sắc thái của engine đang chạy
  python voices.py --demo               tạo file nghe thử cho từng nhân vật vào out/voice_demo/
  python voices.py --demo takahashi     chỉ một nhân vật
"""
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 48000
_CFG = None
_SPEAKERS = None
_USED = set()          # giọng VOICEVOX đã dùng, để ghi nguồn

# từ khoá tên sắc thái (style) -> cảm xúc trong kịch bản
STYLE_HINTS = {
    "angry": ["怒", "おこ", "ツンギレ", "ツンツン", "熱血", "不機嫌", "激", "イラ"],
    "sad": ["悲", "かなしみ", "びえーん", "泣", "しょんぼり", "落"],
    "happy": ["喜", "わーい", "あまあま", "楽", "嬉", "ハイテンション", "上機嫌"],
    "whisper": ["ささやき", "ヒソヒソ", "囁", "ないしょ"],
    "worry": ["びくびく", "不安", "弱", "ヘロヘロ"],
    "neutral": ["ノーマル", "ふつう", "通常", "normal"],
}
FACE_TO_STYLE = {"angry": "angry", "sad": "sad", "fake_sad": "sad", "worry": "worry",
                 "happy": "happy", "smirk": "smirk", "shock": "neutral", "normal": "neutral", "deadpan": "neutral"}
STYLE_HINTS["smirk"] = ["セクシー", "クール", "しっとり"]


def cfg():
    global _CFG
    if _CFG is None:
        with open(os.path.join(HERE, "voices.json"), encoding="utf-8") as f:
            _CFG = json.load(f)
    return _CFG


def clean(text):
    s = text.strip()
    if s.startswith("（") and s.endswith("）") and s.count("（") == 1:
        s = s[1:-1]                              # cả câu là tiếng lòng: vẫn đọc
    t = re.sub(r"（[^）]*）", "", s)             # bỏ chỉ dẫn sân khấu （小声で）
    t = re.sub(r"[「」『』]", "", t)                # ngoặc chỉ để đọc phụ đề; đưa vào TTS sẽ thành chỗ ngắt hơi lạ
    for k, v in sorted(cfg().get("reading", {}).items(), key=lambda kv: -len(kv[0])):  # từ dài khớp trước
        t = t.replace(k, v)
    t = t.replace("\u200b", "")
    return t.replace("\n", "、").strip() or "…"


def _resample(x, sr_from, sr_to=SR):
    if sr_from == sr_to:
        return x.astype(np.float32)
    n = int(len(x) * sr_to / sr_from)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


# ------------------------------------------------------------------ openjtalk (nháp, offline)
def _openjtalk(text, p, style, tweak):
    import pyopenjtalk
    from pyopenjtalk.htsengine import HTSEngine
    m = cfg()["models"][p["model"]]
    path = m.get(style if style in m else "neutral", m["neutral"]) if isinstance(m, dict) else m
    eng = HTSEngine(os.path.join(ROOT, path).encode())
    k = p.get("formant", 1.0)
    eng.set_speed(p.get("speed", 1.0) * tweak.get("speed", 1.0) / k)
    eng.add_half_tone(p.get("half_tone", 0) + tweak.get("half_tone", 0) - 12 * np.log2(k))
    x = eng.synthesize(pyopenjtalk.extract_fullcontext(text)).astype(np.float32) / 32768.0
    sr = eng.get_sampling_frequency()
    if k != 1.0:
        x = np.interp(np.linspace(0, len(x) - 1, int(len(x) / k)), np.arange(len(x)), x).astype(np.float32)
    return _resample(x, sr)


# ------------------------------------------------------------------ VOICEVOX / AivisSpeech
def _url():
    return cfg()["voicevox_url"].rstrip("/")


def speakers():
    global _SPEAKERS
    if _SPEAKERS is None:
        with urllib.request.urlopen(_url() + "/speakers", timeout=5) as r:
            _SPEAKERS = json.load(r)
    return _SPEAKERS


# ------------------------------------------------------------------ AivisSpeech (31/12/2026)
# Giọng có "engine": "aivis" trong voices.json đi qua cổng 10101. AivisSpeech bỏ qua độ dài từng âm và pauseLength,
# nên chỗ nghỉ giữa câu do ta tự chèn: tách theo 。！？… rồi nối bằng khoảng lặng không đều nhau.
_AIVIS = None


def _aivis_url():
    return cfg().get("aivis_url", "http://127.0.0.1:10101").rstrip("/")


def aivis_speakers():
    global _AIVIS
    if _AIVIS is None:
        with urllib.request.urlopen(_aivis_url() + "/speakers", timeout=60) as r:
            _AIVIS = json.load(r)
    return _AIVIS


OPT = {}


def _aivis_part(text, sid, vv, tweak, rnd):
    text = OPT.get("lead", "") + text
    q = urllib.parse.urlencode({"text": text, "speaker": sid})
    with urllib.request.urlopen(urllib.request.Request(f"{_aivis_url()}/audio_query?{q}", method="POST"), timeout=120) as r:
        query = json.load(r)
    query["speedScale"] = vv.get("speedScale", 1.0) * tweak.get("speed", 1.0) * rnd.uniform(0.98, 1.02)
    query["intonationScale"] = vv.get("intonationScale", 1.0)      # với AivisSpeech: độ mạnh của sắc thái
    query["tempoDynamicsScale"] = vv.get("tempoDynamicsScale", 1.0)
    query["pitchScale"] = 0.0                                       # khác 0 là giảm chất lượng tiếng
    query["prePhonemeLength"], query["postPhonemeLength"] = 0.02, 0.05
    if OPT.get("lead"):                                             # đệm một nhịp lấy hơi ở đầu để phụ âm đầu không bị nuốt
        query["prePhonemeLength"] = 0.1
    query["outputSamplingRate"], query["outputStereo"] = SR, False
    req = urllib.request.Request(f"{_aivis_url()}/synthesis?speaker={sid}", data=json.dumps(query).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        wav = r.read()
    with wave.open(io.BytesIO(wav)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(axis=1)
        return _resample(x, w.getframerate())


def _aivis(text, vv, want, tweak):
    import random
    rnd = random.Random(text)
    sp = next((s for s in aivis_speakers() if s["name"] == vv["name"]), None)
    if sp is None:
        raise ValueError(f"AivisSpeech chưa cài giọng '{vv['name']}'")
    names = {st["name"]: st["id"] for st in sp["styles"]}
    sid = names.get(vv.get("styles", {}).get(want), sp["styles"][0]["id"])
    if OPT.get("whole") or vv.get("whole"):      # đo 31/12: đọc nguyên đoạn rõ và liền mạch hơn tách câu (trừ fumifumi)
        return _aivis_part(text, sid, vv, tweak, rnd)
    parts = [p for p in re.findall(r"[^。！？…]+[。！？…]*", text) if re.search(r"[぀-ヿ一-鿿A-Za-z0-9]", p)] or [text]
    out = []
    for i, p in enumerate(parts):
        out.append(_trim(_aivis_part(p.strip("、 "), sid, vv, tweak, rnd), 0.012, 0.04))
        if i < len(parts) - 1:
            gap = 0.62 if "…" in p else 0.48 if re.search("[？！]", p) else 0.40
            out.append(np.zeros(int(SR * gap * rnd.uniform(0.88, 1.15)), np.float32))
    return np.concatenate(out)


def _resolve_style(vv, want):
    """Tìm style ID theo tên giọng + cảm xúc. Có thể ghi đè bằng "styles": {"angry": "ツンツン"}."""
    if isinstance(vv.get("speaker"), int):
        return vv["speaker"], vv.get("name", f"id{vv['speaker']}")
    name = vv["name"]
    sp = next((s for s in speakers() if s["name"] == name), None)
    if sp is None:
        raise ValueError(f"Không thấy giọng '{name}' trong engine. Xem: python voices.py --list")
    styles = sp["styles"]
    override = vv.get("styles", {}).get(want)
    if override:
        for st in styles:
            if st["name"] == override:
                return st["id"], name
    for hint in STYLE_HINTS.get(want, []) + (STYLE_HINTS["neutral"] if want == "smirk" else []):
        for st in styles:
            if hint in st["name"]:
                return st["id"], name
    return styles[0]["id"], name               # không có sắc thái phù hợp: dùng giọng thường


CONJ = ("でも", "そして", "ところが", "だから", "ただし", "では", "ちなみに", "それでも", "しかも", "つまり", "すると", "まず", "次に")


def _human_timing(query, text, rnd):
    """Ngắt nghỉ như người Nhật kể chuyện: nghỉ dài/ngắn theo loại dấu câu (không đều nhau), kéo nhẹ âm cuối trước chỗ nghỉ."""
    marks = [m for m in re.finditer(r"[、。？！…　 ]+", text.strip())]
    marks = [m for m in marks if m.start() > 0 and m.end() < len(text.strip())]
    ph = query.get("accent_phrases", [])
    paus = [i for i, a in enumerate(ph) if a.get("pause_mora")]
    sp = query["speedScale"]
    if len(marks) == len(paus):
        query["pauseLengthScale"] = 1.0
        prev = 0
        for m, i in zip(marks, paus):
            before, mk = text.strip()[prev:m.start()], m.group(0)
            prev = m.end()
            if "…" in mk: d = 0.75
            elif "？" in mk or "！" in mk: d = 0.60
            elif "。" in mk: d = 0.52
            elif before in CONJ: d = 0.17            # でも、… chỉ hẫng rất ngắn
            elif len(before) <= 5: d = 0.20          # liệt kê, cụm ngắn
            else: d = 0.27
            ph[i]["pause_mora"]["vowel_length"] = d * rnd.uniform(0.88, 1.14) * sp
            last = ph[i]["moras"][-1]
            last["vowel_length"] *= 1.14 if d > 0.4 else 1.07
    if ph and ph[-1]["moras"]:
        ph[-1]["moras"][-1]["vowel_length"] *= 1.12


def _voicevox(text, vv, want, tweak):
    sid, name = _resolve_style(vv, want)
    _USED.add(name)
    q = urllib.parse.urlencode({"text": text, "speaker": sid})
    with urllib.request.urlopen(urllib.request.Request(f"{_url()}/audio_query?{q}", method="POST"), timeout=60) as r:
        query = json.load(r)
    import random
    rnd = random.Random(text)   # dao động nhỏ theo từng câu để không đều đều như máy
    query["speedScale"] = vv.get("speedScale", 1.0) * tweak.get("speed", 1.0) * rnd.uniform(0.97, 1.03)
    query["pitchScale"] = vv.get("pitchScale", 0.0) + 0.01 * tweak.get("half_tone", 0)
    query["intonationScale"] = vv.get("intonationScale", 1.0) * tweak.get("intonation", 1.0)
    query["volumeScale"] = vv.get("volumeScale", 1.0)
    query["prePhonemeLength"], query["postPhonemeLength"] = 0.02, 0.04
    query["pauseLengthScale"] = cfg().get("_pause", 0.9)    # ngắt hơi ở dấu phẩy gọn hơn cho nhịp nhanh
    if "_pause" in cfg():
        _human_timing(query, text, rnd)
    query["outputSamplingRate"] = SR
    req = urllib.request.Request(f"{_url()}/synthesis?speaker={sid}", data=json.dumps(query).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        wav = r.read()
    with wave.open(io.BytesIO(wav)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(axis=1)
        return _resample(x, w.getframerate())


# ------------------------------------------------------------------ chung
def synth(text, character, face="normal", whisper=False):
    c = cfg()
    ch = c["characters"].get(character) or c["characters"]["N"]
    tweak = dict(c["emotion_tweak"].get(face, {}))
    want = "whisper" if whisper else FACE_TO_STYLE.get(face, "neutral")
    if whisper:
        w = c["emotion_tweak"]["whisper"]
        tweak["speed"] = tweak.get("speed", 1.0) * w["speed"]
        tweak["volume"] = w["volume"]
    tweak["speed"] = tweak.get("speed", 1.0) * cfg().get("pace", {}).get("voice_speed", 1.0)   # nhịp chung
    inner = text.strip().startswith("（") and text.strip().endswith("）")
    if inner:   # tiếng lòng: nhỏ hơn, vang hơn như đang nghĩ trong đầu
        tweak["volume"] = tweak.get("volume", 1.0) * 0.8
    t = clean(text)
    if not re.search(r"[぀-ヿ一-鿿A-Za-z0-9]", t):
        return np.zeros(int(SR * 0.9), np.float32)   # câu chỉ có dấu câu (…！): im lặng ngắn
    x = None
    vv = ch.get("voicevox", {})
    if c.get("engine") == "voicevox" and (vv.get("name") or isinstance(vv.get("speaker"), int)):
        # Bộ nhớ giọng theo TỪNG CÂU: chỉ gọi VOICEVOX khi câu/giọng/thông số của câu đó đổi.
        # (review_audio, preview và render dùng chung -> render sau review không phải đọc lại.)
        key = _vkey(t, vv, want, tweak)
        x = _vcache_get(key)
        if x is None:
            try:
                if vv.get("engine") == "aivis":
                    x = _aivis(t, vv, want, tweak)
                    _USED.add("AIVIS:" + vv["name"])
                    _vcache_put(key, x, "AIVIS:" + vv["name"])
                else:
                    x = _voicevox(t, vv, want, tweak)
                    _vcache_put(key, x, _resolve_style(vv, want)[1])
            except Exception as e:
                if vv.get("engine") == "aivis":        # không lẳng lặng đổi sang giọng nháp giữa tập
                    raise RuntimeError(f"AivisSpeech lỗi ở câu: {t[:30]} ({e})")
                print(f"[voices] VOICEVOX lỗi với {character} ({e}); dùng giọng nháp openjtalk")
    if x is None:
        style = c["emotion_style"].get(face, "neutral")
        x = _openjtalk(t, ch["openjtalk"], style, tweak)
    x = _trim(x)
    x = _room(x, wet=0.22, tail=0.45) if inner else _room(x)
    peak = float(np.abs(x).max()) or 1.0
    gain = ch.get("gain", 1.0)   # cân độ to giữa các nhân vật (sau chuẩn hoá đỉnh, volumeScale không còn tác dụng)
    return (x / peak * 0.8 * tweak.get("volume", 1.0) * gain).astype(np.float32)


# ------------------------------------------------------------------ giọng kể (28/12/2026)
_K = r"[一-鿿々]"


def flow_text(text):
    """Bỏ chỗ ngắt máy móc: xuống dòng của phụ đề KHÔNG phải chỗ lấy hơi; dấu phẩy sau cụm rất ngắn (切符を、/命は、) đọc liền."""
    t = re.sub(r"(?<=%s)\n(?=%s)" % (_K, _K), "、", text)
    t = t.replace("\n", "")
    out, chunk = "", ""
    for ch_ in t:
        if ch_ == "、" and len(chunk) <= 6 and re.search(r"[はがをにもで]$", chunk) and chunk not in ("でも", "では", "で", "だが"):
            chunk += "\u200b"          # đánh dấu đã bỏ phẩy
            continue
        out_c = ch_
        chunk = "" if ch_ in "、。？！…「」" else chunk + ch_
        out += out_c
    return out


def split_quotes(text):
    """Tách câu thoại 「…」 đứng riêng ra khỏi lời kể. 「止まった」と… (trích giữa câu) thì giữ trong lời kể."""
    parts, last = [], 0
    for m in re.finditer(r"「([^」]*)」(?=\s*(?:$|\n|「|。))", text):
        if len(m.group(1)) < 3:
            continue
        if text[last:m.start()].strip():
            parts.append(("N", text[last:m.start()].strip()))
        parts.append(("Q", m.group(1)))
        last = m.end()
    if text[last:].strip(" \n。"):
        parts.append(("N", text[last:].strip()))
    return parts or [("N", text)]


def narrate(text, face="normal", quote_by=None, quote_face=None):
    """Lời kể liền mạch + đổi giọng ở câu thoại. narration.quotes: "act" (người kể tự diễn) | "cast" (giọng của nhân vật)."""
    c = cfg()
    nv = c["narration"]
    base = c["characters"]["N"]
    segs = []
    for kind, t in split_quotes(text):
        t = flow_text(t)
        if kind == "Q" and quote_by and nv.get("quotes") == "cast":
            segs.append(synth(t, quote_by, quote_face or "normal"))
        else:
            old = base["voicevox"]
            base["voicevox"] = dict(old, **nv.get("quote_voice" if kind == "Q" else "voice", {}))
            c["_pause"] = nv.get("pause", 0.7)
            try:
                segs.append(synth(t, "N", (quote_face or face) if kind == "Q" else face))
            finally:
                base["voicevox"] = old
                c.pop("_pause", None)
        segs.append(np.zeros(int(SR * nv.get("gap_part", 0.14)), np.float32))
    return np.concatenate(segs[:-1])


VCACHE = os.path.join(ROOT, "build", "voice_cache")


def _vkey(t, vv, want, tweak):
    import hashlib
    keep = {k: tweak.get(k) for k in ("speed", "half_tone", "intonation")}
    raw = json.dumps([3, t, vv, want, keep] + ([OPT] if OPT and vv.get("engine") == "aivis" else []) + (["human1"] if "_pause" in cfg() else []), sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(raw.encode()).hexdigest()[:20]


def _vcache_get(key):
    f = os.path.join(VCACHE, key + ".npy")
    if not os.path.exists(f):
        return None
    try:
        x = np.load(f)
        name = open(os.path.join(VCACHE, key + ".name"), encoding="utf-8").read().strip()
        if name:
            _USED.add(name)
        return x
    except Exception:
        return None


def _vcache_put(key, x, name):
    os.makedirs(VCACHE, exist_ok=True)
    np.save(os.path.join(VCACHE, key + ".tmp.npy"), x.astype(np.float32))
    os.replace(os.path.join(VCACHE, key + ".tmp.npy"), os.path.join(VCACHE, key + ".npy"))
    with open(os.path.join(VCACHE, key + ".name"), "w", encoding="utf-8") as f:
        f.write(name)


def _trim(x, thr=0.02, keep=0.03):
    """Cắt khoảng lặng thừa ở đầu và cuối câu (giữ lại 30 ms cho tự nhiên)."""
    a = np.abs(x)
    if not len(a) or a.max() == 0:
        return x
    idx = np.where(a > thr * a.max())[0]
    k = int(SR * keep)
    return x[max(0, idx[0] - k): min(len(x), idx[-1] + k)]


def _room(x, wet=0.07, tail=0.22):
    """Thêm chút âm phòng (reverb rất nhẹ) để giọng 'ngồi' trong cảnh, bớt cảm giác thu khô của máy."""
    n = int(SR * tail)
    rng = np.random.default_rng(7)
    ir = rng.standard_normal(n).astype(np.float32) * np.exp(-np.linspace(0, 7, n)).astype(np.float32)
    ir /= np.abs(ir).sum() or 1
    y = np.convolve(x, ir)[: len(x) + n // 2]
    out = np.zeros(len(y), np.float32)
    out[: len(x)] += x
    return out + wet * y / (np.abs(y).max() or 1) * (np.abs(x).max() or 1)


def engine_ok():
    try:
        speakers()
        return True
    except Exception:
        return False


def _credit(n):
    return "AivisSpeech:" + n[6:] if n.startswith("AIVIS:") else "VOICEVOX:" + n


def credits():
    lines = []
    if _USED:
        lines.append("音声: " + "、".join(_credit(n) for n in sorted(_USED)))
    if cfg().get("engine") != "voicevox" or not _USED:
        lines.append("音声: Open JTalk / HTS voice \"mei\" (Nagoya Institute of Technology, CC BY 3.0), "
                     "HTS voice \"tohoku-f01\" (Tohoku University, CC BY 4.0)")
    return "\n".join(lines)


CREDITS = credits  # tương thích tên cũ


def _write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


DEMO_LINES = {
    "normal": "お疲れ様です。今日の会議は、十時からですね。",
    "angry": "言い訳するな！何度言ったら分かるんだ！",
    "sad": "…すみません。全部、僕のせいです。",
    "happy": "本当ですか！ありがとうございます！",
    "smirk": "へえ、そういうことだったんですね。",
    "whisper": "…ここだけの話だけどね。",
}


def demo(only=None):
    out = os.path.join(ROOT, "voice_test")
    os.makedirs(out, exist_ok=True)
    for name in cfg()["characters"]:
        if only and name != only:
            continue
        for face, text in DEMO_LINES.items():
            x = synth(text, name, "normal" if face == "whisper" else face, whisper=face == "whisper")
            _write_wav(os.path.join(out, f"{name}_{face}.wav"), x)
        print(f"  {name}: xong")
    print(f"Nghe thử trong {out}")


# Nền riêng seri 出世図鑑 (file riêng, không làm hết hạn bộ đệm hình của các tập khác)
try:
    import backgrounds_zukan  # noqa: F401
    import chars_zukan  # noqa: F401
except Exception as _e:  # thiếu file vẫn chạy được các tập khác
    print("(Không nạp được backgrounds_zukan:", _e, ")")

if __name__ == "__main__":
    if "--list" in sys.argv:
        for s in speakers():
            print(f'{s["name"]}: ' + ", ".join(f'{st["name"]}({st["id"]})' for st in s["styles"]))
    elif "--demo" in sys.argv:
        i = sys.argv.index("--demo")
        demo(sys.argv[i + 1] if len(sys.argv) > i + 1 else None)
