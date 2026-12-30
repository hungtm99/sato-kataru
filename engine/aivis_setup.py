# -*- coding: utf-8 -*-
"""Chờ AivisSpeech Engine sẵn sàng rồi cài các giọng ghi trong voices.json ("aivis_models"). Chạy trên GitHub Actions."""
import os, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voices as V


def main():
    for i in range(180):                       # lần đầu engine tự tải mô hình ngôn ngữ (~650 MB)
        try:
            urllib.request.urlopen(V._aivis_url() + "/version", timeout=5); break
        except Exception:
            time.sleep(5)
    else:
        print("AivisSpeech không lên"); return 1
    have = {s["name"] for s in V.aivis_speakers()}
    for name, uid in V.cfg()["aivis_models"].items():
        if name in have:
            continue
        body = urllib.parse.urlencode({"url": f"https://api.aivis-project.com/v1/aivm-models/{uid}/download?model_type=AIVMX"}).encode()
        for k in range(3):
            try:
                urllib.request.urlopen(urllib.request.Request(V._aivis_url() + "/aivm_models/install", data=body, method="POST"), timeout=900)
                print("đã cài", name, flush=True); break
            except Exception as e:
                print("cài lỗi", name, e, getattr(e, "read", lambda: b"")()[:300], flush=True); time.sleep(10)
    V._AIVIS = None
    now = {s["name"]: [t["name"] for t in s["styles"]] for s in V.aivis_speakers()}
    print(now)
    miss = [n for n in V.cfg()["aivis_models"] if n not in now]
    if miss:
        print("THIẾU GIỌNG:", miss); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
