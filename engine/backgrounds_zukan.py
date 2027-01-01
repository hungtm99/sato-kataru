"""Bối cảnh riêng của seri 出世図鑑 (〇〇になるまで) — không dùng chung với seri công sở.

Cùng quy ước với backgrounds.py: hàm <tên>(time) trả về SVG nền 1280x720, tiền cảnh <tên>_fg(time).
Tên luôn bắt đầu bằng "zk_". File này nằm riêng nên sửa nó KHÔNG làm hết hạn bộ đệm hình của các tập
công sở; director.py tự gắn dấu vân tay của file này vào các cảnh zk_ nên chỉ cảnh zk_ được vẽ lại.
Được nạp tự động qua voices.py (render, pack, preview đều import voices).
Chữ dùng trong biển hiệu phải có trong danh sách ZK_SIGN_TEXT của director.py (để có nét chữ).
"""
import random
import re
from functools import lru_cache

import backgrounds as _b
from backgrounds import INK, FONT, FULL, _grad, _skyline, _night

NAMES = []


def _reg(f):
    NAMES.append(f.__name__)
    return lru_cache(maxsize=None)(f)


def _txt(x, y, s, size, fill=INK, weight="900", anchor="middle", extra=""):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" {extra}>{s}</text>')


# ------------------------------------------------------------------ phòng họp HĐQT tầng cao (mở đầu, LEVEL 7)
@_reg
def zk_boardroom(time="night"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_sky_b", "#0a1124" if n else "#7fa6cf", "#24345a" if n else "#d6e6f5")
         + _grad("zk_wall_b", "#3a2f2a", "#241d1a") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_b)"/>',
         # kính toàn cảnh tầng cao, thành phố ở rất xa (đường chân trời thấp)
         '<rect x="-200" y="40" width="1680" height="470" fill="url(#zk_sky_b)"/>',
         _skyline(-200, 1480, 510, 311, n, 170), _skyline(-160, 1480, 510, 312, n, 110)]
    for gx in range(-40, 1480, 240):
        p.append(f'<rect x="{gx-6}" y="40" width="12" height="470" fill="#1c1714"/>')
    p.append('<rect x="-200" y="34" width="1680" height="14" fill="#1c1714"/>')
    # màn hình lớn với biểu đồ
    p.append('<rect x="940" y="120" width="300" height="180" rx="6" fill="#10151f" stroke="#5a5048" stroke-width="8"/>'
             '<path d="M965,270 L1015,240 L1065,252 L1115,200 L1165,214 L1215,160" stroke="#58c0ff" stroke-width="6" fill="none"/>'
             + _txt(1090, 150, "中期経営計画", 22, "#dfe8f2", "bold"))
    # đèn âm trần ấm
    p.append(''.join(f'<ellipse cx="{x}" cy="20" rx="70" ry="10" fill="#ffe3a8" opacity="0.9"/>' for x in (200, 640, 1080)))
    p.append(_night(time, 0.12))
    return "".join(p)


@_reg
def zk_boardroom_fg(time="night"):
    # bàn gỗ dài bóng loáng + lưng ghế da
    chairs = ''.join(f'<rect x="{x}" y="560" width="110" height="150" rx="26" fill="#1d1d22" stroke="{INK}" stroke-width="3"/>'
                     for x in (-60, 1230))
    return ('<rect x="-200" y="612" width="1680" height="400" fill="#5a3826"/>'
            '<rect x="-200" y="604" width="1680" height="14" fill="#7a4e34" stroke="#3a2418" stroke-width="2"/>'
            '<path d="M-200,630 L1480,630" stroke="#8a5e42" stroke-width="3" opacity="0.6"/>'
            '<rect x="600" y="622" width="80" height="26" rx="4" fill="#d8c08a" stroke="#3a2418" stroke-width="2"/>'
            + chairs)


# ------------------------------------------------------------------ cầu thang ý niệm (giải thích, 2 con đường)
@_reg
def zk_stairs(time="day"):
    p = ['<defs>' + _grad("zk_bg_s", "#f6efe2", "#e4d6bd") + '</defs>',
         f'<rect {FULL} fill="url(#zk_bg_s)"/>']
    # 9 bậc thang đi lên bên phải, cửa 社長室 trên đỉnh
    for i in range(9):
        x = 600 + i * 64
        y = 580 - i * 54
        p.append(f'<rect x="{x}" y="{y}" width="64" height="{720-y}" fill="{"#c9b48c" if i % 2 else "#bba47a"}" '
                 f'stroke="#7a6545" stroke-width="3"/>')
        p.append(_txt(x + 32, y + 32, str(i + 1), 24, "#5b4a30", "900"))
    p.append('<rect x="1180" y="10" width="96" height="134" rx="6" fill="#7a4e34" stroke="#3a2418" stroke-width="5"/>'
             '<circle cx="1202" cy="84" r="7" fill="#e8c46a"/>'
             '<rect x="1150" y="146" width="130" height="34" rx="4" fill="#fffaf0" stroke="#3a2418" stroke-width="3"/>'
             + _txt(1215, 172, "社長室", 24, "#3a2418"))
    # con đường thứ hai: lối rẽ quanh co bên trái (ý: đường không thẳng)
    p.append('<path d="M-200,640 C60,640 120,520 260,540 S420,660 560,560 S560,470 600,580" stroke="#a7c3a0" '
             'stroke-width="26" fill="none" stroke-linecap="round" opacity="0.8"/>')
    p.append(''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="#ffffff" opacity="0.7"/>'
                     for x, y in ((80, 120), (240, 80), (420, 150), (560, 60), (180, 260))))
    return "".join(p)


# ------------------------------------------------------------------ khuôn viên đại học, mùa đi xin việc (LEVEL 1)
@_reg
def zk_campus(time="day"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_sky_c", "#1c2340" if n else "#ffd59a", "#4b3a5e" if n else "#fdf0d8") + '</defs>',
         f'<rect {FULL} fill="url(#zk_sky_c)"/>',
         # tòa nhà gạch đỏ có tháp đồng hồ
         '<rect x="140" y="150" width="1000" height="360" fill="#9a4b35" stroke="#5a2a1c" stroke-width="6"/>',
         '<rect x="560" y="40" width="160" height="140" fill="#9a4b35" stroke="#5a2a1c" stroke-width="6"/>',
         '<path d="M540,50 L640,-10 L740,50 Z" fill="#4f5d4a" stroke="#2c3428" stroke-width="5"/>',
         f'<circle cx="640" cy="110" r="38" fill="#f4ecd8" stroke="{INK}" stroke-width="4"/>'
         f'<path d="M640,110 L640,86 M640,110 L656,118" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>']
    for wx in range(180, 1120, 90):
        for wy in (200, 300, 400):
            lit = "#ffd98a" if (n and (wx + wy) % 3 == 0) else ("#2c3550" if n else "#d8e6ee")
            p.append(f'<rect x="{wx}" y="{wy}" width="44" height="60" rx="20" fill="{lit}" stroke="#5a2a1c" stroke-width="3"/>')
    # hàng cây bạch quả vàng
    for x in (-60, 60, 1180, 1300):
        p.append(f'<rect x="{x-10}" y="380" width="20" height="160" fill="#6a4a2a"/>'
                 f'<ellipse cx="{x}" cy="360" rx="80" ry="110" fill="#e6b830" stroke="#a37b12" stroke-width="3"/>')
    # bảng tin tuyển dụng
    p.append(f'<rect x="900" y="400" width="200" height="130" fill="#f7f2e4" stroke="#6a4a2a" stroke-width="6"/>'
             + _txt(1000, 432, "合同企業説明会", 20, "#c0392b")
             + ''.join(f'<rect x="{915+i*62}" y="446" width="50" height="70" fill="{c}" stroke="#999" stroke-width="2"/>'
                       for i, c in enumerate(("#dbe8f6", "#fbe3e3", "#e6f2dc"))))
    p.append('<rect x="-200" y="510" width="1680" height="400" fill="#c9b99a"/>')
    p.append(''.join(f'<rect x="{x}" y="510" width="120" height="400" fill="#bfae8d"/>' for x in range(-200, 1480, 240)))
    p.append(_night(time, 0.2))
    return "".join(p)


# ------------------------------------------------------------------ phòng phỏng vấn (LEVEL 1, vòng cuối)
@_reg
def zk_interview(time="day"):
    p = ['<defs>' + _grad("zk_wall_i", "#e9e4da", "#d4cdbf") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_i)"/>',
         # rèm lá sách hắt nắng
         '<rect x="380" y="60" width="520" height="330" fill="#f8f1dc" stroke="#8d877a" stroke-width="8"/>',
         ''.join(f'<rect x="380" y="{y}" width="520" height="10" fill="#d9cfb6"/>' for y in range(70, 390, 22)),
         '<path d="M380,390 L900,390 L1100,720 L180,720 Z" fill="#fff6d8" opacity="0.18"/>',
         # đồng hồ treo tường và tấm bảng 面接会場
         f'<circle cx="1080" cy="120" r="40" fill="white" stroke="{INK}" stroke-width="4"/>'
         f'<path d="M1080,120 L1080,94 M1080,120 L1098,128" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>',
         '<rect x="100" y="110" width="180" height="60" rx="4" fill="#ffffff" stroke="#8d877a" stroke-width="3"/>'
         + _txt(190, 150, "最終面接", 28, "#2b3a55"),
         '<rect x="-200" y="470" width="1680" height="300" fill="#8e7b62"/>']
    return "".join(p)


@_reg
def zk_interview_fg(time="day"):
    # bàn hội đồng phủ khăn trắng, 3 bảng tên
    return ('<rect x="-200" y="600" width="1680" height="400" fill="#f4f4f2" stroke="#b9b9b4" stroke-width="3"/>'
            '<path d="M-200,640 L1480,640" stroke="#d6d6d0" stroke-width="3"/>'
            + ''.join(f'<path d="M{x},600 L{x+90},600 L{x+80},570 L{x+10},570 Z" fill="#ffffff" stroke="#8d877a" stroke-width="2"/>'
                      for x in (120, 1070))
            + '<rect x="560" y="586" width="60" height="16" fill="#c9d6e4" stroke="#6b7480" stroke-width="2"/>')


# ------------------------------------------------------------------ phòng phỏng vấn vòng giữa (s03 L4–L5): như zk_interview, biển 「面接会場」 thay 「最終面接」
@_reg
def zk_interview_room(time="day"):
    return zk_interview(time).replace(">最終面接<", ">面接会場<")


@_reg
def zk_interview_room_fg(time="day"):
    return zk_interview_fg(time)


# ------------------------------------------------------------------ chi nhánh tỉnh năm 1996 (LEVEL 2)
@_reg
def zk_branch(time="day"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_sky_br", "#18233d" if n else "#b9d6ea", "#3c4a66" if n else "#eef5e6") + '</defs>',
         '<rect x="-200" y="-200" width="1680" height="1120" fill="#e6dcc4"/>',
         # cửa sổ nhìn ra núi và ruộng lúa
         '<rect x="60" y="70" width="560" height="280" fill="url(#zk_sky_br)" stroke="#7a6a50" stroke-width="10"/>',
         '<path d="M66,300 L180,190 L260,250 L380,150 L520,260 L614,210 L614,344 L66,344 Z" fill="#6f8f5e"/>',
         '<rect x="66" y="300" width="548" height="44" fill="#a6c46a"/>',
         ''.join(f'<path d="M{x},300 L{x+30},344" stroke="#8aa850" stroke-width="3"/>' for x in range(70, 600, 36)),
         '<rect x="336" y="70" width="10" height="280" fill="#7a6a50"/>',
         # bảng thành tích bằng hoa giấy kiểu cũ
         '<rect x="700" y="80" width="520" height="250" fill="#fbfbf6" stroke="#7a6a50" stroke-width="6"/>'
         + _txt(960, 118, "営業成績表", 28, "#2b3a55")
         + ''.join(f'<rect x="{730+i*80}" y="{300-h}" width="46" height="{h}" fill="#2f6fd0"/>'
                   f'<circle cx="{753+i*80}" cy="{290-h}" r="12" fill="#e74c3c"/>'
                   for i, h in enumerate((130, 90, 150, 60, 110, 20))),
         # tủ hồ sơ sắt, máy fax và lịch 1996
         '<rect x="1160" y="360" width="120" height="200" fill="#9aa3a8" stroke="#555" stroke-width="4"/>',
         '<rect x="760" y="380" width="90" height="70" rx="6" fill="#efeee6" stroke="#555" stroke-width="3"/>'
         + _txt(805, 420, "FAX", 18, "#555", "bold"),
         '<rect x="960" y="360" width="120" height="140" fill="white" stroke="#999" stroke-width="3"/>'
         + _txt(1020, 400, "1996", 28, "#c0392b"),
         '<rect x="-200" y="560" width="1680" height="400" fill="#8a8f7a"/>']
    p.append(_night(time, 0.3))
    return "".join(p)


@_reg
def zk_branch_fg(time="day"):
    # bàn sắt xám, màn hình CRT quay lưng, điện thoại bàn
    return ('<rect x="-200" y="614" width="1680" height="400" fill="#a7ab9c"/>'
            '<rect x="-200" y="606" width="1680" height="12" fill="#c3c7b6" stroke="#6b6f60" stroke-width="2"/>'
            f'<rect x="-30" y="490" width="200" height="130" rx="10" fill="#d9d6c8" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="1090" y="560" width="110" height="52" rx="10" fill="#3a3a3a" stroke="{INK}" stroke-width="3"/>'
            '<path d="M1100,560 Q1145,530 1190,560" stroke="#3a3a3a" stroke-width="14" fill="none"/>'
            + _night(time, 0.2))


# ------------------------------------------------------------------ sảnh kính trụ sở (LEVEL 3)
@_reg
def zk_hq_lobby(time="day"):
    p = ['<defs>' + _grad("zk_sky_l", "#9fc2e4", "#eaf3fb") + '</defs>',
         f'<rect {FULL} fill="#f3f4f6"/>',
         # mặt kính cao 3 tầng
         '<rect x="-200" y="-40" width="1680" height="560" fill="url(#zk_sky_l)"/>',
         _skyline(-200, 1480, 520, 77, False, 360)]
    for gx in range(-200, 1480, 160):
        p.append(f'<rect x="{gx-4}" y="-40" width="8" height="560" fill="#b8c2cc"/>')
    for gy in (120, 300):
        p.append(f'<rect x="-200" y="{gy}" width="1680" height="8" fill="#b8c2cc"/>')
    # quầy lễ tân đá cẩm thạch + logo công ty hư cấu
    p.append('<rect x="440" y="400" width="400" height="120" fill="#e8e6e1" stroke="#9a978f" stroke-width="4"/>'
             '<rect x="440" y="400" width="400" height="16" fill="#c9c5bc"/>'
             + _txt(640, 470, "受付 RECEPTION", 26, "#7a7468", "bold"))
    # cây xanh lớn
    for x in (120, 1160):
        p.append(f'<rect x="{x-40}" y="440" width="80" height="90" fill="#d6d2c8" stroke="#9a978f" stroke-width="3"/>'
                 f'<ellipse cx="{x}" cy="380" rx="90" ry="110" fill="#4f8a4a" stroke="#2f5a2c" stroke-width="3"/>')
    p.append('<rect x="-200" y="520" width="1680" height="400" fill="#dcdad4"/>')
    p.append(''.join(f'<path d="M{x},520 L{x-300},720" stroke="#c9c6bf" stroke-width="3"/>' for x in range(-100, 1600, 180)))
    return "".join(p)


# ------------------------------------------------------------------ phố đêm, màn hình tin tức (LEVEL 4, 2008)
@_reg
def zk_street_night(time="night"):
    rng = random.Random(8)
    p = ['<defs>' + _grad("zk_sky_n", "#05070f", "#1d2440") + '</defs>',
         f'<rect {FULL} fill="url(#zk_sky_n)"/>',
         _skyline(-200, 1480, 470, 2008, True, 380),
         # màn hình tin tức lớn trên tòa nhà
         '<rect x="380" y="70" width="520" height="250" fill="#0d1a2a" stroke="#555c6a" stroke-width="10"/>',
         _txt(640, 140, "米大手証券 破綻", 40, "#ffffff"),
         _txt(640, 200, "平均株価 急落", 52, "#ff5a4a"),
         '<path d="M410,300 L480,250 L540,268 L610,230 L680,280 L750,270 L860,312" stroke="#ff5a4a" stroke-width="6" fill="none"/>',
         '<rect x="380" y="320" width="520" height="34" fill="#c0392b"/>',
         _txt(640, 345, "速報　世界の株式市場が大幅安", 22, "#ffffff", "bold"),
         # mặt đường ướt phản chiếu
         '<rect x="-200" y="470" width="1680" height="400" fill="#1b1f2a"/>',
         '<rect x="380" y="480" width="520" height="90" fill="#ff5a4a" opacity="0.12"/>']
    # mưa
    for _ in range(120):
        x = rng.randint(-200, 1480); y = rng.randint(-100, 700)
        p.append(f'<path d="M{x},{y} L{x-8},{y+28}" stroke="#9fb2d6" stroke-width="2" opacity="0.35"/>')
    return "".join(p)


# ------------------------------------------------------------------ kho logistics (LEVEL 5)
@_reg
def zk_warehouse(time="day"):
    rng = random.Random(10)
    p = [f'<rect {FULL} fill="#8b8f94"/>',
         # mái thép, đèn treo
         ''.join(f'<path d="M{x},-20 L{x+160},60" stroke="#5f6368" stroke-width="10"/>' for x in range(-200, 1480, 160)),
         '<rect x="-200" y="50" width="1680" height="14" fill="#5f6368"/>',
         ''.join(f'<path d="M{x},64 L{x},110" stroke="#444" stroke-width="3"/><path d="M{x-40},140 L{x+40},140 L{x+20},110 L{x-20},110 Z" '
                 f'fill="#d9dde2" stroke="#444" stroke-width="3"/><path d="M{x-40},140 L{x-140},520 L{x+140},520 L{x+40},140 Z" fill="#fff7d6" opacity="0.08"/>'
                 for x in (220, 640, 1060))]
    # giá kệ cao chứa pallet
    for sx in (-120, 880):
        p.append(f'<rect x="{sx}" y="150" width="420" height="380" fill="none" stroke="#2f6fd0" stroke-width="10"/>')
        for sy in (260, 390):
            p.append(f'<rect x="{sx}" y="{sy}" width="420" height="10" fill="#e67e22"/>')
        for sy in (260, 390, 520):
            x = sx + 12
            while x < sx + 400:
                w = rng.randint(70, 110)
                h = rng.randint(60, 100)
                p.append(f'<rect x="{x}" y="{sy-h}" width="{w}" height="{h}" fill="#c9a46a" stroke="{INK}" stroke-width="2"/>')
                x += w + 8
    # cửa cuốn và biển 1番
    p.append('<rect x="380" y="200" width="300" height="320" fill="#b8bcc0" stroke="#555" stroke-width="6"/>'
             + ''.join(f'<path d="M380,{y} L680,{y}" stroke="#9a9ea3" stroke-width="3"/>' for y in range(215, 520, 16))
             + '<rect x="470" y="160" width="120" height="44" fill="#f1c40f" stroke="#555" stroke-width="3"/>'
             + _txt(530, 192, "1番", 28))
    # sàn bê tông + vạch an toàn
    p.append('<rect x="-200" y="520" width="1680" height="400" fill="#a3a7ab"/>'
             '<rect x="-200" y="548" width="1680" height="14" fill="#f1c40f"/>'
             + ''.join(f'<path d="M{x},548 L{x+20},562" stroke="#222" stroke-width="6"/>' for x in range(-200, 1480, 40)))
    p.append(_night(time, 0.35))
    return "".join(p)


@_reg
def zk_warehouse_fg(time="day"):
    # xe nâng bên trái, thùng hàng bên phải
    return (f'<rect x="-120" y="520" width="200" height="140" rx="10" fill="#f39c12" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="-60" y="430" width="120" height="100" fill="none" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="80" y="430" width="12" height="230" fill="#444"/><rect x="80" y="640" width="120" height="12" fill="#444"/>'
            f'<circle cx="-60" cy="668" r="34" fill="#333" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="40" cy="668" r="34" fill="#333" stroke="{INK}" stroke-width="4"/>'
            + ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#c9a46a" stroke="{INK}" stroke-width="3"/>'
                      for x, y, w, h in ((1100, 590, 150, 130), (1210, 520, 140, 200))))


# ------------------------------------------------------------------ bãi xếp hàng ban đêm sau động đất (LEVEL 5, 2011)
@_reg
def zk_loading_night(time="night"):
    p = ['<defs>' + _grad("zk_sky_d", "#04060c", "#141a2c") + '</defs>',
         f'<rect {FULL} fill="url(#zk_sky_d)"/>',
         # tường kho, 3 cửa xuất hàng với đuôi xe tải
         '<rect x="-200" y="120" width="1680" height="420" fill="#3b3f46"/>']
    for i, x in enumerate((60, 500, 940)):
        p.append(f'<rect x="{x}" y="200" width="300" height="300" fill="#ffe7a8" opacity="0.85"/>'
                 f'<rect x="{x+20}" y="250" width="260" height="250" fill="#e6e6e6" stroke="#222" stroke-width="5"/>'
                 f'<path d="M{x+150},250 L{x+150},500" stroke="#222" stroke-width="4"/>'
                 + _txt(x + 150, 236, f"{i+1}番", 24, "#222"))
    # hàng cứu trợ xếp chờ: nước, thực phẩm
    p.append(''.join(f'<rect x="{x}" y="{y}" width="110" height="70" fill="#d8c08a" stroke="{INK}" stroke-width="3"/>'
                     + _txt(x + 55, y + 46, s, 26, "#1f4f99")
                     for x, y, s in ((380, 470, "水"), (500, 470, "水"), (440, 400, "食料"), (820, 470, "毛布"))))
    p.append('<rect x="-200" y="540" width="1680" height="400" fill="#23262d"/>')
    # đèn pha và cọc tiêu
    p.append('<path d="M-200,60 L300,540 L-200,540 Z" fill="#fff7d6" opacity="0.10"/>'
             '<path d="M1480,60 L980,540 L1480,540 Z" fill="#fff7d6" opacity="0.10"/>'
             + ''.join(f'<path d="M{x},560 L{x+20},500 L{x+40},560 Z" fill="#ff7a1a" stroke="{INK}" stroke-width="2"/>'
                       f'<rect x="{x+10}" y="528" width="20" height="8" fill="white"/>' for x in (300, 900)))
    return "".join(p)


