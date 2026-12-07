#!/usr/bin/env python3
"""补齐 vivo/iQOO 记录的容量口径：storageOptions 为空、或报价档缺失的。

这些记录的 source 本身就是 vivo param 页，页面有完整的「建议零售价」档位清单，
所以可以直接把 storageOptions 填成页面列出的档位，并在 priceCN 能对上某一档时写 quoteTargetStorage。
对不上的（价格不在清单里）不动，只报告。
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


def text_of(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", body)))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    rows = [p for p in data
            if p.get("brand") in ("vivo", "iQOO")
            and p.get("auditStatus") in ("verified", "verified_press_price")
            and "vivo.com.cn/vivo/param" in (p.get("source") or "")]

    todo = [p for p in rows if not (p.get("storageOptions") or []) or not p.get("quoteTargetStorage")]
    print(f"vivo/iQOO 过审 {len(rows)} 台，待补容量口径 {len(todo)} 台")

    done, skipped = [], []
    for p in todo:
        url = p["source"]
        try:
            t = text_of(url)
        except Exception as exc:  # noqa: BLE001
            skipped.append((p["id"], f"抓取失败 {exc}")); continue
        block = re.search(r"建议零售价\s*(.+?)\s*上市时间", t)
        if not block:
            skipped.append((p["id"], "页面无建议零售价块")); continue
        blk = re.sub(r"(\d)\.\s+(\d{2})\s*元", r"\1.\2元", block.group(1))
        pairs = [(c.replace(" ", ""), float(v)) for c, v in
                 re.findall(r"(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[）)]?\s*[：:]\s*([0-9.]+)\s*元", blk)]
        pairs = [(c, v) for c, v in pairs if v >= 200]
        if not pairs:
            skipped.append((p["id"], "价格块解析不出档位")); continue

        opts = [c for c, _ in sorted(pairs, key=lambda x: x[1])]
        price = p.get("priceCN")
        hit = [c for c, v in pairs if isinstance(price, (int, float)) and abs(v - float(price)) <= 0.5]

        old_opts, old_q = p.get("storageOptions"), p.get("quoteTargetStorage")
        p["storageOptions"] = opts
        if len(hit) == 1:
            p["quoteTargetStorage"] = hit[0]
        elif not old_q:
            skipped.append((p["id"], f"报价 ¥{price} 对不上任何档位，storageOptions 已补但不写报价档"))
            p["quoteTargetStorage"] = None

        notes = p.get("auditNotes") or []
        notes.append(f"{TODAY} 体检补齐容量口径：storageOptions 按官方 param 页建议零售价补为 {'/'.join(opts)}"
                     + (f"；报价档确认为 {hit[0]}" if len(hit) == 1 else ""))
        p["auditNotes"] = notes
        done.append((p["id"], p["name"], old_opts, old_q, opts, p.get("quoteTargetStorage"), price))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n补齐 {len(done)} 台")
    for pid, name, oo, oq, opts, nq, price in done:
        print(f"  {pid:22} {name:16} options {len(oo or [])}→{len(opts)} 项 | quote {oq} → {nq} | ¥{price}")
    if skipped:
        print(f"\n未处理 {len(skipped)} 台：")
        for pid, why in skipped:
            print(f"  {pid}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
