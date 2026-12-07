#!/usr/bin/env python3
"""体检第二道：把 vivo/iQOO 全部过审记录回官方 param 页做一次"价格-档位"全量复核。

起因：iQOO 15 Ultra 记的是 16GB+512GB / ¥6999，而官方页现在写明 16GB+256GB 就已是 ¥6499。
根因是当年解析漏掉了「6499. 00元」这种小数点后带空格的写法（与 iQOO 15 那次同一个 bug），
于是误判「16GB+512GB 是最低容量档」。逐台回页面对账才是唯一能发现这类历史错误的方法。

规则：
- 页面最低价档价 = priceCN 且 quote 一致          → OK
- priceCN 等于页面里另一档的价格                    → 判定为"档位标错"，改为该档 + 报告
- priceCN 不在页面任何档位里                        → 不动，列入需人工复核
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


def page_pairs(url: str):
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "ignore")
    t = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw))))
    block = re.search(r"建议零售价\s*(.+?)\s*上市时间", t)
    if not block:
        return None
    blk = re.sub(r"(\d)\.\s+(\d{2})\s*元", r"\1.\2元", block.group(1))
    pairs = [(c.replace(" ", ""), float(v)) for c, v in
             re.findall(r"(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[）)]?\s*[：:]\s*([0-9.]+)\s*元", blk)]
    return [(c, v) for c, v in pairs if 200 <= v <= 50000]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    rows = [p for p in data
            if p.get("brand") in ("vivo", "iQOO")
            and p.get("auditStatus") in ("verified", "verified_press_price")
            and "vivo.com.cn/vivo/param" in (p.get("source") or "")]
    print(f"回页面复核 {len(rows)} 台 vivo/iQOO")

    ok, fixed, manual, err = 0, [], [], []
    press_lane = []
    for p in rows:
        # 发布稿口径的机型（priceSource 是 /brand/news/ 或 /press/）：参数页是"当前建议零售价"，
        # 首发价与现价可能相差数百元，拿它比对只会制造误报 → 单独列出，不判定。
        src = (p.get("priceSource") or "")
        if "/brand/news/" in src or "/press/" in src:
            press_lane.append(p["id"])
            continue
        try:
            pairs = page_pairs(p["source"])
        except Exception as exc:  # noqa: BLE001
            err.append((p["id"], str(exc)[:40])); continue
        if not pairs:
            err.append((p["id"], "页面无建议零售价块")); continue

        cheapest = min(pairs, key=lambda x: x[1])
        price, q = p.get("priceCN"), p.get("quoteTargetStorage")
        if not isinstance(price, (int, float)):
            manual.append((p["id"], p["name"], "无价", None)); continue

        if abs(float(price) - cheapest[1]) <= 0.5 and q == cheapest[0]:
            ok += 1
            continue
        same_price = [c for c, v in pairs if abs(v - float(price)) <= 0.5]
        if len(same_price) == 1:
            old_q, old_price = q, price
            p["quoteTargetStorage"] = same_price[0]
            p["storageOptions"] = [c for c, _ in sorted(pairs, key=lambda x: x[1])]
            p["priceText"] = f"官方建议零售价（{same_price[0]}），非当前售价"
            notes = p.get("auditNotes") or []
            notes.append(f"{TODAY} 体检复核：报价档 {old_q} → {same_price[0]}（官方页该档 ¥{price:g}）；"
                         f"页面最低价档为 {cheapest[0]}=¥{cheapest[1]:g}")
            p["auditNotes"] = notes
            fixed.append((p["id"], p["name"], old_q, same_price[0], price, cheapest))
        elif abs(float(price) - cheapest[1]) > 0.5 and len(same_price) == 0:
            manual.append((p["id"], p["name"], price, f"页面档位：{'/'.join(f'{c}={v:g}' for c, v in sorted(pairs, key=lambda x: x[1]))}"))
        else:
            ok += 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"一致 {ok} 台 | 档位订正 {len(fixed)} 台 | 需人工复核 {len(manual)} 台 | 抓取异常 {len(err)} 台"
          f" | 发布稿口径跳过 {len(press_lane)} 台")
    if press_lane:
        print("  发布稿口径（首发价≠参数页现价，不做比对）：", "、".join(press_lane))
    for pid, name, oq, nq, price, cheapest in fixed:
        print(f"  [订正] {pid:22} {name:16} {oq} → {nq}（¥{price:g}）｜页面最低档 {cheapest[0]}=¥{cheapest[1]:g}")
    for pid, name, price, why in manual:
        print(f"  [待核] {pid:22} {name:16} 报价 ¥{price}｜{why}")
    if err:
        for pid, why in err:
            print(f"  [异常] {pid}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
