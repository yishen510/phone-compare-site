"""用官方参数页的「建议零售价」逐档重写容量组合（2026-12-14）。

背景：体检发现 12 台存储文本（storage）与筛选用列表（storageOptions）不一致。
两边都可能是官方口径，硬对齐等于造数据，所以逐台回官方页面重取：
  vivo/iQOO ← /vivo/param/<slug> 或 /vivo/<slug>/param 的「建议零售价」逐档（最权威，价格与容量一一对应）
  华为      ← /phones/<slug>/specs 的「存储」段

只改「容量组合」这一项及其列表，不动价格；页面上取不到的组合不补。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
TODAY = "2026-12-14"

VIVO = {
    "iqoo-15u": "vivoimg/iqoo15ultra.txt",
    "vivo-x500p": "vivoimg/x500pro.txt",
    "vivo-x100u": "vivoimg/x100ultra.txt",
    "vivo-x200": "vivoimg/x200.txt",
    "iqoo-neo10p": "vivoimg/iqooneo10pro.txt",
    "iqoo-z16111610857": "vivoimg/iqooneo9pro.txt",
    "iqoo-neo12": "vivoimg/iqooneo12.txt",
    "iqoo-z11": "combos/vivozoom_z11.txt",
    "iqoo-15t": "combos/vivozoom_15t.txt",
}
# 华为 Mate 80 Pro 暂时排除：官网只分列「RAM 12/16GB」与「ROM 256/512/1TB」，
# 没有逐档列组合；把两个集合做笛卡尔积就是我们在编数据。
HUAWEI: dict[str, str] = {}


def lines_of(p: Path) -> list[str]:
    return [re.sub(r"\s+", " ", x).strip() for x in p.read_text(encoding="utf-8").split("\n") if x.strip()]


def vivo_combos(L: list[str]) -> list[str]:
    out, seen = [], set()
    for i, x in enumerate(L):
        if x == "建议零售价":
            for j in range(i + 1, min(i + 14, len(L))):
                # 写法有两类：「12GB+256GB：4299元」和「vivo X200（12GB+256GB）：4299元」
                m = re.search(r"([\d]+GB\+(?:[\d]+GB|[\d]+TB))", L[j].replace(" ", ""))
                if m and m.group(1) not in seen:
                    seen.add(m.group(1))
                    out.append(m.group(1))
            break
    return out


def huawei_combos(L: list[str]) -> list[str]:
    """华为规格页把 RAM 与 ROM 分成两行：`16 GB RAM` / `512 GB / 1 TB ROM`。"""
    ram, rom_line = "", ""
    for i, x in enumerate(L):
        if x != "存储":
            continue
        for j in range(i + 1, min(i + 10, len(L))):
            y = L[j]
            m = re.match(r"(\d+)\s*GB RAM", y)
            if m and not ram:
                ram = m.group(1)
            m2 = re.search(r"([\d\s/GB TB]+)ROM", y)
            if m2 and not rom_line:
                rom_line = m2.group(1)
        break
    out = []
    for rom in re.findall(r"(\d+)\s*(GB|TB)", rom_line):
        if ram:
            out.append(f"{ram}GB+{rom[0]}{rom[1]}")
    return out


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in recs}
    changed = 0

    for group, fn in ((VIVO, vivo_combos), (HUAWEI, huawei_combos)):
        for rid, rel in group.items():
            r = by_id.get(rid)
            p = ROOT / "_huawei_probe" / rel
            if not r or not p.exists():
                print(f"[跳过] {rid}（{'记录不存在' if not r else '渲染文件缺失'}）")
                continue
            combos = fn(lines_of(p))
            if not combos:
                print(f"[跳过] {rid} 页面未解析出容量")
                continue
            storage = " / ".join(combos)
            if storage == (r.get("storage") or "") and combos == (r.get("storageOptions") or []):
                continue
            print("=" * 66)
            print(f"{rid} {r['name']}")
            print(f"  旧 storage：{r.get('storage')}")
            print(f"  旧 options：{r.get('storageOptions')}")
            print(f"  新（官方逐档）：{storage}")
            changed += 1
            if not apply_now:
                continue
            r["storage"] = storage
            r["storageOptions"] = combos
            for f in r.get("fieldAudit") or []:
                if f.get("field") == "容量组合":
                    f["value"] = storage
                    f["valueAtAudit"] = storage
                    f["evidenceText"] = "官方参数页「建议零售价」逐档：" + "；".join(combos)
            r["auditNotes"] = (r.get("auditNotes") or []) + [
                f"{TODAY} 容量组合按官方参数页建议零售价逐档重写（原 storage 与 storageOptions 不一致）"]

    if apply_now:
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已修正 {changed} 台")
    else:
        print(f"\n[预演] 将修正 {changed} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
