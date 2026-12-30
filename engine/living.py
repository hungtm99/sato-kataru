"""Nền sống (31/12/2026): cho các bối cảnh tĩnh chuyển động theo thời gian t của cảnh. KHÔNG sửa hàm vẽ nền gốc.

Cách làm: lấy SVG nền đã vẽ (có bộ nhớ đệm), tách đúng nhóm hình cần động rồi dịch/xoay theo t.
Hàm thuần của t nên vẽ song song được. Nền không có trong danh sách vẫn được mây trôi / đèn nhấp nháy nếu có trời.
Tắt: SAKURA_LIVING=0.
"""
import math, os, random, re
import backgrounds as B
import backgrounds_zukan as Z

ON = os.environ.get("SAKURA_LIVING", "1") != "0"
T = [0.0]
NOW = {"script": None, "lines": []}
INK = B.INK
_SPLIT = {}


def _ez(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ mảnh dùng chung
def _cloud(x, y, k, op):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.2f})" fill="#ffffff" opacity="{op}">'
            '<ellipse cx="0" cy="0" rx="62" ry="20"/><ellipse cx="-24" cy="-14" rx="30" ry="22"/><ellipse cx="18" cy="-20" rx="36" ry="28"/></g>')


def _clouds(t, x0, y0, w, h, seed):
    r = random.Random(seed)
    out, span = "", w + 260
    n = max(2, min(5, int(w / 320)))
    for i in range(n):
        k = r.uniform(0.7, 1.25) * min(1, max(0.45, h / 330))
        x = x0 - 130 + (i * span / n + r.uniform(0, 80) + t * r.uniform(9, 17)) % span
        out += _cloud(x, y0 + h * r.uniform(0.14, 0.42), k, 0.8)
    return f'<svg x="{x0}" y="{y0}" width="{w}" height="{h}" viewBox="{x0} {y0} {w} {h}">{out}</svg>'


def _night_sky(t, x0, y0, w, h, seed):
    r = random.Random(seed)
    s = ""
    for _ in range(int(w * h / 16000)):
        tw = 0.35 + 0.55 * abs(math.sin(t * r.uniform(0.7, 1.8) + r.uniform(0, 6)))
        s += f'<circle cx="{r.uniform(x0+8, x0+w-8):.0f}" cy="{y0 + h * r.uniform(0.04, 0.42):.0f}" r="{r.uniform(1.2, 2.4):.1f}" fill="#fff" opacity="{tw:.2f}"/>'
    px = x0 + (t * 16 + r.uniform(0, w)) % (w + 80) - 40            # đèn máy bay xa
    if (t * 1.1) % 1 < 0.5:
        s += f'<circle cx="{px:.0f}" cy="{y0 + h * 0.17:.0f}" r="3" fill="#ff7a6b"/>'
    return f'<svg x="{x0}" y="{y0}" width="{w}" height="{h}" viewBox="{x0} {y0} {w} {h}">{s}</svg>'


SKY = re.compile(r'<rect ([^>]*)fill="url\(#(?:zk_)?sky[^"]*\)"[^>]*/>')
WIN = 'fill="#ffd98a" opacity="0.85"/>'


def _sky(svg, name, night):
    """Tìm mảng trời trong nền -> (đầu, đuôi, khung trời). Mây/sao chèn ngay sau trời nên nhà cửa vẫn che phía trước."""
    m = SKY.search(svg)
    if not m:
        return None
    a = dict(re.findall(r'(\w+)="(-?[\d.]+)"', m.group(1)))
    if not {"x", "y", "width", "height"} <= set(a):
        return None
    x, y, w, h = (int(float(a[k])) for k in ("x", "y", "width", "height"))
    if y < 0:
        h, y = h + y, 0
    if h > 480:
        h = 420
    return svg[:m.end()], svg[m.end():], (x, y, w, h)


def _windows(tail, t, seed):
    """Vài ô cửa sổ nhà xa bật/tắt chậm."""
    p = tail.split(WIN)
    if len(p) < 12:
        return tail
    out = [p[0]]
    for i, s in enumerate(p[1:]):
        r = (i * 7919 + seed) % 97
        op = 0.85 if r > 16 else (0.85 if math.sin(t * (0.25 + r * 0.03) + r) > -0.2 else 0.12)
        out.append(f'fill="#ffd98a" opacity="{op}"/>' + s)
    return "".join(out)


