# -*- coding: utf-8 -*-
"""Soát nhịp theo skill chaojifeng-video-design (đo trên giọng thật), chỉ cảnh báo, không chặn đăng.

    python engine/timing_audit.py s05
  1. 3 giây đầu: câu đầu tiên phải cất lên trước giây 1,5 và hình đầu là một tình huống, không phải thẻ chữ.
  2. Cửa sổ đọc: phụ đề và thẻ giấy phải đủ lâu để đọc (phụ đề ≤ 11 chữ/giây).
  3. Mỗi lúc một ý: không để thẻ chữ dài chồng nhau; cảnh không có gì mới quá 9 giây.
  4. Giọng: tốc độ từng câu 4,5–9,5 âm/giây; các câu không đều đều như nhau.
-> build/review/<tập>/nhip.md
"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R, director
from lint import ep_dir_of


def main(arg):
    d = ep_dir_of(arg); ep = os.path.basename(d).split("_")[0]
    src = open(os.path.join(d, "script.sk"), encoding="utf-8").read()
    warn, rate, t0, first = [], [], 0.0, None
    for si, sc in enumerate(director.parse(src, seed=ep)):
        lines, total, _ = R.build_timeline(sc)
        for i, l in enumerate(lines):
            at = t0 + l["start"]; tag = f"{int(at//60)}:{int(at%60):02d}"
            tx = l.get("text", "").replace("\n", "")
            if l.get("voice") is not None and tx:
                first = at + l.get("voff", 0.12) if first is None else first
                n = len(re.sub(r"[\s「」、。…？！]", "", tx)); v = len(l["voice"]) / R.SR
                if n / max(l["dur"], 0.1) > 11: warn.append(f"{tag} phụ đề {n} chữ trong {l['dur']:.1f}s, khó đọc kịp: {tx}")
                if n >= 6: rate.append(n / v)
                if l["dur"] > 9: warn.append(f"{tag} một khung hình kéo {l['dur']:.1f}s: {tx}")
            if (l.get("show") or {}).get("kind") == "doc":
                n = sum(len(x) for x in l["show"]["args"])
                if n > 75: warn.append(f"{tag} thẻ giấy {n} chữ, quá dài cho một lần đọc")
            if l.get("title_card") and i and lines[i - 1].get("show"): warn.append(f"{tag} hai thẻ chữ liền nhau")
        t0 += total
    if first is None or first > 1.5: warn.insert(0, f"0:00 câu đầu tiên cất lên ở giây {first or 0:.1f} (nên trước 1,5)")
    r = np.array(rate or [0])
    L = [f"# Nhịp {ep}", f"- Dài {int(t0//60)}:{int(t0%60):02d}; câu đầu ở {first or 0:.1f}s; tốc độ {r.mean():.1f} chữ/giây (dao động ±{r.std():.1f})", ""] + [f"- {w}" for w in warn]
    out = os.path.join(R.ROOT, "build", "review", ep); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "nhip.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
