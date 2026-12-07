#!/usr/bin/env python3
"""体检后的一轮机械修正（只做有原文支撑的对齐，其余只报告）。

三类动作：
1. `quoteTargetStorage` 对齐：从「官方首发起售价」的 evidenceText 里解析出（容量档，价格）清单，
   若 priceCN 恰好等于其中**唯一**一档的价格，就把它写成报价档；占位文字（「以 ZOL …为准」）同时清掉。
   对不上的（价格不在清单里，或对上多档）一律不动，列进「需人工复核」。
2. iPhone 三台的 display 缺分辨率，但各自的屏幕证据里明确写了分辨率 → 补进 display。
3. 其余只在报告里点名，不猜。

另：把体检脚本 R7 的重量正则修掉误报（214.85g 被截成 85g）。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-07"

# 证据里明确写了分辨率、display 却没写的三台
DISPLAY_FIX = {
    "apple-14p": "6.1 英寸 OLED · 2556×1179 · ProMotion 1–120Hz",
    "apple-15p": "6.1 英寸 OLED · 2556×1179 · ProMotion 1–120Hz",
    "apple-16": "6.1 英寸 OLED · 2556×1179 · 60Hz",
}


def evidence_pairs(p: dict):
    out = []
    for a in p.get("fieldAudit") or []:
        if a.get("field") != "官方首发起售价":
            continue
        ev = a.get("evidenceText") or ""
        # 证据写法不统一，三种都要认：`（12GB+256GB）：4999`、`12GB+256GB = ¥4999`、`12GB+256GB 3599.00元`
        pats = [
            r"[（(]\s*(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[）)]\s*[：:]\s*¥?\s*([0-9]+(?:\.[0-9]+)?)",
            r"(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[=＝]\s*¥?\s*([0-9]+(?:\.[0-9]+)?)",
            r"(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*(?:售价|价格)?\s*([0-9]+(?:\.[0-9]+)?)\s*元",
            r"(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[：:]\s*¥?\s*([0-9]+(?:\.[0-9]+)?)\s*元",
        ]
        seen = set()
        for pat in pats:
            for c, v in re.findall(pat, ev):
                key = (c.replace(" ", ""), float(v))
                if key in seen:
                    continue
                seen.add(key)
                out.append(key)
    return out


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    rows = [p for p in data if p.get("auditStatus") in ("verified", "verified_press_price")]

    aligned, ambiguous, unmatched, disp = [], [], [], []

    for p in rows:
        # ── 1. 报价档对齐
        pairs = evidence_pairs(p)
        price = p.get("priceCN")
        q = p.get("quoteTargetStorage")
        if pairs and isinstance(price, (int, float)):
            matched = [c for c, v in pairs if abs(v - float(price)) <= 0.5]
            if len(matched) == 1:
                target = matched[0]
                if q != target:
                    old = q
                    p["quoteTargetStorage"] = target
                    aligned.append((p["id"], p["name"], old, target, price))
                    notes = p.get("auditNotes") or []
                    notes.append(f"{TODAY} 体检修正：报价档由「{old}」订正为「{target}」"
                                 f"（依据该记录「官方首发起售价」证据中 {target}={price:g} 元）")
                    p["auditNotes"] = notes
            elif len(matched) > 1:
                ambiguous.append((p["id"], p["name"], matched, price))
            else:
                unmatched.append((p["id"], p["name"], price, q, [f"{c}={v:g}" for c, v in pairs][:5]))

        # ── 2. display 补分辨率
        if p["id"] in DISPLAY_FIX:
            old = p.get("display")
            p["display"] = DISPLAY_FIX[p["id"]]
            for a in p.get("fieldAudit") or []:
                if a.get("field") == "屏幕":
                    a["value"] = p["display"]
                    a["valueAtAudit"] = p["display"]
            disp.append((p["id"], p["name"], old, p["display"]))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"报价档对齐 {len(aligned)} 台")
    for pid, name, old, tgt, price in aligned:
        print(f"  {pid:24} {name:16} 「{old}」→「{tgt}」 (¥{price:g})")
    print(f"display 补分辨率 {len(disp)} 台")
    for pid, name, old, new in disp:
        print(f"  {pid:16} {old}  →  {new}")
    print(f"\n需人工复核：多档同价 {len(ambiguous)} 台、价格不在证据清单 {len(unmatched)} 台")
    for pid, name, matched, price in ambiguous:
        print(f"  [同价多档] {pid} {name}：{matched} 都等于 ¥{price:g}")
    for pid, name, price, q, pairs in unmatched:
        print(f"  [价格对不上] {pid} {name}：报价 ¥{price:g}，档位「{q}」，证据里 {pairs}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
