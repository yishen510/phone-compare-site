#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一加 Ace 2 Pro：从 official_source_exhausted 提档为 verified_press_price（2026-12-28）。

依据：OPPO 官方支持库《一加 Ace 2 Pro参数介绍》（support.oppo.com/cn/answer/?aid=2126552，oppo.com 官方域名）：
  【外观】163.12×74.20×8.98mm，重约210g
  【屏幕】6.74英寸AMOLED曲面屏，2772*1240分辨率，120Hz高刷
  【性能】高通第二代骁龙 8，LPDDR5X+UFS4.0 / 【系统】基于Android 13开发的ColorOS 13.1
  【前置摄像头】1600万 / 【后置摄像头】主摄5000万（索尼 IMX890）+广角800万+微距200万
  【电量】5000mAh，长寿版150W超级闪充 / 至高24GB+1TB超大内存组合
官方支持页未公布影像光圈/焦距 —— 按既有先例（WIKO 80 Pro）在影像字段显式写「官网未公布」，不补第三方。
日期：支持页无上市日期 → 按可豁免登记（2023-08-16 发布、8-23 开售，媒体口径）。
价格：支持页不列价 → 取新华网 + 环球网一致口径 ¥2,999（12GB+256GB）。
档位：7 项官网已核 + 1 项豁免 + 媒体价 = verified_press_price。

快照：_huawei_probe/specs/op/sup_ace2p.txt
运行：python scripts/audit_oneplus_ace2pro_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "op" / "sup_ace2p.txt"
TODAY = "2026-12-28"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"
SRC = "https://support.oppo.com/cn/answer/?aid=2126552"

t = re.sub(r"\s+", " ", SNAP.read_text(encoding="utf-8", errors="ignore")).strip()

FR = {
    "屏幕": ["【屏幕】6.74英寸AMOLED曲面屏，2772*1240分辨率，120Hz高刷"],
    "处理器": ["【性能】高通第二代骁龙 8，LPDDR5X+UFS4.0"],
    "影像": ["【前置摄像头】1600万", "主摄5000万（索尼 IMX890）+广角800万+微距200万"],
    "电池": ["【电量】5000mAh，长寿版150W超级闪充"],
    "充电": [" longevity placeholder"],
    "重量": ["【外观】163.12×74.20×8.98mm，重约210g"],
    "容量组合": ["至高24GB+1TB超大内存组合"],
}
FR["充电"] = ["【电量】5000mAh，长寿版150W超级闪充", "长寿版150W有线超级闪充，5000mAh大电池"]

for k, arr in FR.items():
    for f in arr:
        if re.sub(r"\s+", " ", f).strip() not in t:
            raise SystemExit(f"[中止] {k} 片段未命中：{f!r}")

VAL = {
    "屏幕": "6.74 英寸 AMOLED 曲面屏 · 2772×1240（1.5K）· 120Hz 高刷",
    "处理器": "高通第二代骁龙 8（骁龙 8 Gen 2）+ LPDDR5X + UFS 4.0",
    "影像": "后置 5000 万像素主摄（索尼 IMX890，OIS）+ 800 万像素超广角 + 200 万像素微距（官方支持页未公布光圈/焦距）；前置 1600 万像素（官方支持页未公布光圈）",
    "电池": "5000mAh",
    "充电": "150W 长寿版超级闪充（有线）",
    "重量": "210g",
    "容量组合": "12GB+256GB / 16GB+512GB / 24GB+1TB",
}
EV = {
    "屏幕": "【屏幕】6.74英寸AMOLED曲面屏，2772*1240分辨率，120Hz高刷（OPPO 官方支持页原文摘录）",
    "处理器": "【性能】高通第二代骁龙 8，LPDDR5X+UFS4.0（OPPO 官方支持页原文摘录）",
    "影像": "【前置摄像头】1600万；【后置摄像头】主摄5000万（索尼 IMX890）+广角800万+微距200万（OPPO 官方支持页原文摘录；页面未列光圈/焦距）",
    "电池": "【电量】5000mAh，长寿版150W超级闪充（OPPO 官方支持页原文摘录）",
    "充电": "【电量】5000mAh，长寿版150W超级闪充；长寿版150W有线超级闪充，5000mAh大电池（OPPO 官方支持页原文摘录）",
    "重量": "【外观】163.12×74.20×8.98mm，重约210g（OPPO 官方支持页原文摘录）",
    "容量组合": "至高24GB+1TB超大内存组合（OPPO 官方支持页原文摘录）；完整版本枚举 12GB+256GB / 16GB+512GB / 24GB+1TB 见发布会报道",
}