def _between(s, a, b):
    """Cắt s thành (trước, đoạn từ a tới ngay trước b, sau). Không thấy thì trả None."""
    i = s.find(a)
    j = s.find(b, i + 1) if i >= 0 else -1
    return (s[:i], s[i:j], s[j:]) if j > 0 else None


def _g(tr, s):
    return f'<g transform="{tr}">{s}</g>'


def _walker(x, y, k, t, seed, col=None):
    """Người đi ngang phía xa: bóng đơn giản cùng nét với đám đông, chân bước theo quãng đường (không trượt)."""
    r = random.Random(seed)
    col = col or r.choice(("#5c7fa8", "#7a6aa8", "#8a8f98", "#6d7f96", "#b08a5a"))
    ph = x / (17 * k)
    d = 11 * math.sin(ph)
    up = -2.4 * abs(math.cos(ph))
    return (f'<g transform="translate({x:.1f},{y + up * k:.1f}) scale({k})">'
            f'<path d="M-4,-44 L{-4+d:.1f},0 M4,-44 L{4-d:.1f},0" stroke="#2b2f3a" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M-17,-42 L-17,-92 Q0,-108 17,-92 L17,-42 Z" fill="{col}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="0" cy="-120" r="18" fill="#f6d3b5" stroke="{INK}" stroke-width="3"/>'
            '<path d="M-18,-122 A18,18 0 0 1 18,-122 Q0,-130 -18,-122 Z" fill="#2b2523"/></g>')


def _walkers(t, y, k, seed, n=2, x0=-160, x1=1440):
    r = random.Random(seed)
    out = ""
    for i in range(n):
        v = r.uniform(42, 62) * k * 1.5
        s = r.uniform(0, x1 - x0)
        d = (s + v * t) % (x1 - x0)
        out += _walker(x0 + d if i % 2 == 0 else x1 - d, y, k, t, seed + i)
    return out


# ------------------------------------------------------------------ từng bối cảnh
def _crowd_live(t, x0, x1, y, seed, flags, scroll=0.0):
    """Đám đông cổ vũ: nhún lệch nhịp nhau, vẫy cờ. scroll > 0: trôi ngược khi xe chạy."""
    r = random.Random(seed); P = x1 - x0; out = []
    for row, (dy, k) in enumerate(((0, 0.9), (34, 1.05))):
        x = x0 + row * 24
        while x < x1 - 30:
            col = r.choice(("#5c7fa8", "#b5566a", "#6d9a6a", "#d2a65a", "#7a6aa8", "#8a8f98", "#c9744a", "#3f6f7a"))
            hair = r.choice(("#2b2523", "#3d2f28", "#54463e", "#1f1f24"))
            h, f, ph = r.randint(-10, 10), r.uniform(1.5, 2.4), r.uniform(0, 6.3)
            j = -7 * abs(math.sin(t * f * math.pi / 1.6 + ph)) if r.random() < 0.65 else -1.5 * math.sin(t * 2 + ph)
            xx = x0 + (x - x0 - scroll * t) % P if scroll else x
            Y = y + dy + j
            s = (f'<path d="M{xx-26*k:.0f},{y+dy+96} L{xx-26*k:.0f},{Y+32+h:.1f} Q{xx-24*k:.0f},{Y+20+h:.1f} {xx:.0f},{Y+20+h:.1f} Q{xx+24*k:.0f},{Y+20+h:.1f} {xx+26*k:.0f},{Y+32+h:.1f} L{xx+26*k:.0f},{y+dy+96} Z" fill="{col}" stroke="{INK}" stroke-width="3"/>'
                 f'<circle cx="{xx:.0f}" cy="{Y+h:.1f}" r="{21*k:.0f}" fill="#f6d3b5" stroke="{INK}" stroke-width="3"/>'
                 f'<path d="M{xx-21*k:.0f},{Y+h-2:.1f} A{21*k:.0f},{21*k:.0f} 0 0 1 {xx+21*k:.0f},{Y+h-2:.1f} Q{xx:.0f},{Y+h-14:.1f} {xx-21*k:.0f},{Y+h-2:.1f} Z" fill="{hair}"/>')
            if flags and r.random() < 0.4:
                c2 = r.choice(("#f1c40f", "#e67e22", "#2f9e6e", "#3f74cc"))
                a = 15 * math.sin(t * 7 + ph)
                s += _g(f"rotate({a:.1f} {xx+22:.0f} {Y+40:.0f})", f'<path d="M{xx+22:.0f},{Y+40:.0f} L{xx+34:.0f},{Y-46:.0f}" stroke="{INK}" stroke-width="4"/><path d="M{xx+34:.0f},{Y-46:.0f} l40,8 l-36,20 Z" fill="{c2}" stroke="{INK}" stroke-width="3"/>')
            out.append(s)
            x += int(r.randint(46, 60) * k)
    return "".join(out)


