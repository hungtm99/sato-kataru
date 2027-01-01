"""Diễn xuất riêng của seri 出世図鑑: hành động theo từng level + trang phục theo chức vụ.

Tư thế dạng chuỗi "zk_<hành động>|<trang phục>" (director.py tạo ra từ !act / !style trong .sk),
hoặc "zk_g:<tư thế thường>|zk_<hành động>|<trang phục>" khi một câu có cử chỉ (explain, bow...).
Các tư thế khác đi thẳng tới chars.draw gốc, nên seri công sở không đổi gì.
Trong seri này 佐藤 KHÔNG cầm cuốn sổ đen.

Hành động (ACTS):
  stand    đứng, tay buông             book      cầm sách mở đọc
  study    ngồi bàn học, sách vở, bút  desk      ngồi bàn làm việc, chồng hồ sơ
  type     ngồi bàn, gõ máy tính        document  cầm một tờ giấy (辞令, hợp đồng) đọc
  box      bê thùng hàng                clipboard cầm bìa kẹp hồ sơ kiểm tra
  bag      xách cặp đi làm              handshake chìa tay bắt tay
  present  cầm que chỉ thuyết trình     podium    đứng sau bục phát biểu có micro
  raise    giơ tay biểu quyết           clap      vỗ tay
Trang phục (STYLES) cho 佐藤: base (mặc định của kênh) | student (vest xin việc đen, cà vạt tối)
  | rookie (vest đen, cà vạt thắt gọn) | manager (vest xanh navy, cà vạt sọc) | exec (vest than chì,
  khăn túi ngực) | president (như exec + tóc muối tiêu)
  | flight (áo bay liền thân xanh lam, khoá kéo giữa, túi ngực, miếng dán tên trống, không cà vạt)
  | spacesuit (đồ phi hành gia trắng-xám, cổ vòng, hộp điều khiển ngực, găng, mặt lộ rõ)
  | spacesuit_helmet (như spacesuit + mũ bảo hiểm trong suốt mở kính, vẫn thấy rõ mặt). Người khác: base.
  Trang phục có khoá "outfit": thân dưới chung với vest (chars._body) nhưng áo sơ mi/ve áo/cà vạt được thay
  bằng chi tiết riêng (xem _outfit_body), nên mọi hành động ACTS vẫn vẽ được.
"""
import chars as _c

_orig_draw = _c.draw
INK, SKIN, SW = _c.INK, _c.SKIN, _c.SW
F = _c._f

ACTS = {"stand", "book", "study", "desk", "type", "document", "box", "clipboard", "bag",
        "handshake", "present", "podium", "raise", "clap"}
SEATED = {"study", "desk", "type"}
STYLES = {
    "base": {},
    "student": {"suit": "#2b2f3a", "trouser": "#24272f", "traits": ["glasses_round", "slim_tie"]},
    "rookie": {"suit": "#2b2f3a", "trouser": "#24272f", "traits": ["glasses_round", "slim_tie"]},
    "mid": {"traits": ["glasses_round", "stripe_tie"]},
    "manager": {"suit": "#2f3d5c", "trouser": "#26314a", "traits": ["glasses_round", "stripe_tie"]},
    "exec": {"suit": "#3a3d44", "trouser": "#2c2e33", "traits": ["glasses_round", "stripe_tie", "pocket_square"]},
    "president": {"suit": "#3a3d44", "trouser": "#2c2e33", "hair": "#6e6e72",
                  "traits": ["glasses_round", "stripe_tie", "pocket_square"]},
    # s03_uchu (12/12/2026)
    "flight": {"suit": "#2b4f96", "trouser": "#2b4f96", "traits": ["glasses_round"], "outfit": "flight"},
    "spacesuit": {"suit": "#eef0f3", "trouser": "#e4e7eb", "traits": ["glasses_round"], "outfit": "spacesuit",
                  "glove": "#cfd5dd", "boot": "#c3cad3"},
    "spacesuit_helmet": {"suit": "#eef0f3", "trouser": "#e4e7eb", "traits": ["glasses_round"], "outfit": "spacesuit",
                         "glove": "#cfd5dd", "boot": "#c3cad3", "helmet": True},
    # s05_shirobai (28/12/2026): đồng phục xanh đậm chung chung + mũ; áo đi mô tô xanh + mũ bảo hiểm trắng (không phù hiệu thật)
    "police": {"suit": "#27365a", "trouser": "#1f2a47", "traits": ["glasses_round"], "outfit": "police", "cap": True},
    # s06_shinkansen: đồng phục tàu xám xanh + mũ băng đỏ (không logo hãng)
    "railman": {"suit": "#4a5f86", "trouser": "#3a4a69", "traits": ["glasses_round"], "outfit": "police", "cap": True,
                "cap_col": "#4a5f86", "band": "#8e2f2f", "pocket": "#5a7099"},
    "railman_nocap": {"suit": "#4a5f86", "trouser": "#3a4a69", "traits": ["glasses_round"], "outfit": "police", "pocket": "#5a7099"},
    "rider": {"suit": "#2f62b8", "trouser": "#233a66", "traits": ["glasses_round"], "outfit": "rider",
              "glove": "#f1f3f6", "boot": "#1b1b1f"},
    "rider_helmet": {"suit": "#2f62b8", "trouser": "#233a66", "traits": ["glasses_round"], "outfit": "rider",
                     "glove": "#f1f3f6", "boot": "#1b1b1f", "whelmet": True},
    # s07_shobo (1/1/2027): áo trực xanh đậm | áo chống cháy + mũ | đồ cứu hộ cam | tạp dề quán mì (không phù hiệu thật)
    "fireduty": {"suit": "#2b3a5e", "trouser": "#22304f", "traits": ["glasses_round"], "outfit": "fireduty", "boot": "#1b1b1f"},
    "turnout": {"suit": "#3a3f4b", "trouser": "#31353f", "traits": ["glasses_round"], "outfit": "turnout",
                "glove": "#d8a94a", "boot": "#1b1b1f", "fhelmet": "#e9edf1"},
    "rescue": {"suit": "#f0701f", "trouser": "#e0641a", "traits": ["glasses_round"], "outfit": "rescue", "boot": "#1b1b1f"},
    "rescue_helmet": {"suit": "#f0701f", "trouser": "#e0641a", "traits": ["glasses_round"], "outfit": "rescue",
                      "glove": "#f1f3f6", "boot": "#1b1b1f", "fhelmet": "#f7c531"},
    "gakuran": {"suit": "#23252d", "trouser": "#1d1f26", "traits": ["glasses_round"], "outfit": "gakuran"},   # đồng phục học sinh cổ đứng
    "apron": {"suit": "#f4f1ea", "trouser": "#3b3f4a", "traits": ["glasses_round"], "outfit": "apron"},
}
# cánh tay mượn từ tư thế sẵn có của chars._arm
ARM_OF = {"stand": "idle", "book": "zk_read", "study": "zk_desk", "desk": "zk_desk", "type": "zk_desk",
          "document": "zk_read", "box": "zk_box", "clipboard": "envelope", "bag": "zk_hug", "handshake": "point",
          "present": "point", "podium": "hold", "raise": "idle", "clap": "zk_clap"}
