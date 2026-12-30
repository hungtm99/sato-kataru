"""Lớp diễn xuất (31/12/2026): làm nhân vật "sống" mà KHÔNG đổi nét vẽ, trang phục hay cú pháp .sk.

Nguyên tắc rút từ các skill hoạt hình mã nguồn mở (ClaudeAnimationBase, iart-ai/motion-design-skills, line-art-animation):
  1. Mặt không "nhảy" sang cảm xúc mới: mặt cũ -> chớp mắt -> mặt mới, đầu nhún nhẹ rồi nảy.
  2. Tay đi theo đường cong, có lấy đà, quá đà rồi mới dừng. Hai tay lệch nhịp nhau.
  3. Lời kể có cảm xúc thì thân người diễn theo cảm xúc đó.
  4. Câu trong 「」 của ai thì miệng người đó mấp máy.
  5. Không ai đứng im tuyệt đối: đổi trọng tâm, liếc mắt; đầu trễ hơn thân.
Mọi thứ là hàm thuần của thời gian t (vẽ song song, không nhớ khung trước).
Tắt: đặt biến môi trường SAKURA_ACTING=0.
"""
import math, os, random, re
import chars as C
import chars_zukan as Z

ON = os.environ.get("SAKURA_ACTING", "1") != "0"
S = {}                 # trạng thái của khung đang vẽ, theo tên nhân vật
CUR = [None]
CALM = {"podium"} | Z.SEATED


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def back(x, s=1.25):   # đi quá đích một chút rồi về
    x = max(0.0, min(1.0, x)) - 1
    return 1 + (s + 1) * x ** 3 + s * x * x


# cảm xúc -> đích của (tay trái, tay phải) so với vai; None = tay đó để yên
def _emo_hands(face, bw, alt):
    w = bw / 2
    return {
        "worry":    ((-24, 84), (24, 96)),                      # chụm tay trước ngực
        "sad":      (None, (18, 92)),                           # đặt tay lên ngực
        "shock":    ((-w - 34, 60), (w + 40, 44)),              # bật hai tay
        "happy":    (None, (w + 22, 34)) if alt else ((-w - 20, 86), (w + 28, 52)),
        "smirk":    (None, (w - 6, 112)),                       # chống hông
        "angry":    ((-w - 8, 96), (w + 16, 54)),
        "deadpan":  (None, (w + 30, 104)) if alt else None,     # xoè một tay khi giải thích
        "normal":   (None, (w + 34, 92)) if alt else None,
    }.get(face)


TILT = {"worry": 4.5, "sad": 6, "happy": -3.5, "smirk": -5.5, "shock": -2, "angry": 2.5, "deadpan": 0, "normal": 0}
DROP = {"sad": 7, "worry": 3, "shock": -5}
LEAN = {"worry": -1.0, "shock": -2.6, "angry": 2.2, "happy": 0.8, "smirk": -1.2, "sad": 0.6}


def _glance(name, t):
    """Thỉnh thoảng liếc sang bên rồi quay lại; thời điểm cố định theo tên."""
    r = random.Random("g" + name)
    s = r.uniform(1.2, 3.5)
    while s < t:
        d, a = r.uniform(0.9, 1.6), r.choice((-1, 1)) * r.uniform(0.16, 0.30)
        if t < s + d:
            return a * ease((t - s) / 0.22) * (1 - ease((t - s - d + 0.25) / 0.25))
        s += d + r.uniform(2.2, 4.8)
    return 0.0


def _quote_open(R, ln, local):
    """Độ mở miệng trong đoạn 「…」 (ước theo tỉ lệ số chữ); 0 nếu ngoài đoạn trích."""
    v, tx = ln.get("voice"), ln.get("text", "")
    spans = re.findall(r"「[^」]*」", tx)
    if v is None or len(spans) != 1:
        return 0.0
    keep = lambda s: len(re.sub(r"[\s「」、。…？！]", "", s))
    n, a = max(1, keep(tx)), keep(tx[:tx.index("「")])
    b = a + keep(spans[0])
    off = ln.get("voff", 0.12)
    p = (local - off) / (len(v) / R.SR)
    if not a / n - 0.02 <= p <= b / n + 0.02:
        return 0.0
    return R.mouth_state(v, local - (off - 0.12), False)


def _quoter(ln, cast):
    q = ln.get("quote_by")
    if q in cast:
        return q
    if "sato" in cast and ln.get("text", "").startswith("「") and ln.get("effect") == "narration_light" and not q \
            and (ln.get("gesture") or {}).get("sato") not in ("tel", "phone"):   # nghe điện thoại: lời của đầu dây bên kia
        return "sato"
    return None


