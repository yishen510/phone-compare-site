#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第三十批：真我 12 Pro+（2026-12-29）。

来源纠正：此前归档称「realme.com/cn/* 404」，实为 slug 猜错；
大陆官网规格页 https://www.realme.com/cn/realme-12proplus/specs 在线（200，静态文本）。
- 硬件 7 项（屏幕/处理器/影像含光圈与等效焦距/电池/充电/重量/容量组合）逐片段核验官网原文；
- 官网规格页与产品页均不含发布/开售日期，日期按可豁免字段登记（展示标注媒体口径）；
- 官网不列价格，价格取发布会报道两家独立媒体一致口径（IT之家 + 中国日报网）
  → verified_press_price（7 项已核 + 1 项日期豁免 + 媒体价）。

快照：_huawei_probe/specs/probe/realme_12proplus.txt（官网规格页纯文本）、
      realme_ithome.txt、realme_chinadaily.txt
运行：python scripts/audit_realme_12proplus_20261229.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "probe"
TODAY = "2026-12-29"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"

SPEC_URL = "https://www.realme.com/cn/realme-12proplus/specs"
SPEC_NAME = "真我（realme）中国大陆官网真我 12 Pro+ 规格页"
PRICE_URLS = [
    "https://android.ithome.com/archiver/752/343.htm",
    "https://tech.chinadaily.com.cn/a/202402/27/WS65ddadd8a3109f7860dd32b9.html",
]
PRICE_SRC_NAME = "IT之家 / 中国日报网（发布会首销价，两源交叉，对应 8GB+256GB）"
PRICE_EV = ("IT之家《搭载旗舰潜望，realme 真我 12 Pro / Pro + 手机发布：首销 1499 元起》写明"
            "「真我 12 Pro+ 首销 1599 元起：8GB+256GB，首销价 1599 元」；"
            "中国日报网《真我12 Pro系列正式发布，售价1499元起》写明"
            "「真我12 Pro+共带来三个版本，8GB+256GB首销价1599元，12GB +256GB首销价1799元，12GB +512GB首销价1999元」。")

DATE_REASON = ("真我中国大陆官网规格页与产品页均不含上市/开售日期字段，官方页面无可引用发布日期原文；"
               "2024年2月27日发布、3月1日10:00全渠道开售仅见发布会报道（IT之家、中国日报网口径一致），"
               "按可豁免字段登记并在展示处标注媒体口径。")

VALUES = {
    "屏幕": "6.7 英寸 2160Hz 旗舰护眼曲面屏，FHD+ 2412×1080，120Hz，屏占比 93%，10.7 亿色彩，100% DCI-P3",
    "处理器": "第二代骁龙 7s（4nm 低功耗工艺，八核 64 位，最高 2.4GHz；GPU Adreno 710）",
    "影像": "后置 6400 万超光影潜望长焦（OV64B，1/2\"，等效 71mm，f/2.6，OIS）+ 5000 万索尼 IMX890 旗舰主摄（1/1.56\"，等效 24mm，f/1.8，OIS）+ 800 万超广角（等效 16mm，f/2.2）；前置索尼 3200 万像素（f/2.4）",
    "电池": "5000mAh（典型值）/ 4880mAh（额定值）",
    "充电": "67W 智慧闪充（标配 67W 闪充适配器，Type-C 接口）",
    "重量": "约 196 克（161.47 × 74.02 × ≈8.75 毫米）",
    "容量组合": "8GB+256GB / 12GB+256GB / 12GB+512GB（运行内存 8/12GB，存储空间 256/512GB，最高 12GB+512GB；支持最高 12GB 动态内存拓展）",
}

FRAGS = {
    "屏幕": [
        "2160Hz 旗舰护眼曲面屏",
        "屏幕尺寸：6.7英寸",
        "分辨率： FHD+ 2412*1080",
        "屏占比：93%",
        "色彩显示：10.7 亿色彩",
        "色域：100% DCI-P3",
    ],
    "处理器": [
        "第二代骁龙 7s",
        "CPU：4nm 低功耗工艺，八核 64 位，2.4GHz 最高主频",
        "GPU：Adreno 710",
    ],
    "影像": [
        "6400 万超光影潜望长焦",
        "OMNIVISION OV64B",
        "传感器尺寸：1/2”",
        "等效焦距：71mm",
        "光圈：f/2.6",
        "支持 OIS",
        "索尼 IMX890 旗舰主摄",
        "传感器尺寸：1/1.56”",
        "等效焦距：24mm",
        "光圈：f/1.8",
        "800 万像素超广角摄像头",
        "等效焦距：16mm",
        "光圈：f/2.2",
        "索尼 3200 万像素超清自拍相机",
        "光圈：f/2.4",
    ],
    "电池": [
        "5000mAh 长续航（典型值）",
        "电池容量额定值 4880mAh",
    ],
    "充电": [
        "67W 智慧闪充",
        "标配 67W 闪充适配器",
        "Type-C 接口",
    ],
    "重量": [
        "长度: 161.47 毫米",
        "宽度: 74.02 毫米",
        "厚度≈8.75 毫米",
        "重量≈196 克",
    ],
    "容量组合": [
        "最高 12GB + 512GB",
        "运行内存：8/12GB",
        "存储空间：256/512GB",
        "最高 12GB 动态内存拓展",
    ],
}

DATE_DISPLAY = "2024年2月27日正式发布、15:20 开启预售；2024年3月1日 10:00 全渠道开售（媒体口径，官网未列日期）"
PRICE = 1599
QUOTE = "8GB+256GB"
PRICE_TEXT = ("发布会口径首销价 ¥1,599（8GB+256GB；12GB+256GB 为 ¥1,799、12GB+512GB 为 ¥1,999），"
              "非当前售价；官网规格页不列价格，按 IT之家与中国日报网两源交叉按「媒体价」展示")


def load(key: str) -> str:
    p = SNAP / key
    if not p.exists():
        raise SystemExit(f"[中止] 缺少快照：{p}")
    return re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()


def verify_field(field: str) -> str:
    t = load("realme_12proplus.txt")
    for f in FRAGS[field]:
        nf = re.sub(r"\s+", " ", f).strip()
        if nf not in t:
            raise SystemExit(f"[中止] realme-12-pro {field} 片段未命中：{f!r}")
    return "；".join(FRAGS[field]) + "（真我中国大陆官网规格页原文摘录）"


def detail_specs() -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", "真我 12 Pro+"], ["操作系统", "realme UI 5.0"],
            ["首发参考价", f"¥{PRICE:,}（{QUOTE}，媒体口径）"], ["发布/开售", DATE_DISPLAY],
        ]},
        {"group": "屏幕", "items": [
            ["屏幕", VALUES["屏幕"]], ["屏幕尺寸", "6.7英寸"], ["分辨率", "2412*1080"],
            ["刷新率", "120Hz"], ["调光", "2160Hz 高频 PWM 调光，20000 级自动亮度调节"],
        ]},
        {"group": "性能与存储", "items": [
            ["处理器", VALUES["处理器"]], ["容量组合", VALUES["容量组合"]],
        ]},
        {"group": "影像", "items": [
            ["后置摄像头", "6400 万超光影潜望长焦（OV64B，1/2\"，等效 71mm，f/2.6，OIS，4P）；"
                          "索尼 IMX890 旗舰主摄（1/1.56\"，等效 24mm，f/1.8，OIS，6P）；"
                          "800 万像素超广角（等效 16mm，f/2.2，5P）"],
            ["前置摄像头", "索尼 3200 万像素超清自拍相机（FOV 90°，光圈 f/2.4，5P）"],
        ]},
        {"group": "电池与充电", "items": [
            ["电池", VALUES["电池"]], ["充电", VALUES["充电"]],
        ]},
        {"group": "尺寸与重量", "items": [
            ["机身尺寸", "161.47 × 74.02 × ≈8.75 毫米"], ["重量", "约 196 克"],
        ]},
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data if isinstance(data, list) else data.get("phones", [])
    idx = {r.get("id"): i for i, r in enumerate(records)}
    rid = "realme-12-pro"
    if rid not in idx:
        raise SystemExit("[中止] 库里找不到 realme-12-pro")
    rec = records[idx[rid]]

    # 一级：媒体两源快照逐条核对
    ithome = load("realme_ithome.txt")
    chinadaily = load("realme_chinadaily.txt")
    for t, frag in ((ithome, "8GB+256GB，首销价 1599 元"),
                    (chinadaily, "真我12 Pro+共带来三个版本，8GB+256GB首销价1599元")):
        if re.sub(r"\s+", " ", frag) not in re.sub(r"\s+", " ", t):
            raise SystemExit(f"[中止] 媒体价片段未命中：{frag!r}")

    fa = []
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
        val = VALUES[fname]
        fa.append({
            "field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
            "sourceUrl": SPEC_URL, "evidenceText": verify_field(fname),
            "note": "已核（真我中国大陆官网规格页原文；快照落盘逐片段校验）",
        })

    fa.append({
        "field": "正式发布/开售日期", "value": DATE_DISPLAY, "valueAtAudit": "官方未列",
        "status": UNVERIFIED, "sourceUrl": SPEC_URL,
        "evidenceText": "真我中国大陆官网规格页与产品页均不含上市/开售日期字段；2024年2月27日发布、3月1日全渠道开售仅见 IT之家与中国日报网发布会报道。",
        "note": "官方未列，按可豁免字段处理（展示标注媒体口径）",
    })
    price_val = f"¥{PRICE:,}（{QUOTE}，发布会口径）"
    fa.append({
        "field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
        "status": PRESS, "sourceUrl": PRICE_URLS[0], "sourceUrls": list(PRICE_URLS),
        "evidenceText": PRICE_EV,
        "note": "官网规格页不列价格；两家媒体一致报道，界面标注「媒体价」",
    })

    specs = detail_specs()
    rec.update({
        "display": VALUES["屏幕"], "chip": VALUES["处理器"], "camera": VALUES["影像"],
        "battery": VALUES["电池"], "charging": VALUES["充电"], "weight": VALUES["重量"],
        "storage": VALUES["容量组合"],
        "storageOptions": ["8GB+256GB", "12GB+256GB", "12GB+512GB"],
        "priceCN": PRICE, "priceText": PRICE_TEXT,
        "selling": "同档首发 6400 万超光影潜望长焦 + 索尼 IMX890 双主摄，第二代骁龙 7s，6.7 英寸 2160Hz 护眼曲面屏，5000mAh + 67W，约 196g",
        "source": SPEC_URL, "sourceName": SPEC_NAME, "verified": True,
        "launchMonth": "2024-02", "launchDateDisplay": DATE_DISPLAY,
        "priceType": "press_reported_launch",
        "dataNote": f"{TODAY} 提档复审：纠正此前「realme.com/cn/* 404」的 slug 误判，实际大陆官网规格页为 realme-12proplus/specs；"
                    "屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按官网原文逐片段核验（含光圈与等效焦距）；"
                    "官网不列日期与价格，日期按可豁免字段登记（媒体口径），价格取 IT之家与中国日报网一致报道的 "
                    f"¥{PRICE:,}（{QUOTE}）按「媒体价」展示，零虚构字段。",
        "announcementSource": PRICE_URLS[0], "priceSource": PRICE_URLS[0],
        "priceSourceName": PRICE_SRC_NAME,
        "quoteTargetStorage": QUOTE,
        "quoteTargetStorageReason": "官网规格页列运行内存 8/12GB、存储空间 256/512GB，且 IT之家与中国日报网均明确 8GB+256GB 首销价 1599 元。",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": SPEC_URL, "specSourceName": SPEC_NAME,
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "正式发布/开售日期", "reason": DATE_REASON,
                             "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })
    rec["auditNotes"] = list(rec.get("auditNotes") or []) + [
        f"{TODAY} 提档复审：纠正此前「realme.com/cn/* 404」的 slug 误判，大陆官网规格页 https://www.realme.com/cn/realme-12proplus/specs 在线；"
        "屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按官网原文逐片段核验（含 f/2.6、f/1.8、f/2.2、f/2.4 光圈与 71/24/16mm 等效焦距）",
        f"{TODAY} 官网规格页与产品页不含发布/开售日期，按可豁免字段登记（展示标注媒体口径）；"
        f"价格取 IT之家与中国日报网发布会一致口径 ¥{PRICE:,}（{QUOTE}），界面标注「媒体价」",
        f"{TODAY} 档位 verified_press_price（7 项已核 + 1 项日期豁免 + 媒体价），可参与排名与推荐",
    ]
    # 清理归档阻塞标记
    for k in ("blockedReason", "blockedCheckedAt"):
        rec.pop(k, None)

    (DETAIL / f"{rid}.json").write_text(
        json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print(f"[OK] {rid} {rec['name']}：verified_press_price，¥{PRICE:,}（{QUOTE}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
