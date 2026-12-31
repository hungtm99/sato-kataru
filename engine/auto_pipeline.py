# -*- coding: utf-8 -*-
"""Quy trình tự động: tập đã DUYỆT -> render -> đóng gói -> tải lên YouTube hẹn giờ (28/12/2026).

Task Scheduler chạy tệp này mỗi giờ (cài bằng setup_auto.bat). Mỗi lần chạy:
  1. Đọc series/auto_queue.json. Không có việc thì thoát ngay (không mở VOICEVOX).
  2. Tập có "status": "approved" -> mở VOICEVOX nếu cần -> lint -> giọng -> render -> pack -> qa -> shorts
     -> "rendered". Lỗi ở bước nào thì ghi "failed" + tên bước, KHÔNG thử lại vòng lặp (Claude/bạn sửa rồi đặt lại "approved").
  3. Tập "rendered" -> tải video dài lên (Riêng tư + giờ công khai publish_at), ảnh bìa, danh sách phát
     -> tải các Short (giờ trong shorts_at, mô tả có link tập chính) -> "uploaded".
     publish_at đã qua hoặc còn dưới 30 phút -> dời sang ngày trống kế tiếp.
     QA chưa đạt -> tải lên Riêng tư, KHÔNG hẹn giờ, "status": "hold". "kind": "short" = Short độc lập (由来).
     Có lỗi bất kỳ -> thoát mã 1 để GitHub báo đỏ + gửi email.
"status": "test" = chỉ render thử, không tải lên (để kiểm tra máy chủ).
Nhật ký: build/auto/<tập>.log, tóm tắt: build/auto/status.md.

Người duyệt chỉ cần: duyệt chủ đề + kịch bản trong chat; Claude ghi tập vào auto_queue.json với "status": "approved".
"""
import json, os, subprocess, sys, time, urllib.request
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
QUEUE = os.path.join(ROOT, "series", "auto_queue.json")
OUT = os.path.join(ROOT, "build", "auto")
LOCK = os.path.join(OUT, "lock")
PY = sys.executable
STEPS = [("lint", ["engine/lint.py"]), ("giong", ["engine/review_audio.py"]), ("nhip", ["engine/timing_audit.py"]), ("render", ["engine/render_retry.py"]),
         ("am_luong", ["engine/fix_audio.py"]), ("pack", ["engine/pack.py"]), ("qa", ["engine/qa.py"]), ("shorts", ["engine/shorts.py"])]
# Short độc lập (由来): cùng engine, xuất clip dọc bằng xclip.py
STEPS_SHORT = [("lint", ["engine/lint.py"]), ("render", ["engine/render_retry.py"]), ("am_luong", ["engine/fix_audio.py"]),
               ("doc", ["engine/xclip.py"])]
ERRORS = []          # có lỗi -> thoát mã 1 -> GitHub báo đỏ và gửi email


def now():
    return datetime.now(timezone.utc)