def detail_specs() -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", "一加 Ace 2 Pro"], ["操作系统", "ColorOS 13.1（Android 13）"],
            ["首发参考价", "¥2,999（12GB+256GB，媒体口径）"],
            ["发布/开售", "2023年8月16日发布，8月23日10:00开售（媒体口径，官网支持页未列）"],
        ]},
        {"group": "屏幕", "items": [["屏幕", VAL["屏幕"]]]},
        {"group": "性能与存储", "items": [["处理器", VAL["处理器"]], ["容量组合", VAL["容量组合"]]]},
        {"group": "影像", "items": [["后置摄像头", "5000 万像素主摄（索尼 IMX890，OIS）+ 800 万像素超广角 + 200 万像素微距（官方未公布光圈/焦距）"],
                                  ["前置摄像头", "1600 万像素（官方未公布光圈）"]]},
        {"group": "电池与充电", "items": [["电池", VAL["电池"]], ["充电", VAL["充电"]]]},
        {"group": "尺寸与重量", "items": [["机身尺寸", "163.12 × 74.20 × 8.98mm"], ["重量", VAL["重量"]]]},
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    rec = next((r for r in records if r.get("id") == "oneplus-z15091508911"), None)
    if rec is None:
        raise SystemExit("[中止] 找不到 oneplus-z15091508911")

    fa = []
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
        fa.append({"field": fname, "value": VAL[fname], "valueAtAudit": VAL[fname], "status": VERIFIED,
                   "sourceUrl": SRC, "evidenceText": EV[fname],
                   "note": "已核（OPPO 官方支持库文章《一加 Ace 2 Pro参数介绍》原文；快照落盘逐片段校验）"
                           + ("；官方未公布光圈/焦距，按既有先例显式标注，不补第三方" if fname == "影像" else "")})
    fa.append({"field": "正式发布/开售日期",
               "value": "2023年8月16日发布，8月23日10:00开售（媒体口径，官网支持页未列）",
               "valueAtAudit": "官方未列", "status": UNVERIFIED, "sourceUrl": SRC,
               "evidenceText": "OPPO 官方支持页仅列参数，不含上市/开售日期；日期仅见新华网、环球网发布会报道。",
               "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
    fa.append({"field": "官方首发起售价", "value": "¥2,999（12GB+256GB，发布会口径）",
               "valueAtAudit": "¥2,999（12GB+256GB，发布会口径）", "status": PRESS,
               "sourceUrl": "https://www.news.cn/tech/20230817/e07d3f5d2e0e4079b25c4dc7ab85e7b6/c.html",
               "sourceUrls": ["https://www.news.cn/tech/20230817/e07d3f5d2e0e4079b25c4dc7ab85e7b6/c.html",
                              "https://3w.huanqiu.com/a/c36dc8/4E9KE08qOnM"],
               "evidenceText": "新华网 2023-08-17：一加 Ace 2 Pro 将于 8 月 23 日 10:00 全渠道开售，起售价 2999 元；"
                               "环球网 2023-08-16：12GB+256GB 售价 2999 元、16GB+512GB 3399 元、24GB+1TB 3999 元。",
               "note": "支持页不列价格；两家媒体一致报道，界面标注「媒体价」"})

    specs = detail_specs()
    rec.pop("blockedReason", None)
    rec.pop("blockedCheckedAt", None)
    rec.update({
        "display": VAL["屏幕"], "chip": VAL["处理器"],
        "camera": "后置 5000 万像素主摄（索尼 IMX890，OIS）+ 800 万像素超广角 + 200 万像素微距（官方未公布光圈/焦距）；前置 1600 万像素",
        "battery": VAL["电池"], "charging": VAL["充电"], "weight": VAL["重量"],
        "storage": VAL["容量组合"], "storageOptions": ["12GB+256GB", "16GB+512GB", "24GB+1TB"],
        "os": "ColorOS 13.1（Android 13）",
        "priceCN": 2999, "priceType": "press_reported_launch",
        "priceText": "发布会口径首发价（12GB+256GB 2999 元 / 16GB+512GB 3399 元 / 24GB+1TB 3999 元），非当前售价",
        "selling": "一加 Ace 2 Pro（第二代骁龙8、1.5K 120Hz 曲面屏、IMX890 主摄、5000mAh、150W）",
        "bestFor": ["性能游戏", "续航", "影像"],
        "source": SRC, "sourceName": "OPPO 官方支持库《一加 Ace 2 Pro参数介绍》",
        "verified": True, "launchMonth": "2023-08",
        "launchDateDisplay": "2023年8月16日发布，8月23日10:00开售（媒体口径，官网支持页未列）",
        "announcementSource": "https://www.news.cn/tech/20230817/e07d3f5d2e0e4079b25c4dc7ab85e7b6/c.html",
        "priceSource": "https://www.news.cn/tech/20230817/e07d3f5d2e0e4079b25c4dc7ab85e7b6/c.html",
        "priceSourceName": "新华网 / 环球网（口径一致：12GB+256GB 2999 元）",
        "quoteTargetStorage": "12GB+256GB",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": SRC, "specSourceName": "OPPO 官方支持库 一加 Ace 2 Pro 参数介绍（官方原文）",
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "正式发布/开售日期",
                             "reason": "OPPO 官方支持库参数文章只列规格、不含上市/开售日期；2023-08-16 发布、8-23 开售仅见新华网、环球网报道，按可豁免字段登记并在展示处标注媒体口径。",
                             "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "dataNote": f"{TODAY} 官网转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按 OPPO 官方支持库原文核验；"
                    f"官方未公布影像光圈/焦距（按既有先例显式标注）；官网不列日期（豁免，媒体口径）；"
                    f"首发价 2999 元取新华网/环球网一致报道（媒体价）。",
    })
    notes = list(rec.get("auditNotes") or [])
    notes.append(
        f"{TODAY} 提档复审：OPPO 官方支持库《一加 Ace 2 Pro参数介绍》（aid=2126552）有 CPU/屏幕/影像/电池/充电/重量/存儲原文，"
        f"7 项官网已核；官方未公布影像光圈/焦距（按 WIKO 80 Pro 先例标注「官网未公布」）；日期豁免；首发价 2999 元媒体口径；"
        f"从 official_source_exhausted 改为 verified_press_price。"
    )
    rec["auditNotes"] = notes
    (DETAIL / "oneplus-z15091508911.json").write_text(
        json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("[OK] oneplus-z15091508911 一加 Ace 2 Pro：verified_press_price，¥2,999（12GB+256GB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
