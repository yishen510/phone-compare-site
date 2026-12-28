#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第十四批：华硕 ROG 游戏手机 9 Pro / 9 / 8 Pro / 8（2026-12-28）。

来源：华硕 ROG 玩家国度中国官网规格页（rog.asus.com.cn/phones/rog-phone-*/spec/，静态 HTML 含完整规格原文）。
- 硬件 7 项（屏幕/处理器/影像/电池/充电/重量/容量组合）逐片段核验官网原文；
- 官网规格页不含上市/开售日期，日期按可豁免字段登记（展示处标注媒体口径）；
- 官网「ASUS estore 起价」为空、规格页不列价格，价格取发布会报道两家独立媒体一致口径
  （IT之家 + 手机中国 CNMO）→ verified_press_price（7 项已核 + 1 项豁免 + 媒体价）。

快照：_huawei_probe/specs/as/rog{9-pro,9,8-pro,8}.txt（HTML 提取纯文本；片段按空白归一化后匹配）
运行：python scripts/audit_asus_rog_batch_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "as"
TODAY = "2026-12-28"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"

TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / f"{key}.txt"
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[key] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[key]


def verify_field(case: dict, field: str, frags: list[str]) -> str:
    t = load(case["snap"])
    for f in frags:
        nf = re.sub(r"\s+", " ", f).strip()
        if nf not in t:
            raise SystemExit(f"[中止] {case['id']} {field} 片段未命中：{f!r}")
    return "；".join(frags) + "（华硕 ROG 中国官网规格页原文摘录）"


DATE_REASON = ("华硕 ROG 玩家国度中国官网规格页（rog.asus.com.cn/phones/*/spec/）不含上市/开售日期字段，"
               "页面「ASUS estore 起价」与促销信息栏为空；发布/开售时间仅见发布会报道（IT之家、手机中国口径一致），"
               "按可豁免字段登记并在展示处标注媒体口径。")

