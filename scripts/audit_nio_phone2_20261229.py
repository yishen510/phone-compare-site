#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""蔚来 Phone 2：从 official_source_exhausted 提档为 verified_press_price。

依据：蔚来官方商城手机规格页 https://phone.nio.com/ （标题「NIO Phone蔚来手机|车手互联智能终端-NIO官方商城」；
      页内「主体：全新 NIO Phone 上市时间：2024/7/27 入网型号：N2401」即第二代 / Phone 2）。
      快照 _huawei_probe/specs/nio/phone_nio.html。
      官方页给出 8 项（屏幕/处理器/影像/电池/充电/重量/容量组合/上市日期），影像含 f/1.68、f/2.25、f/2.6 与等效焦距；
      官方页不列售价 → 首发价 ¥6,499（12GB+512GB 性能版）取 IT之家与格隆汇两家一致报道。
档位：8 项官网已核 + 1 项媒体价 = 9，零豁免 → verified_press_price。
运行：python scripts/audit_nio_phone2_20261229.py
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "nio" / "phone_nio.html"
TODAY = "2026-12-29"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"
URL = "https://phone.nio.com/"
PRICE_URLS = [
    "https://m.ithome.com/html/784625.htm",
    "https://m.gelonghui.com/live?liveId=1620154&type=HKStock",
]

FRAGS = [
    "上市时间：2024/7/27 入网型号：N2401",
    "处理平台：第三代骁龙 ® 8 移动平台",
    "屏幕尺寸：6.82 英寸等深四曲面屏",
    "屏幕分辨率 5 ：3168x1440",
    "4800 万像素 超广角 索尼 LYT-600 传感器 等效焦距 14mm",
    "4800 万像素 折叠像素广角 索尼 LYT-T808 传感器，折叠像素技术 等效焦距 25mm F1.68 超大光圈 OIS 光学防抖",
    "5000 万像素 潜望长焦 索尼 IMX 890 传感器",
    "前置摄像头 1200万像素：f/2.45",
    "4800 万广角摄像头：f/1.68、AF",
    "4800 万超广角摄像头： f/2.25、AF",
    "5000 万潜望长焦摄像头：f/2.6、AF",
    "典型容量：5020mAh/19.63Wh",
    "手机支持最大 80W 有线充电",
    "支持 50W 无线充电、10W 无线反向充电",
    "性能版约 209g",
    "旗舰版松绿/金沙米约 214g（陶瓷 + PU ）",
    "运行内存：12GB/16GB LPDDR5X",
    "机身内存：512GB/1TB UFS4.0",
]

VAL = {
    "屏幕": "6.82 英寸等深四曲面 AMOLED 柔性屏（3168×1440，1～120Hz，510PPI，峰值 2600nit）",
    "处理器": "高通第三代骁龙 8 移动平台（八核，最高 3.3GHz，Adreno 750）",
    "影像": "后置 4800 万广角 f/1.68（等效 25mm，LYT-T808，OIS）+ 4800 万超广角 f/2.25（等效 14mm，LYT-600）+ 5000 万潜望长焦 f/2.6（等效 65mm，IMX890，2.6× 光变）；前置 1200 万 f/2.45",
    "电池": "5020mAh（典型值）/ 4900mAh（额定容量）",
    "充电": "最大 80W 有线充电；50W 无线充电、10W 无线反向充电",
    "重量": "性能版约 209g；旗舰版星云红约 209g、松绿/金沙米约 214g；EPedition 约 226g",
    "容量组合": "运行内存 12GB/16GB LPDDR5X + 机身内存 512GB/1TB UFS4.0（官方页分列；逐档见媒体价）",
    "正式发布/开售日期": "2024年7月27日上市（官方页「上市时间：2024/7/27」）",
    "官方首发起售价": "¥6,499（12GB+512GB 性能版）",
}

