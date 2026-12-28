"""Sau khi render 7 tap 由来 (z16-z22): tao anh bia doc + bang lich dang san tren YouTube Studio.

    python engine\\yurai_extra.py            (doc series\\yurai_schedule.json)

Ket qua trong build\\yurai\\ : zNN_cover.png (anh bia doc 1080x1920, chon khi dang Short tren dien thoai),
lich_dang.md va lich_dang.csv (tieu de, mo ta, binh luan ghim, gio dang theo gio Viet Nam va Nhat).
"""
import csv, glob, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
import voices

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "yurai")


def main():
    cfg = json.load(open(os.path.join(ROOT, "series", "yurai_schedule.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for code in cfg["episodes"]:
        d = sorted(glob.glob(os.path.join(ROOT, "series", "episodes", code + "_*")))[0]
        m = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
        mp4 = os.path.join(d, "output", f"{code}_x.mp4")
        if not os.path.exists(mp4):
            print(f"{code}: chua co {mp4}, bo qua"); continue
        cover = os.path.join(OUT, f"{code}_cover.png")
        subprocess.run([R.FFMPEG, "-y", "-loglevel", "error", "-ss", str(cfg.get("cover_at", 1.6)), "-i", mp4,
                        "-frames:v", "1", cover], check=True)
        ytxt = os.path.join(d, "output", "youtube.txt")
        desc = open(ytxt, encoding="utf-8").read() if os.path.exists(ytxt) else m["description"]
        rows.append(dict(code=code, date=m["publish_date"], title=m["title"], desc=desc,
                         pin=m.get("pinned_comment", ""), video=f"{code}_x.mp4", cover=f"{code}_cover.png"))
    hh, mm = cfg["time_vn"].split(":")
    jp_h = (int(hh) + 2) % 24
    with open(os.path.join(OUT, "lich_dang.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ma", "ngay_dang_VN", "gio_VN", "gio_JST", "video", "anh_bia", "tieu_de", "binh_luan_ghim"])
        for r in rows:
            w.writerow([r["code"], r["date"], cfg["time_vn"], f"{jp_h:02d}:{mm}", r["video"], r["cover"], r["title"], r["pin"]])
    with open(os.path.join(OUT, "lich_dang.md"), "w", encoding="utf-8") as f:
        f.write("# Lich dang san Short 由来 (YouTube Studio: Tai len > Hien thi > Len lich)\n\n")
        f.write(f"Gio dang: {cfg['time_vn']} gio Viet Nam = {jp_h:02d}:{mm} gio Nhat, moi ngay mot tap.\n"
                "Cach lam: tai ca 7 tep len cung luc, voi tung tep dan Tieu de + Mo ta, chon 'Len lich', dat ngay/gio, "
                "Danh muc 'Phim va Hoat hinh', 'Khong danh cho tre em', noi dung thay doi: 'Khong (ro rang la hoat hinh)'. "
                "Sau khi dang, ghim binh luan.\n\n")
        for r in rows:
            f.write(f"## {r['date']} {cfg['time_vn']} VN ({jp_h:02d}:{mm} JST), {r['code']}\n\n"
                    f"- Video: `{r['video']}`   Anh bia: `{r['cover']}`\n- Tieu de: {r['title']}\n"
                    f"- Binh luan ghim: {r['pin']}\n\nMo ta:\n\n```\n{r['desc']}\n```\n\n")
    print(f"Xong {len(rows)} tap -> {OUT}")


main()