DASH = re.compile(r'(?:<path d="M-?\d+,60[06] L-?\d+,60[06]" stroke="#ffffff" stroke-width="10"/>)+')


def _dashes(t, v, y):
    o = (v * t) % 260
    return "".join(f'<path d="M{x-o:.0f},{y} L{x+150-o:.0f},{y}" stroke="#ffffff" stroke-width="10"/>' for x in range(-180, 1760, 260))


def ekiden(svg, t, time, name):
    v = 330 if name == "zk_ekiden" else 0           # có mô tô dẫn đoàn: đường và khán giả trôi về sau
    crowd = _raw(name, time, crowd=True)
    a, _, b = crowd.partition("@@CROWD@@")
    a = _apply_sky(a, t, name, False)
    return a + _crowd_live(t, -260, 1540, 330, 71, True, v * 0.45) + (DASH.sub(lambda m: _dashes(t, v, 600), b) if v else b)


def moto_road(svg, t, time, name):
    svg = _apply_sky(svg, t, name, time != "day")
    for a, b, v, x in (('<path d="M90,420', '<path d="M1040,420', 118, 90), ('<path d="M1040,420', '<path d="M430,430', 171, 1040)):
        c = _between(svg, a, b)
        if c:
            d = (x + v * t + 420) % 2100 - 420 - x     # xe chạy qua phía sau rào chắn, nhún nhẹ
            svg = c[0] + _g(f"translate({d:.1f},{1.2*math.sin(t*9+x):.1f})", c[1]) + c[2]
    return svg


def moto_yard(svg, t, time, name):
    return _apply_sky(svg, t, name, False)


def koban(svg, t, time, name):
    n = time != "day"
    if n:
        svg = _windows(svg, t, 5)
        c = _between(svg, '<path d="M640,70 L640,400"', '<rect x="520" y="16"')       # đèn pha xe lướt ngoài cửa sổ
        if c:
            x = 300 + (t * 210) % 1500
            beam = (f'<svg x="436" y="76" width="408" height="318" viewBox="436 76 408 318"><ellipse cx="{x:.0f}" cy="388" rx="120" ry="16" fill="#ffe9a8" opacity="0.45"/>'
                    f'<circle cx="{x-9:.0f}" cy="380" r="6" fill="#fff6d0"/><circle cx="{x+9:.0f}" cy="380" r="6" fill="#fff6d0"/></svg>')
            svg = c[0] + beam + c[1] + c[2]
    k = 0.5 + 0.5 * math.sin(t * 2.1)
    lamp = '<circle cx="800" cy="38" r="22" fill="#e53935"'
    return svg.replace(lamp, f'<circle cx="800" cy="38" r="{34+9*k:.0f}" fill="#ff5a4a" opacity="{0.12+0.16*k:.2f}"/>' + lamp, 1)


def drill(svg, t, time, name):
    svg = _apply_sky(svg, t, name, False)
    p = re.split(r'(?=<path d="M\d+,462 L\d+,424)', svg)
    out = p[0]
    for i, s in enumerate(p[1:]):                      # học viên giậm chân tại chỗ, so le nhau như thật
        out += _g(f"translate(0,{-5.5*abs(math.sin(t*math.pi*1.9 + (i % 2)*0.12 + i*0.02)):.1f})", s)
    return out


def lobby(svg, t, time, name):
    svg = _apply_sky(svg, t, name, False)
    c = _between(svg, '<rect x="440" y="400" width="400" height="120"', "</never>") or None
    i = svg.find('<rect x="440" y="400" width="400" height="120"')
    return svg if i < 0 else svg[:i] + _walkers(t, 528, 0.95, 31, 3) + svg[i:]