# ------------------------------------------------------------------ cầu thang kính trụ sở về đêm (LEVEL 6)
@_reg
def zk_glass_stairs(time="night"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_sky_g", "#060a18" if n else "#9fc2e4", "#1e2a4a" if n else "#e8f1fa") + '</defs>',
         f'<rect {FULL} fill="url(#zk_sky_g)"/>',
         _skyline(-200, 1480, 640, 616, n, 520)]
    # khung kính chéo và bậc thang thép đi lên chéo
    for gx in range(-200, 1480, 200):
        p.append(f'<rect x="{gx-5}" y="-200" width="10" height="1120" fill="#30384a"/>')
    p.append('<path d="M-200,700 L1480,120 L1480,170 L-200,750 Z" fill="#4a5266" stroke="#20242e" stroke-width="4"/>')
    p.append(''.join(f'<path d="M{x},{700-(x+200)*0.345} L{x},{740-(x+200)*0.345}" stroke="#20242e" stroke-width="3"/>'
                     for x in range(-160, 1480, 60)))
    p.append('<path d="M-200,620 L1480,40" stroke="#9aa6b8" stroke-width="6"/>')
    # biển thoát hiểm xanh
    p.append('<rect x="1060" y="420" width="150" height="70" fill="#1fa35a" stroke="#0e5a30" stroke-width="4"/>'
             + _txt(1135, 466, "非常口", 30, "#ffffff"))
    p.append(_night(time, 0.15))
    return "".join(p)


# ------------------------------------------------------------------ tầng văn phòng trụ sở về đêm, vắng người (LEVEL 6)
# v2 hình ảnh 11/12/2026: thay zk_glass_stairs cho câu 「誰もいないフロアで」 (cẩm nang: không cầu thang lúc tuyệt vọng;
# nỗi buồn diễn ra ở bàn làm việc). Khác nền văn phòng seri công sở: tầng mở sâu hun hút, đèn trần đã tắt,
# chỉ còn một vùng đèn bàn ấm ở giữa, cửa kính cao nhìn ra thành phố đêm, đồng hồ chỉ gần nửa đêm.
@_reg
def zk_night_floor(time="night"):
    p = ['<defs>' + _grad("zk_wall_nf", "#141b2e", "#0c1120") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_nf)"/>',
         # vách kính cao phía sau: thành phố đêm
         '<rect x="-200" y="70" width="1680" height="330" fill="#0a1124"/>',
         _skyline(-200, 1480, 400, 1606, True, 260), _skyline(-160, 1480, 400, 1607, True, 150)]
    for gx in range(-120, 1480, 200):
        p.append(f'<rect x="{gx-5}" y="70" width="10" height="330" fill="#1a2135"/>')
    p.append('<rect x="-200" y="62" width="1680" height="12" fill="#1a2135"/>')
    # trần: tấm đèn đã tắt xếp theo phối cảnh
    p.append('<rect x="-200" y="-200" width="1680" height="262" fill="#10162a"/>')
    for row, (y, w, h) in enumerate(((44, 150, 10), (20, 200, 14), (-8, 260, 18))):
        for x in range(-100 + row * 60, 1480, 320 - row * 20):
            p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#2a3248" stroke="#3a445e" stroke-width="2"/>')
    # biển tầng treo trần
    p.append('<rect x="980" y="88" width="220" height="50" rx="6" fill="#d9dee8" stroke="#5a6478" stroke-width="3"/>'
             + _txt(1090, 124, "事業本部 15F", 26, "#2b3550", "bold"))
    # đồng hồ treo: gần nửa đêm (11:50), không cần chữ
    p.append(f'<circle cx="220" cy="140" r="38" fill="#e8ecf2" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M220,140 L214,110 M220,140 L198,126" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
             + ''.join(f'<circle cx="{220+31*__import__("math").sin(a*0.5236):.0f}" cy="{140-31*__import__("math").cos(a*0.5236):.0f}" '
                       f'r="3" fill="{INK}"/>' for a in range(12)))
    # sàn thảm tối + đường phối cảnh
    p.append('<rect x="-200" y="400" width="1680" height="400" fill="#1c2232"/>')
    p.append(''.join(f'<path d="M640,380 L{x},760" stroke="#262d40" stroke-width="3"/>' for x in range(-600, 1900, 180)))
    # các dãy bàn trống xa dần: vách ngăn thấp, màn hình tắt, ghế trống
    for y, sc in ((410, 0.45), (452, 0.7)):
        x = -180 + (0 if sc < 0.6 else 70)
        while x < 1480:
            w = 150 * sc
            p.append(f'<rect x="{x:.0f}" y="{y-40*sc:.0f}" width="{w:.0f}" height="{40*sc:.0f}" fill="#39425a" stroke="#0a0e18" stroke-width="2"/>'
                     f'<rect x="{x+w*0.3:.0f}" y="{y-78*sc:.0f}" width="{w*0.4:.0f}" height="{36*sc:.0f}" rx="3" fill="#0e121c" stroke="#4a5470" stroke-width="2"/>'
                     f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{14*sc:.0f}" fill="#4b5470" stroke="#0a0e18" stroke-width="2"/>'
                     f'<rect x="{x+w*0.36:.0f}" y="{y-20*sc:.0f}" width="{w*0.28:.0f}" height="{44*sc:.0f}" rx="8" fill="#232a3c" stroke="#0a0e18" stroke-width="2"/>')
            x += w + 40 * sc
    # quầng đèn bàn ấm ở giữa (chỗ 佐藤 ngồi một mình)
    p.append(''.join(f'<ellipse cx="640" cy="480" rx="{rx}" ry="{rx*0.55:.0f}" fill="#ffd98a" opacity="0.07"/>'
                     for rx in (440, 360, 290, 220, 150)))
    return "".join(p)


@_reg
def zk_night_floor_fg(time="night"):
    # mép hai bàn trống gần máy ở hai góc: màn hình tắt, ghế trống (phối cảnh, không che người ở giữa)
    p = []
    for x0 in (-150, 1170):
        p.append(f'<rect x="{x0}" y="600" width="260" height="20" fill="#4b5470" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="{x0+10}" y="620" width="240" height="140" fill="#2c3346" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="{x0+85}" y="522" width="96" height="70" rx="5" fill="#0e121c" stroke="#5a6478" stroke-width="3"/>'
                 f'<rect x="{x0+126}" y="590" width="14" height="12" fill="#5a6478"/>')
    return "".join(p)


# ------------------------------------------------------------------ hội trường đại hội cổ đông (LEVEL 8)
@_reg
def zk_shareholders(time="day"):
    p = ['<defs>' + _grad("zk_wall_h", "#3a2a4a", "#1f1630") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_h)"/>',
         # sân khấu, băng rôn, bục phát biểu
         '<rect x="140" y="60" width="1000" height="90" fill="#f4f1ea" stroke="#b89b5a" stroke-width="6"/>',
         _txt(640, 122, "第79回 定時株主総会", 46, "#2b2238"),
         '<rect x="-200" y="470" width="1680" height="60" fill="#6b4a3a" stroke="#3a2418" stroke-width="3"/>',
         '<rect x="140" y="170" width="1000" height="300" fill="#2a2140"/>',
         ''.join(f'<rect x="{x}" y="230" width="150" height="160" rx="8" fill="#3a3058" stroke="#b89b5a" stroke-width="3"/>'
                 for x in (190, 380, 750, 940)),
         # cờ và hoa trên sân khấu
         '<rect x="1180" y="160" width="14" height="300" fill="#b89b5a"/>'
         '<rect x="1194" y="170" width="110" height="70" fill="#1f4f99" stroke="#999" stroke-width="2"/>'
         '<path d="M1232,222 L1249,186 L1266,222 Z" fill="#ffffff"/>',   # cờ công ty (hư cấu), không dùng quốc kỳ
         ''.join(f'<ellipse cx="{x}" cy="462" rx="70" ry="26" fill="#e8b4c8" stroke="#8a4a5a" stroke-width="3"/>' for x in (300, 980)),
         # đèn spot
         '<path d="M640,-40 L420,520 L860,520 Z" fill="#fff6d0" opacity="0.10"/>',
         '<rect x="-200" y="530" width="1680" height="400" fill="#4a3a5a"/>']
    return "".join(p)


@_reg
def zk_shareholders_fg(time="day"):
    # bục phát biểu có micro và lưng ghế khán giả
    seats = ''.join(f'<rect x="{x}" y="660" width="150" height="120" rx="20" fill="#7a1f2a" stroke="{INK}" stroke-width="3"/>'
                    for x in range(-200, 1480, 170))
    return (f'<rect x="1020" y="470" width="170" height="200" fill="#6b4a3a" stroke="{INK}" stroke-width="4"/>'
            '<rect x="1030" y="480" width="150" height="40" fill="#b89b5a"/>'
            f'<path d="M1105,470 L1090,420" stroke="{INK}" stroke-width="5"/><circle cx="1088" cy="414" r="9" fill="#333"/>'
            + seats)


# ------------------------------------------------------------------ hội trường toàn công ty, lễ nhậm chức (LEVEL 9)
@_reg
def zk_all_hands(time="day"):
    rng = random.Random(9)
    p = ['<defs>' + _grad("zk_wall_a", "#f2efe8", "#ddd6c8") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_a)"/>',
         # màn chiếu lớn và băng rôn
         '<rect x="300" y="40" width="680" height="300" rx="6" fill="#1c2a44" stroke="#8d877a" stroke-width="8"/>',
         _txt(640, 150, "新社長 就任のごあいさつ", 46, "#ffffff"),
         _txt(640, 220, "全社員集会", 34, "#9fd0ff", "bold"),
         '<path d="M360,300 L920,300" stroke="#9fd0ff" stroke-width="4"/>',
         # ánh đèn trần dạng lưới
         ''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff3c4"/>' for x in range(40, 1280, 120) for y in (20, 380)),
         '<rect x="-200" y="430" width="1680" height="400" fill="#b9ad97"/>']
    # đám đông nhân viên (bóng lưng) phía xa
    for row, (y, s) in enumerate(((440, 0.55), (470, 0.7))):
        x = -180 + row * 40
        while x < 1480:
            col = rng.choice(["#2b3140", "#3a3f4c", "#4a3f3a", "#303a4a"])
            p.append(f'<circle cx="{x}" cy="{y}" r="{22*s:.0f}" fill="{col}"/>'
                     f'<rect x="{x-30*s:.0f}" y="{y+18*s:.0f}" width="{60*s:.0f}" height="{70*s:.0f}" rx="12" fill="{col}"/>')
            x += int(rng.randint(60, 80) * s) + 30
    return "".join(p)


# ------------------------------------------------------------------ phòng tác chiến của nhóm, 2008 (LEVEL 4)
@_reg
def zk_war_room(time="night"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_wall_w", "#d8dde3", "#b7c0ca") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_w)"/>',
         # bảng trắng lớn: bản đồ Nhật Bản cách điệu + danh sách 新規100社
         '<rect x="120" y="60" width="1040" height="380" fill="#fbfbf8" stroke="#6b7480" stroke-width="8"/>',
         _txt(330, 110, "新規開拓 100社", 40, "#c0392b"),
         '<path d="M760,380 C720,330 760,300 800,280 C840,250 860,210 900,190 C930,170 960,120 1000,110 '
         'C1030,100 1060,130 1040,160 C1010,200 980,240 950,270 C920,300 880,330 840,360 C810,380 790,400 760,380 Z" '
         'fill="#dfeedd" stroke="#5a8a50" stroke-width="4"/>',
         '<path d="M1010,95 C1040,70 1090,60 1110,80 C1100,100 1060,110 1030,108 Z" fill="#dfeedd" stroke="#5a8a50" stroke-width="4"/>']
    rng = random.Random(2008)
    for _ in range(26):
        x, y = rng.randint(780, 1050), rng.randint(130, 370)
        p.append(f'<circle cx="{x}" cy="{y}" r="7" fill="#e74c3c" stroke="{INK}" stroke-width="2"/>')
    for i in range(6):
        p.append(f'<rect x="160" y="{140+i*46}" width="24" height="24" fill="white" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="200" y="{148+i*46}" width="{rng.randint(240, 420)}" height="10" rx="5" fill="#9aa6b3"/>')
        if i < 4:
            p.append(f'<path d="M164,{152+i*46} L172,{160+i*46} L184,{142+i*46}" stroke="#2f6fd0" stroke-width="4" fill="none"/>')
    p.append('<rect x="-200" y="470" width="1680" height="400" fill="#7d8792"/>')
    p.append(_night(time, 0.22))
    return "".join(p)


@_reg
def zk_war_room_fg(time="night"):
    # bàn dài đầy giấy tờ, laptop mở, cốc cà phê
    return ('<rect x="-200" y="612" width="1680" height="400" fill="#c9ccd1"/>'
            '<rect x="-200" y="604" width="1680" height="12" fill="#e1e4e8" stroke="#8d939c" stroke-width="2"/>'
            f'<path d="M980,610 L1000,540 L1130,540 L1120,610 Z" fill="#3d4350" stroke="{INK}" stroke-width="3"/>'
            '<path d="M1004,548 L1124,548 L1114,600 L994,600 Z" fill="#9fd0ff" opacity="0.8"/>'
            + ''.join(f'<rect x="{x}" y="{y}" width="120" height="24" fill="#fbfbf8" stroke="#9a9a9a" stroke-width="2" '
                      f'transform="rotate({r} {x+60} {y+12})"/>' for x, y, r in ((120, 620, -6), (260, 626, 4), (420, 622, -2)))
            + f'<rect x="200" y="572" width="44" height="46" rx="6" fill="white" stroke="{INK}" stroke-width="3"/>'
            + _night(time, 0.15))


# ================================================================== s03_uchu 「宇宙飛行士になるまで」 (v2a, 12/12/2026)
# Mọi thiết kế tàu, trạm, máy bay đều là chung chung: không logo, không cờ, không tên cơ quan/tàu thật.
import math as _m


def _rr(x, y, w, h, rx, fill, stroke=INK, sw=4, extra=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" {extra}/>')


def _stars(seed, x0, y0, x1, y1, n, r=(1.2, 2.6), clip=None):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if clip and not clip(x, y):
            continue
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(*r):.1f}" fill="#ffffff" '
                   f'opacity="{rng.uniform(0.45, 1):.2f}"/>')
    return "".join(out)


def _panel_buttons(x0, y0, cols, rows, dx, dy, seed, r=6):
    rng = random.Random(seed)
    out = []
    for i in range(cols):
        for j in range(rows):
            c = rng.choice(["#e74c3c", "#f1c40f", "#2ecc71", "#5dade2", "#ecf0f1", "#ecf0f1", "#95a5a6"])
            out.append(f'<circle cx="{x0+i*dx}" cy="{y0+j*dy}" r="{r}" fill="{c}" stroke="{INK}" stroke-width="2"/>')
    return "".join(out)


def _mini_screen(x, y, w, h, seed, kind="bars"):
    rng = random.Random(seed)
    p = [_rr(x, y, w, h, 6, "#0f1a24", "#2a3440", 5)]
    if kind == "bars":
        n = 5
        for i in range(n):
            bh = rng.uniform(0.2, 0.8) * (h - 24)
            p.append(f'<rect x="{x+12+i*(w-24)/n:.0f}" y="{y+h-12-bh:.0f}" width="{(w-24)/n-6:.0f}" height="{bh:.0f}" fill="#3fd17a"/>')
    elif kind == "wave":
        pts = " ".join(f"{x+10+k*(w-20)/24:.0f},{y+h/2+_m.sin(k*0.9+seed)*h*0.28:.0f}" for k in range(25))
        p.append(f'<polyline points="{pts}" stroke="#58c0ff" stroke-width="3" fill="none"/>')
    elif kind == "ring":
        r = min(w, h) * 0.32
        p.append(f'<circle cx="{x+w/2:.0f}" cy="{y+h/2:.0f}" r="{r:.0f}" stroke="#2a4a5a" stroke-width="7" fill="none"/>'
                 f'<path d="M{x+w/2:.0f},{y+h/2-r:.0f} A{r:.0f},{r:.0f} 0 0 1 {x+w/2+r:.0f},{y+h/2:.0f}" stroke="#f5b041" '
                 f'stroke-width="7" fill="none"/>')
    elif kind == "lines":
        for i in range(4):
            p.append(f'<rect x="{x+12}" y="{y+14+i*(h-24)/4:.0f}" width="{rng.randint(int(w*0.3), int(w*0.75))}" height="5" rx="2" fill="#7fd6a8"/>')
    return "".join(p)


# ------------------------------------------------------------------ buồng lái tàu vũ trụ trước phóng (mở đầu, L10)
@_reg
def zk_capsule(time="day"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_wall_cp", "#dfe3e8", "#b9c0c9") + _grad("zk_sky_cp", "#0c1630" if n else "#9ccbf0",
                                                                         "#2b3d66" if n else "#fbe6c8")
         + '<radialGradient id="zk_vig_cp" cx="0.5" cy="0.45" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/>'
           '<stop offset="1" stop-color="#000" stop-opacity="0.45"/></radialGradient></defs>',
         f'<rect {FULL} fill="url(#zk_wall_cp)"/>']
    # vách khoang hình nón: các tấm ốp hội tụ về phía sau, đường viền đậm
    p.append('<path d="M-200,-200 L1480,-200 L1480,720 L-200,720 Z" fill="url(#zk_wall_cp)"/>')
    for x0, x1 in ((-200, 250), (1480, 1030)):
        p.append(f'<path d="M{x0},-60 L{x1},120 L{x1},560 L{x0},760 Z" fill="#c9cfd7" stroke="#7d8692" stroke-width="4"/>')
        for k in (0.33, 0.66):
            xa = x0 + (x1 - x0) * k
            p.append(f'<path d="M{xa:.0f},{-60+180*k:.0f} L{xa:.0f},{760-200*k:.0f}" stroke="#9aa3ae" stroke-width="3"/>')
    # bảng điều khiển hình vòm trên cao (màn hình, công tắc, không chữ)
    p.append('<path d="M120,-40 L1160,-40 L1110,210 Q640,250 170,210 Z" fill="#4a525e" stroke="#20252c" stroke-width="6"/>'
             '<path d="M170,210 Q640,250 1110,210" stroke="#7d8692" stroke-width="5" fill="none"/>')
    p.append(_mini_screen(220, 40, 170, 110, 1, "wave") + _mini_screen(420, 26, 190, 120, 2, "ring")
             + _mini_screen(670, 26, 190, 120, 3, "bars") + _mini_screen(890, 40, 170, 110, 4, "lines"))
    p.append(_panel_buttons(250, 172, 10, 2, 22, 20, 5, 5) + _panel_buttons(800, 172, 10, 2, 22, 20, 6, 5))
    p.append(''.join(f'<rect x="{x}" y="166" width="10" height="26" rx="3" fill="#d5d9de" stroke="{INK}" stroke-width="2" '
                     f'transform="rotate(-20 {x+5} 179)"/>' for x in range(560, 730, 28)))
    # hai cửa sổ tròn: trời sáng sớm, một thanh giàn của tháp phóng
    for cx, cy in ((120, 330), (1160, 330)):
        p.append(f'<circle cx="{cx}" cy="{cy}" r="96" fill="#6b737e" stroke="{INK}" stroke-width="6"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="74" fill="url(#zk_sky_cp)" stroke="#2a2f36" stroke-width="5"/>')
        if n:
            p.append(_stars(cx, cx - 60, cy - 60, cx + 60, cy + 20, 14, clip=lambda x, y, a=cx, b=cy: (x-a)**2+(y-b)**2 < 64**2))
        else:
            p.append(f'<ellipse cx="{cx-18}" cy="{cy+10}" rx="40" ry="10" fill="#ffffff" opacity="0.8"/>'
                     f'<ellipse cx="{cx+24}" cy="{cy+30}" rx="30" ry="8" fill="#ffffff" opacity="0.7"/>')
        sx = cx + (40 if cx < 640 else -40)
        p.append(f'<path d="M{sx},{cy-72} L{sx},{cy+72} M{sx-14},{cy-72} L{sx-14},{cy+72}" stroke="#3a3f46" stroke-width="6"/>'
                 + ''.join(f'<path d="M{sx-14},{cy-60+k*34} L{sx},{cy-26+k*34}" stroke="#3a3f46" stroke-width="4"/>' for k in range(4))
                 + f'<path d="M{cx-58},{cy-40} L{cx-30},{cy-62}" stroke="#ffffff" stroke-width="7" opacity="0.5" stroke-linecap="round"/>')
        for a in range(8):
            bx, by = cx + 86 * _m.cos(a * _m.pi / 4), cy + 86 * _m.sin(a * _m.pi / 4)
            p.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="4" fill="#3a3f46"/>')
    # ghế ngả hai bên (trống) và ghế giữa sau lưng nhân vật: lưng ghế + tựa đầu trơn
    for x, s in ((330, 0.78), (950, 0.78)):
        w, h = 210 * s, 330 * s
        p.append(f'<g transform="translate({x},{560}) scale({s})">'
                 f'<path d="M-115,-20 L-100,-360 Q0,-385 100,-360 L115,-20 Z" fill="#6f7884" stroke="{INK}" stroke-width="6"/>'
                 f'<path d="M-80,-40 L-72,-330 Q0,-350 72,-330 L80,-40 Z" fill="#8a939e"/>'
                 f'<path d="M-60,-330 L-20,-120 M60,-330 L20,-120" stroke="#34495e" stroke-width="14"/>'
                 f'<rect x="-20" y="-132" width="40" height="30" rx="6" fill="#bfc5cc" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="-130" y="-40" width="260" height="40" rx="12" fill="#5d6570" stroke="{INK}" stroke-width="6"/></g>')
    p.append(f'<path d="M500,600 L512,250 Q640,226 768,250 L780,600 Z" fill="#6f7884" stroke="{INK}" stroke-width="6"/>'
             f'<path d="M530,590 L540,268 Q640,250 740,268 L750,590 Z" fill="#8a939e"/>'
             f'<path d="M560,250 Q560,170 640,166 Q720,170 720,250 Z" fill="#7b8490" stroke="{INK}" stroke-width="6"/>')
    # sàn tối, đèn trần mảnh
    p.append('<rect x="-200" y="600" width="1680" height="400" fill="#4a525e"/>')
    p.append(f'<rect {FULL} fill="url(#zk_vig_cp)"/>')
    p.append(_night(time, 0.18))
    return "".join(p)


