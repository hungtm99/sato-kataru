"""Đạo diễn tự động: đọc kịch bản rút gọn (.sk) và sinh toàn bộ chỉ đạo dựng.

Người viết (AI hoặc bạn) chỉ cần: NGƯỜI NÓI + CẢM XÚC + LỜI THOẠI.
Camera, rung, hiệu ứng manga, phản ứng người nghe theo tính cách, cảnh hai
người, nhịp cận/trung cảnh... do quy tắc trong file này quyết định.

CÚ PHÁP .sk  (mỗi dòng một lệnh, '#' đầu dòng là ghi chú)

  @scene <bối cảnh> [day|night] <tên>:<x> ... [| tên chương]
        mở cảnh mới. x từ 250 đến 1030. '| 章名' tạo mốc chương YouTube.
  !bgm <tension|sad|calm|mystery|comedy|triumph|none>   đổi nhạc nền từ đây
  !caption <chữ>               chữ thời gian/địa điểm (1,6 giây)
  !se <âm> [wide] [shake] [speed]   nhịp không lời có hiệu ứng âm thanh
  !pause [giây]                khoảng lặng, giữ nguyên khung
  !react <tên> <cảm xúc> [close]    cận mặt phản ứng không lời (1,4 giây)
  !show line <người gửi>|<tin nhắn>              màn hình LINE
  !show props <file>|<tác giả>|<ngày tạo>|<người sửa>   thuộc tính file
  !show doc <tiêu đề>|<mục 1>|<mục 2>...         giấy tờ có dấu 承認
  !show photo <chú thích>                         ảnh hồi tưởng (có 手帳/機械 trong chú thích thì vẽ sổ/máy)
  !show post <tên tài khoản>|<nội dung>|<ghi chú>  bài nháp mạng xã hội chung chung
  !title <dòng 1>|<dòng 2>|<dòng 3>               khung tiêu đề
  !enter <tên> [left|right]    nhân vật bước vào khung (cần khai báo <tên>:<x>~ trong @scene)
  !exit <tên> [left|right]     nhân vật bỏ đi ra khỏi khung

  Trong @scene, thêm '~' sau vị trí (山本:860~) nghĩa là lúc đầu chưa có mặt, chờ !enter.

  <tên> [từ khoá...] [>tên_khác cảm_xúc]: <lời thoại>     '/' trong lời = xuống dòng
  N [cảm xúc]: <lời dẫn>

Từ khoá trên dòng thoại (đều không bắt buộc):
  cảm xúc : normal angry shock sad fake_sad smirk worry happy deadpan
  tư thế  : point arms_crossed stand
  giọng   : whisper call           (call = giọng qua điện thoại, người nói không xuất hiện; phone = cử chỉ cầm điện thoại)
  camera  : wide close two ots shake speed vignette push flash   (ots = góc qua vai)
  cử chỉ  : point explain fist hand_chest head_scratch bow phone cup shrug hips facepalm arms_crossed beer oolong
            bottle envelope tel (tel = áp điện thoại lên tai khi đang gọi)
            (không ghi thì đạo diễn tự chọn)
  tiếng lòng: lời thoại bọc trong （…） -> hiện chữ to trên nền tím, không đọc phụ đề thường
  hướng   : to=<tên> (nói với ai; không ghi thì đoán từ người nói trước) | front (nhìn thẳng)
  hiệu ứng: +sweat +blush +shadow_lines +anger_mark +red_face +tears
  âm thanh: se=<tên âm>
"""
import random


# Chữ trên biển hiệu của backgrounds_zukan.py (render.py đọc file này để chuẩn bị nét chữ):
# ZK_SIGN_TEXT = "社長室 合同企業説明会 最終面接 営業成績表 受付 RECEPTION 米大手証券 破綻 平均株価 急落 速報
#   世界の株式市場が大幅安 番 水 食料 毛布 非常口 第79回 定時株主総会 新社長 就任のごあいさつ 全社員集会 中期経営計画 FAX 1996 事業本部 15F
#   試験中 選抜試験 会場 面接会場 3月 Привет А Б В Г Д 今月の売上 打ち上げ 生中継"  (s03_uchu)
#   法廷 録画中 捜査会議  (s04_kenji)
#   訓練コース 交番 管内地図 今月の目標 警察学校 全国大会  (s05_shirobai)
#   のぼり 東京 285 km/h 減速中 3:50 21:40 乗務行路表 標準時計 安全 第一 まもなく 東京  (s06_shinkansen)
#   消防署 出動 消防学校 うどん処 つけうどん かけうどん おにぎり 手当  (s07_shobo)


