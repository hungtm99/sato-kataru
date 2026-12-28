"""Ảnh kênh: ảnh đại diện 1080x1080 (佐藤くん). Chạy: python engine/channel_art.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
import chars as ch
from PIL import Image, ImageDraw

OUT = os.path.join(R.ROOT, "series", "channel")
os.makedirs(OUT, exist_ok=True)

def avatar(face, fname, label=False, scale=1.8, head_y=320):
    _, hy = ch._head(ch.CAST["sato"], "normal", 0, 0, False)
    ty = head_y - hy * scale
    bg = ('<rect width="720" height="720" fill="#f6c94a"/>'
          '<circle cx="360" cy="360" r="300" fill="#ffe08a"/>'
          '<circle cx="360" cy="360" r="262" fill="#fff4cf"/>')
    body = ch.draw("sato", face=face, pose="hold", mouth_open=0.25 if face == "happy" else 0)
    char = f'<g transform="translate(360,{ty:.1f}) scale({scale})">{body}</g>'
    txt = ""
    if label:
        txt = ('<rect x="170" y="590" width="380" height="78" rx="39" fill="#232326"/>'
               '<text x="360" y="645" font-size="46" font-weight="bold" fill="#ffe08a" '
               'text-anchor="middle" letter-spacing="4">佐藤くん</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{R.W}" height="{R.H}" viewBox="0 0 {R.W} {R.H}">'
           f'<defs><clipPath id="sq"><rect width="720" height="720"/></clipPath></defs>'
           f'<g clip-path="url(#sq)">{bg}{char}{txt}</g></svg>')
    tmp = os.path.join(R.ROOT, "build", "channel", "tmp.png")
    R.svg_to_png(svg, tmp, 1.5)
    im = Image.open(tmp).convert("RGB").crop((0, 0, 1080, 1080))
    p = os.path.join(OUT, fname)
    im.save(p)
    # bản xem trước hình tròn như YouTube hiển thị
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((0, 0, 1080, 1080), fill=255)
    prev = Image.new("RGB", im.size, (255, 255, 255)); prev.paste(im, (0, 0), m)
    prev.resize((240, 240), Image.LANCZOS).save(os.path.join(R.ROOT, "build", "channel", "prev_" + fname))
    return p

def banner(fname="banner.png"):
    """Bìa kênh 2560x1440. Vùng an toàn (mọi thiết bị) 1546x423 ở giữa; desktop hiện cả dải ngang cao 423."""
    sc = 0.78
    cast = [("gonda", 75, "hips", "angry", 0.4), ("kurokawa", 200, "idle", "smirk", -0.3),
            ("sato", 322, "hold", "happy", 0.3), ("shiraishi", 958, "phone", "normal", -0.3),
            ("kito", 1095, "cup", "smirk", -0.4)]
    g = ""
    for name, x, pose, face, turn in cast:
        _, hy = ch._head(ch.CAST[name], "normal", 0, 0, False)
        ty = 330 - hy * sc
        g += f'<g transform="translate({x},{ty:.1f}) scale({sc})">{ch.draw(name, face=face, pose=pose, turn=turn)}</g>'
    accents = "".join(f'<rect x="{i*256}" y="250" width="256" height="8" fill="{ch.CAST[n]["accent"]}"/>'
                      for i, n in enumerate(["gonda", "kurokawa", "sato", "shiraishi", "kito"]))
    bgsvg = ('<rect width="1280" height="720" fill="#f6c94a"/>'
             '<rect y="258" width="1280" height="200" fill="#fff4cf"/>'
             + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{458-y}" fill="#f3e3b0"/>'
                       for x, y, w in [(20,330,70),(150,300,60),(470,320,50),(560,290,80),(760,310,60),(1180,295,80),(1120,340,50)])
             + accents)
    title = ('<rect x="400" y="292" width="480" height="100" rx="22" fill="#232326"/>'
             '<text x="640" y="360" font-size="52" font-weight="bold" fill="#ffe08a" text-anchor="middle" letter-spacing="2">佐藤くんが語る</text>'
             '<rect x="490" y="404" width="300" height="40" rx="20" fill="#e0a526" stroke="#232326" stroke-width="3"/>'
             '<text x="640" y="432" font-size="22" font-weight="bold" fill="#232326" text-anchor="middle" letter-spacing="2">なるまで図鑑・由来</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{R.W}" height="{R.H}" viewBox="0 0 {R.W} {R.H}">'
           f'<defs><clipPath id="band"><rect y="258" width="1280" height="200"/></clipPath></defs>'
           f'{bgsvg}<g clip-path="url(#band)">{g}</g>{title}</svg>')
    tmp = os.path.join(R.ROOT, "build", "channel", "tmp_b.png")
    R.svg_to_png(svg, tmp, 2.0)
    im = Image.open(tmp).convert("RGB")
    p = os.path.join(OUT, fname); im.save(p)
    # bản xem trước: desktop (dải 2560x423) và điện thoại (1546x423)
    im.crop((0, 508, 2560, 931)).resize((1280, 212)).save(os.path.join(R.ROOT, "build", "channel", "prev_banner_desktop.png"))
    im.crop((507, 508, 2053, 931)).save(os.path.join(R.ROOT, "build", "channel", "prev_banner_mobile.png"))
    return p


if __name__ == "__main__":
    R.prepare_glyphs() if hasattr(R, "prepare_glyphs") else None
    print(avatar("happy", "avatar_smile.png"))
    print(avatar("normal", "avatar_normal.png"))
    print(avatar("happy", "avatar_label.png", label=True))
    print(banner())