# v2 hình ảnh (11/12/2026): tay riêng của seri, đưa đạo cụ lên ngang ngực để không bị hộp phụ đề che
# (hộp phụ đề 3 dòng bắt đầu ở y≈522 màn hình; trung cảnh zoom 1.3 thì "hold" sh+110 rơi xuống y≈543).
# (dx, dy): bàn tay ở (±dx, vai+dy).
ZK_ARMS = {"zk_read": (34, 52), "zk_box": (78, 74), "zk_clap": (14, 60), "zk_hug": (54, 58), "zk_desk": (62, 58)}
# ngồi bàn: cả nhóm (ghế + người + bàn) nâng lên để mặt bàn nằm trên hộp phụ đề và người không bị bàn che quá ngực
SEAT_FIG_DY = -30       # người ngồi cao hơn tư thế đứng 30 (máy đặt thấp, nhìn ngang bàn)
DESK_TOP = -290         # mặt bàn (trước đây -225, nằm dưới hộp phụ đề ở trung cảnh)


def _zk_arm(orig):
    def arm(c, side, pose, sh, bw):
        if pose not in ZK_ARMS:
            return orig(c, side, pose, sh, bw)
        dx, dy = ZK_ARMS[pose]
        sx, sy = side * (bw / 2 - 8), sh + 20
        hx, hy = side * dx, sh + dy
        ex, ey = (sx + hx) / 2 + side * 30, (sy + hy) / 2 + 22
        svg = (f'<path d="M{F(sx)},{F(sy)} Q{F(ex)},{F(ey)} {F(hx)},{F(hy)}" stroke="{INK}" stroke-width="40" '
               f'fill="none" stroke-linecap="round"/>'
               f'<path d="M{F(sx)},{F(sy)} Q{F(ex)},{F(ey)} {F(hx)},{F(hy)}" stroke="{c["suit"]}" stroke-width="30" '
               f'fill="none" stroke-linecap="round"/>'
               f'<circle cx="{F(hx)}" cy="{F(hy)}" r="16" fill="{SKIN}" stroke="{INK}" stroke-width="{SW}"/>')
        return svg, (hx, hy)
    return arm


def _with_arms(fn):
    old = _c._arm
    _c._arm = _zk_arm(old)
    try:
        return fn()
    finally:
        _c._arm = old


def _variant(name, style):
    base = _c.CAST[name]
    c = dict(base)
    c["traits"] = [t for t in base["traits"] if t != "notebook"]   # bỏ cuốn sổ đen trong seri này
    st = STYLES.get(style, {})
    for k, v in st.items():
        if name == "sato" or k != "traits":
            c[k] = list(v) if isinstance(v, list) else v
    if name == "sato" and style == "base":
        c["traits"] = ["glasses_round", "eye_bags", "loose_tie"]
    if c.get("outfit") in ("fireduty", "turnout", "rescue", "apron", "gakuran"):   # đồ nghề: bỏ cà vạt, khăn túi, áo khoác mỏng, tai nghe
        drop = {"slim_tie", "stripe_tie", "loose_tie", "pocket_square", "cardigan", "shoulder_cardigan", "pearls", "earbuds", "gold_watch"}
        c["traits"] = [t for t in c["traits"] if t not in drop]
        c["female"] = False      # quần dài
    if name == "kurokawa" and (c.get("cap") or c.get("fhelmet") or c.get("outfit") == "gakuran"):   # tóc vuốt cao đâm xuyên mũ → dùng nếp tóc thấp khi đội mũ
        c["hair_style"] = "sato"
        c["traits"] = [t for t in c["traits"] if t != "shine"]
    return c


def _with_cast(name, c, fn):
    old = _c.CAST[name]
    _c.CAST[name] = c
    try:
        return fn()
    finally:
        _c.CAST[name] = old