@_reg
def zk_capsule_fg(time="day"):
    # đệm ngồi + tay vịn trước người (người đứng ở x=640 trông như đang ngồi trong ghế) và dây đai 4 điểm qua vai
    return (f'<path d="M470,560 L810,560 L830,740 L450,740 Z" fill="#5d6570" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M480,566 Q640,590 800,566" stroke="#8a939e" stroke-width="8" fill="none"/>'
            + ''.join(f'<rect x="{x}" y="520" width="56" height="200" rx="14" fill="#6f7884" stroke="{INK}" stroke-width="6"/>'
                      f'<rect x="{x+8}" y="530" width="40" height="22" rx="6" fill="#bfc5cc" stroke="{INK}" stroke-width="3"/>'
                      for x in (438, 786))
            + f'<path d="M598,372 L622,540 M682,372 L658,540" stroke="#1d1f24" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M598,372 L622,540 M682,372 L658,540" stroke="#34495e" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M540,560 L640,548 L740,560" stroke="#1d1f24" stroke-width="22" fill="none" stroke-linecap="round"/>'
            f'<path d="M540,560 L640,548 L740,560" stroke="#34495e" stroke-width="14" fill="none" stroke-linecap="round"/>'
            f'<circle cx="640" cy="546" r="22" fill="#c9ced6" stroke="{INK}" stroke-width="5"/>'
            f'<circle cx="640" cy="546" r="9" fill="#7d8692"/>'
            + _night(time, 0.18))


# ------------------------------------------------------------------ căn hộ 1K đêm khuya (L2, viết hồ sơ)
@_reg
def zk_home_night(time="night"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_wall_hn", "#3b3446" if n else "#efe6d6", "#2a2534" if n else "#e0d4bf")
         + _grad("zk_sky_hn", "#070b1a" if n else "#a9cbe8", "#1d2846" if n else "#e8f1f8") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_hn)"/>',
         # cửa sổ lớn, rèm mở, thành phố đêm thấp phía dưới
         '<rect x="300" y="60" width="680" height="360" fill="url(#zk_sky_hn)" stroke="#d9d2c4" stroke-width="12"/>',
         _skyline(306, 974, 414, 1203, n, 110)]
    if n:
        p.append('<circle cx="880" cy="130" r="30" fill="#fff4cf"/><circle cx="868" cy="122" r="30" fill="#141c34"/>'
                 + _stars(120, 310, 70, 970, 260, 26, (1, 2)))
    p.append('<rect x="634" y="60" width="12" height="360" fill="#d9d2c4"/>')
    for x, d in ((250, 1), (1030, -1)):   # rèm vải gấp nếp
        p.append(f'<path d="M{x},40 L{x+90*d},40 Q{x+60*d},230 {x+100*d},440 L{x},440 Z" fill="#6c8cbf" stroke="{INK}" stroke-width="4"/>'
                 + ''.join(f'<path d="M{x+k*d},48 Q{x+k*d-6*d},240 {x+k*d+6*d},430" stroke="#4f6c9a" stroke-width="3" fill="none"/>'
                           for k in (26, 52)))
    p.append(f'<rect x="230" y="30" width="820" height="14" rx="6" fill="#8a7a66" stroke="{INK}" stroke-width="3"/>')
    # lịch treo tường tháng 3
    p.append(f'<rect x="70" y="120" width="140" height="170" fill="#fbfaf6" stroke="{INK}" stroke-width="4"/>'
             f'<rect x="70" y="120" width="140" height="44" fill="#c0392b"/>' + _txt(140, 154, "3月", 30, "#ffffff")
             + ''.join(f'<rect x="{82+i*18}" y="{176+j*20}" width="12" height="12" fill="{"#e74c3c" if (i, j) == (3, 4) else "#b9b4a8"}"/>'
                       for i in range(7) for j in range(5))
             + f'<circle cx="140" cy="116" r="6" fill="#555"/>')
    # kệ sách thấp bên trái + giường góc trái
    p.append(f'<rect x="40" y="350" width="200" height="200" fill="#7a5a3e" stroke="{INK}" stroke-width="4"/>'
             + ''.join(f'<rect x="{52+i*22}" y="{372 if i % 3 else 380}" width="18" height="{70 if i % 3 else 62}" fill="{c}" stroke="{INK}" stroke-width="2"/>'
                       for i, c in enumerate(("#c0392b", "#2f6fd0", "#e6b830", "#27ae60", "#8e44ad", "#d35400", "#7f8c8d", "#2c3e50")))
             + f'<path d="M40,446 L240,446" stroke="{INK}" stroke-width="4"/>'
             + f'<rect x="60" y="462" width="70" height="80" rx="6" fill="#e6dccb" stroke="{INK}" stroke-width="3"/>')
    # bàn bên phải sát cửa sổ: laptop sáng, đèn bàn vàng, cốc cà phê
    p.append(f'<rect x="1010" y="440" width="300" height="20" fill="#a7835c" stroke="{INK}" stroke-width="4"/>'
             f'<rect x="1030" y="460" width="16" height="140" fill="#7a5a3e"/><rect x="1270" y="460" width="16" height="140" fill="#7a5a3e"/>'
             f'<path d="M1060,438 L1070,350 L1190,350 L1186,438 Z" fill="#3d4350" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M1078,360 L1180,360 L1178,428 L1074,428 Z" fill="#bfe3ff"/>'
             + ''.join(f'<rect x="1086" y="{372+k*14}" width="{60+((k*37) % 30)}" height="5" rx="2" fill="#5d8fc8"/>' for k in range(4))
             + f'<path d="M1040,440 L1210,440" stroke="#5a606c" stroke-width="8"/>'
             f'<path d="M1080,438 L1230,370 L1250,440 Z" fill="#bfe3ff" opacity="0.10"/>'
             f'<path d="M1240,438 L1240,330 L1210,300" stroke="#444" stroke-width="6" fill="none"/>'
             f'<path d="M1180,300 L1240,300 L1230,270 L1192,270 Z" fill="#e6b830" stroke="{INK}" stroke-width="3"/>'
             f'<path d="M1180,300 L1110,440 L1290,440 L1240,300 Z" fill="#ffd98a" opacity="0.16"/>'
             f'<rect x="1250" y="408" width="30" height="32" rx="4" fill="#f4efe6" stroke="{INK}" stroke-width="3"/>'
             f'<path d="M1258,400 q5,-8 0,-14" stroke="#ccc" stroke-width="3" fill="none"/>')
    # quầng đèn ấm sau lưng nhân vật
    p.append(''.join(f'<ellipse cx="640" cy="470" rx="{r}" ry="{r*0.6:.0f}" fill="#ffd98a" opacity="0.05"/>' for r in (420, 320, 230)))
    p.append(f'<rect x="-200" y="540" width="1680" height="400" fill="{"#4a3e34" if n else "#b89a74"}"/>'
             + ''.join(f'<path d="M{x},540 L{x-120},720" stroke="{"#3e342c" if n else "#a68a66"}" stroke-width="3"/>' for x in range(-100, 1600, 140)))
    p.append(_night(time, 0.12))
    return "".join(p)


# ------------------------------------------------------------------ hội trường thi (L3)
@_reg
def zk_exam_hall(time="day"):
    rng = random.Random(33)
    p = ['<defs>' + _grad("zk_wall_eh", "#efe9dc", "#dcd3c0") + _grad("zk_sky_eh", "#9cc6ea", "#e9f3fb") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_eh)"/>']
    # bảng đen phía trước + chữ 試験中
    p.append(f'<rect x="230" y="70" width="800" height="200" fill="#2f4a3a" stroke="#7a5a3e" stroke-width="12"/>'
             f'<rect x="230" y="268" width="800" height="10" fill="#7a5a3e"/>'
             + _rr(270, 100, 210, 80, 4, "#fbfaf4", "#c0392b", 6) + _txt(375, 158, "試験中", 46, "#c0392b")
             + f'<path d="M800,120 L980,120 M800,156 L930,156" stroke="#e8efe8" stroke-width="5" opacity="0.6" stroke-linecap="round"/>'
             + f'<rect x="900" y="272" width="60" height="10" fill="#f4f4f0"/>')
    # đồng hồ treo tường
    p.append(f'<circle cx="1120" cy="140" r="44" fill="white" stroke="{INK}" stroke-width="5"/>'
             f'<path d="M1120,140 L1120,110 M1120,140 L1144,148" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
             + ''.join(f'<circle cx="{1120+36*_m.sin(a*_m.pi/6):.0f}" cy="{140-36*_m.cos(a*_m.pi/6):.0f}" r="3" fill="{INK}"/>' for a in range(12)))
    # biển 選抜試験 会場 trên giá
    p.append(f'<rect x="60" y="150" width="150" height="200" fill="#fbfaf4" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M80,350 L66,520 M190,350 L204,520" stroke="#555" stroke-width="6"/>'
             + _txt(135, 205, "選抜試験", 30, "#1f3a66") + _txt(135, 268, "会場", 40, "#1f3a66")
             + f'<path d="M80,296 L190,296" stroke="#1f3a66" stroke-width="3"/>')
    # cửa sổ tường phải, nắng hắt
    for x in (1150, 1240):
        p.append(f'<rect x="{x}" y="250" width="80" height="200" fill="url(#zk_sky_eh)" stroke="#9a9182" stroke-width="6"/>')
    p.append('<path d="M1150,450 L1320,450 L900,720 L560,720 Z" fill="#fff6d8" opacity="0.16"/>')
    p.append('<rect x="-200" y="420" width="1680" height="400" fill="#b59a74"/>')
    p.append(''.join(f'<path d="M640,400 L{x},760" stroke="#a68a66" stroke-width="3"/>' for x in range(-700, 2000, 160)))
    # các dãy bàn dài và thí sinh ngồi quay lưng (bóng)
    for y, s in ((440, 0.5), (480, 0.66)):
        x = -160 + (40 if s > 0.6 else 0)
        while x < 1460:
            w = 300 * s
            col = rng.choice(["#2b3140", "#3a3f4c", "#303a4a", "#4a3f3a"])
            if rng.random() < 0.8:
                for k in (0.3, 0.7):
                    hx = x + w * k
                    p.append(f'<circle cx="{hx:.0f}" cy="{y-58*s:.0f}" r="{20*s:.0f}" fill="{col}"/>'
                             f'<rect x="{hx-26*s:.0f}" y="{y-42*s:.0f}" width="{52*s:.0f}" height="{50*s:.0f}" rx="10" fill="{col}"/>')
            p.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{14*s:.0f}" fill="#d9c7a4" stroke="#5a4630" stroke-width="2"/>'
                     f'<rect x="{x+6:.0f}" y="{y+14*s:.0f}" width="{w-12:.0f}" height="{40*s:.0f}" fill="#a88a62" stroke="#5a4630" stroke-width="2"/>')
            x += w + 60 * s
    p.append(_night(time, 0.25))
    return "".join(p)


# ------------------------------------------------------------------ phòng khám tuyển chọn (L4, L5)
@_reg
def zk_clinic(time="day"):
    p = ['<defs>' + _grad("zk_wall_cl", "#eef6f3", "#d9e8e3") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_cl)"/>',
         # đèn trần trắng
         ''.join(f'<rect x="{x}" y="-10" width="220" height="26" rx="6" fill="#ffffff" stroke="#b9c9c4" stroke-width="3"/>' for x in (120, 940)),
         '<rect x="-200" y="80" width="1680" height="10" fill="#c9dcd6"/>']
    # thanh treo rèm + rèm xanh nhạt bên trái, giường khám
    p.append(f'<rect x="-200" y="96" width="560" height="8" fill="#8fa6a0"/>'
             + ''.join(f'<path d="M{x},104 Q{x+20},300 {x},520 L{x+48},520 Q{x+30},300 {x+48},104 Z" fill="#a9d8cf" stroke="#5f9a8f" stroke-width="3"/>'
                       for x in range(-200, 120, 48)))
    p.append(f'<rect x="110" y="390" width="300" height="40" rx="10" fill="#ffffff" stroke="{INK}" stroke-width="4"/>'
             f'<rect x="110" y="380" width="300" height="20" rx="8" fill="#9fd3e6" stroke="{INK}" stroke-width="3"/>'
             f'<rect x="120" y="356" width="90" height="34" rx="12" fill="#ffffff" stroke="{INK}" stroke-width="3"/>'
             f'<path d="M130,430 L130,540 M390,430 L390,540" stroke="#7a8a86" stroke-width="10"/>'
             f'<path d="M120,500 L400,500" stroke="#7a8a86" stroke-width="6"/>')
    # bảng thị lực vòng Landolt (chỉ có vòng C, không chữ) và thước đo chiều cao
    p.append(f'<rect x="900" y="110" width="170" height="250" fill="#ffffff" stroke="{INK}" stroke-width="4"/>')
    gaps = [0, 1, 2, 3]
    for row, (y, r, cnt) in enumerate(((150, 18, 1), (200, 12, 2), (240, 9, 3), (276, 7, 4), (306, 5, 5), (330, 4, 6))):
        for k in range(cnt):
            x = 985 + (k - (cnt - 1) / 2) * (r * 3.2)
            rot = gaps[(row + k) % 4] * 90
            p.append(f'<g transform="rotate({rot} {x:.0f} {y})"><circle cx="{x:.0f}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="{max(2, r*0.4):.1f}"/>'
                     f'<rect x="{x+r*0.5:.0f}" y="{y-r*0.2:.1f}" width="{r:.0f}" height="{r*0.4:.1f}" fill="#ffffff"/></g>')
    p.append(f'<rect x="1150" y="80" width="26" height="460" fill="#f4f1e8" stroke="{INK}" stroke-width="3"/>'
             + ''.join(f'<path d="M1150,{y} l{12 if (y // 20) % 5 else 20},0" stroke="{INK}" stroke-width="2"/>' for y in range(100, 540, 20))
             + f'<rect x="1130" y="160" width="70" height="12" rx="4" fill="#9aa3a8" stroke="{INK}" stroke-width="2"/>')
    # xe đẩy có máy điện tim + máy đo huyết áp
    p.append(f'<rect x="760" y="360" width="160" height="16" rx="4" fill="#d9dee2" stroke="{INK}" stroke-width="3"/>'
             f'<rect x="770" y="376" width="140" height="120" fill="#e9edf0" stroke="{INK}" stroke-width="3"/>'
             f'<path d="M780,496 L780,540 M900,496 L900,540" stroke="#7a8a86" stroke-width="6"/>'
             + _rr(770, 250, 140, 106, 8, "#2a3440", INK, 4) + _rr(780, 260, 120, 72, 4, "#0f1a24", "#0f1a24", 1)
             + f'<polyline points="784,300 806,300 812,286 818,316 824,300 846,300 852,282 858,318 864,300 896,300" stroke="#3fd17a" stroke-width="3" fill="none"/>'
             + f'<rect x="790" y="420" width="70" height="46" rx="6" fill="#ffffff" stroke="{INK}" stroke-width="3"/>'
             f'<circle cx="825" cy="443" r="14" fill="#f4f1e8" stroke="{INK}" stroke-width="2"/>'
             f'<path d="M860,446 Q880,470 870,500" stroke="#2f6fd0" stroke-width="5" fill="none"/>')
    # sàn gạch sáng
    p.append('<rect x="-200" y="540" width="1680" height="400" fill="#cfdcd8"/>'
             + ''.join(f'<path d="M{x},540 L{x-160},720" stroke="#bccbc6" stroke-width="3"/>' for x in range(-100, 1600, 130))
             + '<path d="M-200,600 L1480,600 M-200,670 L1480,670" stroke="#bccbc6" stroke-width="3"/>')
    p.append(_night(time, 0.25))
    return "".join(p)


# ------------------------------------------------------------------ bên trong cơ sở khép kín (L6, day + night)
@_reg
def zk_isolation(time="day"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_wall_is", "#e6e9ec", "#c8ced5") + _grad("zk_end_is", "#f1f3f5", "#dde1e6")
         + '<radialGradient id="zk_lamp_is" cx="0.5" cy="0" r="0.9"><stop offset="0" stop-color="#ffe9b8" stop-opacity="0.35"/>'
           '<stop offset="1" stop-color="#ffe9b8" stop-opacity="0"/></radialGradient></defs>',
         f'<rect {FULL} fill="url(#zk_wall_is)"/>']
    # khoang hình trụ nhìn dọc trục: các vành sườn đồng tâm hội tụ vào vách cuối
    for k, (w, h, col) in enumerate(((1900, 1240, "#bfc6ce"), (1560, 1000, "#cdd3d9"), (1300, 820, "#d7dce1"))):
        p.append(f'<rect x="{640-w/2:.0f}" y="{300-h/2:.0f}" width="{w}" height="{h}" rx="{h*0.42:.0f}" fill="{col}" '
                 f'stroke="#8d96a1" stroke-width="{10-k*2}"/>')
    # vách cuối: hình tròn lớn sáng
    p.append(f'<rect x="150" y="-10" width="980" height="590" rx="250" fill="url(#zk_end_is)" stroke="#7d8692" stroke-width="6"/>')
    # các tấm ốp trên vách cuối (đường mảnh, không rối)
    p.append('<path d="M150,250 L1130,250" stroke="#cdd2d8" stroke-width="3"/>')
    # bảng trắng lớn ở giữa-phải (cần cho câu 「ボードの前に立った」), nội dung dồn sang phải, trên đầu nhân vật trống
    p.append(f'<rect x="520" y="70" width="460" height="250" rx="6" fill="#fbfcfd" stroke="#6b7480" stroke-width="7"/>'
             f'<rect x="520" y="320" width="460" height="10" fill="#9aa3ae"/>')
    for i in range(4):   # bảng tiến độ: 4 hàng, thanh màu, nam châm
        y = 110 + i * 50
        p.append(f'<rect x="800" y="{y-14}" width="150" height="28" fill="none" stroke="#9aa6b3" stroke-width="3"/>'
                 f'<rect x="800" y="{y-14}" width="{(40, 150, 90, 20)[i]}" height="28" fill="{("#e74c3c", "#2ecc71", "#f1c40f", "#e74c3c")[i]}" opacity="0.8"/>'
                 f'<circle cx="782" cy="{y}" r="8" fill="#2f6fd0"/>')
    p.append(''.join(f'<rect x="{x}" y="{y}" width="38" height="38" fill="{c}" stroke="#b39b3a" stroke-width="2" transform="rotate({r} {x+19} {y+19})"/>'
                     for x, y, c, r in ((860, 270, "#fff38a", -4), (910, 266, "#ffc0d0", 5), (556, 90, "#fff38a", 3))))
    p.append('<path d="M570,290 C600,270 640,300 690,278" stroke="#2f6fd0" stroke-width="4" fill="none"/>')
    # cửa dày kiểu két sắt bên phải: vành tròn, bánh xe khoá, chốt
    p.append(f'<circle cx="1090" cy="330" r="150" fill="#9aa3ae" stroke="{INK}" stroke-width="6"/>'
             f'<circle cx="1090" cy="330" r="124" fill="#b7bfc8" stroke="{INK}" stroke-width="5"/>'
             + ''.join(f'<circle cx="{1090+138*_m.cos(a*_m.pi/6):.0f}" cy="{330+138*_m.sin(a*_m.pi/6):.0f}" r="6" fill="#5d6570"/>' for a in range(12))
             + f'<circle cx="1090" cy="330" r="56" fill="none" stroke="#3a3f46" stroke-width="12"/>'
             + ''.join(f'<path d="M1090,330 L{1090+56*_m.cos(a*_m.pi/3):.0f},{330+56*_m.sin(a*_m.pi/3):.0f}" stroke="#3a3f46" stroke-width="10"/>' for a in range(6))
             + f'<circle cx="1090" cy="330" r="16" fill="#3a3f46"/>'
             + f'<rect x="950" y="310" width="30" height="40" rx="6" fill="#5d6570" stroke="{INK}" stroke-width="3"/>')
    # giường tầng bên trái, rèm kéo một nửa
    for y in (150, 330):
        p.append(f'<rect x="-120" y="{y}" width="330" height="140" fill="#5d6570" stroke="{INK}" stroke-width="5"/>'
                 f'<rect x="-108" y="{y+12}" width="306" height="104" fill="#2c3340"/>'
                 f'<rect x="-100" y="{y+80}" width="290" height="36" rx="8" fill="#dfe6ee" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="120" y="{y+64}" width="70" height="30" rx="10" fill="#ffffff" stroke="{INK}" stroke-width="3"/>'
                 f'<path d="M-108,{y+12} L60,{y+12} L48,{y+116} L-108,{y+116} Z" fill="#7fa3c8" stroke="#4f6f94" stroke-width="3"/>'
                 + ''.join(f'<path d="M{x},{y+14} L{x-4},{y+114}" stroke="#4f6f94" stroke-width="2"/>' for x in (-60, -10, 30)))
    p.append(f'<path d="M216,150 L216,560" stroke="#3a3f46" stroke-width="8"/>'
             + ''.join(f'<path d="M216,{y} L250,{y}" stroke="#3a3f46" stroke-width="6"/>' for y in range(200, 540, 50)))
    # camera giám sát nhỏ trên trần
    p.append(f'<rect x="420" y="18" width="12" height="26" fill="#3a3f46"/>'
             f'<rect x="398" y="40" width="64" height="30" rx="8" fill="#e9ecef" stroke="{INK}" stroke-width="4" transform="rotate(12 430 55)"/>'
             f'<circle cx="452" cy="64" r="8" fill="#20252c"/><circle cx="410" cy="48" r="4" fill="#e74c3c"/>')
    # đồng hồ số trên vách
    p.append(_rr(360, 120, 120, 50, 6, "#14181e", INK, 4) + _txt(420, 157, "02:47" if n else "14:20", 32, "#5dfc8a" if n else "#ff6b5a", "bold"))
    # sàn lưới kim loại phẳng
    p.append('<path d="M-200,560 L1480,560 L1480,920 L-200,920 Z" fill="#8d96a1"/>'
             + ''.join(f'<path d="M{x},560 L{x-180},740" stroke="#7a838e" stroke-width="3"/>' for x in range(-100, 1600, 110))
             + '<path d="M-200,610 L1480,610 M-200,670 L1480,670" stroke="#7a838e" stroke-width="3"/>')
    # đèn trần dải dài
    p.append(f'<rect x="440" y="-6" width="400" height="16" rx="8" fill="{"#7d8692" if n else "#ffffff"}" stroke="#7d8692" stroke-width="3"/>')
    if n:
        p.append('<rect x="-200" y="-200" width="1680" height="1120" fill="#0a1022" opacity="0.5"/>'
                 '<rect x="-200" y="-200" width="1680" height="1120" fill="url(#zk_lamp_is)"/>'
                 '<ellipse cx="640" cy="520" rx="520" ry="200" fill="#ffd98a" opacity="0.06"/>'
                 + _rr(360, 120, 120, 50, 6, "#14181e", INK, 4) + _txt(420, 157, "02:47", 32, "#5dfc8a", "bold")
                 + '<circle cx="410" cy="48" r="5" fill="#ff3b30"/>')
    else:
        p.append('<rect x="-200" y="-200" width="1680" height="1120" fill="url(#zk_lamp_is)"/>')
    return "".join(p)


