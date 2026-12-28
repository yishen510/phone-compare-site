#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第十五批：WIKO Hi畅享 80 Pro / Hi畅享 80S / Hi畅享 70m（2026-12-28）。

来源：WIKO 中国官网（www.wiko.com/phones/<型号>/ 与 /specs，静态 HTML 含完整规格原文）。
- Hi畅享 80 Pro：规格页含「上市价格」三档官方价（8+256 1599 / 12+256 1799 / 12+512 1999），
  处理器型号在商品页（「第二代骁龙 4 领先版芯片」）→ 8 项官网已核 + 日期豁免 = verified 档；
  官方页面未公布摄像头光圈/焦距，影像字段按「官网未公布」显式标注（不补第三方）。
- Hi畅享 80S / 70m：官网仅列规格、不列价格与日期；硬件 7 项官网已核，日期按豁免登记，
  价格取发布报道两家媒体一致口径 → verified_press_price（7 已核 + 1 豁免 + 媒体价）。
  注：WIKO 官方商城商品名为「Hi畅享 70m」，媒体报道多用「Hi 畅享 70（5G）」，同一机身（168.3×77.7×8.98mm / 202g / 天玑700）。

快照：_huawei_probe/specs/as/wiko_*.txt（HTML 去标签文本）
运行：python scripts/audit_wiko_batch_20261228.py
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


def verify_field(case: dict, field: str, frags: list[str], snap_key: str | None = None) -> str:
    t = load(snap_key or case["snap"])
    for f in frags:
        nf = re.sub(r"\s+", " ", f).strip()
        if nf not in t:
            raise SystemExit(f"[中止] {case['id']} {field} 片段未命中：{f!r}")
    return "；".join(frags) + "（WIKO 中国官网原文摘录）"


DATE_REASON = ("WIKO 中国官网规格页（www.wiko.com/phones/*/）与商品页均不含上市/开售日期字段，"
               "页面也未列价格；发布/开售时间仅见发布会与首销报道（多家媒体一致），"
               "按可豁免字段登记并在展示处标注媒体口径。")

