"""Kiểm tra TỰ ĐỘNG bản đã render, trước khi đăng (máy làm thay việc soát tay).

    python engine\\qa.py ep01

Kiểm tra: độ dài, độ to (LUFS/đỉnh), tiếng-hình khớp nhau, khoảng lặng bất thường,
credit VOICEVOX đủ giọng, mốc chương hợp lệ cho YouTube, tiêu đề/tag/mô tả, thumbnail.
Ghi kết quả vào output/qa.txt. Thoát mã 1 nếu CHƯA ĐẠT.
"""
import glob, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
import voices
import director
from lint import ep_dir_of


def _stream_dur(path, sel):
    """Độ dài một luồng (v/a) bằng ffmpeg (máy Windows có thể không có ffprobe)."""
    r = subprocess.run([R.FFMPEG, "-hide_banner", "-i", path, "-map", f"0:{sel}", "-c", "copy", "-f", "null", "-"],
                       capture_output=True, text=True)
    t = re.findall(r"time=(\d+):(\d+):([\d.]+)", r.stderr)
    if not t:
        return 0.0, r.stderr
    h, m_, s_ = t[-1]
    return int(h) * 3600 + int(m_) * 60 + float(s_), r.stderr


def main(arg):
    ep_dir = ep_dir_of(arg)
    ep = os.path.basename(ep_dir).split("_")[0]
    out = os.path.join(ep_dir, "output")
    vid = os.path.join(out, f"{ep}_1080p.mp4")
    ok, bad, warn = [], [], []
    if not os.path.exists(vid):
        print(f"Chưa có {vid}"); return 1
    dv, info = _stream_dur(vid, "v")
    da, _ = _stream_dur(vid, "a")
    wh = re.search(r"Video:.*?(\d{3,4})x(\d{3,4})", info)
    w_, h_ = (int(wh.group(1)), int(wh.group(2))) if wh else (0, 0)
    (ok if (w_, h_) == (1920, 1080) else bad).append(f"Khung hình {w_}x{h_}")
    (ok if dv >= 8 * 60 else warn).append(f"Độ dài {int(dv//60)}:{int(dv%60):02d} (≥8:00 để đặt quảng cáo giữa video)")
    (ok if abs(dv - da) < 0.2 else bad).append(f"Tiếng/hình lệch {abs(dv-da):.2f}s")
    r = subprocess.run([R.FFMPEG, "-hide_banner", "-i", vid, "-af",
                        "loudnorm=print_format=json,silencedetect=n=-45dB:d=4", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    lufs, tp = float(m["input_i"]), float(m["input_tp"])
    (ok if -15.0 <= lufs <= -13.0 else bad).append(f"Độ to {lufs:.1f} LUFS (chuẩn -14 ±1)")
    (ok if tp <= -0.5 else bad).append(f"Đỉnh {tp:.1f} dBTP (≤ -0,5)")
    sil = re.findall(r"silence_start: ([\d.]+)", r.stderr)
    (ok if not sil else warn).append("Không có khoảng lặng >4s" if not sil else
                                     "Lặng >4s tại " + ", ".join(f"{int(float(t)//60)}:{int(float(t)%60):02d}" for t in sil[:6]))
    yt = os.path.join(out, "youtube.txt")
    t = open(yt, encoding="utf-8").read() if os.path.exists(yt) else ""
    (ok if t else bad).append("Có youtube.txt")
    (ok if "注意" not in t and "Open JTalk" not in t else bad).append("Credit giọng là VOICEVOX/AivisSpeech (không phải bản nháp)")
    src = open(os.path.join(ep_dir, "script.sk"), encoding="utf-8").read()
    spk = {director.ALIASES.get(ln.get("speaker"), ln.get("speaker")) for sc in director.parse(src, seed=ep)
           for ln in sc["lines"] if ln.get("text") and ln.get("speaker")}
    need = {voices.cfg()["characters"][s]["voicevox"]["name"] for s in spk
            if s in voices.cfg()["characters"] and voices.cfg()["characters"][s].get("voicevox", {}).get("name")}
    cred = next((l for l in t.splitlines() if l.startswith("音声:")), "")
    miss = [n for n in need if f"VOICEVOX:{n}" not in cred and f"AivisSpeech:{n}" not in cred]
    (ok if not miss else bad).append("Credit đủ giọng" if not miss else "Credit thiếu: " + "、".join(miss))
    chap = [(int(a_) * 60 + int(b_), n) for a_, b_, n in re.findall(r"^(\d+):(\d\d) (.+)$", t, re.M)]
    gaps = all(chap[i + 1][0] - chap[i][0] >= 10 for i in range(len(chap) - 1))
    (ok if chap and chap[0][0] == 0 and len(chap) >= 3 and gaps and chap[-1][0] < dv else bad).append(
        f"{len(chap)} mốc chương (bắt đầu 0:00, cách nhau ≥10s, nằm trong video)")
    title = re.search(r"【タイトル】\n(.*)", t)
    title = title.group(1) if title else ""
    (ok if 0 < len(title) <= 100 else bad).append(f"Tiêu đề {len(title)} ký tự")
    desc = t.split("【説明】")[-1].split("【タグ】")[0] if "【説明】" in t else ""
    (ok if len(desc) <= 5000 else bad).append(f"Mô tả {len(desc)} ký tự (≤5000)")
    tags = t.split("【タグ】\n")[-1].split("\n")[0] if "【タグ】" in t else ""
    (ok if len(tags) <= 500 else bad).append(f"Tag {len(tags)} ký tự (≤500)")
    th = os.path.join(out, "thumbnail.png")
    if os.path.exists(th):
        from PIL import Image
        w, h = Image.open(th).size
        sz = os.path.getsize(th)
        (ok if (w, h) == (1280, 720) and sz < 2 * 2**20 else bad).append(f"Thumbnail {w}x{h}, {sz//1024} KB")
        if os.path.getmtime(th) + 60 < os.path.getmtime(vid):
            warn.append("Thumbnail cũ hơn video — chạy pack_episode.bat nếu đã sửa meta")
    else:
        bad.append("Thiếu thumbnail.png")
    verdict = "CHƯA ĐẠT" if bad else "ĐẠT — sẵn sàng đăng"
    lines = [f"QA {ep}: {verdict}", ""] + [f"  ✗ {x}" for x in bad] + [f"  ! {x}" for x in warn] + [f"  ✓ {x}" for x in ok]
    open(os.path.join(out, "qa.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
