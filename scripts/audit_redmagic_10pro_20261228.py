#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""红魔 10 Pro：从 official_source_exhausted 提档为 verified_press_price（2026-12-28）。

依据：
  A. 红魔官方商城商品页内嵌的「红魔10Pro 参数表」官方长图
     页面 https://cdn-shop.redmagic.com/4b3403665fea6/p_1961.html（由 www.redmagic.com/show/product/get 商品数据接口加载）
     长图 https://cdn-shop.redmagic.com/active/6b1fac4f7ca0a70.jpg
     快照：_huawei_probe/specs/rm/p_1961.html + param_10pro.jpg（人工转录）
     参数表左列「红魔10 Pro 系列」：芯片 骁龙8至尊版 / 自研电竞芯片 红芯R3；屏幕 6.85英寸悟空屏，
     1.5K全面屏 144Hz 屏占比95.3%；续航 10Pro: 80W快充+6500mAh电池（10Pro+ 为 120W+7050mAh）；
     影像系统 5000万主摄 / 5000万超广角 / 1600万前置摄像头；尺寸重量 163.42×76.14×8.9mm / 229g；
     进网设备型号 NX789J。
     ※ 参数表未标注镜头光圈/焦距 —— 沿用既有先例（WIKO 80 Pro、一加 Ace 2 Pro）显式写「官方参数表未公布」。
  B. 红魔官方商城商品数据接口 https://www.redmagic.com/show/product/get?productId=1961&specId=2759
     spec 列表：12GB+256GB / 12GB+512GB / 16GB+512GB（快照 api_1961.json）
  C. 日期：2024-11-13 发布、2024-11-18 10:00 开售，仅媒体口径 → 按可豁免字段登记
  D. 价格：¥4,999（12GB+256GB）= 中国商报 + 中国青年网一致报道

档位：7 项官网已核 + 1 项豁免（日期）+ 媒体价 = verified_press_price。
运行：python scripts/audit_redmagic_10pro_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
PARAM_PAGE = ROOT / "_huawei_probe" / "specs" / "rm" / "p_1961.html"
PARAM_IMG = ROOT / "_huawei_probe" / "specs" / "rm" / "param_10pro.jpg"
API_SNAP = ROOT / "_huawei_probe" / "specs" / "rm" / "api_1961.json"
TODAY = "2026-12-28"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"
PARAM_URL = "https://cdn-shop.redmagic.com/4b3403665fea6/p_1961.html"
IMG_URL = "https://cdn-shop.redmagic.com/active/6b1fac4f7ca0a70.jpg"
API_URL = "https://www.redmagic.com/show/product/get?productId=1961&specId=2759"

# —— 快照校验：参数表页面必须引用该长图，图片与接口快照必须存在 ——
page = PARAM_PAGE.read_text(encoding="utf-8", errors="ignore")
if "6b1fac4f7ca0a70.jpg" not in page or "红魔10Pro 参数表" not in page:
    raise SystemExit("[中止] 参数表页面未引用目标长图 / 未找到参数表标题")
if not PARAM_IMG.exists() or PARAM_IMG.stat().st_size < 100_000:
    raise SystemExit("[中止] 参数表长图快照缺失或过小")
api = json.loads(API_SNAP.read_text(encoding="utf-8"))
specs_api = api["data"]["product_specs"]
caps = sorted({s["spec_value"] for s in specs_api}, key=lambda x: (int(re.match(r"(\d+)GB", x).group(1)), int(re.search(r"\+(\d+)GB", x).group(1))))
for need in ("12GB+256GB", "12GB+512GB"):
    if need not in caps:
        raise SystemExit(f"[中止] 商城接口快照未包含版本 {need}：{caps}")