def _strip_prop(c, arm_pose, body_svg):
    """_body() luôn vẽ đạo cụ của tư thế ở cuối; bỏ nó đi khi tư thế chỉ mượn cánh tay."""
    sh = -int(330 * c["height"])
    _, hand = _c._arm(c, 1, arm_pose, sh, c["body_w"])
    prop = _c._prop(c, arm_pose, hand)
    return body_svg[: -len(prop)] if prop and body_svg.endswith(prop) else body_svg


def _figure(c, face, tt, arm_pose, mouth_open, blink, fx, walk_phase, keep_prop=False):
    def go():
        head, hy = _c._head(c, _c.FACE_ALIAS.get(face, face), tt, mouth_open, blink)
        body = _c._body(c, arm_pose, tt, walk_phase)
        if not keep_prop:
            body = _strip_prop(c, arm_pose, body)
        fxs = [_c.FX_ALIAS.get(f, f) for f in fx]
        return body + head + _c._fx(c, fxs, hy), hy
    return _with_arms(go)


def _hands(c, arm_pose):
    sh = -int(330 * c["height"])
    return _with_arms(lambda: [_c._arm(c, s, arm_pose, sh, c["body_w"])[1] for s in (-1, 1)])


# ------------------------------------------------------------------ trang phục liền thân (flight / spacesuit)
def _outfit_front(kind, c, sh, hip):
    """Chi tiết phía trước thân, thay cho áo sơ mi + ve áo + cà vạt của vest."""
    if kind == "flight":
        dark, light = "#1d3a73", "#3d64b0"
        return (f'<path d="M-14,{sh+2} L0,{sh+24} L14,{sh+2} Z" fill="#e9edf2" stroke="{INK}" stroke-width="3"/>'      # áo thun trong
                f'<path d="M-36,{sh+2} L-6,{sh+8} L-22,{sh+40} Z" fill="{light}" stroke="{INK}" stroke-width="3.5"/>'
                f'<path d="M36,{sh+2} L6,{sh+8} L22,{sh+40} Z" fill="{light}" stroke="{INK}" stroke-width="3.5"/>'     # cổ bẻ
                f'<path d="M0,{sh+22} L0,{hip+2}" stroke="{dark}" stroke-width="7"/>'
                f'<path d="M0,{sh+22} L0,{hip+2}" stroke="#c9ced6" stroke-width="3" stroke-dasharray="4 3"/>'       # khoá kéo
                f'<rect x="-5" y="{sh+40}" width="10" height="18" rx="3" fill="#dfe3e8" stroke="{INK}" stroke-width="2"/>'
                f'<rect x="-50" y="{sh+56}" width="34" height="38" rx="3" fill="{light}" stroke="{INK}" stroke-width="3"/>'
                f'<path d="M-52,{sh+56} L-14,{sh+56} L-16,{sh+68} L-50,{sh+68} Z" fill="{dark}" stroke="{INK}" stroke-width="3"/>'  # túi ngực
                f'<rect x="12" y="{sh+58}" width="40" height="20" rx="3" fill="#f4f6f8" stroke="{INK}" stroke-width="3"/>'  # miếng tên trống
                f'<path d="M-50,{hip-14} L50,{hip-14}" stroke="{dark}" stroke-width="4"/>')                          # đường eo
    if kind == "police":
        return (f'<path d="M-22,{sh+2} L0,{sh+56} L22,{sh+2} Z" fill="#e8eef7" stroke="{INK}" stroke-width="3.5"/>'
                f'<path d="M-6,{sh+10} L6,{sh+10} L9,{sh+54} L0,{sh+66} L-9,{sh+54} Z" fill="#1a2238" stroke="{INK}" stroke-width="3"/>'
                f'<path d="M-24,{sh+2} L-42,{sh+28} L0,{sh+66} L42,{sh+28} L24,{sh+2}" fill="none" stroke="{INK}" stroke-width="3.5"/>'
                f'<path d="M0,{sh+66} L0,{hip}" stroke="#141c31" stroke-width="4"/>'
                + "".join(f'<circle cx="0" cy="{y}" r="4.5" fill="#d9b44a" stroke="{INK}" stroke-width="1.5"/>' for y in range(sh+80, hip-16, 26))
                + f'<rect x="-52" y="{sh+58}" width="32" height="26" rx="3" fill="{c.get("pocket", "#30426c")}" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="20" y="{sh+58}" width="32" height="26" rx="3" fill="{c.get("pocket", "#30426c")}" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="-56" y="{hip-14}" width="112" height="14" fill="#15151a" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="-10" y="{hip-16}" width="20" height="18" rx="2" fill="#c9ced6" stroke="{INK}" stroke-width="2.5"/>')
    if kind == "rider":
        return (f'<path d="M-30,{sh+2} Q0,{sh+26} 30,{sh+2} L26,{sh+22} Q0,{sh+42} -26,{sh+22} Z" fill="#f4f6f8" stroke="{INK}" stroke-width="3.5"/>'   # khăn cổ trắng
                f'<path d="M0,{sh+34} L0,{hip}" stroke="#1c3c78" stroke-width="7"/>'
                f'<path d="M0,{sh+34} L0,{hip}" stroke="#d5dbe2" stroke-width="3" stroke-dasharray="4 3"/>'
                f'<path d="M-56,{sh+58} L56,{sh+58}" stroke="#ffffff" stroke-width="12"/>'
                f'<path d="M-56,{sh+58} L56,{sh+58}" stroke="#c9ced6" stroke-width="3"/>'                                   # dải phản quang
                f'<rect x="18" y="{sh+72}" width="32" height="24" rx="3" fill="#3f74cc" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="-56" y="{hip-14}" width="112" height="14" fill="#f4f6f8" stroke="{INK}" stroke-width="3"/>')
    if kind in ("fireduty", "rescue"):
        d, l = ("#1d2944", "#3d5080") if kind == "fireduty" else ("#b8480f", "#ff8d3f")
        return (f'<path d="M-15,{sh+2} L0,{sh+24} L15,{sh+2} Z" fill="#26262b" stroke="{INK}" stroke-width="3"/>'
                f'<path d="M-36,{sh+2} L-6,{sh+10} L-24,{sh+40} Z" fill="{l}" stroke="{INK}" stroke-width="3.5"/>'
                f'<path d="M36,{sh+2} L6,{sh+10} L24,{sh+40} Z" fill="{l}" stroke="{INK}" stroke-width="3.5"/>'
                f'<path d="M0,{sh+24} L0,{hip}" stroke="{d}" stroke-width="7"/>'
                f'<path d="M0,{sh+24} L0,{hip}" stroke="#c9ced6" stroke-width="2.5" stroke-dasharray="4 3"/>'
                f'<rect x="-52" y="{sh+56}" width="34" height="30" rx="3" fill="{l}" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="18" y="{sh+56}" width="34" height="30" rx="3" fill="{l}" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="-56" y="{hip-16}" width="112" height="16" fill="#15151a" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="-11" y="{hip-18}" width="22" height="20" rx="3" fill="#c9ced6" stroke="{INK}" stroke-width="2.5"/>')
    if kind == "turnout":   # áo chống cháy: cổ cao, dải phản quang vàng-bạc, khoá móc, dây bình khí
        band = lambda y: (f'<path d="M-58,{y} L58,{y}" stroke="#f2d22e" stroke-width="17"/>'
                          f'<path d="M-58,{y} L58,{y}" stroke="#eef1f4" stroke-width="7"/>')
        return (f'<path d="M-40,{sh+2} Q0,{sh+22} 40,{sh+2} L36,{sh+28} Q0,{sh+46} -36,{sh+28} Z" fill="#565c69" stroke="{INK}" stroke-width="4"/>'
                + band(sh+76) + band(hip-24)
                + f'<path d="M0,{sh+38} L0,{hip}" stroke="#1c1f26" stroke-width="6"/>'
                + "".join(f'<rect x="-9" y="{y}" width="18" height="9" rx="2" fill="#c9ced6" stroke="{INK}" stroke-width="2"/>' for y in (sh+48, sh+96, sh+122))
                + f'<path d="M-40,{sh+6} L-34,{hip-34} M40,{sh+6} L34,{hip-34}" stroke="#15151a" stroke-width="10"/>')
    if kind == "gakuran":
        return (f'<path d="M-30,{sh-2} Q0,{sh+14} 30,{sh-2} L28,{sh+18} Q0,{sh+34} -28,{sh+18} Z" fill="#30333e" stroke="{INK}" stroke-width="4"/>'
                f'<path d="M-24,{sh+1} Q0,{sh+12} 24,{sh+1}" stroke="#fff" stroke-width="5" fill="none"/><path d="M0,{sh+30} L0,{hip}" stroke="#0f1015" stroke-width="5"/>'
                + "".join(f'<circle cx="0" cy="{y}" r="6.5" fill="#e3bb4b" stroke="{INK}" stroke-width="2.5"/>' for y in range(sh+48, hip-6, 30))
                + f'<path d="M-50,{sh+66} h30" stroke="#0f1015" stroke-width="5"/>')
    if kind == "apron":
        return (f'<path d="M-22,{sh+2} L0,{sh+34} L22,{sh+2} Z" fill="#fff" stroke="{INK}" stroke-width="3.5"/>'
                f'<path d="M-32,{sh+4} L-34,{sh+52} M32,{sh+4} L34,{sh+52}" stroke="#23406e" stroke-width="9"/>'
                f'<path d="M-40,{sh+50} L40,{sh+50} L54,{hip-40} L56,{hip+4} L-56,{hip+4} L-54,{hip-40} Z" fill="#2c5490" stroke="{INK}" stroke-width="4"/>'
                f'<path d="M-26,{hip-46} L26,{hip-46} L24,{hip-16} L-24,{hip-16} Z" fill="#3a68ac" stroke="{INK}" stroke-width="3"/>')
    # spacesuit: cổ vòng kim loại, hộp điều khiển ngực, ống nối, đường viền
    return (f'<ellipse cx="0" cy="{sh+6}" rx="52" ry="17" fill="#aab3bf" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="0" cy="{sh+2}" rx="38" ry="10" fill="#7d8794" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M-52,{sh+30} L-40,{hip-10} M52,{sh+30} L40,{hip-10}" stroke="#c3cad3" stroke-width="4"/>'
            f'<rect x="-38" y="{sh+54}" width="76" height="50" rx="7" fill="#d5dbe2" stroke="{INK}" stroke-width="3.5"/>'
            f'<rect x="-28" y="{sh+62}" width="34" height="14" rx="2" fill="#1f2a36"/>'
            f'<circle cx="18" cy="{sh+69}" r="5" fill="#e74c3c" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="-18" cy="{sh+92}" r="5" fill="#2ecc71" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="0" cy="{sh+92}" r="5" fill="#5dade2" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="18" cy="{sh+92}" r="5" fill="#f1c40f" stroke="{INK}" stroke-width="1.5"/>'
            f'<path d="M-38,{sh+90} Q-62,{sh+120} -46,{hip-18}" stroke="#5a7fb8" stroke-width="7" fill="none"/>'
            f'<path d="M38,{sh+90} Q62,{sh+120} 46,{hip-18}" stroke="#7d8794" stroke-width="7" fill="none"/>'
            f'<rect x="-56" y="{hip-16}" width="112" height="14" rx="5" fill="#bfc6cf" stroke="{INK}" stroke-width="3"/>'
            + "".join(f'<rect x="{s*23-17}" y="{int(hip*0.48)}" width="34" height="16" rx="5" fill="#c3cad3" stroke="{INK}" stroke-width="2.5"/>'
                      for s in (-1, 1)))


