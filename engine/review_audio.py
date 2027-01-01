"""Báo cáo âm thanh cho Đạo diễn âm thanh + cách đọc (kana) cho Chuyên gia tiếng Nhật.

Chạy trên máy có VOICEVOX:  python engine\\review_audio.py ep02
-> build/review/<tập>/audio_report.md   (mỗi câu thoại 1 dòng: giọng, kana VOICEVOX đọc, độ dài, tốc độ, âm lượng, cờ lỗi)
-> build/review/<tập>/audio_lines/      (file wav từng câu, mã cảnh.dòng, để nghe lại câu bị gắn cờ)

Cờ tự động:
  NHANH / CHẬM  tốc độ đọc ngoài 4.5–8.5 mora/giây (tiếng Nhật hội thoại thường ~6–8)
  NHỎ / TO      độ to trung bình lệch quá 4 dB so với trung vị của cả tập
  NHÁP          VOICEVOX không chạy -> đang dùng giọng openjtalk, không dùng để duyệt
  ĐỌC?          câu có kanji khó / tên riêng -> chuyên gia tiếng Nhật kiểm tra kana
"""
import os, sys, re, glob, json, wave, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R
import director
import voices

# từ dễ bị TTS đọc sai (tên nhân vật đã có trong voices.json "reading" nên không cần)
WATCH = ["湊", "上座", "一気", "始末書", "有給", "簿記", "勤怠", "幹事", "接待", "交際費", "無礼講", "一本締め",
         "餡", "常連", "座敷", "確認印", "査定", "法事", "夜勤", "お局", "見積", "お酌", "瓶", "注文", "器", "一分", "今朝"]


def _kana(text, character, face):
    """Hỏi VOICEVOX xem nó sẽ đọc câu này thế nào (katakana + dấu nhấn AquesTalk)."""
    c = voices.cfg()
    ch = c["characters"].get(character) or c["characters"]["N"]
    vv = ch.get("voicevox", {})
    if vv.get("engine") == "aivis":      # lồng tiếng bằng AivisSpeech: hỏi cách đọc qua giọng VOICEVOX cũ (1/1/2027: trước đó trả về trống)
        vv = ch.get("voicevox_cu", vv)
    try:
        sid, _ = voices._resolve_style(vv, voices.FACE_TO_STYLE.get(face, "neutral"))
        q = urllib.parse.urlencode({"text": voices.clean(text), "speaker": sid})
        with urllib.request.urlopen(urllib.request.Request(f"{voices._url()}/audio_query?{q}", method="POST"), timeout=30) as r:
            return json.load(r).get("kana", "")
    except Exception:
        return ""


def _db(x):
    return 20 * np.log10(max(1e-6, float(np.sqrt(np.mean(x ** 2)))))


def main(ep_arg):
    ep_dir = ep_arg if os.path.isdir(ep_arg) else sorted(glob.glob(os.path.join(R.ROOT, "series", "episodes", ep_arg + "*")))[0]
    ep = os.path.basename(ep_dir).split("_")[0]
    out = os.path.join(R.ROOT, "build", "review", ep)
    wav_dir = os.path.join(out, "audio_lines")
    os.makedirs(wav_dir, exist_ok=True)
    live = voices.cfg().get("engine") == "voicevox" and voices.engine_ok()
    if not live:
        voices.cfg()["engine"] = "openjtalk"
    src = open(os.path.join(ep_dir, "script.sk"), encoding="utf-8").read()
    rows = []
    for si, sc in enumerate(director.parse(src, seed=ep)):
        for li, ln in enumerate(sc["lines"]):
            text, spk = ln.get("text"), ln.get("speaker")
            if not text or not spk:
                continue
            ch = director.ALIASES.get(spk, spk) if hasattr(director, "ALIASES") else spk
            face = (ln.get("faces") or {}).get(spk, "normal")
            if ln.get("effect") == "narration_light" and voices.cfg().get("narration", {}).get("flow"):
                x = voices.narrate(text, face, ln.get("quote_by"), ln.get("quote_face"))
            else:
                x = voices.synth(text, spk, face, bool(ln.get("whisper")))
            dur = len(x) / voices.SR
            kana = _kana(text, spk, face) if live else ""
            t = voices.clean(text)
            mora = (len(re.findall(r"[ァ-ヴー]", kana)) if kana else
                    len(re.findall(r"[ぁ-んァ-ヴー]", t)) + round(1.8 * len(re.findall(r"[一-鿿]", t))) + 2 * len(re.findall(r"[0-9]", t))) or 1
            code = f"{si+1}.{li+1}"
            voices._write_wav(os.path.join(wav_dir, f"{code}_{spk}.wav"), x)
            rows.append(dict(code=code, spk=spk, face=face, text=text.replace("\n", "／"), kana=kana,
                             dur=dur, mps=mora / max(dur, 0.3), db=_db(x)))
    med = float(np.median([r["db"] for r in rows])) if rows else 0.0
    for r in rows:
        f = []
        if not live:
            f.append("NHÁP")
        if live and r["mps"] > 8.5:
            f.append("NHANH")
        elif live and r["mps"] < 4.5 and r["dur"] > 1.2:
            f.append("CHẬM")
        if r["db"] < med - 4:
            f.append("NHỎ")
        elif r["db"] > med + 4:
            f.append("TO")
        if any(w in r["text"] for w in WATCH) or re.search(r"[0-9０-９]", r["text"]):
            f.append("ĐỌC?")
        r["flags"] = " ".join(f)
    with open(os.path.join(out, "audio_report.md"), "w", encoding="utf-8") as fo:
        fo.write(f"# Báo cáo âm thanh {ep}\n\nEngine: {'VOICEVOX' if live else 'openjtalk (NHÁP — bật VOICEVOX rồi chạy lại)'} · "
                 f"{len(rows)} câu · trung vị độ to {med:.1f} dB · file từng câu: audio_lines/\n\n"
                 "| Mã | Người nói | Mặt | Thoại | Cách đọc (VOICEVOX kana) | Giây | mora/s | dB | Cờ |\n|---|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            fo.write(f"| {r['code']} | {r['spk']} | {r['face']} | {r['text']} | {r['kana']} | {r['dur']:.1f} | {r['mps']:.1f} | "
                     f"{r['db']:.1f} | {r['flags']} |\n")
    flagged = sum(1 for r in rows if r["flags"].replace("NHÁP", "").strip())
    print(f"{len(rows)} câu, {flagged} câu có cờ -> {os.path.join(out, 'audio_report.md')}")


if __name__ == "__main__":
    main(sys.argv[1])
