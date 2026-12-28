"""会社の佐藤くん — 5 nhân vật, vẽ bằng SVG.

Phong cách: nét đen đơn giản, đầu to (khoảng 1/3 chiều cao), mỗi người MỘT màu nhấn riêng,
hình bóng (silhouette) khác hẳn nhau để người xem nhận ra chỉ trong một giây.
Gốc toạ độ ở giữa hai bàn chân (0,0), trục y hướng xuống.

draw(name, face, turn, pose, mouth_open, blink, fx, t)
  turn : -1..1   0 = nhìn thẳng, ±1 = quay hẳn sang trái/phải (góc 3/4 rõ ràng)
  pose : idle | talk | point | arms_crossed | hips | fist | hold | phone | cup | bow | facepalm | shrug | walk
"""
import math

INK = "#1d1d1f"
SKIN = "#f7dfc8"
SW = 5   # độ dày nét chính

CAST = {
    "sato": dict(
        idle_pose="hold",
        name_jp="佐藤 健太", role="主人公・断れない社畜", accent="#e0a526", suit="#8d929b", trouser="#5d626b",
        hair="#232326", height=1.0, head=(78, 80), body_w=118, belly=0,
        traits=["glasses_round", "eye_bags", "loose_tie", "notebook"], hair_style="sato", voice_hint="trẻ, nhỏ nhẹ, hay xin lỗi"),
    "gonda": dict(
        idle_pose="hips",
        name_jp="権田 剛", role="部長・昭和のパワハラ上司", accent="#d83b32", suit="#6b4a3a", trouser="#4c3428",
        hair="#5a5a5a", height=1.04, head=(88, 84), body_w=150, belly=58,
        traits=["mustache", "thick_brows", "gold_watch", "stripe_tie"], hair_style="gonda", voice_hint="trầm, to, gắt"),
    "kurokawa": dict(
        idle_pose="idle",
        name_jp="黒川 蓮司", role="同期・手柄泥棒のエリート", accent="#8e5bd6", suit="#27355e", trouser="#1f2a4b",
        hair="#3b2a22", height=1.03, head=(74, 82), body_w=116, belly=0,
        traits=["sharp_eyes", "pocket_square", "slim_tie", "shine"], hair_style="kurokawa", voice_hint="sáng, trơn tru, lạnh khi lộ mặt"),
    "shiraishi": dict(
        idle_pose="phone",
        name_jp="白石 ひより", role="Z世代の新人・定時退社", accent="#2fbfae", suit="#eadcc2", trouser="#3d3f47",
        hair="#1f1f22", height=0.92, head=(76, 80), body_w=110, belly=0, female=True,
        traits=["half_lid", "earbuds", "cardigan", "inner_color"], hair_style="shiraishi", voice_hint="đều đều, khô, thẳng thắn"),
    "kito": dict(
        idle_pose="cup",
        name_jp="鬼頭 雅子", role="総務のお局様・社内の情報屋", accent="#a3243a", suit="#c9b7d6", trouser="#4a3f52",
        hair="#6b4532", height=0.95, head=(80, 80), body_w=128, belly=10, female=True,
        traits=["cat_glasses", "lipstick", "shoulder_cardigan", "pearls"], hair_style="kito", voice_hint="trung niên, sắc, mỉa mai"),
}

ALIASES = {"佐藤": "sato", "健太": "sato", "権田": "gonda", "部長": "gonda", "黒川": "kurokawa",
           "白石": "shiraishi", "ひより": "shiraishi", "鬼頭": "kito", "N": "N"}


def _f(v):
    return f"{v:.1f}"


# ------------------------------------------------------------------ đầu & mặt
def _hair_back(c, rx, ry, hy, t):
    s, h = c["hair_style"], c["hair"]
    if s == "shiraishi":   # tóc bob, lớp trong màu nhấn (inner color)
        return (f'<path d="M{-rx-14},{hy-6} C{-rx-20},{hy-ry-40} {rx+20},{hy-ry-40} {rx+14},{hy-6} '
                f'L{rx+12},{hy+58} Q{rx-6},{hy+70} {rx-18},{hy+56} L{-rx+18},{hy+56} Q{-rx+6},{hy+70} {-rx-12},{hy+58} Z" '
                f'fill="{h}" stroke="{INK}" stroke-width="{SW}"/>'
                f'<path d="M{-rx-10},{hy+14} Q{-rx-4},{hy+66} {-rx+20},{hy+57} L{-rx+18},{hy+4} Z" fill="{c["accent"]}"/>'
                f'<path d="M{rx+10},{hy+14} Q{rx+4},{hy+66} {rx-20},{hy+57} L{rx-18},{hy+4} Z" fill="{c["accent"]}"/>')
    if s == "kito":   # tóc uốn xoăn tròn, dày
        bumps = "".join(f'<circle cx="{_f(math.cos(a)*(rx+10))}" cy="{_f(hy-8+math.sin(a)*(ry+4))}" r="26" '
                        f'fill="{h}" stroke="{INK}" stroke-width="{SW}"/>'
                        for a in [math.pi*(0.95+i*0.11) for i in range(11)])
        return bumps
    return ""