def _outfit_body(orig):
    def body(c, pose, t, walk_ph):
        svg = orig(c, pose, t, walk_ph)
        kind = c.get("outfit")
        if not kind:
            return svg
        sh, hip = -int(330 * c["height"]), -int(150 * c["height"])
        shirt = f'<path d="M-24,{sh+2} L0,{sh+70} L24,{sh+2} Z" fill="#fff" stroke="{INK}" stroke-width="3.5"/>'
        lapels = (f'<path d="M-24,{sh+2} L-44,{sh+30} L-8,{sh+120}" fill="none" stroke="{INK}" stroke-width="3.5"/>'
                  f'<path d="M24,{sh+2} L44,{sh+30} L8,{sh+120}" fill="none" stroke="{INK}" stroke-width="3.5"/>')
        svg = svg.replace(shirt, _outfit_front(kind, c, sh, hip), 1).replace(lapels, "", 1)
        if c.get("glove"):
            svg = svg.replace(f'r="16" fill="{SKIN}"', f'r="17" fill="{c["glove"]}"')
        if c.get("boot"):
            svg = svg.replace('rx="26" ry="11" fill="#2a2a2e"', f'rx="28" ry="13" fill="{c["boot"]}" stroke="{INK}" stroke-width="3"')
        return svg
    return body


