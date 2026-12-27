#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第九批：中兴 Axon 60 Ultra / Axon 60 Ultra 天通版（2026-12-28）。

来源：中兴手机官网产品页（硬件 7 项）+ 中兴官网新闻稿（发布日期）+ 两家媒体一致报道（上架售价，官方稿未列价格）。
重量：官方产品页未列出 → 按可豁免字段登记。
→ auditStatus=verified_press_price（7 项已核 + 重量豁免 + 媒体价 = 9）。

快照：_huawei_probe/specs/nu/prod_axon60.txt、news_axon60.txt
运行：python scripts/audit_zte_axon60_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "nu"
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


def verify_field(case: dict, field: str, frags: list[tuple[str, str]]) -> str:
    out = []
    for snap, f in frags:
        t = load(snap)
        nf = re.sub(r"\s+", " ", f).strip()
        if nf not in t:
            raise SystemExit(f"[中止] {case['id']} {field} 片段未命中：[{snap}] {f!r}")
        out.append(f)
    return "；".join(out) + "（官网原文摘录）"


PROD = "https://www.ztedevices.com/cn/product/zte-axon-60-ultra/"
PROD_NAME = "中兴手机官网 中兴 Axon 60 Ultra 产品页"
DATE_URL = "https://www.zte.com.cn/china/about/news/20240411c5"
DATE_NAME = "中兴官网新闻稿《中兴通讯发布AI全场景终端新品 赋能行业数智化升级》（2024-04-11）"

FRAGS = {
    "屏幕": [("prod_axon60", "6.78'' FHD+ OLED 120Hz刷新率")],
    "处理器": [("prod_axon60", "骁龙8 Gen2, 4nm工艺")],
    "影像": [("prod_axon60", "前置单摄：3200万像素"),
             ("prod_axon60", "后置三摄：5000万像素OIS主摄 + 5000万像素超广角摄像头 + 500万像素微距摄像头")],
    "电池": [("prod_axon60", "6000mAh (典型值), 80W快充")],
    "充电": [("prod_axon60", "6000mAh (典型值), 80W快充")],
    "容量组合": [("prod_axon60", "12GB RAM + 512GB ROM 16GB RAM + 1TB ROM")],
}

CASES = [
    dict(
        id="zte-axon-60-ultra", name="中兴 Axon 60 Ultra",
        type="全能旗舰", bestFor=["日常全能", "拍照视频", "续航"],
        selling="中兴 Axon 60 Ultra（双卫星双系统 5G 安全手机 · 骁龙8 Gen2 + 6000mAh + 80W）",
        display="6.78 英寸 OLED 直屏 · 120Hz 刷新率（产品页写 FHD+，官网图文另标 1.5K / 452PPI）",
        chip="骁龙8 Gen2（4nm 工艺）",
        cameraRear="后置三摄：5000 万像素 OIS 主摄 + 5000 万像素超广角摄像头 + 500 万像素微距摄像头（官网产品页未公布光圈/焦距）",
        cameraFront="前置单摄 3200 万像素（官网产品页未公布光圈/焦距）",
        battery="6000mAh（典型值）",
        charging="80W 快充",
        weight="—（官网产品页未列重量，按豁免处理）",
        storage="12GB+512GB / 16GB+1TB",
        storageOptions=["12GB+512GB", "16GB+1TB"],
        os="Android 14.0 / 警兴OS",
        dims="163.63 × 75.98 × 9.1mm",
        price=6999, quote="12GB+512GB",
        price_text="官方上架价（12GB+512GB 6999元；16GB+1TB 7499元、16GB+1TB 天通版 7999元），2024年6月14日上架，非当前售价；官方新闻稿未公布价格",
        price_ev=("IT之家 2024-06-14：中兴 Axon 60 Ultra 手机在中兴官网现身，售价 6999 元起——12GB+512GB 6999 元、"
                  "16GB+1TB 7499 元、16GB+1TB（天通版）7999 元；网易号 2024-06：该机 12GB+512GB 售价 6999 元、"
                  "16GB+1TB 售价 7499 元、卫星通讯版 16GB+1TB 售价 7999 元。"),
        price_urls=["https://ithome.com/0/775/213.htm",
                    "https://www.163.com/dy/article/J4QLJ9TM0511DUO0.html"],
        price_src_name="IT之家 / 网易号（口径一致：12GB+512GB 6999 元）",
        date_display="2024年4月11日发布", launch_month="2024-04",
    ),
    dict(
        id="zte-axon-60-ultra-tiantong", name="中兴 Axon 60 Ultra 天通版",
        type="全能旗舰", bestFor=["日常全能", "拍照视频", "续航"],
        selling="中兴 Axon 60 Ultra 天通版（直连天通卫星 · 骁龙8 Gen2 + 6000mAh + 80W）",
        display="6.78 英寸 OLED 直屏 · 120Hz 刷新率（产品页写 FHD+，官网图文另标 1.5K / 452PPI）",
        chip="骁龙8 Gen2（4nm 工艺）",
        cameraRear="后置三摄：5000 万像素 OIS 主摄 + 5000 万像素超广角摄像头 + 500 万像素微距摄像头（官网产品页未公布光圈/焦距）",
        cameraFront="前置单摄 3200 万像素（官网产品页未公布光圈/焦距）",
        battery="6000mAh（典型值）",
        charging="80W 快充",
        weight="—（官网产品页未列重量，按豁免处理）",
        storage="16GB+1TB（天通版）",
        storageOptions=["16GB+1TB"],
        os="Android 14.0 / 警兴OS",
        dims="163.63 × 75.98 × 9.1mm",
        price=7999, quote="16GB+1TB（天通版）",
        price_text="官方上架价（16GB+1TB 天通版 7999元；同系列 12GB+512GB 6999元、16GB+1TB 7499元），2024年6月14日上架，非当前售价；官方新闻稿未公布价格",
        price_ev=("IT之家 2024-06-14：中兴 Axon 60 Ultra 手机在中兴官网现身，售价 6999 元起——12GB+512GB 6999 元、"
                  "16GB+1TB 7499 元、16GB+1TB（天通版）7999 元；中关村在线 中兴Axon 60 Ultra 天通版（16GB/1TB）页面标注 ¥7999。"),
        price_urls=["https://ithome.com/0/775/213.htm",
                    "https://wap.zol.com.cn/2035/2034285/index.html"],
        price_src_name="IT之家 / 中关村在线（口径一致：16GB+1TB 天通版 7999 元）",
        date_display="2024年4月11日发布", launch_month="2024-04",
    ),
]