def office(svg, t, time, name):
    svg = _apply_sky(svg, t, name, time == "night")
    i = svg.find('<rect x="-100" y="460')               # sau dãy bàn xa, trước dãy bàn gần
    if i > 0 and time != "night":
        svg = svg[:i] + _walkers(t, 470, 0.82, 44, 2) + svg[i:]
    return svg


def izakaya(svg, t, time, name):
    for k, cx in enumerate((230, 1080)):
        a = f'<path d="M{cx},86 L{cx},120"'
        i = svg.find(a)
        if i < 0:
            continue
        j = svg.find('<path d="M1080,86', i + 1) if cx == 230 else svg.find('</g>', i)
        m = re.search(r'<rect x="%d" y="\d+" width="80" height="18" rx="4" fill="#2b1a10"/>' % (cx - 40), svg[i:])
        ms = list(re.finditer(r'<rect x="%d" y="\d+" width="80" height="18" rx="4" fill="#2b1a10"/>' % (cx - 40), svg))
        if ms:
            e = ms[-1].end()
            nx = re.compile(r'(?:<text[^>]*>[^<]*</text>)*').match(svg, e)
            e = nx.end()
            svg = svg[:i] + _g(f"rotate({2.4*math.sin(t*1.25 + k*1.4):.2f} {cx} 86)", svg[i:e]) + svg[e:]
    return svg


def _phase(t):
    """Quãng đường tàu đã đi (giây ở tốc độ tối đa) và tỉ lệ tốc độ. Cảnh 「最後のブレーキ」 giảm tốc êm từ câu bóp phanh."""
    tb = next((l["start"] + l.get("dur", 0) * 0.5 for l in NOW["lines"] if "ブレーキに手をかけた" in l.get("text", "").replace("\n", "")), None)
    if tb is None or t < tb:
        return t, 1.0
    D = 7.0
    u = min(1.0, (t - tb) / D)
    return tb + D * (u - u * u / 2), 1 - u


def _track_live(t, ground):
    d, _ = _phase(t)
    s = f'<rect x="100" y="270" width="1080" height="200" fill="{ground}"/><path d="M600,270 L680,270 L980,470 L300,470 Z" fill="#8f8a80"/>'
    f = (d * 5.3) % 1
    for k in range(0, 11):
        u = k + f
        y = 274 + u * u * 1.75
        s += f'<path d="M{640-(20+u*u*3.2):.0f},{y:.1f} L{640+(20+u*u*3.2):.0f},{y:.1f}" stroke="#6b6458" stroke-width="{1.5+u*0.9:.1f}"/>'
    s += '<path d="M626,270 L470,470 M654,270 L810,470" stroke="#dfe3e8" stroke-width="8"/>'
    r = random.Random(3)
    for i in range(9):                                 # bụi cỏ hai bên lao tới
        u = ((i / 9 + d * 0.85) % 1)
        w = u ** 3
        sd = -1 if i % 2 else 1
        x = 640 + sd * (120 + r.uniform(0, 60) + w * 760)
        s += f'<ellipse cx="{x:.0f}" cy="{282 + w*230:.0f}" rx="{4+w*70:.0f}" ry="{2+w*22:.0f}" fill="#000" opacity="0.10"/>'
    for k in range(6):                                 # cột điện
        u = (k + (d * 2.1) % 1)
        for sd in (-1, 1):
            x = 640 + sd * (70 + u * u * 11)
            s += f'<path d="M{x:.0f},{276+u*u*4.4:.0f} L{x:.0f},{200-u*u*10:.0f}" stroke="#7d8692" stroke-width="{2+u*1.7:.1f}"/>'
    return s


TRACK = re.compile(r'<rect x="100" y="270" width="1080" height="200" fill="([^"]+)"/>.*?(?=</svg>|<circle)', re.S)