def _with_outfit(c, fn):
    """Tạm thay chars._body khi trang phục là áo liền thân (dùng chung cho mọi nhánh vẽ, kể cả cử chỉ)."""
    if not c.get("outfit"):
        return fn()
    old = _c._body
    _c._body = _outfit_body(old)
    try:
        return fn()
    finally:
        _c._body = old


def _police_cap(c, hy):
    """Mũ kê-pi xanh đậm, băng trơn, huy hiệu tròn vàng không hoạ tiết thật."""
    rx, ry = c["head"]
    y = hy - ry * 0.52
    return (f'<path d="M{-rx-8},{y:.0f} Q{-rx-20},{y-58:.0f} -30,{y-64:.0f} Q0,{y-76:.0f} 30,{y-64:.0f} Q{rx+20},{y-58:.0f} {rx+8},{y:.0f} Z" '
            f'fill="{c.get("cap_col", "#27365a")}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{-rx-6},{y-14:.0f} Q0,{y-2:.0f} {rx+6},{y-14:.0f} L{rx+4},{y+8:.0f} Q0,{y+20:.0f} {-rx-4},{y+8:.0f} Z" fill="{c.get("band", "#141c31")}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{-rx*0.78:.0f},{y+10:.0f} Q0,{y+44:.0f} {rx*0.78:.0f},{y+10:.0f} Q0,{y+22:.0f} {-rx*0.78:.0f},{y+10:.0f} Z" fill="#0f0f13" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="0" cy="{y-30:.0f}" r="11" fill="#e3bb4b" stroke="{INK}" stroke-width="3"/>')


def _white_helmet(c, hy):
    """Mũ bảo hiểm trắng hở mặt + kính nhấc lên; che tóc, mặt vẫn rõ."""
    rx, ry = c["head"]
    y = hy - ry * 0.34
    return (f'<path d="M{-rx-16},{y+44:.0f} Q{-rx-26},{y-86:.0f} 0,{y-92:.0f} Q{rx+26},{y-86:.0f} {rx+16},{y+44:.0f} L{rx-4},{y+44:.0f} '
            f'Q{rx-6},{y-8:.0f} 0,{y-12:.0f} Q{-rx+6},{y-8:.0f} {-rx+4},{y+44:.0f} Z" fill="#fbfcfd" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{-rx-2},{y-20:.0f} Q0,{y-56:.0f} {rx+2},{y-20:.0f} L{rx-6},{y-6:.0f} Q0,{y-36:.0f} {-rx+6},{y-6:.0f} Z" fill="#9cc9e8" stroke="{INK}" stroke-width="4" opacity="0.92"/>'
            f'<path d="M{-rx*0.5:.0f},{y-76:.0f} Q0,{y-88:.0f} {rx*0.5:.0f},{y-76:.0f}" stroke="#2f62b8" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<path d="M{-rx+2},{y+44:.0f} L{-rx*0.45:.0f},{hy+ry-2:.0f} M{rx-2},{y+44:.0f} L{rx*0.45:.0f},{hy+ry-2:.0f}" stroke="#2a2a2e" stroke-width="6"/>')