def prepare(R, script, lines, t):
    S.clear()
    li = max(i for i, l in enumerate(lines) if l["start"] <= t) if t >= 0 else 0
    ln = lines[li]
    if ln.get("title_card"):
        return
    local = t - ln["start"]
    q = _quoter(ln, script["cast"])
    for k, name in enumerate(script["cast"]):
        hist = [(l["start"], l["faces"][name]) for l in lines[:li + 1] if name in l.get("faces", {})]
        face = hist[-1][1] if hist else "normal"
        since = t - hist[-1][0] if hist else 99.0
        old = hist[-2][1] if len(hist) > 1 else "normal"
        fresh = name in ln.get("faces", {})             # câu này đang nói về người này
        S[name] = dict(face=face, old=old, since=since if old != face else 99.0, fresh=fresh, local=local, dur=ln["dur"],
                       t=t, k=k, li=li, g=(ln.get("gesture") or {}).get(name), quoting=(q == name),
                       mouth=_quote_open(R, ln, local) if q == name else 0.0,
                       narr=ln.get("effect") == "narration_light", emph=len(ln.get("text", "")) > 0)


# ------------------------------------------------------------------ tay
def _arm_wrap(raw):
    def arm(c, side, pose, sh, bw):
        svg, (hx, hy) = raw(c, side, pose, sh, bw)
        s = CUR[0]
        if not s or s.get("calm") or pose == "walk":
            return svg, (hx, hy)
        lag = 0.05 if side == -1 else 0.0               # hai tay lệch nhịp
        L, D = s["local"] - lag, s["dur"]
        x, y = hx, hy
        if s["g"]:                                       # cử chỉ ghi trong kịch bản: nối mềm lúc vào, lúc ra
            gp = s["gp"]
            if gp and gp != "bow":
                a = raw(c, side, s["rest"], sh, bw)[1]
                b = raw(c, side, gp, sh, bw)[1]
                m = back(L / 0.34) if L < D - 0.25 else 1 - ease((L - D + 0.25) / 0.25)
                x, y = a[0] + (b[0] - a[0]) * m, a[1] + (b[1] - a[1]) * m - 16 * math.sin(math.pi * max(0, min(1, L / 0.34)))
        elif s["act_emo"] and pose == "idle":
            tg = _emo_hands(s["face"], bw, s["li"] % 2)
            tg = tg and tg[0 if side == -1 else 1]
            if tg:
                start = 0.16
                pre = 7 * math.sin(math.pi * max(0, min(1, L / start)))           # lấy đà: hạ tay nhẹ
                up = back((L - start) / 0.38) if L > start else 0.0
                out = 1 - ease((L - s["hold"]) / 0.45)
                m = up * out
                beat = 5 * math.sin((L - start) * 2 * math.pi / 0.9 + side) * min(1, m) if s["quoting"] or s["face"] in ("happy", "angry", "deadpan", "normal") else 0
                shiver = 1.6 * math.sin(s["t"] * 34) * m if s["face"] == "worry" else 0
                arc = 18 * math.sin(math.pi * max(0, min(1, m)))
                x = hx + (tg[0] - hx) * m + side * arc + shiver
                y = hy + (sh + tg[1] - hy) * m + pre + beat
        y += 1.6 * math.sin(2 * math.pi * s["t"] / 3.2 + s["k"] * 1.7 - 0.6 + side * 0.4)   # tay trễ hơn nhịp thở
        dx, dy = x - hx, y - hy
        if abs(dx) + abs(dy) < 0.05:
            return svg, (hx, hy)
        sx, sy = side * (bw / 2 - 8), sh + 20
        zk = pose in Z.ZK_ARMS
        lift = max(0.0, min(1.0, (hy - y) / 90)) if hy > sh + 120 else 0
        ex, ey = (sx + x) / 2 + side * ((30 if zk else 26) + 10 * lift), (sy + y) / 2 + (22 if zk else 10) + 22 * lift
        p = f'M{sx:.1f},{sy:.1f} Q{ex:.1f},{ey:.1f} {x:.1f},{y:.1f}'
        i = svg.index("/>", svg.index("/>") + 2) + 2     # phần sau hai nét tay là bàn tay
        new = (f'<path d="{p}" stroke="{C.INK}" stroke-width="40" fill="none" stroke-linecap="round"/>'
               f'<path d="{p}" stroke="{c["suit"]}" stroke-width="30" fill="none" stroke-linecap="round"/>'
               f'<g transform="translate({dx:.1f},{dy:.1f})">{svg[i:]}</g>')
        return new, (x, y)
    return arm


# ------------------------------------------------------------------ đầu
def _head_xf(c, s):
    a0, a1 = TILT.get(s["old"], 0), TILT.get(s["face"], 0)
    k = back((s["since"] - 0.08) / 0.4)
    sgn = 1 if s["k"] % 2 == 0 else -1
    ang = (a0 + (a1 - a0) * k) * sgn + 1.1 * math.sin(2 * math.pi * s["t"] / 5.3 + s["k"] * 2)
    d0, d1 = DROP.get(s["old"], 0), DROP.get(s["face"], 0)
    dy = d0 + (d1 - d0) * k
    if s["since"] < 0.5:                                 # đổi cảm xúc: nhún xuống rồi nảy lên
        dy += 9 * math.sin(math.pi * min(1, s["since"] / 0.16)) if s["since"] < 0.16 else -7 * math.sin(math.pi * (s["since"] - 0.16) / 0.34)
    if s["quoting"]:
        dy += 5 * s["mouth"]
        ang += 1.6 * math.sin(s["local"] * 2 * math.pi / 1.1)
    elif s["narr"] and s["fresh"] and s["emph"]:         # gật nhẹ theo nhịp kể
        dy += 3.0 * max(0, math.sin((s["local"] - 0.3) * 2 * math.pi / 1.5)) ** 3
    if s["calm"]:
        ang *= 0.6
    neck = -int(330 * c["height"]) + 6
    return f'translate(0,{dy:.2f}) rotate({ang:.2f} 0 {neck})'