@_reg
def zk_isolation_fg(time="day"):
    # bàn tròn chung ở góc phải phía trước (không che hai người đứng ở x=330 và 640): cốc, giấy
    p = (f'<ellipse cx="1110" cy="610" rx="230" ry="56" fill="#e9ecef" stroke="{INK}" stroke-width="6"/>'
         f'<path d="M880,610 L880,636 A230,56 0 0 0 1340,636 L1340,610" fill="#c9cfd7" stroke="{INK}" stroke-width="6"/>'
         f'<rect x="1090" y="660" width="40" height="120" fill="#9aa3ae" stroke="{INK}" stroke-width="5"/>'
         f'<rect x="960" y="574" width="34" height="38" rx="5" fill="#ffffff" stroke="{INK}" stroke-width="3"/>'
         f'<rect x="1150" y="590" width="90" height="26" fill="#fbfbf8" stroke="#9a9a9a" stroke-width="2" transform="rotate(-8 1195 603)"/>'
         f'<rect x="1040" y="584" width="80" height="22" fill="#fbfbf8" stroke="#9a9a9a" stroke-width="2" transform="rotate(6 1080 595)"/>')
    return p + ('<rect x="-200" y="-200" width="1680" height="1120" fill="#0a1022" opacity="0.4"/>' if time != "day" else "")


# ------------------------------------------------------------------ phòng học huấn luyện (L8): bảng chữ Kirin
@_reg
def zk_classroom(time="day"):
    p = ['<defs>' + _grad("zk_wall_cr", "#e8edf2", "#d2dae2") + _grad("zk_sky_cr", "#8fc0ea", "#e6f2fb") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_cr)"/>']
    # bảng trắng: Привет + bảng chữ cái, dồn sang trái (giữa trống cho đầu nhân vật)
    p.append(f'<rect x="120" y="50" width="800" height="250" rx="6" fill="#fbfcfd" stroke="#6b7480" stroke-width="8"/>'
             f'<rect x="120" y="300" width="800" height="10" fill="#9aa3ae"/>'
             + _txt(330, 168, "Привет", 66, "#1f4f99", "bold")
             + _txt(330, 240, "А Б В Г Д", 40, "#c0392b", "bold")
             + f'<path d="M190,188 Q330,204 470,184" stroke="#1f4f99" stroke-width="4" fill="none"/>'
             f'<rect x="760" y="300" width="70" height="12" rx="4" fill="#2f6fd0"/>')
    # cửa sổ tường phải
    for x in (1010, 1150):
        p.append(f'<rect x="{x}" y="70" width="110" height="250" fill="url(#zk_sky_cr)" stroke="#8d96a1" stroke-width="8"/>'
                 f'<path d="M{x+55},70 L{x+55},320" stroke="#8d96a1" stroke-width="5"/>')
    # mô hình trạm vũ trụ chung chung treo trần: giàn + 4 tấm pin + module trụ
    p.append(f'<path d="M1080,-10 L1080,360" stroke="#555" stroke-width="2"/>'
             f'<g transform="translate(1080,410) rotate(-8)">'
             f'<rect x="-150" y="-6" width="300" height="12" fill="#9aa3ae" stroke="{INK}" stroke-width="3"/>'
             + ''.join(f'<rect x="{x}" y="{y}" width="60" height="30" fill="#2f5aa8" stroke="{INK}" stroke-width="3"/>'
                       f'<path d="M{x+20},{y} L{x+20},{y+30} M{x+40},{y} L{x+40},{y+30}" stroke="#8fb4ea" stroke-width="2"/>'
                       for x in (-150, 90) for y in (-40, 10))
             + f'<rect x="-40" y="-18" width="80" height="36" rx="16" fill="#e9ecef" stroke="{INK}" stroke-width="3"/>'
             f'<rect x="-12" y="18" width="24" height="40" rx="10" fill="#e9ecef" stroke="{INK}" stroke-width="3"/></g>')
    # quả địa cầu trên tủ thấp bên trái
    p.append(f'<rect x="-40" y="420" width="200" height="140" fill="#9a7a56" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M60,420 L60,400" stroke="#6a5a4a" stroke-width="10"/><ellipse cx="60" cy="420" rx="40" ry="8" fill="#6a5a4a"/>'
             f'<circle cx="60" cy="340" r="62" fill="#5dade2" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M30,300 C50,290 70,310 64,330 C58,350 34,350 28,330 Z M70,350 C90,346 100,370 84,384 C72,380 66,364 70,350 Z" fill="#7dcc6a" stroke="#3f8a3a" stroke-width="2"/>'
             f'<path d="M-6,340 A66,66 0 0 1 120,320" stroke="#b08a3a" stroke-width="6" fill="none"/>')
    # sàn + các bàn trống hai bên (bàn của 佐藤 là đạo cụ nhân vật)
    p.append('<rect x="-200" y="450" width="1680" height="400" fill="#b8c2cc"/>'
             + ''.join(f'<path d="M640,430 L{x},760" stroke="#a9b3bd" stroke-width="3"/>' for x in range(-700, 2000, 170)))
    for x, y, s in ((230, 470, 0.6), (1050, 470, 0.6)):
        p.append(f'<rect x="{x-120*s:.0f}" y="{y}" width="{240*s:.0f}" height="{14*s:.0f}" fill="#d9c7a4" stroke="{INK}" stroke-width="3"/>'
                 f'<path d="M{x-110*s:.0f},{y+14*s:.0f} L{x-110*s:.0f},{y+80*s:.0f} M{x+110*s:.0f},{y+14*s:.0f} L{x+110*s:.0f},{y+80*s:.0f}" stroke="#555" stroke-width="5"/>')
    p.append(_night(time, 0.25))
    return "".join(p)


# ------------------------------------------------------------------ đường băng nắng gắt (L8, Texas)
def _jet():
    """Máy bay phản lực huấn luyện 2 chỗ chung chung, trắng, không logo/cờ. Gốc toạ độ = điểm giữa thân, mũi bên phải."""
    return (f'<path d="M-230,10 L-260,-80 L-222,-80 L-160,-6 Z" fill="#e9edf2" stroke="{INK}" stroke-width="5"/>'   # đuôi đứng
            f'<path d="M-250,20 L-150,6 L-130,26 L-240,36 Z" fill="#d5dbe2" stroke="{INK}" stroke-width="4"/>'        # đuôi ngang
            f'<path d="M-250,0 Q-200,-26 -60,-26 L160,-22 Q230,-14 270,8 Q230,26 150,30 L-200,30 Q-250,26 -250,0 Z" '
            f'fill="#f6f8fa" stroke="{INK}" stroke-width="5"/>'                                                         # thân
            f'<path d="M-200,16 L190,16" stroke="#c0392b" stroke-width="5"/>'                                           # sọc trơn
            f'<path d="M-40,-24 Q10,-70 90,-62 Q150,-54 170,-22 Z" fill="#7fb5e0" stroke="{INK}" stroke-width="5"/>'   # kính buồng lái
            f'<path d="M50,-66 L44,-22" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M-30,-30 Q20,-60 40,-60" stroke="#ffffff" stroke-width="5" opacity="0.6" fill="none"/>'
            f'<path d="M-90,24 L-10,24 L-150,92 L-200,92 Z" fill="#dfe4ea" stroke="{INK}" stroke-width="5"/>'          # cánh
            f'<path d="M-120,30 L-120,70 M70,30 L70,66" stroke="{INK}" stroke-width="7"/>'
            f'<circle cx="-120" cy="76" r="14" fill="#2b2b2b" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="70" cy="72" r="12" fill="#2b2b2b" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M268,8 L300,8" stroke="{INK}" stroke-width="4"/>')


@_reg
def zk_airfield(time="day"):
    p = ['<defs>' + _grad("zk_sky_af", "#2f86d6", "#bfe2f7") + '</defs>',
         f'<rect {FULL} fill="url(#zk_sky_af)"/>',
         # mặt trời gắt
         ''.join(f'<circle cx="1120" cy="70" r="{r}" fill="#fffbe0" opacity="{o}"/>' for r, o in ((150, 0.12), (100, 0.2), (56, 1))),
         # đường chân trời phẳng, núi đất thấp xa xa, nhà chứa máy bay và tháp kiểm soát
         '<path d="M-200,400 L60,380 L220,392 L420,374 L600,390 L1480,386 L1480,410 L-200,410 Z" fill="#c9a77a" opacity="0.7"/>',
         f'<rect x="760" y="330" width="260" height="76" fill="#d5d9de" stroke="#7d8692" stroke-width="4"/>'
         f'<path d="M760,330 Q890,290 1020,330" fill="#bfc5cc" stroke="#7d8692" stroke-width="4"/>'
         f'<rect x="820" y="350" width="140" height="56" fill="#8d96a1"/>',
         f'<rect x="1160" y="250" width="34" height="156" fill="#e2e5e9" stroke="#7d8692" stroke-width="4"/>'
         f'<path d="M1136,214 L1218,214 L1208,252 L1146,252 Z" fill="#4a6a8a" stroke="#3a3f46" stroke-width="4"/>'
         f'<rect x="1132" y="204" width="90" height="12" fill="#e2e5e9" stroke="#7d8692" stroke-width="3"/>',
         # mặt đất cỏ khô + đường lăn bê tông phối cảnh
         '<rect x="-200" y="404" width="1680" height="520" fill="#d6c08c"/>',
         '<path d="M-200,470 L1480,450 L1480,720 L-200,720 Z" fill="#b9bcbf"/>',
         '<path d="M-200,470 L1480,450" stroke="#8d9094" stroke-width="4"/>',
         ''.join(f'<path d="M{x},{588-x*0.012:.0f} L{x+120},{588-(x+120)*0.012:.0f}" stroke="#ffffff" stroke-width="8"/>' for x in range(-180, 1480, 220)),
         '<path d="M-200,520 L1480,500" stroke="#f1c40f" stroke-width="5"/>',
         # sóng nhiệt mờ trên mặt đất
         ''.join(f'<path d="M{x},{y} q30,-8 60,0 t60,0" stroke="#ffffff" stroke-width="3" fill="none" opacity="0.25"/>'
                 for x, y in ((40, 430), (520, 424), (980, 428), (300, 440)))]
    # máy bay huấn luyện đỗ bên trái (mũi hướng vào giữa)
    p.append(f'<ellipse cx="200" cy="545" rx="270" ry="22" fill="#000" opacity="0.18"/>'
             f'<g transform="translate(200,460) scale(1.05)">{_jet()}</g>')
    # bậc thang lên buồng lái
    p.append(f'<path d="M330,420 L370,548 M350,420 L392,548" stroke="#f1c40f" stroke-width="6"/>'
             + ''.join(f'<path d="M{334+k*8},{434+k*28} L{356+k*8},{434+k*28}" stroke="#f1c40f" stroke-width="5"/>' for k in range(4)))
    p.append(_night(time, 0.3))
    return "".join(p)


# ------------------------------------------------------------------ bể bơi huấn luyện trong nhà (L8)
@_reg
def zk_pool(time="day"):
    p = ['<defs>' + _grad("zk_wall_pl", "#dff1f7", "#bfe0ea") + _grad("zk_water_pl", "#5cc3e6", "#1f8fc2")
         + _grad("zk_sky_pl", "#9ccbf0", "#eaf4fb") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_pl)"/>',
         # cửa sổ cao dải ngang + dầm mái
         ''.join(f'<rect x="{x}" y="30" width="150" height="110" fill="url(#zk_sky_pl)" stroke="#7d9aa6" stroke-width="6"/>' for x in range(-120, 1480, 190)),
         '<rect x="-200" y="150" width="1680" height="10" fill="#7d9aa6"/>',
         # tường gạch men với vệt sáng phản chiếu mặt nước
         ''.join(f'<path d="M-200,{y} L1480,{y}" stroke="#cbe6ee" stroke-width="2"/>' for y in range(180, 380, 26)),
         ''.join(f'<path d="M{x},{y} q30,-10 60,0 t60,0 t60,0" stroke="#ffffff" stroke-width="5" fill="none" opacity="0.55"/>'
                 for x, y in ((40, 230), (330, 300), (640, 210), (900, 280), (1140, 240), (180, 340), (760, 340)))]
    # đồng hồ bấm nhịp + vạch 25m
    p.append(f'<circle cx="1120" cy="250" r="54" fill="#ffffff" stroke="{INK}" stroke-width="5"/>'
             + ''.join(f'<circle cx="{1120+44*_m.sin(a*_m.pi/6):.0f}" cy="{250-44*_m.cos(a*_m.pi/6):.0f}" r="4" fill="{INK}"/>' for a in range(12))
             + f'<path d="M1120,250 L1120,206" stroke="#e74c3c" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M1120,250 L1150,264" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
             + _rr(110, 196, 140, 70, 6, "#1f6fb0", INK, 4) + _txt(180, 246, "25m", 40, "#ffffff"))
    # mép bể phía xa + số làn
    p.append('<rect x="-200" y="378" width="1680" height="22" fill="#f4f7f8" stroke="#8aa9b4" stroke-width="3"/>')
    for i in range(7):
        x = -60 + i * 220
        p.append(_txt(x, 396, str(i + 1), 18, "#1f6fb0", "bold"))
    # mặt nước, dây phao làn, vạch đáy
    p.append('<rect x="-200" y="400" width="1680" height="190" fill="url(#zk_water_pl)"/>')
    p.append(''.join(f'<path d="M{x},400 L{x*1.25-160:.0f},590" stroke="#1a6f9a" stroke-width="10" opacity="0.5"/>' for x in range(-60, 1480, 220)))
    for i, y in enumerate((432, 478, 532)):
        p.append(''.join(f'<ellipse cx="{x}" cy="{y}" rx="{9+i*2}" ry="{5+i}" fill="{("#f1c40f", "#ffffff")[(x // 30) % 2]}" stroke="#1a5f80" stroke-width="1.5"/>'
                         for x in range(-200, 1500, 30 - i * 0 + i * 6)))
    p.append(''.join(f'<path d="M{x},{y} q20,-6 40,0 t40,0" stroke="#e8fbff" stroke-width="3" fill="none" opacity="0.7"/>'
                     for x, y in ((80, 456), (420, 500), (780, 450), (1020, 512), (260, 560), (900, 566), (600, 420))))
    # sàn bể phía gần + bục xuất phát ở hai đầu ngoài
    p.append('<rect x="-200" y="590" width="1680" height="330" fill="#e9eff1"/>'
             '<rect x="-200" y="586" width="1680" height="10" fill="#c9d6da"/>'
             + ''.join(f'<path d="M{x},596 L{x-90},720" stroke="#d3dde0" stroke-width="3"/>' for x in range(-100, 1600, 100)))
    for x in (40, 1180):
        p.append(f'<path d="M{x-40},560 L{x+40},560 L{x+50},540 L{x-50},540 Z" fill="#f4f7f8" stroke="{INK}" stroke-width="4"/>'
                 f'<rect x="{x-34}" y="560" width="68" height="40" fill="#1f6fb0" stroke="{INK}" stroke-width="4"/>')
    p.append(_night(time, 0.25))
    return "".join(p)


# ------------------------------------------------------------------ phòng điều khiển (L9)
def _earth_map(x, y, w, h):
    """Bản đồ thế giới cách điệu (đốm lục địa chung chung, không biên giới, không tên)."""
    blobs = [  # (cx, cy, rx, ry) theo tỉ lệ 0..1
        (0.18, 0.32, 0.10, 0.14), (0.24, 0.62, 0.05, 0.16), (0.47, 0.30, 0.06, 0.10), (0.50, 0.58, 0.06, 0.16),
        (0.66, 0.30, 0.16, 0.13), (0.78, 0.68, 0.06, 0.07), (0.35, 0.12, 0.05, 0.05), (0.84, 0.34, 0.025, 0.06)]
    return "".join(f'<ellipse cx="{x+cx*w:.0f}" cy="{y+cy*h:.0f}" rx="{rx*w:.0f}" ry="{ry*h:.0f}" fill="#2f6f5a" opacity="0.9"/>'
                   for cx, cy, rx, ry in blobs)


