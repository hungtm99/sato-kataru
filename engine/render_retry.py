"""Chạy render.py và tự CHẠY LẠI khi máy hết RAM (11/12/2026).

Cách dùng (make_episode.bat / render_episode.bat đã gọi sẵn):
    python engine/render_retry.py ep03 [các tham số như render.py]

- Chạy render.py như tiến trình con, in log ra màn hình như bình thường, đồng thời dò dấu hiệu hết RAM.
- Nếu render.py chết vì hết RAM (MemoryError, tiến trình bị Windows giết, ffmpeg chết...):
  chờ máy nhả RAM rồi chạy lại. Các cảnh đã dựng xong nằm trong build/cache nên lần sau làm tiếp
  từ cảnh đang dở, không vẽ lại từ đầu.
- Mỗi lần chạy lại giảm số tiến trình vẽ (biến SAKURA_MAX_WORKERS, scene_io.py đọc): 1/2 -> 1 -> 0 (vẽ tuần tự).
- Lỗi KHÔNG phải do RAM (VOICEVOX chưa mở, lỗi kịch bản...) thì dừng ngay, không chạy lại.
- Ghi nhật ký vào build/render_retry.log.
"""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAX_RUNS = 4                     # 1 lần đầu + 3 lần chạy lại
MEM_SIGNS = ("memoryerror", "out of memory", "cannot allocate", "bộ nhớ", "thiếu ram", "brokenprocesspool",
             "winerror 1455", "errno 12", "bad_alloc", "std::bad_alloc", "killed")
NO_RETRY_CODES = {3}             # 3 = VOICEVOX chưa chạy (render.py tự báo)


def free_mb():
    """RAM trống (MB). Tự đo, không nhập render.py để tiến trình cha nhẹ."""
    try:
        if os.name == "nt":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + \
                           [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tf", "af", "tv", "av", "ae")]
            m = MS(); m.len = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ap // 2**20
        return os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") // 2**20
    except Exception:
        return 4096


def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    try:
        os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
        with open(os.path.join(ROOT, "build", "render_retry.log"), "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def crashed(code):
    """Mã thoát bất thường của Windows/Linux khi tiến trình bị giết (không phải lỗi Python thường)."""
    return code < 0 or code > 255 or code in (137, 9)


def wait_ram(need=1500, max_wait=300):
    t0 = time.time()
    free = free_mb()
    while free < need and time.time() - t0 < max_wait:
        log(f"RAM trống {free} MB, chờ thêm (tắt bớt Chrome/ứng dụng khác sẽ nhanh hơn)...")
        time.sleep(15)
        free = free_mb()
    return free


def run_once(args, env):
    p = subprocess.Popen([sys.executable, "-u", os.path.join(HERE, "render.py"), *args], cwd=ROOT, env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    mem = False
    for line in p.stdout:
        sys.stdout.write(line); sys.stdout.flush()
        low = line.lower()
        if any(k in low for k in MEM_SIGNS):
            mem = True
    return p.wait(), mem


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit("Cách dùng: python engine/render_retry.py ep03 [--preview|--hq|--scenes 3-5]")
    env = dict(os.environ)
    caps = []
    for run in range(1, MAX_RUNS + 1):
        code, mem = run_once(args, env)
        if code == 0:
            if run > 1:
                log(f"Render xong ở lần chạy thứ {run}.")
            return 0
        if code in NO_RETRY_CODES or not (mem or crashed(code)):
            log(f"render.py dừng với mã {code}, không phải do hết RAM -> không chạy lại.")
            return code
        if run == MAX_RUNS:
            break
        # giảm số tiến trình vẽ cho lần sau
        cur = env.get("SAKURA_MAX_WORKERS")
        if cur is None:
            nxt = max(1, (os.cpu_count() or 2) // 2)
        else:
            nxt = int(cur) // 2
        env["SAKURA_MAX_WORKERS"] = str(nxt)
        caps.append(nxt)
        log(f"Hết RAM (mã {code}) ở lần chạy {run}/{MAX_RUNS}. Chờ RAM rồi chạy lại với "
            f"{'vẽ tuần tự' if nxt == 0 else f'tối đa {nxt} tiến trình vẽ'}; các cảnh đã xong được dùng lại.")
        wait_ram()
    log(f"[DỪNG] Vẫn hết RAM sau {MAX_RUNS} lần chạy. Tắt bớt ứng dụng (Chrome, game...), hoặc khởi động lại máy, "
        f"rồi chạy lại lệnh cũ: máy sẽ làm tiếp từ cảnh còn dở.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