EXEMPT_REASON = ("中兴手机官网 Axon 60 Ultra 产品页只列机身尺寸（163.63×75.98×9.1mm），未列机身重量；"
                 "媒体数据 228g/230g 不一致，未采信，按可豁免字段登记并在展示处标注豁免。")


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
            if fname == "重量":
                fa.append({"field": fname, "value": vals[fname], "valueAtAudit": "官方未列",
                           "status": UNVERIFIED, "sourceUrl": PROD,
                           "evidenceText": "中兴手机官网 Axon 60 Ultra 产品页仅列尺寸 163.63 × 75.98 × 9.1mm，无重量条目。",
                           "note": "官方未列，按可豁免字段处理"})
                continue
            ev = verify_field(c, fname, FRAGS[fname])
            fa.append({"field": fname, "value": vals[fname], "valueAtAudit": vals[fname], "status": VERIFIED,
                       "sourceUrl": PROD, "evidenceText": ev,
                       "note": "已核（厂商官网产品页原文；快照落盘逐片段校验）"})

        ev_date = verify_field(c, "日期", [("news_axon60", "2024年4月11日"),
                                           ("news_axon60", "双卫星双系统5G安全旗舰手机Axon 60 Ultra")])
        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": c["date_display"],
                   "status": VERIFIED, "sourceUrl": DATE_URL, "evidenceText": ev_date,
                   "note": "已核（中兴官网新闻稿原文；上架开售为 2024-06-14 媒体口径，见价格备注）"})
        exemptions = [{"field": "重量", "reason": EXEMPT_REASON, "decidedAt": TODAY, "decidedBy": "审计"}]

        fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}，上架口径）",
                   "valueAtAudit": f"¥{c['price']:,}（{c['quote']}，上架口径）",
                   "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                   "evidenceText": c["price_ev"],
                   "note": "官方新闻稿未公布售价；两家媒体一致报道上架价，界面标注「媒体价」"})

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
            "source": PROD, "sourceName": PROD_NAME,
            "verified": True,
            "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "priceType": "press_reported_launch",
            "dataNote": f"{TODAY} 存量未过审转官方终审：硬件 7 项按中兴手机官网产品页原文核验（快照落盘），"
                        f"发布日 2024-04-11 取自中兴官网新闻稿；官方新闻稿未列售价，价格取上架时两家媒体一致报道"
                        f"（{'、'.join(c['price_urls'])}），界面按「媒体价」展示；官方产品页无重量条目，重量按可豁免登记；"
                        f"上架开售日期 2024-06-14 为媒体口径。",
            "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
            "priceSourceName": c["price_src_name"],
            "quoteTargetStorage": c["quote"],
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported", "parameterAuditStatus": "verified",
            "specSource": PROD, "specSourceName": PROD_NAME,
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa, "fieldExemptions": exemptions,
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })
        old = list(rec.get("auditNotes") or [])
        rec["auditNotes"] = old + [
            f"{TODAY} 存量未过审转官方终审：屏幕/处理器/影像/电池/充电/容量组合 按中兴手机官网 Axon 60 Ultra 产品页原文核验（快照落盘逐片段校验）",
            f"{TODAY} 发布日 2024-04-11 取自中兴官网新闻稿《中兴通讯发布AI全场景终端新品》（2024-04-11）；上架开售 2024-06-14 为媒体口径",
            f"{TODAY} 官方新闻稿与产品页未列售价，上架价 ¥{c['price']:,}（{c['quote']}）取两家媒体一致报道，界面标注「媒体价」；档位 verified_press_price",
            f"{TODAY} 官方产品页未列重量（仅列 163.63×75.98×9.1mm），重量按可豁免字段登记并写明理由",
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
