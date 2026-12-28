#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第十八批：红魔 9 Pro（2026-12-28）。

来源：红魔中国官网国行参数文字页 https://www.nubia.com/product/detail/1858/2556?type=params （静态文本，html.unescape 后匹配）。
- 6 项硬件（屏幕/处理器/影像/电池/充电/重量）+ 容量组合均取该页原文；
- 官网参数页不含上市日期：日期按可豁免登记（2023-11-23 发布、11-28 开售，媒体口径）；
- 首发价 ¥4,399（8GB+256GB）：新浪科技 + IT之家（网易号转载）一致口径 → verified_press_price。

快照：_huawei_probe/specs/rm/cn_9pro_params.txt
运行：python scripts/audit_redmagic_9pro_20261228.py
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

SPEC_URL = "https://www.nubia.com/product/detail/1858/2556?type=params"

TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / f"{key}.txt"
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[key] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[key]


def verify(field: str, frags: list[str]) -> str:
    t = load("cn_9pro_params")
    for f in frags:
        nf = re.sub(r"\s+", " ", f).strip()
        if nf not in t:
            raise SystemExit(f"[中止] {field} 片段未命中：{f!r}")
    return "；".join(frags) + "（红魔中国官网国行参数页原文摘录）"


CASE = dict(
    id="redmagic-9p", name="红魔 9 Pro",
    type="游戏性能旗舰", bestFor=["游戏性能", "续航", "影像"],
    selling="红魔 9 Pro（第三代骁龙8 + 红芯R2 Pro、6.8 英寸 2480×1116 120Hz 屏下全面屏、6500mAh、80W）",
    display="6.8 英寸 京东方 Q9+ 第五代屏下超竞全面屏 · 2480×1116 · 120Hz · 1600nit 峰值亮度",
    chip="高通骁龙 8 Gen 3（第三代骁龙 8）+ 红芯 R2 Pro",
    cameraRear="5000 万像素主摄（三星 GN5，1/1.57\"，OIS 光学防抖）+ 5000 万像素超广角（三星 JN1）",
    cameraFront="1600 万像素屏下摄像头（屏下算法 4.0）",
    battery="6500mAh",
    charging="80W（支持充电分离）",
    weight="229g", storage="8GB+256GB / 12GB+256GB / 12GB+512GB",
    storageOptions=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
    os="REDMAGIC OS 9.0（Android）", dims="163.98 × 76.35 × 8.9mm",
    price=4399, quote="8GB+256GB",
    price_text="发布会口径首发价（8GB+256GB 4399 元 / 12GB+256GB 4799 元 / 12GB+512GB 5199 元），非当前售价；官网商城该机已下架",
    date_display="2023年11月23日发布，11月28日10:00开售（媒体口径，官网参数页未列）", launch_month="2023-11",
    price_urls=["https://tech.sina.com.cn/mobile/2023-11-23/doc-imzvreks5489979.shtml",
                "https://www.163.com/dy/article/IK874UE50511B8LM.html"],
    price_ev=("新浪科技 2023-11-23：红魔 9 Pro 系列正式发布，售价 4399 元起，11 月 28 日 10 点开售；"
              "IT之家（网易号转载）同日：红魔 9 Pro 暗夜骑士 8+256GB 4399 元、12+256GB 4799 元、12+512GB 5199 元。"),
    price_src_name="新浪科技 / IT之家（口径一致：8GB+256GB 4399 元）",
    frags={
        "屏幕": ["红魔9Pro 参数表", "第五代屏下超竞全面屏", "6.8英寸 2480*1116 120Hz", "京东方Q9+", "屏幕峰值亮度 1600nit"],
        "处理器": ["芯片 骁龙8GEN3", "红芯R2 PRO"],
        "影像": ["主摄 5000万 三星GN5 1/1.57 OIS光学防抖", "超广角 5000万像素 三星JN1", "前置屏下 1600万像素 屏下算法4.0"],
        "电池": ["电池容量 6500mAh（红魔9Pro+为5500mAh）"],
        "充电": ["充电规格 80W（红魔9Pro+为165W）", "支持充电分离"],
        "重量": ["163.98×76.35×8.9mm，229g"],
        "容量组合": ["内存版本 8GB+256GB/12GB+256GB/12GB+512GB"],
    },
)

DATE_REASON = ("红魔中国官网国行参数页（nubia.com/product/detail/1858/2556?type=params）只列参数，不含上市/开售日期。"
               "发布与开售时间（2023-11-23 发布、11-28 开售）见新浪科技、IT之家报道，按可豁免字段登记并在展示处标注媒体口径。")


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
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
        val = {
            "屏幕": c["display"], "处理器": c["chip"],
            "影像": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
            "电池": c["battery"], "充电": c["charging"], "重量": c["weight"],
            "容量组合": c["storage"],
        }[fname]
        ev = verify(fname, c["frags"][fname])
        fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                   "sourceUrl": SPEC_URL, "evidenceText": ev,
                   "note": "已核（红魔中国官网国行参数文字页原文；快照落盘逐片段校验）"})
    fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
               "status": UNVERIFIED, "sourceUrl": SPEC_URL,
               "evidenceText": "红魔中国官网国行参数页不含上市/开售日期字段；日期仅见新浪科技、IT之家报道。",
               "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
    price_val = f"¥{c['price']:,}（{c['quote']}，发布会口径）"
    fa.append({"field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
               "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
               "evidenceText": c["price_ev"],
               "note": "官网商城该机已下架无价；首发价取发布会报道两家媒体一致口径，界面标注「媒体价」"})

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
        "source": SPEC_URL, "sourceName": "红魔中国官网国行参数文字页",
        "verified": True,
        "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
        "priceType": "press_reported_launch",
        "dataNote": f"{TODAY} 官网核验：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按红魔中国官网国行参数页原文逐片段核对；"
                    f"官网不列日期（豁免，媒体口径），首发价 4399 元取发布会报道（媒体价展示）。",
        "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
        "priceSourceName": c["price_src_name"],
        "quoteTargetStorage": c["quote"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": SPEC_URL, "specSourceName": "红魔中国官网 红魔9Pro 参数表（国行原文）",
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "正式发布/开售日期", "reason": DATE_REASON,
                             "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })
    old = list(rec.get("auditNotes") or [])
    auto_note = next((n for n in old if "自动监测发现" in n), None)
    rec["auditNotes"] = ([auto_note] if auto_note else []) + [
        f"{TODAY} 官网转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按红魔中国官网国行参数文字页原文核验（快照落盘逐片段校验）",
        f"{TODAY} 官网不列日期（可豁免，媒体口径 2023-11-23 发布、11-28 开售）；官网商城已下架，首发价取发布会报道 ¥4399（媒体价）",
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
