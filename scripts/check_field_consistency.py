"""对「已过审」的机型做一遍内部一致性体检（不改数据，只报告）。

为什么需要：
  过审是逐台脚本写进去的，字段之间没有互相校验。典型走形有：
    1. storageOptions 与 storage 字符串对不上（脚本手写列表，漏档/多档）
    2. quoteTargetStorage（报价档）不在 storageOptions 里 —— 报价检索会去搜一个不存在的组合
    3. priceText 里写的容量档与 quoteTargetStorage 不一致
    4. launchMonth 与 launchDateDisplay 里的年月打架
    5. fieldAudit 里的值与记录顶层字段（display / chip / battery…）分叉 —— 页面展示一套、审计证据另一套
    6. 电池/重量字段缺单位或无法解析出数字（下游按 mAh / g 排序会取到 0）

用法：python scripts/check_field_consistency.py [--fix-dry]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"

VERIFIED = ("verified", "verified_press_price")
FKEY = {"屏幕": "display", "处理器": "chip", "影像": "camera", "电池": "battery",
        "充电": "charging", "重量": "weight", "容量组合": "storage"}

records = json.loads(CATALOG.read_text(encoding="utf-8"))
targets = [r for r in records if r.get("auditStatus") in VERIFIED]
print(f"体检范围：已过审 {len(targets)} 台\n")

issues: dict[str, list[str]] = {}


def bad(kind: str, rid: str, msg: str) -> None:
    issues.setdefault(kind, []).append(f"{rid}: {msg}")


def combos_of(s: str) -> list[str]:
    """从「12GB+256GB / 12GB+512GB（厂商未公布运存）」这类串里取出组合。"""
    s = re.sub(r"（[^）]*）", "", str(s or ""))
    parts = [p.strip() for p in s.split("/") if p.strip()]
    out = []
    for p in parts:
        p = p.replace(" ", "")
        p = re.sub(r"^(\d+)G$", r"\1GB", p)          # 128G -> 128GB
        out.append(p)
    return out


for r in targets:
    rid = r.get("id")
    storage = r.get("storage") or ""
    opts = [str(x).replace(" ", "") for x in (r.get("storageOptions") or [])]

    # 1. storageOptions 与 storage 对不上
    combos = combos_of(storage)
    if opts and combos:
        # 「16GB+1TB卫星通信版」这类是独立变体 SKU，允许只出现在选项里
        a = {o for o in opts if "版" not in o}
        b = set(combos)
        if a != b:
            miss = sorted(b - a)
            extra = sorted(a - b)
            bad("容量组合与 storageOptions 不一致", rid,
                f"storage 有而选项无={miss} 选项有而 storage 无={extra}")

    # 2. 报价档不在选项里
    q = str(r.get("quoteTargetStorage") or "").replace(" ", "")
    if q and opts and q not in opts:
        bad("报价档不在 storageOptions 内", rid, f"quote={q} options={opts}")

    # 3. priceText 的容量档与报价档不一致
    pt = str(r.get("priceText") or "")
    m = re.search(r"(\d+GB\+\d+(?:GB|TB))", pt)
    if m and q and m.group(1) != q:
        bad("priceText 档位与报价档不一致", rid, f"priceText 写 {m.group(1)}，报价档是 {q}")

    # 4. launchMonth 与 launchDateDisplay 打架（按月数值比，别被 2026-2 / 2026-02 的写法差异误报）
    lm = str(r.get("launchMonth") or "")
    ld = str(r.get("launchDateDisplay") or "")
    m2 = re.search(r"(20\d\d)年(\d{1,2})月", ld)
    if lm and m2:
        m3 = re.match(r"(20\d\d)-(\d{1,2})$", lm)
        if m3 and (m3.group(1), int(m3.group(2))) != (m2.group(1), int(m2.group(2))):
            # 发布月与开售日天然可能不同月（6月发布、7月开售），只提示不判错
            print(f"  [提示] {rid}: launchMonth={lm} 展示={m2.group(0)}（发布月/开售日语义差别）")

    # 5. fieldAudit 顶层字段分叉：只查「顶层为空但审计有值」这种真空档
    for f in r.get("fieldAudit") or []:
        name, val = f.get("field"), f.get("value")
        key = FKEY.get(name)
        if key and key in r and not str(r.get(key) or "").strip():
            bad("顶层字段为空但审计有值", rid, f"{name}: 审计={str(val)[:40]!r}")

    # 6. 电池/重量解析不出数字（Apple 官网本来就不公布 mAh，那类文案不算缺陷）
    bat = str(r.get("battery") or "")
    if not re.search(r"(\d{3,5})\s*mAh", bat, re.I) and not re.search(r"未(公布|按|标注)|官方未", bat):
        bad("电池字段解析不出 mAh", rid, bat[:50])
    wt = str(r.get("weight") or "")
    if not re.search(r"(\d{2,3}(?:\.\d)?)\s*(?:g|克)", wt) and not re.search(r"官方未|未公布|未列", wt):
        bad("重量字段解析不出克重", rid, wt[:50])

if not issues:
    print("没有发现不一致。")
    sys.exit(0)

total = sum(len(v) for v in issues.values())
print(f"共 {total} 条问题，分 {len(issues)} 类：\n")
for kind, rows in sorted(issues.items(), key=lambda kv: -len(kv[1])):
    print(f"== {kind}（{len(rows)}）")
    for x in rows[:12]:
        print("   -", x)
    if len(rows) > 12:
        print(f"   …还有 {len(rows) - 12} 条")
    print()
sys.exit(1)