ZK_ACTS = {"stand", "book", "study", "desk", "type", "document", "box", "clipboard", "bag",
           "handshake", "present", "podium", "raise", "clap"}


def _zk_version():
    import hashlib, os
    h = hashlib.sha1()
    for name in ("backgrounds_zukan.py", "chars_zukan.py"):
        try:
            h.update(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), "rb").read())
        except OSError:
            h.update(b"none")
    return h.hexdigest()[:10]
import re

ALIASES = {
    "佐藤": "sato", "健太": "sato",
    "権田": "gonda", "部長": "gonda",
    "黒川": "kurokawa", "蓮司": "kurokawa",
    "白石": "shiraishi", "ひより": "shiraishi",
    "鬼頭": "kito", "雅子": "kito",
    "N": "N",
}
FACES = {"normal", "angry", "shock", "sad", "fake_sad", "smirk", "worry", "happy", "deadpan"}
POSES = {"arms_crossed", "stand"}   # point là cử chỉ theo từng câu, không giữ cả cảnh
CAMS = {"wide", "close", "two", "ots", "shake", "speed", "vignette", "push", "flash"}
GESTURES = {"point", "explain", "fist", "hand_chest", "head_scratch", "bow", "phone", "cup", "shrug", "hips", "facepalm", "arms_crossed", "hold", "beer", "oolong", "bottle", "envelope", "tel"}

# nhân vật toàn thân: zoom nhẹ hơn để vẫn thấy tay/cử chỉ
ZOOM = {"normal": 1.25, "happy": 1.3, "worry": 1.4, "sad": 1.45, "fake_sad": 1.4, "deadpan": 1.3,
        "angry": 1.5, "shock": 1.6, "smirk": 1.7}
REACT = {"angry": "worry"}
PERSONA_REACT = {   # ai không run sợ khi bị quát, mỗi người phản ứng theo tính cách
    "kurokawa": {"angry": "smirk", "sad": "smirk"},     # hả hê khi người khác bị mắng
    "shiraishi": {"angry": "deadpan", "shock": "deadpan", "happy": "deadpan"},
    "kito": {"angry": "smirk", "shock": "smirk"},        # bà chị chỉ cười khẩy
    "gonda": {"angry": "angry", "sad": "normal"},
}


def who(name):
    if name in ALIASES:
        return ALIASES[name]
    if name in ALIASES.values():
        return name
    raise ValueError(f"Không biết nhân vật '{name}'. Thêm vào ALIASES trong director.py")


