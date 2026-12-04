"""探测剩余 vivo/iQOO 机型的官方参数页，输出可解析清单。

slug 规则：优先用库里已记录的 param 链接；否则由机型名推导（去空格、去 + 号、
长续航版/至尊版等后缀转小写拼接），逐个试。
"""
from __future__ import annotations
import json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

def text_of(url):
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=25) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", body)

def slugs(name: str):
    n = name.replace("vivo", "").replace("iQOO", "").strip()
    base = re.sub(r"[^0-9A-Za-z\u4e00-\u9fa5]", "", n).lower()
    out = [base]
    # 中文后缀处理：长续航版/至尊版/竞速版 等
    for suf, rep in [("长续航版", "changxuhang"), ("至尊版", "zhizun"), ("竞速版", "jingsu")]:
        if n.endswith(suf):
            out.append(re.sub(r"[^0-9A-Za-z\u4e00-\u9fa5]", "", n[: -len(suf)]).lower() + rep)
    return list(dict.fromkeys(out))

def main():
    phones = json.loads(DB.read_text(encoding="utf-8"))
    done = {p["id"] for p in phones if p.get("auditStatus") in ("verified", "verified_press_price")}
    cands = [p for p in phones if p["id"] not in done and p["brand"] in ("vivo", "iQOO")]
    result = {}
    for p in cands:
        urls = []
        src = p.get("source") or ""
        if "/vivo/param/" in src:
            urls.append(src)
        for s in slugs(p["name"]):
            urls.append(f"https://www.vivo.com.cn/vivo/param/{s}")
        hit = None
        for u in dict.fromkeys(urls):
            try:
                t = text_of(u)
            except Exception:
                continue
            if "建议零售价" in t and "上市时间" in t:
                hit = u
                break
        if hit:
            result[p["id"]] = hit
            print("OK  ", p["name"], "→", hit)
        else:
            print("MISS", p["name"])
    out = ROOT / "data" / "vivo_param_map.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n命中 {len(result)} / {len(cands)}，写入 {out}")

if __name__ == "__main__":
    sys.exit(main())
