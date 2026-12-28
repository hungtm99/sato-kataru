"""Dựng phần HÌNH của một cảnh và đẩy thẳng vào ffmpeg — bản chịu được máy ít RAM.

Tách khỏi render.py để sửa ở đây KHÔNG làm thay đổi dấu vân tay cache hình
(cache chỉ phụ thuộc code vẽ: chars.py, backgrounds.py và phần vẽ trong render.py).
Khi Windows giết tiến trình vẽ vì thiếu RAM: giảm số tiến trình, cuối cùng vẽ ngay trong
tiến trình chính (chậm hơn nhưng không chết), không bao giờ dừng cả lượt render.
Từ 11/12/2026: chờ RAM trước mỗi cảnh, thử lại cả khi lỗi MemoryError/ffmpeg chết, nhớ mức giảm tiến trình
cho các cảnh sau; nếu cả tiến trình Python chết thì engine/render_retry.py chạy lại và làm tiếp từ bộ đệm.

Nâng cấp 6/12/2026 (đều tắt mặc định, không đổi kết quả nếu không bật):
  - Ghi thời gian từng cảnh vào build/render_timing.csv (luôn bật, chỉ ghi thêm).
  - SAKURA_TWOS=1 : "vẽ theo hai" — chỉ vẽ khung chẵn rồi dùng lại cho khung lẻ (24 khung/giây giữ nguyên
    nhưng chỉ tốn công vẽ 12 hình/giây). Nhanh gần gấp đôi; cảnh lia camera nhanh có thể thấy hơi giật,
    nên so thử một cảnh trước khi dùng cho tập chính. Bộ đệm cảnh KHÔNG phân biệt có/không "theo hai":
    thử xong muốn quay lại chất lượng đầy đủ thì xoá build/cache/v2_*.mp4 của các cảnh đã vẽ theo hai.
  - SAKURA_NVENC=1 : mã hoá bằng GPU NVIDIA (h264_nvenc) nếu máy có, không thì tự dùng libx264.
    Lưu ý: cảnh trong bộ đệm mã hoá bằng bộ mã khác nhau có thể không ghép liền mạch; chỉ bật khi
    render lại cả tập.
"""
import csv, gc, os, subprocess, time
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
import render as R

_NVENC = None

# Cơ chế thử lại khi hết RAM (11/12/2026):
#  - _CAP: số tiến trình vẽ tối đa sau lần thiếu RAM gần nhất, giữ cho các cảnh sau (không quay lại số cũ rồi chết tiếp).
#    Bắt đầu từ biến môi trường SAKURA_MAX_WORKERS (render_retry.py đặt khi chạy lại), 0 = vẽ tuần tự.
#  - Trước mỗi cảnh: nếu RAM trống quá ít thì chờ (tối đa ~3 phút) cho máy nhả RAM.
#  - Lỗi bộ nhớ (MemoryError, tiến trình con bị giết, ffmpeg chết giữa chừng): dựng lại CHÍNH cảnh đó,
#    giảm tiến trình; khi đã vẽ tuần tự thì chờ RAM rồi thử lại, tối đa MAX_SCENE_RETRY lần.
_ENV_CAP = os.environ.get("SAKURA_MAX_WORKERS", "").strip()
_CAP = int(_ENV_CAP) if _ENV_CAP.isdigit() else None
MIN_FREE_MB = 700          # dưới mức này thì chờ trước khi vẽ
MAX_SCENE_RETRY = 4


def _wait_for_ram(need_mb=MIN_FREE_MB, max_wait=180):
    """Chờ tới khi RAM trống >= need_mb (hoặc hết max_wait giây). Trả về RAM trống cuối cùng."""
    gc.collect()
    free = R._free_ram_mb()
    if free >= need_mb:
        return free
    print(f"    (RAM trống chỉ còn {free} MB, chờ máy nhả RAM tối đa {max_wait} giây... "
          f"tắt bớt Chrome/ứng dụng khác sẽ nhanh hơn)", flush=True)
    t0 = time.time()
    while time.time() - t0 < max_wait:
        time.sleep(10)
        gc.collect()
        free = R._free_ram_mb()
        if free >= need_mb:
            break
    print(f"    (RAM trống hiện tại {free} MB, tiếp tục)", flush=True)
    return free


def _is_mem_error(e):
    if isinstance(e, (MemoryError, BrokenProcessPool, BrokenPipeError)):
        return True
    t = str(e).lower()
    return any(k in t for k in ("memory", "bộ nhớ", "cannot allocate", "errno 12", "winerror 1455", "ffmpeg lỗi"))


def _kill(enc):
    try:
        enc.kill(); enc.wait(timeout=10)
    except Exception:
        pass


def _env(name):
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "on")


def _nvenc_ok():
    """Có h264_nvenc dùng được không (thử mã hoá thật 1 khung, kết quả nhớ lại)."""
    global _NVENC
    if _NVENC is None:
        try:
            r = subprocess.run([R.FFMPEG, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                                "color=c=black:s=256x256:d=0.1", "-frames:v", "1", "-c:v", "h264_nvenc",
                                "-f", "null", "-"], capture_output=True, timeout=20)
            _NVENC = r.returncode == 0
        except Exception:
            _NVENC = False
    return _NVENC


