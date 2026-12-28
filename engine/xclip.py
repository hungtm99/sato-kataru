"""Dựng clip dọc 1080x1920 cho X từ series/episodes/xNN_*/ (tuyến nội dung riêng cho X).

    python engine\\xclip.py x01        (cần đã render: python engine\\render.py x01)

meta.json: {"hook": "dòng 1|dòng 2", "x": "nội dung bài đăng X", "tags": "#...", ...}
Kết quả: output/xNN_x.mp4 + output/x_post.txt (bài đăng + ghi nguồn giọng VOICEVOX).
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
import voices
import director
from lint import ep_dir_of

SW, SH, VID_Y = 1080, 1920, 560


def _overlay(png, hook, tag):
    import skia
    L = [x for x in hook.split("|") if x][:3]
    size = min(118, int(980 / max(len(x) for x in L)))
    y0 = 300 - (len(L) - 1) * size * 0.6
    t = ""
    for i, line in enumerate(L):
        y = y0 + i * size * 1.25
        col = "#ff4a3d" if i == len(L) - 1 else "#ffffff"
        a = f'x="540" y="{y:.0f}" font-size="{size}" font-weight="bold" text-anchor="middle"'
        t += (f'<text {a} fill="#111" stroke="#111" stroke-width="{size//5}">{R.esc(line)}</text>'
              f'<text {a} fill="{col}">{R.esc(line)}</text>')
    yb = VID_Y + 608 + 150
    a = f'x="540" y="{yb}" font-size="48" font-weight="bold" text-anchor="middle"'
    t += (f'<text {a} fill="#111" stroke="#111" stroke-width="8">{R.esc(tag)}</text>'
          f'<text {a} fill="#fff">{R.esc(tag)}</text>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}">{t}</svg>'
    svg = R._TEXT_RE.sub(R._text_to_path, svg)
    dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(skia.Data.MakeWithCopy(svg.encode())))
    if dom is None:
        import resvg_py
        with open(png, "wb") as f:
            f.write(bytes(resvg_py.svg_to_bytes(svg_string=svg)))
        return
    surf = skia.Surface(SW, SH)
    c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    dom.setContainerSize(skia.Size(SW, SH)); dom.render(c)
    surf.makeImageSnapshot().save(png, skia.kPNG)


def main(arg):
    ep_dir = ep_dir_of(arg)
    ep = os.path.basename(ep_dir).split("_")[0]
    m = json.load(open(os.path.join(ep_dir, "meta.json"), encoding="utf-8"))
    src = os.path.join(ep_dir, "output", f"{ep}_1080p.mp4")
    if not os.path.exists(src):
        sys.exit(f"Chưa có {src}: chạy python engine\\render.py {ep} trước")
    hook = m.get("hook", "")
    tag = "@kaisha_no_sato"
    R.prepare_glyphs(hook + tag)
    png = os.path.join(ep_dir, "output", "_x_ov.png")
    _overlay(png, hook, tag)
    out = os.path.join(ep_dir, "output", f"{ep}_x.mp4")
    fc = (f"[0:v]split[a][b];[a]crop=iw:ih*0.68:0:0,scale=-2:{SH},crop={SW}:{SH},boxblur=30:2,eq=brightness=-0.3[bg];"
          f"[b]scale={SW}:-2[fg];[bg][fg]overlay=0:{VID_Y}[v1];[v1][1:v]overlay=0:0,format=yuv420p[v]")
    subprocess.run([R.FFMPEG, "-y", "-loglevel", "error", "-i", src, "-i", png, "-filter_complex", fc,
                    "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", "30",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    os.remove(png)
    scenes = director.parse(open(os.path.join(ep_dir, "script.sk"), encoding="utf-8").read(), seed=ep)
    for sc in scenes:
        R.build_timeline(sc)          # nạp lại danh sách giọng đã dùng để ghi nguồn
    credits = voices.credits()
    with open(os.path.join(ep_dir, "output", "x_post.txt"), "w", encoding="utf-8") as f:
        f.write(f"{m.get('x','')}\n\n{m.get('tags','#佐藤くんが語る #アニメ #会社あるある')}\n"
                f"※フィクション（番外）／{credits}\n")
    print(f"Xong: {out}\nBài đăng: {os.path.join(ep_dir, 'output', 'x_post.txt')}")


if __name__ == "__main__":
    main(sys.argv[1])