def log(ep, msg):
    os.makedirs(OUT, exist_ok=True)
    line = f"[{datetime.now():%Y-%m-%d %H:%M}] {msg}"
    print(line, flush=True)
    with open(os.path.join(OUT, f"{ep}.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def load():
    if not os.path.exists(QUEUE):
        return {"jobs": []}
    return json.load(open(QUEUE, encoding="utf-8"))


def save(q):
    tmp = QUEUE + ".tmp"
    json.dump(q, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace(tmp, QUEUE)
    L = ["# Trạng thái tự động", f"Cập nhật: {datetime.now():%Y-%m-%d %H:%M}", "",
         "| Tập | Trạng thái | Giờ công khai | Video | Ghi chú |", "|---|---|---|---|---|"]
    for j in q["jobs"]:
        vid = f"https://youtu.be/{j['main_id']}" if j.get("main_id") else ""
        L.append(f"| {j['ep']} | {j.get('status')} | {j.get('publish_at','')} | {vid} | {j.get('note','')} |")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "status.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def voicevox_up():
    try:
        urllib.request.urlopen("http://127.0.0.1:50021/version", timeout=3)
        return True
    except Exception:
        return False


def start_voicevox():
    if voicevox_up():
        return True
    exe = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "VOICEVOX", "VOICEVOX.exe")
    if os.path.exists(exe):
        subprocess.Popen([exe], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        for _ in range(36):
            time.sleep(5)
            if voicevox_up():
                return True
    return False


def run_step(ep, name, script):
    log(ep, f"bước {name}…")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    env["PYTHONUNBUFFERED"] = "1"
    with open(os.path.join(OUT, f"{ep}.log"), "a", encoding="utf-8") as f:
        p = subprocess.Popen([PY, "-u"] + script + [ep], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             env=env, text=True, encoding="utf-8", errors="replace", bufsize=1)
        for line in p.stdout:          # ghi song song ra nhật ký và màn hình (xem trực tiếp ở tab Actions)
            f.write(line); f.flush()
            print("    " + line.rstrip(), flush=True)
        p.wait()
    return p.returncode == 0


def _fail(q, j, note):
    j["status"] = "failed"; j["note"] = note
    ERRORS.append(f"{j['ep']}: {note}"); log(j["ep"], note); save(q)


def render(q, j):
    ep, short = j["ep"], j.get("kind") == "short"
    if not start_voicevox():
        j["note"] = "VOICEVOX chưa chạy được, sẽ thử lại lần sau"; log(ep, j["note"]); ERRORS.append(j["note"]); return
    j["status"] = "rendering"; j.pop("qa", None); save(q)
    for name, script in (STEPS_SHORT if short else STEPS):
        ok = run_step(ep, name, script)
        if ok:
            continue
        if name == "qa":                       # QA trượt: KHÔNG hẹn giờ, giữ Riêng tư chờ người duyệt
            j["qa"] = "chưa đạt"; ERRORS.append(f"{ep}: QA chưa đạt")
        elif name == "shorts":                 # thiếu Short không chặn video dài, nhưng phải báo
            ERRORS.append(f"{ep}: lỗi cắt Short")
        else:
            _fail(q, j, f"lỗi ở bước {name} (xem build/auto/{ep}.log)"); return
    j["status"] = "rendered"; j["note"] = ""; log(ep, "render xong"); save(q)


def recheck(q, j):
    """Đóng gói và QA lại bản đã render (sau khi sửa lỗi ở bước pack/qa), không render lại. QA vẫn chạy đủ và vẫn có quyền giữ tập."""
    import glob
    ep = j["ep"]
    if not glob.glob(os.path.join(ROOT, "series", "episodes", ep + "*", "output", "*_1080p.mp4")):
        log(ep, "không còn video trong bộ nhớ đệm, render lại"); j["status"] = "approved"; render(q, j)
        j["rechecked"] = j["status"] == "rendered"; save(q); return
    j.pop("qa", None)
    if not run_step(ep, "pack", ["engine/pack.py"]):
        _fail(q, j, "lỗi ở bước pack"); return
    if not run_step(ep, "qa", ["engine/qa.py"]):
        j["qa"] = "chưa đạt"; ERRORS.append(f"{ep}: QA chưa đạt")
    j["status"], j["note"], j["rechecked"] = "rendered", "", True
    save(q)


def _has_keys():
    sec = os.path.join(ROOT, "secrets")
    return all(os.path.exists(os.path.join(sec, f)) and os.path.getsize(os.path.join(sec, f)) > 10
               for f in ("client_secret.json", "yt_upload_token.json"))


def _shift_if_late(q, j):
    """Không kịp giờ thì dời sang ngày trống kế tiếp (không trùng ngày với video cùng loại). Short cắt dời theo."""
    at = j.get("publish_at")
    if not at or datetime.fromisoformat(at) >= now() + timedelta(minutes=30):
        return
    kind = j.get("kind", "long")
    busy = {o["publish_at"][:10] for o in q["jobs"] if o is not j and o.get("publish_at") and o.get("kind", "long") == kind}
    t0 = t = datetime.fromisoformat(at)
    while t < now() + timedelta(minutes=30) or t.strftime("%Y-%m-%d") in busy:
        t += timedelta(days=1)
    j["publish_at"] = t.isoformat(timespec="minutes")
    j["shorts_at"] = [(datetime.fromisoformat(a) + (t - t0)).isoformat(timespec="minutes") for a in j.get("shorts_at", [])]
    log(j["ep"], f"không kịp giờ cũ, dời sang {j['publish_at']}")


def _latest_long(q):
    """Tập dài mới nhất đã (hoặc sắp) công khai trước giờ này -> link trong mô tả Short 由来."""
    c = [o for o in q["jobs"] if o.get("kind", "long") == "long" and o.get("main_id") and o["status"] == "uploaded"
         and datetime.fromisoformat(o["publish_at"]) <= now()]
    if not c:
        return None
    o = max(c, key=lambda x: x["publish_at"])
    import yt_upload as U
    return json.load(open(os.path.join(U.ep_dir(o["ep"]), "meta.json"), encoding="utf-8"))["title"], o["main_id"]


def upload(q, j):
    ep, short = j["ep"], j.get("kind") == "short"
    if not _has_keys():
        j["note"] = "đã render, chờ khoá YouTube (Secrets) để đăng"; log(ep, j["note"]); save(q); return
    import glob
    if not glob.glob(os.path.join(ROOT, "series", "episodes", ep + "*", "output", "*_x.mp4" if short else "*_1080p.mp4")):
        j["status"] = "approved"; j["note"] = "mất video đã render, render lại"; log(ep, j["note"]); save(q); return
    import yt_upload as U
    hold = j.get("qa") == "chưa đạt" and not j.get("qa_ok")
    if not j.get("main_id"):
        _shift_if_late(q, j)
    at = None if hold else j["publish_at"]
    def got(v):
        j["main_id"] = v; save(q)
    U.IGNORE.update(j.get("replace_ids", []))      # bản cũ cùng tiêu đề: không coi là "đã có trên kênh"
    try:
        if not j.get("main_id"):
            if short:
                U.do_yurai(ep, at, on_id=got, promo=_latest_long(q))
            else:
                U.do_main(ep, at, on_id=got)
            log(ep, f"video: https://youtu.be/{j['main_id']} ({'RIÊNG TƯ, chờ duyệt vì QA chưa đạt' if hold else 'hẹn ' + at})")
        elif j.get("qa_ok"):                  # bạn đã cho qua tập bị giữ: hẹn giờ cho video đang Riêng tư
            _shift_if_late(q, j)
            import yt_ops
            log(ep, "cho đăng tập bị giữ: " + yt_ops.set_status(j["main_id"], "private", j["publish_at"]))
        elif j.get("rechecked") and not hold and datetime.fromisoformat(j["publish_at"]) > now():
            import yt_ops                     # QA lại đã đạt: hẹn giờ cho bản đang giữ Riêng tư (tập đã công khai có giờ ở quá khứ nên không vào đây)
            log(ep, "QA lại đạt, hẹn giờ: " + yt_ops.set_status(j["main_id"], "private", j["publish_at"]))
        if j.get("shorts_at") and not hold and len(j.get("short_ids", [])) < len(j["shorts_at"]):
            def got_s(i, v):
                j.setdefault("short_ids", []).append(v); save(q)
            U.do_shorts(ep, j["main_id"], j["shorts_at"], done=j.get("short_ids"), on_id=got_s)
            log(ep, "Short: " + ", ".join(f"https://youtu.be/{v}" for v in j.get("short_ids", [])))
    except (SystemExit, Exception) as e:
        _fail(q, j, f"lỗi tải lên: {str(e)[:200]}"); return
    if not hold:
        retire(q, j)
    j["status"] = "hold" if hold else "uploaded"
    j["note"] = "QA chưa đạt: video đang Riêng tư, xem rồi quyết" if hold else ""
    save(q)


def retire(q, j):
    """Bản mới đã lên đủ -> huỷ giờ đăng bản cũ (giữ Riêng tư, KHÔNG xoá). Không đụng video đã công khai."""
    left = []
    for v in j.get("replace_ids", []):
        try:
            import yt_ops
            log(j["ep"], f"bản cũ {v}: " + yt_ops.unschedule(v))
            j.setdefault("old_ids", []).append(v)
        except (SystemExit, Exception) as e:
            left.append(v); ERRORS.append(f"{j['ep']}: chưa huỷ được giờ đăng bản cũ {v}: {str(e)[:120]}")
    j["replace_ids"] = left
    save(q)


def clean_done(q):
    """Xoá video + khung hình của tập đã đăng để bộ nhớ đệm GitHub (10 GB) không đầy."""
    import glob, shutil
    for j in q["jobs"]:
        if j.get("status") == "uploaded":
            for d in glob.glob(os.path.join(ROOT, "series", "episodes", j["ep"] + "*", "output")):
                shutil.rmtree(d, ignore_errors=True)
    for f in glob.glob(os.path.join(ROOT, "build", "cache", "*.mp4")):
        if time.time() - os.path.getmtime(f) > 4 * 86400:
            os.remove(f)


def main():
    q = load()
    for j in q["jobs"]:                      # lần chạy trước bị dừng giữa chừng -> làm lại
        if j.get("status") == "rendering":
            j["status"] = "approved"
    todo = [j for j in q["jobs"] if j.get("status") in ("approved", "rendered", "test", "recheck")]
    if not todo:
        return
    todo.sort(key=lambda j: j.get("publish_at") or "9")      # gần giờ đăng làm trước
    os.makedirs(OUT, exist_ok=True)
    clean_done(q)
    if os.path.exists(LOCK) and time.time() - os.path.getmtime(LOCK) < 6 * 3600:
        print("Đang có một lần chạy khác."); return
    open(LOCK, "w").write(str(os.getpid()))
    try:
        sys.path.insert(0, HERE)
        for j in todo:
            if j["status"] == "test":            # chỉ render thử, không đăng
                j["status"] = "approved"; render(q, j)
                if j["status"] == "rendered":
                    j["status"] = "tested"; j["note"] = "render thử xong (không đăng); video ở tab Actions"; save(q)
                continue
            if j["status"] == "recheck":
                recheck(q, j)
            if j["status"] == "approved":
                render(q, j)
            if j["status"] == "rendered":
                upload(q, j)
    finally:
        os.remove(LOCK)
    if ERRORS:
        print("CÓ LỖI:\n  " + "\n  ".join(ERRORS)); sys.exit(1)


if __name__ == "__main__":
    main()