EV = {
    "屏幕": "蔚来官方商城手机规格页：「屏幕尺寸：6.82 英寸等深四曲面屏……屏幕类型：AMOLED 柔性屏……屏幕分辨率：3168x1440……屏幕刷新率：1～120Hz……峰值亮度 2600nit」。",
    "处理器": "蔚来官方商城手机规格页：「处理平台：第三代骁龙® 8 移动平台 CPU：八核心、最高主频 3.3GHz GPU：Qualcomm® Adreno™ 750 GPU 903MHz」。",
    "影像": "蔚来官方商城手机规格页：「4800 万像素 折叠像素广角 索尼 LYT-T808……等效焦距 25mm F1.68 超大光圈 OIS 光学防抖」「4800 万像素 超广角 索尼 LYT-600……等效焦距 14mm」「5000 万像素 潜望长焦 索尼 IMX 890……等效焦距 65mm」；规格表「4800 万广角摄像头：f/1.68、AF；4800 万超广角摄像头：f/2.25、AF；5000 万潜望长焦摄像头：f/2.6、AF；前置摄像头 1200万像素：f/2.45」。",
    "电池": "蔚来官方商城手机规格页「续航与充电」：「典型容量：5020mAh/19.63Wh 额定容量：4900mAh/19.16Wh」。",
    "充电": "蔚来官方商城手机规格页「续航与充电」：「手机支持最大 80W 有线充电 支持 50W 无线充电、10W 无线反向充电」。",
    "重量": "蔚来官方商城手机规格页「尺寸与重量」：「重量：性能版约 209g；旗舰版星云红约 209g（玻璃）；旗舰版松绿/金沙米约 214g（陶瓷 + PU）；EPedition 约 226g（陶瓷）」。",
    "容量组合": "蔚来官方商城手机规格页「存储」：「运行内存：12GB/16GB LPDDR5X 机身内存：512GB/1TB UFS4.0」。",
    "正式发布/开售日期": "蔚来官方商城手机规格页「主体」：「全新 NIO Phone 上市时间：2024/7/27 入网型号：N2401」（N2401 为第二代 / Phone 2）。",
}

PRICE_EV = (
    "IT之家《6499 元起：蔚来第二代 NIO Phone 发布，依然 0 系统广告 / 0 商业预装》（2024-07-27）"
    "列「12GB+512GB：6499 元；12GB+1TB：6899 元；EP Edition 16GB+1TB：7499 元」；"
    "格隆汇 2024-07-27 17:11 快讯「李斌公布第二代蔚来 NIO Phone 售价：6499 元起售」，两源口径一致。"
)

SPECS = [
    {"group": "基本参数", "items": [
        ["产品名称", "全新 NIO Phone（第二代 / NIO Phone 2）"], ["入网型号", "N2401"],
        ["上市时间", "2024/7/27"], ["操作系统", "基于 Android 14 开发的 SKYUI 2.0"],
    ]},
    {"group": "尺寸与重量", "items": [
        ["高度", "约 163.9mm"], ["宽度", "约 77.5mm"],
        ["厚度", "性能版约 8.6mm（玻璃）；旗舰版星云红约 8.6mm；旗舰版松绿/金沙米约 8.72mm；EPedition 约 8.45mm"],
        ["重量", "性能版约 209g；旗舰版星云红约 209g；旗舰版松绿/金沙米约 214g；EPedition 约 226g"],
    ]},
    {"group": "存储与处理器", "items": [
        ["运行内存", "12GB/16GB LPDDR5X"], ["机身内存", "512GB/1TB UFS4.0"],
        ["处理平台", "第三代骁龙 8 移动平台"], ["CPU", "八核心、最高主频 3.3GHz"],
        ["GPU", "Qualcomm Adreno 750 GPU 903MHz"],
    ]},
    {"group": "屏幕", "items": [
        ["屏幕尺寸", "6.82 英寸等深四曲面屏"], ["屏幕类型", "AMOLED 柔性屏"],
        ["分辨率", "3168x1440"], ["刷新率", "1～120Hz"], ["像素密度", "510PPI"],
        ["峰值亮度", "2600nit"], ["盖板", "康宁大猩猩玻璃 Victus 2"],
    ]},
    {"group": "摄像头", "items": [
        ["后置主摄", "4800 万像素折叠像素广角（索尼 LYT-T808，等效 25mm，F1.68 超大光圈，OIS）"],
        ["后置超广角", "4800 万像素（索尼 LYT-600，等效 14mm，114°，f/2.25）"],
        ["后置潜望长焦", "5000 万像素（索尼 IMX890，1/1.56 英寸，等效 65mm，2.6 倍光变，f/2.6，OIS）"],
        ["前置", "1200 万像素（f/2.45）"],
    ]},
    {"group": "续航与充电", "items": [
        ["电池典型容量", "5020mAh/19.63Wh"], ["电池额定容量", "4900mAh/19.16Wh"],
        ["有线充电", "最大 80W"], ["无线充电", "50W 无线充电、10W 无线反向充电"],
    ]},
    {"group": "其他", "items": [
        ["防水等级", "IP68"], ["车机互联", "UWB 超宽带、NIO Link 全景互联"],
    ]},
]


