#!/usr/bin/env python3
"""OPPO 待审机型可行性清单：官方规格页 + 官方价可得性。

结论前提（已实测）：
- oppo.com 的 /specs/ 页是 SPA，必须**渲染**才有参数；无效 slug 返回 404，可用于快速探测
- 官网产品页**不放价**；官方价只在「机型对比页」上，且只覆盖在售少数机型
- 官网新闻中心只发企业新闻，不含价格
"""
from __future__ import annotations
import json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
OUT = ROOT / "issues" / "oppo_remaining_20261209.md"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

OFFICIAL_PRICE = {"Reno17 Pro": 4199, "Reno17": 3599, "Reno16 Pro": 4499}  # 对比页实读


def slugs(name: str):
    n = name.replace("OPPO ", "").strip()
    base = re.sub(r"[^A-Za-z0-9 ]", "", n).lower().replace(" ", "-")
    out = []
    if "Find" in n:
        fam = "series-find-x" if "X" in n else "series-find-n"
        out += [f"{fam}/{base}", f"{fam}/{base.replace('-', '')}"]
    elif n.startswith("Reno"):
        out += [f"series-reno/{base}", f"series-reno/{base.replace('-', '')}"]
    elif n.startswith(("A", "K")):
        out += [f"series-{n[0].lower()}/{base}", f"series-{n[0].lower()}/{base.replace('-', '')}"]
    return list(dict.fromkeys(out))


def exists(path: str):
    try:
        r = urllib.request.urlopen(urllib.request.Request(
            f"https://www.oppo.com/cn/smartphones/{path}/specs/", headers=UA), timeout=12)
        return r.status == 200
    except Exception:  # noqa: BLE001
        return False


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    pend = [x for x in data if x.get("brand") == "OPPO"
            and x.get("auditStatus") not in ("verified", "verified_press_price")]
    rows = []
    for p in pend:
        url = None
        for s in slugs(p["name"]):
            if exists(s):
                url = f"https://www.oppo.com/cn/smartphones/{s}/specs/"
                break
        rows.append((p["id"], p["name"], p.get("priceCN"), url,
                     OFFICIAL_PRICE.get(p["name"].replace("OPPO ", ""))))

    ok_spec = [r for r in rows if r[3]]
    no_spec = [r for r in rows if not r[3]]
    with_price = [r for r in ok_spec if r[4]]

    L = ["# OPPO 待审机型可行性清单（2026-12-09）", "",
         f"待审 **{len(pend)} 台**：有官方规格页 **{len(ok_spec)}** 台，无 **{len(no_spec)}** 台；"
         f"其中能拿到**官方价**的仅 **{len(with_price)}** 台。", "",
         "## 结论先说", "",
         "OPPO 的瓶颈**不在硬件**，在价格：",
         "- 规格页（渲染后）能给出屏幕/芯片/电池/充电/重量/容量 → 硬件可官方核验",
         "- 但官网产品页**不放价**，官方价只在「机型对比页」，当前仅 3 台在售机型有「上市官方价」",
         "- 官网新闻中心只发企业新闻，不含价格",
         "",
         "因此其余机型只能走**媒体价档**（硬件仍须官方页 + 价格需 ≥2 家媒体一致），成本高。", "",
         "## 一、有官方规格页 + 有官方价（可直接做）", "",
         "| id | 机型 | 官方价 | 规格页 |", "|---|---|---|---|"]
    for pid, name, price, url, op in with_price:
        L.append(f"| `{pid}` | {name} | ¥{op:,} | {url} |")
    if not with_price:
        L += ["", "> 待审机型里**没有一台**能拿到官方价：对比页在售的 Reno17 / Reno17 Pro / Reno16 Pro "
              "此前已入库（已过审），不在待审列表内。", ""]
    L += ["", "## 二、有官方规格页、缺官方价（需媒体价或等官网放价）", "",
          "| id | 机型 | 库内价 | 规格页 |", "|---|---|---|---|"]
    for pid, name, price, url, op in ok_spec:
        if op:
            continue
        L.append(f"| `{pid}` | {name} | {price if price else '—'} | {url} |")
    L += ["", "## 三、无官方规格页（硬件无法官方核验）", "", "| id | 机型 | 库内价 |", "|---|---|---|"]
    for pid, name, price, _u, _o in no_spec:
        L.append(f"| `{pid}` | {name} | {price if price else '—'} |")
    L += ["", "## 注意", "",
          "- `oppo-x8sp`（Find X8s+）与 `oppo-x8s` 命中同一个规格页，需确认 X8s+ 是否有独立页面；"
          "`oppo-reno-12` 与 `oppo-reno-12-std` 同样命中 reno12 页。",
          "- 无规格页的 7 台多为 A/K 入门系列，官网可能只保留在售机型页面。", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(L), encoding="utf-8")
    print(f"有规格页 {len(ok_spec)} / 无 {len(no_spec)} / 有官方价 {len(with_price)}")
    print("清单 →", OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
