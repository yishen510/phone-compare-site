#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第十六批：红魔 10S Pro（2026-12-28）。

口径（沿用 11S Pro 先例）：
- 硬件 7 项：红魔海外官方规格页（redmagic.gg/pages/redmagic-10s-pro-specs，英文原文，与国行一致：
  6.85" 2688×1216 144Hz / 骁龙8至尊领先版 4.47GHz / 7050mAh / 80W / 229g）+ 国行商城容量组合原文
  （nubia.com/product/s/2906 商品页「选择版本 12GB+256GB 16GB+512GB」）。
- 官网规格页不含上市日期：日期按可豁免字段登记（发布/开售 2025-05-26 见新华网、腾讯新闻报道）。
- 官网商城现价 12GB+256GB ¥4299（已降价），首发价取发布报道两家一致口径：¥4,999（12GB+256GB）
  → verified_press_price（7 已核 + 1 豁免 + 媒体价）。

快照：_huawei_probe/specs/rm/redmagic-10s-pro.txt（全球官网规格页）、store_10spro.txt（国行商城渲染文本）
运行：python scripts/audit_redmagic_10spro_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "rm"
TODAY = "2026-12-28"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"

SPEC_URL = "https://redmagic.gg/pages/redmagic-10s-pro-specs"
STORE_URL = "https://www.nubia.com/product/s/2906"

TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / f"{key}.txt"
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[key] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[key]


def verify(snap_key: str, field: str, frags: list[str]) -> str:
    t = load(snap_key)
    for f in frags:
        nf = re.sub(r"\s+", " ", f).strip()
        if nf not in t:
            raise SystemExit(f"[中止] {field} 片段未命中：{f!r}")
    return "；".join(frags) + "（红魔官网原文摘录）"


CASE = dict(
    id="nubia-10s-pro-std", name="红魔 10S Pro",
    type="游戏性能旗舰", bestFor=["游戏性能", "续航", "屏幕"],
    selling="红魔 10S Pro（骁龙8至尊领先版 4.47GHz + 红芯R3 Pro、6.85 英寸 1.5K 144Hz 悟空屏、7050mAh、80W）",
    display="6.85 英寸 BOE Q9+ FHD+ AMOLED 全面屏（屏下前摄）· 2688×1216（1.5K）· 最高 144Hz · 2000nits 峰值亮度",
    chip="高通骁龙 8 至尊领先版（4.47GHz）+ 红芯 R3 Pro",
    cameraRear="5000 万像素主摄（OV50E40，1/1.55\"，7P，F1.88，OIS）+ 5000 万像素超广角（OV50D40，1/2.88\"，6P，F2.0）+ 200 万像素微距",
    cameraFront="1600 万像素屏下摄像头（OV16EQ，1/2.77\"，5P，F2.0）",
    battery="7050mAh（双电芯）",
    charging="80W 有线快充",
    weight="229g", storage="12GB+256GB / 16GB+512GB",
    storageOptions=["12GB+256GB", "16GB+512GB"],
    os="REDMAGIC OS 10.5（Android 15）", dims="163.42 × 76.14 × 8.9mm",
    price=4999, quote="12GB+256GB",
    price_text="发布会口径首发价（12GB+256GB 4999 元 / 16GB+512GB 5499 元），非当前售价；官网商城现价 12GB+256GB 已降至 ¥4,299",
    date_display="2025年5月26日发布并开售（媒体口径，官网规格页未列）", launch_month="2025-05",
    price_urls=["https://www.news.cn/tech/20250526/d382fdfd1a8542deafece2664007b587/c.html",
                "https://news.qq.com/rain/a/20250527A043E300"],
    price_ev=("新华网 2025-05-26：红魔10S Pro 黑暗量子配色 12+256GB 版本售价 4999 元（国补后 4499 元），"
              "16+512GB 版本售价 5499 元；腾讯新闻 2025-05-27：5月26日红魔10S Pro 系列正式发布，售价 4999 元起。"),
    price_src_name="新华网 / 腾讯新闻（口径一致：12GB+256GB 4999 元）",
    frags={
        "屏幕": ["Size: 6.853 Inch BOE Q9+ FHD+", "Refresh Rate: Up to 144Hz", "Resolution: 2688x1216 Pixels",
                "Type: AMOLED", "Brightness: 2000 Nits Max Brightness"],
        "处理器": ["Snapdragon 8 Elite Leading version", "CPU Core Frequency Increased to 4.47Ghz",
                "GPU: Adreno™ RedCore R3 Pro"],
        "影像": ["Rear Camera Resolution: 50MP+50MP+2MP", "Sensor: OV50E40, 1/1.55\", 7P F1.88",
                "OV50D40, 1/2.88\", 6P F2.0", "Front Camera Resolution: 16MP, AI Algorithm Enhancement"],
        "电池": ["Battery: 7050mAh Dual Cell Battery"],
        "充电": ["Quick Charger: 80W"],
        "重量": ["Weight: 229g", "Height: 163.42mm"],
    },
    store_frags=["红魔10SPro 黑暗量子 12GB+256GB", "选择版本 12GB+256GB 16GB+512GB"],
    store_ev="红魔10SPro 黑暗量子 12GB+256GB；选择版本 12GB+256GB 16GB+512GB（红魔官方商城商品页原文）",
)

