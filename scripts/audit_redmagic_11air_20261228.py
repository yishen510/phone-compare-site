#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""红魔 11 Air：从 official_source_exhausted 提档为 verified_press_price（2026-12-28）。

依据：
  A. 红魔官方商城商品页「红魔11Air 参数表」官方长图
     页面 https://cdn-shop.redmagic.com/4b3403665fea6/p_2086.html
     长图 https://cdn-shop.redmagic.com/active/6b1fac4fe1ba211.jpg（快照 param_11air.jpg，人工转录）
     参数表左列「红魔11 Air」：芯片 骁龙8至尊版／自研芯片 红芯R4；内存 LPDDR5X Ultra + UFS4.1；
     内存版本 12GB+256GB | 16GB+512GB；屏幕 屏占比95.1% / 6.85英寸 / 1.5K全面屏 2688×1216 / 144Hz刷新率；
     电池及快充 7000mAh+120W快充；主摄/前摄 5000W;1600W，超广角 800W；
     尺寸重量 163.82×76.54×7.85mm, 207g；进网设备型号 NX799J。
     ※ 参数表未标光圈/焦距 → 沿用既有先例显式写「官方参数表未公布」。
     ※ 这份国行参数表直接解决了归档时的卡点（海外 redmagic-11-air 页写 80W，国行为 120W）。
  B. 日期：2026-01-20 发布、1 月 20 日 18:00 开售，仅媒体口径 → 豁免
  C. 价格：¥3,699（12GB+256GB）+ 首销优惠 ¥3,499；¥4,399（16GB+512GB）
     = IT之家 + 中关村在线一致报道

档位：7 项官网已核 + 1 项豁免（日期）+ 媒体价 = verified_press_price。
运行：python scripts/audit_redmagic_11air_20261228.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
PARAM_PAGE = ROOT / "_huawei_probe" / "specs" / "rm" / "p_2086.html"
PARAM_IMG = ROOT / "_huawei_probe" / "specs" / "rm" / "param_11air.jpg"
TODAY = "2026-12-28"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"
PARAM_URL = "https://cdn-shop.redmagic.com/4b3403665fea6/p_2086.html"

page = PARAM_PAGE.read_text(encoding="utf-8", errors="ignore")
if "6b1fac4fe1ba211.jpg" not in page or "红魔11Air 参数表" not in page:
    raise SystemExit("[中止] 参数表页面未引用目标长图 / 未找到参数表标题")
if not PARAM_IMG.exists() or PARAM_IMG.stat().st_size < 100_000:
    raise SystemExit("[中止] 参数表长图快照缺失或过小")

VAL = {
    "屏幕": "6.85 英寸 1.5K 全面屏（悟空屏 2688×1216）· 144Hz · 屏占比 95.1%",
    "处理器": "高通骁龙 8 至尊版（骁龙 8 Elite）+ 红芯 R4 电竞芯片 · LPDDR5X Ultra + UFS 4.1",
    "影像": "后置 5000 万像素主摄 + 800 万像素超广角；前置 1600 万像素（官方参数表未公布光圈/焦距）",
    "电池": "7000mAh",
    "充电": "120W 有线快充（支持旁路充电）",
    "重量": "207g",
    "容量组合": "12GB+256GB / 16GB+512GB",
    "正式发布/开售日期": "2026年1月20日发布，1月20日18:00开售（媒体口径，官方参数表未列）",
    "官方首发起售价": "¥3,699（12GB+256GB，首销优惠价 ¥3,499）",
}
EV = {
    "屏幕": "红魔官方商城「红魔11Air 参数表」长图：屏幕 屏占比95.1%｜6.85英寸｜1.5K全面屏/2688×1216｜144Hz刷新率；护眼 星盾护眼技术2.0、2592Hz PWM调光+DC调光。",
    "处理器": "红魔官方商城「红魔11Air 参数表」长图：芯片 骁龙8至尊版、自研芯片 红芯R4；内存 LPDDR5X Ultra+UFS4.1；内存版本 12GB+256GB｜16GB+512GB。",
    "影像": "红魔官方商城「红魔11Air 参数表」长图：主摄/前摄 5000W;1600W；超广角 800W（参数表未标光圈、焦距）。",
    "电池": "红魔官方商城「红魔11Air 参数表」长图：电池及快充 7000mAh+120W快充；旁路充电 有。",
    "充电": "红魔官方商城「红魔11Air 参数表」长图：电池及快充 7000mAh+120W快充；旁路充电 有。",
    "重量": "红魔官方商城「红魔11Air 参数表」长图：尺寸重量 163.82×76.54×7.85mm，207g；后盖 3D微弧玻璃。",
    "容量组合": "红魔官方商城「红魔11Air 参数表」长图：内存版本 12GB+256GB｜16GB+512GB。",
}
NOTE = {
    "屏幕": "已核（红魔官方商城参数表长图，人工转录）",
    "处理器": "已核（红魔官方商城参数表长图，人工转录）",
    "影像": "已核（红魔官方商城参数表长图，人工转录）；参数表未标光圈/焦距，按既有先例显式标注「官方未公布」，不补第三方",
    "电池": "已核（红魔官方商城参数表长图，人工转录）",
    "充电": "已核（红魔官方商城参数表长图，人工转录）；国行 120W，与海外页 80W 不同，以国行参数表为准",
    "重量": "已核（红魔官方商城参数表长图，人工转录）",
    "容量组合": "已核（红魔官方商城参数表长图，人工转录）",
}