CASES = [
    # ================= 1. Hi畅享 80 Pro（官方价档） =================
    dict(
        id="wiko-hichangxiang-80-pro", name="WIKO Hi畅享 80 Pro",
        snap="wiko_hi_changxiang_80_pro_specs",
        spec_url="https://www.wiko.com/phones/hi_changxiang_80_pro_specs",
        spec_name="WIKO 中国官网 Hi畅享 80 Pro 规格参数页",
        prod_url="https://www.wiko.com/phones/hi_changxiang_80_pro",
        price_mode="official",
        type="长续航耐用机", bestFor=["续航", "耐用防护", "日常全能"],
        selling="Hi畅享 80 Pro（6.7 英寸 OLED 昆仑玻璃、6100mAh、40W、第二代骁龙4领先版）",
        display="6.7 英寸 OLED 直屏 · FHD+（2412×1080）· 120Hz · 2160Hz 高频 PWM 调光 · 昆仑玻璃",
        chip="第二代骁龙 4 领先版（4nm 八核）",
        cameraRear="5000 万像素主摄（官方规格页未公布光圈/焦距；支持自动对焦、10 倍数字变焦）",
        cameraFront="800 万像素（官方规格页未公布光圈/焦距）",
        battery="6100mAh（典型值）/ 6000mAh（额定值）",
        charging="40W 有线快充（10V/4A），兼容 9V/2A",
        weight="约 180g（含电池）",
        storage="8GB+256GB / 12GB+256GB / 12GB+512GB",
        storageOptions=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
        os="鸿蒙生态手机（基于开源代码开发，HarmonyOS Connect 认证）",
        dims="161.39 × 74.81 × 7.59mm",
        price=1599, quote="8GB+256GB",
        price_text="官方上市价（规格页「上市价格」：8GB+256GB 1599 元 / 12GB+256GB 1799 元 / 12GB+512GB 1999 元，非当前售价）",
        date_display="2025年7月15日发布，7月18日开售（媒体口径，官网规格页未列）", launch_month="2025-07",
        frags={
            "屏幕": ["屏幕尺寸 6.7英寸", "屏幕类型 OLED", "FHD+ 2412 × 1080像素", "屏幕刷新率 120 Hz",
                     "屏幕调光 2160Hz 高频 PWM 调光", "玻璃材质 昆仑玻璃"],
            "处理器": ["第二代骁龙 4 领先版芯片"],
            "影像": ["后置摄像头像素 5000万像素摄像头", "前置摄像头像素 800万像素摄像头"],
            "电池": ["典型容量：6100mAh", "额定容量：6000mAh"],
            "充电": ["支持最大40W快充（10V/4A），兼容9V/2A快充"],
            "重量": ["重量 约180g（含电池）", "长度 161.39 mm"],
            "容量组合": ["机身内存（ROM） 256GB / 512GB", "运行内存（RAM） 8GB / 12GB",
                        "Hi畅享 80 Pro (8GB+256GB)：1599 元", "Hi畅享 80 Pro (12GB+256GB)：1799 元",
                        "Hi畅享 80 Pro (12GB+512GB)：1999 元"],
        },
        price_frags=["上市价格", "Hi畅享 80 Pro (8GB+256GB)：1599 元", "Hi畅享 80 Pro (12GB+256GB)：1799 元",
                     "Hi畅享 80 Pro (12GB+512GB)：1999 元"],
        price_ev="规格页「上市价格」：Hi畅享 80 Pro (8GB+256GB)：1599 元；Hi畅享 80 Pro (12GB+256GB)：1799 元；Hi畅享 80 Pro (12GB+512GB)：1999 元（WIKO 中国官网原文摘录）",
    ),
    # ================= 2. Hi畅享 80S（媒体价档） =================
    dict(
        id="wiko-hichangxiang-80s", name="WIKO Hi畅享 80S",
        snap="wiko_hi_changxiang_80s_specs",
        spec_url="https://www.wiko.com/phones/hi_changxiang_80s_specs",
        spec_name="WIKO 中国官网 Hi畅享 80S 规格参数页",
        price_mode="press",
        type="入门长续航机", bestFor=["续航", "耐用防护", "日常全能"],
        selling="Hi畅享 80S（天玑 6300、5000mAh、22.5W、5000 万像素主摄）",
        display="6.56 英寸 LCD · HD+（1612×720）· 1670 万色",
        chip="天玑 6300（6nm 八核：2×Cortex-A76@2.4GHz + 6×Cortex-A55@2.0GHz，Mali-G57）",
        cameraRear="800 万像素（f/2.0 光圈），支持自动对焦、4 倍数字变焦",
        cameraFront="500 万像素（f/2.2 光圈）",
        battery="5000mAh（典型值）/ 4900mAh（额定值）",
        charging="22.5W 有线快充（10V/2.25A，需搭配标配 40W 充电套装）",
        weight="约 189.2g（含电池）",
        storage="6GB+128GB / 8GB+128GB / 8GB+256GB",
        storageOptions=["6GB+128GB", "8GB+128GB", "8GB+256GB"],
        os="鸿蒙生态手机（基于开源代码开发，HarmonyOS Connect 认证）",
        dims="163.84 × 75.23 × 8.5mm",
        price=1499, quote="6GB+128GB",
        price_text="发布报道口径首发价（6GB+128GB 1499 元；8GB+128GB 1799 元；8GB+256GB 1999 元），非当前售价；官网规格页不列价格",
        date_display="2025年5月9日发布并开售（媒体口径，官网规格页未列）", launch_month="2025-05",
        price_urls=["https://news.mydrivers.com/1/1046/1046535.htm",
                    "https://m.ithome.com/html/850753.htm"],
        price_ev=("快科技 2025-05-09：WIKO Hi畅享80系列发布，Hi畅享80S 6+128GB 1499 元、8+128GB 1799 元、8+256GB 1999 元；"
                  "IT之家 2025-05-05：型号 JLG-AN00（Hi 畅享 80S）6GB+128GB 1499 元、8GB+128GB 1799 元、8GB+256GB 1999 元。"),
        price_src_name="快科技 / IT之家（口径一致：6GB+128GB 1499 元）",
        frags={
            "屏幕": ["屏幕尺寸 6.56 英寸", "屏幕类型 LCD", "HD+，1612 × 720 像素", "屏幕色彩 1670 万色"],
            "处理器": ["CPU型号 天玑 6300", "2*Cortex-A76@2.4GHz + 6*Cortex-A55@2.0GHz", "Mali-G57", "CPU制程 6nm"],
            "影像": ["800 万像素（f/2.0 光圈）", "500 万像素摄像头（f/2.2 光圈）"],
            "电池": ["5000 mAh（典型值）", "4900 mAh"],
            "充电": ["手机支持最大 22.5 W 快充 （10V/2.25A）", "需搭配标配 40 W 充电套装使用"],
            "重量": ["重量 约 189.2 克（含电池）", "长度 163.84 mm"],
            "容量组合": ["运行内存（RAM） 6GB / 8GB", "机身内存（ROM） 128GB / 256GB"],
        },
    ),
    # ================= 3. Hi畅享 70m（媒体价档） =================
    dict(
        id="wiko-hichangxiang-70m", name="WIKO Hi畅享 70m",
        snap="wiko_hi_changxiang_70m_specs",
        spec_url="https://www.wiko.com/phones/hi_changxiang_70m_specs",
        spec_name="WIKO 中国官网 Hi畅享 70m 规格参数页",
        price_mode="press",
        type="入门长续航机", bestFor=["续航", "日常全能", "便宜"],
        selling="Hi畅享 70m（天玑 700、5000mAh、90Hz 大屏）",
        display="6.75 英寸 LCD · HD+（720×1600）· 90Hz · 1670 万色",
        chip="天玑 700（7nm 八核：2×A76@2.2GHz + 6×A55@2.0GHz，Mali-G57）",
        cameraRear="1300 万像素（f/2.2 光圈），支持自动对焦、10 倍数字变焦",
        cameraFront="500 万像素（f/2.2 光圈）",
        battery="5000mAh（典型值）/ 4900mAh（额定值）",
        charging="10W 充电",
        weight="约 202g（含电池）",
        storage="128GB / 256GB（官网规格页仅列存储，未列运行内存；媒体口径版本为 6GB+128GB / 8GB+128GB / 8GB+256GB）",
        storageOptions=["6GB+128GB", "8GB+128GB", "8GB+256GB"],
        os="鸿蒙生态手机（基于开源代码开发，HarmonyOS Connect 认证）",
        dims="168.3 × 77.7 × 8.98mm",
        price=999, quote="6GB+128GB",
        price_text="发布报道口径首发价（6GB+128GB 999 元；8GB+128GB 1199 元；8GB+256GB 1399 元），非当前售价；官网规格页不列价格",
        date_display="2024年9月1日发布并预售，9月6日开售（媒体口径，官网规格页未列）", launch_month="2024-09",
        price_urls=["https://www.ithome.com/0/792/622.htm",
                    "https://news.mydrivers.com/1/1000/1000705.htm"],
        price_ev=("IT之家 2024-09-01：WIKO Hi 畅享 70 5G 今日发布并开启全款预售，9 月 6 日 10:08 开售，"
                  "6G+128G 999 元、8G+128G 1199 元、8G+256G 1399 元；快科技 2024-09：《Hi畅享70定档9月6日正式开售》"
                  "标价 ¥999 6GB+128GB、¥1199 8GB+128GB、¥1399 8GB+256GB。"),
        price_src_name="IT之家 / 快科技（口径一致：6GB+128GB 999 元）",
        frags={
            "屏幕": ["屏幕尺寸 6.75 英寸", "屏幕类型 LCD", "刷新率 90Hz", "HD+，720 × 1600 像素"],
            "处理器": ["CPU型号 天玑 700", "2*A76*2.2GHz + 6*A55*2.0GHz", "Mali-G57", "CPU制程 7nm"],
            "影像": ["1300 万像素（f/2.2 光圈）", "500 万像素前置摄像头（f/2.2 光圈）"],
            "电池": ["5000mAh（典型值）", "4900mAh"],
            "充电": ["10W 充电"],
            "重量": ["重量 约 202g （含电池）", "长度 168.3 mm"],
            "容量组合": ["机身内存（ROM） 128 GB / 256 GB"],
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
            if fname == "处理器" and c.get("prod_url"):
                ev = verify_field(c, "处理器", c["frags"]["处理器"], snap_key=c["snap"].replace("_specs", "_prod"))
                fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                           "sourceUrl": c["prod_url"], "evidenceText": ev,
                           "note": "已核（WIKO 中国官网商品页原文；规格页不列芯片型号）"})
                continue
            ev = verify_field(c, fname, c["frags"][fname])
            fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                       "sourceUrl": c["spec_url"], "evidenceText": ev,
                       "note": "已核（WIKO 中国官网规格页原文；快照落盘逐片段校验）"})

        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                   "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                   "evidenceText": "WIKO 中国官网规格页与商品页均不含上市/开售日期字段；日期仅见发布会与首销报道。",
                   "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})

        if c["price_mode"] == "official":
            ev_p = verify_field(c, "官方首发起售价", c["price_frags"])
            fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}）",
                       "valueAtAudit": f"¥{c['price']:,}（{c['quote']}）", "status": VERIFIED,
                       "sourceUrl": c["spec_url"], "evidenceText": ev_p,
                       "note": "已核（WIKO 中国官网规格页「上市价格」原文）"})
        else:
            price_val = f"¥{c['price']:,}（{c['quote']}，发布会口径）"
            fa.append({"field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
                       "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                       "evidenceText": c["price_ev"],
                       "note": "官网规格页不列价格；两家媒体一致报道，界面标注「媒体价」"})

        date_short = c["date_display"]
        price_short = (f"¥{c['price']:,}（{c['quote']}）" if c["price_mode"] == "official"
                       else f"¥{c['price']:,}（{c['quote']}，媒体口径）")
        specs = detail_specs(c, price_short, date_short)
        tier = "verified" if c["price_mode"] == "official" else "verified_press_price"
        common = dict({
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
            "auditStatus": tier, "parameterAuditStatus": "verified",
            "specSource": c["spec_url"], "specSourceName": c["spec_name"],
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa,
            "fieldExemptions": [{"field": "正式发布/开售日期", "reason": DATE_REASON,
                                 "decidedAt": TODAY, "decidedBy": "审计"}],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })
        if c["price_mode"] == "official":
            common.update({
                "priceType": "official_launch_msrp", "priceAuditStatus": "verified",
                "announcementSource": c["spec_url"], "priceSource": c["spec_url"],
                "priceSourceName": c["spec_name"],
                "quoteTargetStorage": c["quote"],
                "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
                "dataNote": f"{TODAY} 官网规格页逐片段核验：屏幕/影像/电池/充电/重量/容量组合 6 项 + 商品页处理器 1 项 + 规格页「上市价格」官方价，共 8 项官方已核；"
                            f"官方页面不含日期（按可豁免字段登记，媒体口径标注）；官方未公布摄像头光圈/焦距，影像字段已显式标注「官网未公布」。",
            })
            notes = [
                f"{TODAY} 官网转人工终审：屏幕/影像/电池/充电/重量/容量组合 按 WIKO 中国官网规格页原文核验，处理器按商品页原文核验（快照落盘逐片段校验）",
                f"{TODAY} 官方价格取规格页「上市价格」：8GB+256GB 1599 元 / 12GB+256GB 1799 元 / 12GB+512GB 1999 元（官方已核）；日期官网未列，按可豁免登记（媒体口径）",
                f"{TODAY} 官方规格页未公布摄像头光圈/焦距，影像字段写「官网未公布」，不补第三方数据",
                f"{TODAY} 档位 verified（8 项已核 + 1 项豁免），可参与排名与推荐",
            ]
        else:
            common.update({
                "priceType": "press_reported_launch", "priceAuditStatus": "press_reported",
                "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
                "priceSourceName": c["price_src_name"],
                "quoteTargetStorage": c["quote"],
                "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
                "dataNote": f"{TODAY} 官网规格页逐片段核验：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项官方已核（快照落盘）；"
                            f"官方页不列价格与日期，价格取发布报道两家media一致口径（{'、'.join(c['price_urls'])}），界面按「媒体价」展示；日期按可豁免字段登记（媒体口径）。".replace("两家media", "两家媒体"),
            })
            notes = [
                f"{TODAY} 官网转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按 WIKO 中国官网规格页原文核验（快照落盘逐片段校验）",
                f"{TODAY} 官方规格页不列价格与日期；日期按可豁免字段登记（展示标注媒体口径），价格取发布报道两家一致口径 ¥{c['price']:,}（{c['quote']}），界面标注「媒体价」",
                f"{TODAY} 档位 verified_press_price（7 项已核 + 1 项豁免 + 媒体价），可参与排名与推荐",
            ]
        rec.update(common)
        old = list(rec.get("auditNotes") or [])
        auto_note = next((n for n in old if "自动监测发现" in n), None)
        rec["auditNotes"] = ([auto_note] if auto_note else []) + notes
        (DETAIL / f"{c['id']}.json").write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"[OK] {c['id']} {c['name']}：{tier}，¥{c['price']:,}（{c['quote']}）")

    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
