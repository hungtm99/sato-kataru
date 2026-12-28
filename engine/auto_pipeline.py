# -*- coding: utf-8 -*-
"""Quy trình tự động: tập đã DUYỆT -> render -> đóng gói -> tải lên YouTube hẹn giờ (28/12/2026).

Task Scheduler chạy tệp này mỗi giờ (cài bằng setup_auto.bat). Mỗi lần chạy:
  1. Đọc series/auto_queue.json. Không có việc thì thoát ngay (không mở VOICEVOX).
  2. Tập có "status": "approved" -> mở VOICEVOX nếu cần -> lint -> giọng -> render -> pack -> qa -> shorts
     -> "rendered". Lỗi ở bước nào thì ghi "failed" + tên bước, KHÔNG thử lại vòng lặp (Claude/bạn sửa rồi đặt lại "approved").
  3. Tập "rendered" -> tải video dài lên (Riêng tư + giờ công khai publish_at), ảnh bìa, danh sách phát
     -> tải các Short (giờ trong shorts_at, mô tả có link tập chính) -> "uploaded".
     Nếu publish_at đã qua hoặc còn dưới 30 phút: KHÔNG tự công khai, tải lên Riêng tư và ghi "late" để bạn quyết.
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
STEPS = [("lint", ["engine/lint.py"]), ("giong", ["engine/review_audio.py"]), ("render", ["engine/render_retry.py"]),
         ("pack", ["engine/pack.py"]), ("qa", ["engine/qa.py"]), ("shorts", ["engine/shorts.py"])]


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


def render(q, j):
    ep = j["ep"]
    if not start_voicevox():
        j["note"] = "VOICEVOX chưa chạy được, sẽ thử lại lần sau"; log(ep, j["note"]); return
    j["status"] = "rendering"; save(q)
    for name, script in STEPS:
        if name == "render" and os.environ.get("STOP_VOICEVOX_CMD"):
            # giọng đã lưu xong: tắt VOICEVOX để nhường RAM cho bước vẽ hình (máy chủ GitHub)
            subprocess.run(os.environ["STOP_VOICEVOX_CMD"], shell=True)
            log(ep, "đã tắt VOICEVOX để nhường RAM cho render")
        ok = run_step(ep, name, script)
        if not ok and name not in ("qa", "shorts"):     # qa/shorts lỗi thì vẫn đăng được video dài
            j["status"] = "failed"; j["note"] = f"lỗi ở bước {name} (xem build/auto/{ep}.log)"
            log(ep, j["note"]); save(q); return
    j["status"] = "rendered"; j["note"] = ""; log(ep, "render xong"); save(q)


def _has_keys():
    sec = os.path.join(ROOT, "secrets")
    return all(os.path.exists(os.path.join(sec, f)) and os.path.getsize(os.path.join(sec, f)) > 10
               for f in ("client_secret.json", "yt_upload_token.json"))


def _shift_if_late(j):
    """Không kịp giờ thì dời sang ngày hôm sau cùng giờ (Short dời theo)."""
    at = j.get("publish_at")
    if not at:
        return False
    moved = False
    while datetime.fromisoformat(at) < now() + timedelta(minutes=30):
        at = (datetime.fromisoformat(at) + timedelta(days=1)).isoformat(timespec="minutes"); moved = True
    if moved:
        days = (datetime.fromisoformat(at) - datetime.fromisoformat(j["publish_at"])).days
        j["publish_at"] = at
        j["shorts_at"] = [(datetime.fromisoformat(a) + timedelta(days=days)).isoformat(timespec="minutes")
                          for a in j.get("shorts_at", [])]
        log(j["ep"], f"không kịp giờ cũ, dời sang {at}")
    return moved


def upload(q, j):
    ep = j["ep"]
    if not _has_keys():
        j["note"] = "đã render, chờ khoá YouTube (Secrets) để đăng"; log(ep, j["note"]); save(q); return
    import glob
    if not glob.glob(os.path.join(ROOT, "series", "episodes", ep + "*", "output", "*_1080p.mp4")):
        j["status"] = "approved"; j["note"] = "mất video đã render, render lại"; log(ep, j["note"]); save(q); return
    import yt_upload as U
    _shift_if_late(j)
    at = j.get("publish_at")
    late = (not at) or datetime.fromisoformat(at) < now() + timedelta(minutes=30)
    try:
        if not j.get("main_id"):
            j["main_id"] = U.do_main(ep, None if late else at)
            save(q)
            log(ep, f"video dài: https://youtu.be/{j['main_id']} ({'RIÊNG TƯ, chưa hẹn giờ' if late else 'hẹn ' + at})")
        if j.get("shorts_at") and not j.get("short_ids") and not late:
            ats = [a for a in j["shorts_at"] if datetime.fromisoformat(a) > now() + timedelta(minutes=30)]
            if ats:
                j["short_ids"] = U.do_shorts(ep, j["main_id"], ats)
                log(ep, "Short: " + ", ".join(f"https://youtu.be/{v}" for v in j["short_ids"]))
    except SystemExit as e:
        j["status"] = "failed"; j["note"] = f"lỗi tải lên: {str(e)[:200]}"; log(ep, j["note"]); save(q); return
    j["status"] = "late" if late else "uploaded"
    j["note"] = "giờ công khai đã qua: video để Riêng tư, cần chọn giờ mới" if late else ""
    save(q)


def main():
    q = load()
    for j in q["jobs"]:                      # lần chạy trước bị dừng giữa chừng -> làm lại
        if j.get("status") == "rendering":
            j["status"] = "approved"
    todo = [j for j in q["jobs"] if j.get("status") in ("approved", "rendered", "test")]
    if not todo:
        return
    os.makedirs(OUT, exist_ok=True)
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
            if j["status"] == "approved":
                render(q, j)
            if j["status"] == "rendered":
                upload(q, j)
    finally:
        os.remove(LOCK)


if __name__ == "__main__":
    main()