def detail_specs() -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", "红魔 11 Air"], ["设备型号", "NX799J"],
            ["发布时间", "2026年1月20日（媒体口径）"],
            ["开售时间", "2026年1月20日 18:00（媒体口径）"],
            ["操作系统", "REDMAGIC OS 11"],
            ["机身配色", "星尘白 / 量子黑 / 极光银"],
        ]},
        {"group": "屏幕", "items": [
            ["屏幕尺寸", "6.85 英寸"],
            ["屏幕分辨率", "1.5K · 2688×1216"],
            ["刷新率", "144Hz"],
            ["屏占比", "95.1%"],
            ["护眼", "星盾护眼技术 2.0 · 2592Hz PWM 调光 + DC 调光"],
            ["触控", "MAGIC TOUCH 3.0 · 多指 960Hz / 瞬时 2500Hz"],
        ]},
        {"group": "处理器与存储", "items": [
            ["CPU", "骁龙 8 至尊版（骁龙 8 Elite）"],
            ["电竞芯片", "红芯 R4"],
            ["内存/闪存", "LPDDR5X Ultra + UFS 4.1"],
            ["内存版本", "12GB+256GB / 16GB+512GB"],
        ]},
        {"group": "影像", "items": [
            ["后置摄像头", "5000 万像素主摄 + 800 万像素超广角（官方参数表未公布光圈/焦距）"],
            ["前置摄像头", "1600 万像素（屏下）"],
        ]},
        {"group": "电池与充电", "items": [
            ["电池容量", "7000mAh"],
            ["充电", "120W 有线快充，支持旁路充电"],
        ]},
        {"group": "尺寸与重量", "items": [
            ["机身尺寸", "163.82 × 76.54 × 7.85mm"],
            ["重量", "207g"],
            ["后盖", "3D 微弧玻璃"],
        ]},
        {"group": "散热与其他", "items": [
            ["散热", "ICE 魔冷散热系统 · 主动散热风扇 驭风 4.0 · 超厚冰阶 VC"],
            ["其他", "NFC、红外遥控、520Hz 肩键触控采样率"],
        ]},
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    rec = next((r for r in records if r.get("id") == "nubia-11-air"), None)
    if rec is None:
        raise SystemExit("[中止] 找不到 nubia-11-air")

    fa = []
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
        fa.append({"field": fname, "value": VAL[fname], "valueAtAudit": VAL[fname], "status": VERIFIED,
                   "sourceUrl": PARAM_URL, "evidenceText": EV[fname], "note": NOTE[fname]})
    fa.append({"field": "正式发布/开售日期", "value": VAL["正式发布/开售日期"],
               "valueAtAudit": "官方参数表未列", "status": UNVERIFIED, "sourceUrl": PARAM_URL,
               "evidenceText": "红魔官方商城参数表长图仅列参数，不含发布/开售日期；日期见 2026-01-20 发布会媒体报道。",
               "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
    fa.append({"field": "官方首发起售价", "value": VAL["官方首发起售价"], "valueAtAudit": VAL["官方首发起售价"],
               "status": PRESS,
               "sourceUrl": "https://www.ithome.com/0/914/799.htm",
               "sourceUrls": ["https://www.ithome.com/0/914/799.htm",
                              "https://m.zol.com.cn/article/11213934.html"],
               "evidenceText": "IT之家 2026-01-20：红魔 11 Air 12GB+256GB 3699 元（首发价 3499 元）、16GB+512GB 4399 元（首发价 4199 元）；"
                               "中关村在线 2026-01-20：12GB+256GB 3499 元、16GB+512GB 4199 元（首销口径）。",
               "note": "参数表长图不列价格；两家媒体一致报道（建议零售价 3699/4399，首销优惠 200 元），界面标注「媒体价」"})

    specs = detail_specs()
    rec.pop("blockedReason", None)
    rec.pop("blockedCheckedAt", None)
    rec.update({
        "display": VAL["屏幕"], "chip": VAL["处理器"], "camera": VAL["影像"],
        "battery": VAL["电池"], "charging": VAL["充电"], "weight": VAL["重量"],
        "storage": VAL["容量组合"], "storageOptions": ["12GB+256GB", "16GB+512GB"],
        "os": "REDMAGIC OS 11",
        "priceCN": 3699, "priceType": "press_reported_launch",
        "priceText": "发布会口径首发起售价（12GB+256GB 3699 元，首销优惠 3499 元；16GB+512GB 4399 元），非当前售价",
        "selling": "红魔 11 Air（骁龙8至尊版 + 红芯 R4、6.85英寸 1.5K 144Hz 悟空屏、7000mAh + 120W、207g 轻薄）",
        "bestFor": ["游戏性能", "续航", "轻薄"],
        "source": PARAM_URL, "sourceName": "红魔官方商城 红魔11Air 参数表（官方长图）",
        "verified": True, "launchMonth": "2026-01",
        "launchDateDisplay": VAL["正式发布/开售日期"],
        "announcementSource": "https://www.ithome.com/0/914/799.htm",
        "priceSource": "https://www.ithome.com/0/914/799.htm",
        "priceSourceName": "IT之家 / 中关村在线（口径一致：12+256GB 建议零售价 3699 元、首销 3499 元）",
        "quoteTargetStorage": "12GB+256GB",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": PARAM_URL, "specSourceName": "红魔官方商城 红魔11Air 参数表（官方长图，人工转录）",
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "正式发布/开售日期",
                             "reason": "红魔官方参数表长图只列规格、不含上市/开售日期；2026-01-20 发布与当日 18:00 开售仅见 IT之家、中关村在线报道，按可豁免字段登记并在展示处标注媒体口径。",
                             "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "dataNote": f"{TODAY} 官网转人工终审：红魔官方商城「红魔11Air 参数表」长图核验 屏幕/处理器/影像/电池/充电/重量/容量组合 7 项"
                    f"（国行 120W 与海外页 80W 不一致，以国行参数表为准）；参数表未公布影像光圈/焦距（按既有先例显式标注）；"
                    f"官网不列日期（豁免，媒体口径）；首发价 3699 元（首销 3499 元）取 IT之家/中关村在线一致报道（媒体价）。",
    })
    notes = list(rec.get("auditNotes") or [])
    notes.append(
        f"{TODAY} 提档复审：红魔官方商城「红魔11Air 参数表」官方长图（p_2086.html / 6b1fac4fe1ba211.jpg）给出 "
        f"骁龙8至尊版+红芯R4 / 6.85英寸 1.5K 144Hz 2688×1216 / 5000万主摄+800万超广角+1600万前摄 / 7000mAh+120W / 163.82×76.54×7.85mm 207g；"
        f"国行 120W 解决了归档时海外页 80W 的分歧；7 项已核；影像光圈焦距参数表未列，按既有先例标注「官方未公布」；"
        f"日期豁免；价 3699 元（首销 3499 元）媒体口径；从 official_source_exhausted 改为 verified_press_price。"
    )
    rec["auditNotes"] = notes
    (DETAIL / "nubia-11-air.json").write_text(
        json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("[OK] nubia-11-air 红魔 11 Air：verified_press_price，¥3,699（12GB+256GB，首销 3,499）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
