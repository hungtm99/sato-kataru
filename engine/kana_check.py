# -*- coding: utf-8 -*-
"""Cách VOICEVOX sẽ đọc từng câu -> series/check/<tập>.md (chạy trên GitHub, trước khi đưa bạn duyệt)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import director, review_audio, voices
from lint import ep_dir_of, ROOT
os.makedirs(os.path.join(ROOT, "series", "check"), exist_ok=True)
for ep in json.load(open(os.path.join(ROOT, "series", "check.json"), encoding="utf-8"))["episodes"]:
    d = ep_dir_of(ep)
    li = subprocess.run([sys.executable, os.path.join(HERE, "lint.py"), ep], capture_output=True, text=True, encoding="utf-8")
    n = bad = 0
    L = [f"# {ep}", "```", li.stdout.strip()[-5000:], "```", ""]
    for sc in director.parse(open(os.path.join(d, "script.sk"), encoding="utf-8").read(), seed=ep.split("_")[0]):
        for ln in sc["lines"]:
            if ln.get("text"):
                tx = ln["text"]
                if ln.get("effect") == "narration_light" and voices.cfg().get("narration", {}).get("flow"):   # đọc đúng như lúc render
                    tx = "。".join(voices.flow_text(t).rstrip("。") for _, t in voices.split_quotes(tx))
                k = review_audio._kana(tx, ln.get("speaker"), ln.get("face") or "normal")
                n += 1; bad += not k
                L.append(f"- {ln['text'].replace(chr(10), '')}\n  {k.replace(chr(39), '').replace('_', '')}")
    open(os.path.join(ROOT, "series", "check", ep + ".md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(ep, "xong")
    if n and bad > n * 0.2:      # không lặng lẽ ghi tệp trống nữa
        sys.exit(f"{ep}: {bad}/{n} câu không lấy được cách đọc")