def _hair_front(c, rx, ry, hy, t):
    s, h = c["hair_style"], c["hair"]
    top = hy - ry
    o = t * 10
    st = f'fill="{h}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"'
    if s == "sato":   # tóc ngắn rẽ ngôi, mái hơi rối vì mệt
        return (f'<path d="M{-rx-4+o},{hy-6} C{-rx-6+o},{top-26} {rx+8+o},{top-30} {rx+6+o},{hy-10} '
                f'L{rx-6+o},{hy-30} L{rx-24+o},{hy-22} L{rx-34+o},{hy-40} L{-10+o},{hy-30} L{-26+o},{hy-46} '
                f'L{-rx+16+o},{hy-30} L{-rx+6+o},{hy-12} Z" {st}/>')
    if s == "gonda":  # hói đỉnh, tóc bạc hai bên
        return (f'<path d="M{-rx-6+o},{hy+8} Q{-rx-10+o},{hy-34} {-rx+18+o},{hy-46} L{-rx+24+o},{hy-6} Z" {st}/>'
                f'<path d="M{rx+6+o},{hy+8} Q{rx+10+o},{hy-34} {rx-18+o},{hy-46} L{rx-24+o},{hy-6} Z" {st}/>'
                f'<path d="M{-30+o},{top+16} Q{0+o},{top+6} {30+o},{top+16}" stroke="{INK}" stroke-width="3" fill="none"/>')
    if s == "kurokawa":  # vuốt ngược bóng mượt, có vệt sáng
        return (f'<path d="M{-rx-4+o},{hy-10} C{-rx-8+o},{top-40} {rx-4+o},{top-56} {rx+14+o},{top-6} '
                f'C{rx+4+o},{hy-48} {rx-20+o},{hy-60} {-rx+10+o},{hy-36} Z" {st}/>'
                f'<path d="M{-20+o},{top-14} Q{20+o},{top-28} {48+o},{top-4}" stroke="#fff" stroke-width="5" '
                f'stroke-linecap="round" fill="none" opacity="0.8"/>')
    if s == "shiraishi":  # mái bằng
        return (f'<path d="M{-rx-12+o},{hy-4} C{-rx-16+o},{top-34} {rx+16+o},{top-34} {rx+12+o},{hy-4} '
                f'L{rx-4+o},{hy-26} L{-rx+4+o},{hy-26} Z" {st}/>')
    if s == "kito":
        return (f'<path d="M{-rx-6+o},{hy-12} C{-rx-4+o},{top-30} {rx+4+o},{top-30} {rx+6+o},{hy-12} '
                f'Q{rx-20+o},{hy-44} {0+o},{hy-36} Q{-rx+20+o},{hy-44} {-rx-6+o},{hy-12} Z" {st}/>'
                + "".join(f'<circle cx="{x+o}" cy="{top+4}" r="15" {st}/>' for x in (-40, -12, 16, 42)))
    return ""


def _eyes(c, face, hy, blink, ex):
    tr = c["traits"]
    y = hy + 4
    if blink or face in ("happy_closed",):
        return "".join(f'<path d="M{x-10},{y} Q{x},{y+7} {x+10},{y}" stroke="{INK}" stroke-width="4" fill="none" '
                       f'stroke-linecap="round"/>' for x in (-ex, ex))
    if face == "shock":
        return "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" stroke="{INK}" stroke-width="3"/>'
                       f'<circle cx="{x}" cy="{y}" r="3.5" fill="{INK}"/>' for x in (-ex, ex))
    if "half_lid" in tr and face not in ("angry",):   # mắt lim dim, mặt "không cảm xúc"
        return "".join(f'<ellipse cx="{x}" cy="{y+2}" rx="6" ry="6" fill="{INK}"/>'
                       f'<path d="M{x-11},{y-3} L{x+11},{y-3}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
                       for x in (-ex, ex))
    if "sharp_eyes" in tr:   # mắt hẹp, xếch, đồng tử nhỏ: "cười mà mắt không cười"
        return "".join(f'<path d="M{x-15},{y+4} Q{x},{y-10} {x+15},{y-2} Q{x+2},{y+7} {x-15},{y+4} Z" fill="#fff" '
                       f'stroke="{INK}" stroke-width="3.5"/><circle cx="{x+2}" cy="{y}" r="4.5" fill="{INK}"/>'
                       for x in (-ex, ex))
    return "".join(f'<ellipse cx="{x}" cy="{y}" rx="6.5" ry="8.5" fill="{INK}"/>' for x in (-ex, ex))