def fade_in_seconds(script):
    """Chuyển cảnh (7/12/2026): mờ dần từ đen ở đầu cảnh (không đổi số khung nên tiếng không lệch).
    Cảnh mở tập: không mờ. Cảnh nhảy thời gian (dòng đầu là !caption): 0,4 giây. Cảnh khác: 0,2 giây.
    Chỉ có tác dụng khi cảnh được vẽ mới; cảnh dùng lại từ bộ đệm giữ nguyên như cũ."""
    if script.get("chapter") == "オープニング":
        return 0.0
    first = (script.get("lines") or [{}])[0]
    return 0.4 if first.get("caption") else 0.2


def _encoder(out, w, h, q, low_ram, nvenc=False, fade_in=0.0):
    if nvenc:
        vcodec = ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-b:v", "0"]
    else:
        vcodec = ["-c:v", "libx264", "-preset", q["preset"], "-crf", q["crf"],
                  *(["-tune", q["tune"]] if q["tune"] else []),
                  *(["-threads", "2", "-x264-params", "rc-lookahead=10"] if low_ram else [])]
    return subprocess.Popen([R.FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                             "-s", f"{w}x{h}", "-framerate", str(q["fps"]), "-i", "-",
                             *(["-vf", f"fade=t=in:st=0:d={fade_in}"] if fade_in > 0 else []),
                             *vcodec,
                             "-g", str(q["fps"] * 2), "-bf", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                             "-color_primaries", "bt709", "-color_trc", "bt709", "-an", out + ".tmp.mp4"],
                            stdin=subprocess.PIPE)


def _log_timing(out, n, secs, workers, twos, nvenc):
    """Thêm một dòng vào build/render_timing.csv: cảnh nào, bao nhiêu khung, mất bao lâu."""
    try:
        d = os.path.join(R.ROOT, "build")
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "render_timing.csv")
        new = not os.path.exists(p)
        with open(p, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["time", "scene_file", "frames", "seconds", "ms_per_frame", "workers", "twos", "nvenc"])
            w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), os.path.basename(out), n, f"{secs:.1f}",
                        f"{1000 * secs / max(1, n):.0f}", workers, int(twos), int(nvenc)])
    except Exception:
        pass   # ghi nhật ký không bao giờ được làm hỏng lượt render


def render_scene_safe(script, out, quality="final", timeline=None):
    t_start = time.time()
    q = R.QUALITY[quality]
    lines, total, _ = timeline or R.build_timeline(script)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    n = R.scene_frames(total, quality)
    w, h = int(R.W * q["scale"]), int(R.H * q["scale"])
    global _CAP
    _wait_for_ram()
    workers = R._workers()
    if _CAP is not None:
        workers = min(workers, _CAP)
    twos = _env("SAKURA_TWOS") and q["fps"] >= 24   # bản nháp 12 khung/giây không cần nhân đôi
    nvenc = _env("SAKURA_NVENC") and _nvenc_ok()
    step = 2 if twos else 1
    fade_in = fade_in_seconds(script)
    tries = 0
    while True:
        enc = _encoder(out, w, h, q, low_ram=(workers == 0), nvenc=nvenc, fade_in=fade_in)
        try:
            if workers == 0:
                R._init(script, lines, q)
                for i in range(0, n, step):
                    buf = R._render(i)
                    for _ in range(min(step, n - i)):
                        enc.stdin.write(buf)
            else:
                with ProcessPoolExecutor(max_workers=workers, initializer=R._init, initargs=(script, lines, q)) as ex:
                    pend, nxt, ahead = deque(), 0, workers * 2
                    while nxt < n or pend:
                        while nxt < n and len(pend) < ahead:
                            pend.append((nxt, ex.submit(R._render, nxt))); nxt += step
                        i, fut = pend.popleft()
                        buf = fut.result()
                        for _ in range(min(step, n - i)):
                            enc.stdin.write(buf)
            enc.stdin.close()
            if enc.wait() != 0:
                raise RuntimeError("ffmpeg lỗi khi mã hoá cảnh")
            break
        except Exception as e:
            _kill(enc)
            try:
                os.remove(out + ".tmp.mp4")
            except OSError:
                pass
            if not _is_mem_error(e):
                raise
            tries += 1
            if tries > MAX_SCENE_RETRY:
                print(f"    [DỪNG] cảnh vẫn thiếu RAM sau {MAX_SCENE_RETRY} lần thử. Các cảnh đã xong vẫn nằm trong "
                      f"bộ đệm; tắt bớt ứng dụng rồi chạy lại, máy sẽ làm tiếp từ cảnh này.", flush=True)
                raise
            R._G.clear()   # bỏ dữ liệu cảnh đang giữ trong tiến trình chính để nhả RAM
            if workers > 0:
                workers //= 2
            _CAP = workers if _CAP is None else min(_CAP, workers)
            print(f"    (thiếu RAM: {type(e).__name__}) -> thử lại lần {tries}/{MAX_SCENE_RETRY}, "
                  f"{'vẽ tuần tự trong tiến trình chính' if workers == 0 else f'{workers} tiến trình'}", flush=True)
            _wait_for_ram(MIN_FREE_MB if workers == 0 else 1200, max_wait=60 * tries)
    os.replace(out + ".tmp.mp4", out)
    _log_timing(out, n, time.time() - t_start, workers, twos, nvenc)
    return n