def _head_wrap(raw):
    def head(c, face, t, mo, blink):
        s = CUR[0]
        if not s:
            return raw(c, face, t, mo, blink)
        if s["since"] < 0.07:
            face = C.FACE_ALIAS.get(s["old"], s["old"])
        elif s["since"] < 0.17:
            blink = True
        if s["glance"]:
            t = max(-1.0, min(1.0, t + s["glance"]))
        svg, hy = raw(c, face, t, max(mo, s["mouth"]), blink)
        return f'<g transform="{_head_xf(c, s)}">{svg}</g>', hy
    return head


def _hat_wrap(raw):
    def hat(c, hy):
        s = CUR[0]
        if not s:
            return raw(c, hy)
        sh = f' translate({s["glance"] * 14:.1f},0)' if s["glance"] else ""
        return f'<g transform="{_head_xf(c, s)}{sh}">{raw(c, hy)}</g>'
    return hat


# ------------------------------------------------------------------ cả người
def _draw_wrap(raw, R):
    def draw(name, face="normal", turn=0.0, pose="idle", mouth_open=0.0, blink=False, fx=(), walk_phase=0.0, bob=0.0):
        key = name
        s = S.get(key)
        if not s or pose == "walk":
            return raw(name, face=face, turn=turn, pose=pose, mouth_open=mouth_open, blink=blink, fx=fx, walk_phase=walk_phase, bob=bob)
        zk = isinstance(pose, str) and pose.startswith("zk_")
        act = (pose.partition("|")[2] if pose.startswith("zk_g:") else pose)[3:].partition("|")[0] if zk else ""
        s["calm"] = act in CALM
        s["rest"] = Z.ARM_OF.get(act, "idle") if zk else "idle"
        s["gp"] = R.GESTURE_POSE.get(s["g"], "talk") if s["g"] else None
        s["act_emo"] = s["narr"] and s["fresh"] and s["dur"] > 1.2
        s["hold"] = max(0.7, min(s["dur"] - 0.5, 2.6))
        s["glance"] = 0.0 if (s["quoting"] or s["g"] or mouth_open > 0.15) else _glance(name, s["t"] + s["k"] * 1.3)
        CUR[0] = s
        try:
            svg = raw(name, face=face, turn=turn, pose=pose, mouth_open=mouth_open, blink=blink, fx=fx, walk_phase=walk_phase, bob=bob)
        finally:
            CUR[0] = None
        if s["gp"] == "bow" and not s["calm"]:           # cúi chào có xuống, có lên
            L, D = s["local"], s["dur"]
            b = ease((L - 0.1) / 0.4) * (1 - ease((L - min(D - 0.75, 1.55)) / 0.5))
            svg = re.sub(r"translate\(0,78\) rotate\(13 0", f"translate(0,{78*b:.1f}) rotate({13*b:.2f} 0", svg)
        if s["calm"]:
            return svg
        k = back((s["since"] - 0.05) / 0.45)
        lean = LEAN.get(s["old"], 0) + (LEAN.get(s["face"], 0) - LEAN.get(s["old"], 0)) * k
        lean += 0.75 * math.sin(2 * math.pi * s["t"] / 6.1 + s["k"] * 2.4)           # đổi trọng tâm
        br = 0.006 * math.sin(2 * math.pi * s["t"] / 3.2 + s["k"] * 1.7)
        if s["since"] < 0.5:                              # co - giãn khi đổi cảm xúc
            br += -0.02 * math.sin(math.pi * s["since"] / 0.16) if s["since"] < 0.16 else 0.016 * math.sin(math.pi * (s["since"] - 0.16) / 0.34)
        return f'<g transform="rotate({lean:.2f}) scale({1-br*0.7:.4f},{1+br:.4f})">{svg}</g>'
    return draw


def install(R):
    if not ON or getattr(C, "_acting", False):
        return
    C._acting = True
    base_arm = C._arm
    C._arm = _arm_wrap(base_arm)
    zk = Z._zk_arm
    Z._zk_arm = lambda _orig: _arm_wrap(zk(base_arm))
    C._head = _head_wrap(C._head)
    for h in ("_police_cap", "_white_helmet", "_helmet"):
        setattr(Z, h, _hat_wrap(getattr(Z, h)))
    C.draw = _draw_wrap(C.draw, R)
    fs = R.frame_svg

    def frame_svg(script, lines, t):
        prepare(R, script, lines, t)
        return fs(script, lines, t)
    R.frame_svg = frame_svg
