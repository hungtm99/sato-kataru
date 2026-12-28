"""Bối cảnh vẽ bằng code, khung thế giới 1280x720.

Mỗi bối cảnh là một hàm <tên>(time) trả về SVG nền; nếu có tiền cảnh che
thân dưới nhân vật thì thêm hàm <tên>_fg(time). time = "day" hoặc "night".
Thêm bối cảnh mới: viết thêm một cặp hàm như vậy, tên dùng thẳng trong .sk.
"""
import random
from functools import lru_cache

INK = "#1b1b1f"
FONT = "'Noto Sans CJK JP', 'Noto Sans JP', 'Yu Gothic', 'Meiryo', sans-serif"
FULL = 'x="-200" y="-200" width="1680" height="1120"'


def _grad(id_, top, bottom):
    return (f'<linearGradient id="{id_}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>')


def _skyline(x0, x1, base, seed, night=False, max_h=300):
    rng = random.Random(seed)
    p, x = [], x0
    while x < x1:
        w = rng.randint(40, 90); h = rng.randint(90, max_h)
        w = min(w, x1 - x)
        shade = rng.choice(["#2a3348", "#323c55", "#252d40"] if night else
                           ["#7d8fa6", "#8a9bb0", "#6f8299", "#95a5b8"])
        p.append(f'<rect x="{x}" y="{base-h}" width="{w}" height="{h}" fill="{shade}"/>')
        for wy in range(base - h + 12, base - 10, 18):
            for wx in range(x + 8, x + w - 10, 16):
                if rng.random() < (0.35 if night else 0.5):
                    col = "#ffd98a" if night else "#c9d6e4"
                    p.append(f'<rect x="{wx}" y="{wy}" width="7" height="9" fill="{col}" opacity="0.85"/>')
        x += w + rng.randint(2, 10)
    return "".join(p)


def _night(time, strength=0.35):
    return f'<rect {FULL} fill="#0b1430" opacity="{strength}"/>' if time == "night" else ""


def _ceiling_lights(xs, on=True):
    col = "#f4f7fb" if on else "#9aa6b3"
    return "".join(f'<rect x="{x-110}" y="-10" width="220" height="22" rx="6" fill="{col}" '
                   f'stroke="#9aa6b3" stroke-width="3"/>' for x in xs)


# ------------------------------------------------------------------ phòng họp
@lru_cache(maxsize=None)
def meeting_room(time="day"):
    n = time == "night"
    p = ['<defs>' + _grad("wall_m", "#d7e0ea", "#b9c6d4")
         + _grad("sky_m", "#1b2a4a" if n else "#9fb8d3", "#3a4d70" if n else "#dbe6f1") + '</defs>',
         f'<rect {FULL} fill="url(#wall_m)"/>',
         '<rect x="60" y="70" width="720" height="400" fill="url(#sky_m)" stroke="#5d6b7a" stroke-width="10"/>',
         _skyline(66, 774, 470, 42, n)]
    for gx in (300, 540):
        p.append(f'<rect x="{gx-5}" y="70" width="10" height="400" fill="#5d6b7a"/>')
    p.append('<rect x="60" y="260" width="720" height="8" fill="#5d6b7a"/>')
    p.append('<rect x="860" y="90" width="360" height="230" rx="6" fill="#f7f9fb" stroke="#8994a1" stroke-width="6"/>')
    p.append(f'<text x="1040" y="150" text-anchor="middle" font-family="{FONT}" font-size="26" '
             'font-weight="bold" fill="#2f5fb3">営業第二部 定例会議</text>')
    for i, wv in enumerate((240, 200, 260)):
        p.append(f'<rect x="900" y="{185+i*34}" width="{wv}" height="12" rx="6" fill="#c3cbd5"/>')
    p.append(_ceiling_lights((240, 640, 1040)))
    p.append(f'<rect {FULL} fill="#3b5a8c" opacity="0.06"/>' + _night(time, 0.2))
    return "".join(p)


@lru_cache(maxsize=None)
def meeting_room_fg(time="day"):
    return ('<rect x="-200" y="610" width="1680" height="400" fill="#5b3e2b"/>'
            '<rect x="-200" y="610" width="1680" height="14" fill="#7a5640"/>'
            f'<rect x="-200" y="606" width="1680" height="6" fill="{INK}" opacity="0.6"/>'
            '<g transform="rotate(-4 560 640)"><rect x="470" y="628" width="170" height="40" fill="#fbfbf8" '
            'stroke="#9a9a9a" stroke-width="2"/><rect x="484" y="638" width="110" height="6" fill="#c8c8c8"/></g>'
            '<g transform="rotate(6 840 640)"><rect x="770" y="630" width="150" height="38" fill="#fbfbf8" '
            'stroke="#9a9a9a" stroke-width="2"/></g>' + _night(time, 0.15))