@_reg
def zk_control_room(time="day"):
    p = ['<defs>' + _grad("zk_wall_ct", "#1a2436", "#0f1624") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_ct)"/>']
    # màn hình lớn: bản đồ, quỹ đạo hình sin, chấm trạm vũ trụ (phía trên-phải, tránh sau đầu)
    x0, y0, w, h = 150, 30, 980, 260
    p.append(_rr(x0 - 14, y0 - 14, w + 28, h + 28, 10, "#2a3446", "#3d4a60", 6) + f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#0b2a44"/>')
    p.append(''.join(f'<path d="M{x0+k*w/12:.0f},{y0} L{x0+k*w/12:.0f},{y0+h}" stroke="#16405f" stroke-width="2"/>' for k in range(1, 12))
             + ''.join(f'<path d="M{x0},{y0+k*h/6:.0f} L{x0+w},{y0+k*h/6:.0f}" stroke="#16405f" stroke-width="2"/>' for k in range(1, 6)))
    p.append(_earth_map(x0, y0, w, h))
    pts = [(x0 + k * w / 80, y0 + h / 2 - _m.sin(k / 80 * 2 * _m.pi * 1.5 + 0.6) * h * 0.34) for k in range(81)]
    p.append(f'<polyline points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" stroke="#ffd34d" stroke-width="5" fill="none" stroke-dasharray="14 8"/>')
    sx, sy = pts[58]
    p.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="22" fill="#ffd34d" opacity="0.25"/>'
             f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="10" fill="#ffffff" stroke="#ffd34d" stroke-width="4"/>')
    p.append(f'<path d="M{x0},{y0+h-34} L{x0+w},{y0+h-34}" stroke="#16405f" stroke-width="2"/>'
             + ''.join(f'<rect x="{x0+20+i*120}" y="{y0+h-24}" width="{70+(i*23) % 30}" height="10" rx="3" fill="#58c0ff" opacity="0.7"/>' for i in range(8)))
    # màn hình phụ hai bên
    p.append(_mini_screen(-30, 340, 200, 120, 11, "wave") + _mini_screen(1110, 340, 200, 120, 12, "bars"))
    # dãy console xa (lưng màn hình, đèn nhỏ)
    p.append('<rect x="-200" y="430" width="1680" height="500" fill="#1c2638"/>')
    for x in range(-150, 1480, 190):
        p.append(f'<rect x="{x}" y="440" width="170" height="60" fill="#2a3446" stroke="#0a0e18" stroke-width="3"/>'
                 f'<rect x="{x+20}" y="396" width="56" height="44" rx="4" fill="#0f1a24" stroke="#3d4a60" stroke-width="3"/>'
                 f'<rect x="{x+94}" y="396" width="56" height="44" rx="4" fill="#0f1a24" stroke="#3d4a60" stroke-width="3"/>'
                 f'<rect x="{x+26}" y="402" width="44" height="32" fill="#164a6a"/><rect x="{x+100}" y="402" width="44" height="32" fill="#1a5a3a"/>'
                 + _panel_buttons(x + 24, 470, 6, 1, 24, 0, x, 4))
    p.append('<rect x="-200" y="500" width="1680" height="10" fill="#3d4a60"/>')
    # quầng sáng màn hình hắt xuống
    p.append('<path d="M150,290 L1130,290 L1300,560 L-20,560 Z" fill="#58c0ff" opacity="0.06"/>')
    p.append(_night(time, 0.15))
    return "".join(p)


@_reg
def zk_control_room_fg(time="day"):
    # mép hai bàn console gần máy ở hai góc
    p = []
    for x0 in (-170, 1160):
        p.append(f'<path d="M{x0},600 L{x0+290},600 L{x0+290},620 L{x0},620 Z" fill="#3d4a60" stroke="{INK}" stroke-width="4"/>'
                 f'<rect x="{x0+10}" y="620" width="270" height="140" fill="#222c3e" stroke="{INK}" stroke-width="4"/>'
                 f'<path d="M{x0+40},598 L{x0+60},540 L{x0+200},540 L{x0+220},598 Z" fill="#2a3446" stroke="{INK}" stroke-width="3"/>'
                 + _panel_buttons(x0 + 80, 572, 6, 1, 22, 0, x0 + 3, 5))
    return "".join(p)


# ------------------------------------------------------------------ cửa sổ trạm vũ trụ nhìn ra Trái Đất (L10, kết)
@_reg
def zk_earth_window(time="day"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_wall_ew", "#e3e7ec", "#c3cad3")
         + '<radialGradient id="zk_earth_ew" cx="0.35" cy="0.12" r="0.9"><stop offset="0" stop-color="#6fc3ff"/>'
           '<stop offset="0.45" stop-color="#2e7fd0"/><stop offset="1" stop-color="#123a78"/></radialGradient>'
         + '<radialGradient id="zk_night_ew" cx="0.5" cy="0.1" r="0.9"><stop offset="0" stop-color="#1b2a4a"/>'
           '<stop offset="1" stop-color="#070b18"/></radialGradient>'
         + '<clipPath id="zk_win_ew"><rect x="250" y="40" width="780" height="480" rx="120"/></clipPath></defs>',
         f'<rect {FULL} fill="url(#zk_wall_ew)"/>']
    # vách module: tấm ốp, tay vịn vàng, dây cáp, miếng dán
    for x in (-200, 1080):
        p.append(f'<rect x="{x}" y="-200" width="400" height="1120" fill="#d5dbe2"/>')
    p.append(''.join(f'<rect x="{x}" y="{y}" width="150" height="150" rx="10" fill="#dfe4ea" stroke="#9aa3ae" stroke-width="3"/>'
                     for x in (20, 1110) for y in (60, 240, 420)))
    p.append(''.join(f'<rect x="{x}" y="{y}" width="40" height="22" rx="4" fill="#bfc5cc"/>' for x, y in ((60, 110), (140, 300), (1160, 160), (1200, 470))))
    p.append(f'<path d="M190,80 L190,560 M1090,80 L1090,560" stroke="#e6b830" stroke-width="14" stroke-linecap="round"/>'
             f'<path d="M190,80 L190,560 M1090,80 L1090,560" stroke="{INK}" stroke-width="18" stroke-linecap="round" opacity="0.25"/>'
             f'<path d="M30,600 C120,560 60,470 150,430" stroke="#5d6570" stroke-width="8" fill="none"/>'
             f'<path d="M1250,40 C1180,120 1260,180 1190,240" stroke="#2f6fd0" stroke-width="6" fill="none"/>')
    # khung cửa sổ dày
    p.append(f'<rect x="226" y="16" width="828" height="528" rx="140" fill="#8d96a1" stroke="{INK}" stroke-width="7"/>'
             f'<rect x="250" y="40" width="780" height="480" rx="120" fill="#03050c" stroke="{INK}" stroke-width="6"/>')
    # bên trong cửa sổ: sao, Trái Đất cong (đường chân trời chéo nhẹ, đầu nhân vật nằm trên nền vũ trụ tối)
    inner = [_stars(77, 250, 40, 1030, 420, 90)]
    ecx, ecy, er = 520, 1460, 1150
    if n:
        inner.append(f'<circle cx="{ecx}" cy="{ecy}" r="{er}" fill="url(#zk_night_ew)"/>')
        rng = random.Random(5)
        for _ in range(160):
            a = rng.uniform(-1.2, 0.9); r = rng.uniform(er - 220, er - 8)
            x, y = ecx + r * _m.sin(a), ecy - r * _m.cos(a)
            inner.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(1.2, 3):.1f}" fill="#ffd27a" opacity="0.8"/>')
    else:
        inner.append(f'<circle cx="{ecx}" cy="{ecy}" r="{er}" fill="url(#zk_earth_ew)"/>')
        # lục địa xanh lá/nâu và mây trắng xoáy
        inner.append('<path d="M180,560 C260,470 380,450 460,480 C520,500 560,470 620,500 C660,520 640,560 600,600 L180,640 Z" fill="#5f9e52" opacity="0.9"/>'
                     '<path d="M820,470 C880,440 960,452 1030,480 L1030,560 C960,560 900,540 860,520 Z" fill="#a4935e" opacity="0.85"/>')
        rng = random.Random(9)
        for _ in range(22):
            a = rng.uniform(-0.9, 0.7); r = rng.uniform(er - 200, er - 20)
            x, y = ecx + r * _m.sin(a), ecy - r * _m.cos(a)
            inner.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rng.randint(40, 110)}" ry="{rng.randint(8, 18)}" '
                         f'fill="#ffffff" opacity="{rng.uniform(0.55, 0.9):.2f}" transform="rotate({a*57:.0f} {x:.0f} {y:.0f})"/>')
        inner.append('<path d="M700,420 q40,-30 80,-6 q-30,10 -20,30 q-40,4 -60,-24 Z" fill="#ffffff" opacity="0.85"/>')
    # lớp khí quyển mỏng
    inner.append(f'<circle cx="{ecx}" cy="{ecy}" r="{er+6}" fill="none" stroke="#9fe0ff" stroke-width="10" opacity="0.8"/>'
                 f'<circle cx="{ecx}" cy="{ecy}" r="{er+18}" fill="none" stroke="#5fb8ff" stroke-width="14" opacity="0.25"/>')
    # phản quang trên kính
    inner.append('<path d="M300,120 L380,60 M310,170 L440,70" stroke="#ffffff" stroke-width="10" opacity="0.10" stroke-linecap="round"/>')
    p.append('<g clip-path="url(#zk_win_ew)">' + "".join(inner) + '</g>')
    p.append(''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="#5d6570"/>' for x in (300, 640, 980) for y in (28, 532)))
    # sàn/vách dưới
    p.append('<rect x="-200" y="560" width="1680" height="400" fill="#b5bdc7"/>'
             '<path d="M-200,560 L1480,560" stroke="#8d96a1" stroke-width="5"/>')
    return "".join(p)


@_reg
def zk_earth_window_fg(time="day"):
    # dây cáp và tay vịn lơ lửng ở hai góc dưới (gợi không trọng lực)
    return (f'<path d="M-200,700 C-60,640 40,700 120,620" stroke="#5d6570" stroke-width="10" fill="none"/>'
            f'<path d="M1480,640 C1360,700 1280,620 1180,680" stroke="#c0392b" stroke-width="8" fill="none"/>'
            f'<rect x="1110" y="600" width="90" height="56" rx="8" fill="#f4f1e8" stroke="{INK}" stroke-width="4" transform="rotate(-14 1155 628)"/>')


# ------------------------------------------------------------------ văn phòng kinh doanh hiện đại ~2021–2022 (thay zk_branch cho s03)
def _sales_office(time, tv=False):
    n = time != "day"
    rng = random.Random(2021)
    p = ['<defs>' + _grad("zk_wall_so", "#1b2236" if n else "#eef1f4", "#141a2a" if n else "#dde3e9")
         + _grad("zk_sky_so", "#070c1c" if n else "#a9cdee", "#1f2a48" if n else "#eaf3fb") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_so)"/>',
         # dải cửa kính thành phố phía sau
         '<rect x="-200" y="60" width="1680" height="330" fill="url(#zk_sky_so)"/>',
         _skyline(-200, 1480, 390, 2022, n, 230), _skyline(-160, 1480, 390, 2023, n, 130)]
    for gx in range(-100, 1480, 220):
        p.append(f'<rect x="{gx-5}" y="60" width="10" height="330" fill="{"#262e44" if n else "#b8c2cc"}"/>')
    p.append(f'<rect x="-200" y="52" width="1680" height="12" fill="{"#262e44" if n else "#b8c2cc"}"/>')
    # trần + đèn panel LED
    p.append(f'<rect x="-200" y="-200" width="1680" height="252" fill="{"#121828" if n else "#f6f7f9"}"/>'
             + ''.join(f'<rect x="{x}" y="14" width="180" height="16" rx="5" fill="{"#2a3248" if n else "#ffffff"}" stroke="#a9b3bd" stroke-width="2"/>'
                       for x in range(-60, 1480, 300)))
    # bảng doanh số chung (biểu đồ cột, không tên công ty) — bên phải, trên vùng nhân vật
    p.append('<g transform="translate(0,40)">')
    if tv:
        p.append(_rr(500, 70, 300, 180, 8, "#14181e", INK, 6) + '<rect x="514" y="84" width="272" height="152" fill="#2a6fd0"/>'
                 '<path d="M514,236 L786,236 L786,204 Q700,184 514,208 Z" fill="#c9a77a"/>'
                 '<path d="M640,208 L650,116 L660,116 L670,208 Z" fill="#f4f6f8" stroke="#555" stroke-width="2"/>'
                 '<path d="M650,116 L655,100 L660,116 Z" fill="#f4f6f8" stroke="#555" stroke-width="2"/>'
                 '<path d="M630,212 Q655,182 680,212" fill="#ffffff" opacity="0.8"/>'
                 '<rect x="514" y="84" width="170" height="34" fill="#c0392b"/>' + _txt(599, 109, "打ち上げ 生中継", 20, "#ffffff")
                 + '<path d="M650,40 L650,70" stroke="#555" stroke-width="8"/>')
    else:
        p.append(_rr(520, 76, 260, 160, 6, "#fbfbf8", "#6b7480", 6) + _txt(650, 110, "今月の売上", 24, "#2b3a55")
                 + ''.join(f'<rect x="{548+i*36}" y="{222-h}" width="24" height="{h}" fill="{"#e67e22" if i == 3 else "#2f6fd0"}"/>'
                           for i, h in enumerate((50, 70, 44, 90, 62, 78)))
                 + '<path d="M540,222 L760,222" stroke="#6b7480" stroke-width="3"/>')
    p.append('</g>')
    # đồng hồ treo + cây xanh trong chậu
    p.append(f'<circle cx="160" cy="130" r="38" fill="#ffffff" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M160,130 L160,104 M160,130 L180,138" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
    for x in (60, 1240):
        p.append(f'<rect x="{x-34}" y="440" width="68" height="80" rx="6" fill="#e9e4da" stroke="{INK}" stroke-width="3"/>'
                 + ''.join(f'<ellipse cx="{x+dx}" cy="{y}" rx="22" ry="54" fill="#4f9a4a" stroke="#2f5a2c" stroke-width="3" transform="rotate({r} {x+dx} {y})"/>'
                           for dx, y, r in ((-24, 380, -25), (0, 360, 0), (24, 384, 25))))
    # sàn thảm xám xanh + dãy bàn nối xa với màn hình phẳng
    p.append(f'<rect x="-200" y="400" width="1680" height="520" fill="{"#262e40" if n else "#9aa6b2"}"/>')
    p.append(''.join(f'<path d="M640,380 L{x},760" stroke="{"#2e3650" if n else "#8e9aa6"}" stroke-width="3"/>' for x in range(-600, 1900, 180)))
    for y, sc in ((428, 0.5), (470, 0.72)):
        x = -180 + (0 if sc < 0.6 else 60)
        while x < 1480:
            w = 170 * sc
            lit = n and rng.random() < 0.25
            p.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{12*sc:.0f}" fill="{"#4b5470" if n else "#f2f2ee"}" stroke="#3a4250" stroke-width="2"/>'
                     f'<rect x="{x+w*0.25:.0f}" y="{y-60*sc:.0f}" width="{w*0.5:.0f}" height="{42*sc:.0f}" rx="3" fill="{"#9fd0ff" if lit or not n else "#0e121c"}" stroke="#2a2f38" stroke-width="2"/>'
                     f'<rect x="{x+w*0.47:.0f}" y="{y-18*sc:.0f}" width="{w*0.06:.0f}" height="{18*sc:.0f}" fill="#2a2f38"/>'
                     f'<rect x="{x+w*0.36:.0f}" y="{y-34*sc:.0f}" width="{w*0.28:.0f}" height="{70*sc:.0f}" rx="8" fill="{"#232a3c" if n else "#3a404c"}"/>')
            x += w + 30 * sc
    p.append(_night(time, 0.15))
    return "".join(p)


@_reg
def zk_sales_office(time="day"):
    return _sales_office(time)


@_reg
def zk_sales_office_fg(time="day"):
    # mép bàn gần máy hai bên: màn hình phẳng quay lưng, cốc, giấy (không che vùng giữa)
    p = []
    for x0 in (-170, 1150):
        p.append(f'<rect x="{x0}" y="604" width="300" height="16" fill="#e9e9e4" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="{x0+10}" y="620" width="280" height="140" fill="#b9c0c8" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="{x0+90}" y="510" width="130" height="80" rx="5" fill="#2a2f38" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="{x0+148}" y="588" width="14" height="18" fill="#2a2f38"/>')
    return "".join(p) + _night(time, 0.12)


@_reg
def zk_sales_office_tv(time="day"):
    """Như zk_sales_office nhưng màn hình treo tường chiếu buổi phóng (L10). Dùng zk_sales_office_tv_fg = cùng tiền cảnh."""
    return _sales_office(time, tv=True)


@_reg
def zk_sales_office_tv_fg(time="day"):
    return zk_sales_office_fg(time)


# ------------------------------------------------------------------ cầu thang ý niệm 10 bậc lên vũ trụ (thay zk_stairs cho s03)
@_reg
def zk_stairs_space(time="day"):
    p = ['<defs>' + _grad("zk_bg_ss", "#05081a", "#3a4f86")
         + '<radialGradient id="zk_earth_ss" cx="0.4" cy="0.3" r="0.8"><stop offset="0" stop-color="#6fc3ff"/>'
           '<stop offset="1" stop-color="#174a90"/></radialGradient></defs>',
         f'<rect {FULL} fill="url(#zk_bg_ss)"/>',
         # chân trời mặt đất ấm ở dưới, sao dày dần lên trên
         '<ellipse cx="640" cy="980" rx="1300" ry="420" fill="#f6c58a" opacity="0.35"/>',
         _stars(10, -200, -200, 1480, 380, 120),
         # đích: Trái Đất xanh nhỏ ngay trên bậc 10
         '<circle cx="1000" cy="110" r="58" fill="url(#zk_earth_ss)" stroke="#9fe0ff" stroke-width="6"/>'
         '<path d="M968,92 C984,74 1010,82 1018,100 C1010,118 984,118 968,92 Z" fill="#5f9e52" opacity="0.9"/>'
         '<ellipse cx="1016" cy="136" rx="24" ry="6" fill="#ffffff" opacity="0.8"/>']
    # 10 bậc: màu chuyển từ màu đất (dưới) sang xanh đêm (trên); số bậc
    for i in range(10):
        x = 470 + i * 56
        y = 600 - i * 44
        k = i / 9
        col = f"#{int(0xc9 - k*0x70):02x}{int(0xb4 - k*0x50):02x}{int(0x8c + k*0x30):02x}"
        p.append(f'<rect x="{x}" y="{y}" width="56" height="{720-y}" fill="{col}" stroke="#2a2f45" stroke-width="3"/>')
        p.append(_txt(x + 28, y + 30, str(i + 1), 24, "#ffffff" if i > 4 else "#3a3020", "900"))
    # ngôi sao lấp lánh trên bậc 10
    p.append(''.join(f'<path d="M{x},{y-12} L{x+3},{y-3} L{x+12},{y} L{x+3},{y+3} L{x},{y+12} L{x-3},{y+3} L{x-12},{y} L{x-3},{y-3} Z" fill="#ffe9a8"/>'
                     for x, y in ((1100, 200), (880, 60), (260, 110))))
    return "".join(p)


# ================================================================== s04_kenji (検事になるまで) — 28/12/2026
def _scales(cx, cy, s=1.0, col="#d8b25a"):
    """Biểu tượng cán cân chung chung (không phải huy hiệu thật)."""
    return (f'<g transform="translate({cx},{cy}) scale({s})" stroke="{INK}" stroke-width="3" fill="{col}">'
            f'<rect x="-6" y="-60" width="12" height="110"/><rect x="-40" y="48" width="80" height="12" rx="4"/>'
            f'<rect x="-70" y="-62" width="140" height="8" rx="4"/>'
            f'<path d="M-62,-54 L-82,-10 L-42,-10 Z M62,-54 L42,-10 L82,-10 Z" fill="none"/>'
            f'<path d="M-90,-10 Q-62,14 -34,-10 Z M34,-10 Q62,14 90,-10 Z"/></g>')


# ------------------------------------------------------------------ phòng xử án: bục thẩm phán cao phía sau, tường gỗ
@_reg
def zk_courtroom(time="day"):
    p = ['<defs>' + _grad("zk_wall_ct", "#b88a5a", "#8a5f38") + _grad("zk_bench_ct", "#7a4a26", "#5a3418") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_ct)"/>']
    # ô gỗ tường
    p.append(''.join(f'<rect x="{x}" y="40" width="150" height="300" fill="none" stroke="#6e4826" stroke-width="5" opacity="0.6"/>'
                     for x in range(-160, 1400, 170)))
    # biểu tượng cán cân trên tường + biển 法廷 (lệch trái, giữa trống cho đầu nhân vật)
    p.append(_scales(640, 120, 0.8))
    p.append('<rect x="70" y="70" width="150" height="56" rx="4" fill="#f6efe2" stroke="#5a3418" stroke-width="4"/>'
             + _txt(145, 110, "法廷", 30, "#3a2410"))
    # bục thẩm phán dài + 3 ghế lưng cao
    for x in (430, 640, 850):
        p.append(f'<rect x="{x-46}" y="200" width="92" height="150" rx="14" fill="#2b1d14" stroke="{INK}" stroke-width="4"/>')
    p.append('<rect x="200" y="300" width="880" height="140" fill="url(#zk_bench_ct)" stroke="#2b1a0c" stroke-width="5"/>'
             '<rect x="200" y="300" width="880" height="18" fill="#9a6838"/>')
    # sàn
    p.append('<rect x="-200" y="440" width="1680" height="400" fill="#6d4a2e"/>'
             + ''.join(f'<path d="M640,440 L{x},760" stroke="#5b3c24" stroke-width="3"/>' for x in range(-700, 2000, 180)))
    p.append(_night(time, 0.2))
    return "".join(p)


@_reg
def zk_courtroom_fg(time="day"):
    # lan can thấp phía trước (khu dự khán) — thấp để không che mặt
    return ('<rect x="-200" y="650" width="1680" height="20" fill="#8a5a30" stroke="#2b1a0c" stroke-width="4"/>'
            + ''.join(f'<rect x="{x}" y="670" width="14" height="80" fill="#7a4a26" stroke="#2b1a0c" stroke-width="2"/>'
                      for x in range(-180, 1480, 70)))


# ------------------------------------------------------------------ phòng hỏi cung: tường xám, cửa sổ chấn song, camera ghi hình
@_reg
def zk_interrogation(time="day"):
    p = ['<defs>' + _grad("zk_wall_ir", "#c9cdd2", "#aeb3b9") + _grad("zk_sky_ir", "#9fb6cc", "#dfe8f0") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_ir)"/>',
         # cửa sổ nhỏ có chấn song (phải trên)
         '<rect x="960" y="70" width="220" height="150" fill="url(#zk_sky_ir)" stroke="#6b7076" stroke-width="8"/>'
         + ''.join(f'<path d="M{x},70 L{x},220" stroke="#4a4f55" stroke-width="6"/>' for x in range(990, 1180, 32)),
         # camera ghi hình góc trái trên + đèn đỏ + biển 録画中
         f'<path d="M60,40 L140,80" stroke="{INK}" stroke-width="6"/>'
         f'<rect x="120" y="66" width="90" height="46" rx="8" fill="#2b2f36" stroke="{INK}" stroke-width="4"/>'
         f'<circle cx="214" cy="89" r="12" fill="#30353c" stroke="{INK}" stroke-width="3"/>'
         '<circle cx="134" cy="78" r="7" fill="#ff3b30"/>'
         '<rect x="70" y="140" width="120" height="44" rx="4" fill="#ffffff" stroke="#c0392b" stroke-width="3"/>'
         + _txt(130, 172, "録画中", 24, "#c0392b"),
         # cửa sắt bên trái thấp
         '<rect x="20" y="230" width="140" height="260" fill="#8d939a" stroke="#5a6067" stroke-width="5"/>'
         '<rect x="50" y="260" width="80" height="50" fill="#5b6168"/><circle cx="140" cy="370" r="7" fill="#3a3f45"/>',
         # sàn
         '<rect x="-200" y="490" width="1680" height="400" fill="#8a8f96"/>'
         + ''.join(f'<path d="M-200,{y} L1480,{y}" stroke="#7c8188" stroke-width="2"/>' for y in range(520, 760, 40))]
    p.append(_night(time, 0.3))
    return "".join(p)


@_reg
def zk_interrogation_fg(time="day"):
    # bàn hỏi cung đơn giản ở tiền cảnh + tập hồ sơ
    return (f'<rect x="240" y="610" width="800" height="26" fill="#9c8a72" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="270" y="636" width="740" height="200" fill="#7f6f5a" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="300" y="590" width="150" height="22" fill="#f3e3b0" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="310" y="572" width="140" height="20" fill="#e9eef3" stroke="{INK}" stroke-width="3"/>')


