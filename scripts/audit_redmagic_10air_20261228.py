#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第十七批：红魔 10 Air（2026-12-28）。

口径同 10S Pro：
- 硬件 6 项：红魔海外官网规格页 redmagic.gg/pages/redmagic-10-air-specs（英文原文；与国行一致：
  6.8" 2480×1116 120Hz AMOLED / 骁龙8 Gen3 3.3GHz + 红芯R3 / 50MP+50MP+16MP / 6000mAh / 80W / 205g，
  均与国行发布会报道、百度百科口径一致）。
- 容量组合：国行商城 nubia.com/product/s/2874 渲染文本「选择版本 12GB+256GB 16GB+512GB」。
- 日期豁免：发布并开售 2025-04-16（新华网、新浪 C114 报道）。
- 首发价取发布报道一致口径：¥3,499（12GB+256GB，国补到手 2999 元）；官网商城现价 ¥2,699。
  → verified_press_price（7 已核 + 1 豁免 + 媒体价）。

快照：_huawei_probe/specs/rm/redmagic-10-air.txt、store_10air.txt
运行：python scripts/audit_redmagic_10air_20261228.py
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

SPEC_URL = "https://redmagic.gg/pages/redmagic-10-air-specs"
STORE_URL = "https://www.nubia.com/product/s/2874"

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
    id="nubia-10-air", name="努比亚红魔 10 Air",
    type="轻薄游戏旗舰", bestFor=["轻薄", "游戏性能", "续航"],
    selling="红魔 10 Air（第三代骁龙8 + 红芯R3、6.8 英寸悟空全面屏、6000mAh、80W、7.85mm/205g）",
    display="6.8 英寸 AMOLED 悟空全面屏（屏下前摄）· 2480×1116 · 最高 120Hz · 1600nits 峰值亮度",
    chip="第三代骁龙 8（3.3GHz）+ 红芯 R3",
    cameraRear="5000 万像素主摄（OV50E40，F1.88，OIS）+ 5000 万像素超广角（OV50D40，F2.05）",
    cameraFront="1600 万像素屏下摄像头（OV16EQ，F2.0）",
    battery="6000mAh",
    charging="80W 快充",
    weight="205g", storage="12GB+256GB / 16GB+512GB",
    storageOptions=["12GB+256GB", "16GB+512GB"],
    os="REDMAGIC OS 10（Android）", dims="164.3 × 76.6 × 7.85mm",
    price=3499, quote="12GB+256GB",
    price_text="发布会口径首发价（12GB+256GB 3499 元，国补到手 2999 元；16GB+512GB 4199 元），非当前售价；官网商城现价 12GB+256GB 为 ¥2,699",
    date_display="2025年4月16日发布并开售（媒体口径，官网规格页未列）", launch_month="2025-04",
    price_urls=["https://www.news.cn/tech/20250416/5f36d3cb5f0b43a29fe4ecae6fe8007b/c.html",
                "https://finance.sina.cn/tech/2025-04-16/detail-inetkans6824891.d.html"],
    price_ev=("新华网 2025-04-16：红魔10 Air 12+256GB 疾影黑/霜刃白 售价 3499 元（国补到手价 2999 元），"
              "16+512GB 售价 4199 元（国补后 3699 元）；新浪财经（C114）同日报道与之一致：12+256GB 售价 3499 元。"),
    price_src_name="新华网 / 新浪财经（C114）（口径一致：12GB+256GB 3499 元）",
    frags={
        "屏幕": ["Size: 6.8 Inch AMOLED", "Refresh Rate: Up to 120 Hz", "Resolution: 2480 x 1116 Pixels",
                "Brightness: 1600 Nits Max Brightness"],
        "处理器": ["Hardware Snapdragon 8 Gen 3", "CPU Core Frequency up to 3.3Ghz", "GPU: Adreno™ Red Core 3"],
        "影像": ["Resolution: 50MP+50MP", "Aperture: 1.88, 2.05", "OIS Optical Image Stabilization",
                "Front Camera: Sensor: OV16EQ"],
        "电池": ["Battery: 6000mAh"],
        "充电": ["Quick Charging: Supports up to 80W"],
        "重量": ["Weight: 205g", "Height: 164.3mm"],
    },
    store_frags=["红魔10 Air 疾影黑 12GB+256GB", "选择版本 12GB+256GB 16GB+512GB"],
    store_ev="红魔10 Air 疾影黑 12GB+256GB；选择版本 12GB+256GB 16GB+512GB（红魔官方商城商品页原文）",
)

DATE_REASON = ("红魔官网规格页（redmagic.gg）不含上市/开售日期字段；国行商城商品页只有现价与卖点、无发布日期。"
               "发布与开售时间（2025年4月16日）见新华网、新浪财经报道，按可豁免字段登记并在展示处标注媒体口径。")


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
        ev = verify("redmagic-10-air", fname, c["frags"][fname])
        fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                   "sourceUrl": SPEC_URL, "evidenceText": ev,
                   "note": "已核（红魔海外官网规格页英文原文；与国行发布会参数一致）"})
    verify("store_10air", "容量组合", c["store_frags"])
    fa.append({"field": "容量组合", "value": c["storage"], "valueAtAudit": c["storage"],
               "status": VERIFIED, "sourceUrl": STORE_URL, "evidenceText": c["store_ev"],
               "note": "已核（红魔官方商城国行商品页原文；在售版本 12GB+256GB / 16GB+512GB）"})
    fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
               "status": UNVERIFIED, "sourceUrl": SPEC_URL,
               "evidenceText": "红魔官网规格页与国行商品页均不含上市/开售日期字段；日期仅见新华网、新浪财经报道。",
               "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
    price_val = f"¥{c['price']:,}（{c['quote']}，发布会口径）"
    fa.append({"field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
               "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
               "evidenceText": c["price_ev"],
               "note": "官网商城现价 12GB+256GB 为 2699 元；首发价取发布会报道两家媒体一致口径，界面标注「媒体价」"})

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
        "dataNote": f"{TODAY} 官网核验：屏幕/处理器/影像/电池/充电/重量 按红魔海外官网规格页原文逐片段核对（与国行一致），"
                    f"容量组合按红魔官方商城国行商品页原文；官网不列日期（豁免，媒体口径），"
                    f"官网商城现价 2699 元、首发价 3499 元取发布会报道（媒体价展示）。",
        "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
        "priceSourceName": c["price_src_name"],
        "quoteTargetStorage": c["quote"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": SPEC_URL, "specSourceName": "红魔海外官网 REDMAGIC 10 Air 规格页（英文原文）+ 国行商城版本",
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
        f"{TODAY} 官网不列日期（可豁免，媒体口径 2025-04-16 发布并开售）；官网商城现价 12GB+256GB ¥2699，首发价取发布会报道 ¥3499（媒体价）",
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
