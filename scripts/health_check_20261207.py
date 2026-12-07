#!/usr/bin/env python3
"""准入机型数据完整性体检（只读，不改数据）。

跑在 124 台已过审机型上，按 8 条规则找问题，输出 issues/health_20261207.md 与控制台摘要。
设计原则：**只报告，不自动修改**。凡是需要判断的（比如某档价格是否真的存在），
留给人看原文；只有机械可判的（字段缺失、最小值不等于报价档）才标为「可修」。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
OUT = ROOT / "issues" / "health_20261207.md"
TODAY = "2026-12-07"

BRAND_DOMAIN = {
    "Huawei": ("huawei.com", "vmall.com"),
    "vivo": ("vivo.com.cn",),
    "iQOO": ("vivo.com.cn",),
    "Honor": ("honor.com",),
    "OPPO": ("oppo.com",),
    "OnePlus": ("oneplus.com",),
    "Xiaomi": ("mi.com",),
    "REDMI": ("mi.com",),
    "Samsung": ("samsung.com", "samsung.com.cn"),
    "Apple": ("apple.com",),
    "nubia": ("nubia.com",),
    "Motorola": ("motorola.com",),
    "realme": ("realme.com",),
}

REQUIRED = ["display", "chip", "camera", "battery", "charging", "weight", "storage",
            "priceCN", "launchMonth", "source", "priceType"]


def size_key(combo: str):
    """把 12GB+256GB 变成 (12, 256) 用于排序；1TB 记为 1024。"""
    m = re.match(r"(\d{1,2})GB\s*\+\s*(\d{2,4})(GB|TB)", combo.replace(" ", ""))
    if not m:
        return None
    ram, rom, unit = int(m.group(1)), int(m.group(2)), m.group(3)
    return (ram, rom * 1024 if unit == "TB" else rom)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    rows = [p for p in data if p.get("auditStatus") in ("verified", "verified_press_price")]
    issues: list[tuple[str, str, str, str]] = []   # (规则, id, 机型, 说明)

    def add(rule: str, p: dict, msg: str) -> None:
        issues.append((rule, p.get("id", "?"), p.get("name", "?"), msg))

    # ── R1 必填字段
    for p in rows:
        miss = [k for k in REQUIRED if p.get(k) in (None, "", [])]
        if miss:
            add("R1 必填字段缺失", p, "缺 " + "、".join(miss))
        fa = p.get("fieldAudit") or []
        fields = {a.get("field") for a in fa} | {e.get("field") for e in (p.get("fieldExemptions") or [])}
        if len(fields) < 9:
            add("R1 必填字段缺失", p, f"fieldAudit+豁免 只有 {len(fields)} 个不同字段")

    # ── R2 display 没有分辨率
    for p in rows:
        s = p.get("display") or ""
        if not re.search(r"\d{3,4}\s*[×xX]\s*\d{3,4}", s):
            add("R2 屏幕无分辨率", p, s[:60])

    # ── R3 报价档是否真的对应最低价档
    # 注意：容量档的「最低」要按**价格**判断，不能按 RAM 大小排——
    # 例如 iQOO Neo12 的 16GB+256GB 是 4799，12GB+512GB 却是 5099，按 RAM 排会误判。
    for p in rows:
        q, opts, price = p.get("quoteTargetStorage"), p.get("storageOptions") or [], p.get("priceCN")
        if not q or not opts:
            add("R3 容量口径缺失", p, f"quoteTargetStorage={q} storageOptions={len(opts)} 项")
            continue
        pairs = []
        for a in p.get("fieldAudit") or []:
            if a.get("field") != "官方首发起售价":
                continue
            ev = a.get("evidenceText") or ""
            for c, v in re.findall(r"[（(]\s*(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[）)]\s*[：:]\s*([0-9]+(?:\.[0-9]+)?)", ev):
                val = float(v)
                if 200 <= val <= 50000:          # 过滤被截断的残值，如「12GB+512GB：2」
                    pairs.append((c.replace(" ", ""), val))
        if pairs:
            cheapest = min(pairs, key=lambda x: x[1])
            if isinstance(price, (int, float)) and price - cheapest[1] > 0.5:
                add("R3 报价高于最低档", p, f"报价 ¥{price:g}，证据里最低档 {cheapest[0]}=¥{cheapest[1]:g}")
        elif q.startswith("以 "):
            add("R3 容量口径是占位文字", p, f"quoteTargetStorage=「{q}」")

    # ── R4 价格与档位自洽（从 evidenceText 里读「（档）：价」）
    for p in rows:
        price, q = p.get("priceCN"), p.get("quoteTargetStorage")
        for a in p.get("fieldAudit") or []:
            if a.get("field") != "官方首发起售价":
                continue
            ev = a.get("evidenceText") or ""
            m = re.findall(r"[（(]\s*(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[）)]\s*[：:]\s*([0-9]+(?:\.[0-9]+)?)", ev)
            if not m:
                continue
            pairs = [(c.replace(" ", ""), float(v)) for c, v in m]
            hit = [v for c, v in pairs if c == q]
            if hit and abs(hit[0] - float(price)) > 0.5:
                add("R4 价格与档位不符", p, f"报价 {price}，但证据里 {q}={hit[0]:g}")
            elif not hit and q not in [c for c, _ in pairs]:
                add("R4 价格与档位不符", p, f"证据里没有 {q} 这一档（证据档位：{'/'.join(c for c, _ in pairs)}）")

    # ── R5 来源域名与品牌不符
    for p in rows:
        brand = p.get("brand")
        doms = BRAND_DOMAIN.get(brand)
        if not doms:
            continue
        src = (p.get("source") or "") + " " + (p.get("priceSource") or "")
        if not any(dm in src for dm in doms):
            add("R5 来源域名不符", p, f"{brand} 的来源里没有 {('/'.join(doms))}：{(p.get('source') or '')[:46]}")

    # ── R6 同名重复
    seen: dict[str, list[str]] = {}
    for p in rows:
        key = re.sub(r"\s+", "", (p.get("name") or "")).replace("HUAWEI", "").lower()
        seen.setdefault(key, []).append(p.get("id"))
    for key, ids in seen.items():
        if len(ids) > 1:
            p = next(x for x in rows if x.get("id") == ids[0])
            add("R6 同名重复", p, "、".join(ids))

    # ── R7 电池/重量越界（准入应已挡，这里是兜底）
    for p in rows:
        b = re.search(r"(\d{3,5})\s*mAh", p.get("battery") or "")
        w = re.search(r"(?<![\d.])(\d{2,3}(?:\.\d{1,2})?)\s*(?:g|克)", p.get("weight") or "")
        if b and not (2500 <= int(b.group(1)) <= 12000):
            add("R7 数值越界", p, f"电池 {b.group(1)}mAh")
        if w and not (90 <= float(w.group(1)) <= 400):
            add("R7 数值越界", p, f"重量 {w.group(1)}g")

    # ── R8 年份与价位异常
    for p in rows:
        y = p.get("year")
        price = p.get("priceCN")
        if not y or not isinstance(price, (int, float)):
            continue
        if y <= 2022 and price > 12000:
            add("R8 年份价位可疑", p, f"{y} 年机型标价 ¥{price:,}")
        if y >= 2025 and price < 900:
            add("R8 年份价位可疑", p, f"{y} 年机型标价 ¥{price:,}")

    # ── R9 display 缺分辨率但证据里有（可机械补）
    for p in rows:
        s_disp = p.get("display") or ""
        if re.search(r"\d{3,4}\s*[×xX]\s*\d{3,4}", s_disp):
            continue
        ev = " ".join(a.get("evidenceText") or "" for a in (p.get("fieldAudit") or []) if a.get("field") == "屏幕")
        m = re.search(r"(\d{3,4})\s*[×xX]\s*(\d{3,4})", ev)
        if m:
            add("R9 可从证据补分辨率", p, f"证据含 {m.group(1)}×{m.group(2)}，display 未写")

    # ── 输出
    OUT.parent.mkdir(parents=True, exist_ok=True)
    by_rule: dict[str, list] = {}
    for r, pid, name, msg in issues:
        by_rule.setdefault(r, []).append((pid, name, msg))

    lines = [f"# 准入机型数据体检（{TODAY}）", "",
             f"过审机型 **{len(rows)} 台**，发现问题 **{len(issues)} 条**，涉及 **{len({i[1] for i in issues})} 台**。", ""]
    for r in sorted(by_rule):
        lines.append(f"## {r}（{len(by_rule[r])} 条）")
        lines.append("")
        lines.append("| id | 机型 | 说明 |")
        lines.append("|---|---|---|")
        for pid, name, msg in sorted(by_rule[r]):
            lines.append(f"| `{pid}` | {name} | {msg} |")
        lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")

    print(f"过审 {len(rows)} 台 | 问题 {len(issues)} 条 | 涉及 {len({i[1] for i in issues})} 台")
    for r in sorted(by_rule):
        print(f"  {r}: {len(by_rule[r])}")
    print(f"报告 → {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