def _fire_helmet(c, hy):
    """Mũ cứu hoả hở mặt: vành rộng, gờ giữa, băng phản quang, che gáy; không phù hiệu thật."""
    rx, ry = c["head"]
    y = hy - ry * 0.42
    col = c["fhelmet"]
    return (f'<path d="M{-rx-10},{y+14:.0f} L{-rx-16},{hy+ry*0.72:.0f} L{-rx+12},{hy+ry*0.8:.0f} L{-rx+4},{y+14:.0f} Z" fill="#b9bfc8" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{rx+10},{y+14:.0f} L{rx+16},{hy+ry*0.72:.0f} L{rx-12},{hy+ry*0.8:.0f} L{rx-4},{y+14:.0f} Z" fill="#b9bfc8" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{-rx-8},{y+6:.0f} Q{-rx-10},{y-82:.0f} 0,{y-86:.0f} Q{rx+10},{y-82:.0f} {rx+8},{y+6:.0f} Z" fill="{col}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-11,{y-85:.0f} L11,{y-85:.0f} L14,{y-4:.0f} L-14,{y-4:.0f} Z" fill="#fff" opacity="0.55"/>'
            f'<path d="M{-rx-7},{y-16:.0f} Q0,{y-2:.0f} {rx+7},{y-16:.0f}" stroke="#d8342b" stroke-width="10" fill="none"/>'
            f'<path d="M{-rx-26},{y+14:.0f} Q0,{y-12:.0f} {rx+26},{y+14:.0f} Q{rx+10},{y+26:.0f} {rx-6},{y+18:.0f} Q0,{y+2:.0f} {-rx+6},{y+18:.0f} Q{-rx-10},{y+26:.0f} {-rx-26},{y+14:.0f} Z" fill="{col}" stroke="{INK}" stroke-width="5"/>')


def _helmet(c, hy):
    """Mũ bảo hiểm trong suốt, kính mở: chỉ là vòng viền + kính mờ rất nhạt, mặt vẫn rõ."""
    r = c["head"][0] + 36
    return (f'<circle cx="0" cy="{hy+6}" r="{r}" fill="#cfeaff" opacity="0.16"/>'
            f'<circle cx="0" cy="{hy+6}" r="{r}" fill="none" stroke="{INK}" stroke-width="20"/>'
            f'<circle cx="0" cy="{hy+6}" r="{r}" fill="none" stroke="#eef0f3" stroke-width="12"/>'
            f'<path d="M{-r*0.62:.0f},{hy+6-r*0.62:.0f} A{r*0.88:.0f},{r*0.88:.0f} 0 0 1 {r*0.62:.0f},{hy+6-r*0.62:.0f}" '
            f'stroke="#ffffff" stroke-width="7" fill="none" opacity="0.5" stroke-linecap="round"/>'
            f'<rect x="{-r-14}" y="{hy-6}" width="18" height="34" rx="6" fill="#aab3bf" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="{r-4}" y="{hy-6}" width="18" height="34" rx="6" fill="#aab3bf" stroke="{INK}" stroke-width="3"/>')


# ------------------------------------------------------------------ đạo cụ
def _open_book(x, y, w=110):
    h = w * 0.62
    return (f'<path d="M{F(x)},{F(y-h/2)} L{F(x-w/2)},{F(y-h/2+8)} L{F(x-w/2)},{F(y+h/2+8)} L{F(x)},{F(y+h/2)} Z" '
            f'fill="#fbf8ef" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M{F(x)},{F(y-h/2)} L{F(x+w/2)},{F(y-h/2+8)} L{F(x+w/2)},{F(y+h/2+8)} L{F(x)},{F(y+h/2)} Z" '
            f'fill="#fbf8ef" stroke="{INK}" stroke-width="3"/>'
            + "".join(f'<path d="M{F(x+s*8)},{F(y-h/2+14+i*11)} L{F(x+s*(w/2-8))},{F(y-h/2+20+i*11)}" stroke="#9aa6b3" '
                      f'stroke-width="2.5"/>' for s in (-1, 1) for i in range(4))
            + f'<path d="M{F(x)},{F(y-h/2)} L{F(x)},{F(y+h/2)}" stroke="#7a6a50" stroke-width="3"/>')


def _sheet(x, y, red_seal=False):
    s = (f'<rect x="{F(x-34)}" y="{F(y-46)}" width="68" height="88" rx="2" fill="#ffffff" stroke="{INK}" stroke-width="3"/>'
         + "".join(f'<path d="M{F(x-24)},{F(y-30+i*13)} L{F(x+24)},{F(y-30+i*13)}" stroke="#9aa6b3" stroke-width="2.5"/>'
                   for i in range(5)))
    if red_seal:
        s += f'<circle cx="{F(x+18)}" cy="{F(y+28)}" r="9" fill="none" stroke="#d03a2f" stroke-width="3"/>'
    return s


def _box(x, y):
    return (f'<rect x="{F(x-76)}" y="{F(y-46)}" width="152" height="96" rx="4" fill="#c9a46a" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{F(x-76)},{F(y-28)} L{F(x+76)},{F(y-28)}" stroke="#8a6a3a" stroke-width="3"/>'
            f'<rect x="{F(x-18)}" y="{F(y-46)}" width="36" height="96" fill="#d9b87e" opacity="0.7"/>'
            f'<rect x="{F(x+20)}" y="{F(y-4)}" width="44" height="28" fill="#ffffff" stroke="#8a6a3a" stroke-width="2"/>')


def _clipboard(x, y):
    return (f'<rect x="{F(x-36)}" y="{F(y-54)}" width="72" height="96" rx="5" fill="#8a5a3a" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="{F(x-28)}" y="{F(y-44)}" width="56" height="80" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'
            f'<rect x="{F(x-14)}" y="{F(y-60)}" width="28" height="12" rx="3" fill="#bfc5cc" stroke="{INK}" stroke-width="2"/>'
            + "".join(f'<path d="M{F(x-20)},{F(y-28+i*14)} l6,6 l10,-12" stroke="#2f8f4e" stroke-width="3" fill="none"/>'
                      for i in range(3)))


def _bag(x, y):
    return (f'<path d="M{F(x-16)},{F(y+4)} q16,-26 32,0" stroke="{INK}" stroke-width="5" fill="none"/>'
            f'<rect x="{F(x-46)}" y="{F(y+4)}" width="92" height="66" rx="8" fill="#2b2320" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="{F(x-6)}" y="{F(y+20)}" width="12" height="10" fill="#c9a24a"/>')


