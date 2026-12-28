"""Xuất phụ đề tiếng Nhật (SRT) cho tập đã render, để tải lên YouTube làm CC.

    python engine\\subs.py ep03

Kết quả: series/episodes/<tập>/output/<ep>_ja.srt
Thời điểm lấy đúng theo dòng thời gian của bản render (giống shorts.py), nên không cần VOICEVOX nếu giọng đã
được lưu trong bộ nhớ. Tải lên: YouTube Studio > Phụ đề > Thêm ngôn ngữ > Tiếng Nhật > Tải tệp lên > "Có thời gian".
Phụ đề CC giúp tìm kiếm (YouTube đọc được chữ trong lời thoại) và để người xem bật tắt; phụ đề cứng trong hình vẫn giữ.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(rows):
    """rows: [(bắt đầu, kết thúc, chữ)] -> chuỗi SRT. Bỏ câu rỗng; '/' trong kịch bản thành xuống dòng."""
    out, k, prev_end = [], 0, 0.0
    for a, b, txt in rows:
        txt = (txt or "").strip()
        if not txt:
            continue
        a = max(a, prev_end)               # không để hai phụ đề chồng nhau
        b = max(b, a + 0.4)                # câu quá ngắn vẫn hiện đủ lâu để đọc
        k += 1
        out.append(f"{k}\n{_ts(a)} --> {_ts(b)}\n" + "\n".join(x.strip() for x in txt.split("/") if x.strip()) + "\n")
        prev_end = b
    return "\n".join(out)


def main(arg):
    import shorts
    from lint import ep_dir_of
    ep_dir = ep_dir_of(arg)
    ep = os.path.basename(ep_dir).split("_")[0]
    rows, _total = shorts._timeline(ep_dir, ep)
    path = os.path.join(ep_dir, "output", f"{ep}_ja.srt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(to_srt(rows))
    print(f"Xong: {path}  ({sum(1 for r in rows if (r[2] or '').strip())} dòng phụ đề)")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except SystemExit:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        print("\n[LỖI] Chụp hoặc chép đoạn chữ phía trên gửi Claude.")
        sys.exit(1)