def parse(text, seed="ep"):
    rng = random.Random(seed)
    scenes, cur = [], None
    st = {}

    def reset():
        st.update(closeups=0, last_focus=None, speed_cd=0, recent=[], bgm=st.get("bgm", "tension"))

    reset()

    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            if line.startswith("@scene"):
                head, _, chapter = line.partition("|")
                parts = head.split()[1:]
                bgname = parts[0]
                time = parts[1] if len(parts) > 1 and ":" not in parts[1] else "day"
                cast, present = {}, {}
                for p in parts[1:]:
                    if ":" in p:
                        n, x = p.split(":")
                        hidden = x.endswith("~")
                        x = int(x.rstrip("~"))
                        cast[who(n)] = {"x": x, "pose": "stand"}
                        if not hidden:
                            present[who(n)] = x
                cur = {"background": bgname, "time": time, "cast": cast, "lines": [],
                       "chapter": chapter.strip() or None}
                st["zk_act"] = {}
                if bgname.startswith("zk_"):   # nền riêng seri 出世図鑑: sửa file nền -> chỉ các cảnh này vẽ lại
                    cur["bg_ver"] = _zk_version()
                scenes.append(cur)
                reset()
                st["pos"] = present
                # ngẫu nhiên riêng cho từng cảnh: sửa một cảnh không làm đổi góc máy các cảnh khác
                rng = random.Random(f"{seed}:{len(scenes)}:{bgname}")
                continue
            if cur is None:
                raise ValueError("Cần một dòng @scene trước lời thoại đầu tiên")
            item = _command(line, cur, st, rng) if line.startswith("!") else _dialogue(line, cur, st, rng)
            if item:
                item.pop("_zk_act", None)
                if st.get("narr_light"):   # seri 出世図鑑: tư thế hành động + trang phục cho cả cảnh
                    for n in cur["cast"]:
                        a_, s_ = st.get("zk_act", {}).get(n), st.get("zk_style", {}).get(n)
                        keep = item.get("poses", {}).get(n)
                        if (a_ or s_ or n == "sato") and not (keep and not str(keep).startswith("zk_")):
                            item.setdefault("poses", {})[n] = f"zk_{a_ or 'stand'}|{s_ or 'base'}"
                item.setdefault("pos", dict(st["pos"]))
                item.setdefault("look", _default_look(st, item))
                cur["lines"].append(item)
                for n in item.pop("_leave", []):
                    st["pos"].pop(n, None)
        except Exception as e:
            raise ValueError(f"Dòng {lineno}: {raw}\n  -> {e}") from None
    return scenes


def _default_look(st, item):
    """Ai nhìn ai: người nghe nhìn người nói; còn lại giữ hướng cũ, một mình thì nhìn thẳng."""
    pos = st["pos"]
    look = dict(st.get("look", {}))
    if len(pos) <= 1:
        look = {n: "front" for n in pos}
    for n in list(look):
        if n not in pos:
            look.pop(n)
    for n in pos:
        look.setdefault(n, _nearest(pos, n) or "front")
    st["look"] = look
    return dict(look)


def _nearest(pos, n):
    others = [o for o in pos if o != n]
    return min(others, key=lambda o: abs(pos[o] - pos[n])) if others else None


def _focus_default(cur, st):
    return st["last_focus"] if st["last_focus"] in cur["cast"] else "wide"


