"""检查「官网有、库里没有」的遗漏机型（2026-12-12）。

做法：用 ZOL 全量机型表（`_jst/all_models.jsonl`，4991 行）做**发现**，
逐条与 `data/phones.json` 比对名字，列出可能在库外的新机。

重要边界：
- ZOL 是第三方源，**只能用来发现候选，不能作为入库依据**。
  任何候选要进库，仍须回到厂商官网逐字段核验（来源优先级硬规则）。
- ZOL 只给「机型名（RAM/ROM）」+ 一句卖点，没有年份、没有官网链接。
  本脚本用 pid 排序近似「新旧」（已校准：1.39M≈2021-09、1.90M≈2023-09、2.16M≈2025-09），
  pid 只用于排序与截断，不写进任何字段。

用法：python scripts/check_missing_models.py [--min-pid 2000000] [--limit 40]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
ZOL = ROOT / "_jst" / "all_models.jsonl"
OUT = ROOT / "reports" / "missing_models_20261212.json"

BRANDS = [
    ("HUAWEI", r"^(华为|HUAWEI)"),
    ("Honor", r"^(荣耀|HONOR)"),
    ("Xiaomi", r"^(小米|Redmi|红米|Xiaomi|MI\b)"),
    ("vivo", r"^(vivo|VIVO)"),
    ("iQOO", r"^(iQOO|IQOO)"),
    ("OPPO", r"^(OPPO|oppo)"),
    ("OnePlus", r"^(一加|OnePlus|ONEPLUS)"),
    ("Samsung", r"^(三星|Samsung|SAMSUNG)"),
    ("realme", r"^(realme|真我|REALME)"),
    ("Apple", r"^(Apple|苹果|iPhone)"),
    ("nubia", r"^(努比亚|nubia|NUBIA|红魔|RedMagic)"),
    ("Motorola", r"^(摩托罗拉|Motorola|MOTOROLA|moto)"),
    ("MEIZU", r"^(魅族|MEIZU)"),
    ("ZTE", r"^(中兴|ZTE)"),
    ("ASUS", r"^(华硕|ASUS|ROG)"),
    ("WIKO", r"^(WIKO|wiko)"),
    ("Coolpad", r"^(酷派|Coolpad)"),
    ("Maimang", r"^(麦芒|Maimang)"),
]

NOISE = [
    r"[（(][^）)]*\d+\s*(?:GB|TB)[^）)]*[）)]",   # (12GB/256GB)
    r"[（(](?:全网通|5G|4G|官方标配|标准版)[）)]",
    r"\s*5G\s*$", r"\s*4G\s*$",
    r"\s+", r"[·・\-—_]",
]


BRAND_WORDS = ["华为", "荣耀", "小米", "红米", "一加", "三星", "苹果", "努比亚", "红魔",
               "摩托罗拉", "魅族", "中兴", "华硕", "真我", "麦芒", "酷派", "鼎桥",
               "HUAWEI", "HONOR", "Xiaomi", "Redmi", "OPPO", "OnePlus", "Samsung",
               "Apple", "vivo", "iQOO", "realme", "nubia", "Motorola", "MEIZU", "ZTE", "ASUS"]


def norm(s: str) -> str:
    s = s.strip()
    # 品牌词在库内名与 ZOL 名里出现位置不一致（库内常写「HUAWEI Mate 90 Pro」），先统一剥掉
    changed = True
    while changed:
        changed = False
        for w in BRAND_WORDS:
            if s.lower().startswith(w.lower()):
                s = s[len(w):].strip(" -·")
                changed = True
    for p in NOISE:
        s = re.sub(p, "", s, flags=re.I)
    s = s.replace("＋", "+").replace("（", "(").replace("）", ")")
    return s.lower().strip()


def brand_of(raw: str) -> tuple[str, str]:
    for name, pat in BRANDS:
        m = re.match(pat, raw, flags=re.I)
        if m:
            return name, raw[m.end():].strip()
    return "其他", raw


def main() -> int:
    min_pid = 2_000_000
    limit = 40
    for i, a in enumerate(sys.argv):
        if a == "--min-pid":
            min_pid = int(sys.argv[i + 1])
        if a == "--limit":
            limit = int(sys.argv[i + 1])

    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    have: dict[str, set[str]] = {}
    for r in recs:
        have.setdefault(r["brand"].lower(), set()).add(norm(r["name"]))

    rows = [json.loads(l) for l in ZOL.read_text(encoding="utf-8").splitlines() if l.strip()]
    seen = set()
    missing = []
    for r in rows:
        pid = int(r["pid"])
        if pid < min_pid:
            continue
        raw = r["raw"]
        brand, rest = brand_of(raw)
        name = re.split(r"[（(，,]", rest)[0].strip()
        key = (brand, norm(name))
        if key in seen:
            continue
        seen.add(key)
        # 库里同品牌有没有这台（按归一化名精确匹配）
        if norm(name) in have.get(brand.lower(), set()):
            continue
        missing.append({"brand": brand, "name": name, "pid": pid, "raw": raw[:80]})

    missing.sort(key=lambda x: -x["pid"])
    by_brand: dict[str, int] = {}
    for m in missing:
        by_brand[m["brand"]] = by_brand.get(m["brand"], 0) + 1

    print(f"库内品牌/机型数：{ {k: len(v) for k, v in have.items()} }")
    print(f"ZOL pid≥{min_pid} 且库内没有的候选：{len(missing)} 条")
    for b, n in sorted(by_brand.items(), key=lambda x: -x[1]):
        print(f"  {b:9s}{n}")
    print("\n按 pid 倒序前 25 条（仅候选，未核验）：")
    for m in missing[:25]:
        print(f"  {m['pid']}  {m['brand']:8s}{m['name']}")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"minPid": min_pid, "count": len(missing),
                               "byBrand": by_brand, "items": missing},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n明细写入 {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
