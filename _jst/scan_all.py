"""扫全量手机列表页，产出 pid+标题清单（jsonl，可断点续跑）。"""
import io, json, os, re, sys, time
sys.path.insert(0, 'scripts')
from zol_crawl import get

BASE = "https://detail.zol.com.cn/cell_phone_index/"
OUT = "_jst/all_models.jsonl"
start = int(sys.argv[1]) if len(sys.argv) > 1 else 1
end = int(sys.argv[2]) if len(sys.argv) > 2 else 400

done = set()
if os.path.exists(OUT):
    for ln in io.open(OUT, encoding="utf-8"):
        try:
            done.add(json.loads(ln)["pid"])
        except Exception:
            pass
print("已抓", len(done), flush=True)

f = io.open(OUT, "a", encoding="utf-8")
empty_streak = 0
for p in range(start, end + 1):
    pat = "subcate57_list_1.html" if p == 1 else f"subcate57_0_list_1_0_1_2_0_{p}.html"
    h = get(BASE + pat)
    rows = re.findall(r'<h3><a href="/cell_phone/index(\d+)\.shtml" title="([^"]+)"', h)
    if not rows:
        empty_streak += 1
        print(f"page {p}: 空 ({len(h)} bytes) streak={empty_streak}", flush=True)
        if empty_streak >= 3:
            print("连续 3 页空，停止", flush=True)
            break
        time.sleep(1.2)
        continue
    empty_streak = 0
    new = 0
    for pid, title in rows:
        if pid in done:
            continue
        done.add(pid)
        new += 1
        f.write(json.dumps({"pid": pid, "raw": title}, ensure_ascii=False) + "\n")
    f.flush()
    print(f"page {p}: {len(rows)} 条，新增 {new}，累计 {len(done)}", flush=True)
    time.sleep(0.25)
f.close()
print("TOTAL", len(done), flush=True)