def main() -> int:
    raw = SNAP.read_text(encoding="utf-8", errors="ignore")
    snap = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw))).strip()
    for f in FRAGS:
        if re.sub(r"\s+", " ", f).strip() not in snap:
            raise SystemExit(f"[中止] 蔚来官方页面快照未命中：{f!r}")
    for u in PRICE_URLS:
        if not u.startswith("https://"):
            raise SystemExit(f"[中止] 媒体价来源非 https：{u}")

    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    rec = next((r for r in records if r.get("id") == "nio-phone-2"), None)
    if rec is None:
        raise SystemExit("[中止] 找不到 nio-phone-2")

    fa = [{
        "field": fname, "value": VAL[fname], "valueAtAudit": VAL[fname],
        "status": VERIFIED, "sourceUrl": URL, "evidenceText": EV[fname],
        "note": "已核（蔚来官方商城 NIO Phone 规格页原文；入网型号 N2401 与 2024/7/27 上市时间确认对应第二代）",
    } for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期"]]
    fa.append({
        "field": "官方首发起售价", "value": VAL["官方首发起售价"], "valueAtAudit": VAL["官方首发起售价"],
        "status": PRESS, "sourceUrl": PRICE_URLS[0], "sourceUrls": PRICE_URLS,
        "evidenceText": PRICE_EV,
        "note": "媒体口径（蔚来官方规格页不列售价；IT之家与格隆汇两家发布会报道一致）",
    })

    rec.pop("blockedReason", None)
    rec.pop("blockedCheckedAt", None)
    rec.update({
        "display": VAL["屏幕"], "chip": VAL["处理器"], "camera": VAL["影像"],
        "battery": VAL["电池"], "charging": VAL["充电"], "weight": VAL["重量"],
        "storage": VAL["容量组合"], "storageOptions": ["12GB+512GB", "12GB+1TB", "16GB+1TB"],
        "os": "SKYUI 2.0（基于 Android 14）",
        "priceCN": 6499, "priceType": "press_reported_launch",
        "priceText": "发布会口径首发价 ¥6,499（12GB+512GB 性能版；12GB+1TB 6899 元、EPedition 16GB+1TB 7499 元），非当前售价",
        "selling": "蔚来 Phone 2（第三代骁龙 8、6.82 英寸 2K 等深四曲屏、5020mAh + 80W、三摄含 2.6× 潜望长焦）",
        "bestFor": ["游戏性能", "日常全能", "续航", "影像"],
        "source": URL, "sourceName": "蔚来官方商城 NIO Phone 规格页",
        "verified": True, "launchMonth": "2024-07", "launchDateDisplay": VAL["正式发布/开售日期"],
        "announcementSource": URL, "priceSource": PRICE_URLS[0],
        "priceSourceName": "IT之家（发布会首发价，格隆汇两源交叉）",
        "quoteTargetStorage": "12GB+512GB",
        "quoteTargetStorageReason": "IT之家发布会报道明确「12GB+512GB：6499 元」，为最低档首发价。",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": URL, "specSourceName": "蔚来官方商城 NIO Phone 规格页",
        "specFieldCount": sum(len(g["items"]) for g in SPECS), "specCollectedAt": TODAY,
        "specs": SPECS, "fieldAudit": fa, "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "dataNote": f"{TODAY} 提档复审：将 nio.com 加入官方域名白名单后，蔚来官方商城手机规格页（N2401、2024/7/27）逐字核验 8 项硬件/日期；官方页不列售价，首发价 ¥6,499（12GB+512GB）取 IT之家与格隆汇一致报道，零豁免。",
    })
    sa = rec.get("sourceAudit")
    if isinstance(sa, dict):
        sa["officialSpecSource"] = URL
        sa["launchOrPriceSource"] = PRICE_URLS[0]
        sa["checkedAt"] = TODAY
    notes = list(rec.get("auditNotes") or [])
    notes.append(
        f"{TODAY} 提档复审：蔚来官方商城手机规格页 phone.nio.com（入网型号 N2401、上市 2024/7/27，确认对应第二代 Phone 2）"
        f"给出第三代骁龙8 / 6.82 英寸 3168×1440 AMOLED / 4800 万 f/1.68 + 4800 万 f/2.25 + 5000 万 f/2.6 潜望 / "
        f"5020mAh + 80W 有线 + 50W 无线 / 209g 起 / 12GB/16GB+512GB/1TB / 2024-07-27 上市，8 项官网已核；"
        f"首发价 ¥6,499（12+512）由 IT之家与格隆汇两源一致确认 → 从 official_source_exhausted 改为 verified_press_price。"
    )
    rec["auditNotes"] = notes
    (DETAIL / "nio-phone-2.json").write_text(
        json.dumps({"specs": SPECS, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("[OK] nio-phone-2 蔚来 Phone 2：verified_press_price，¥6,499（12GB+512GB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
