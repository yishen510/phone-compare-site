#!/usr/bin/env python3
"""写入「国补后到手价」（subsidyPrice）——只做展示，不参与准入/排序/分档。

背景：OPPO / 荣耀 2025 年起对中低价位机型只公布国补后价，这个数**不能当首发价**
（国补 15%、500 元封顶、6000 元以上不参与，见 AUDIT_POLICY），
但它确实是官方给出的真实信息，单独存一个字段标出来最诚实。

只写入有明确出处的三条：
- 荣耀600 超级版 2804.15 元（官网发布稿，12GB+256GB）
- 荣耀600 元气版 2294.15 元（官网发布稿，8GB+256GB）
- OPPO K15 Pro+ 2999 元（凤凰网科技发布会报道，12GB+256GB 标准版；媒体口径）

每条都断言来源页原文，页面改版或措辞变动就中止。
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
TODAY = "2026-12-05"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

ITEMS = [
    {
        "id": "honor-600-super",
        "price": 2804.15,
        "sku": "12GB+256GB",
        "kind": "official",
        "url": "https://www.honor.com/cn/news/honor-600-launch/",
        "token": "荣耀600超级版带来12GB+256GB、12GB+512GB版本，国补后售价2804.15元起",
        "note": "荣耀官网发布稿口径：荣耀600超级版 12GB+256GB / 12GB+512GB，国补后售价 2804.15 元起",
    },
    {
        "id": "honor-600-yuanqi",
        "price": 2294.15,
        "sku": "8GB+256GB",
        "kind": "official",
        "url": "https://www.honor.com/cn/news/honor-600-launch/",
        "token": "荣耀600元气版 带来8GB+256GB、12GB+256GB、12GB+512GB版本，国补后售价2294.15元起",
        "note": "荣耀官网发布稿口径：荣耀600元气版 8GB+256GB / 12GB+256GB / 12GB+512GB，国补后售价 2294.15 元起",
    },
    {
        "id": "oppo-k15-pro",
        "price": 2999,
        "sku": "12GB+256GB",
        "kind": "media",
        "url": "https://news.qq.com/rain/a/20260401A056UY00",
        "token": "12GB+256GB标准版国补价2999元",
        "note": "凤凰网科技发布会报道口径：OPPO K15 Pro+ 12GB+256GB 标准版国补价 2999 元（新浪财经同口径；该机仅公布国补价，未公布建议零售价）",
    },
]


def http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=45) as r:
        blob = r.read()
        ctype = (r.headers.get("Content-Type") or "").lower()
    m = re.search(r"charset=([\w-]+)", ctype)
    if not m:
        m = re.search(rb'charset=["\']?([\w-]+)', blob[:4096])
    det = m.group(1).decode() if (m and isinstance(m.group(1), bytes)) else (m.group(1) if m else None)
    text = ""
    for enc in ([det] if det else []) + ["utf-8", "gb18030"]:
        try:
            cand = blob.decode(enc)
        except Exception:  # noqa: BLE001
            continue
        if "\ufffd" not in cand[:5000]:
            text = cand
            break
    if not text:
        text = blob.decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", text)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    cache: dict[str, str] = {}
    for it in ITEMS:
        p = index.get(it["id"])
        if not p:
            print(f"[中止] 库里没有 {it['id']}")
            return 1
        url = it["url"]
        if url not in cache:
            cache[url] = http_text(url)
            print(f"[抓取] {url} → {len(cache[url])} 字符")
        if it["token"] not in cache[url]:
            print(f"[中止] {it['id']}：来源页找不到「{it['token']}」")
            return 1

    for it in ITEMS:
        p = index[it["id"]]
        p["subsidyPrice"] = it["price"]
        p["subsidyPriceSource"] = it["url"]
        p["subsidyPriceKind"] = it["kind"]
        p["subsidyPriceNote"] = it["note"]
        notes = p.get("auditNotes") or []
        notes.append(
            f"{TODAY} 记录国补后到手价 ¥{it['price']:g}（{it['sku']}，{'官方发布稿' if it['kind']=='official' else '媒体口径'}），"
            f"仅作展示，不参与准入/排序/分档"
        )
        p["auditNotes"] = notes
        print(f"[写入] {it['id']:20} subsidyPrice = ¥{it['price']:g}（{it['sku']}，{it['kind']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成] subsidyPrice 已写入，准入状态未变")
    return 0


if __name__ == "__main__":
    sys.exit(main())
