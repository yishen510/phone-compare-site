#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第十批：OPPO K15 / OPPO A6i / 一加 Ace 5 竞速版（2026-12-28）。

来源：OPPO 官方商城 / OPPO 中国官网产品页（渲染后读取，含「商品参数/全部参数」）+ 一加官网规格页（渲染后读取）。
- OPPO K15、A6i：硬件 7 项 + 上市时间（官网商品参数「上市时间」）官方已核，价格取发布会/开售两家媒体一致报道 → verified_press_price（8 已核 + 媒体价）
- 一加 Ace 5 竞速版：硬件 7 项官方已核，官方规格页不列日期 → 日期按可豁免字段登记，价格取两家媒体一致报道 → verified_press_price（7 已核 + 1 豁免 + 媒体价）

快照：_huawei_probe/specs/op/snap_k15.txt / snap_a6i.txt / snap_ace5r.txt
运行：python scripts/audit_oppo_oneplus_batch_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "op"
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
    # ================= 1. OPPO K15 =================
    dict(
        id="oppo-k15", name="OPPO K15", snap="snap_k15",
        spec_url="https://store.oppo.com/cn/app/product/index?skuId=42017",
        spec_name="OPPO 官方商城 OPPO K15 商品参数页（渲染后读取）",
        type="长续航性能机", bestFor=["续航", "性能游戏", "耐用防护"],
        selling="OPPO K15（6.59 英寸 1.5K 屏 + 天玑 7360 SUPER + 8000mAh + 80W）",
        display="6.59 英寸 AMOLED 柔性屏 · FHD+ 2760×1256 · 60/90/120Hz 智能切换（最高 120Hz）· 460 PPI",
        chip="MediaTek 天玑 7360 SUPER（8 核：4 大核 + 4 小核，最高主频 2.5GHz，Arm Mali-G615@1047MHz）",
        cameraRear="后置双摄：5000 万像素广角主摄（f/1.8，等效焦距 26 毫米，5P 镜头，AF，两轴 OIS 防抖）+ 5000 万像素超广角（f/2.2，等效焦距 16 毫米，6P 镜头，143° 广视角）",
        cameraFront="5000 万像素摄像头（f/2.0，等效焦距 18 毫米，5P 镜头，AF）",
        battery="8000mAh（典型值）/ 7755mAh（额定值）",
        charging="最大支持 80W 超级闪充，80W UFCS 融合快充",
        weight="约 205g（疾速白）/ 约 206g（疾风灰）",
        storage="12GB+256GB",
        storageOptions=["12GB+256GB"],
        os="ColorOS（官网商品参数未列版本号）",
        dims="158.30 × 75.13 × 8.27mm（疾速白）/ 8.31mm（疾风灰）",
        price=2299, quote="12GB+256GB",
        price_text="开售定价（12GB+256GB 2299元，叠加国补后 1954.15元），2026年7月24日开售，非当前售价；官网商城页不列首发价",
        date_display="2026年7月上市（官网商品参数「上市时间」；7月24日开售为媒体口径）", launch_month="2026-07",
        price_urls=["https://m.ithome.com/html/980938.htm",
                    "https://m.zol.com.cn/article/12204505.html"],
        price_ev=("IT之家 2026-07-24：OPPO K15 今日开售，仅有 12GB+256GB 一个版本，售价 2299 元，叠加国补后 1954.15 元；"
                  "中关村在线 2026-07-24：OPPO K15 于 2026 年 7 月 24 日正式上市，首发仅推出 12GB+256GB 单一配置版本，定价 2299 元。"),
        price_src_name="IT之家 / 中关村在线（口径一致：12GB+256GB 2299 元）",
        frags={
            "屏幕": ["屏幕尺寸 6.59 英寸", "FHD+ 2760×1256 像素", "AMOLED 柔性屏", "60/90/120Hz 智能切换，最高支持 120Hz", "460 PPI"],
            "处理器": ["MediaTek 天玑 7360 SUPER", "8 核心（4 大核+4 小核）", "最高主频 2.5GHz", "Arm Mali-G615@1047MHz"],
            "影像": ["5000 万像素广角摄像头：f/1.8，等效焦距 26 毫米，5P 镜头，支持 AF 自动对焦，支持两轴 OIS 防抖",
                     "5000 万像素超广角摄像头：f/2.2，等效焦距 16 毫米，6P 镜头，143° 广视角",
                     "5000 万像素摄像头：f/2.0，等效焦距 18 毫米，5P 镜头，支持 AF 自动对焦"],
            "电池": ["8000 mAh/30 Wh（典型值）", "7755 mAh/29.09 Wh（额定值）"],
            "充电": ["最大支持：80 W 超级闪充，80 W UFCS 融合快充"],
            "重量": ["约 205g（疾速白）", "约 206g（疾风灰）"],
            "容量组合": ["已选 疾速白，12GB+256GB，官方标配"],
            "日期": ["产品名称 OPPO K15", "上市时间 2026 年 7 月"],
        },
    ),
    # ================= 2. OPPO A6i =================
    dict(
        id="oppo-a6i", name="OPPO A6i", snap="snap_a6i",
        spec_url="https://www.oppo.com/cn/smartphones/series-a/a6i",
        spec_name="OPPO 中国官网 OPPO A6i 商品参数页（渲染后读取）",
        type="入门长续航", bestFor=["续航", "大屏", "耐用防护"],
        selling="OPPO A6i（6.67 英寸 120Hz LCD + 天玑 6300 + 6000mAh + 45W）",
        display="6.67 英寸 LCD 直屏 · HD+ 1604×720 · 120/90/60Hz 智能切换（最高 120Hz）· 264 PPI",
        chip="MediaTek 天玑 6300（8 核：2 大核 + 6 小核，最高主频 2.4GHz，ARM Mali-G57 MC2@1072MHz）",
        cameraRear="后置：5000 万像素广角主摄（f/1.8，等效焦距 27 毫米，5P 镜头，AF）+ 200 万像素黑白摄像头（f/2.4，等效焦距 22 毫米，3P 镜头）",
        cameraFront="800 万像素摄像头（f/2.0，等效焦距 25 毫米，4P 镜头）",
        battery="6000mAh（典型值）/ 5860mAh（额定值）",
        charging="最大支持 45W 超级闪充，45W UFCS 融合快充",
        weight="约 194g",
        storage="6GB+128GB / 8GB+128GB / 8GB+256GB",
        storageOptions=["6GB+128GB", "8GB+128GB", "8GB+256GB"],
        os="ColorOS（官网商品参数未列版本号）",
        dims="165.71 × 76.24 × 7.99mm",
        price=799, quote="6GB+128GB",
        price_text="首发价（6GB+128GB 首发 799元，定价 899元；8GB+128GB 999元、8GB+256GB 1099元），9月12日开售，非当前售价；官网商城页不列首发价",
        date_display="2025年9月上市（官网商品参数「上市时间」；9月9日上架、9月12日发首销为媒体口径）", launch_month="2025-09",
        price_urls=["https://www.ithome.com/0/881/529.htm",
                    "https://voice.hupu.com/bbs/634753611"],
        price_ev=("IT之家 2025-09-09：OPPO A6i 上架，6GB+128GB 899 元、首发价 799 元；8GB+128GB 999 元；"
                  "8GB+256GB 1099 元，手机将于 9 月 12 日发售；虎扑（转载 IT之家同稿）2025-09-09：同样列出 6GB+128GB 899 元、"
                  "首发价 799 元，8GB+128GB 999 元，8GB+256GB 1099 元。"),
        price_src_name="IT之家（虎扑同稿转载，口径一致：6GB+128GB 首发 799 元）",
        frags={
            "屏幕": ["屏幕尺寸 6.67 英寸", "HD+ 1604×720 像素", "面板材质 LCD 屏", "120/90/60Hz 智能切换，最高支持 120Hz", "264 PPI"],
            "处理器": ["MediaTek 天玑6300", "8 核心（2 大核+6 小核）", "最高主频 2.4GHz", "ARM Mali-G57 MC2@1072MHz"],
            "影像": ["5000 万像素广角摄像头：f/1.8，等效焦距 27 毫米，5P 镜头，支持 AF 自动对焦",
                     "200 万像素黑白摄像头：f/2.4，等效焦距 22 毫米，3P 镜头",
                     "800 万像素摄像头：f/2.0，等效焦距 25 毫米，4P 镜头"],
            "电池": ["6000 mAh/23.52 Wh（典型值）", "5860 mAh/22.98 Wh（额定值）"],
            "充电": ["最大支持：45 W 超级闪充，45 W UFCS 融合快充"],
            "重量": ["重量 约 194g"],
            "容量组合": ["版本 6GB+128GB 8GB+128GB 8GB+256GB"],
            "日期": ["产品名称 OPPO A6i 5G", "上市时间 2025 年 9 月"],
        },
    ),
    # ================= 3. 一加 Ace 5 竞速版 =================
    dict(
        id="oneplus-ace-5-racing", name="一加 Ace 5 竞速版", snap="snap_ace5r",
        spec_url="https://www.oneplus.com/cn/ace-5-race-specs",
        spec_name="一加中国官网 一加 Ace 5 竞速版 参数规格页（渲染后读取）",
        type="性能游戏", bestFor=["性能游戏", "续航", "性价比"],
        selling="一加 Ace 5 竞速版（天玑 9400e + 6.77 英寸 120Hz + 7100mAh + 80W）",
        display="6.77 英寸 直屏 · FHD+ 2392×1080 · 60/90/120Hz 智能切换（最高 120Hz）· 387 PPI",
        chip="MediaTek 天玑 9400e（4nm，8 核：4 超大核 + 4 大核，最高主频 3.4GHz，ARM Immortalis G720，NPU 790）",
        cameraRear="后置：5000 万像素广角主摄（f/1.8，等效焦距 26mm，5P 镜头，AF，两轴 OIS 防抖）+ 200 万像素人像摄像头（f/2.4，等效焦距 22mm，3P 镜头）",
        cameraFront="1600 万像素摄像头（f/2.4，等效焦距 23mm，4P 镜头）",
        battery="7100mAh（典型值）/ 6930mAh（额定值）",
        charging="80W 超级闪充",
        weight="约 200g",
        storage="12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB"],
        os="ColorOS 15.0（OPPO 官方支持页参数介绍）",
        dims="163.58 × 76.02 × 8.17mm（旷野绿、磐石黑）/ 8.27mm（逐浪白）",
        price=1799, quote="12GB+256GB",
        price_text="发布会口径售价（12GB+256GB 1799元；16GB+256GB 2099元、12GB+512GB 2299元、16GB+512GB 2499元；国补后 1529.15元起），2025年5月27日发布并开售，非当前售价；官网规格页不列价格",
        date_display="2025年5月27日发布并开售（媒体口径）", launch_month="2025-05",
        date_reason="一加官网规格页不列上市/开售日期；该机于 2025年5月27日一加 Ace 5 至尊系列新品发布会发布并全渠道开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://ithome.com/0/856/323.htm",
                    "https://www.163.com/dy/article/K0J7OTL305119MAU.html"],
        price_ev=("IT之家 2025-05-27：一加 Ace 5 竞速版发布，售价 1799 元起——12GB+256GB 定价 1799 元、"
                  "16GB+256GB 2099 元、12GB+512GB 2299 元、16GB+512GB 2499 元；TechWeb（网易号）2025-05-27："
                  "一加 Ace 5 竞速版售价 1799 元起，国补后 1529.15 元起。"),
        price_src_name="IT之家 / TechWeb（口径一致：12GB+256GB 1799 元）",
        frags={
            "屏幕": ["尺寸：6.77 英寸", "屏幕类型：直面屏", "分辨率：FHD+ 2392×1080像素", "像素密度：387 PPI",
                     "刷新率：60/90/120Hz 智能切换，最高支持 120Hz"],
            "处理器": ["平台：MediaTek 天玑 9400e", "SoC工艺：4 纳米", "CPU 主频：8核心 (4超大核 + 4大核)，最高主频 3.4GHz",
                     "GPU：ARM Immortalis G720", "AI：NPU 790"],
            "影像": ["后置 广角（主摄）：5000 万像素，f/1.8，等效焦距 26mm，5P 镜头，支持 AF 自动对焦，支持两轴 OIS 防抖",
                     "人像摄像头：200 万像素，f/2.4，等效焦距 22mm，3P 镜头",
                     "1600 万摄像头：f/2.4，等效焦距 23mm，4P 镜头"],
            "电池": ["7100mAh/27.84Wh（典型值）", "6930mAh/27.17Wh（额定值）"],
            "充电": ["80W 超级闪充"],
            "重量": ["重量：约 200g"],
            "容量组合": ["配置组合：12GB + 256GB, 12GB + 512GB, 16GB + 256GB, 16GB + 512GB"],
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
        exempt_date = "date_reason" in c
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
                       "note": "已核（厂商官网原文；快照落盘逐片段校验）"})

        exemptions = []
        if exempt_date:
            fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                       "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                       "evidenceText": "一加官网规格页不含上市/开售日期字段；日期仅见发布会报道。",
                       "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
            exemptions.append({"field": "正式发布/开售日期", "reason": c["date_reason"],
                               "decidedAt": TODAY, "decidedBy": "审计"})
        else:
            ev = verify_field(c, "日期", c["frags"]["日期"])
            fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": c["date_display"],
                       "status": VERIFIED, "sourceUrl": c["spec_url"], "evidenceText": ev,
                       "note": "已核（厂商官网商品参数「上市时间」原文）"})

        fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                   "valueAtAudit": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                   "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                   "evidenceText": c["price_ev"],
                   "note": "官网商品/规格页不列首发价；两家媒体一致报道，界面标注「媒体价」"})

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
            "dataNote": f"{TODAY} 存量未过审转官方终审：硬件 7 项按厂商官网页面原文核验（快照落盘逐片段校验），"
                        f"价格为发布会/开售两家媒体一致报道（{'、'.join(c['price_urls'])}），界面按「媒体价」展示。",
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
        notes = [
            f"{TODAY} 存量未过审转官方终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按厂商官网页面原文核验（快照落盘逐片段校验）",
            f"{TODAY} 价格取发布会/开售报道两家口径一致：¥{c['price']:,}（{c['quote']}），界面标注「媒体价」；档位 verified_press_price",
        ]
        if exempt_date:
            notes.append(f"{TODAY} 官网规格页不含上市/开售日期，日期按可豁免字段登记，展示标注媒体口径（{c['date_display']}）")
        else:
            notes.append(f"{TODAY} 上市时间取自官网商品参数「上市时间」；开售日期为媒体口径（{c['date_display']}）")
        rec["auditNotes"] = old + notes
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