# ------------------------------------------------------------------ phòng làm việc của công tố viên: chồng hồ sơ, tủ sách luật, bàn thư ký
@_reg
def zk_kenji_office(time="day"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_wall_ko", "#e7e1d4", "#d3cbbb") + _grad("zk_sky_ko", "#1e2a4a" if n else "#8fc0ea",
                                                                       "#3a4a70" if n else "#e6f2fb") + '</defs>',
         f'<rect {FULL} fill="url(#zk_wall_ko)"/>',
         # cửa sổ lớn giữa-phải, thành phố
         '<rect x="700" y="50" width="520" height="300" fill="url(#zk_sky_ko)" stroke="#7b746a" stroke-width="8"/>',
         _skyline(706, 1214, 344, 77, n, 200),
         '<path d="M960,50 L960,350" stroke="#7b746a" stroke-width="6"/>']
    # tủ sách luật bên trái (gáy sách màu, không chữ)
    p.append(f'<rect x="-20" y="60" width="300" height="420" fill="#8a6440" stroke="{INK}" stroke-width="5"/>')
    rnd = random.Random(10)
    for row, y in enumerate((80, 180, 280, 380)):
        x = 0
        while x < 260:
            w = rnd.randint(14, 26)
            col = rnd.choice(["#7a1f1f", "#1f3f7a", "#2f5f3a", "#5a4a2a", "#3a3a3a"])
            p.append(f'<rect x="{x}" y="{y}" width="{w}" height="84" fill="{col}" stroke="{INK}" stroke-width="2"/>'
                     f'<rect x="{x+3}" y="{y+12}" width="{w-6}" height="6" fill="#d8b25a"/>')
            x += w + 2
        p.append(f'<rect x="-20" y="{y+84}" width="300" height="12" fill="#6a4a2c"/>')
    # chồng thùng hồ sơ bên phải dưới cửa sổ
    for i, (x, y) in enumerate(((1060, 400), (1140, 400), (1100, 340), (1180, 340), (1140, 280))):
        p.append(f'<rect x="{x}" y="{y}" width="78" height="60" fill="#e0c690" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="{x+24}" y="{y+20}" width="30" height="12" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
    p.append('<rect x="-200" y="460" width="1680" height="400" fill="#9a8c78"/>')
    p.append(_night(time, 0.25))
    return "".join(p)


@_reg
def zk_kenji_office_fg(time="day"):
    # bàn gỗ lớn của công tố viên + các tập hồ sơ cao
    piles = ''.join(f'<rect x="{x}" y="{590-h}" width="110" height="{h}" fill="#f3e3b0" stroke="{INK}" stroke-width="3"/>'
                    + ''.join(f'<path d="M{x},{590-h+k} L{x+110},{590-h+k}" stroke="#b9a676" stroke-width="2"/>' for k in range(12, h, 12))
                    for x, h in ((60, 120), (180, 70), (1080, 150), (1200, 90)))
    return (f'<rect x="-200" y="590" width="1680" height="30" fill="#7a5230" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="-200" y="620" width="1680" height="300" fill="#62401f"/>' + piles)


# ------------------------------------------------------------------ cầu thang 8 bậc lên đỉnh (mở đầu / tổng kết / kết)
@_reg
def zk_stairs_kenji(time="day"):
    p = ['<defs>' + _grad("zk_bg_sk", "#0c1430", "#2c3e6e")
         + '<radialGradient id="zk_glow_sk"><stop offset="0" stop-color="#f6d77a" stop-opacity="0.45"/>'
           '<stop offset="1" stop-color="#f6d77a" stop-opacity="0"/></radialGradient></defs>',
         f'<rect {FULL} fill="url(#zk_bg_sk)"/>',
         '<ellipse cx="1040" cy="120" rx="260" ry="160" fill="url(#zk_glow_sk)"/>',
         _scales(1040, 120, 0.9, "#f0c95c")]
    for i in range(8):
        x = 460 + i * 66
        y = 600 - i * 50
        k = i / 7
        col = f"#{int(0x8a + k*0x50):02x}{int(0x7a + k*0x40):02x}{int(0x5a + k*0x10):02x}"
        p.append(f'<rect x="{x}" y="{y}" width="66" height="{720-y}" fill="{col}" stroke="#1a1f33" stroke-width="3"/>')
        p.append(_txt(x + 33, y + 34, str(i + 1), 26, "#1a1f33", "900"))
    p.append(''.join(f'<path d="M{x},{y-12} L{x+3},{y-3} L{x+12},{y} L{x+3},{y+3} L{x},{y+12} L{x-3},{y+3} L{x-12},{y} L{x-3},{y-3} Z" fill="#ffe9a8"/>'
                     for x, y in ((1160, 230), (900, 60), (240, 120), (330, 300))))
    return "".join(p)



# ------------------------------------------------------------------ phòng họp chuyên án (s04_kenji STEP8): như zk_war_room, đổi biển chữ
@_reg
def zk_tokuso_room(time="night"):
    return zk_war_room(time).replace(">新規開拓 100社<", ">捜査会議<")


@_reg
def zk_tokuso_room_fg(time="night"):
    return zk_war_room_fg(time)

# ================================================================== s05_shirobai (28/12/2026)
def _moto(fallen=False):
    """Mô tô trắng kiểu tuần tra, không logo/biển số/hãng. Gốc (0,0) = giữa hai bánh, mặt đất y=0, đầu xe bên phải."""
    def wheel(x):
        return (f'<circle cx="{x}" cy="-78" r="78" fill="#1d1d21" stroke="{INK}" stroke-width="4"/>'
                f'<circle cx="{x}" cy="-78" r="50" fill="#c9ced6" stroke="{INK}" stroke-width="4"/>'
                f'<circle cx="{x}" cy="-78" r="34" fill="none" stroke="#7d8692" stroke-width="7"/>'
                f'<circle cx="{x}" cy="-78" r="12" fill="#5b626c" stroke="{INK}" stroke-width="3"/>')
    return (wheel(-205) + wheel(215)
            + f'<path d="M215,-78 L150,-255" stroke="{INK}" stroke-width="22"/><path d="M215,-78 L150,-255" stroke="#aeb5bf" stroke-width="13"/>'
            f'<path d="M-60,-60 L110,-60 L130,-150 L-90,-150 Z" fill="#4a4f58" stroke="{INK}" stroke-width="5"/>'
            + "".join(f'<path d="M-40,{y} L104,{y}" stroke="#767d88" stroke-width="5"/>' for y in (-130, -112, -94, -76))
            + f'<path d="M-250,-62 L-40,-52 L-40,-34 L-262,-40 Z" fill="#c9ced6" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M-265,-170 L-120,-205 L60,-205 Q110,-262 165,-262 L215,-215 L150,-128 L-60,-138 Z" fill="#fbfcfd" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-70,-172 L150,-160 L182,-196" stroke="#2f62b8" stroke-width="10" fill="none"/>'
            f'<path d="M-190,-214 Q-70,-236 30,-208 L30,-192 L-190,-190 Z" fill="#26262b" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="-308" y="-262" width="112" height="86" rx="12" fill="#fbfcfd" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-308,-226 L-196,-226" stroke="#c9ced6" stroke-width="4"/>'
            f'<path d="M-296,-262 L-296,-318" stroke="{INK}" stroke-width="7"/><circle cx="-296" cy="-324" r="13" fill="#e53935" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M150,-262 Q176,-352 214,-344 Q246,-290 236,-226 L190,-214 Z" fill="#bfe0f2" stroke="{INK}" stroke-width="5" opacity="0.9"/>'
            f'<path d="M165,-262 Q240,-250 262,-196 L214,-168 L160,-206 Z" fill="#fbfcfd" stroke="{INK}" stroke-width="5"/>'
            f'<ellipse cx="250" cy="-204" rx="12" ry="19" fill="#fff6c9" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="196" cy="-250" r="12" fill="#e53935" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M96,-262 L150,-276" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>')


def _cone(x, y, k=1.0):
    return (f'<path d="M{x-24*k:.0f},{y} L{x+24*k:.0f},{y} L{x+7*k:.0f},{y-62*k:.0f} L{x-7*k:.0f},{y-62*k:.0f} Z" fill="#f2622e" stroke="{INK}" stroke-width="3.5"/>'
            f'<path d="M{x-16*k:.0f},{y-22*k:.0f} L{x+16*k:.0f},{y-22*k:.0f} L{x+11*k:.0f},{y-40*k:.0f} L{x-11*k:.0f},{y-40*k:.0f} Z" fill="#fff"/>')


def _crowd(x0, x1, y, seed, flags=True):
    r = random.Random(seed); out = []
    for row, (dy, k) in enumerate(((0, 0.9), (34, 1.05))):
        x = x0 + row * 24
        while x < x1:
            col = r.choice(("#5c7fa8", "#b5566a", "#6d9a6a", "#d2a65a", "#7a6aa8", "#8a8f98", "#c9744a", "#3f6f7a"))
            hair = r.choice(("#2b2523", "#3d2f28", "#54463e", "#1f1f24"))
            h = r.randint(-10, 10)
            out.append(f'<path d="M{x-26*k:.0f},{y+dy+92} Q{x-26*k:.0f},{y+dy+22+h} {x},{y+dy+20+h} Q{x+26*k:.0f},{y+dy+22+h} {x+26*k:.0f},{y+dy+92} Z" fill="{col}" stroke="{INK}" stroke-width="3"/>'
                       f'<circle cx="{x}" cy="{y+dy+h}" r="{21*k:.0f}" fill="#f6d3b5" stroke="{INK}" stroke-width="3"/>'
                       f'<path d="M{x-21*k:.0f},{y+dy+h-2} A{21*k:.0f},{21*k:.0f} 0 0 1 {x+21*k:.0f},{y+dy+h-2} Q{x},{y+dy+h-14} {x-21*k:.0f},{y+dy+h-2} Z" fill="{hair}"/>')
            if flags and r.random() < 0.4:
                c2 = r.choice(("#f1c40f", "#e67e22", "#2f9e6e", "#3f74cc"))
                out.append(f'<path d="M{x+22},{y+dy+40} L{x+34},{y+dy-46}" stroke="{INK}" stroke-width="4"/><path d="M{x+34},{y+dy-46} l40,8 l-36,20 Z" fill="{c2}" stroke="{INK}" stroke-width="3"/>')
            x += int(r.randint(46, 60) * k)
    return "".join(out)


@_reg
def zk_ekiden(time="day"):
    """Đại lộ ngày đầu năm: khán giả hai bên, cờ cổ vũ trơn; không tên giải, không tên trường."""
    p = ['<defs>' + _grad("zk_sky_ek", "#7fbdf0", "#eef7fd") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_ek)"/>',
         '<path d="M-200,330 L60,210 L190,270 L420,120 L520,180 L640,150 L900,290 L1480,250 L1480,420 L-200,420 Z" fill="#c3d6e6"/>'
         '<path d="M330,178 L420,120 L520,180 L486,196 L450,172 L420,196 L384,176 Z" fill="#ffffff"/>',
         _skyline(-200, 330, 400, 501, False, 120), _skyline(960, 1480, 400, 502, False, 150)]
    for x in (40, 250, 1010, 1230):
        p.append(f'<rect x="{x-6}" y="280" width="12" height="130" fill="#7a5a40"/><ellipse cx="{x}" cy="270" rx="52" ry="60" fill="#8fae6a" stroke="#5d7a42" stroke-width="3"/>')
    p.append(_crowd(-190, 1480, 330, 71))
    p.append(f'<rect x="-200" y="430" width="1680" height="26" fill="#f4f6f8" stroke="{INK}" stroke-width="3"/>'
             + "".join(f'<rect x="{x}" y="434" width="60" height="18" fill="#e4573d"/>' for x in range(-190, 1480, 120)))
    p.append('<rect x="-200" y="456" width="1680" height="460" fill="#6f747c"/>'
             '<path d="M-200,470 L1480,470" stroke="#ffffff" stroke-width="7"/>'
             + "".join(f'<path d="M{x},600 L{x+150},600" stroke="#ffffff" stroke-width="10"/>' for x in range(-180, 1480, 260)))
    p.append(_night(time, 0.25))
    return "".join(p)


@_reg
def zk_ekiden_fg(time="day"):
    return f'<ellipse cx="640" cy="688" rx="330" ry="18" fill="#000" opacity="0.25"/><g transform="translate(650,690)">{_moto()}</g>'


@_reg
def zk_ekiden_walk(time="day"):
    return zk_ekiden(time)


@_reg
def zk_moto_yard(time="day"):
    """Sân tập mô tô: vạch số 8, cầu hẹp, cọc tiêu, dãy xe trắng phía xa."""
    p = ['<defs>' + _grad("zk_sky_my", "#8cc4ee", "#eaf5fc") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_my)"/>',
         '<path d="M-200,360 Q100,250 380,330 T900,300 T1480,340 L1480,430 L-200,430 Z" fill="#8fb07a"/>',
         f'<rect x="-120" y="250" width="430" height="150" fill="#e3e6ea" stroke="#7d8692" stroke-width="5"/>'
         f'<path d="M-150,250 L340,250 L310,214 L-120,214 Z" fill="#6d7f96" stroke="#4a5566" stroke-width="5"/>'
         + "".join(f'<rect x="{x}" y="290" width="110" height="110" fill="#aab3bf" stroke="#7d8692" stroke-width="4"/>'
                   + "".join(f'<path d="M{x},{y} L{x+110},{y}" stroke="#8d96a1" stroke-width="3"/>' for y in range(306, 400, 16)) for x in (-90, 40, 170)),
         _txt(95, 242, "訓練コース", 22, "#ffffff", "bold")]
    p.append('<rect x="-200" y="400" width="1680" height="520" fill="#8b9098"/>'
             '<path d="M-200,404 L1480,404" stroke="#6b7078" stroke-width="5"/>')
    for i, x in enumerate((880, 1010, 1140)):
        p.append(f'<g transform="translate({x},432) scale(0.24)">{_moto()}</g>')
    p.append('<ellipse cx="300" cy="500" rx="150" ry="34" fill="none" stroke="#ffffff" stroke-width="7"/>'
             '<ellipse cx="590" cy="500" rx="150" ry="34" fill="none" stroke="#ffffff" stroke-width="7"/>'
             f'<path d="M820,520 L1240,540 L1240,556 L820,534 Z" fill="#e8d9b0" stroke="{INK}" stroke-width="4"/>'
             + "".join(_cone(x, y, k) for x, y, k in ((60, 480, 0.7), (300, 508, 0.8), (590, 508, 0.8), (780, 484, 0.7), (1290, 500, 0.8), (-60, 560, 1.0))))
    p.append(_night(time, 0.35))
    return "".join(p)


@_reg
def zk_moto_ride(time="day"):
    return zk_moto_yard(time)


@_reg
def zk_moto_ride_fg(time="day"):
    return zk_ekiden_fg(time) + _cone(120, 700, 1.4) + _cone(1190, 700, 1.4)


@_reg
def zk_moto_fall(time="day"):
    """Xe đổ nằm bên cạnh nhân vật (bài dựng xe): đặt cao để không bị hộp phụ đề che."""
    return (zk_moto_yard(time) + '<ellipse cx="960" cy="506" rx="290" ry="24" fill="#000" opacity="0.28"/>'
            f'<g transform="translate(950,512) scale(0.92,0.5) skewX(-18)">{_moto()}</g>')


@_reg
def zk_moto_road(time="day"):
    """Quốc lộ: rào chắn, đèn, xe cộ chung chung."""
    n = time != "day"
    p = ['<defs>' + _grad("zk_sky_mr", "#0f1a3a" if n else "#79b8ee", "#33477a" if n else "#e6f3fc") + '</defs>',
         f'<rect {FULL} fill="url(#zk_sky_mr)"/>', _skyline(-200, 1480, 400, 611, n, 190)]
    for x, col in ((90, "#c0504a"), (1040, "#4f7fb5")):
        p.append(f'<path d="M{x},420 Q{x+6},372 {x+58},366 L{x+92},326 L{x+196},326 L{x+232},368 Q{x+276},374 {x+278},420 Z" fill="{col}" stroke="{INK}" stroke-width="4"/>'
                 f'<path d="M{x+76},366 L{x+100},338 L{x+140},338 L{x+140},366 Z M{x+150},338 L{x+190},338 L{x+214},366 L{x+150},366 Z" fill="#cfe6f5" stroke="{INK}" stroke-width="3"/>'
                 f'<circle cx="{x+66}" cy="420" r="25" fill="#1d1d21" stroke="{INK}" stroke-width="3"/><circle cx="{x+214}" cy="420" r="25" fill="#1d1d21" stroke="{INK}" stroke-width="3"/>')
    for x in (430, 860):
        p.append(f'<path d="M{x},430 L{x},150 Q{x},120 {x+70},118" stroke="#7d8692" stroke-width="10" fill="none"/><rect x="{x+60}" y="108" width="66" height="18" rx="6" fill="{"#ffe9a8" if n else "#dfe3e8"}" stroke="{INK}" stroke-width="3"/>')
    p.append(f'<rect x="-200" y="440" width="1680" height="480" fill="#666b73"/><path d="M-200,436 L1480,436" stroke="#dfe3e8" stroke-width="16"/>'
             + "".join(f'<rect x="{x}" y="424" width="12" height="40" fill="#aeb5bf"/>' for x in range(-180, 1480, 120))
             + '<path d="M-200,486 L1480,486" stroke="#ffffff" stroke-width="6"/>'
             + "".join(f'<path d="M{x},606 L{x+150},606" stroke="#ffffff" stroke-width="10"/>' for x in range(-180, 1480, 260)))
    p.append(_night(time, 0.15))
    return "".join(p)


@_reg
def zk_moto_road_fg(time="day"):
    return zk_ekiden_fg(time)


@_reg
def zk_moto_meet(time="day"):
    """Đại hội tay nghề toàn quốc: khán đài, cờ dây, đường cua."""
    p = ['<defs>' + _grad("zk_sky_mm", "#5fb0f0", "#e3f3fd") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_mm)"/>',
         '<path d="M-200,250 L1480,250 L1480,430 L-200,430 Z" fill="#c9ced6"/>'
         + "".join(f'<path d="M-200,{y} L1480,{y}" stroke="#9aa2ad" stroke-width="4"/>' for y in (290, 330, 370)),
         _crowd(-190, 1480, 260, 93, False),
         f'<rect x="400" y="120" width="480" height="70" rx="6" fill="#ffffff" stroke="#2f62b8" stroke-width="7"/>' + _txt(640, 168, "全国大会", 42, "#24477f")]
    p.append("".join(f'<path d="M{x},96 l22,42 l22,-42 Z" fill="{("#f1c40f", "#e4573d", "#2f9e6e", "#3f74cc")[(x // 60) % 4]}" stroke="{INK}" stroke-width="2.5"/>' for x in range(-180, 1480, 60))
             + '<path d="M-200,96 L1480,96" stroke="#3a3a40" stroke-width="4"/>')
    p.append('<rect x="-200" y="430" width="1680" height="490" fill="#7d828a"/>'
             '<path d="M-200,560 Q200,440 640,520 T1480,470" stroke="#ffffff" stroke-width="8" fill="none"/>'
             + "".join(_cone(x, y, k) for x, y, k in ((40, 510, 0.8), (240, 492, 0.7), (1020, 506, 0.7), (1220, 500, 0.8))))
    return "".join(p)


@_reg
def zk_moto_meet_fg(time="day"):
    return zk_ekiden_fg(time)


@_reg
def zk_koban(time="day"):
    """Bốt cảnh sát khu phố: quầy, bản đồ, đèn đỏ tròn; biển 交番 chung chung."""
    n = time != "day"
    p = [f'<rect {FULL} fill="{"#cfd4dc" if not n else "#aeb6c4"}"/>',
         f'<rect x="430" y="70" width="420" height="330" fill="{"#16213f" if n else "#a9d3ef"}" stroke="#6b737e" stroke-width="10"/>',
         f'<svg x="436" y="76" width="408" height="318" viewBox="436 76 408 318">{_skyline(430, 850, 400, 733, n, 150)}</svg>',
         '<path d="M640,70 L640,400" stroke="#6b737e" stroke-width="10"/>',
         f'<rect x="520" y="16" width="240" height="46" rx="4" fill="#24477f" stroke="{INK}" stroke-width="4"/>' + _txt(640, 50, "交番", 32, "#ffffff"),
         f'<circle cx="800" cy="38" r="22" fill="#e53935" stroke="{INK}" stroke-width="4"/>']
    p.append(f'<rect x="60" y="90" width="300" height="230" fill="#f3efe2" stroke="#8a7a5a" stroke-width="7"/>'
             '<path d="M70,200 L350,170 M150,96 L180,314 M260,96 L240,314 M70,260 L350,280" stroke="#d8b46a" stroke-width="9"/>'
             '<path d="M70,130 Q180,170 350,110" stroke="#7fb5d8" stroke-width="12" fill="none"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="#e53935"/>' for x, y in ((170, 190), (250, 240))) + _txt(210, 352, "管内地図", 24, "#4a4f58", "bold"))
    p.append(f'<rect x="950" y="110" width="260" height="190" fill="#ffffff" stroke="#8d96a1" stroke-width="6"/>' + _txt(1080, 146, "今月の目標", 24, "#24477f")
             + "".join(f'<path d="M976,{y} L1184,{y}" stroke="#c3cad3" stroke-width="7"/>' for y in (178, 208, 238, 268)))
    p.append('<rect x="-200" y="410" width="1680" height="510" fill="#a89f92"/>'
             f'<rect x="-200" y="404" width="1680" height="12" fill="#7d766b"/>'
             f'<rect x="930" y="380" width="330" height="90" fill="#8d96a1" stroke="{INK}" stroke-width="4"/><rect x="920" y="366" width="350" height="20" fill="#dfe3e8" stroke="{INK}" stroke-width="4"/>'
             f'<rect x="980" y="322" width="70" height="44" rx="5" fill="#2b2f3a" stroke="{INK}" stroke-width="4"/>')
    p.append(_night(time, 0.12))
    return "".join(p)