def _command(line, cur, st, rng):
    cmd, _, rest = line[1:].partition(" ")
    rest = rest.strip()
    base = {"bgm": st["bgm"]}
    if cmd == "bgm":
        st["bgm"] = rest or "none"
        return None
    if cmd in ("act", "style"):   # seri 出世図鑑: !act 佐藤 desk / !style 佐藤 rookie (giữ tới khi đổi)
        n, _, v = rest.partition(" ")
        v = v.strip()
        if cmd == "act" and v not in ZK_ACTS:
            raise ValueError(f"Hành động không rõ: {v} (có: {', '.join(sorted(ZK_ACTS))})")
        st.setdefault("zk_" + cmd, {})[who(n)] = v
        return None
    if cmd == "narration":   # 8/12/2026: "!narration light" = video toàn lời kể (seri 出世図鑑), không tối màn hình
        st["narr_light"] = rest.strip() in ("light", "on")
        return None
    if cmd == "title":
        return {**base, "title_card": rest.split("|"), "duration": 3.5}
    if cmd == "caption":
        return {**base, "caption": rest, "duration": 1.6, "camera": {"focus": "wide"}}
    if cmd == "pause":
        sec = float(rest) if rest else 1.0
        return {**base, "duration": sec, "camera": {"focus": _focus_default(cur, st), "zoom": 1.45}}
    if cmd == "react":
        w = rest.split()
        n = who(w[0]); face = w[1] if len(w) > 1 else "shock"
        fx = {"shock": ["sweat", "shadow_lines"], "sad": ["tears"] if "tears" in w else []}.get(face, [])
        if st.get("last_spk") in st["pos"] and st["last_spk"] != n:
            st.setdefault("look", {})[n] = st["last_spk"]
        st["last_focus"] = n
        st["react_focus"] = n
        st.setdefault("held", set()).add(n)   # giữ biểu cảm của cú react cho tới khi người đó nói
        z = ZOOM.get(face, 1.5) + (0.35 if "close" in w else 0.15)
        return {**base, "duration": 1.4, "faces": {n: face}, "fx": {n: fx},
                "camera": {"focus": n, "zoom": z, "slow_push": 0.1},
                "se_list": ["heartbeat"] if face == "shock" else []}
    if cmd in ("enter", "exit"):
        w = rest.split()
        n = who(w[0])
        x = cur["cast"][n]["x"]
        side = w[1] if len(w) > 1 else ("left" if x < 640 else "right")
        off = -220 if side == "left" else 1500
        mv = [off, x] if cmd == "enter" else [x, off]
        pos = dict(st["pos"]); pos[n] = x
        item = {**base, "duration": 1.1, "move": {n: mv}, "pos": pos,
                "camera": {"focus": "wide"}, "se_list": ["door"] if cmd == "exit" else []}
        if cmd == "enter":
            st["pos"][n] = x
        else:
            item["_leave"] = [n]
        return item
    if cmd == "se":
        w = rest.split()
        item = {**base, "se": w[0], "duration": 1.2,
                "camera": {"focus": "wide" if "wide" in w or not st["last_focus"] else st["last_focus"],
                           "shake": 1.0 if "shake" in w else 0}}
        if "speed" in w:
            item["effect"] = "speed_lines"
        return item
    if cmd == "show":
        kind, _, arg = rest.partition(" ")
        args = arg.split("|") if arg else []
        dur = {"line": 3.2, "props": 4.5, "doc": 4.0 + 0.6 * max(0, len(args) - 1), "photo": 3.8,
               "post": 4.5}.get(kind, 3.0)
        se = {"line": ["line_notify"], "props": ["whoosh"], "doc": ["paper"], "photo": ["whoosh"],
              "post": ["line_notify"]}.get(kind, [])
        return {**base, "show": {"kind": kind, "args": args}, "duration": dur, "se_list": se,
                "camera": {"focus": _focus_default(cur, st)}}
    raise ValueError(f"Lệnh không rõ: !{cmd}")


