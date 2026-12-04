"""探测并解析剩余华为机型的官方规格页（只解析，不写库）。

华为规格页是服务端直出，但没有价格与上市日期；本脚本只负责把硬件八项抽出来，
解析不出的记明原因，供后续决定用不用媒体价补价格。
"""
from __future__ import annotations
import json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
OUT = ROOT / "data" / "huawei_spec_map.json"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

def text_of(url):
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", body).strip()

def grab(pat, t, g=1):
    m = re.search(pat, t, re.I)
    return re.sub(r"\s+", " ", m.group(g)).strip() if m else None

def parse(t):
    d = {}
    d["size"] = grab(r"尺寸\s*([0-9.]+)\s*英寸", t)
    d["res"] = grab(r"分辨率\s*(?:FHD\+|FHD|HD\+|HD|QHD\+|QHD|WQHD\+|WQHD)?\s*([0-9]{3,4}\s*[×x]\s*[0-9]{3,4})", t)
    d["type"] = grab(r"类型\s*(OLED|AMOLED|LCD)", t)
    seg = t[t.find("屏幕"): t.find("屏幕") + 600] if "屏幕" in t else ""
    hz = re.search(r"([0-9]{1,3})\s*(?:-\s*[0-9]{1,3}\s*)?Hz", seg)
    d["hz"] = hz.group(0).replace(" ", "") if hz else None
    d["chip"] = grab(r"处理器\s*(麒麟[0-9A-Za-z]+|骁龙[0-9A-Za-z ]{1,20})", t)
    d["ram"] = grab(r"运行内存（RAM）\s*(.+?)\s*机身内存", t)
    d["rom"] = grab(r"机身内存（ROM）\s*(.+?)\s*后置摄像头", t)
    d["rear"] = grab(r"后置摄像头\s+([\s\S]{10,240}?)\s*(?:后置摄像头变焦|后置摄像头对焦|前置摄像头)", t)
    d["front"] = grab(r"前置摄像头\s*([0-9]{3,4}\s*万像素[^。]{0,40})", t)
    d["bat"] = grab(r"电池\s*([0-9]{4,5})\s*mAh（典型值）", t) or grab(r"([0-9]{4,5})\s*mAh（典型值）", t)
    d["wire"] = grab(r"最大超级快充\s*([0-9]{2,3})\s*W", t) or grab(r"([0-9]{2,3})\s*W\s*华为有线超级快充", t)
    d["wireless"] = grab(r"([0-9]{2,3})\s*W\s*华为无线超级快充", t)
    d["wt"] = grab(r"重量\s*约?\s*([0-9.]{3,5})\s*g", t)
    return d

def candidates(p):
    urls = []
    src = p.get("source") or ""
    m = re.search(r"consumer\.huawei\.com/cn/phones/([a-z0-9-]+)", src)
    if m:
        slug = m.group(1)
        urls += [f"https://consumer.huawei.com/cn/phones/{slug}/specs/"]
    base = re.sub(r"[^0-9a-z]", "", p["name"].replace("HUAWEI", "").lower())
    urls.append(f"https://consumer.huawei.com/cn/phones/{base}/specs/")
    return list(dict.fromkeys(urls))

def main():
    phones = json.loads(DB.read_text(encoding="utf-8"))
    done = {p["id"] for p in phones if p.get("auditStatus") in ("verified", "verified_press_price")}
    hw = [p for p in phones if p["id"] not in done and p["brand"] == "Huawei"]
    out, miss = {}, []
    for p in hw:
        hit, parsed = None, None
        for u in candidates(p):
            try:
                t = text_of(u)
            except Exception:
                continue
            if not re.search(r"(规格参数|参数规格)", t[:100]):
                continue
            if re.sub(r"[^0-9a-z]", "", p["name"].replace("HUAWEI", "").lower()) not in re.sub(r"[^0-9a-z]", "", t[:80].lower()):
                continue
            d = parse(t)
            missed = [k for k, v in d.items() if not v]
            if len(missed) <= 2:
                hit, parsed = u, d
                parsed["_missing"] = missed
                break
            hit, parsed = u, d
        if hit and parsed:
            out[p["id"]] = {"url": hit, "name": p["name"], "price": p.get("priceCN"), "parsed": parsed}
        else:
            miss.append((p["name"], "无可用规格页"))
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"华为剩余 {len(hw)}；可解析 {len(out)}；失败 {len(miss)}")
    for pid, v in out.items():
        print(f"  OK  {v['name']:<26} 缺={v['parsed'].get('_missing', [])}")
    for n, why in miss:
        print(f"  --  {n:<26} {why}")

if __name__ == "__main__":
    sys.exit(main())