def _bag_hug(x, y):
    return (f'<path d="M{F(x-18)},{F(y-34)} q18,-24 36,0" stroke="{INK}" stroke-width="5" fill="none"/>'
            f'<rect x="{F(x-62)}" y="{F(y-34)}" width="124" height="74" rx="9" fill="#2b2320" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{F(x-62)},{F(y-12)} L{F(x+62)},{F(y-12)}" stroke="#4a3d36" stroke-width="3"/>'
            f'<rect x="{F(x-7)}" y="{F(y-18)}" width="14" height="12" fill="#c9a24a"/>')


def _pointer(x, y):
    return f'<path d="M{F(x+30)},{F(y-6)} L{F(x+170)},{F(y-90)}" stroke="#4a3a2a" stroke-width="6" stroke-linecap="round"/>'


def _podium():
    return (f'<path d="M-110,-250 L110,-250 L90,0 L-90,0 Z" fill="#6b4a3a" stroke="{INK}" stroke-width="5"/>'
            '<rect x="-120" y="-262" width="240" height="26" rx="4" fill="#7e5a46" stroke="#1d1d1f" stroke-width="4"/>'
            '<rect x="-40" y="-200" width="80" height="80" rx="40" fill="#e9dcc0" stroke="#1d1d1f" stroke-width="3"/>'
            f'<path d="M30,-262 L50,-320" stroke="{INK}" stroke-width="5"/><ellipse cx="52" cy="-326" rx="9" ry="12" fill="#333"/>')


