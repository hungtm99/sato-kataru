"""Ảnh tổng duy nhất để duyệt hình nhanh, tiết kiệm token (13/12/2026).

    python engine\\contact_sheet.py s03_uchu          -> build\\review\\<tập>\\contact.png
    python engine\\contact_sheet.py s03_uchu --page 3 -> chỉ phóng to trang 3 (16 khung lớn) khi ảnh tổng có lỗi

Mỗi câu thoại/lời dẫn 1 khung nhỏ (giữa câu), nhãn cảnh.câu; hàng cuối là thumbnail A/B/C ở cỡ điện thoại.
Không cần VOICEVOX (dòng thời gian giả 2,2 giây/câu, chỉ để xem bố cục).
"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R
import director
import voices  # noqa: F401  (nạp nền/nhân vật seri zukan)
from PIL import Image, ImageDraw, ImageFont


def _font(size):
    cands = glob.glob(os.path.join(R.ROOT, "assets", "fonts", "*Bold*")) + \
        ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "C:/Windows/Fonts/meiryob.ttc"]
    for f in cands:
        try:
            return ImageFont.truetype(f, size)
        except Exception:
            pass
    return ImageFont.load_default()


def frames(scenes):
    out = []
    for si, s in enumerate(scenes, 1):
        t, L = 0.0, []
        for ln in s["lines"]:
            it = dict(ln); d = 2.2 if it.get("text") else it.get("duration", 1.6)
            it["start"], it["dur"] = t, d
            if it.get("text"):
                it["voice"] = np.zeros(int(R.SR * 2.0), np.float32); it["voff"] = 0.1
            L.append(it); t += d
        k = 0
        for ln in L:
            if not ln.get("text"):
                continue
            k += 1
            rgba = R.svg_to_rgba(R.frame_svg(s, L, ln["start"] + 1.4), 0.5)
            out.append((f"{si}.{k}", Image.frombytes("RGBA", (640, 360), rgba).convert("RGB")))
    return out


def main(argv):
    from lint import ep_dir_of
    ep_dir = ep_dir_of(argv[0]); ep = os.path.basename(ep_dir).split("_")[0]
    src = open(os.path.join(ep_dir, "script.sk"), encoding="utf-8").read()
    R.prepare_glyphs(src)
    fr = frames(director.parse(src, seed=ep))
    out = os.path.join(R.ROOT, "build", "review", ep); os.makedirs(out, exist_ok=True)
    if "--page" in argv:
        p = int(argv[argv.index("--page") + 1]); sub = fr[(p - 1) * 16:p * 16]
        img = Image.new("RGB", (480 * 4, 270 * 4), "white"); f = _font(22)
        for n, (lab, im) in enumerate(sub):
            im = im.resize((480, 270)); ImageDraw.Draw(im).rectangle((0, 0, 90, 30), fill="black")
            ImageDraw.Draw(im).text((6, 2), lab, fill="yellow", font=f); img.paste(im, ((n % 4) * 480, (n // 4) * 270))
        path = os.path.join(out, f"contact_p{p}.png"); img.save(path); print(path); return
    cols, tw, th = 8, 240, 135
    rows = (len(fr) + cols - 1) // cols
    thumbs = [p for p in (os.path.join(ep_dir, "output", n) for n in ("thumbnail.png", "thumbnail_b.png", "thumbnail_c.png"))
              if os.path.exists(p)]
    img = Image.new("RGB", (cols * tw, rows * th + (110 if thumbs else 0)), "white"); f = _font(15)
    for n, (lab, im) in enumerate(fr):
        im = im.resize((tw, th)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 52, 19), fill="black")
        d.text((3, 1), lab, fill="yellow", font=f); img.paste(im, ((n % cols) * tw, (n // cols) * th))
    for k, p in enumerate(thumbs):    # cỡ thanh đề xuất điện thoại 168x94
        img.paste(Image.open(p).convert("RGB").resize((168, 94)), (8 + k * 190, rows * th + 8))
    path = os.path.join(out, "contact.png"); img.save(path)
    print(f"{len(fr)} khung -> {path}  (trang 16 khung: --page N, có {(len(fr) + 15) // 16} trang)")


if __name__ == "__main__":
    main(sys.argv[1:])