def cab(svg, t, time, name):
    head, tail, _ = _sky(svg, name, False)
    sky = _night_sky(t, 100, 0, 1080, 300, 3) if time != "day" else _clouds(t * 1.4, 100, 40, 1080, 230, 9)
    svg = head + sky + tail
    if name == "zk_cab_snow":
        i = svg.find("</svg>", svg.find('viewBox="150 50 980 390"'))
        flakes = re.search(r'(?:<circle cx="\d+" cy="\d+" r="\d" fill="#fff" opacity="0.9"/>){20,}', svg)
        if flakes:
            svg = svg[:flakes.start()] + "@@SNOW@@" + svg[flakes.end():]
        svg = TRACK.sub(lambda m: _track_live(t * 0.55, m.group(1)), svg, 1)
        r = random.Random(12); s = ""
        for _ in range(130):                            # tuyết lao về phía kính
            a, u = r.uniform(0, 6.283), (r.random() + t * r.uniform(0.5, 0.8)) % 1
            x, y = 640 + math.cos(a) * 640 * u ** 1.7, 215 + math.sin(a) * 330 * u ** 1.7
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{1+7*u*u:.1f}" fill="#fff" opacity="{min(0.95, u*2):.2f}"/>'
        snow = f'<svg x="165" y="60" width="950" height="378" viewBox="165 60 950 378">{s}</svg>'
        return svg.replace("@@SNOW@@", snow)
    return TRACK.sub(lambda m: _track_live(t, m.group(1)), svg, 1)


def cab_fg(svg, t, time, name):
    svg = svg.replace('<path d="M0,0 L0,-28"', f'<path d="M0,0 L0,-36" stroke="#e53935" stroke-width="2.5" transform="rotate({int(t)*6 + 90})"/><path d="M0,0 L0,-28"', 1)
    if "285 km/h" in svg:
        _, v = _phase(t)
        n = round(285 * v) if v < 1 else (285 if math.sin(t * 1.7) > -0.6 else 284)
        svg = svg.replace("285 km/h", f"{n} km/h", 1)
    return svg


def platform(svg, t, time, name):
    svg = _apply_sky(svg, t, name, time != "day")
    c = _between(svg, '<g transform="translate(1210,470) scale(1.35)">', '<rect x="-200" y="470"')
    if not c:
        return svg
    go = next((l["start"] + 0.5 for l in NOW["lines"] if "出ていった" in l.get("text", "").replace("\n", "")), None)
    d = -1500 * (1 - _ez((t + 0.9) / 3.0)) if go is None else 0.0          # tàu vào ga, hãm êm
    if go is not None and t > go:
        d = 260 * (t - go) ** 1.9                                           # tàu rời ga
    return c[0] + _g(f"translate({min(d, 2600):.1f},0)", c[1]) + c[2]


def aisle(svg, t, time, name):
    i = svg.find('<path d="M600,410')
    k = (t * 0.55) % 1.6                                # vệt sáng ngoài cửa sổ quét qua lối đi
    y = 410 + 310 * k
    band = f'<path d="M{600-0.65*(y-410):.0f},{y:.0f} L{680+0.65*(y-410):.0f},{y:.0f} L{680+0.65*(y-350):.0f},{y+60:.0f} L{600-0.65*(y-350):.0f},{y+60:.0f} Z" fill="#fff" opacity="0.16"/>' if k < 1 else ""
    e = svg.find("/>", i) + 2
    sway = 1.3 * math.sin(t * 2.3) + 0.7 * math.sin(t * 5.1)
    return svg[:i] + svg[i:e] + band + svg[e:] if i < 0 else _g(f"translate({sway:.2f},0)", svg[:e] + band + svg[e:])


def crew(svg, t, time, name):
    if name == "zk_crew_bed":                           # túi khí phồng lên - xẹp xuống
        h = 372 - 54 * (0.62 + 0.38 * math.sin(t * 1.5 - 1.2))
        svg = svg.replace("640,318", f"640,{h:.0f}", 1)
        svg = re.sub(r'(<path d="M(?:545|735),300[^>]*)/>', lambda m: m.group(1) + f' transform="translate(0,{-6*math.sin(t*4):.1f})" opacity="{0.55+0.45*math.sin(t*4):.2f}"/>', svg)
    return svg


def rail_office(svg, t, time, name):
    a = '<path d="M800,150 L770,110" stroke="#e53935" stroke-width="3"/>'
    return svg.replace(a, f'<path d="M800,150 L800,92" stroke="#e53935" stroke-width="3" transform="rotate({(int(t)+42)*6} 800 150)"/>', 1)


def exam(svg, t, time, name):
    svg = _apply_sky(svg, t, name, False)
    a = '<path d="M1120,140 L1120,110'
    return svg.replace(a, f'<path d="M1120,140 L1120,106" stroke="#e53935" stroke-width="2.5" transform="rotate({int(t)*6} 1120 140)"/>' + a, 1)