def _brows(c, face, hy, ex):
    thick = 7 if "thick_brows" in c["traits"] else 4
    y = hy - 18
    if face == "angry":
        d = [(-ex-12, y-6, -ex+12, y+4), (ex-12, y+4, ex+12, y-6)]
    elif face in ("sad", "worry"):
        d = [(-ex-12, y+2, -ex+12, y-6), (ex-12, y-6, ex+12, y+2)]
    elif face == "smirk":
        d = [(-ex-12, y-2, -ex+12, y-2), (ex-12, y-8, ex+12, y-4)]
    elif face == "shock":
        d = [(-ex-12, y-10, -ex+12, y-12), (ex-12, y-12, ex+12, y-10)]
    else:
        d = [(-ex-12, y-2, -ex+12, y-3), (ex-12, y-3, ex+12, y-2)]
    return "".join(f'<path d="M{a},{b} L{e},{f}" stroke="{INK}" stroke-width="{thick}" stroke-linecap="round"/>'
                   for a, b, e, f in d)


def _mouth(c, face, hy, mo):
    y = hy + 40
    lip = c["accent"] if "lipstick" in c["traits"] else "#c4455a"
    if mo > 0.15:   # đang nói: hình miệng mở theo cảm xúc (không phải lúc nào cũng cười)
        h = 4 + 16 * mo
        dark = "#6b1f2c"
        if face in ("happy", "smirk"):
            w = 14 + 4 * mo
            return (f'<path d="M{-w},{y-2} Q0,{y+h*1.6} {w},{y-2} Z" fill="{lip if face != "happy" else "#c4455a"}" '
                    f'stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        if face == "angry":   # quát: miệng vuông, há to
            return (f'<path d="M-20,{y-3} L20,{y-3} Q17,{y+h*1.7} 0,{y+h*1.7} Q-17,{y+h*1.7} -20,{y-3} Z" fill="{dark}" '
                    f'stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
                    f'<rect x="-15" y="{y-2}" width="30" height="5" fill="white"/>')
        if face == "shock":
            return f'<ellipse cx="0" cy="{y+3}" rx="{10+2*mo:.1f}" ry="{8+8*mo:.1f}" fill="{dark}" stroke="{INK}" stroke-width="3.5"/>'
        if face in ("sad", "worry", "fake_sad"):   # khoé miệng trĩu xuống
            return (f'<path d="M-13,{y+6} Q0,{y-4} 13,{y+6} Q0,{y+6+h*0.8} -13,{y+6} Z" fill="{dark}" '
                    f'stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        if face == "deadpan":   # nói mà mặt không cảm xúc
            return f'<rect x="-9" y="{y-1}" width="18" height="{2+5*mo:.1f}" rx="2" fill="{dark}" stroke="{INK}" stroke-width="3"/>'
        return f'<ellipse cx="0" cy="{y+2}" rx="{10+3*mo:.1f}" ry="{3+7*mo:.1f}" fill="{dark}" stroke="{INK}" stroke-width="3.5"/>'
    if face == "happy":
        return f'<path d="M-15,{y-4} Q0,{y+12} 15,{y-4}" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    if face in ("sad", "worry"):
        return f'<path d="M-12,{y+4} Q0,{y-6} 12,{y+4}" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    if face == "smirk":
        return f'<path d="M-12,{y} Q6,{y+4} 16,{y-8}" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    if face == "angry":
        return f'<path d="M-16,{y+2} L16,{y+2}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    if face == "shock":
        return f'<ellipse cx="0" cy="{y+2}" rx="9" ry="12" fill="{INK}"/>'
    return f'<path d="M-10,{y} Q0,{y+3} 10,{y}" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/>'


def _face_acc(c, hy, ex, face):
    tr, out = c["traits"], []
    if "eye_bags" in tr:
        out += [f'<path d="M{x-10},{hy+18} Q{x},{hy+23} {x+10},{hy+18}" stroke="#b8a6a0" stroke-width="2.5" fill="none"/>'
                for x in (-ex, ex)]
    if "glasses_round" in tr:
        out.append("".join(f'<circle cx="{x}" cy="{hy+4}" r="19" fill="none" stroke="{INK}" stroke-width="3.5"/>'
                           for x in (-ex, ex)) + f'<path d="M{-ex+19},{hy+2} Q0,{hy-4} {ex-19},{hy+2}" '
                                                 f'stroke="{INK}" stroke-width="3" fill="none"/>')
    if "cat_glasses" in tr:
        out.append("".join(f'<path d="M{x-22},{hy-6} L{x+20},{hy-10} Q{x+22},{hy+14} {x},{hy+16} Q{x-20},{hy+14} {x-22},{hy-6} Z" '
                           f'fill="none" stroke="{c["accent"]}" stroke-width="4"/>' for x in (-ex, ex))
                   + f'<path d="M{-ex-22},{hy-4} Q{-ex-34},{hy+60} {-ex-20},{hy+110}" stroke="#d8b24a" stroke-width="2.5" '
                     f'fill="none" stroke-dasharray="3 3"/>')
    if "mustache" in tr:
        out.append(f'<path d="M-26,{hy+30} Q-12,{hy+20} 0,{hy+28} Q12,{hy+20} 26,{hy+30} Q12,{hy+36} 0,{hy+31} '
                   f'Q-12,{hy+36} -26,{hy+30} Z" fill="{c["hair"]}" stroke="{INK}" stroke-width="3"/>')
    return "".join(out)


def _head(c, face, t, mo, blink):
    rx, ry = c["head"]
    hy = -int(330 * c["height"]) - ry + 10
    ex = 26
    sx = 1 - 0.18 * abs(t)
    shift = t * rx * 0.36
    ears = "" if c["hair_style"] in ("shiraishi", "kito") else "".join(
        f'<ellipse cx="{s*(rx-2) - t*8}" cy="{hy+6}" rx="12" ry="17" fill="{SKIN}" stroke="{INK}" stroke-width="{SW}"/>'
        for s in ((-1, 1) if abs(t) < 0.4 else ((-1,) if t > 0 else (1,))))
    earb = ""
    if "earbuds" in c["traits"]:
        earb = "".join(f'<ellipse cx="{s*(rx+2)}" cy="{hy+18}" rx="7" ry="10" fill="#fff" stroke="{INK}" stroke-width="3"/>'
                       for s in ((-1, 1) if abs(t) < 0.4 else ((-1,) if t > 0 else (1,))))
    nose = (f'<path d="M{4},{hy+16} L{12},{hy+26} L{2},{hy+28}" stroke="{INK}" stroke-width="3" fill="none" '
            f'stroke-linejoin="round"/>' if abs(t) > 0.3 else
            f'<path d="M0,{hy+18} L3,{hy+24}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    face_g = (f'<g transform="translate({_f(shift)},0) scale({_f(sx)},1)">' + _brows(c, face, hy, ex)
              + _eyes(c, face, hy, blink, ex) + nose + _mouth(c, face, hy, mo) + _face_acc(c, hy, ex, face) + '</g>')
    red = face == "angry" and c.get("belly", 0) >= 30     # 権田 giận: đỏ cả mặt
    skull = f'<ellipse cx="0" cy="{hy}" rx="{rx}" ry="{ry}" fill="{"#f2b0a0" if red else SKIN}" stroke="{INK}" stroke-width="{SW}"/>'
    return _hair_back(c, rx, ry, hy, t) + ears + skull + face_g + _hair_front(c, rx, ry, hy, t) + earb, hy


# ------------------------------------------------------------------ thân & tay
def _arm(c, side, pose, sh, bw):
    """side=-1 tay trái, 1 tay phải (của khung hình). Trả về (svg, vị trí bàn tay)."""
    sx, sy = side * (bw / 2 - 8), sh + 20
    targets = {
        "idle": (side * (bw / 2 + 4), sh + 170),
        "talk": (side * (bw / 2 + 18), sh + 150),
        "hips": (side * (bw / 2 - 10), sh + 120),
        "point": (side * (bw / 2 + 72), sh + 40) if side == 1 else (side * (bw / 2 + 4), sh + 170),
        "fist": (side * (bw / 2 + 10), sh + 30) if side == 1 else (side * (bw / 2 + 4), sh + 170),
        "hold": (side * 26, sh + 110),
        "phone": (side * 30, sh + 70) if side == 1 else (side * (bw / 2 + 4), sh + 170),
        "cup": (side * 34, sh + 90) if side == 1 else (side * 10, sh + 112),
        "beer": (side * 40, sh + 80) if side == 1 else (side * 10, sh + 112),
        "bottle": (side * 44, sh + 60) if side == 1 else (side * 10, sh + 112),
        "envelope": (side * 46, sh + 70) if side == 1 else (side * 10, sh + 112),
        "tel": (side * 96, sh - 78) if side == 1 else (side * (bw / 2 + 4), sh + 170),
        "oolong": (side * 40, sh + 80) if side == 1 else (side * 10, sh + 112),
        "facepalm": (side * 6, sh - 60) if side == 1 else (side * (bw / 2 + 4), sh + 170),
        "scratch": (side * 96, sh - 112) if side == 1 else (side * (bw / 2 + 4), sh + 170),
        "shrug": (side * (bw / 2 + 60), sh + 60),
        "arms_crossed": (-side * 30, sh + 80),
        "walk": (side * (bw / 2 + 6), sh + 165),
    }
    hx, hy = targets.get(pose, targets["idle"])
    ex, ey = (sx + hx) / 2 + side * 26, (sy + hy) / 2 + 10
    arm = (f'<path d="M{_f(sx)},{_f(sy)} Q{_f(ex)},{_f(ey)} {_f(hx)},{_f(hy)}" stroke="{INK}" stroke-width="40" '
           f'fill="none" stroke-linecap="round"/>'
           f'<path d="M{_f(sx)},{_f(sy)} Q{_f(ex)},{_f(ey)} {_f(hx)},{_f(hy)}" stroke="{c["suit"]}" stroke-width="30" '
           f'fill="none" stroke-linecap="round"/>')
    hand = f'<circle cx="{_f(hx)}" cy="{_f(hy)}" r="16" fill="{SKIN}" stroke="{INK}" stroke-width="{SW}"/>'
    if pose == "point" and side == 1:
        hand += (f'<path d="M{_f(hx+10)},{_f(hy-4)} L{_f(hx+34)},{_f(hy-7)}" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
                 f'<path d="M{_f(hx+10)},{_f(hy-4)} L{_f(hx+34)},{_f(hy-7)}" stroke="{SKIN}" stroke-width="8" stroke-linecap="round"/>')
    if pose == "fist" and side == 1:
        hand = f'<rect x="{_f(hx-18)}" y="{_f(hy-18)}" width="36" height="34" rx="10" fill="{SKIN}" stroke="{INK}" stroke-width="{SW}"/>'
    return arm + hand, (hx, hy)


def _prop(c, pose, hand):
    hx, hy = hand
    if pose == "hold" or (pose in ("idle", "talk") and "notebook" in c["traits"]):
        if "notebook" in c["traits"]:   # 黒手帳 — cuốn sổ đen của 佐藤
            return (f'<rect x="{_f(hx-20)}" y="{_f(hy-32)}" width="44" height="58" rx="4" fill="#f4efe2" stroke="{INK}" stroke-width="2"/>'
                    f'<rect x="{_f(hx-22)}" y="{_f(hy-34)}" width="44" height="58" rx="4" fill="#151515" '
                    f'stroke="{INK}" stroke-width="3"/><path d="M{_f(hx+14)},{_f(hy-34)} L{_f(hx+14)},{_f(hy+24)}" '
                    f'stroke="{c["accent"]}" stroke-width="3"/>')
    if pose == "phone":
        return (f'<rect x="{_f(hx-14)}" y="{_f(hy-40)}" width="28" height="50" rx="5" fill="#222" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="{_f(hx-10)}" y="{_f(hy-35)}" width="20" height="36" rx="2" fill="#8fd3ff"/>')
    if pose == "bottle":   # 瓶ビール
        return (f'<path d="M{_f(hx-14)},{_f(hy-20)} L{_f(hx-14)},{_f(hy+40)} L{_f(hx+14)},{_f(hy+40)} L{_f(hx+14)},{_f(hy-20)} '
                f'Q{_f(hx+14)},{_f(hy-36)} {_f(hx+6)},{_f(hy-44)} L{_f(hx+6)},{_f(hy-66)} L{_f(hx-6)},{_f(hy-66)} L{_f(hx-6)},{_f(hy-44)} '
                f'Q{_f(hx-14)},{_f(hy-36)} {_f(hx-14)},{_f(hy-20)} Z" fill="#6b3a14" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="{_f(hx-12)}" y="{_f(hy)}" width="24" height="22" fill="#f6ecd2" stroke="{INK}" stroke-width="2"/>')
    if pose == "envelope":   # 封筒
        return (f'<rect x="{_f(hx-30)}" y="{_f(hy-24)}" width="60" height="38" rx="3" fill="#f4f1ea" stroke="{INK}" stroke-width="3"/>'
                f'<path d="M{_f(hx-30)},{_f(hy-24)} L{_f(hx)},{_f(hy-4)} L{_f(hx+30)},{_f(hy-24)}" stroke="{INK}" stroke-width="2.5" fill="none"/>')
    if pose == "tel":   # áp điện thoại lên tai
        return (f'<rect x="{_f(hx-12)}" y="{_f(hy-30)}" width="22" height="44" rx="5" fill="#222" stroke="{INK}" stroke-width="3"/>')
    if pose in ("beer", "oolong"):   # 居酒屋: ジョッキ（ビール）/ グラス（ウーロン茶）
        body = "#f2b51d" if pose == "beer" else "#9a5b2a"
        top = (f'<rect x="{_f(hx-22)}" y="{_f(hy-50)}" width="44" height="14" rx="7" fill="#fffdf4" stroke="{INK}" stroke-width="3"/>'
               if pose == "beer" else
               f'<rect x="{_f(hx-14)}" y="{_f(hy-40)}" width="10" height="10" fill="#e8f6ff" stroke="{INK}" stroke-width="2"/>')
        handle = (f'<path d="M{_f(hx+20)},{_f(hy-30)} q22,2 20,18 q-2,14 -20,14" stroke="{INK}" stroke-width="5" fill="none"/>'
                  if pose == "beer" else "")
        return (handle + f'<rect x="{_f(hx-20)}" y="{_f(hy-44)}" width="40" height="54" rx="4" fill="{body}" '
                f'stroke="{INK}" stroke-width="3.5"/>'
                f'<rect x="{_f(hx-14)}" y="{_f(hy-36)}" width="6" height="38" rx="3" fill="white" opacity="0.45"/>' + top)
    if pose == "cup":
        return (f'<path d="M{_f(hx-20)},{_f(hy-30)} L{_f(hx+20)},{_f(hy-30)} L{_f(hx+14)},{_f(hy+6)} L{_f(hx-14)},{_f(hy+6)} Z" '
                f'fill="#f4efe6" stroke="{INK}" stroke-width="3.5"/>'
                f'<path d="M{_f(hx-6)},{_f(hy-40)} q6,-8 0,-16" stroke="#bbb" stroke-width="3" fill="none"/>')
    return ""


def _body(c, pose, t, walk_ph):
    bw, belly = c["body_w"], c.get("belly", 0)
    sh = -int(330 * c["height"])          # vai
    hip = -int(150 * c["height"])
    leg_sw = math.sin(walk_ph) * 26 if pose == "walk" else 0
    legs = "".join(
        f'<path d="M{s*22},{hip} L{_f(s*24 + d)},-6" stroke="{INK}" stroke-width="40" stroke-linecap="round"/>'
        f'<path d="M{s*22},{hip} L{_f(s*24 + d)},-6" stroke="{c["trouser"]}" stroke-width="30" stroke-linecap="round"/>'
        f'<ellipse cx="{_f(s*24 + d + 10*(1 if t >= 0 else -1))}" cy="-4" rx="26" ry="11" fill="#2a2a2e"/>'
        for s, d in ((-1, leg_sw), (1, -leg_sw)))
    if c.get("female") and c["hair_style"] == "shiraishi":
        legs = "".join(
            f'<path d="M{s*20},{hip+40} L{_f(s*22 + d)},-6" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M{s*20},{hip+40} L{_f(s*22 + d)},-6" stroke="{SKIN}" stroke-width="20" stroke-linecap="round"/>'
            f'<ellipse cx="{_f(s*22 + d)}" cy="-4" rx="20" ry="10" fill="#2a2a2e"/>' for s, d in ((-1, leg_sw), (1, -leg_sw)))
        legs += f'<path d="M-56,{hip-6} L56,{hip-6} L66,{hip+60} L-66,{hip+60} Z" fill="{c["trouser"]}" stroke="{INK}" stroke-width="{SW}"/>'
    w2, b2 = bw / 2, bw / 2 + belly
    torso = (f'<path d="M{-w2},{sh+10} Q0,{sh-8} {w2},{sh+10} Q{b2+8},{(sh+hip)/2} {w2-6},{hip+6} '
             f'L{-w2+6},{hip+6} Q{-b2-8},{(sh+hip)/2} {-w2},{sh+10} Z" fill="{c["suit"]}" stroke="{INK}" stroke-width="{SW}"/>')
    shirt = f'<path d="M-24,{sh+2} L0,{sh+70} L24,{sh+2} Z" fill="#fff" stroke="{INK}" stroke-width="3.5"/>'
    tr = c["traits"]
    tie = ""
    if "loose_tie" in tr:   # cà vạt nới lỏng, lệch — dấu hiệu "kiệt sức"
        tie = (f'<path d="M-2,{sh+14} L-12,{sh+90} L4,{sh+104} L12,{sh+88} Z" fill="{c["accent"]}" stroke="{INK}" stroke-width="3.5"/>')
    elif "stripe_tie" in tr:
        tie = (f'<path d="M0,{sh+6} L-14,{sh+96} L0,{sh+112} L14,{sh+96} Z" fill="{c["accent"]}" stroke="{INK}" stroke-width="3.5"/>'
               + "".join(f'<path d="M-10,{sh+30+i*22} L10,{sh+20+i*22}" stroke="#fff" stroke-width="3"/>' for i in range(4)))
    elif "slim_tie" in tr:
        tie = f'<path d="M0,{sh+6} L-7,{sh+100} L0,{sh+112} L7,{sh+100} Z" fill="#1a1f33" stroke="{INK}" stroke-width="3"/>'
    lapels = ""
    if c["hair_style"] in ("sato", "gonda", "kurokawa"):
        lapels = (f'<path d="M-24,{sh+2} L-44,{sh+30} L-8,{sh+120}" fill="none" stroke="{INK}" stroke-width="3.5"/>'
                  f'<path d="M24,{sh+2} L44,{sh+30} L8,{sh+120}" fill="none" stroke="{INK}" stroke-width="3.5"/>')
    extra = ""
    if "pocket_square" in tr:
        extra += f'<path d="M-{w2-22},{sh+58} l12,-14 l8,10 l8,-12 l4,16 Z" fill="{c["accent"]}" stroke="{INK}" stroke-width="2.5"/>'
    if "cardigan" in tr:   # cardigan rộng thùng thình
        extra += (f'<path d="M-{w2+8},{sh+14} L-26,{sh+4} L-14,{hip+30} L-{w2+14},{hip+30} Z" fill="{c["suit"]}" '
                  f'stroke="{INK}" stroke-width="{SW}"/><path d="M{w2+8},{sh+14} L26,{sh+4} L14,{hip+30} L{w2+14},{hip+30} Z" '
                  f'fill="{c["suit"]}" stroke="{INK}" stroke-width="{SW}"/>')
    if "shoulder_cardigan" in tr:   # cardigan khoác vai, tay áo buộc trước ngực
        extra += (f'<path d="M-{w2+6},{sh+14} Q0,{sh-14} {w2+6},{sh+14} L{w2-4},{sh+34} Q0,{sh+8} -{w2-4},{sh+34} Z" '
                  f'fill="{c["accent"]}" stroke="{INK}" stroke-width="{SW}"/>'
                  f'<path d="M-30,{sh+26} Q0,{sh+56} 30,{sh+26}" stroke="{c["accent"]}" stroke-width="14" fill="none"/>')
    if "pearls" in tr:
        extra += "".join(f'<circle cx="{_f(math.sin(a)*30)}" cy="{_f(sh+12+math.cos(a)*-0+abs(math.sin(a))*-4+ (1-abs(math.sin(a)))*22)}" '
                         f'r="5" fill="#fffaf0" stroke="{INK}" stroke-width="1.5"/>' for a in [i*0.32-1.12 for i in range(8)])
    if belly >= 30:   # hàng cúc căng vì bụng
        extra += "".join(f'<circle cx="{4+belly*0.12}" cy="{sh+130+i*26}" r="5" fill="#e8d6a0" stroke="{INK}" stroke-width="2"/>' for i in range(3))
    neck = f'<rect x="-18" y="{sh-30}" width="36" height="36" fill="{SKIN}" stroke="{INK}" stroke-width="{SW}"/>'
    arms_back, arms_front, hand_r = "", "", (0, 0)
    for side in (-1, 1):
        svg, hand = _arm(c, side, pose, sh, bw)
        if side == 1:
            hand_r = hand
        if pose == "arms_crossed":
            arms_front += svg
        else:
            arms_back += svg if pose in ("walk",) and side == -1 else ""
            arms_front += "" if pose in ("walk",) and side == -1 else svg
    watch = ""
    if "gold_watch" in tr and pose not in ("arms_crossed",):
        watch = f'<rect x="{_f(hand_r[0]-14)}" y="{_f(hand_r[1]-30)}" width="28" height="12" rx="4" fill="#e3b341" stroke="{INK}" stroke-width="2.5"/>'
    # góc 3/4: thân hẹp lại và lệch theo hướng quay, hàng cúc/cà vạt dịch hẳn sang một bên
    front = f'<g transform="translate({_f(t*18)},0)">{shirt}{tie}{lapels}{extra}</g>'
    torso_g = f'<g transform="translate({_f(t*6)},0) scale({_f(1-0.14*t)},1)">{neck}{torso}{front}</g>'
    return legs + arms_back + torso_g + arms_front + watch + _prop(c, pose, hand_r)


# ------------------------------------------------------------------ hiệu ứng manga
def _fx(c, fx, hy):
    rx, ry = c["head"]
    out = []
    if "sweat" in fx:
        out.append(f'<path d="M{rx-4},{hy-40} q14,24 0,34 q-14,-10 0,-34 Z" fill="#8fd0ff" stroke="{INK}" stroke-width="3"/>')
    if "anger" in fx:
        out.append(f'<g transform="translate({rx-10},{hy-ry+10})" stroke="#e0453a" stroke-width="6" fill="none" stroke-linecap="round">'
                   f'<path d="M-14,-4 q10,0 10,-10"/><path d="M4,-14 q0,10 10,10"/><path d="M14,4 q-10,0 -10,10"/>'
                   f'<path d="M-4,14 q0,-10 -10,-10"/></g>')
    if "blush" in fx:
        out.append("".join(f'<ellipse cx="{s*38}" cy="{hy+28}" rx="16" ry="8" fill="#ff8a8a" opacity="0.5"/>' for s in (-1, 1)))
    if "tears" in fx:
        out.append("".join(f'<path d="M{s*26},{hy+16} q{s*4},20 0,34 q{-s*6},-10 0,-34 Z" fill="#8fd0ff" stroke="{INK}" '
                           f'stroke-width="2.5"/>' for s in (-1, 1)))
    if "gloom" in fx:
        out.append("".join(f'<path d="M{x},{hy-ry+20} L{x},{hy+10}" stroke="#5a4b8a" stroke-width="4" opacity="0.7"/>'
                           for x in range(-40, 50, 16)))
    if "shine" in fx or "shine" in c["traits"] and "smirk" in fx:
        out.append(f'<path d="M{rx+10},{hy-30} l6,-16 l6,16 l16,6 l-16,6 l-6,16 l-6,-16 l-16,-6 Z" fill="#fff36b" stroke="{INK}" stroke-width="2"/>')
    return "".join(out)


FACE_ALIAS = {"fake_sad": "sad", "deadpan": "normal", "smile": "happy"}
FX_ALIAS = {"anger_mark": "anger", "shadow_lines": "gloom", "red_face": "anger", "sparkle": "shine"}


def draw_back(name):
    """Nhân vật quay lưng (dùng cho góc qua vai): gáy tóc + vai áo."""
    c = CAST[name]
    rx, ry = c["head"]
    hy = -int(330 * c["height"]) - ry + 10
    bw = c["body_w"] + 20
    sh = -int(330 * c["height"])
    return (f'<path d="M{-bw/2},{sh+200} L{-bw/2},{sh+30} Q0,{sh-20} {bw/2},{sh+30} L{bw/2},{sh+200} Z" '
            f'fill="{c["suit"]}" stroke="{INK}" stroke-width="{SW}"/>'
            f'<ellipse cx="0" cy="{hy}" rx="{rx}" ry="{ry}" fill="{c["hair"] if c["hair_style"] != "gonda" else SKIN}" '
            f'stroke="{INK}" stroke-width="{SW}"/>')


def draw(name, face="normal", turn=0.0, pose="idle", mouth_open=0.0, blink=False, fx=(), walk_phase=0.0, bob=0.0):
    c = CAST[name]
    face = FACE_ALIAS.get(face, face)
    fx = [FX_ALIAS.get(f, f) for f in fx]
    t = max(-1.0, min(1.0, turn))
    flip = t < 0
    tt = abs(t)
    if pose == "bow":
        head, hy = _head(c, "normal", tt, 0, True)
        inner = _body(c, "idle", tt, 0) + f'<g transform="translate(0,78) rotate(13 0 {hy})">' + head + '</g>'
    else:
        head, hy = _head(c, face, tt, mouth_open, blink)
        body = _body(c, pose, tt, walk_phase)
        if pose == "scratch":   # gãi đầu: tay đặt sau đầu
            inner = _body(c, "idle", tt, walk_phase) + _arm(c, 1, "scratch", -int(330*c["height"]), c["body_w"])[0] + head
        elif pose == "facepalm":   # tay che mặt phải vẽ sau đầu
            inner = _body(c, "idle", tt, walk_phase) + head + _arm(c, 1, "facepalm", -int(330*c["height"]), c["body_w"])[0]
        else:
            inner = body + head
        inner += _fx(c, fx, hy)
    g = f'<g transform="translate(0,{_f(bob)})">{inner}</g>'
    return f'<g transform="scale(-1,1)">{g}</g>' if flip else g
