# -*- coding: utf-8 -*-
"""Mẫu nghe thử giọng kể: series/voice_sample.json {"ep","scenes":[từ,đến]} -> series/voice_sample/*.mp3 + thời lượng cả tập."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, wave
import director, voices, render as R
from lint import ep_dir_of, ROOT
J = json.load(open(os.path.join(ROOT, "series", "voice_sample.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "series", "voice_sample"); os.makedirs(OUT, exist_ok=True)
MODES = {"A_hien_tai": dict(flow=False, band=False), "B_ke_lien_mach": dict(flow=True, band=True, quotes="act"),
         "C_giong_nhan_vat": dict(flow=True, band=True, quotes="cast")}
rep = []
for ep in J["episodes"]:
    scs = director.parse(open(os.path.join(ep_dir_of(ep), "script.sk"), encoding="utf-8").read(), seed=ep.split("_")[0])
    for name, m in ((k, v) for k, v in MODES.items() if not J.get("modes") or k in J["modes"]):
        voices.cfg()["narration"].update(m)
        tot, wavs, mora = 0, [], 0
        for i, sc in enumerate(scs):
            lines, total, ev = R.build_timeline(sc)
            tot += total
            if J["scenes"][0] <= i + 1 <= J["scenes"][1]:
                w = os.path.join(OUT, f"_{i}.wav"); R.mix_audio(lines, total, ev, w)
                with wave.open(w) as f:
                    wavs.append(np.frombuffer(f.readframes(int(total * R.SR)), np.int16))
                os.remove(w)
        if wavs:
            x = np.concatenate(wavs); w = os.path.join(OUT, "_all.wav")
            with wave.open(w, "wb") as f:
                f.setnchannels(1); f.setsampwidth(2); f.setframerate(R.SR); f.writeframes(x.tobytes())
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "44100", "-b:a", "128k", os.path.join(OUT, f"{ep}_{name}.mp3")], check=True)
            os.remove(w)
        rep.append(f"{ep} {name}: {tot/60:.2f} phút")
        print(rep[-1], flush=True)
open(os.path.join(OUT, "thoi_luong.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
