# -*- coding: utf-8 -*-
"""Mẫu nghe + soát lỗi đọc. series/voice_sample.json: {"episodes": [...], "scenes": [từ, đến], "old": true, "listen": true}
-> series/voice_sample/<tập>_moi.mp3 (và _cu.mp3 = giọng VOICEVOX cũ), <tập>_doc.md (câu nghi đọc sai theo Whisper),
   cache/*.ogg = giọng từng câu của đoạn mẫu (để dựng video mẫu ở nơi khác)."""
import difflib, glob, json, os, re, subprocess, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import director, voices as V, render as R
from lint import ep_dir_of, ROOT
J = json.load(open(os.path.join(ROOT, "series", "voice_sample.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "series", "voice_sample"); os.makedirs(os.path.join(OUT, "cache"), exist_ok=True)
for f in glob.glob(os.path.join(OUT, "*.*")) + glob.glob(os.path.join(OUT, "cache", "*")):
    os.remove(f)
used, _get = set(), V._vcache_get
V._vcache_get = lambda k: (used.add(k), _get(k))[1]


def mix(ep, tag):
    scs = director.parse(open(os.path.join(ep_dir_of(ep), "script.sk"), encoding="utf-8").read(), seed=ep.split("_")[0])
    tot, wavs, rows = 0, [], []
    for i, sc in enumerate(scs):
        inside = J["scenes"][0] <= i + 1 <= J["scenes"][1]
        if tag == "cu" and not inside:
            continue
        used.clear()
        lines, total, ev = R.build_timeline(sc); tot += total
        rows += [l for l in lines if l.get("voice") is not None and l.get("text")]
        if inside:
            w = os.path.join(OUT, f"_{i}.wav"); R.mix_audio(lines, total, ev, w)
            with wave.open(w) as f:
                wavs.append(np.frombuffer(f.readframes(int(total * R.SR)), np.int16))
            os.remove(w)
            if tag == "moi":
                for k in list(used):
                    V._write_wav("/tmp/k.wav", np.load(os.path.join(V.VCACHE, k + ".npy")))
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/k.wav", "-c:a", "libopus", "-b:a", "96k", os.path.join(OUT, "cache", k + ".ogg")], check=True)
    if wavs:
        w = os.path.join(OUT, "_all.wav"); V._write_wav(w, np.concatenate(wavs).astype(np.float32) / 32768)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "44100", "-b:a", "128k", os.path.join(OUT, f"{ep}_{tag}.mp3")], check=True)
        os.remove(w)
    return tot, rows


W = None
if J.get("listen"):
    from faster_whisper import WhisperModel
    import pyopenjtalk
    W = WhisperModel("medium", device="cpu", compute_type="int8")
    kana = lambda s: re.sub(r"[^ァ-ヴー]", "", pyopenjtalk.g2p(s, kana=True))
for ep in J["episodes"]:
    tot, rows = mix(ep, "moi")
    L = [f"# {ep}: {int(tot//60)}:{int(tot%60):02d}", ""]
    n = 0
    for l in rows if W else []:
        v = l["voice"]; v = v[: len(v) // 3 * 3].reshape(-1, 3).mean(axis=1).astype(np.float32)      # 48 kHz -> 16 kHz
        h = "".join(s.text for s in W.transcribe(np.concatenate([np.zeros(3200, np.float32), v, np.zeros(4800, np.float32)]), language="ja", beam_size=5)[0])
        a, b = kana(V.clean(l["text"])), kana(h)
        r = difflib.SequenceMatcher(None, a, b).ratio()
        if r < 0.94:
            n += 1; L.append(f"- {r:.2f} | {l['text'].replace(chr(10), '')} | nghe thành: {h}")
    L.insert(1, f"{n}/{len(rows)} câu nghi đọc sai")
    open(os.path.join(OUT, ep + "_doc.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:3]), flush=True)
if J.get("old"):
    for c in V.cfg()["characters"].values():
        if "voicevox_cu" in c:
            c["voicevox"] = c["voicevox_cu"]
    print("cũ", mix(J["episodes"][0], "cu")[0])
