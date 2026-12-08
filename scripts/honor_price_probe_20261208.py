#!/usr/bin/env python3
"""荣耀剩余机型：specs 页解析 + 发布稿正文取起售价（先 dry-run）。

价格来源逻辑（发布稿正文，不是标题）：
  荣耀官网每篇发布稿都会写「其中，荣耀Magic6提供12+256GB…售价 4399元起；荣耀Magic6 Pro提供…」
  所以用「型号名 + 其后 80 字内出现 售价X元起」来定位本机起售价。
  **正文若写「国补价 / 到手价」一律不收**（如 700 系列、600 系列）。

先跑 dry-run：只打印每台匹配到的文章、原句与价格，人工确认无误后再写库。
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
ARCHIVE = "https://www.honor.com/cn/news/archive"


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "ignore")


def plain(t: str) -> str:
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", t)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", t)))


def archive_items():
    u = html.unescape(get(ARCHIVE))
    items = re.findall(r'\{"title":"(.*?)".*?"url":"(/cn/news/[^"]+)"', u)
    return [(re.sub(r"\s+", "", ti), url) for ti, url in items]


def family(name: str) -> str:
    s = name.replace("荣耀", "").replace(" ", "")
    return s


def candidates(items, name: str):
    fam = family(name)
    base = re.sub(r"(Pro Max|Pro\+|Pro|Ultra|RSR|至臻版|GT|Plus|mini|Max|清享版|活力版|超级版)$", "", fam)
    out = []
    for ti, url in items:
        t = ti.replace(" ", "")
        if fam and fam in t:
            out.append((ti, url, 2))          # 完整型号出现在标题，优先
        elif base and base in t and ("发布" in t or "登场" in t):
            out.append((ti, url, 1))          # 同系列发布稿
    out.sort(key=lambda x: -x[2])
    return out[:3]


def find_price(text: str, name: str):
    """严格匹配：同一句内（。；分隔）出现「型号 … 售价X元」，且型号与价格之间没有别的机型。"""
    t = text.replace(" ", "")
    fam = family(name)
    variants = ["荣耀" + fam]
    if re.search(r"[A-Za-z]", fam):
        variants.append(fam)
    for v in variants:
        for m in re.finditer(re.escape(v) + r"(?![0-9A-Za-z])", t):
            seg = t[m.start(): m.start() + 90]
            # 截到第一个句末标点，保证是同一句
            seg = re.split(r"[。；;]", seg)[0]
            if "国补" in seg or "到手价" in seg:
                continue
            price_m = re.search(r"售价(?:为)?([0-9]{3,5})元", seg) or re.search(r"([0-9]{3,5})元起", seg)
            if not price_m:
                continue
            price = int(price_m.group(1))
            if not (600 <= price <= 30000):
                continue
            # 型号与价格之间若又出现「荣耀XXX」则说明价格属于别的机型
            between = seg[: price_m.start()]
            if re.search(r"荣耀[^，,]{2,10}$", between):
                continue
            return price, seg[:120]
    return None


def render(url: str, out: Path) -> str:
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=240)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError("render failed")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    pend = [p for p in data if p.get("brand") == "Honor"
            and p.get("auditStatus") not in ("verified", "verified_press_price")]
    done_ids = {"honor-magic6", "honor-z20192018979", "honor-x70", "honor-gt-pro", "honor-200", "honor-500"}

    def slug(n: str) -> str:
        s = n.replace("荣耀", "").strip().replace(" ", "-").lower()
        return re.sub(r"[^a-z0-9\-]", "", s)

    items = archive_items()
    print(f"归档文章 {len(items)} 篇\n")

    hits, miss = [], []
    for p in pend:
        if p["id"] in done_ids:
            continue
        cands = candidates(items, p["name"])
        found = None
        for ti, url, pri in cands:
            try:
                body = plain(get("https://www.honor.com" + url))
            except Exception:  # noqa: BLE001
                continue
            r = find_price(body, p["name"])
            if r:
                found = (r[0], r[1], url)
                break
        if found:
            hits.append((p["id"], p["name"], p.get("priceCN"), found[0], found[2], found[1]))
        else:
            miss.append((p["id"], p["name"], [c[0][:40] for c in cands]))

    print(f"取到价格 {len(hits)} 台：")
    for pid, name, old, price, url, sent in hits:
        print(f"  {pid:24} {name:20} 库内¥{old} → 发布稿¥{price}  [{url}]")
        print(f"       原句：{sent}")
    print(f"\n没取到 {len(miss)} 台：")
    for pid, name, titles in miss:
        print(f"  {pid:24} {name:20} 候选：{titles}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
