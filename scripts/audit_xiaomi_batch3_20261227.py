#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第四批：小米系 2 台（REDMI Turbo 5 MAX / REDMI Note 17 Pro）官网核验（2026-12-27）。

口径同前：小米中国官网参数页 7 项硬件原文 `verified_official_page_reviewed`
+ 发布会/首销媒体一致价 `cross_checked_press_reports`（priceType=press_reported_launch）
+ 官网参数页不列上市日期 → `fieldExemptions` 仅日期 1 项。
→ auditStatus=verified_press_price（7 项已核 + 1 项豁免 + 媒体价 = 9）。

快照：_huawei_probe/specs/mi2/（dump_many.js 渲染）。
运行：python scripts/audit_xiaomi_batch3_20261227.py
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
    # ================= 1. REDMI Turbo 5 MAX =================
    dict(
        id="xiaomi-turbo-5-max", name="REDMI Turbo 5 MAX", snap="mi_turbo5max",
        spec_url="https://www.mi.com/prod/redmi-turbo-5-max/specs",
        spec_name="小米官网 REDMI Turbo 5 MAX 参数页",
        type="性能续航中端", bestFor=["续航", "游戏性能", "性价比"],
        selling="REDMI Turbo 5 MAX（天玑9500s + 9000mAh + 100W + 6.83″1.5K 直屏）",
        display="6.83 英寸 AMOLED 直屏 · 2772×1280 · 最高120Hz · 多场景峰值亮度3500nits",
        chip="天玑9500s（台积电3nm，八核最高3.73GHz，Immortalis-G925 MC12，MediaTek NPU 890）",
        cameraRear="5000 万像素光影猎人600 高动态主摄（ƒ/1.5，1/1.95\" 大底，OIS）+ 800 万像素超广角（ƒ/2.2，5P）",
        cameraFront="2000 万像素高清相机",
        battery="9000mAh（典型值）/ 8800mAh（额定值）",
        charging="100W 小米澎湃秒充 / 27W 有线反充",
        weight="219g",
        storage="12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS 3",
        dims="162.99 × 77.93 × 8.15mm",
        price=2199, quote="12GB+256GB",
        price_text="发布会口径首销价（12GB+256GB 首销价 2199元；16GB+256GB 与 12GB+512GB 2499元、16GB+512GB 2799元），首销期至 2026-03-03，非当前售价；国补价另算；官网参数页不列价格",
        date_display="2026年1月29日发布（媒体口径）", launch_month="2026-01",
        date_reason="小米官网 REDMI Turbo 5 MAX 参数页不含上市/开售日期字段；该机于 2026年1月29日 REDMI 新品发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://m.cnstock.com/commonDetail/629651",
                    "https://www.toutiao.com/article/7600989349257249290"],
        price_ev=("上海证券报·中国证券网 2026-01-29：REDMI Turbo 5 Max 售价2199元起，12GB+256GB版售价2199元"
                  "（国补后1869.15元），最高配16GB+512GB版售价2799元（国补后2379.15元）；"
                  "今日头条发布会报道：首销期间 12GB+256GB 2199元、16GB+256GB 2499元、12GB+512GB 2499元、"
                  "16GB+512GB 2799元。"),
        price_src_name="上海证券报·中国证券网 / 今日头条发布会报道（口径一致：12GB+256GB 首销价 2199 元）",
        frags={
            "屏幕": ["6.83″超级阳光屏", "类型：AMOLED 直屏", "分辨率：2772 x 1280", "显示帧率：最高 120Hz", "多场景峰值亮度：3500nits"],
            "处理器": ["天玑 9500s 旗舰性能芯", "台积电 3nm 工艺制程", "最高主频 3.73GHz", "Immortalis-G925 MC12", "MediaTek NPU 890"],
            "影像": ["光影猎人™ 600 高动态主摄｜ƒ/1.5 超大光圈｜1/1.95″ 大底", "8MP 超广角镜头 1/4\"｜ƒ/2.2｜5P 镜头", "前置 20MP 高清相机"],
            "电池": ["9000mAh(typ) / 8800mAh(min)"],
            "充电": ["100W 小米澎湃秒充* 27W 有线反充*"],
            "重量": ["重量：219g"],
            "容量组合": ["16GB+1TB 最高可选", "内存：12GB/16GB 存储：256GB/512GB/1TB", "LPDDR5X Ultra 高速内存", "UFS 4.1 高速存储"],
        },
    ),
    # ================= 2. REDMI Note 17 Pro =================
    dict(
        id="xiaomi-note-17-pro", name="REDMI Note 17 Pro", snap="mi_note17p",
        spec_url="https://www.mi.com/prod/redmi-note-17-pro/specs",
        spec_name="小米官网 REDMI Note 17 Pro 参数页",
        type="中端耐用长续航", bestFor=["续航", "耐用防护", "性价比"],
        selling="REDMI Note 17 Pro（9000mAh + 67W + 6.83″1.5K 直屏 + IP66/68/69/69K 防水）",
        display="6.83 英寸 AMOLED 直屏 · 2772×1280 · 最高120Hz · 多场景峰值亮度3500nits",
        chip="第四代骁龙6s（4nm，八核最高2.4GHz，Adreno GPU）",
        cameraRear="5000 万像素高清主摄（1/2.76\" 传感器，ƒ/1.8，5P）+ 200 万像素景深镜头（ƒ/2.4）",
        cameraFront="800 万像素高清相机",
        battery="9000mAh（典型值）",
        charging="67W 有线快充 / 22.5W 有线反充",
        weight="226g",
        storage="8GB+128GB / 8GB+256GB / 12GB+256GB / 8GB+512GB",
        storageOptions=["8GB+128GB", "8GB+256GB", "12GB+256GB", "8GB+512GB"],
        os="Xiaomi HyperOS 3",
        dims="163.45 × 78.27 × 8.46mm",
        price=1599, quote="8GB+128GB",
        price_text="发布会口径定价（8GB+128GB 1599元；8GB+256GB 首发价 1699元、12GB+256GB 首发价 1999元、8GB+512GB 首发价 2099元），非当前售价；官网参数页不列价格",
        date_display="2026年7月14日发布（媒体口径）", launch_month="2026-07",
        date_reason="小米官网 REDMI Note 17 Pro 参数页不含上市/开售日期字段；该机于 2026年7月14日 REDMI Note 17 系列发布会发布并开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://digi.ithome.com/archiver/0/976/707.htm",
                    "https://m.zol.com.cn/article/12158602.html"],
        price_ev=("IT之家 2026-07-14：REDMI Note 17 Pro 定价 1599 元起——8GB+128GB 1599 元、8GB+256GB 1899 元"
                  "（首发价 1699 元）、12GB+256GB 2199 元（首发价 1999 元）、8GB+512GB 2299 元（首发价 2099 元）；"
                  "中关村在线：REDMI Note 17 Pro 8GB+128GB 售价 1599 元、8GB+256GB 首销价 1699 元、"
                  "12GB+256GB 首销价 1999 元、8GB+512GB 首销价 2099 元。"),
        price_src_name="IT之家 / 中关村在线（口径一致：8GB+128GB 1599 元）",
        frags={
            "屏幕": ["尺寸：6.83 英寸", "类型：AMOLED 直屏", "分辨率：2772 x 1280", "显示帧率：最高 120Hz", "多场景峰值亮度：3500nits"],
            "处理器": ["第四代骁龙®6s 移动平台", "工艺制程：4nm 工艺制程", "最高主频 2.4GHz", "Adreno GPU"],
            "影像": ["5000万高清主摄", "50MP 1/2.76\" 传感器｜4in1 1.28μm 融合像素｜5P 镜头｜ƒ/1.8 光圈", "200万景深镜头", "前置 800 万高清相机"],
            "电池": ["9000mAh(typ)"],
            "充电": ["67W 有线快充* 22.5W 有线反充*"],
            "重量": ["重量：226g"],
            "容量组合": ["内存：8GB/12GB 存储：128GB/256GB/512GB", "256GB/512GB 版支持 UFS 3.1"],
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