VAL = {
    "屏幕": "6.85 英寸 1.5K 屏下摄像全面屏（悟空屏）· 144Hz · 屏占比 95.3%",
    "处理器": "高通骁龙 8 至尊版（骁龙 8 Elite）+ 红芯 R3 电竞芯片",
    "影像": "后置 5000 万像素主摄 + 5000 万像素超广角；前置 1600 万像素（官方参数表未公布光圈/焦距）",
    "电池": "6500mAh",
    "充电": "80W 有线快充",
    "重量": "约 229g",
    "容量组合": "12GB+256GB / 12GB+512GB / 16GB+512GB",
    "正式发布/开售日期": "2024年11月13日发布，11月18日10:00开售（媒体口径，官方参数表未列）",
    "官方首发起售价": "¥4,999（12GB+256GB，发布会口径）",
}
EV = {
    "屏幕": "红魔官方商城「红魔10Pro 参数表」长图（左列 红魔10 Pro 系列）：屏幕 6.85英寸悟空屏／第7代屏下技术 屏占比95.3%／1.5K全面屏／144Hz刷新率。",
    "处理器": "红魔官方商城「红魔10Pro 参数表」长图：芯片 骁龙8至尊版／自研电竞芯片 红芯R3。",
    "影像": "红魔官方商城「红魔10Pro 参数表」长图：影像系统 5000万主摄／5000万超广角／1600万前置摄像头（参数表未标光圈、焦距）。",
    "电池": "红魔官方商城「红魔10Pro 参数表」长图：续航 10Pro: 80W快充+6500mAh电池（同图 10Pro+: 120W快充+7050mAh电池）。",
    "充电": "红魔官方商城「红魔10Pro 参数表」长图：续航 10Pro: 80W快充+6500mAh电池。",
    "重量": "红魔官方商城「红魔10Pro 参数表」长图：尺寸重量 163.42×76.14×8.9mm／229g。",
    "容量组合": "红魔官方商城商品数据接口（productId=1961）：在售版本 12GB+256GB / 12GB+512GB / 16GB+512GB。",
}
NOTE = {
    "屏幕": "已核（红魔官方商城参数表长图，人工转录）",
    "处理器": "已核（红魔官方商城参数表长图，人工转录）",
    "影像": "已核（红魔官方商城参数表长图，人工转录）；参数表未标光圈/焦距，按既有先例显式标注「官方未公布」，不补第三方",
    "电池": "已核（红魔官方商城参数表长图，人工转录）",
    "充电": "已核（红魔官方商城参数表长图，人工转录）",
    "重量": "已核（红魔官方商城参数表长图，人工转录）",
    "容量组合": "已核（红魔官方商城商品接口在售版本）",
}