def _dialogue(line, cur, st, rng):
    m = re.match(r"^(.+?)[:：]\s*(.*)$", line)
    if not m:
        raise ValueError("Thiếu dấu ':' giữa người nói và lời thoại")
    head, body = m.group(1).split(), m.group(2).replace("/", "\n")
    spk = who(head[0])
    item = {"speaker": spk, "text": body, "faces": {}, "poses": {}, "fx": {}, "bgm": st["bgm"], "se_list": []}
    face, cam, fx = None, set(), []
    words, i = head[1:], 0
    while i < len(words):
        w = words[i]
        if w.startswith(">") and i + 1 < len(words):
            item["faces"][who(w[1:])] = words[i + 1]; i += 2; continue
        if w in FACES: face = w
        elif w in ZK_ACTS and st.get("narr_light"): item["_zk_act"] = w
        elif w in POSES: item["poses"][spk] = w
        elif w == "whisper": item["whisper"] = True
        elif w == "call": item["phone"] = True     # giọng qua điện thoại (người nói không xuất hiện)
        elif w in CAMS: cam.add(w)
        elif w.startswith("+"): fx.append(w[1:])
        elif w.startswith("se="): item["se_list"].append(w[3:])
        elif w in GESTURES: item["gesture"] = {spk: w}
        elif w.startswith("to="): item["_to"] = who(w[3:])
        elif w == "front": item["_to"] = "front"
        i += 1

    # ---- lời dẫn
    if spk == "N" and st.get("narr_light"):
        # Chế độ toàn lời kể: phụ đề thường, không tối màn hình; mặt/cử chỉ dành cho "diễn viên"
        # (người đầu tiên ghi bằng >Tên, nếu không có thì 佐藤, nếu không có thì người đầu tiên của cảnh).
        item["effect"] = "narration_light"
        q = next((n for n in item["faces"] if n != "N"), None)      # câu trong 「」 thuộc về người đầu tiên ghi bằng >Tên
        if q and q != "sato" and "「" in item["text"]:
            item["quote_by"], item["quote_face"] = q, item["faces"][q]
        actor = next((n for n in item["faces"] if n in cur["cast"]), None) or \
            ("sato" if "sato" in cur["cast"] else next(iter(cur["cast"]), None))
        g = item.pop("gesture", None)
        if actor and item.get("_zk_act"):
            st.setdefault("zk_act", {})[actor] = item["_zk_act"]
        if actor:
            if face:
                item["faces"][actor] = face
            if g:
                item["gesture"] = {actor: list(g.values())[0]}
            pz = item.get("poses", {}).pop("N", None)   # 12/12: tư thế (vd arms_crossed) ghi cho >Tên thì gán cho người đó
            if pz and actor != "sato":                  # (佐藤 giữ hệ hành động zk_ của seri)
                item["poses"][actor] = pz
            # góc máy: wide (toàn cảnh) | close (cận mặt) | two (hai người: diễn viên + người thứ 2 ghi bằng >Tên
            # hoặc người gần nhất) | ots (qua vai người kia nhìn vào diễn viên) | mặc định: trung cảnh
            others = [n for n in item["faces"] if n != actor and n in cur["cast"]] or \
                [n for n in cur["cast"] if n != actor]
            partner = min(others, key=lambda o: abs(cur["cast"][o]["x"] - cur["cast"][actor]["x"])) if others else None
            if "wide" in cam:
                item["camera"] = {"focus": "wide"}
            elif "two" in cam and partner:
                item["camera"] = {"focus": f"two:{actor}:{partner}", "zoom": 1.35}
            elif "ots" in cam and partner:
                item["camera"] = {"focus": actor, "zoom": 1.5, "ots": partner}
            else:
                item["camera"] = {"focus": actor, "zoom": 1.75 if "close" in cam else 1.3}
            item["camera"]["slow_push"] = 0.25 if "push" in cam else 0.1
            if "shake" in cam:
                item["camera"]["shake"] = 1.0
            if partner and (item["camera"].get("ots") or "two" in cam):
                look = st.setdefault("look", {})
                look[actor], look[partner] = partner, actor
        return item
    if spk == "N":
        item["effect"] = "narration_dark"
        # lời dẫn giữ máy quay của cú !react ngay trước (nếu có), không mặc định cận 佐藤
        bowed = st.get("last_bow")
        if bowed in cur["cast"]:   # 「部長が頭を下げる…」: giữ nguyên cú cúi đầu trong lúc lời dẫn
            item["gesture"] = {bowed: "bow"}
            item["camera"] = {"focus": bowed, "zoom": 1.5, "slow_push": 0.08}
            return item
        prev_react = st.get("react_focus")
        focus = prev_react if prev_react in cur["cast"] else ("sato" if "sato" in cur["cast"] else _focus_default(cur, st))
        item["camera"] = {"focus": focus, "zoom": 1.5, "slow_push": 0.12}
        if face and "sato" in cur["cast"]:
            item["faces"].setdefault("sato", face)
        return item

    face = face or "normal"
    item["faces"][spk] = face

    # ---- người nói không xuất hiện (điện thoại, giọng ngoài khung)
    if spk not in cur["cast"]:
        listener = next((n for n in item["faces"] if n in cur["cast"]), None) or \
            (st["last_focus"] if st["last_focus"] in cur["cast"] else next(iter(cur["cast"]), "wide"))
        item["camera"] = {"focus": listener, "zoom": 1.5, "slow_push": 0.08}
        if listener in st["pos"]:
            st.setdefault("look", {})[listener] = "front"     # đang nghe điện thoại
        return item

    # ---- hướng nhìn: người nói quay về người mình nói với, người nghe quay về người nói
    pos = st["pos"]
    to = item.pop("_to", None)
    if to is None:
        to = next((n for n in item["faces"] if n != spk and n in pos), None)
    if to is None and st.get("last_spk") == spk and st.get("look", {}).get(spk) in pos:
        to = st["look"][spk]          # nói tiếp: vẫn nói với người cũ
    if to is None and st.get("last_spk") in pos and st["last_spk"] != spk:
        to = st["last_spk"]
    if to is None:
        to = _nearest(pos, spk) or "front"
    look = st.setdefault("look", {})
    look[spk] = to if (to == "front" or to in pos) else "front"
    for o in pos:
        if o != spk:
            look[o] = spk
    st["last_spk"] = spk

    # ---- cử chỉ tay tự động theo cảm xúc và lời thoại
    if "gesture" not in item and "point" not in item["poses"].values():
        excl = body.count("！") + body.count("!")
        if any(k in body for k in ("すみません", "申し訳", "ありがとうございます", "お願いします", "失礼いたします")):
            g = "bow"
        elif face == "angry" and excl:
            g = rng.choice(["fist", "point", None])
        elif face in ("sad", "fake_sad") and rng.random() < 0.35:
            g = "hand_chest"
        elif face == "worry" and any(k in body for k in ("えっと", "あの", "その")):
            g = "head_scratch"
        elif face in ("normal", "happy") and len(body) >= 22 and rng.random() < 0.5:
            g = "explain"
        else:
            g = None
        if g:
            item["gesture"] = {spk: g}
    elif "point" in item["poses"].values():
        item["gesture"] = {spk: "point"}

    # ---- quy tắc tự động theo cảm xúc
    exclaim = body.count("！") + body.count("!")
    if face == "angry":
        fx += ["anger_mark"] + (["red_face"] if exclaim else [])
        if exclaim:
            cam.add("shake")
        if exclaim >= 2 and st["speed_cd"] == 0:
            cam.add("speed")
    if face == "shock":
        fx += ["sweat", "shadow_lines"]
    if face == "smirk" and item.get("whisper"):
        cam |= {"vignette", "push"}
    item["fx"][spk] = sorted(set(fx))

    react = REACT.get(face)
    if react:
        for other in cur["cast"]:
            if other != spk and other not in item["faces"] and other not in st.get("held", set()) and rng.random() < 0.7:
                r = PERSONA_REACT.get(other, {}).get(face, react)
                item["faces"][other] = r
                if r == "worry":
                    item["fx"].setdefault(other, ["sweat"])

    # ---- camera
    st["recent"] = (st["recent"] + [spk])[-4:]
    pair = sorted(set(st["recent"][-3:]))
    two_shot = ("two" in cam) or (len(st["recent"]) >= 3 and len(pair) == 2 and
                                  face in ("normal", "happy", "worry") and rng.random() < 0.45)
    if "wide" in cam:
        camera = {"focus": "wide"}; st["closeups"] = 0
    elif two_shot and len(pair) == 2 and all(p in cur["cast"] for p in pair):
        camera = {"focus": f"two:{pair[0]}:{pair[1]}", "zoom": round(1.15 + rng.uniform(-0.04, 0.04), 2)}
        st["closeups"] = 0
    else:
        z = ZOOM.get(face, 1.4) + (0.3 if "close" in cam else 0)
        if st["closeups"] >= 4 and face in ("normal", "happy", "worry"):
            z = 1.1; st["closeups"] = 0           # lùi ra trung cảnh cho đỡ nhàm
        else:
            st["closeups"] += 1
        if st["last_focus"] == spk:
            z += 0.12                             # cùng người nói liên tiếp: nhích vào
        camera = {"focus": spk, "zoom": round(z + rng.uniform(-0.05, 0.05), 2)}
    addressee = look.get(spk)
    if camera.get("focus") == spk and addressee in pos and (
            "ots" in cam):
        camera["ots"] = addressee
        camera["zoom"] = max(camera.get("zoom", 1.4), 1.45)
    if "shake" in cam:
        camera["shake"] = 0.6 if "speed" in cam else 0.35
    if "push" in cam:
        camera["slow_push"] = 0.2
    item["camera"] = camera
    if "speed" in cam:
        item["effect"] = "speed_lines"; st["speed_cd"] = 4
    else:
        st["speed_cd"] = max(0, st["speed_cd"] - 1)
        if "vignette" in cam:
            item["effect"] = "dark_vignette"
        elif "flash" in cam:
            item["effect"] = "flash"
    st["last_focus"] = spk
    st["react_focus"] = None
    st.setdefault("held", set()).discard(spk)
    st["last_bow"] = spk if (item.get("gesture") or {}).get(spk) == "bow" else None
    return item
