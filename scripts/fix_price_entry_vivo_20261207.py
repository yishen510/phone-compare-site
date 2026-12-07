#!/usr/bin/env python3
"""把"起售价记高一档"的 4 台改回官方页最低价档。

体检第二道发现：iQOO 15 Ultra / Z11 / Neo12 / 15T 记录的价格正好等于官方页的**次低档**，
而页面还有更便宜的档位。根因还是那个老 bug —— 页面把价格写成「4399. 00元」（小数点后带空格），
当年解析漏掉首档，于是把高一档当成了起售价。

本脚本只改「记录价恰好等于页面另一档、且存在更便宜档」这种可确定的情形，
并把价格、报价档、priceText 一起对齐到最低价档；改完再跑 verify 复核。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-07"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
IDS = ["iqoo-15u", "iqoo-z11", "iqoo-neo12", "iqoo-15t"]


def page_pairs(url: str):
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "ignore")
    t = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw))))
    block = re.search(r"建议零售价\s*(.+?)\s*上市时间", t)
    if not block:
        return []
    blk = re.sub(r"(\d)\.\s+(\d{2})\s*元", r"\1.\2元", block.group(1))
    pairs = [(c.replace(" ", ""), float(v)) for c, v in
             re.findall(r"(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[）)]?\s*[：:]\s*([0-9.]+)\s*元", blk)]
    return [(c, v) for c, v in pairs if 200 <= v <= 50000]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    index = {p["id"]: p for p in data}
    changed = []

    for pid in IDS:
        p = index.get(pid)
        if not p:
            print(f"[跳过] 没有 {pid}")
            continue
        pairs = page_pairs(p["source"])
        if not pairs:
            print(f"[跳过] {pid} 页面无价格块")
            continue
        cheapest = min(pairs, key=lambda x: x[1])
        price = p.get("priceCN")
        if not isinstance(price, (int, float)):
            continue
        if abs(float(price) - cheapest[1]) <= 0.5:
            print(f"[无需改] {pid} 已是最低档 {cheapest[0]}=¥{cheapest[1]:g}")
            continue
        same = [c for c, v in pairs if abs(v - float(price)) <= 0.5]
        if len(same) != 1:
            print(f"[跳过] {pid} 报价 ¥{price:g} 对不上唯一档位，需人工核")
            continue

        old_price, old_q = price, p.get("quoteTargetStorage")
        p["priceCN"] = int(cheapest[1]) if float(cheapest[1]).is_integer() else cheapest[1]
        p["quoteTargetStorage"] = cheapest[0]
        p["storageOptions"] = [c for c, _ in sorted(pairs, key=lambda x: x[1])]
        p["priceText"] = f"官方建议零售价（{cheapest[0]}），非当前售价"
        notes = p.get("auditNotes") or []
        notes.append(
            f"{TODAY} 体检价格订正：¥{old_price:g}（{old_q}）→ ¥{cheapest[1]:g}（{cheapest[0]}）。"
            f"原价等于官方页次低档，页面另有更便宜的 {cheapest[0]}；"
            f"根因是当年解析漏掉「{cheapest[1]:g}. 00元」这种小数点后带空格的写法"
        )
        p["auditNotes"] = notes
        changed.append((pid, p["name"], old_price, old_q, cheapest))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n价格订正 {len(changed)} 台")
    for pid, name, op, oq, cheapest in changed:
        print(f"  {pid:16} {name:16} ¥{op:g}（{oq}）→ ¥{cheapest[1]:g}（{cheapest[0]}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