def detail_specs() -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", "红魔 10 Pro"], ["设备型号", "NX789J"],
            ["发布时间", "2024年11月13日（媒体口径）"],
            ["开售时间", "2024年11月18日 10:00（媒体口径）"],
            ["操作系统", "RedMagic OS（基于 Android）"],
            ["机身颜色", "暗夜骑士 / 白昼武士 / 氘锋透明银翼"],
        ]},
        {"group": "屏幕", "items": [
            ["屏幕尺寸", "6.85 英寸"],
            ["屏幕分辨率", "1.5K"],
            ["刷新率", "144Hz"],
            ["屏占比", "95.3%"],
            ["屏幕类型", "屏下摄像全面屏（悟空屏）"],
        ]},
        {"group": "处理器", "items": [
            ["CPU", "骁龙 8 至尊版（骁龙 8 Elite）"],
            ["电竞芯片", "红芯 R3"],
            ["存储版本（官方商城）", "12GB+256GB / 12GB+512GB / 16GB+512GB"],
        ]},
        {"group": "影像", "items": [
            ["后置摄像头", "5000 万像素主摄 + 5000 万像素超广角（官方参数表未公布光圈/焦距）"],
            ["前置摄像头", "1600 万像素"],
        ]},
        {"group": "电池与充电", "items": [
            ["电池容量", "6500mAh"],
            ["充电", "80W 有线快充"],
        ]},
        {"group": "尺寸与重量", "items": [
            ["机身尺寸", "163.42 × 76.14 × 8.9mm"],
            ["重量", "约 229g"],
        ]},
        {"group": "散热与其他", "items": [
            ["散热", "ICE X 魔冷散热系统、复合液态金属、万级 3D 冰阶双泵 VC 12000mm²"],
            ["NFC", "支持 NFC（含比亚迪车钥匙）"],
            ["其他", "红外遥控、面部识别、屏下指纹解锁、520Hz 游戏肩键、3.5mm 耳机孔"],
        ]},
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    rec = next((r for r in records if r.get("id") == "redmagic-10p"), None)
    if rec is None:
        raise SystemExit("[中止] 找不到 redmagic-10p")

    fa = []
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量"]:
        fa.append({"field": fname, "value": VAL[fname], "valueAtAudit": VAL[fname], "status": VERIFIED,
                   "sourceUrl": PARAM_URL, "evidenceText": EV[fname], "note": NOTE[fname]})
    fa.append({"field": "容量组合", "value": VAL["容量组合"], "valueAtAudit": VAL["容量组合"], "status": VERIFIED,
               "sourceUrl": API_URL, "evidenceText": EV["容量组合"], "note": NOTE["容量组合"]})
    fa.append({"field": "正式发布/开售日期", "value": VAL["正式发布/开售日期"],
               "valueAtAudit": "官方参数表未列", "status": UNVERIFIED, "sourceUrl": PARAM_URL,
               "evidenceText": "红魔官方商城参数表长图仅列参数，不含发布/开售日期；日期见 2024-11-13 发布会多家媒体报道。",
               "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
    fa.append({"field": "官方首发起售价", "value": VAL["官方首发起售价"], "valueAtAudit": VAL["官方首发起售价"],
               "status": PRESS,
               "sourceUrl": "https://www.zgswcn.com/news.html?aid=230287",
               "sourceUrls": ["https://www.zgswcn.com/news.html?aid=230287",
                              "https://d.youth.cn/xw360/202411/t20241114_15648535.htm"],
               "evidenceText": "中国商报 2024-11-13：红魔10 Pro 暗夜骑士/白昼武士 12+256G 售价 4999 元，12+512G 售价 5499 元；"
                               "中国青年网 2024-11-13：同口径，12+256G 4999 元、12+512G 5499 元，11 月 18 日 10:00 正式开售。",
               "note": "参数表长图不列价格；两家媒体一致报道，界面标注「媒体价」"})

    specs = detail_specs()
    rec.pop("blockedReason", None)
    rec.pop("blockedCheckedAt", None)
    rec.update({
        "display": VAL["屏幕"], "chip": VAL["处理器"], "camera": VAL["影像"],
        "battery": VAL["电池"], "charging": VAL["充电"], "weight": VAL["重量"],
        "storage": VAL["容量组合"], "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+512GB"],
        "os": "RedMagic OS（基于 Android）",
        "priceCN": 4999, "priceType": "press_reported_launch",
        "priceText": "发布会口径首发价（12GB+256GB 4999 元 / 12GB+512GB 5499 元），非当前售价",
        "selling": "红魔 10 Pro（骁龙8至尊版 + 红芯 R3、6.85英寸 1.5K 144Hz 悟空屏、6500mAh、80W）",
        "bestFor": ["游戏性能", "续航", "电竞"],
        "source": PARAM_URL, "sourceName": "红魔官方商城 红魔10Pro 参数表（官方长图）",
        "verified": True, "launchMonth": "2024-11",
        "launchDateDisplay": VAL["正式发布/开售日期"],
        "announcementSource": "https://www.zgswcn.com/news.html?aid=230287",
        "priceSource": "https://www.zgswcn.com/news.html?aid=230287",
        "priceSourceName": "中国商报 / 中国青年网（口径一致：12+256G 4999 元）",
        "quoteTargetStorage": "12GB+256GB",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": PARAM_URL, "specSourceName": "红魔官方商城 红魔10Pro 参数表（官方长图，人工转录）",
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "正式发布/开售日期",
                             "reason": "红魔官方参数表长图只列规格、不含上市/开售日期；2024-11-13 发布、11-18 开售仅见中国商报、中国青年网等媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
                             "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "dataNote": f"{TODAY} 官网转人工终审：红魔官方商城参数表长图核验 屏幕/处理器/影像/电池/充电/重量 6 项，容量组合取官方商城接口；"
                    f"参数表未公布影像光圈/焦距（按既有先例显式标注）；官网不列日期（豁免，媒体口径）；首发价 4999 元取中国商报/中国青年网一致报道（媒体价）。",
    })
    notes = list(rec.get("auditNotes") or [])
    notes.append(
        f"{TODAY} 提档复审：红魔官方商城商品页内嵌「红魔10Pro 参数表」官方长图（p_1961.html / 6b1fac4f7ca0a70.jpg）"
        f"给出 骁龙8至尊版+红芯R3 / 6.85英寸 1.5K 144Hz / 5000万主摄+5000万超广角+1600万前置 / 6500mAh+80W / 163.42×76.14×8.9mm 229g，"
        f"7 项已核；影像光圈焦距参数表未列，按 WIKO 80 Pro、一加 Ace 2 Pro 先例标注「官方未公布」；日期豁免；价 4999 元媒体口径；"
        f"从 official_source_exhausted 改为 verified_press_price。"
    )
    rec["auditNotes"] = notes
    (DETAIL / "redmagic-10p.json").write_text(
        json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("[OK] redmagic-10p 红魔 10 Pro：verified_press_price，¥4,999（12GB+256GB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
