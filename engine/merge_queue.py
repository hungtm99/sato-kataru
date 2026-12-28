# -*- coding: utf-8 -*-
"""Gộp auto_queue.json: tập máy vừa xử lý lấy bản của máy, tập khác lấy bản mới nhất trên repo (bạn có thể duyệt lúc máy đang render)."""
import json, subprocess, sys
P = "series/auto_queue.json"
show = lambda ref: json.loads(subprocess.run(["git", "show", f"{ref}:{P}"], capture_output=True, text=True, encoding="utf-8", check=True).stdout)
base, remote, local = show(sys.argv[1]), show("origin/main"), json.load(open(sys.argv[2], encoding="utf-8"))
b = {j["ep"]: j for j in base["jobs"]}
mine = {j["ep"]: j for j in local["jobs"] if j != b.get(j["ep"])}
remote["jobs"] = [mine.pop(j["ep"], j) for j in remote["jobs"]] + list(mine.values())
json.dump(remote, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