# ------------------------------------------------------------------ văn phòng mở tầng 6
@lru_cache(maxsize=None)
def office(time="day"):
    n = time == "night"
    p = ['<defs>' + _grad("wall_o", "#eef0ea", "#d9dccf")
         + _grad("sky_o", "#13203a" if n else "#a9c3dc", "#2e4266" if n else "#e2ecf5") + '</defs>',
         f'<rect {FULL} fill="url(#wall_o)"/>',
         # dải cửa kính phía sau
         '<rect x="-40" y="60" width="1360" height="240" fill="url(#sky_o)" stroke="#6b7480" stroke-width="8"/>',
         _skyline(-36, 1316, 300, 7, n, 200)]
    for gx in range(160, 1300, 220):
        p.append(f'<rect x="{gx-4}" y="60" width="8" height="240" fill="#6b7480"/>')
    # hai hàng bàn làm việc phía xa, có màn hình
    for row, (y, sc) in enumerate(((360, 0.8), (420, 1.0))):
        p.append(f'<rect x="-100" y="{y+40*sc}" width="1480" height="{26*sc}" fill="#c9c3b5" stroke="#8d877a" stroke-width="2"/>')
        for i in range(-1, 9):
            x = i * 160 + (80 if row else 0)
            lit = "#9fd0ff" if not n else ("#bfe3ff" if (i + row) % 3 == 0 else "#2b3140")
            p.append(f'<rect x="{x}" y="{y}" width="{70*sc:.0f}" height="{42*sc:.0f}" rx="3" fill="{lit}" '
                     f'stroke="#3d4350" stroke-width="3"/>'
                     f'<rect x="{x+30*sc:.0f}" y="{y+42*sc:.0f}" width="8" height="{10*sc:.0f}" fill="#3d4350"/>')
    # bảng chỉ tiêu và đồng hồ
    p.append('<rect x="980" y="320" width="220" height="120" fill="#fbfbf6" stroke="#8d877a" stroke-width="4"/>'
             f'<text x="1090" y="352" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="bold" '
             'fill="#c8202b">今月の目標</text>'
             + "".join(f'<rect x="{1000+i*36}" y="{430-h}" width="24" height="{h}" fill="#2f6fd0"/>'
                       for i, h in enumerate((30, 44, 38, 60, 52))))
    p.append(f'<circle cx="80" cy="360" r="34" fill="white" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M80,360 L80,338 M80,360 L96,366" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
    p.append(_ceiling_lights((200, 640, 1080), not n or True))
    p.append(_night(time, 0.28))
    return "".join(p)


@lru_cache(maxsize=None)
def office_fg(time="day"):
    return ('<rect x="-200" y="618" width="1680" height="400" fill="#bfb8a8"/>'
            '<rect x="-200" y="612" width="1680" height="12" fill="#d8d2c4" stroke="#8d877a" stroke-width="2"/>'
            # màn hình quay lưng, cốc, tập giấy
            f'<rect x="-40" y="520" width="190" height="110" rx="6" fill="#3d4350" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="1120" y="580" width="44" height="46" rx="6" fill="white" stroke="{INK}" stroke-width="3"/>'
            '<path d="M1164,592 Q1182,600 1164,614" stroke="#1b1b1f" stroke-width="3" fill="none"/>'
            '<rect x="560" y="626" width="160" height="30" fill="#fbfbf8" stroke="#9a9a9a" stroke-width="2"/>'
            '<rect x="570" y="618" width="150" height="10" fill="#f0efe8" stroke="#9a9a9a" stroke-width="2"/>'
            + _night(time, 0.2))


# ------------------------------------------------------------------ phòng trà 給湯室
@lru_cache(maxsize=None)
def break_room(time="day"):
    n = time == "night"
    p = [f'<rect {FULL} fill="#efe6d6"/>',
         # gạch ốp tường
         ''.join(f'<path d="M-200,{y} L1480,{y}" stroke="#ddd0b8" stroke-width="2"/>' for y in range(280, 620, 40)),
         ''.join(f'<path d="M{x},280 L{x},620" stroke="#ddd0b8" stroke-width="2"/>' for x in range(-200, 1480, 60)),
         # tủ treo
         ''.join(f'<rect x="{x}" y="60" width="200" height="170" rx="4" fill="#c9a77a" stroke="{INK}" stroke-width="3"/>'
                 f'<circle cx="{x+180}" cy="150" r="5" fill="#7a5a35"/>' for x in (120, 330, 540)),
         # cửa sổ nhỏ
         f'<rect x="800" y="80" width="220" height="160" fill="{"#1f2c4a" if n else "#bcd5ea"}" stroke="#7a6a55" stroke-width="8"/>',
         '<path d="M910,80 L910,240 M800,160 L1020,160" stroke="#7a6a55" stroke-width="6"/>',
         # tủ lạnh
         f'<rect x="1080" y="140" width="190" height="480" rx="10" fill="#f4f4f2" stroke="{INK}" stroke-width="4"/>'
         f'<path d="M1080,330 L1270,330" stroke="{INK}" stroke-width="3"/>'
         f'<rect x="1100" y="200" width="10" height="80" rx="4" fill="#9a9a9a"/>'
         # giấy nhắc dán tủ lạnh
         f'<rect x="1150" y="360" width="80" height="60" fill="#fff6a8" stroke="#c9b84a" stroke-width="2" transform="rotate(4 1190 390)"/>'
         f'<text x="1190" y="396" text-anchor="middle" font-family="{FONT}" font-size="16" fill="#555" '
         'transform="rotate(4 1190 390)">名前を書く！</text>',
         _ceiling_lights((640,)), _night(time, 0.3)]
    return "".join(p)


@lru_cache(maxsize=None)
def break_room_fg(time="day"):
    return (f'<rect x="-200" y="600" width="1680" height="400" fill="#a88a62"/>'
            f'<rect x="-200" y="590" width="1680" height="20" fill="#d9d6cf" stroke="{INK}" stroke-width="2"/>'
            # ấm siêu tốc và hộp trà
            f'<path d="M150,590 L150,520 Q190,500 230,520 L230,590 Z" fill="#e8e8e8" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M230,535 Q258,548 232,572" stroke="{INK}" stroke-width="4" fill="none"/>'
            f'<rect x="980" y="540" width="70" height="52" fill="#4f7a3a" stroke="{INK}" stroke-width="3"/>'
            f'<text x="1015" y="574" text-anchor="middle" font-family="{FONT}" font-size="20" fill="white">お茶</text>'
            + _night(time, 0.2))


# ------------------------------------------------------------------ sân thượng
@lru_cache(maxsize=None)
def rooftop(time="day"):
    n = time == "night"
    sky_t, sky_b = ("#0e1a36", "#3a3f6b") if n else ("#f2a35e", "#fbe3b8")  # ngày = hoàng hôn
    p = ['<defs>' + _grad("sky_r", sky_t, sky_b) + '</defs>',
         f'<rect {FULL} fill="url(#sky_r)"/>',
         ('' if n else '<circle cx="980" cy="300" r="70" fill="#ffd27a" opacity="0.9"/>'),
         _skyline(-200, 1480, 470, 99, n, 260),
         '<rect x="-200" y="470" width="1680" height="500" fill="#9a9a96"/>',
         # lan can
         f'<rect x="-200" y="430" width="1680" height="10" fill="#6c7078" stroke="{INK}" stroke-width="2"/>'
         + ''.join(f'<rect x="{x}" y="430" width="8" height="70" fill="#6c7078"/>' for x in range(-200, 1480, 70)),
         # chậu cây của 渡辺
         ''.join(f'<rect x="{x}" y="500" width="90" height="60" fill="#8a5a3a" stroke="{INK}" stroke-width="3"/>'
                 f'<ellipse cx="{x+45}" cy="494" rx="56" ry="34" fill="#5d8a3a" stroke="{INK}" stroke-width="3"/>'
                 for x in (40, 1120)),
         _night(time, 0.15)]
    return "".join(p)


# ------------------------------------------------------------------ kho hồ sơ dưới hầm
@lru_cache(maxsize=None)
def storage(time="day"):
    rng = random.Random(5)
    p = [f'<rect {FULL} fill="#5d6068"/>']
    for sx in (-60, 340, 740, 1140):
        p.append(f'<rect x="{sx}" y="40" width="360" height="600" fill="#43464d" stroke="{INK}" stroke-width="4"/>')
        for sy in (120, 260, 400, 540):
            p.append(f'<rect x="{sx}" y="{sy}" width="360" height="10" fill="#7c8088"/>')
            x = sx + 10
            while x < sx + 340:
                w = rng.randint(50, 90)
                col = rng.choice(["#b59a6a", "#a68a5a", "#c2a878"])
                h = rng.randint(70, 110)
                p.append(f'<rect x="{x}" y="{sy-h}" width="{w}" height="{h}" fill="{col}" stroke="{INK}" stroke-width="2"/>')
                if rng.random() < 0.5:
                    p.append(f'<rect x="{x+10}" y="{sy-h+14}" width="{w-20}" height="16" fill="white" opacity="0.8"/>')
                x += w + 6
    # đèn huỳnh quang chập chờn, ánh sáng hẹp
    p.append('<rect x="520" y="-10" width="240" height="18" fill="#e9f2ff"/>')
    p.append('<path d="M520,8 L760,8 L1000,720 L280,720 Z" fill="#e9f2ff" opacity="0.10"/>')
    p.append(f'<rect {FULL} fill="#0b0f1e" opacity="0.25"/>')
    return "".join(p)


@lru_cache(maxsize=None)
def storage_fg(time="day"):
    return ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{INK}" stroke-width="3"/>'
                   f'<path d="M{x},{y+18} L{x+w},{y+18}" stroke="#7a6240" stroke-width="3"/>'
                   for x, y, w, h, c in ((-60, 560, 260, 200, "#b59a6a"), (180, 600, 200, 160, "#a68a5a"),
                                         (1040, 580, 300, 180, "#c2a878")))