@_reg
def zk_drill_yard(time="day"):
    """Sân trường đào tạo: toà ký túc xá, học viên xếp hàng xa, cột cờ trống."""
    p = ['<defs>' + _grad("zk_sky_dy", "#f6c58f" if time != "day" else "#8fc6ee", "#fdeed6" if time != "day" else "#eef7fd") + '</defs>',
         f'<rect {FULL} fill="url(#zk_sky_dy)"/>',
         f'<rect x="150" y="120" width="980" height="280" fill="#e9e4d8" stroke="#8a8478" stroke-width="6"/>'
         + "".join(f'<rect x="{x}" y="{y}" width="60" height="44" fill="#9fc2d8" stroke="#8a8478" stroke-width="4"/>' for y in (150, 220, 290) for x in range(190, 1080, 96)),
         f'<rect x="560" y="330" width="160" height="70" fill="#6b5a48" stroke="{INK}" stroke-width="4"/><rect x="500" y="100" width="280" height="44" fill="#24477f" stroke="{INK}" stroke-width="4"/>'
         + _txt(640, 133, "警察学校", 30, "#ffffff"),
         f'<path d="M60,410 L60,60" stroke="#aeb5bf" stroke-width="9"/><circle cx="60" cy="56" r="9" fill="#e3bb4b" stroke="{INK}" stroke-width="3"/>']
    p.append('<rect x="-200" y="400" width="1680" height="520" fill="#d3b98c"/><path d="M-200,402 L1480,402" stroke="#a8905f" stroke-width="5"/>'
             '<path d="M-200,540 Q640,470 1480,540" stroke="#ffffff" stroke-width="7" fill="none"/>')
    for x in range(180, 1140, 62):
        p.append(f'<path d="M{x-14},462 L{x-14},424 Q{x},412 {x+14},424 L{x+14},462 Z" fill="#3c5a94" stroke="{INK}" stroke-width="3"/><circle cx="{x}" cy="404" r="12" fill="#f6d3b5" stroke="{INK}" stroke-width="3"/><path d="M{x-12},402 A12,12 0 0 1 {x+12},402 Z" fill="#26262b"/><path d="M{x-7},462 L{x-7},482 M{x+7},462 L{x+7},482" stroke="#26262b" stroke-width="7"/>')
    return "".join(p)


# ================================================================== s06_shinkansen (28/12/2026)
def _train(x, y, k=1.0):
    """Tàu cao tốc trắng sọc xanh chung chung, mũi dài, không logo/số hiệu. (x,y) = đầu mũi ở mặt ray."""
    return (f'<g transform="translate({x},{y}) scale({k})">'
            f'<path d="M0,-34 Q-60,-96 -210,-150 Q-280,-176 -360,-178 L-1500,-178 L-1500,-12 L-40,-12 Q-6,-16 0,-34 Z" fill="#fbfcfd" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M-250,-166 Q-190,-150 -150,-118 L-250,-118 Q-276,-118 -276,-140 Z" fill="#27323f" stroke="{INK}" stroke-width="5"/>'
            '<path d="M-34,-62 Q-120,-78 -300,-78 L-1500,-78" stroke="#2f62b8" stroke-width="15" fill="none"/>'
            '<path d="M-100,-54 L-1500,-54" stroke="#2f62b8" stroke-width="5"/>'
            + "".join(f'<rect x="{-440-i*92}" y="-146" width="58" height="42" rx="9" fill="#33475e" stroke="{INK}" stroke-width="4"/>' for i in range(11))
            + f'<rect x="-376" y="-150" width="42" height="126" rx="5" fill="none" stroke="#8d96a1" stroke-width="5"/>'
            f'<ellipse cx="-74" cy="-60" rx="26" ry="9" fill="#fff6c9" stroke="{INK}" stroke-width="4" transform="rotate(24 -74 -60)"/></g>')


@_reg
def zk_rail_platform(time="day"):
    n = time != "day"
    p = ['<defs>' + _grad("zk_sky_rp", "#0f1a3a" if n else "#8cc4ee", "#33477a" if n else "#eaf5fc") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_rp)"/>',
         _skyline(-200, 1480, 330, 811, n, 160),
         '<path d="M-200,0 L1480,0 L1480,70 L-200,96 Z" fill="#dfe3e8"/><path d="M-200,96 L1480,70" stroke="#8d96a1" stroke-width="8"/>'
         + "".join(f'<rect x="{x}" y="30" width="150" height="14" rx="6" fill="#fffbe0" stroke="#aeb5bf" stroke-width="2"/>' for x in range(-160, 1480, 260))]
    p.append(_train(1210, 470, 1.35))
    p.append('<rect x="-200" y="470" width="1680" height="450" fill="#c9ccd1"/><path d="M-200,474 L1480,474" stroke="#ffffff" stroke-width="12"/>'
             '<path d="M-200,506 L1480,506" stroke="#f1c40f" stroke-width="18"/>'
             + "".join(f'<path d="M{x},530 L{x-120},720" stroke="#b7bbc2" stroke-width="3"/>' for x in range(-100, 1700, 130)))
    for x in (150, 1130):
        p.append(f'<rect x="{x-13}" y="60" width="26" height="446" fill="#eef0f3" stroke="#8d96a1" stroke-width="4"/>')
    p.append(f'<rect x="470" y="96" width="340" height="70" rx="5" fill="#1d2430" stroke="{INK}" stroke-width="5"/>' + _txt(640, 142, "のぼり 東京", 34, "#ffb347"))
    p.append(_night(time, 0.15))
    return "".join(p)


def _cab(view, night=False):
    """Buồng lái nhìn từ phía sau kính: kính trước rộng, bàn điều khiển để ở tiền cảnh."""
    return ''.join(('<defs>', _grad("zk_wall_cab", "#59616d", "#3b424d"), '</defs>',
        f'<rect {FULL} fill="url(#zk_wall_cab)"/>',
        f'<svg x="150" y="50" width="980" height="390" viewBox="150 50 980 390">{view}</svg>',
        f'<path d="M150,440 Q170,70 330,50 L950,50 Q1110,70 1130,440 Z" fill="none" stroke="#22272f" stroke-width="26"/>',
        '<path d="M640,50 L640,440" stroke="#22272f" stroke-width="12" opacity="0"/>',
        f'<rect x="-40" y="120" width="150" height="230" rx="10" fill="#6a7380" stroke="{INK}" stroke-width="4"/><rect x="1170" y="120" width="150" height="230" rx="10" fill="#6a7380" stroke="{INK}" stroke-width="4"/>',
        ''.join(f'<circle cx="{x}" cy="{y}" r="11" fill="{c}" stroke="{INK}" stroke-width="3"/>' for x, y, c in ((10, 160, "#e53935"), (60, 160, "#f1c40f"), (10, 210, "#2ecc71"), (60, 210, "#5dade2"), (1215, 160, "#2ecc71"), (1265, 160, "#5dade2"), (1215, 210, "#f1c40f"), (1265, 210, "#e53935")))))


def _track(sky0, sky1, ground, extra="", seed=5):
    r = random.Random(seed)
    return ('<defs>' + _grad("zk_sky_tk" + str(seed), sky0, sky1) + '</defs>'
            f'<rect x="100" y="0" width="1080" height="300" fill="url(#zk_sky_tk{seed})"/>{extra}'
            f'<rect x="100" y="270" width="1080" height="200" fill="{ground}"/>'
            '<path d="M600,270 L680,270 L980,470 L300,470 Z" fill="#8f8a80"/>'
            + "".join(f'<path d="M{640-(20+k*k*3.2):.0f},{274+k*k*1.75:.0f} L{640+(20+k*k*3.2):.0f},{274+k*k*1.75:.0f}" stroke="#6b6458" stroke-width="{1.5+k*0.9:.1f}"/>' for k in range(1, 11))
            + '<path d="M626,270 L470,470 M654,270 L810,470" stroke="#dfe3e8" stroke-width="8"/>'
            + "".join(f'<path d="M{640+s_*(70+k*k*9)},{276+k*k*4} L{640+s_*(70+k*k*9)},{200-k*k*9}" stroke="#7d8692" stroke-width="{2+k*1.6:.1f}"/>' for k in range(0, 6) for s_ in (-1, 1)))


@_reg
def zk_cab(time="day"):
    if time != "day":
        lights = "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#ffe9a8"/>' for x, y in ((200, 240), (260, 252), (340, 236), (430, 258), (520, 248), (760, 252), (850, 240), (930, 256), (1010, 238), (1080, 250)))
        return _cab(_track("#0b1430", "#2a3a66", "#1b2430", lights, 6)) + _night(time, 0.1)
    mt = ('<path d="M200,270 L420,130 L470,150 L520,132 L760,270 Z" fill="#7f9cc0"/><path d="M372,160 L420,130 L470,150 L520,132 L556,152 L524,170 L490,158 L456,176 L420,158 Z" fill="#fff"/>')
    return _cab(_track("#5aa9ea", "#e3f2fc", "#8fb878", mt, 5))


@_reg
def zk_cab_fg(time="day"):
    """Bàn điều khiển thấp + chỗ đặt đồng hồ bỏ túi + cần ga/phanh."""
    return (f'<path d="M-200,585 Q640,520 1480,585 L1480,920 L-200,920 Z" fill="#2c323c" stroke="{INK}" stroke-width="6"/>'
            '<path d="M-200,597 Q640,532 1480,597" stroke="#59616d" stroke-width="7" fill="none"/>'
            f'<g transform="translate(250,520)"><rect x="-120" y="-66" width="240" height="96" rx="10" fill="#10151d" stroke="{INK}" stroke-width="5"/>' + _txt(0, 0, "285 km/h", 40, "#7be0a0") + '</g>'
            f'<g transform="translate(1030,522)"><circle r="54" fill="#e9dfc4" stroke="{INK}" stroke-width="7"/><circle r="42" fill="#fff"/>'
            + "".join(f'<rect x="-2" y="-40" width="4" height="9" fill="{INK}" transform="rotate({a})"/>' for a in range(0, 360, 30))
            + f'<path d="M0,0 L0,-28" stroke="{INK}" stroke-width="5"/><path d="M0,0 L20,10" stroke="{INK}" stroke-width="6"/><circle cy="-62" r="9" fill="none" stroke="{INK}" stroke-width="6"/></g>')


@_reg
def zk_cab_snow(time="day"):
    r = random.Random(12)
    fl = "".join(f'<circle cx="{r.randint(160,1120)}" cy="{r.randint(55,435)}" r="{r.choice((3,4,5,7))}" fill="#fff" opacity="0.9"/>' for _ in range(150))
    mt = '<path d="M100,270 L330,190 L560,250 L800,180 L1180,270 Z" fill="#c9d3de"/>'
    return _cab(_track("#9aa7b8", "#dfe6ee", "#f1f5f9", mt, 7) + fl)


@_reg
def zk_cab_snow_fg(time="day"):
    return zk_cab_fg(time).replace("285 km/h", "減速中")


@_reg
def zk_crew_bed(time="night"):
    """Phòng ngủ nghỉ của tổ lái: giường đơn với túi khí đang phồng dưới lưng, đồng hồ điện tử 3:50."""
    n = time != "day"
    p = [f'<rect {FULL} fill="{"#2b3550" if n else "#d9d3c5"}"/>',
         f'<rect x="60" y="70" width="230" height="190" fill="{"#0e1730" if n else "#a9d3ef"}" stroke="#6b737e" stroke-width="9"/>' + ('<circle cx="230" cy="120" r="20" fill="#f6ecc0"/>' if n else ''),
         f'<rect x="980" y="110" width="210" height="96" rx="10" fill="#10151d" stroke="{INK}" stroke-width="6"/>' + _txt(1085, 178, "3:50", 58, "#ff6a4d"),
         f'<rect x="-200" y="470" width="1680" height="450" fill="{"#3b3346" if n else "#b79c78"}"/>',
         f'<rect x="250" y="400" width="780" height="150" rx="16" fill="#8a6b4c" stroke="{INK}" stroke-width="6"/>',
         f'<path d="M262,410 Q300,372 420,374 Q560,372 640,318 Q720,372 880,376 Q1000,378 1016,412 Z" fill="#f4f6f8" stroke="{INK}" stroke-width="5"/>',
         f'<rect x="280" y="352" width="150" height="46" rx="20" fill="#ffffff" stroke="{INK}" stroke-width="5"/>',
         f'<path d="M470,404 Q640,330 990,404 L1016,470 L470,470 Z" fill="#5a86c8" stroke="{INK}" stroke-width="5"/>',
         f'<path d="M1030,520 Q1090,520 1096,560" stroke="{INK}" stroke-width="11" fill="none"/><rect x="1066" y="552" width="86" height="58" rx="8" fill="#c9ced6" stroke="{INK}" stroke-width="5"/>',
         "".join(f'<path d="M{x},300 q14,-20 0,-40 q-14,-20 0,-40" stroke="#ffe14d" stroke-width="7" fill="none" stroke-linecap="round"/>' for x in (545, 735))]
    p.append(_night(time, 0.1))
    return "".join(p)


@_reg
def zk_crew_room(time="night"):
    """Cùng phòng, buổi tối: túi khí chưa phồng, đồng hồ 21:40."""
    a = zk_crew_bed(time).replace(">3:50<", ">21:40<")
    a = a.replace("Q300,372 420,374 Q560,372 640,318 Q720,372 880,376", "Q300,376 420,378 Q560,380 640,380 Q720,380 880,380").replace("Q640,330 990,404", "Q640,392 990,404")
    return re.sub(r'<path d="M(?:545|735),300[^>]*/>', "", a)


@_reg
def zk_rail_office(time="day"):
    """Phòng điểm danh trước ca: bảng ca trực, quầy, đồng hồ chuẩn, máy đo cồn."""
    n = time != "day"
    p = [f'<rect {FULL} fill="{"#dfe4ea" if not n else "#b8c0cd"}"/>',
         f'<rect x="80" y="70" width="430" height="230" fill="#ffffff" stroke="#7d8692" stroke-width="7"/>' + _txt(295, 108, "乗務行路表", 27, "#24477f")
         + "".join(f'<path d="M96,{y} L494,{y}" stroke="#c3cad3" stroke-width="3"/>' for y in range(128, 300, 28))
         + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="14" rx="4" fill="{c}"/>' for x, y, w, c in ((130, 135, 150, "#5a86c8"), (220, 163, 190, "#e08a4a"), (120, 191, 110, "#5a86c8"), (290, 219, 170, "#5fae7a"), (160, 247, 220, "#e08a4a"))),
         f'<circle cx="800" cy="150" r="74" fill="#ffffff" stroke="{INK}" stroke-width="8"/>'
         + "".join(f'<rect x="797" y="84" width="6" height="14" fill="{INK}" transform="rotate({a} 800 150)"/>' for a in range(0, 360, 30))
         + f'<path d="M800,150 L800,104" stroke="{INK}" stroke-width="7"/><path d="M800,150 L834,166" stroke="{INK}" stroke-width="8"/><path d="M800,150 L770,110" stroke="#e53935" stroke-width="3"/>'
         + _txt(800, 262, "標準時計", 24, "#4a4f58"),
         f'<rect x="980" y="80" width="220" height="150" fill="#24477f" stroke="{INK}" stroke-width="5"/>' + _txt(1090, 142, "安全", 44, "#ffffff") + _txt(1090, 198, "第一", 44, "#ffffff"),
         '<rect x="-200" y="430" width="1680" height="490" fill="#a8adb5"/>'
         f'<rect x="420" y="350" width="440" height="120" fill="#c8b48e" stroke="{INK}" stroke-width="5"/><rect x="405" y="334" width="470" height="24" fill="#e6d6b4" stroke="{INK}" stroke-width="5"/>'
         f'<rect x="560" y="284" width="70" height="50" rx="7" fill="#2b2f3a" stroke="{INK}" stroke-width="4"/><path d="M630,300 L668,286" stroke="{INK}" stroke-width="7"/>']
    p.append(_night(time, 0.12))
    return "".join(p)


@_reg
def zk_rail_aisle(time="day"):
    """Khoang khách: hàng ghế xanh hai bên, lối đi giữa."""
    p = [f'<rect {FULL} fill="#eef0f3"/>', '<path d="M-200,0 L1480,0 L820,170 L460,170 Z" fill="#ffffff" stroke="#c9ced6" stroke-width="4"/>',
         '<path d="M560,0 L720,0 L670,170 L610,170 Z" fill="#fffbe0"/>',
         f'<rect x="540" y="170" width="200" height="240" fill="#d5dae1" stroke="#8d96a1" stroke-width="5"/><rect x="600" y="196" width="80" height="214" fill="#aab3bf" stroke="#6b737e" stroke-width="4"/>'
         f'<rect x="560" y="140" width="160" height="28" rx="4" fill="#1d2430"/>' + _txt(640, 162, "まもなく 東京", 20, "#ffb347")]
    for s_ in (-1, 1):
        for k in range(5):
            x = 640 + s_ * (130 + k * k * 24 + k * 34); w = 80 + k * 36; h = 110 + k * 46; y = 290 + k * 16
            p.insert(4, '') if False else None
            p.append(f'<rect x="{x if s_ > 0 else x-w:.0f}" y="{y}" width="{w}" height="{h}" rx="{14+k*3}" fill="#4f7fb5" stroke="{INK}" stroke-width="4"/>'
                     f'<rect x="{(x if s_ > 0 else x-w)+w*0.18:.0f}" y="{y-4}" width="{w*0.64:.0f}" height="{h*0.3:.0f}" rx="8" fill="#ffffff" stroke="{INK}" stroke-width="3"/>')
    p.append('<path d="M600,410 L680,410 L880,720 L400,720 Z" fill="#8f97a3"/>')
    p.append(_night(time, 0.15))
    return "".join(p)


# ================================================================== s07_shobo (1/1/2027)
def _firetruck(x, y, k=1.0):
    """Xe chữa cháy đỏ chung chung nhìn ngang, không tên sở/số xe. (x,y) = góc trái ở mặt đất."""
    return (f'<g transform="translate({x},{y}) scale({k})">'
            f'<path d="M0,-30 L0,-170 Q4,-190 26,-190 L150,-190 L150,-30 Z" fill="#d8342b" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="150" y="-168" width="370" height="138" fill="#d8342b" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M14,-112 L14,-164 Q16,-174 30,-174 L66,-174 L66,-112 Z" fill="#bfe0f2" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="80" y="-174" width="56" height="62" fill="#bfe0f2" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="28" y="-208" width="110" height="18" rx="8" fill="#ff5a4d" stroke="{INK}" stroke-width="5"/>'
            '<path d="M3,-82 L517,-82" stroke="#ffffff" stroke-width="13"/>'
            + "".join(f'<rect x="{168+i*86}" y="-152" width="74" height="56" fill="#c9ced6" stroke="{INK}" stroke-width="4"/>'
                      + "".join(f'<path d="M{172+i*86},{yy} h66" stroke="#8d96a1" stroke-width="3"/>' for yy in (-140, -128, -116, -104)) for i in range(4))
            + f'<path d="M160,-186 L516,-186 M160,-174 L516,-174" stroke="#aeb5bf" stroke-width="7"/>'
            + "".join(f'<path d="M{xx},-188 L{xx},-172" stroke="#aeb5bf" stroke-width="5"/>' for xx in range(180, 516, 34))
            + "".join(f'<circle cx="{cx}" cy="-28" r="33" fill="#26262b" stroke="{INK}" stroke-width="5"/><circle cx="{cx}" cy="-28" r="14" fill="#c9ced6"/>' for cx in (78, 330, 420))
            + f'<circle cx="14" cy="-52" r="10" fill="#fff6c9" stroke="{INK}" stroke-width="4"/></g>')


@_reg
def zk_fire_garage(time="day"):
    """Gara trạm cứu hoả: hai cửa cuốn, xe đỏ, giá treo áo chống cháy."""
    n = time != "day"
    p = [f'<rect {FULL} fill="{"#d9dde3" if not n else "#a9b2c2"}"/>',
         f'<rect x="-200" y="-200" width="1680" height="262" fill="#8f2a24"/><rect x="430" y="6" width="420" height="50" rx="5" fill="#ffffff" stroke="{INK}" stroke-width="4"/>' + _txt(640, 43, "消防署", 36, "#b3261e")]
    for x in (60, 660):
        p.append(f'<rect x="{x}" y="92" width="560" height="340" fill="{"#26324f" if n else "#b9d8ea"}" stroke="#6b737e" stroke-width="10"/>'
                 + f'<rect x="{x}" y="92" width="560" height="54" fill="#c3cad3" stroke="#6b737e" stroke-width="5"/>'
                 + "".join(f'<path d="M{x+4},{y} h552" stroke="#98a1ad" stroke-width="3"/>' for y in (106, 120, 134)))
    p.append(f'<rect x="-200" y="430" width="1680" height="490" fill="#a3a7ae"/><path d="M-200,434 L1480,434" stroke="#7d838d" stroke-width="6"/>'
             '<path d="M60,720 L190,450 M620,720 L610,450 M1230,720 L1110,450" stroke="#f1c40f" stroke-width="9"/>')
    p += [_firetruck(76, 462, 1.0), _firetruck(688, 462, 1.0)]
    for i in range(4):
        x = -110 + i * 42
        p.append(f'<path d="M{x-16},200 L{x+16},200 L{x+20},320 L{x-20},320 Z" fill="#3a3f4b" stroke="{INK}" stroke-width="4"/><path d="M{x-19},270 h38" stroke="#f2d22e" stroke-width="9"/>')
    p.append(_night(time, 0.16))
    return "".join(p)


