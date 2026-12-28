"""Bảng khung hình cho người kiểm tra hình ảnh (vòng 2).

Mỗi câu thoại / lệnh hiển thị -> 1 khung hình ở giữa câu, kèm nhãn 「cảnh.dòng」 và trích lời.
Ghép 12 khung / ảnh -> build/review/<tập>/sheet_01.png ...
Chạy:  python engine\\review_frames.py ep02      (thêm --draft-voice nếu VOICEVOX chưa bật)
"""
import os, sys, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
import director
import voices
from PIL import Image, ImageDraw, ImageFont

FW, FH, BAND = 640, 360, 46


def _font(size):
    for f in glob.glob(os.path.join(R.ROOT, "assets", "fonts", "*Bold*")):
        try:
            return ImageFont.truetype(f, size)
        except Exception:
            pass
    return ImageFont.load_default()


def main(ep_arg):
    ep_dir = ep_arg if os.path.isdir(ep_arg) else sorted(glob.glob(os.path.join(R.ROOT, "series", "episodes", ep_arg + "*")))[0]
    ep = os.path.basename(ep_dir).split("_")[0]
    out = os.path.join(R.ROOT, "build", "review", ep)
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "*.png")):
        os.remove(f)
    vc = voices.cfg()
    if vc.get("engine") == "voicevox" and not voices.engine_ok():
        vc["engine"] = "openjtalk"
    src = open(os.path.join(ep_dir, "script.sk"), encoding="utf-8").read()
    R.prepare_glyphs(src)
    scenes = director.parse(src, seed=ep)
    font = _font(20)
    tiles, index = [], []
    for si, sc in enumerate(scenes):
        lines, total, _ = R.build_timeline(sc)
        for li, ln in enumerate(lines):
            sh = ln.get("show") or {}
            text = ln.get("text") or (f"[{sh.get('kind')}] " + " | ".join(sh.get("args", [])) if sh else "")
            if not (ln.get("text") or ln.get("show") or ln.get("title_card") or ln.get("caption")):
                continue
            dur = (lines[li + 1]["start"] if li + 1 < len(lines) else total) - ln["start"]
            t = min(total - 0.05, ln["start"] + max(0.4, dur * 0.6))
            tmp = os.path.join(out, "_tmp.png")
            R.svg_to_png(R.frame_svg(sc, lines, t), tmp, FW / R.W)
            im = Image.open(tmp).convert("RGB").resize((FW, FH))
            tile = Image.new("RGB", (FW, FH + BAND), "white")
            tile.paste(im, (0, BAND))
            code = f"{si+1}.{li+1}"
            who = ln.get("speaker") or ("SHOW" if ln.get("show") else "TITLE" if ln.get("title_card") else "CAP")
            label = f"{code} {who}: {str(text or ln.get('caption') or '').replace(chr(10), ' ')}"
            ImageDraw.Draw(tile).text((8, 10), label[:34], fill=(20, 20, 20), font=font)
            tiles.append(tile)
            index.append({"code": code, "scene": si + 1, "chapter": sc.get("chapter"), "speaker": who, "text": text})
    per = 12
    for k in range(0, len(tiles), per):
        sheet = Image.new("RGB", (FW * 3, (FH + BAND) * 4), (90, 90, 90))
        for i, tl in enumerate(tiles[k:k + per]):
            sheet.paste(tl, ((i % 3) * FW, (i // 3) * (FH + BAND)))
        sheet.save(os.path.join(out, f"sheet_{k // per + 1:02d}.png"))
    os.remove(os.path.join(out, "_tmp.png"))
    json.dump(index, open(os.path.join(out, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(tiles)} khung -> {out} ({(len(tiles) + per - 1) // per} bảng)")


if __name__ == "__main__":
    main(sys.argv[1])