CASES = [
    # ================= 1. ROG 游戏手机 9 Pro =================
    dict(
        id="asus-rog-9-pro", name="华硕 ROG 游戏手机 9 Pro", snap="rog9-pro",
        spec_url="https://rog.asus.com.cn/phones/rog-phone-9-pro/spec/",
        spec_name="华硕 ROG 玩家国度中国官网 ROG 游戏手机 9 Pro 规格页",
        type="游戏性能旗舰", bestFor=["游戏性能", "续航", "影像"],
        selling="ROG 9 Pro（骁龙8至尊版 4.3GHz、185Hz 电竞屏、5800mAh、65W 有线 + 15W 无线）",
        display="6.78 英寸 FHD+（2400×1080）AMOLED 柔性屏 · 185Hz（E6，LTPO 1–120Hz）· 2500nits 峰值亮度 / 1600nits 全局亮度",
        chip="高通骁龙 8 至尊版（4.3GHz，64 位 8 核）+ Adreno 830",
        cameraRear="5000 万像素主摄（Sony Lytia 700，1/1.56\"，F1.9 光圈，23.8mm 等效焦距，OIS）+ 1300 万像素超广角（120° 自由曲面，12.7mm 等效焦距）+ 3200 万像素长焦（3 倍光学变焦，OIS）",
        cameraFront="3200 万像素",
        battery="5800mAh（等效，典型值）",
        charging="65W 有线充电（QC5.0 / PD）+ 15W 无线充电（Qi 1.3）",
        weight="227g", storage="16GB+512GB / 24GB+1TB",
        storageOptions=["16GB+512GB", "24GB+1TB"],
        os="Android 15（ROG UI）", dims="163.8 × 77 × 8.9mm",
        price=6299, quote="16GB+512GB",
        price_text="发布会口径首发价（16GB+512GB），非当前售价；官方规格页不列价格（ASUS estore 起价为空）",
        date_display="2024年11月19日发布（媒体口径，官网规格页未列）", launch_month="2024-11",
        price_urls=["https://digi.ithome.com/archiver/811/713.htm",
                    "https://m.cnmo.com/internet/figure/783883.html"],
        price_ev=("IT之家 2024-11-19：ROG 游戏手机 9 系列正式发布，ROG 游戏手机 9 Pro 16GB+512GB 6299 元、"
                  "24GB+1TB 8499 元（ROG 游戏手机 9 为 12GB+256GB 4999 元、12GB+512GB 5499 元）；"
                  "手机中国（CNMO）同日报道：ROG 9 Pro 16GB+512GB 价格 6299 元、24GB+1TB 价格 8499 元。"),
        price_src_name="IT之家 / 手机中国 CNMO（口径一致：16GB+512GB 6299 元）",
        frags={
            "屏幕": ["6.78\" 20:9 2400x1080 FHD+ AMOLED柔性屏", "185Hz E6，支持LTPO(1Hz-120Hz)", "2500nits峰值亮度；1600nits全局亮度"],
            "处理器": ["高通 ® 骁龙 ® 8 至尊版 4.3GHz, 64-bit, 8核处理器", "GPU: 高通 ® Adreno™ 830"],
            "影像": ["主摄镜头 Sony ® Lytia 700：5000万像素；OIS光学防抖；1/1.56\"大底；F/1.9光圈；23.8mm等效焦距",
                     "超广角镜头 1300万像素；120°自由曲面镜头；12.7mm等效焦距",
                     "长焦镜头 3200万像素；OIS光学防抖；3x光学变焦",
                     "3200万像素"],
            "电池": ["等效5800mAh电池（典型值）"],
            "充电": ["65W有线充电（QC5.0/PD）", "15W无线充电（Qi 1.3标准）"],
            "重量": ["227g", "163.8x77x8.9 mm"],
            "容量组合": ["LPDDR5X 16GB 512GB", "LPDDR5X 24GB 1TB"],
        },
    ),
    # ================= 2. ROG 游戏手机 9 =================
    dict(
        id="asus-rog-9", name="华硕 ROG 游戏手机 9", snap="rog9",
        spec_url="https://rog.asus.com.cn/phones/rog-phone-9/spec/",
        spec_name="华硕 ROG 玩家国度中国官网 ROG 游戏手机 9 规格页",
        type="游戏性能旗舰", bestFor=["游戏性能", "续航", "日常全能"],
        selling="ROG 9（骁龙8至尊版 4.3GHz、185Hz 电竞屏、5800mAh、65W 有线 + 15W 无线）",
        display="6.78 英寸 FHD+（2400×1080）AMOLED 柔性屏 · 185Hz（E6，LTPO 1–120Hz）· 2500nits 峰值亮度 / 1600nits 全局亮度",
        chip="高通骁龙 8 至尊版（4.3GHz，64 位 8 核）+ Adreno 830",
        cameraRear="5000 万像素主摄（Sony Lytia 700，1/1.56\"，F1.9 光圈，23.8mm 等效焦距，OIS）+ 1300 万像素超广角（120° 自由曲面，12.7mm 等效焦距）+ 500 万像素微距",
        cameraFront="3200 万像素",
        battery="5800mAh（等效，典型值）",
        charging="65W 有线充电（QC5.0 / PD）+ 15W 无线充电（Qi 1.3）",
        weight="227g", storage="12GB+256GB / 12GB+512GB",
        storageOptions=["12GB+256GB", "12GB+512GB"],
        os="Android 15（ROG UI）", dims="163.8 × 77 × 8.9mm",
        price=4999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB），非当前售价；官方规格页不列价格（ASUS estore 起价为空）",
        date_display="2024年11月19日发布（媒体口径，官网规格页未列）", launch_month="2024-11",
        price_urls=["https://digi.ithome.com/archiver/811/713.htm",
                    "https://m.cnmo.com/internet/figure/783883.html"],
        price_ev=("IT之家 2024-11-19：ROG 游戏手机 9 12GB RAM + 256GB 存储 4999 元、12GB + 512GB 5499 元；"
                  "手机中国（CNMO）同日报道：ROG 9 12GB+256GB 价格 4999 元、12GB+512GB 价格 5499 元。"),
        price_src_name="IT之家 / 手机中国 CNMO（口径一致：12GB+256GB 4999 元）",
        frags={
            "屏幕": ["6.78\" 20:9 2400x1080 FHD+ AMOLED柔性屏", "185Hz E6，支持LTPO(1Hz-120Hz)", "2500nits峰值亮度；1600nits全局亮度"],
            "处理器": ["高通 ® 骁龙 ® 8 至尊版 4.3GHz, 64-bit, 8核处理器", "GPU: 高通 ® Adreno™ 830"],
            "影像": ["主摄镜头 Sony ® Lytia 700：5000万像素；OIS光学防抖；1/1.56\"大底；F/1.9光圈；23.8mm等效焦距",
                     "超广角镜头 1300万像素；120°自由曲面镜头；12.7mm等效焦距",
                     "微距镜头 500万像素",
                     "3200万像素"],
            "电池": ["等效5800mAh电池（典型值）"],
            "充电": ["65W有线充电（QC5.0/PD）", "15W无线充电（Qi 1.3标准）"],
            "重量": ["227g", "163.8x77x8.9 mm"],
            "容量组合": ["LPDDR5X 12GB 256GB", "LPDDR5X 12GB 512GB"],
        },
    ),
    # ================= 3. ROG 游戏手机 8 Pro =================
    dict(
        id="asus-rog-8-pro", name="华硕 ROG 游戏手机 8 Pro", snap="rog8-pro",
        spec_url="https://rog.asus.com.cn/phones/rog-phone-8-pro/spec/",
        spec_name="华硕 ROG 玩家国度中国官网 ROG 游戏手机 8 Pro 规格页",
        type="游戏性能旗舰", bestFor=["游戏性能", "影像", "续航"],
        selling="ROG 8 Pro（第三代骁龙8、165Hz 三星 E6 屏、5500mAh、65W 有线 + 15W 无线、3 倍长焦）",
        display="6.78 英寸 FHD+（2400×1080）三星 E6 AMOLED · 165Hz（LTPO 1–120Hz）· 2500nits 峰值亮度 / 1600nits 全局亮度",
        chip="第三代骁龙 8 移动平台（3.3GHz）+ Adreno 750",
        cameraRear="5000 万像素主摄（Sony IMX890，1/1.56\"，F1.9 光圈，23.8mm 等效焦距，OIS）+ 1300 万像素超广角（120°，12.7mm 等效焦距）+ 3200 万像素长焦（3 倍光学变焦，f/2.4，OIS，65.3mm 等效焦距）+ 500 万像素微距",
        cameraFront="3200 万像素（像素合并输出 8MP，22mm 等效焦距）",
        battery="5500mAh（等效，典型值）",
        charging="65W 有线充电 + 15W 无线充电",
        weight="225g", storage="16GB+512GB / 24GB+1TB",
        storageOptions=["16GB+512GB", "24GB+1TB"],
        os="Android 14（ROG UI）", dims="163.8 × 76.8 × 8.9mm",
        price=5999, quote="16GB+512GB",
        price_text="发布会口径首发价（16GB+512GB），非当前售价；官方规格页不列价格（ASUS estore 起价为空）",
        date_display="2024年1月16日发布、1月18日开售（媒体口径，官网规格页未列）", launch_month="2024-01",
        price_urls=["https://ithome.com/0/745/566.htm",
                    "https://m.cnmo.com/sp/767137.html"],
        price_ev=("IT之家 2024-01-16：ROG 游戏手机 8 系列正式发布，ROG 8 Pro 16GB+512GB 5999 元、24GB+1TB 7999 元"
                  "（ROG 8 为 12GB+256GB 4799 元、16GB+256GB 5299 元）；"
                  "手机中国（CNMO）同日报道：ROG 8 Pro 16GB+512GB 售价 5999 元、24GB+1TB 售价 7999 元。"),
        price_src_name="IT之家 / 手机中国 CNMO（口径一致：16GB+512GB 5999 元）",
        frags={
            "屏幕": ["6.78英寸 FHD+ 2400×1080 165Hz 三星E6 AMOLED", "支持LTPO（1-120Hz）", "峰值亮度2500尼特，全局亮度1600尼特"],
            "处理器": ["第三代骁龙 ® 8移动平台, 3.3GHz", "Adreno 750"],
            "影像": ["主摄镜头：索尼 ® IMX890 50MP传感器；OIS光学防抖；1/1.56\"大底；F/1.9光圈；23.8mm等效焦距",
                     "超广角镜头：13MP；120°超广角镜头；12.7mm等效焦距",
                     "Third Rear Camera 32MP, f/2.4, OIS, 3X optical zoom",
                     "微距镜头：5MP；微距模式"],
            "电池": ["等效5500mAh（典型值）"],
            "充电": ["65W有线充电", "15W无线充电"],
            "重量": ["225g", "163.8x76.8x8.9 mm"],
            "容量组合": ["LPDDR5X 16GB 512GB", "LPDDR5X 24GB 1TB"],
        },
    ),
    # ================= 4. ROG 游戏手机 8 =================
    dict(
        id="asus-rog-8", name="华硕 ROG 游戏手机 8", snap="rog8",
        spec_url="https://rog.asus.com.cn/phones/rog-phone-8/spec/",
        spec_name="华硕 ROG 玩家国度中国官网 ROG 游戏手机 8 规格页",
        type="游戏性能旗舰", bestFor=["游戏性能", "续航", "日常全能"],
        selling="ROG 8（第三代骁龙8、165Hz 三星 E6 屏、5500mAh、65W 有线 + 15W 无线）",
        display="6.78 英寸 FHD+（2400×1080）三星 E6 AMOLED · 165Hz（LTPO 1–120Hz）· 2500nits 峰值亮度 / 1600nits 全局亮度",
        chip="第三代骁龙 8 移动平台（3.3GHz）+ Adreno 750",
        cameraRear="5000 万像素主摄（Sony IMX890，1/1.56\"，F1.9 光圈，23.8mm 等效焦距，OIS）+ 1300 万像素超广角（120°，12.7mm 等效焦距）+ 500 万像素微距",
        cameraFront="3200 万像素（像素合并输出 8MP，22mm 等效焦距）",
        battery="5500mAh（等效，典型值）",
        charging="65W 有线充电 + 15W 无线充电",
        weight="225g", storage="12GB+256GB / 16GB+256GB",
        storageOptions=["12GB+256GB", "16GB+256GB"],
        os="Android 14（ROG UI）", dims="163.8 × 76.8 × 8.9mm",
        price=4799, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB），非当前售价；官方规格页不列价格（ASUS estore 起价为空）",
        date_display="2024年1月16日发布、1月18日开售（媒体口径，官网规格页未列）", launch_month="2024-01",
        price_urls=["https://ithome.com/0/745/566.htm",
                    "https://m.cnmo.com/sp/767137.html"],
        price_ev=("IT之家 2024-01-16：ROG 游戏手机 8 12GB+256GB 4799 元、16GB+256GB 5299 元；"
                  "手机中国（CNMO）同日报道：ROG 8 12GB+256GB 售价 4799 元、16GB+256GB 售价 5299 元。"),
        price_src_name="IT之家 / 手机中国 CNMO（口径一致：12GB+256GB 4799 元）",
        frags={
            "屏幕": ["6.78英寸 FHD+ 2400×1080 165Hz 三星E6 AMOLED", "支持LTPO（1-120Hz）", "峰值亮度2500尼特，全局亮度1600尼特"],
            "处理器": ["第三代骁龙 ® 8移动平台, 3.3GHz", "Adreno 750"],
            "影像": ["主摄镜头：索尼 ® IMX890 50MP传感器；OIS光学防抖；1/1.56\"大底；F/1.9光圈；23.8mm等效焦距",
                     "超广角镜头：13MP；120°超广角镜头；12.7mm等效焦距",
                     "Third Rear Camera 5MP macro camera",
                     "微距镜头：5MP；微距模式"],
            "电池": ["等效5500mAh（典型值）"],
            "充电": ["65W有线充电", "15W无线充电"],
            "重量": ["225g", "163.8x76.8x8.9 mm"],
            "容量组合": ["LPDDR5X 12GB 256GB", "LPDDR5X 16GB 256GB"],
        },
    ),
]


