#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第三批：小米系 3 台（MIX Flip 2 / 小米 17 Max / 小米 17T Pro）官网核验（2026-12-27）。

口径同第一批：小米中国官网参数页 7 项硬件原文 `verified_official_page_reviewed`
+ 发布会/首销媒体一致价 `cross_checked_press_reports`（priceType=press_reported_launch）
+ 官网参数页不列上市日期，日期登记 `fieldExemptions`（仅 1 项，展示标注媒体口径）。
→ auditStatus=verified_press_price（7 项已核 + 1 项豁免 + 媒体价 = 9）。

快照落盘：_huawei_probe/specs/mi2/（dump_many.js 渲染）。
运行：python scripts/audit_xiaomi_batch2_20261227.py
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
    # ================= 1. 小米 MIX Flip 2 =================
    dict(
        id="xia-mixflip2", name="小米 MIX Flip 2", snap="mi_mixflip2",
        spec_url="https://www.mi.com/prod/xiaomi-mix-flip2/specs",
        spec_name="小米官网 Xiaomi MIX Flip 2 参数页",
        type="小折叠旗舰", bestFor=["小折叠", "拍照视频", "日常全能"],
        selling="小米 MIX Flip 2（4.01″大外屏 + 骁龙8至尊版 + 5165mAh + 67W/50W无线）",
        display="内屏 6.86 英寸（2912×1224，最高120Hz，3200nits）+ 外屏 4.01 英寸（1392×1208，最高120Hz，3200nits）· AMOLED",
        chip="骁龙8至尊版（台积电第二代3nm，八核最高4.32GHz）",
        cameraRear="5000 万像素徕卡高动态主摄（光影猎人800，ƒ/1.7，23mm，OIS）+ 5000 万像素徕卡超广角（ƒ/2.2，14mm，115°）",
        cameraFront="3200 万像素高清相机",
        battery="5165mAh（典型值）/ 5050mAh（额定值）",
        charging="67W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充",
        weight="199g",
        storage="12GB+256GB / 12GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS 2",
        dims="展开 166.89 × 73.8 × 7.57mm / 折叠 86.13 × 73.8 × 15.87mm",
        price=5999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 建议零售价；12GB+512GB 6499元、16GB+1TB 7299元），非当前售价；官网参数页不列价格",
        date_display="2025年6月26日发布（媒体口径）", launch_month="2025-06",
        date_reason="小米官网 Xiaomi MIX Flip 2 参数页不含上市/开售日期字段；该机于 2025年6月26日小米人车家全生态发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://tech.cnr.cn/techxp/20250627/t20250627_527231531.shtml",
                    "https://tech.cnr.cn/techxp/20250627/t20250627_527231870.shtml",
                    "https://www.mi.com/global/discover/article?id=5172"],
        price_ev=("央广网 2025-06-26 发布会报道：小米MIX Flip 2共三个配置版本，12GB+256GB售价5999元、"
                  "12GB+512GB售价6499元、16GB+1TB售价7299元；央广网另一篇 6月27日 报道：12G+256G定价5999元、"
                  "12G+512G定价6499元、16G+1TB定价7299元；小米官网全球新闻稿（2025-06-26）：三档存储 12GB+256GB / "
                  "12GB+512GB / 16GB+1TB，起售 5,999 元。"),
        price_src_name="央广网 / 小米全球官网新闻稿（口径一致：12GB+256GB 5999 元）",
        frags={
            "屏幕": ["内屏 6.86 英寸 1.5K 低功耗超级阳光屏", "分辨率： 2912*1224", "外屏 4.01 英寸 1.5K 低功耗超级阳光屏", "分辨率： 1392*1208", "显示帧率：最高 120Hz", "多场景峰值亮度：3200nits"],
            "处理器": ["骁龙8至尊版移动平台", "台积电第二代 3nm 工艺制程", "最高主频可达：4.32GHz"],
            "影像": ["徕卡高动态主摄：50MP｜光影猎人800影像传感器｜ƒ/1.7 大光圈｜等效 23mm 焦距", "徕卡超广角：50MP｜ƒ/2.2 光圈｜等效 14mm 焦距｜115° 超广视角", "前置 3200 万高清相机"],
            "电池": ["5165mAh(typ) / 5050mAh(min)"],
            "充电": ["67W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充"],
            "重量": ["重量：199g"],
            "容量组合": ["16GB+1TB 最高可选", "运行内存：12GB / 16GB LPDDR5X 高速内存（8533Mbps）", "机身存储：256GB / 512GB / 1TB UFS 4.1 高速存储"],
        },
    ),
    # ================= 2. 小米 17 Max =================
    dict(
        id="xia-17max", name="小米 17 Max", snap="mi_17max",
        spec_url="https://www.mi.com/prod/xiaomi-17-max/specs",
        spec_name="小米官网 Xiaomi 17 Max 参数页",
        type="大屏旗舰", bestFor=["大屏", "续航", "拍照视频"],
        selling="小米 17 Max（6.9″大直屏 + 第五代骁龙8至尊版 + 8000mAh + 2亿像素主摄）",
        display="6.9 英寸 AMOLED 直屏 · 2608×1200 超级像素 · 最高120Hz · 多场景峰值亮度3500nits",
        chip="第五代骁龙8至尊版（台积电第三代3nm，最高主频4.6GHz）",
        cameraRear="2 亿像素徕卡主摄（HP9，ƒ/1.65，23mm，OIS）+ 5000 万像素徕卡潜望长焦（1/2\" 大底，ƒ/2.4，3 倍光学变焦）+ 5000 万像素徕卡超广角（ƒ/2.4，17mm，102°）",
        cameraFront="3200 万像素相机（ƒ/2.2，90° 广视角）",
        battery="8000mAh（典型值）/ 7830mAh（额定值）",
        charging="100W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充 / 22.5W 有线反充",
        weight="225g（玻璃版，白色、晴空蓝）/ 219g（玻纤版，像素黑）",
        storage="12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB"],
        os="Xiaomi HyperOS 3",
        dims="162.9 × 77.6 × 8.20mm（玻璃版）/ 8.15mm（玻纤版）",
        price=4799, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 建议零售价；16GB+256GB 5099元、12GB+512GB 5399元、16GB+512GB 5799元），非当前售价；国补到手价另算；官网参数页不列价格",
        date_display="2026年5月21日发布，5月25日10:00开售（媒体口径）", launch_month="2026-05",
        date_reason="小米官网 Xiaomi 17 Max 参数页不含上市/开售日期字段；该机于 2026年5月21日小米人车家全生态发布会发布、5月25日开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/0/953/645.htm",
                    "https://3g.china.com/act/news/10000169/20260521/49507373.html"],
        price_ev=("IT之家 2026-05-21 发布会汇总：小米 17 Max 12GB+256GB 售价 4799 元、16GB+256GB 售价 5099 元、"
                  "12GB+512GB 售价 5399 元、16GB+512GB 售价 5799 元；中华网 2026-05-21 发布会报道：12GB+256GB 售价 4799 元、"
                  "16GB+256GB 售价 5099 元、12GB+512GB 售价 5399 元、16GB+512GB 售价 5799 元。"),
        price_src_name="IT之家 / 中华网（口径一致：12GB+256GB 4799 元）",
        frags={
            "屏幕": ["6.9英寸 低功耗超级阳光屏", "分辨率：2608 × 1200 超级像素", "显示帧率：最高 120Hz", "多场景峰值亮度：3500nits"],
            "处理器": ["第五代骁龙®8至尊版移动平台", "台积电第三代 3nm 工艺制程", "最高主频4.6GHz"],
            "影像": ["徕卡主摄 200MP HP9｜ƒ/1.65大光圈｜等效23mm焦距", "徕卡潜望长焦：50MP｜1/2\"超大底传感器｜ƒ/2.4大光圈｜3倍光学变焦", "徕卡超广角：50MP｜ƒ/2.4光圈｜等效17mm焦距｜102°超广视角", "前置3200万相机：32MP｜ƒ/2.2大光圈｜90°广视角"],
            "电池": ["8000mAh（typ）/7830mAh（min）"],
            "充电": ["100W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充"],
            "重量": ["重量：玻璃版225g（白色、晴空蓝），玻纤版219g（像素黑）"],
            "容量组合": ["16GB+512GB 最高可选", "运行内存：12GB / 16GB LPDDR5X 高速内存", "机身存储：256GB /512GB UFS 4.1 高速存储"],
        },
    ),
    # ================= 3. 小米 17T Pro =================
    dict(
        id="xia-17tp", name="小米 17T Pro", snap="mi_17tp",
        spec_url="https://www.mi.com/prod/xiaomi-17t-pro/specs",
        spec_name="小米官网 Xiaomi 17T Pro 参数页",
        type="影像旗舰", bestFor=["拍照视频", "游戏性能", "日常全能"],
        selling="小米 17T Pro（天玑9500 + 6.83″144Hz 屏 + 徕卡 5X 潜望 + 7000mAh + 100W/50W）",
        display="6.83 英寸 OLED 柔性直屏 · 2772×1280 · 最高144Hz · 多场景峰值亮度3500nits",
        chip="天玑9500（台积电第三代3nm，八核最高4.21GHz，G1-Ultra GPU）",
        cameraRear="5000 万像素光影猎人950 高动态主摄（ƒ/1.67，23mm，OIS）+ 5000 万像素徕卡 5X 潜望长焦（ƒ/3.0，115mm，OIS）+ 1200 万像素徕卡超广角（ƒ/2.2，120°）",
        cameraFront="3200 万像素超清前置",
        battery="7000mAh 小米金沙江电池",
        charging="100W 小米澎湃有线秒充（PPS 100W）/ 50W 小米澎湃无线秒充 / 22.5W 有线反向快充",
        weight="219g",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB"],
        os="Xiaomi HyperOS 3",
        dims="162.28 × 77.51 × 8.25mm",
        price=4299, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 官方定价；12GB+512GB 4799元、16GB+512GB 5099元），非当前售价；暑期特惠/国补价另算；官网参数页不列价格",
        date_display="2026年6月8日发布并开售（媒体口径）", launch_month="2026-06",
        date_reason="小米官网 Xiaomi 17T Pro 参数页不含上市/开售日期字段；该机于 2026年6月8日小米17T系列国行发布会发布并开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://m.zol.com.cn/article/11960174.html",
                    "https://www.cnstock.com/commonDetail/726460",
                    "https://m.zol.com.cn/article/11956411.html"],
        price_ev=("中关村在线 2026-06-08：小米17T Pro 12GB+256GB 官方定价 4299 元、12GB+512GB 4799 元、16GB+512GB 5099 元"
                  "（暑期特惠价 3999 / 4499 / 4799 元，国补后 3499 / 3999 / 4299 元）；上海证券报·中国证券网：小米17T Pro 原价 4299 元起；"
                  "中关村在线发布会汇总同列三档官方定价 4299 / 4799 / 5099 元。"),
        price_src_name="中关村在线 / 上海证券报（口径一致：12GB+256GB 4299 元）",
        frags={
            "屏幕": ["6.83 英寸 1.5K 超级阳光屏", "类型：OLED柔性直屏", "分辨率：2772 x 1280", "显示帧率：最高 144Hz", "多场景峰值亮度：3500nits"],
            "处理器": ["天玑 9500 旗舰移动平台", "台积电第三代 3nm 工艺制程", "最高主频可达：4.21GHz", "G1-Ultra 图形处理器"],
            "影像": ["5000万 光影猎人 950 高动态主摄：光影猎人 950 定制影像传感器｜超大感光元件｜ƒ/1.67 大光圈", "5000万 徕卡 5X 潜望长焦：ƒ/3.0 光圈｜等效 115mm 焦距", "1200万 徕卡超广角：ƒ/2.2 光圈｜120° 超广视角", "3200 万超清前置"],
            "电池": ["7000mAh 小米金沙江电池"],
            "充电": ["有线充电：100W 小米澎湃有线秒充 / PPS协议100W快充 / 22.5W 有线反向快充", "无线充电：50W 小米澎湃无线秒充"],
            "重量": ["重量：219 g"],
            "容量组合": ["16GB+512GB 最高可选", "运行内存：12GB / 16GB LPDDR5X 高速内存", "机身存储：256GB / 512GB UFS 4.1 高速存储"],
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
