#!/usr/bin/env python3
"""补全 vivo Y 系列 7 台的「建议零售价」证据文本。

体检发现：这 7 台的 evidenceText 只写到 8GB+256GB 就断了，缺 8GB+128GB 那一行，
于是「报价档 8GB+128GB」看起来没有原文支撑。回官方 param 页核对后确认——
**数据是对的，是证据文本被截断了**（Y300 8+128=1399、Y200 8+128=1599、Y500 8+128=1399 …）。

这里重新抓一次官方页，把完整的「建议零售价」块写回 evidenceText，并断言报价档与价格确实在原文里。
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

IDS = ["vivo-y200", "vivo-y200t", "vivo-y300", "vivo-y300i", "vivo-y300t", "vivo-y500", "vivo-y500-pro"]


def text_of(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", body)))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    index = {p["id"]: p for p in data}
    fixed, failed = [], []

    for pid in IDS:
        p = index.get(pid)
        if not p:
            failed.append((pid, "库里没有"))
            continue
        url = p.get("source") or ""
        if "vivo.com.cn/vivo/param" not in url:
            failed.append((pid, f"来源不是 param 页：{url[:50]}"))
            continue
        t = text_of(url)
        block = re.search(r"建议零售价\s*(.+?)\s*上市时间", t)
        if not block:
            failed.append((pid, "页面没有建议零售价块"))
            continue
        blk = block.group(1).strip()
        blk = re.sub(r"(\d)\.\s+(\d{2})\s*元", r"\1.\2元", blk)

        q, price = p.get("quoteTargetStorage"), p.get("priceCN")
        token = f"（{q}）：{price:g}.00元" if float(price).is_integer() else f"（{q}）：{price}元"
        alt = f"（{q}）：{int(price)}.00元"
        if token not in blk and alt not in blk:
            failed.append((pid, f"原文里没有 {q}=¥{price:g}（板块：{blk[:80]}）"))
            continue

        # 写回完整证据
        for a in p.get("fieldAudit") or []:
            if a.get("field") == "官方首发起售价":
                a["evidenceText"] = f"参数页「建议零售价」原文：{blk}（报价档 {q}，价格 ¥{price:g}，已在原文中核对）"
                a["note"] = "已核（体检时补全完整档位清单）"
        notes = p.get("auditNotes") or []
        notes.append(f"{TODAY} 体检补全：原证据只截到 8GB+256GB，缺 {q} 那一行；已按官方 param 页写回完整建议零售价清单")
        p["auditNotes"] = notes
        fixed.append((pid, p["name"], q, price))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"补全 {len(fixed)} 台证据")
    for pid, name, q, price in fixed:
        print(f"  {pid:18} {name:14} {q}=¥{price:g}")
    if failed:
        print(f"\n未处理 {len(failed)} 台：")
        for pid, why in failed:
            print(f"  {pid}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