# ------------------------------------------------------------------ ga 神田
@lru_cache(maxsize=None)
def kanda_station(time="night"):
    n = time != "day"
    p = ['<defs>' + _grad("sky_k", "#0b1226" if n else "#9fb8d3", "#28324f" if n else "#dbe6f1") + '</defs>',
         f'<rect {FULL} fill="url(#sky_k)"/>',
         _skyline(-200, 1480, 430, 31, n, 240),
         # mái che sân ga
         f'<path d="M-200,40 L1480,40 L1480,90 L-200,90 Z" fill="#3a3e48" stroke="{INK}" stroke-width="3"/>',
         ''.join(f'<rect x="{x}" y="90" width="16" height="420" fill="#4a4f5c"/>' for x in (120, 760)),
         # biển tên ga kiểu JR
         f'<rect x="380" y="130" width="460" height="110" rx="8" fill="white" stroke="{INK}" stroke-width="4"/>'
         f'<rect x="380" y="214" width="460" height="16" fill="#5aa832"/>'
         f'<text x="610" y="190" text-anchor="middle" font-family="{FONT}" font-size="56" font-weight="900" fill="{INK}">神田</text>'
         f'<text x="610" y="210" text-anchor="middle" font-family="{FONT}" font-size="18" fill="#444">Kanda</text>',
         # đèn sân ga
         ''.join(f'<rect x="{x}" y="90" width="140" height="10" fill="#fff7d6"/>' for x in (-80, 460, 1000)),
         # mặt sân ga + vạch vàng
         '<rect x="-200" y="500" width="1680" height="400" fill="#7a7c82"/>',
         '<rect x="-200" y="540" width="1680" height="22" fill="#e8c437"/>',
         f'<rect {FULL} fill="#0b1430" opacity="{0.22 if n else 0}"/>']
    return "".join(p)


