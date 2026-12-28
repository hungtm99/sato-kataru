# -*- coding: utf-8 -*-
"""Tự chỉnh độ to về -14 LUFS sau render (28/12/2026: s04 lên sóng ở -15,3 vì không ai sửa). Không vẽ lại hình.

    python engine/fix_audio.py s04
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from lint import ep_dir_of

TARGET, TOL = -14.0, 0.5


def measure(p):
    r = subprocess.run([R.FFMPEG, "-hide_banner", "-i", p, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    return float(m["input_i"]), float(m["input_tp"])


def main(arg):
    d = ep_dir_of(arg); ep = os.path.basename(d).split("_")[0]
    p = os.path.join(d, "output", f"{ep}_1080p.mp4")
    for _ in range(3):
        i, tp = measure(p)
        print(f"{ep}: {i:.1f} LUFS, đỉnh {tp:.1f} dBTP")
        if abs(i - TARGET) <= TOL and tp <= -0.5:
            return 0
        t = p + ".tmp.mp4"
        subprocess.run([R.FFMPEG, "-y", "-loglevel", "error", "-i", p, "-map", "0:v", "-map", "0:a", "-c:v", "copy",
                        "-af", f"volume={TARGET - i:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=5:release=60:level=disabled,aresample=48000",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", t], check=True)
        os.replace(t, p)
    i, tp = measure(p)
    print(f"{ep}: sau chỉnh {i:.1f} LUFS, đỉnh {tp:.1f} dBTP")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