def _bowl(x, y, k=1.0, left=True):
    """Bát mì đang ăn dở + đôi đũa đặt ngang miệng bát."""
    return (f'<g transform="translate({x},{y}) scale({k})"><ellipse cx="0" cy="44" rx="58" ry="10" fill="#000" opacity="0.16"/>'
            f'<path d="M-76,0 Q-66,48 -30,50 L30,50 Q66,48 76,0 Z" fill="#2f4f8f" stroke="{INK}" stroke-width="5"/><path d="M-66,18 Q0,32 66,18" stroke="#fff" stroke-width="5" fill="none"/>'
            f'<ellipse cx="0" cy="0" rx="76" ry="19" fill="#f6efdf" stroke="{INK}" stroke-width="5"/><ellipse cx="0" cy="2" rx="62" ry="13" fill="#b5763a"/>'
            + ('<path d="M-36,2 Q-20,-9 -4,2 T28,2 M-28,7 Q-10,-3 6,7" stroke="#fff6e0" stroke-width="7" fill="none" stroke-linecap="round"/>' if left else '')
            + f'<path d="M-92,-14 L84,-22 M-92,-5 L86,-13" stroke="{INK}" stroke-width="10" stroke-linecap="round"/><path d="M-92,-14 L84,-22 M-92,-5 L86,-13" stroke="#c0392b" stroke-width="5" stroke-linecap="round"/></g>')


@_reg
def zk_fire_dining(time="day"):
    """Phòng ăn trong trạm: loa lệnh, đồng hồ 12:31, bếp lớn, giá treo nồi."""
    n = time != "day"
    hour = (-40, 30) if n else (4, 186)
    p = [f'<rect {FULL} fill="{"#efe7d6" if not n else "#cfc6b6"}"/>',
         f'<rect x="70" y="90" width="270" height="200" fill="{"#16213f" if n else "#a9d3ef"}" stroke="#8a7a5a" stroke-width="9"/><svg x="75" y="95" width="260" height="190" viewBox="75 95 260 190">{_skyline(70, 340, 288, 977, n, 90)}</svg><path d="M205,90 V290" stroke="#8a7a5a" stroke-width="7"/>',
         f'<circle cx="460" cy="150" r="58" fill="#fff" stroke="{INK}" stroke-width="8"/>'
         + "".join(f'<rect x="457.5" y="98" width="5" height="11" fill="{INK}" transform="rotate({a} 460 150)"/>' for a in range(0, 360, 30))
         + f'<path d="M460,150 V122" stroke="{INK}" stroke-width="8" stroke-linecap="round" transform="rotate({hour[0]+10} 460 150)"/><path d="M460,150 V108" stroke="{INK}" stroke-width="5" stroke-linecap="round" transform="rotate({hour[1]} 460 150)"/>',
         f'<rect x="570" y="86" width="150" height="104" rx="10" fill="#dfe3e8" stroke="{INK}" stroke-width="5"/>' + "".join(f'<path d="M588,{y} h114" stroke="#7d8692" stroke-width="5"/>' for y in (106, 120, 134)) + f'<rect x="584" y="150" width="122" height="30" rx="5" fill="#d8342b" stroke="{INK}" stroke-width="3"/>' + _txt(645, 173, "出動", 24, "#fff"),
         f'<rect x="840" y="250" width="420" height="190" fill="#c9ced6" stroke="{INK}" stroke-width="5"/><rect x="826" y="236" width="448" height="20" fill="#eef0f3" stroke="{INK}" stroke-width="4"/>'
         f'<path d="M905,236 v-66 h150 v66 Z" fill="#aeb5bf" stroke="{INK}" stroke-width="5"/><ellipse cx="980" cy="170" rx="75" ry="14" fill="#dfe3e8" stroke="{INK}" stroke-width="5"/><path d="M905,196 h-22 M1055,196 h22" stroke="{INK}" stroke-width="9"/>'
         + "".join(f'<path d="M{x},150 q14,-16 0,-34 q-14,-16 0,-34" stroke="#fff" stroke-width="7" fill="none" opacity="0.85" stroke-linecap="round"/>' for x in (950, 1005)),
         f'<path d="M1120,60 h150" stroke="#8d96a1" stroke-width="8"/>' + "".join(f'<path d="M{x},64 v46" stroke="{INK}" stroke-width="5"/><circle cx="{x}" cy="128" r="21" fill="#8d96a1" stroke="{INK}" stroke-width="4"/>' for x in (1145, 1200, 1250)),
         '<rect x="-200" y="430" width="1680" height="490" fill="#b99c74"/><path d="M-200,433 L1480,433" stroke="#8a6f4c" stroke-width="6"/>']
    p.append(_night(time, 0.12))
    return "".join(p)


@_reg
def zk_fire_dining_fg(time="day"):
    """Bàn ăn dài; mấy bát mì ăn dở với đũa gác ngang."""
    return (f'<rect x="-200" y="566" width="1680" height="380" fill="#9a744b"/><rect x="-200" y="552" width="1680" height="24" fill="#d8b98a" stroke="{INK}" stroke-width="4"/>'
            + _bowl(190, 520, 0.95) + _bowl(1090, 520, 0.95))


@_reg
def zk_fire_dining_empty(time="day"):
    """Phòng ăn sau khi có lệnh: cả bàn mì bỏ lại, ghế lệch."""
    return zk_fire_dining(time)


@_reg
def zk_fire_dining_empty_fg(time="day"):
    return (f'<rect x="-200" y="566" width="1680" height="380" fill="#9a744b"/><rect x="-200" y="552" width="1680" height="24" fill="#d8b98a" stroke="{INK}" stroke-width="4"/>'
            + "".join(_bowl(x, 520, 0.85) for x in (110, 320, 960, 1170)))


def _house(smoke=True, n=False):
    w = "#e9dcc2" if not n else "#a79c8c"
    sm = ""
    if smoke:
        r = random.Random(7)
        sm = "".join(f'<circle cx="{840+r.randint(-70,70)+i*7}" cy="{250-i*24}" r="{44+i*7+r.randint(-8,8)}" fill="{r.choice(("#4a4d55","#5d616b","#6d727d"))}" opacity="0.9"/>' for i in range(13))
    return (sm + f'<path d="M420,200 L700,80 L980,200 Z" fill="#5a6b86" stroke="{INK}" stroke-width="6"/><rect x="450" y="200" width="500" height="250" fill="{w}" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="500" y="300" width="96" height="150" fill="#7a5a3c" stroke="{INK}" stroke-width="5"/><circle cx="580" cy="378" r="6" fill="#e3bb4b"/>'
            f'<rect x="650" y="250" width="100" height="90" fill="#a9d3ef" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="800" y="240" width="110" height="106" fill="{"#ff9a3c" if smoke else "#a9d3ef"}" stroke="{INK}" stroke-width="5"/>'
            + ('<path d="M806,342 Q812,290 830,312 Q838,262 858,300 Q872,268 884,312 Q900,296 904,342 Z" fill="#ffe14d"/>'
               + "".join(f'<circle cx="{x}" cy="{y}" r="{q}" fill="#4a4d55" opacity="0.88"/>' for x, y, q in ((830, 246, 30), (870, 232, 38), (900, 214, 34))) if smoke else ''))


@_reg
def zk_fire_house(time="day"):
    """Trước một ngôi nhà: khói đen ở cửa sổ bếp, xe đỏ đỗ bên trái, vòi nước trên đường."""
    n = time != "day"
    p = ['<defs>' + _grad("zk_sky_fh", "#0f1a3a" if n else "#9fb9cf", "#33477a" if n else "#e9eff4") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_fh)"/>',
         _skyline(-200, 1480, 380, 655, n, 130), _house(True, n),
         f'<rect x="-200" y="446" width="1680" height="480" fill="#8a8f98"/><path d="M-200,450 L1480,450" stroke="#c9ced6" stroke-width="14"/>',
         _firetruck(-190, 486, 1.05),
         f'<path d="M330,470 Q520,520 690,476 T860,452" stroke="{INK}" stroke-width="19" fill="none"/><path d="M330,470 Q520,520 690,476 T860,452" stroke="#f0e6cf" stroke-width="11" fill="none"/>',
         _night(time, 0.16)]
    return "".join(p)


@_reg
def zk_fire_after(time="day"):
    """Cùng ngôi nhà, lửa đã tắt: cửa sổ cháy sém, đường ướt."""
    n = time != "day"
    p = ['<defs>' + _grad("zk_sky_fa", "#0f1a3a" if n else "#e7a977", "#33477a" if n else "#fdeed6") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_fa)"/>',
         _skyline(-200, 1480, 380, 655, n, 130), _house(False, n),
         f'<path d="M780,232 L930,232 L916,360 L794,360 Z" fill="#3a3434" opacity="0.75"/><rect x="800" y="240" width="110" height="106" fill="#1f1c1c" stroke="{INK}" stroke-width="5"/><path d="M806,240 Q820,190 846,206 Q862,170 884,206 Q904,196 906,240 Z" fill="#3a3434" opacity="0.7"/>',
         '<rect x="-200" y="446" width="1680" height="480" fill="#7b808a"/><path d="M-200,450 L1480,450" stroke="#c9ced6" stroke-width="14"/>'
         '<ellipse cx="420" cy="540" rx="210" ry="20" fill="#b5cbe0" opacity="0.6"/><ellipse cx="960" cy="510" rx="160" ry="14" fill="#b5cbe0" opacity="0.6"/>', _night(time, 0.16)]
    return "".join(p)


@_reg
def zk_fire_before(time="day"):
    """Cùng ngôi nhà, chưa cháy: sạch sẽ, xe đỏ đỗ bên trái, người ta vừa bị gọi tới vô ích."""
    n = time != "day"
    return "".join(['<defs>' + _grad("zk_sky_fb", "#0f1a3a" if n else "#8cc4ee", "#33477a" if n else "#eaf5fc") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_fb)"/>',
                    _skyline(-200, 1480, 380, 655, n, 130), _house(False, n),
                    f'<rect x="-200" y="446" width="1680" height="480" fill="#8a8f98"/><path d="M-200,450 L1480,450" stroke="#c9ced6" stroke-width="14"/>',
                    _firetruck(-190, 486, 1.05), _night(time, 0.16)])


@_reg
def zk_fire_fallen(time="night"):
    """Ngay sau khi mái hiên trước cửa sập: mái gãy chắn cửa, ván và ngói rơi, bụi."""
    r = random.Random(4)
    d = (f'<path d="M440,330 L640,392 L632,418 L432,360 Z" fill="#5a6b86" stroke="{INK}" stroke-width="6"/><path d="M462,300 L492,446 M618,390 L598,446" stroke="#6e4f33" stroke-width="15"/>'
         + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="14" fill="{r.choice(("#a98458","#8a6b4c","#5a6b86","#6e6a66"))}" stroke="{INK}" stroke-width="3" transform="rotate({a} {x} {y})"/>'
                   for x, y, w, a in ((r.randint(430, 620), r.randint(400, 462), r.randint(50, 130), r.randint(-45, 45)) for _ in range(15)))
         + "".join(f'<circle cx="{x}" cy="{y}" r="{q}" fill="#b9b2a6" opacity="0.5"/>' for x, y, q in ((430, 440, 46), (520, 420, 60), (620, 436, 52), (690, 452, 34))))
    return zk_fire_house(time) + d


@_reg
def zk_night_store(time="night"):
    """Cửa hàng nhỏ ban đêm (hư cấu, không tên): đèn sáng, kệ cơm nắm, xe đỏ đỗ ngoài."""
    shelf = "".join(f'<path d="M{x},{y} l20,-36 l20,36 Z" fill="#ffffff" stroke="{INK}" stroke-width="4"/><rect x="{x+12}" y="{y-14}" width="16" height="14" fill="#26362c"/>' for y in (262, 342) for x in range(700, 1000, 58))
    return "".join(['<defs>' + _grad("zk_sky_ns", "#0d1530", "#2d3a5c") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_ns)"/>', _skyline(-200, 1480, 380, 655, True, 120),
                    f'<rect x="420" y="96" width="660" height="350" fill="#eef0f3" stroke="{INK}" stroke-width="6"/><rect x="420" y="96" width="660" height="76" fill="#3c8a5a" stroke="{INK}" stroke-width="6"/>' + _txt(750, 150, "おにぎり", 46, "#ffffff"),
                    f'<rect x="450" y="196" width="190" height="250" fill="#fff6d6" stroke="#6b737e" stroke-width="8"/><path d="M545,196 V446" stroke="#6b737e" stroke-width="7"/><rect x="672" y="196" width="376" height="176" fill="#fff6d6" stroke="#6b737e" stroke-width="8"/><path d="M676,266 H1044 M676,346 H1044" stroke="#c9a66b" stroke-width="9"/>', shelf,
                    f'<rect x="-200" y="446" width="1680" height="480" fill="#3b404c"/><path d="M420,450 L1080,450 L1240,720 L300,720 Z" fill="#fff6d6" opacity="0.14"/><path d="M-200,450 H1480" stroke="#8d96a1" stroke-width="10"/>',
                    _firetruck(-190, 490, 1.05)])


@_reg
def zk_fire_smoke(time="day"):
    """Hành lang đầy khói: chỉ còn sợi dây dẫn đường và một khung cửa mờ."""
    r = random.Random(21)
    p = [f'<rect {FULL} fill="#2b2d33"/>', '<path d="M-200,-200 L430,130 L430,420 L-200,760 Z" fill="#3a3d45"/><path d="M1480,-200 L850,130 L850,420 L1480,760 Z" fill="#3a3d45"/>',
         f'<rect x="430" y="130" width="420" height="290" fill="#4a4e58"/><rect x="560" y="170" width="160" height="250" fill="#ff9a3c" opacity="0.55" stroke="{INK}" stroke-width="6"/><circle cx="696" cy="300" r="8" fill="#e3bb4b"/>',
         '<path d="M-200,760 L430,420 L850,420 L1480,760 L1480,920 L-200,920 Z" fill="#212329"/>',
         "".join(f'<ellipse cx="{r.randint(-100,1380)}" cy="{r.randint(0,330)}" rx="{r.randint(120,260)}" ry="{r.randint(40,90)}" fill="{r.choice(("#5d616b","#6d727d","#4a4d55"))}" opacity="{r.uniform(0.3,0.55):.2f}"/>' for _ in range(26)),
         f'<path d="M80,720 Q380,520 640,430" stroke="#f2d22e" stroke-width="9" fill="none"/>']
    return "".join(p)


@_reg
def zk_fire_smoke_fg(time="day"):
    r = random.Random(33)
    return "".join(f'<ellipse cx="{r.randint(-150,1430)}" cy="{r.randint(600,760)}" rx="{r.randint(160,300)}" ry="{r.randint(40,80)}" fill="#6d727d" opacity="{r.uniform(0.25,0.45):.2f}"/>' for _ in range(14))


@_reg
def zk_fire_school(time="day"):
    """Trường cứu hoả: dùng lại sân tập, đổi biển."""
    return zk_drill_yard(time).replace("警察学校", "消防学校").replace("zk_sky_dy", "zk_sky_fs").replace("#3c5a94", "#2b3a5e")


@_reg
def zk_fire_tower(time="day"):
    """Sân huấn luyện cứu hộ: tháp tập, dây căng ngang giữa hai tháp, lưới."""
    n = time != "day"
    p = ['<defs>' + _grad("zk_sky_ft", "#e79b5a" if n else "#7fbfee", "#fbe3c3" if n else "#eef7fd") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_ft)"/>', _skyline(-200, 1480, 400, 414, False, 90)]
    for x in (110, 930):
        p.append(f'<rect x="{x}" y="40" width="240" height="390" fill="#d5cbb8" stroke="{INK}" stroke-width="6"/>'
                 + "".join(f'<rect x="{x+34}" y="{y}" width="172" height="66" fill="#6b6458" stroke="{INK}" stroke-width="5"/><path d="M{x+34},{y+44} h172" stroke="#e0641a" stroke-width="7"/>' for y in (70, 190, 310)))
    p.append(f'<path d="M350,110 Q640,134 930,110" stroke="{INK}" stroke-width="11" fill="none"/><path d="M350,110 Q640,134 930,110" stroke="#f4f1ea" stroke-width="6" fill="none"/>'
             '<path d="M350,330 Q640,392 930,330" stroke="#2c5490" stroke-width="7" fill="none"/>'
             + '<rect x="-200" y="428" width="1680" height="500" fill="#c8b083"/><path d="M-200,431 H1480" stroke="#a08a5c" stroke-width="6"/>')
    return "".join(p)


@_reg
def zk_quake_site(time="day"):
    """Hiện trường động đất (hư cấu): nhà gỗ đổ nghiêng, máy xúc dừng, đèn chiếu."""
    n = time != "day"
    r = random.Random(9)
    p = ['<defs>' + _grad("zk_sky_qs", "#0d1530" if n else "#a9b6c4", "#2d3a5c" if n else "#e6ebf0") + '</defs>', f'<rect {FULL} fill="url(#zk_sky_qs)"/>',
         f'<rect x="-200" y="400" width="1680" height="520" fill="#8d8577"/>',
         f'<path d="M330,300 L640,170 L1010,270 L960,310 L660,226 L372,338 Z" fill="#4f5d76" stroke="{INK}" stroke-width="6"/>'
         f'<path d="M380,336 L660,230 L950,312 L1010,440 L320,440 Z" fill="#b9a88a" stroke="{INK}" stroke-width="6"/>'
         f'<path d="M560,440 L600,330 L700,322 L720,440 Z" fill="#1d1b1a" stroke="{INK}" stroke-width="5"/>']
    for _ in range(26):
        x, y, a, w = r.randint(260, 1040), r.randint(380, 470), r.randint(-50, 50), r.randint(70, 190)
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="15" fill="{r.choice(("#a98458","#8a6b4c","#c2a27a","#6e6a66"))}" stroke="{INK}" stroke-width="3" transform="rotate({a} {x} {y})"/>')
    p.append(f'<g transform="translate(60,452)"><rect x="-60" y="-34" width="200" height="40" rx="20" fill="#2b2f3a" stroke="{INK}" stroke-width="5"/><path d="M-30,-36 V-120 H70 L96,-36 Z" fill="#f1c40f" stroke="{INK}" stroke-width="5"/><rect x="2" y="-108" width="60" height="44" fill="#bfe0f2" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M90,-60 L190,-210 L270,-120" stroke="{INK}" stroke-width="30" fill="none" stroke-linejoin="round"/><path d="M90,-60 L190,-210 L270,-120" stroke="#f1c40f" stroke-width="20" fill="none" stroke-linejoin="round"/><path d="M252,-130 l40,8 -10,46 -46,-14 Z" fill="#6b737e" stroke="{INK}" stroke-width="5"/></g>')
    p.append(f'<path d="M1180,440 V180" stroke="{INK}" stroke-width="10"/><rect x="1130" y="130" width="100" height="56" rx="6" fill="{"#fff6c9" if n else "#dfe3e8"}" stroke="{INK}" stroke-width="5"/>'
             + ('<path d="M1130,186 L560,470 L940,470 L1190,186 Z" fill="#fff6c9" opacity="0.16"/>' if n else ''))
    p.append(_night(time, 0.1))
    return "".join(p)


@_reg
def zk_udon_shop(time="day"):
    """Quán mì udon nhỏ: rèm xanh, thực đơn giấy, quầy gỗ; qua cửa thấy gara đỏ."""
    p = [f'<rect {FULL} fill="#f1e2c4"/>', "".join(f'<path d="M{x},-200 V430" stroke="#d9c39a" stroke-width="4"/>' for x in range(-180, 1480, 80)),
         f'<rect x="440" y="110" width="400" height="320" fill="#a9d3ef" stroke="#6b4a2b" stroke-width="12"/><rect x="446" y="250" width="388" height="174" fill="#d9dde3"/>'
         f'<svg x="446" y="116" width="388" height="308" viewBox="446 116 388 308">{_firetruck(470, 420, 0.66)}</svg><path d="M640,110 V430" stroke="#6b4a2b" stroke-width="9"/>',
         "".join(f'<path d="M{440+i*100},96 h97 v92 q-48,12 -97,0 Z" fill="#23406e" stroke="{INK}" stroke-width="4"/>' + _txt(488 + i * 100, 160, t, 52, "#ffffff") for i, t in enumerate(("う", "ど", "ん", "処"))),
         f'<rect x="420" y="84" width="440" height="14" fill="#6b4a2b" stroke="{INK}" stroke-width="3"/>']
    for i, t in enumerate(("つけうどん", "かけうどん", "おにぎり")):
        p.append(f'<rect x="{70+i*104}" y="110" width="78" height="250" fill="#fffaf0" stroke="#8a6b4c" stroke-width="4"/>' + "".join(_txt(109 + i * 104, 152 + k * 44, c, 36, "#2a2a2e") for k, c in enumerate(t)))
    p.append(f'<rect x="930" y="250" width="300" height="16" fill="#6b4a2b" stroke="{INK}" stroke-width="4"/>' + "".join(f'<path d="M{x},212 q4,38 24,38 h20 q20,0 24,-38 Z" fill="{c}" stroke="{INK}" stroke-width="4"/>' for x, c in ((950, "#2f4f8f"), (1044, "#b5483a"), (1138, "#2f4f8f")))
             + '<rect x="-200" y="430" width="1680" height="490" fill="#a8875c"/>')
    return "".join(p)


@_reg
def zk_udon_shop_fg(time="day"):
    return (f'<rect x="-200" y="566" width="1680" height="380" fill="#8a5a33"/><rect x="-200" y="552" width="1680" height="24" fill="#c08a52" stroke="{INK}" stroke-width="4"/>' + _bowl(640, 520, 1.0))


def register():
    """Gắn các hàm zk_ vào module backgrounds để render.py tìm thấy bằng getattr(bg, tên)."""
    for name in NAMES:
        setattr(_b, name, globals()[name])


register()