# ------------------------------------------------------------------ cầu thang thoát hiểm 非常階段
@lru_cache(maxsize=None)
def stairwell(time="day"):
    p = [f'<rect {FULL} fill="#9a9c98"/>',
         # vệt ố bê tông
         ''.join(f'<rect x="{x}" y="-200" width="3" height="1120" fill="#8c8e8a"/>' for x in range(-200, 1480, 90)),
         # bậc cầu thang chéo phía sau
         ''.join(f'<rect x="{560+i*48}" y="{560-i*34}" width="760" height="34" fill="#b3b5b0" '
                 f'stroke="#6d6f6b" stroke-width="2"/>' for i in range(12)),
         # tay vịn
         '<path d="M520,470 L1100,62" stroke="#c9a23a" stroke-width="12" stroke-linecap="round"/>',
         ''.join(f'<rect x="{560+i*96}" y="{440-i*68}" width="8" height="120" fill="#7a7c78"/>' for i in range(6)),
         # cửa sắt và biển thoát hiểm xanh
         f'<rect x="60" y="120" width="300" height="520" fill="#6f7f8e" stroke="{INK}" stroke-width="5"/>'
         f'<circle cx="320" cy="400" r="12" fill="#c9cfd5" stroke="{INK}" stroke-width="3"/>'
         f'<rect x="120" y="40" width="190" height="60" fill="#1d9b4a" stroke="{INK}" stroke-width="3"/>'
         f'<text x="215" y="82" text-anchor="middle" font-family="{FONT}" font-size="30" font-weight="bold" fill="white">非常口</text>',
         # bóng đèn trần đơn độc
         '<circle cx="760" cy="0" r="40" fill="#fff8d8" opacity="0.9"/>',
         '<path d="M720,0 L800,0 L1100,720 L420,720 Z" fill="#fff8d8" opacity="0.07"/>',
         f'<rect {FULL} fill="#0b0f1e" opacity="{0.35 if time == "night" else 0.15}"/>']
    return "".join(p)