DATE_REASON = ("红魔官网规格页（redmagic.gg）不含上市/开售日期字段；国行商城商品页只有现价与卖点、无发布日期。"
               "发布与开售时间（2025年5月26日）见新华网、腾讯新闻报道，按可豁免字段登记并在展示处标注媒体口径。")


def detail_specs(c: dict) -> list[dict]:
    price_short = f"¥{c['price']:,}（{c['quote']}，媒体口径）"
    return [
        {"group": "基本参数", "items": [
            ["产品名称", c["name"]], ["操作系统", c["os"]],
            ["首发参考价", price_short], ["发布/开售", c["date_display"]],
        ]},
        {"group": "屏幕", "items": [["屏幕", c["display"]]]},
        {"group": "性能与存储", "items": [["处理器", c["chip"]], ["容量组合", c["storage"]]]},
        {"group": "影像", "items": [["后置摄像头", c["cameraRear"]], ["前置摄像头", c["cameraFront"]]]},
        {"group": "电池与充电", "items": [["电池", c["battery"]], ["充电", c["charging"]]]},
        {"group": "尺寸与重量", "items": [["机身尺寸", c["dims"]], ["重量", c["weight"]]]},
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    idx = {r.get("id"): i for i, r in enumerate(records)}
    if CASE["id"] not in idx:
        raise SystemExit(f"[中止] 库里找不到 {CASE['id']}")
    rec = records[idx[CASE["id"]]]
    c = CASE
    fa: list[dict] = []
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量"]:
        val = {
            "屏幕": c["display"], "处理器": c["chip"],
            "影像": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
            "电池": c["battery"], "充电": c["charging"], "重量": c["weight"],
        }[fname]
        ev = verify("redmagic-10s-pro", fname, c["frags"][fname])
        fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                   "sourceUrl": SPEC_URL, "evidenceText": ev,
                   "note": "已核（红魔海外官网规格页英文原文；与国行卖点/参数一致）"})
    # 容量组合：取国行商城商品页原文
    ev = verify("store_10spro", "容量组合", c["store_frags"])
    fa.append({"field": "容量组合", "value": c["storage"], "valueAtAudit": c["storage"],
               "status": VERIFIED, "sourceUrl": STORE_URL, "evidenceText": c["store_ev"],
               "note": "已核（红魔官方商城国行商品页原文；仅列在售版本 12GB+256GB / 16GB+512GB）"})
    fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
               "status": UNVERIFIED, "sourceUrl": SPEC_URL,
               "evidenceText": "红魔官网规格页与国行商品页均不含上市/开售日期字段；日期仅见新华网、腾讯新闻报道。",
               "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
    price_val = f"¥{c['price']:,}（{c['quote']}，发布会口径）"
    fa.append({"field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
               "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
               "evidenceText": c["price_ev"],
               "note": "官网商城现价已降至 4299 元；首发价取发布会报道两家媒体一致口径，界面标注「媒体价」"})

    specs = detail_specs(c)
    rec.update({
        "name": c["name"], "type": c["type"],
        "display": c["display"], "chip": c["chip"],
        "camera": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": c["storage"], "os": c["os"],
        "storageOptions": list(c["storageOptions"]),
        "priceCN": c["price"], "priceText": c["price_text"],
        "selling": c["selling"], "bestFor": list(c["bestFor"]),
        "source": SPEC_URL, "sourceName": "红魔海外官网规格页 + 红魔官方商城国行商品页",
        "verified": True,
        "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
        "priceType": "press_reported_launch",
        "dataNote": f"{TODAY} 官网核验：屏幕/处理器/影像/电池/充电/重量 按红魔海外官网规格页原文逐片段核对，"
                    f"容量组合按红魔官方商城国行商品页原文；官网不列日期（豁免，媒体口径），"
                    f"官网商城现价 4299 元、首发价 4999 元取发布会报道（媒体价展示）。",
        "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
        "priceSourceName": c["price_src_name"],
        "quoteTargetStorage": c["quote"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": SPEC_URL, "specSourceName": "红魔海外官网 REDMAGIC 10S Pro 规格页（英文原文）+ 国行商城版本",
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "正式发布/开售日期", "reason": DATE_REASON,
                             "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })
    old = list(rec.get("auditNotes") or [])
    auto_note = next((n for n in old if "自动监测发现" in n), None)
    rec["auditNotes"] = ([auto_note] if auto_note else []) + [
        f"{TODAY} 官网转人工终审：屏幕/处理器/影像/电池/充电/重量 按红魔海外官网规格页原文，容量组合按红魔官方商城国行商品页原文（快照落盘逐片段校验）",
        f"{TODAY} 官网不列日期（可豁免，媒体口径 2025-05-26 发布并开售）；官网商城现价 12GB+256GB ¥4299，首发价取发布会报道 ¥4999（媒体价）",
        f"{TODAY} 档位 verified_press_price（7 项已核 + 1 项豁免 + 媒体价），可参与排名与推荐",
    ]
    (DETAIL / f"{c['id']}.json").write_text(
        json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print(f"[OK] {c['id']} {c['name']}：verified_press_price，¥{c['price']:,}（{c['quote']}）")
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