def home_night(svg, t, time, name):
    svg = _apply_sky(svg, t, name, time != "day", stars=False)
    if time != "day":
        svg = _windows(svg, t, 11)
    for x, d in ((250, 1), (1030, -1)):                 # rèm lay nhẹ
        c = _between(svg, f'<path d="M{x},40 L', '<path d="M1030,40' if x == 250 else '<rect x="230" y="30"')
        if c:
            svg = c[0] + _g(f"translate({x},40) skewX({1.3*math.sin(t*0.9 + x):.2f}) translate({-x},-40)", c[1]) + c[2]
    a = '<path d="M1258,400 q5,-8 0,-14"'               # hơi nóng cốc cà phê
    return svg.replace(a, f'<path d="M1264,{396-(t*9)%16:.0f} q5,-8 0,-14" stroke="#ddd" stroke-width="3" fill="none" opacity="{1-((t*9)%16)/16:.2f}"/>' + a, 1)


def ride_fg(svg, t, time, name):
    i = svg.find("</g>") + 4                            # cọc tiêu lùi về sau khi xe bò qua cầu hẹp
    o = (t * 120) % 1070
    return svg[:i] + "".join(Z._cone(x, 700, 1.4) for x in (120 - o, 1190 - o, 2260 - o))


def _apply_sky(svg, t, name, night, stars=True):
    s = _sky(svg, name, night)
    if not s:
        return svg
    head, tail, box = s
    seed = sum(map(ord, name))
    if night:
        return head + (_night_sky(t, *box, seed) if stars else "") + _windows(tail, t, seed)
    return head + _clouds(t, *box, seed) + tail


def generic(svg, t, time, name):
    return _apply_sky(svg, t, name, time != "day", stars=False)


LIVE = {"zk_ekiden": ekiden, "zk_ekiden_walk": ekiden, "zk_moto_road": moto_road, "zk_moto_yard": moto_yard,
        "zk_moto_ride": moto_yard, "zk_moto_fall": moto_yard, "zk_koban": koban, "zk_drill_yard": drill, "zk_hq_lobby": lobby,
        "office": office, "izakaya": izakaya, "zk_cab": cab, "zk_cab_snow": cab, "zk_cab_fg": cab_fg, "zk_cab_snow_fg": cab_fg,
        "zk_rail_platform": platform, "zk_rail_aisle": aisle, "zk_crew_bed": crew, "zk_rail_office": rail_office,
        "zk_exam_hall": exam, "zk_home_night": home_night, "zk_moto_ride_fg": ride_fg}
SKIP = {"zk_capsule", "zk_earth_window", "zk_stairs_space"}      # trời ở đây là vũ trụ / không có mây
_RAW = {}


def _raw(name, time, crowd=False):
    key = (name, time, crowd)
    if key not in _RAW:
        f = ORIG["zk_ekiden" if crowd else name]
        if crowd:
            old = Z._crowd
            Z._crowd = lambda *a, **k: "@@CROWD@@"
            try:
                _RAW[key] = f.__wrapped__(time)
            finally:
                Z._crowd = old
        else:
            _RAW[key] = f(time)
    return _RAW[key]


ORIG = {}


def _wrap(name, f):
    ORIG[name] = f
    fn = LIVE.get(name) or (generic if not name.endswith("_fg") and name not in SKIP else None)
    if fn is None:
        return f

    def g(time="day"):
        svg = _raw(name, time)
        try:
            return fn(svg, T[0], time, name)
        except Exception as e:                          # nền động lỗi thì dùng nền tĩnh, không làm hỏng cả tập
            if name not in _SPLIT:
                _SPLIT[name] = 1
                print(f"[living] {name}: {e!r} -> dùng nền tĩnh", flush=True)
            return svg
    return g


def install(R):
    if not ON or getattr(B, "_living", False):
        return
    B._living = True
    names = set(Z.NAMES) | {n for n in dir(B) if hasattr(getattr(B, n), "__wrapped__")}
    for n in names:
        setattr(B, n, _wrap(n, getattr(B, n)))
    fs = R.frame_svg

    def frame_svg(script, lines, t):
        T[0], NOW["script"], NOW["lines"] = max(0.0, t), script, lines
        return fs(script, lines, t)
    R.frame_svg = frame_svg