# ------------------------------------------------------------------ phòng họp của khách ツキミマート
@lru_cache(maxsize=None)
def client_room(time="day"):
    p = ['<defs>' + _grad("wall_c", "#efe4d0", "#dccbb0") + '</defs>',
         f'<rect {FULL} fill="url(#wall_c)"/>',
         # ốp gỗ chân tường
         '<rect x="-200" y="430" width="1680" height="300" fill="#a5784e"/>',
         ''.join(f'<path d="M{x},430 L{x},730" stroke="#8a6240" stroke-width="3"/>' for x in range(-200, 1480, 120)),
         # logo công ty khách
         f'<circle cx="640" cy="150" r="58" fill="#f2c94c" stroke="{INK}" stroke-width="4"/>'
         f'<circle cx="664" cy="134" r="52" fill="#efe4d0"/>'
         f'<text x="640" y="262" text-anchor="middle" font-family="{FONT}" font-size="40" font-weight="900" '
         f'fill="#2b3a55" letter-spacing="6">ツキミマート株式会社</text>',
         # cây cảnh và tranh
         f'<rect x="80" y="90" width="220" height="150" fill="#cfe0c3" stroke="#7a5a35" stroke-width="8"/>'
         f'<path d="M80,240 L160,150 L220,200 L300,120 L300,240 Z" fill="#7aa35a"/>',
         f'<rect x="1080" y="330" width="70" height="100" fill="#8a5a3a" stroke="{INK}" stroke-width="3"/>'
         f'<ellipse cx="1115" cy="300" rx="70" ry="80" fill="#5d8a3a" stroke="{INK}" stroke-width="3"/>',
         _ceiling_lights((300, 980))]
    return "".join(p)


@lru_cache(maxsize=None)
def client_room_fg(time="day"):
    return ('<rect x="-200" y="612" width="1680" height="400" fill="#f4f1ea"/>'
            '<rect x="-200" y="606" width="1680" height="12" fill="#d8d2c4" stroke="#8d877a" stroke-width="2"/>'
            '<rect x="420" y="626" width="170" height="36" fill="#fbfbf8" stroke="#9a9a9a" stroke-width="2"/>'
            '<rect x="700" y="630" width="170" height="36" fill="#fbfbf8" stroke="#9a9a9a" stroke-width="2"/>'
            f'<rect x="980" y="590" width="40" height="36" rx="4" fill="#3d6a8a" stroke="{INK}" stroke-width="2"/>')


