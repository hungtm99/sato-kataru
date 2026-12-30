# -*- coding: utf-8 -*-
"""So giọng / cách đọc bằng số: nghe lại bằng Whisper, so âm kana với kịch bản. -> series/voice_sample/lab.md"""
import difflib, json, os, random, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from scipy.signal import resample_poly
import director, voices as V
from lint import ep_dir_of, ROOT
import pyopenjtalk
from faster_whisper import WhisperModel
W = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
kana = lambda s: re.sub(r"[^ァ-ヴー]", "", pyopenjtalk.g2p(s, kana=True))


def hear(x):
    v = resample_poly(x, 1, 3).astype(np.float32); v = v / (np.abs(v).max() or 1) * 0.8
    v = np.concatenate([np.zeros(8000, np.float32), v, np.zeros(8000, np.float32)])
    return "".join(s.text for s in W.transcribe(v, language="ja", beam_size=5, without_timestamps=True, condition_on_previous_text=False)[0])


def score(x, text):
    a, h = kana(V.clean(text)), hear(x)
    b = kana(h)
    return difflib.SequenceMatcher(None, a, b).ratio(), float(a[:2] == b[:2]), h


def main():
    J = json.load(open(os.path.join(ROOT, "series", "voice_lab.json"), encoding="utf-8"))
    rows = []
    for ep in J["episodes"]:
        for sc in director.parse(open(os.path.join(ep_dir_of(ep), "script.sk"), encoding="utf-8").read(), seed=ep):
            rows += [l for l in sc["lines"] if l.get("text") and l.get("speaker") == "N"]
    random.Random(4).shuffle(rows); rows = rows[: J.get("n", 30)]
    n = V.cfg()["characters"]["N"]; nv = V.cfg()["narration"]; L = ["| Cách | giống kịch bản | đúng 2 âm đầu | giây/câu |", "|---|---|---|---|"]; det = []
    for name, o in J["variants"].items():
        n["voicevox"] = n["voicevox_cu"] if o.get("old") else o["voice"]
        V.OPT = o.get("opt", {}); nv["voice"], nv["quote_voice"] = (o.get("over") or {}), (o.get("over") or {})
        r = []
        for l in rows:
            x = V.narrate(l["text"], l.get("faces", {}).get("N", "normal"))
            r.append((*score(x, l["text"]), len(x) / V.SR, l["text"].replace("\n", "")))
        a = np.array([[q[0], q[1], q[3]] for q in r]).mean(axis=0)
        L.append(f"| {name} | {a[0]:.3f} | {a[1]*100:.0f}% | {a[2]:.2f} |"); print(L[-1], flush=True)
        det += [f"\n## {name}"] + [f"- {q[0]:.2f} {q[4]} | {q[2]}" for q in sorted(r)[:8]]
    out = os.path.join(ROOT, "series", "voice_sample"); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "lab.md"), "w", encoding="utf-8").write("\n".join(L + det) + "\n")


if __name__ == "__main__":
    main()
