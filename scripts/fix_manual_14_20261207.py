#!/usr/bin/env python3
"""按用户指示收口 14 台：A 组补分辨率，B 组按「最小容量组合」定报价档。

A 组（6 台）：回华为官网规格页重新取「分辨率」——之前记录里没抓到，不是页面没有。
B 组（8 台）：页面只写「¥X 起」不点明档位，按用户 2026-12-07 的口径取**最小容量组合**
              （先比 RAM，再比 ROM）作为报价档；这条是"人工确认的口径"，不是页面原文，
              所以证据里必须写明来源，不能伪装成页面写明。

Mate X8 的容量字段里混着「（后三档为典藏版）」的描述文字，这里拆开：数字档位进 storage，
描述进 auditNotes。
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

A_GROUP = {
    "huawei-changxiang-100-pro": "https://consumer.huawei.com/cn/phones/changxiang-100-pro/specs/",
    "huawei-changxiang-100-pro-max": "https://consumer.huawei.com/cn/phones/changxiang-100-pro-max/specs/",
    "huawei-changxiang-90": "https://consumer.huawei.com/cn/phones/changxiang-90/specs/",
    "huawei-changxiang-90-plus": "https://consumer.huawei.com/cn/phones/changxiang-90-plus/specs/",
    "hua-m80pm": "https://consumer.huawei.com/cn/phones/mate80-pro-max/specs/",
    "hua-puraxview": "https://consumer.huawei.com/cn/phones/pura-x-view/specs/",
}

B_GROUP = ["hua-mate80", "hua-matex8", "hua-mate90air", "honor-v5", "honor-v6",
           "oppo-reno17", "oppo-reno17-pro", "osta-o1-pro"]


def page_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", body)))


def combo_key(c: str):
    m = re.match(r"(\d{1,2})GB\+(\d{1,4})(GB|TB)", c.replace(" ", ""))
    if not m:
        return (99, 99999)
    ram, rom, unit = int(m.group(1)), int(m.group(2)), m.group(3)
    return (ram, rom * 1024 if unit == "TB" else rom)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    index = {p["id"]: p for p in data}
    a_done, a_fail, b_done = [], [], []

    # ── A 组：补分辨率
    for pid, url in A_GROUP.items():
        p = index.get(pid)
        if not p:
            a_fail.append((pid, "库里没有")); continue
        t = page_text(url)
        m = re.search(r"(\d{3,4})\s*[×xX]\s*(\d{3,4})", t)
        if not m:
            a_fail.append((pid, "页面仍未出现分辨率数值")); continue
        res = f"{m.group(1)}×{m.group(2)}"
        if res in (p.get("display") or ""):
            a_fail.append((pid, f"display 已有 {res}")); continue
        old = p["display"]
        p["display"] = f"{old} · {res}"
        for a in p.get("fieldAudit") or []:
            if a.get("field") == "屏幕":
                a["value"] = p["display"]
                a["valueAtAudit"] = p["display"]
                a["evidenceText"] = f"{a.get('evidenceText','')}（{TODAY} 体检补：官网规格页给出分辨率 {res}）"
                a["note"] = "已核（分辨率补自官网规格页）"
        notes = p.get("auditNotes") or []
        notes.append(f"{TODAY} 体检补分辨率：{old} → {p['display']}（取自官方规格页原文）")
        p["auditNotes"] = notes
        a_done.append((pid, p["name"], old, p["display"], url))

    # ── B 组：报价档 = 最小容量组合
    for pid in B_GROUP:
        p = index.get(pid)
        if not p:
            continue
        raw_storage = (p.get("storage") or "").replace(" ", "")
        combos, desc = [], []
        for part in raw_storage.split("/"):
            if not part:
                continue
            note = re.search(r"[（(](.+)[）)]", part)
            if note:
                desc.append(note.group(1))
                part = part[:note.start()]
            if re.match(r"\d{1,2}GB\+\d{1,4}(GB|TB)$", part):
                combos.append(part)
        if not combos:
            continue
        combos_sorted = sorted(dict.fromkeys(combos), key=combo_key)
        entry = combos_sorted[0]
        old_q = p.get("quoteTargetStorage")

        p["storageOptions"] = combos_sorted
        p["quoteTargetStorage"] = entry
        p["storage"] = " / ".join(combos_sorted)
        if isinstance(p.get("priceCN"), (int, float)):
            p["priceText"] = f"官方首发起售价（{entry}），非当前售价"

        for a in p.get("fieldAudit") or []:
            if a.get("field") == "官方首发起售价":
                a["value"] = f"¥{p['priceCN']:,}（{entry}）" if isinstance(p.get("priceCN"), int) else a.get("value")
                a["valueAtAudit"] = a["value"]
                a["evidenceText"] = (
                    (a.get("evidenceText") or "") +
                    f"｜报价档口径：页面只写「{p.get('priceCN')} 起」未点明档位，"
                    f"按 2026-12-07 用户确认的「起售价对应最小容量组合」取 {entry}（此档位对应关系为人工确认，非页面原文）"
                )
                a["note"] = "已核（价格来自官方页；档位对应关系按最小组合口径人工确认）"
        for a in p.get("fieldAudit") or []:
            if a.get("field") == "容量组合":
                a["value"] = p["storage"]
                a["valueAtAudit"] = p["storage"]

        notes = p.get("auditNotes") or []
        notes.append(f"{TODAY} 体检收口：报价档按「最小容量组合」确认为 {entry}"
                     + (f"（原为空缺/『{old_q}』）" if old_q != entry else ""))
        if desc:
            notes.append(f"{TODAY} 容量组合中附注「{'；'.join(desc)}」，已从档位里拆出，数字档位保留 {len(combos_sorted)} 个")
        p["auditNotes"] = notes
        b_done.append((pid, p["name"], old_q, entry, p.get("priceCN"), len(combos_sorted), desc))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"A 组补分辨率 {len(a_done)} 台")
    for pid, name, old, new, url in a_done:
        print(f"  {pid:30} {name:14} {old}  →  {new}")
    if a_fail:
        print("A 组未处理：")
        for pid, why in a_fail:
            print(f"  {pid}：{why}")
    print(f"\nB 组定报价档 {len(b_done)} 台（口径=最小容量组合）")
    for pid, name, oldq, entry, price, n, desc in b_done:
        extra = f"｜附注={'；'.join(desc)}" if desc else ""
        print(f"  {pid:16} {name:18} {oldq} → {entry}（¥{price}，共 {n} 档）{extra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
