# -*- coding: utf-8 -*-
"""Duyệt từ điện thoại: issue tiêu đề "duyet: s05_shirobai z39_x" do CHỦ repo mở -> pending thành approved (28/12/2026).

"bo: <mã>" = bỏ tập đó. Tập đang "hold" (QA chưa đạt) mà duyệt -> cho đăng. Đọc tiêu đề từ biến môi trường TITLE.
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "series", "auto_queue.json")
t = os.environ.get("TITLE", "").strip()
m = re.fullmatch(r"(duyet|bo):\s*([a-z0-9_, ]+)", t)
if not m:
    sys.exit("Tiêu đề không đúng mẫu 'duyet: <mã tập>'")
act, eps = m.group(1), re.split(r"[ ,]+", m.group(2).strip())
q = json.load(open(Q, encoding="utf-8"))
out = []
for ep in eps:
    j = next((x for x in q["jobs"] if x["ep"] == ep), None)
    if not j:
        out.append(f"{ep}: không có trong hàng chờ")
    elif act == "bo" and j["status"] in ("pending", "approved", "hold", "failed"):
        j["status"] = "skipped"; out.append(f"{ep}: đã bỏ")
    elif act == "duyet" and j["status"] in ("pending", "failed", "skipped"):
        j["status"] = "approved"; j["note"] = ""; out.append(f"{ep}: đã duyệt, máy chủ bắt đầu render, đăng {j['publish_at'][:16]}")
    elif act == "duyet" and j["status"] == "hold":
        j["status"] = "rendered"; j["qa_ok"] = True; out.append(f"{ep}: cho đăng dù QA chưa đạt")
    else:
        out.append(f"{ep}: đang ở trạng thái {j['status']}, không đổi")
json.dump(q, open(Q, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open("/tmp/reply.md", "w", encoding="utf-8").write("\n".join("- " + x for x in out))
print("\n".join(out))
