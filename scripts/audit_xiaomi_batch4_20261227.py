#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第五批：小米系 4 台（REDMI Note 17 / Note 15 Pro / 小米 Civi 4 Pro / REDMI K70 至尊版）（2026-12-27）。

口径同前：小米中国官网参数页 7 项硬件原文 `verified_official_page_reviewed`
+ 发布会/首销媒体一致价 `cross_checked_press_reports`（priceType=press_reported_launch）
+ 官网参数页不列上市日期 → `fieldExemptions` 仅日期 1 项。
→ auditStatus=verified_press_price（7 项已核 + 1 项豁免 + 媒体价 = 9）。

快照：_huawei_probe/specs/mi2/（dump_many.js 渲染）。
运行：python scripts/audit_xiaomi_batch4_20261227.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "mi2"
TODAY = "2026-12-27"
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
    # ================= 1. REDMI Note 17 =================
    dict(
        id="xiaomi-note-17", name="REDMI Note 17", snap="mi_note17",
        spec_url="https://www.mi.com/prod/redmi-note-17/specs",
        spec_name="小米官网 REDMI Note 17 参数页",
        type="入门大屏长续航", bestFor=["大屏", "续航", "性价比"],
        selling="REDMI Note 17（7 英寸 OLED 大屏 + 8000mAh + 45W + 第四代骁龙4）",
        display="7 英寸 OLED 直屏 · 2396×1080 · 最高120Hz · 多场景峰值亮度1800nits",
        chip="第四代骁龙4（4nm，八核最高2.3GHz，Adreno GPU）",
        cameraRear="5000 万像素主摄（ƒ/1.8，5P 镜头）+ ƒ/2.0 光圈副摄",
        cameraFront="800 万像素高清相机",
        battery="8000mAh（典型值）/ 7850mAh（额定值）",
        charging="45W 有线快充 / 22.5W 有线反充",
        weight="225g",
        storage="6GB+128GB / 8GB+128GB / 8GB+256GB",
        storageOptions=["6GB+128GB", "8GB+128GB", "8GB+256GB"],
        os="Xiaomi HyperOS 3",
        dims="169.70 × 79.14 × 8.26mm",
        price=1299, quote="6GB+128GB",
        price_text="发布会口径首发价（6GB+128GB 1299元；8GB+128GB 1399元、8GB+256GB 1599元），非当前售价；官网参数页不列价格",
        date_display="2026年7月14日发布（媒体口径）", launch_month="2026-07",
        date_reason="小米官网 REDMI Note 17 参数页不含上市/开售日期字段；该机于 2026年7月14日 REDMI Note 17 系列发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/0/976/714.htm",
                    "https://m.zol.com.cn/article/12158602.html"],
        price_ev=("IT之家 2026-07-14：REDMI Note 17 定价 1299 元起——6GB+128GB 1299 元、8GB+128GB 1399 元、"
                  "8GB+256GB 1599 元；中关村在线：REDMI Note 17 6GB+128GB 售价 1299 元、8GB+128GB 首销价 1399 元、"
                  "8GB+256GB 首销价 1599 元。"),
        price_src_name="IT之家 / 中关村在线（口径一致：6GB+128GB 1299 元）",
        frags={
            "屏幕": ["7″ OLED 护眼屏", "类型：OLED 直屏", "分辨率：2396 × 1080", "显示帧率：最高 120Hz", "多场景峰值亮度：1800nits"],
            "处理器": ["第四代骁龙®4移动平台", "工艺制程：4nm 工艺制程", "最高主频 2.3GHz", "Adreno GPU"],
            "影像": ["5000万高清主摄", "ƒ/1.8 光圈 | 5P 镜头", "ƒ/2.0 光圈", "前置 800万高清相机"],
            "电池": ["8000mAh(typ) / 7850mAh(min)"],
            "充电": ["45W 有线快充* 22.5W 有线反充*"],
            "重量": ["重量：225g"],
            "容量组合": ["8GB+256GB 最高可选", "内存：6GB/8GB 存储：128GB/256GB", "LPDDR4x 内存 UFS 2.2"],
        },
    ),
    # ================= 2. REDMI Note 15 Pro =================
    dict(
        id="red-note15p", name="REDMI Note 15 Pro", snap="mi_note15p",
        spec_url="https://www.mi.com/prod/redmi-note-15-pro/specs",
        spec_name="小米官网 REDMI Note 15 Pro 参数页",
        type="中端耐用长续航", bestFor=["续航", "耐用防护", "性价比"],
        selling="REDMI Note 15 Pro（天玑7400-Ultra + 7000mAh + 45W + 6.83″1.5K 屏 + IP68）",
        display="6.83 英寸 OLED 直屏 · 2772×1280 · 最高120Hz · 峰值亮度3200nits",
        chip="天玑7400-Ultra（台积电4nm，八核最高2.6GHz，Mali-G615 MC2）",
        cameraRear="5000 万像素索尼 LYT-600 主摄（1/1.95\"，ƒ/1.5，OIS）+ 800 万像素超广角（112°）",
        cameraFront="2000 万像素高清人像前摄",
        battery="7000mAh（典型值）/ 6880mAh（额定值）",
        charging="45W 有线快充 / 22.5W 有线反充",
        weight="210.6g",
        storage="8GB+256GB / 12GB+256GB / 12GB+512GB",
        storageOptions=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
        os="Xiaomi HyperOS 2",
        dims="163.61 × 78.09 × 7.78mm",
        price=1399, quote="8GB+256GB",
        price_text="发布会口径首发价（8GB+256GB 首发 1399元，定价 1499元；12GB+256GB 首发 1599元、12GB+512GB 首发 1799元），非当前售价；官网参数页不列价格",
        date_display="2025年8月21日发布（媒体口径）", launch_month="2025-08",
        date_reason="小米官网 REDMI Note 15 Pro 参数页不含上市/开售日期字段；该机于 2025年8月21日 REDMI Note 15 系列发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/0/877/104.htm",
                    "https://m.weibo.cn/detail/5202164881821530"],
        price_ev=("IT之家 2025-08-21：REDMI Note 15 Pro 定价 1499 元起、首发 1399 元起（8GB+256GB 起步）——"
                  "8GB+256GB 定价 1499 元/首发 1399 元、12GB+256GB 定价 1699 元/首发 1599 元、"
                  "12GB+512GB 定价 1899 元/首发 1799 元；REDMI 红米手机官方微博（2025-08-21）：Note 15 Pro 首销到手价 1399 元起。"),
        price_src_name="IT之家 / REDMI 官方微博（口径一致：8GB+256GB 首发 1399 元）",
        frags={
            "屏幕": ["尺寸：6.83 英寸", "分辨率：2772*1280", "峰值亮度：3200nits", "显示帧率：最高 120Hz"],
            "处理器": ["天玑 7400-Ultra", "台积电 4nm 工艺制程", "最高主频 2.6GHz", "Mali-G615 MC2"],
            "影像": ["Sony's LYT-600 传感器｜OIS 光学防抖｜1/1.95\" 感光元件", "6P 镜头｜f/1.5 光圈", "800万像素超广角镜头 112° FOV", "2000万像素高清人像前摄"],
            "电池": ["7000mAh（typ）/ 6880mAh(min)"],
            "充电": ["45W 有线快充 22.5W 有线反充"],
            "重量": ["重量：210.6g"],
            "容量组合": ["12GB+512GB 最高可选", "内存：8GB / 12GB 存储：256GB / 512GB"],
        },
    ),
    # ================= 3. 小米 Civi 4 Pro =================
    dict(
        id="xia-civi4p", name="小米 Civi 4 Pro", snap="mi_civi4p",
        spec_url="https://www.mi.com/prod/xiaomi-civi-4-pro/specs",
        spec_name="小米官网 Xiaomi Civi 4 Pro 参数页",
        type="潮流影像轻旗舰", bestFor=["自拍", "拍照视频", "轻薄"],
        selling="小米 Civi 4 Pro（第三代骁龙8s + 徕卡三摄 + 前置仿生双主摄 + 4700mAh）",
        display="6.55 英寸 AMOLED 全等深微曲屏 · 2750×1236 · 最高120Hz · 峰值亮度3000nit",
        chip="第三代骁龙8s（台积电4nm，八核最高3.0GHz）",
        cameraRear="5000 万像素徕卡光学 Summilux 主摄（光影猎人800，ƒ/1.63，OIS）+ 5000 万像素徕卡专业人像镜头（50mm，ƒ/1.98，AF）+ 1200 万像素徕卡超广角（120°，ƒ/2.2）",
        cameraFront="3200 万像素 78° 美人镜主摄（等效 26mm，f/2.0，AF）+ 3200 万像素 100° 超广角主摄（f/2.4）",
        battery="4700mAh（典型值）/ 4600mAh（额定值）",
        charging="67W 疾速秒充",
        weight="179.3g（柔雾粉、微风蓝、星空黑）/ 177.6g（春野绿）/ 180.9g（限量定制色）",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB"],
        os="Xiaomi HyperOS",
        dims="157.2 × 72.77 × 7.45mm（柔雾粉/微风蓝/星空黑）/ 7.75mm（春野绿、限量定制色）",
        price=2999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 2999元；12GB+512GB 3299元、16GB+512GB 3599元），非当前售价；官网参数页不列价格",
        date_display="2024年3月21日发布，3月26日开售（媒体口径）", launch_month="2024-03",
        date_reason="小米官网 Xiaomi Civi 4 Pro 参数页不含上市/开售日期字段；该机于 2024年3月21日发布会发布、3月26日开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://finance.ce.cn/stock/gsgdbd/202403/22/t20240322_38944239.shtml",
                    "https://www.chinaz.com/tags/761596.shtml"],
        price_ev=("中国经济网（经济日报）2024-03-22：Xiaomi Civi 4 Pro 12GB+256GB 售价2999元，12GB+512GB 售价3299元，"
                  "16GB+512GB 售价3599元，3月26日正式开售；站长之家：小米 Civi 4 Pro 提供三种存储组合，12+256GB 2999元、"
                  "12+512GB 3299元、16+512GB 3599元，顶配版另有潮流限定色同价。"),
        price_src_name="中国经济网 / 站长之家（口径一致：12GB+256GB 2999 元）",
        frags={
            "屏幕": ["尺寸：6.55″", "类型：AMOLED全等深微曲屏", "分辨率：2750 x 1236", "显示帧率：最高120Hz", "峰值亮度：3000nit"],
            "处理器": ["第三代骁龙®8s移动平台", "台积电 4nm 工艺制程", "最高主频可达：3.0GHz", "Hexagon Tensor Processor"],
            "影像": ["后置5000万徕卡光学Summilux镜头 光影猎人800传感器｜ƒ/1.63 大光圈", "OIS光学防抖", "50mm人像经典焦段｜ƒ/1.98 大光圈｜AF自动对焦", "后置1200万徕卡超广角镜头 120°超大广角｜ƒ/2.2 大光圈", "前置32MP像素 78°美人镜主摄 等效焦距26mm｜f/2.0超大光圈"],
            "电池": ["4700mAh(typ)/4600mAh(min)"],
            "充电": ["67W 疾速秒充"],
            "重量": ["重量：柔雾粉、微风蓝、星空黑179.3g；春野绿177.6g；限量定制色180.9g"],
            "容量组合": ["12GB+256GB / 12GB+512GB / 16GB+512GB", "运行内存：LPDDR5X 高速内存", "机身存储：256GB / 512GB UFS 4.0高速存储"],
        },
    ),
    # ================= 4. REDMI K70 至尊版 =================
    dict(
        id="xiaomi-z20992098425", name="REDMI K70至尊版", snap="mi_k70u",
        spec_url="https://www.mi.com/prod/redmi-k70-ultra/specs",
        spec_name="小米官网 Redmi K70 至尊版 参数页",
        type="性能旗舰", bestFor=["游戏性能", "续航", "性价比"],
        selling="REDMI K70 至尊版（天玑9300+ + 独显D1 + 5500mAh + 120W + 1.5K 144Hz 直屏）",
        display="6.67 英寸 AMOLED 直屏 · 2712×1220 · 最高144Hz · 峰值亮度4000nit",
        chip="天玑9300+（台积电第三代4nm，八核最高3.4GHz，Immortalis-G720 MC12）+ 狂暴游戏独显 D1",
        cameraRear="5000 万像素索尼 IMX906 主摄（1/1.56\"，ƒ/1.6，OIS，DAG HDR）+ 800 万像素超广角 + 200 万像素微距",
        cameraFront="2000 万像素高清人像相机",
        battery="5500mAh（典型值）/ 5380mAh（额定值）",
        charging="120W 有线快充",
        weight="211g（冠军版 212g）",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB / 24GB+1TB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB", "24GB+1TB"],
        os="Xiaomi HyperOS",
        dims="160.38 × 75.14 × 8.39mm",
        price=2599, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 2599元；12GB+512GB 2899元、16GB+512GB 3199元、16GB+1TB 3599元、冠军版 24GB+1TB 3999元），非当前售价；官网参数页不列价格",
        date_display="2024年7月19日发布（媒体口径）", launch_month="2024-07",
        date_reason="小米官网 Redmi K70 至尊版 参数页不含上市/开售日期字段；该机于 2024年7月19日 Redmi K70 至尊版发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.163.com/dy/article/J7MOTEL40530WJIN.html",
                    "https://wap.zol.com.cn/2082/2081390/index.html"],
        price_ev=("齐鲁壹点（网易号）2024-07-22：Redmi K70 至尊版 12GB+256GB 2599元、12GB+512GB 2899元、"
                  "16GB+512GB 3199元、16GB+1TB 3599元；K70 至尊冠军版 24GB+1TB 3999元；"
                  "中关村在线参数页可选版本同列 2599 / 2899 / 3199 / 3599 / 3999 元。"),
        price_src_name="齐鲁壹点 / 中关村在线（口径一致：12GB+256GB 2599 元）",
        frags={
            "屏幕": ["尺寸：6.67 英寸", "分辨率：2712*1220", "显示帧率：最高 144Hz", "峰值亮度：4000nit"],
            "处理器": ["台积电第三代 4nm 工艺制程", "最高主频 3.4GHz", "Immortalis-G720 MC12", "天玑 9300+ 处理器"],
            "影像": ["索尼主摄：50MP 传感器｜DAG HDR｜OIS 光学防抖｜1/1.56″感光元件", "6P 镜头｜f/1.6 光圈", "800万像素 超广角镜头", "200万像素 微距镜头", "前置 2000万 像素高清人像相机"],
            "电池": ["5500mAh（typ）/ 5380mAh（min）"],
            "充电": ["120W 有线快充*"],
            "重量": ["重量：211g", "重量：212g ( K70 至尊冠军版 ）"],
            "容量组合": ["内存：12GB / 16GB / 24GB 存储：256GB / 512GB / 1TB", "16GB + 1TB 最高可选", "24GB + 1TB 最高可选"],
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
                       "note": "已核（官网原文；快照落盘逐片段校验）"})

        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                   "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                   "evidenceText": "厂商官网规格/参数页不含上市/开售日期字段；日期仅见发布会/首销报道。",
                   "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
        exemptions = [{"field": "正式发布/开售日期", "reason": c["date_reason"],
                       "decidedAt": TODAY, "decidedBy": "审计"}]

        fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                   "valueAtAudit": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                   "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                   "evidenceText": c["price_ev"],
                   "note": "官网参数页不列价格；两家媒体一致报道，界面标注「媒体价」"})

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
            "dataNote": f"{TODAY} 存量未过审转官方终审：硬件 7 项按小米中国官网参数页原文逐条核验（快照落盘），"
                        f"官方参数页不列首发价，价格取发布会/首销媒体一致报道（{'、'.join(c['price_urls'])}），"
                        f"界面按「媒体价」展示；官网参数页不含上市日期，日期按可豁免登记并标注媒体口径。",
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
            f"{TODAY} 存量未过审转官方终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按小米中国官网参数页原文核验（快照落盘逐片段校验）",
            f"{TODAY} 价格取发布会报道两家口径一致：¥{c['price']:,}（{c['quote']}），界面标注「媒体价」；档位 verified_press_price",
            f"{TODAY} 官网参数页不含上市/开售日期，日期按可豁免字段登记，展示标注媒体口径（{c['date_display']}）",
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