def detail_specs(c: dict, price_short: str, date_short: str) -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", c["name"]], ["操作系统", c["os"]],
            ["首发参考价", price_short], ["发布/开售", date_short],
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
    for c in CASES:
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        rec = records[idx[c["id"]]]
        fa: list[dict] = []
        for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
            val = {
                "屏幕": c["display"], "处理器": c["chip"],
                "影像": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
                "电池": c["battery"], "充电": c["charging"], "重量": c["weight"],
                "容量组合": c["storage"],
            }[fname]
            ev = verify_field(c, fname, c["frags"][fname])
            fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                       "sourceUrl": c["spec_url"], "evidenceText": ev,
                       "note": "已核（华硕 ROG 中国官网规格页原文；快照落盘逐片段校验）"})

        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                   "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                   "evidenceText": "华硕 ROG 中国官网规格页不含上市/开售日期字段（ASUS estore 起价为空）；日期仅见发布会报道。",
                   "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})

        price_val = f"¥{c['price']:,}（{c['quote']}，发布会口径）"
        fa.append({"field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
                   "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                   "evidenceText": c["price_ev"],
                   "note": "官网规格页不列价格；两家媒体一致报道，界面标注「媒体价」"})

        date_short = c["date_display"]
        price_short = f"¥{c['price']:,}（{c['quote']}，媒体口径）"
        specs = detail_specs(c, price_short, date_short)
        rec.update({
            "name": c["name"], "type": c["type"],
            "display": c["display"], "chip": c["chip"],
            "camera": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "storage": c["storage"], "os": c["os"],
            "storageOptions": list(c["storageOptions"]),
            "priceCN": c["price"], "priceText": c["price_text"],
            "selling": c["selling"], "bestFor": list(c["bestFor"]),
            "source": c["spec_url"], "sourceName": c["spec_name"], "verified": True,
            "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "priceType": "press_reported_launch",
            "dataNote": f"{TODAY} 官网规格页逐片段核验：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项官方已核（快照落盘）；"
                        f"官方页不列价格与日期，价格取发布会报道媒体一致口径（{'、'.join(c['price_urls'])}），"
                        f"界面按「媒体价」展示；日期按可豁免字段登记（媒体口径）。",
            "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
            "priceSourceName": c["price_src_name"],
            "quoteTargetStorage": c["quote"],
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
            "parameterAuditStatus": "verified",
            "specSource": c["spec_url"], "specSourceName": c["spec_name"],
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa,
            "fieldExemptions": [{"field": "正式发布/开售日期", "reason": DATE_REASON,
                                 "decidedAt": TODAY, "decidedBy": "审计"}],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })
        old = list(rec.get("auditNotes") or [])
        auto_note = next((n for n in old if "自动监测发现" in n), None)
        notes = ([auto_note] if auto_note else []) + [
            f"{TODAY} 官网转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按华硕 ROG 中国官网规格页原文核验（快照落盘逐片段校验）",
            f"{TODAY} 官方规格页不含日期且不列价格；日期按可豁免字段登记（展示标注媒体口径），价格取发布会报道两家一致口径 ¥{c['price']:,}（{c['quote']}），界面标注「媒体价」",
            f"{TODAY} 档位 verified_press_price（7 项已核 + 1 项豁免 + 媒体价），可参与排名与推荐",
        ]
        rec["auditNotes"] = notes
        (DETAIL / f"{c['id']}.json").write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"[OK] {c['id']} {c['name']}：verified_press_price，¥{c['price']:,}（{c['quote']}）")

    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
