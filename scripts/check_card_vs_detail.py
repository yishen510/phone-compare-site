"""卡片字段 vs 详情规格（specs）一致性检查：用户点开详情会和卡片对不上吗？

起因：
  列表卡片上的影像/电池/重量来自「审计时逐条核过的官方页面」，
  而详情页那张参数表是从中关村在线抓的（specSource 记着）。
  两者来源不同，很容易出现「卡片写 2 亿主摄、详情写 1 亿」这种当面打架。
  用户点开就能看见，属于必须收口的一类。

只比「解析无歧义」的两项：
  电池 与 重量。
为什么不比影像和处理器：
  卡片写「骁龙 8 至尊版」、详情写「高通 骁龙 8 Elite」，是两种生态的叫法不是错；
  卡片写「2 亿长焦」、详情写「20000 万像素」，句式不同但数一样。
  这类差异要靠人工读原文判断，塞进自动检查只会制造几百条假警报（实测首版 200 条里九成是这类）。

比对项：
  影像  → 摄像头「像素」里的万像素集合
  电池  → 电池「电池容量」的 mAh
  重量  → 外形「重量」的克数
  处理器 → 硬件「CPU型号」
  容量  → 硬件 RAM/ROM 档位

用法：python scripts/check_card_vs_detail.py [--limit n]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"

VERIFIED = ("verified", "verified_press_price")
LIMIT = None
if "--limit" in sys.argv:
    LIMIT = int(sys.argv[sys.argv.index("--limit") + 1])

records = json.loads(CATALOG.read_text(encoding="utf-8"))
targets = [r for r in records if r.get("auditStatus") in VERIFIED]


def spec_value(r: dict, group_kw: str, item_kw: str) -> str:
    for g in r.get("specs") or []:
        if group_kw not in str(g.get("group") or ""):
            continue
        for item in g.get("items") or []:
            if len(item) >= 2 and item_kw in str(item[0]):
                return str(item[1])
    return ""


def mpixels(text: str) -> set[int]:
    """抽出所有「N万像素」的 N（含 2000万 这类）。"""
    out = set()
    for m in re.finditer(r"([\d.]+)\s*亿\s*像素", text):
        out.add(int(float(m.group(1)) * 10000))
    for m in re.finditer(r"(\d{3,4})\s*万(?:像素)?", text):
        out.add(int(m.group(1)))
    return {x for x in out if 100 <= x <= 30000}


def mah(text: str) -> int:
    m = re.search(r"(\d{3,5})\s*mAh", text, re.I)
    return int(m.group(1)) if m else 0


def grams(text: str) -> float:
    m = re.search(r"(\d{2,3}(?:\.\d)?)\s*(?:g|克)", text)
    return float(m.group(1)) if m else 0.0


def all_values(text: str, pattern: str, cast=float) -> set:
    """卡片常按配色/版本列多个值（摄夜 225g / 其余 229g），只取第一个会误判。"""
    return {cast(m.group(1)) for m in re.finditer(pattern, str(text or ""))}


CHIP_ALIAS = [
    # (卡片写法, 详情/英文写法) —— 同芯片不同叫法，不当作不一致
    ("第六代骁龙8超级至尊版", "8eliteextremegen6"),
    ("第五代骁龙8至尊版", "8elitegen5"),
    ("骁龙8至尊版", "8elite"),
    ("骁龙8s至尊版", "8selite"),
    ("第三代骁龙8s", "8sgen3"),
    ("第三代骁龙8", "8gen3"),
    ("第四代骁龙8s", "8sgen4"),
    ("第四代骁龙7", "7gen4"),
    ("第五代骁龙6", "6gen5"),
    ("第二代骁龙8", "8gen2"),
    ("天玑9600M", "9600m"),
    ("天玑9600", "9600"),
]


def chip_key(s: str) -> str:
    """把「骁龙 8 至尊版」「高通 骁龙 8 Elite」这类同芯片不同写法压成同一个 key。"""
    raw = norm_chip(s)
    for cn, en in CHIP_ALIAS:
        cn_key = norm_chip(cn)
        if cn_key and cn_key in raw:
            return en
    return raw


def norm_chip(s: str) -> str:
    s = str(s or "")
    s = re.sub(r"更多.*$", "", s)
    s = re.sub(r"手机>.*$", "", s)
    s = re.sub(r"[\s®™（）()\-]", "", s)
    s = s.replace("移动平台", "").replace("处理器", "").replace("旗舰芯", "")
    return s.lower()


rows = []
for r in targets:
    rid = r.get("id")
    # 电池
    cb, db = mah(str(r.get("battery") or "")), mah(spec_value(r, "电池", "电池容量"))
    card_bats = all_values(str(r.get("battery") or ""), r"(\d{3,5})\s*mAh", int)
    if cb and db and cb != db and db not in card_bats:
        rows.append((rid, "电池", f"卡片 {cb}mAh vs 详情 {db}mAh"))
    # 重量
    cw, dw = grams(str(r.get("weight") or "")), grams(spec_value(r, "外形", "重量"))
    card_ws = all_values(str(r.get("weight") or ""), r"(\d{2,3}(?:\.\d)?)\s*(?:g|克)")
    if cw and dw and abs(cw - dw) >= 3 and dw not in card_ws:
        rows.append((rid, "重量", f"卡片 {cw}g vs 详情 {dw}g"))
if LIMIT:
    rows = rows[:LIMIT]

print(f"体检 {len(targets)} 台，命中 {len(rows)} 处卡片/详情口径不一\n")
for cat in ["电池", "重量"]:
    sub = [x for x in rows if x[1] == cat]
    if not sub:
        continue
    print(f"== {cat}（{len(sub)}）")
    for rid, _, msg in sub[:14]:
        print("   -", f"{rid}: {msg}")
    if len(sub) > 14:
        print(f"   …还有 {len(sub)-14} 条")
    print()
sys.exit(1 if rows else 0)