def _desk(kind, accent):
    top = DESK_TOP
    p = [f'<rect x="-190" y="{top}" width="380" height="24" rx="4" fill="#b08a62" stroke="{INK}" stroke-width="5"/>',
         f'<rect x="-176" y="{top+24}" width="352" height="{-top-24}" fill="#8f6c4a" stroke="{INK}" stroke-width="5"/>',
         f'<path d="M-176,{top+90} L176,{top+90}" stroke="#6f5236" stroke-width="3"/>'
         f'<rect x="-30" y="{top+40}" width="60" height="10" rx="5" fill="#6f5236"/>']
    if kind == "study":
        # sách mở nằm trên bàn (nhìn chéo từ trên xuống)
        p.append(f'<path d="M-130,{top+2} L-20,{top+2} L-6,{top-30} L-104,{top-30} Z" fill="#fbf8ef" stroke="{INK}" stroke-width="3"/>'
                 f'<path d="M-20,{top+2} L90,{top+2} L66,{top-30} L-6,{top-30} Z" fill="#fbf8ef" stroke="{INK}" stroke-width="3"/>'
                 + "".join(f'<path d="M{-110+i*4},{top-22+i*7} l70,0 M{-4+i*4},{top-22+i*7} l60,0" stroke="#9aa6b3" stroke-width="2.5"/>'
                           for i in range(3)))
        p.append(f'<rect x="110" y="{top-30}" width="60" height="28" fill="#3c6fb0" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="114" y="{top-46}" width="54" height="16" fill="#c0392b" stroke="{INK}" stroke-width="3"/>')
        p.append(f'<path d="M30,{top-6} L64,{top-34}" stroke="#2b2b2b" stroke-width="6" stroke-linecap="round"/>')
    elif kind == "desk":
        for i, (x, h, col) in enumerate(((-150, 70, "#e9e2cf"), (-110, 46, "#d8e4f0"), (130, 90, "#f1e6c8"))):
            for k in range(h // 14):
                p.append(f'<rect x="{x-30}" y="{top-10-k*10}" width="64" height="10" fill="{col}" stroke="#8d877a" stroke-width="1.5"/>')
        p.append(f'<path d="M-50,{top+2} L50,{top+2} L40,{top-26} L-40,{top-26} Z" fill="#ffffff" stroke="{INK}" stroke-width="3"/>'
                 + "".join(f'<path d="M{-34+i*3},{top-18+i*7} l64,0" stroke="#9aa6b3" stroke-width="2.5"/>' for i in range(3)))
        p.append(f'<path d="M30,{top-6} L60,{top-40}" stroke="#2b2b2b" stroke-width="6" stroke-linecap="round"/>')
    elif kind == "type":
        # máy tính xách tay nhìn từ phía người ngồi: chỉ thấy bàn phím và mép màn hình
        p.append(f'<path d="M-80,{top-2} L80,{top-2} L64,{top-30} L-64,{top-30} Z" fill="#5a606c" stroke="{INK}" stroke-width="4"/>'
                 + "".join(f'<path d="M{-56+i*16},{top-12} l10,0" stroke="#c9ced6" stroke-width="4"/>' for i in range(8))
                 + f'<path d="M-64,{top-30} L64,{top-30}" stroke="#9fd0ff" stroke-width="6"/>')
        p.append(f'<rect x="120" y="{top-46}" width="40" height="44" rx="6" fill="white" stroke="{INK}" stroke-width="3"/>')
    return "".join(p)


def _chair_back(accent):
    y = DESK_TOP - 135
    return (f'<rect x="-96" y="{y}" width="192" height="170" rx="30" fill="#2b2f38" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="-74" y="{y+16}" width="148" height="130" rx="22" fill="#3a404c"/>')


# ------------------------------------------------------------------ vẽ
def _draw_zk(name, act, style, gesture, face, turn, mouth_open, blink, fx, walk_phase, bob):
    c = _variant(name, style)
    svg = _with_outfit(c, lambda: _draw_zk_inner(name, c, act, gesture, face, turn, mouth_open, blink, fx, walk_phase, bob))
    hat = _fire_helmet if c.get("fhelmet") else _helmet if c.get("helmet") else _white_helmet if c.get("whelmet") else _police_cap if c.get("cap") else None
    if hat:   # mũ vẽ sau cùng, trong cùng hệ toạ độ với đầu (lật/ngồi/nhún theo)
        hy = -int(330 * c["height"]) - c["head"][1] + 10
        dy = SEAT_FIG_DY if act in SEATED else 0
        hel = hat(c, hy)
        if gesture == "bow" and act not in SEATED:   # cúi chào: mũ theo đầu (cùng phép biến đổi với chars.draw)
            hel = f'<g transform="translate(0,78) rotate(13 0 {hy})">{hel}</g>'
        hel = f'<g transform="translate(0,{F(bob + dy)})">{hel}</g>'
        if turn < 0 and act not in SEATED:
            hel = f'<g transform="scale(-1,1)">{hel}</g>'
        svg = svg + hel
    return svg


def _draw_zk_inner(name, c, act, gesture, face, turn, mouth_open, blink, fx, walk_phase, bob):
    t = max(-1.0, min(1.0, turn))
    tt = abs(t)
    flip = t < 0
    if act in SEATED:
        tt = 0.0   # ngồi bàn: nhìn thẳng ra trước, không quay người
        # cử chỉ điện thoại vẫn hiện khi ngồi (tel/phone: tay cầm máy, giữ đạo cụ); còn lại hai tay đặt trên bàn
        arm, keep = (gesture, True) if gesture in ("tel", "phone", "cup") else ("zk_desk", False)
        fig, hy = _with_cast(name, c, lambda: _figure(c, face, 0.0, arm, mouth_open, blink, fx, 0, keep))
        inner = (_chair_back(c["accent"]) + f'<g transform="translate(0,{SEAT_FIG_DY})">{fig}</g>' + _desk(act, c["accent"]))
        flip = False
    elif gesture and gesture != "talk" and act not in ("podium", "box"):
        def g():
            return _orig_draw(name, face=face, turn=turn, pose=gesture, mouth_open=mouth_open, blink=blink,
                              fx=fx, walk_phase=walk_phase, bob=0)
        return f'<g transform="translate(0,{F(bob)})">' + _with_cast(name, c, g) + '</g>'
    else:
        arm = ARM_OF.get(act, "idle")
        if gesture == "talk" and act in ("stand", "bag"):
            arm = "talk"
        fig, hy = _with_cast(name, c, lambda: _figure(c, face, tt, arm, mouth_open, blink, fx, walk_phase))
        (lx, ly), (rx, ry) = _with_cast(name, c, lambda: _hands(c, arm))
        mx, my = (lx + rx) / 2, (ly + ry) / 2
        prop = ""
        if act == "book":
            prop = _open_book(mx, my - 4, 120)
        elif act == "document":
            prop = _sheet(mx, my + 2, True)
        elif act == "box":
            prop = _box(mx, my + 2)
        elif act == "clipboard":
            prop = _clipboard(rx - 6, ry - 20)
        elif act == "bag":   # ôm cặp trước ngực (đứng chờ, đi đường): cặp nằm trên hộp phụ đề
            prop = _bag_hug(mx, my)
        elif act == "present":
            prop = _pointer(rx, ry)
        elif act == "clap":
            prop = (f'<path d="M{F(mx-34)},{F(my-40)} l-12,-12 M{F(mx)},{F(my-48)} l0,-16 M{F(mx+34)},{F(my-40)} l12,-12" '
                    f'stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        if act == "raise":
            sh = -int(330 * c["height"])
            sx = c["body_w"] / 2 - 8
            arm = (f'<path d="M{F(sx)},{sh+20} Q{F(sx+40)},{sh-60} {F(sx+28)},{sh-170}" stroke="{INK}" stroke-width="40" '
                   f'fill="none" stroke-linecap="round"/><path d="M{F(sx)},{sh+20} Q{F(sx+40)},{sh-60} {F(sx+28)},{sh-170}" '
                   f'stroke="{c["suit"]}" stroke-width="30" fill="none" stroke-linecap="round"/>'
                   f'<circle cx="{F(sx+28)}" cy="{sh-176}" r="17" fill="{c.get("glove", SKIN)}" stroke="{INK}" stroke-width="{SW}"/>')
            fig, _ = _with_cast(name, c, lambda: _figure(c, face, tt, "idle", mouth_open, blink, fx, walk_phase))
            prop = arm
        inner = fig + prop
        if act == "podium":
            inner = fig + _podium()
            flip = False
    g = f'<g transform="translate(0,{F(bob)})">{inner}</g>'
    return f'<g transform="scale(-1,1)">{g}</g>' if flip else g


def draw(name, face="normal", turn=0.0, pose="idle", mouth_open=0.0, blink=False, fx=(), walk_phase=0.0, bob=0.0):
    if not (isinstance(pose, str) and pose.startswith("zk_")):
        return _orig_draw(name, face=face, turn=turn, pose=pose, mouth_open=mouth_open, blink=blink,
                          fx=fx, walk_phase=walk_phase, bob=bob)
    gesture = None
    if pose.startswith("zk_g:"):
        gesture, _, pose = pose[5:].partition("|")
    act, _, style = pose[3:].partition("|")
    if act not in ACTS:
        act = "stand"
    return _draw_zk(name, act, style or "base", gesture, face, turn, mouth_open, blink, fx, walk_phase, bob)


_c.draw = draw
