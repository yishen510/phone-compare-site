#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第十一批：真我 GT7 Pro 竞速版 / 真我 13 Pro+（2026-12-28）。

来源：realme 中国官网「参数规格」页 `https://www.realme.com/cn/<slug>/specs`（SSR，直接读取，无需渲染）。
- 硬件 7 项（屏幕/处理器/影像/电池/充电/重量/容量组合）官方已核
- 官网规格页不列上市日期 → 日期按可豁免字段登记（展示标注媒体口径）
- 价格取发布会两家媒体一致报道
→ auditStatus=verified_press_price（7 项已核 + 1 项豁免 + 媒体价 = 9）。

快照：_huawei_probe/specs/rm/snap_realme-gt-7pro-jingsu.txt / snap_realme-13pro-plus.txt
运行：python scripts/audit_realme_batch_20261228.py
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
    return "；".join(frags) + "（官网原文摘录）"


CASES = [
    # ================= 1. 真我 GT7 Pro 竞速版 =================
    dict(
        id="realme-gt7-proracing", name="真我 GT7 Pro 竞速版", snap="snap_realme-gt-7pro-jingsu",
        spec_url="https://www.realme.com/cn/realme-gt-7pro-jingsu/specs",
        spec_name="realme 中国官网 真我GT7 Pro竞速版 参数页",
        type="性能游戏", bestFor=["性能游戏", "续航", "性价比"],
        selling="真我 GT7 Pro 竞速版（骁龙8至尊版 + 6.78 英寸 6000nit 屏 + 6500mAh + 120W）",
        display="6.78 英寸 电竞苍穹屏 · 450PPI · 峰值亮度 6000nit · 瞬时触控采样率 2600Hz · 92.8% 屏占比",
        chip="高通骁龙®8至尊版移动平台（3nm，八核 64 位，最高主频 4.32GHz，Adreno 830 @1100MHz）",
        cameraRear="后置：5000 万像素主摄（索尼 IMX896，1/1.56 英寸，等效焦距 24mm，FOV 84.4°，f/1.8，6P，OIS）+ 800 万像素超广角（等效焦距 16mm，FOV 112°，f/2.2，5P）",
        cameraFront="索尼 1600 万像素超清自拍相机（FOV 82.3°，f/2.45，5P）",
        battery="6500mAh（典型值）/ 6310mAh（额定值）",
        charging="120W 光速秒充（标配 120W 闪充适配器）",
        weight="约 218g",
        storage="12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB"],
        os="realme UI 6.0（基于 Android 15）",
        dims="162.45 × 76.89 × 8.55mm",
        price=3099, quote="12GB+256GB",
        price_text="发布会口径售价（12GB+256GB 3099元；16GB+256GB 3399元、12GB+512GB 3699元、16GB+512GB 3999元；国补后 2634.15元起），2025年2月13日发布并开售，非当前售价；官网规格页不列价格",
        date_display="2025年2月13日发布并开售（媒体口径）", launch_month="2025-02",
        date_reason="realme 中国官网参数规格页不列上市/开售日期；该机于 2025年2月13日真我 GT7 Pro 竞速版发布会发布并开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://m.mnw.cn/news/digi/2991462.html",
                    "https://wap.zol.com.cn/2121/2120467/index.html"],
        price_ev=("闽南网 2025-02-13：真我GT7 Pro竞速版正式发布，首发起售价 3099 元——12GB+256GB 3099 元、16GB+256GB 3399 元、"
                  "12GB+512GB 3699 元、16GB+512GB 3999 元，国补后到手 2634 元起；中关村在线：可选版本 12GB+256GB 3099 元、"
                  "16GB+256GB 3399 元、12GB+512GB 3699 元、16GB+512GB 3999 元。"),
        price_src_name="闽南网 / 中关村在线（口径一致：12GB+256GB 3099 元）",
        frags={
            "屏幕": ["屏幕尺寸：6.78英寸", "分辨率：450PPI 超视网膜分辨率", "峰值亮度：6000nit", "瞬时触控采样率：2600Hz", "屏占比：92.8%", "色彩显示：10.7亿色彩"],
            "处理器": ["高通骁龙®8至尊版移动平台", "CPU: 3nm 低功耗工艺，八核 64 位，4.32GHz 最高主频", "GPU: Adreno™ 830 @1100MHz"],
            "影像": ["5000万像素主摄", "Sony IMX896", "传感器尺寸：1/1.56”", "等效焦距：24mm", "光圈：f/1.8", "镜片组合：6P", "支持 OIS",
                     "800 万像素超广角摄像头", "等效焦距：16mm", "光圈：f/2.2", "镜片组合：5P", "索尼 1600 万像素超清自拍相机", "光圈：f/2.45"],
            "电池": ["6500mAh 长续航（典型值）", "电池容量额定值 6310mAh"],
            "充电": ["120W 光速秒充", "标配 120W 闪充适配器"],
            "重量": ["重量: 约218g"],
            "容量组合": ["最高 16GB + 512GB", "运行内存：12/16GB", "存储空间：256/512GB"],
        },
    ),
    # ================= 2. 真我 13 Pro+ =================
    dict(
        id="realme-13-pro", name="真我 13 Pro+", snap="snap_realme-13pro-plus",
        spec_url="https://www.realme.com/cn/realme-13pro-plus/specs",
        spec_name="realme 中国官网 真我13 Pro+ 参数页",
        type="影像长焦", bestFor=["拍照视频", "轻薄", "屏幕"],
        selling="真我 13 Pro+（索尼 LYT-701 主摄 + LYT-600 潜望长焦 + 6.7 英寸曲面屏 + 5200mAh）",
        display="6.7 英寸 OLED 曲面屏 · FHD+ 2412×1080 · 最高 120Hz · 局部峰值 2000nits · 10.7 亿色 · 100% DCI-P3",
        chip="第二代骁龙 7s（4nm，八核 64 位，最高主频 2.4GHz，Adreno 710）",
        cameraRear="后置三摄：索尼 LYT-701 5000 万像素旗舰主摄（1/1.56 英寸，等效焦距 24mm，84.4°，f/1.88，6P，OIS）+ 索尼 LYT-600 5000 万像素潜望长焦（1/1.95 英寸，等效焦距 73mm，32.8°，f/2.65，1G3P，OIS）+ 800 万像素超广角（等效焦距 16mm，112°，f/2.2，5P）",
        cameraFront="索尼 3200 万像素超清自拍相机（FOV 90°，f/2.45，5P）",
        battery="5200mAh（典型值）/ 5050mAh（额定值）",
        charging="80W 智慧闪充（标配 80W 闪充适配器）",
        weight="约 185.5g（皮革）/ 约 190g（玻璃）",
        storage="12GB+256GB / 12GB+512GB（官网规格页标示 RAM 8/12GB、存储 128G/256GB/512GB；在售版本为 12GB+256GB / 12GB+512GB）",
        storageOptions=["12GB+256GB", "12GB+512GB"],
        os="realme UI 5.0（基于 Android 14）",
        dims="161.34 × 73.91 × 8.41mm（皮革）/ 8.23mm（玻璃）",
        price=1999, quote="12GB+256GB",
        price_text="发布会口径售价（12GB+256GB 1999元；12GB+512GB 2299元），2024年8月22日发布并于当日14:30开售，非当前售价；官网规格页不列价格",
        date_display="2024年8月22日发布并开售（媒体口径）", launch_month="2024-08",
        date_reason="realme 中国官网参数规格页不列上市/开售日期；该机于 2024年8月22日真我13 Pro 系列发布会发布并于当日14:30开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.chinanews.com.cn/cj/2024/08-22/10272971.shtml",
                    "https://www.toutiao.com/article/7405870637933150772/"],
        price_ev=("中国新闻网 2024-08-22：真我13 Pro系列新品正式发布，真我13 Pro+ 12GB+256GB 版本售价 1999 元、"
                  "12GB+512GB 版本售价 2299 元，8月22日 14:30 正式开售；中国网科技（今日头条）2024-08-22："
                  "真我13 Pro+ 12GB+256GB 版本售价 1999 元，12GB+512GB 版本售价 2299 元，现已正式开售。"),
        price_src_name="中国新闻网 / 中国网科技（口径一致：12GB+256GB 1999 元）",
        frags={
            "屏幕": ["尺寸：6.7英寸（17.02cm）", "主屏材质：OLED", "FHD+(2412×1080)", "刷新率：最高120Hz", "局部峰值最高2000nits", "典型值600nits"],
            "处理器": ["第二代骁龙 7s", "CPU：4nm 低功耗工艺，八核 64 位，2.4GHz 最高主频", "GPU：Adreno 710"],
            "影像": ["索尼LYT-701 5000万像素旗舰主摄", "传感器尺寸：1/1.56”", "等效焦距：24mm", "光圈：f/1.88", "镜片组合：6P", "支持OIS",
                     "索尼LYT-600 5000万像素潜望长焦", "传感器尺寸：1/1.95”", "等效焦距：73mm", "光圈：f/2.65", "镜片组合：1G3P", "支持 OIS",
                     "800 万像素超广角摄像头", "等效焦距：16mm", "光圈：f/2.2", "镜片组合：5P", "索尼 3200 万像素超清自拍相机", "光圈：f/2.45"],
            "电池": ["5200mAh 长续航（典型值）", "电池容量额定值 5050mAh"],
            "充电": ["80W 智慧闪充", "标配 80W 闪充适配器"],
            "重量": ["重量约：185.5g", "重量约：190g"],
            "容量组合": ["最高 12GB + 512GB", "运行内存：8/12GB", "存储空间：128G/256GB/512GB"],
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
    idx = {r.get("id"): i for i, r in enumerate(data)}
    for c in CASES:
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        rec = data[idx[c["id"]]]
        fa: list[dict] = []
        vals = {
            "屏幕": c["display"], "处理器": c["chip"],
            "影像": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
            "电池": c["battery"], "充电": c["charging"], "重量": c["weight"],
            "容量组合": c["storage"],
        }
        for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
            ev = verify_field(c, fname, c["frags"][fname])
            fa.append({"field": fname, "value": vals[fname], "valueAtAudit": vals[fname], "status": VERIFIED,
                       "sourceUrl": c["spec_url"], "evidenceText": ev,
                       "note": "已核（厂商官网参数页原文；快照落盘逐片段校验）"})

        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                   "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                   "evidenceText": "realme 官网参数规格页不含上市/开售日期字段；日期仅见发布会报道。",
                   "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
        exemptions = [{"field": "正式发布/开售日期", "reason": c["date_reason"],
                       "decidedAt": TODAY, "decidedBy": "审计"}]

        fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                   "valueAtAudit": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                   "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                   "evidenceText": c["price_ev"],
                   "note": "官网规格页不列价格；两家媒体一致报道，界面标注「媒体价」"})

        price_short = f"¥{c['price']:,}（{c['quote']}，媒体口径）"
        specs = detail_specs(c, price_short, c["date_display"])
        rec.update({
            "name": c["name"], "type": c["type"],
            "display": c["display"], "chip": c["chip"],
            "camera": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "storage": c["storage"], "os": c["os"],
            "storageOptions": list(c["storageOptions"]),
            "priceCN": c["price"], "priceText": c["price_text"],
            "selling": c["selling"], "bestFor": list(c["bestFor"]),
            "source": c["spec_url"], "sourceName": c["spec_name"],
            "verified": True,
            "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "priceType": "press_reported_launch",
            "dataNote": f"{TODAY} 存量未过审转官方终审：硬件 7 项按 realme 中国官网参数规格页原文核验（快照落盘逐片段校验），"
                        f"官方规格页不列首发价与日期，价格取发布会两家媒体一致报道（{'、'.join(c['price_urls'])}），"
                        f"界面按「媒体价」展示；日期按可豁免登记并标注媒体口径。",
            "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
            "priceSourceName": c["price_src_name"],
            "quoteTargetStorage": c["quote"],
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported", "parameterAuditStatus": "verified",
            "specSource": c["spec_url"], "specSourceName": c["spec_name"],
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa, "fieldExemptions": exemptions,
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })
        old = list(rec.get("auditNotes") or [])
        rec["auditNotes"] = old + [
            f"{TODAY} 存量未过审转官方终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按 realme 中国官网参数规格页原文核验（快照落盘逐片段校验）",
            f"{TODAY} 价格取发布会报道两家口径一致：¥{c['price']:,}（{c['quote']}），界面标注「媒体价」；档位 verified_press_price",
            f"{TODAY} 官网规格页不含上市/开售日期，日期按可豁免字段登记，展示标注媒体口径（{c['date_display']}）",
        ]
        (DETAIL / f"{c['id']}.json").write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"[OK] {c['id']} {c['name']}：verified_press_price，¥{c['price']:,}（{c['quote']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