# ------------------------------------------------------------------ 居酒屋（忘年会の店）
@lru_cache(maxsize=None)
def izakaya(time="night"):
    p = ['<defs>' + _grad("wall_i", "#7a4a2a", "#5a341d") + '</defs>',
         f'<rect {FULL} fill="url(#wall_i)"/>',
         # ván gỗ dọc
         ''.join(f'<rect x="{x}" y="-200" width="4" height="1120" fill="#4a2a15" opacity="0.6"/>' for x in range(-200, 1480, 64)),
         # dầm ngang
         f'<rect x="-200" y="60" width="1680" height="26" fill="#3d2211" stroke="{INK}" stroke-width="3"/>',
         ]
    menu = [("枝豆", "280"), ("唐揚げ", "480"), ("刺身", "780"), ("おでん", "380"), ("焼き鳥", "350"), ("生", "550")]
    for i, (name, price) in enumerate(menu):
        x = 470 + i * 70
        p.append(f'<rect x="{x}" y="100" width="58" height="236" fill="#f6ecd2" stroke="#3d2211" stroke-width="3"/>')
        for k, chx in enumerate(name):
            p.append(f'<text x="{x+29}" y="{136 + k*32}" text-anchor="middle" font-family="{FONT}" font-size="27" '
                     f'font-weight="bold" fill="#222">{chx}</text>')
        p.append(f'<text x="{x+29}" y="322" text-anchor="middle" font-family="{FONT}" font-size="17" fill="#b0281e">{price}</text>')
    # đèn lồng 提灯
    for cx in (230, 1080):
        p.append(f'<path d="M{cx},86 L{cx},120" stroke="{INK}" stroke-width="4"/>'
                 f'<ellipse cx="{cx}" cy="200" rx="70" ry="86" fill="#e0412f" stroke="{INK}" stroke-width="4"/>'
                 + ''.join(f'<path d="M{cx-66},{y} Q{cx},{y+10} {cx+66},{y}" stroke="#a52a1c" stroke-width="3" fill="none"/>'
                           for y in (150, 180, 210, 240))
                 + f'<rect x="{cx-40}" y="108" width="80" height="18" rx="4" fill="#2b1a10"/>'
                 f'<rect x="{cx-40}" y="276" width="80" height="18" rx="4" fill="#2b1a10"/>'
                 f'<text x="{cx}" y="222" text-anchor="middle" font-family="{FONT}" font-size="64" font-weight="900" fill="#1b1b1f">酒</text>'
                 f'<circle cx="{cx}" cy="200" r="150" fill="#ffb347" opacity="0.10"/>')
    # cửa trượt giấy 障子 ở xa
    p.append(f'<rect x="-60" y="360" width="400" height="260" fill="#f3ead6" stroke="#3d2211" stroke-width="6"/>'
             + ''.join(f'<path d="M{x},360 L{x},620" stroke="#3d2211" stroke-width="3"/>' for x in range(20, 340, 80))
             + ''.join(f'<path d="M-60,{y} L340,{y}" stroke="#3d2211" stroke-width="3"/>' for y in range(420, 620, 60)))
    # quầy bar phía sau bên phải + chai rượu
    p.append(f'<rect x="900" y="380" width="420" height="40" fill="#3d2211" stroke="{INK}" stroke-width="3"/>'
             + ''.join(f'<rect x="{x}" y="{330 - (i % 3) * 8}" width="22" height="{50 + (i % 3) * 8}" rx="6" '
                       f'fill="{("#2f5d3a", "#7b2c1f", "#d8c27a")[i % 3]}" stroke="{INK}" stroke-width="2"/>'
                       for i, x in enumerate(range(930, 1290, 40))))
    p.append(f'<rect {FULL} fill="#ffb347" opacity="0.08"/>')   # ánh đèn ấm
    return "".join(p)


@lru_cache(maxsize=None)
def izakaya_fg(time="night"):
    """Bàn gỗ che nửa dưới: nhân vật trông như đang ngồi quanh bàn."""
    dishes = (f'<ellipse cx="300" cy="604" rx="70" ry="16" fill="#f4f1ea" stroke="{INK}" stroke-width="3"/>'
              + ''.join(f'<ellipse cx="{280 + k*16}" cy="{598 - (k % 2) * 4}" rx="9" ry="6" fill="#7db04a" stroke="{INK}" stroke-width="1.5"/>'
                        for k in range(4))
              + f'<ellipse cx="900" cy="604" rx="80" ry="18" fill="#f4f1ea" stroke="{INK}" stroke-width="3"/>'
              + ''.join(f'<circle cx="{870 + k*20}" cy="{596 - (k % 2) * 5}" r="12" fill="#c8812f" stroke="{INK}" stroke-width="2"/>'
                        for k in range(4))
              + f'<rect x="600" y="560" width="24" height="44" rx="8" fill="#5a3418" stroke="{INK}" stroke-width="2"/>'
              + f'<rect x="632" y="574" width="18" height="30" rx="4" fill="#f6ecd2" stroke="{INK}" stroke-width="2"/>')
    return (f'<rect x="-200" y="600" width="1680" height="400" fill="#8a5a33"/>'
            f'<rect x="-200" y="592" width="1680" height="22" fill="#a8723f" stroke="{INK}" stroke-width="3"/>'
            + ''.join(f'<path d="M{x},614 L{x+40},720" stroke="#6e4524" stroke-width="3"/>' for x in range(-200, 1480, 120))
            + dishes)
