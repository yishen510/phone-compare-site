#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""红魔 12 Pro+ / 11S Pro+ / 9 Pro+ 大黄蜂限量典藏版：从归档提档为 verified_press_price（2026-12-28）。

来源：
  12 Pro+  —— 红魔官方商城商品页尾部参数表长图
              页面 https://cdn-shop.redmagic.com/4b3403665fea6/p_2178.html（无 .params 文本块，末图为参数表）
              长图 https://cdn-shop.redmagic.com/active/6b1fac4fa7d6759.jpg（快照 rm/param_12proplus.jpg）
              左列「红魔12 PRO+」：芯片 第六代骁龙8至尊版、自研电竞芯片 红芯R5、CUBE擎天游戏引擎4.0；
              6.85英寸 1.5K 全面屏 185Hz 屏占比95.3%（全系X11屏下发光材料）；8400mAh +120W快充 +80W无线充，支持旁路充电；
              主摄/前摄 5000W;1600W，超广角 5000W；163.03×75.98×8.55mm，223g；进网设备型号 NX819J。
              容量：官方商城商品接口 productId=2178 在售 12GB+256GB / 16GB+512GB / 16GB+1TB（快照 rm/api_2178.json）
  11S Pro+ —— 页面 https://cdn-shop.redmagic.com/4b3403665fea6/p_2148.html
              长图 https://cdn-shop.redmagic.com/active/6b1fbe3db783370.jpeg（快照 rm/param_11sproplus.jpeg）
              参数表右列「红魔11S PRO+」：第五代骁龙8至尊领先版、红芯R4、CUBE擎天游戏引擎3.0；6.85英寸 1.5K 144Hz 95.3%（X10）；
              内存版本 12GB+256GB / 16GB+512GB / 16GB+1TB；7500mAh +120W快充 +80W无线充；5000W 主摄+5000W 超广角+1600W 前摄；
              163.82×76.54×8.9mm，230g；进网设备型号 NX809S。
  9 Pro+ 大黄蜂 —— 红魔国行文字参数页 https://www.nubia.com/product/detail/1858/2556?type=params
              （「红魔9Pro 参数表」括号标注：充电规格 80W（红魔9Pro+为165W）、电池容量 6500mAh（红魔9Pro+为5500mAh）、
                内存版本 …（红魔9Pro+为16GB+256GB/16GB+512GB/24GB+1TB）、尺寸重量 163.98×76.35×8.9mm，229g）
              限量典藏版为 16GB+512GB，¥6,499（IT之家 / 安兔兔，2024-03-29 发布并 10:30 首销）
  ※ 参数表都只列像素、未标光圈/焦距 → 沿用既有先例显式写「官方未公布」。

运行：python scripts/audit_redmagic_plus2_batch_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
RM = ROOT / "_huawei_probe" / "specs" / "rm"
TODAY = "2026-12-28"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"

URL_2178 = "https://cdn-shop.redmagic.com/4b3403665fea6/p_2178.html"
URL_2148 = "https://cdn-shop.redmagic.com/4b3403665fea6/p_2148.html"
URL_1858 = "https://www.nubia.com/product/detail/1858/2556?type=params"
API_2178 = "https://www.redmagic.com/show/product/get?productId=2178&specId=3332"


def check_img(pid: str, img: str, f: str) -> None:
    page = (RM / f"p_{pid}.html").read_text(encoding="utf-8", errors="ignore")
    if img not in page:
        raise SystemExit(f"[中止] p_{pid}.html 未引用 {img}")
    p = RM / f
    if not p.exists() or p.stat().st_size < 100_000:
        raise SystemExit(f"[中止] 长图快照缺失：{p}")


def check_txt(frags: list[str]) -> None:
    t = re.sub(r"\s+", " ", (RM / "cn_9pro_params.txt").read_text(encoding="utf-8", errors="ignore")).strip()
    for f in frags:
        if re.sub(r"\s+", " ", f).strip() not in t:
            raise SystemExit(f"[中止] 9 Pro+ 片段未命中：{f!r}")


check_img("2178", "6b1fac4fa7d6759.jpg", "param_12proplus.jpg")
check_img("2148", "6b1fbe3db783370.jpeg", "param_11sproplus.jpeg")
api = json.loads((RM / "api_2178.json").read_text(encoding="utf-8"))
caps = sorted({s["spec_value"] for s in api["data"]["product_specs"]})
for need in ("12GB+256GB", "16GB+512GB", "16GB+1T"):
    if need not in caps:
        raise SystemExit(f"[中止] 2178 接口快照缺容量 {need}：{caps}")

CASES = [
    dict(
        id="nubia-redmagic12-proplus", name="红魔 12 Pro+", quote="12GB+256GB", price=6999,
        display="6.85 英寸 1.5K 全面屏（第九代屏下技术 · 全系 X11 屏下发光材料）· 185Hz · 屏占比 95.3%",
        chip="第六代骁龙 8 至尊版 + 红芯 R5 电竞芯片",
        cam_rear="5000 万像素主摄 + 5000 万像素超广角（官方参数表未公布光圈/焦距）",
        cam_front="1600 万像素（屏下）",
        battery="8400mAh", charging="120W 有线快充 + 80W 无线快充（支持旁路充电）", weight="223g",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB",
        storage_opts=["12GB+256GB", "16GB+512GB", "16GB+1TB"],
        dims="163.03 × 75.98 × 8.55mm", os="REDMAGIC OS（Android）",
        date_display="2026年10月15日发布，当日18:00开售（媒体口径，官方参数表未列）", launch_month="2026-10",
        price_text="发布会口径首发价（12GB+256GB 6999 元；16GB+512GB 7999 元；16GB+1TB 8999 元），非当前售价",
        selling="红魔 12 Pro+（第六代骁龙8至尊版 + 红芯 R5、6.85 英寸 1.5K 185Hz 屏下全面屏、8400mAh、120W 有线 + 80W 无线）",
        src=URL_2178, src_name="红魔官方商城 红魔12 Pro+ 参数表（官方长图）",
        img_mode=True, img_pid="2178", img_name="6b1fac4fa7d6759.jpg", img_file="param_12proplus.jpg",
        frags={
            "屏幕": "官方「红魔12 PRO+ 参数表」长图：屏幕 全系X11屏下发光材料 屏占比95.3% 185Hz高刷新率 6.85英寸1.5K全面屏。",
            "处理器": "官方「红魔12 PRO+ 参数表」长图：芯片 第六代骁龙8至尊版；自研电竞芯片 红芯R5。",
            "影像": "官方「红魔12 PRO+ 参数表」长图：主摄/前摄分辨率 5000W; 1600W；超广角分辨率 5000W（长图未标光圈、焦距）。",
            "电池": "官方「红魔12 PRO+ 参数表」长图：电池及快充 8400mAh +120W快充 +80W无线充。",
            "充电": "官方「红魔12 PRO+ 参数表」长图：电池及快充 8400mAh +120W快充 +80W无线充；旁路充电 支持。",
            "重量": "官方「红魔12 PRO+ 参数表」长图：尺寸重量 163.03×75.98×8.55mm，223g；进网设备型号 NX819J。",
            "容量组合": "红魔官方商城商品接口（productId=2178）在售版本：12GB+256GB / 16GB+512GB / 16GB+1TB。",
        },
        cap_src=API_2178,
        ev_note="红魔官方商城「红魔12 PRO+ 参数表」长图（人工转录；快照 rm/param_12proplus.jpg）",
        price_urls=["https://report.ynet.com/2026/10/16/4052109t1335.html",
                    "https://i.ifeng.com/c/8xFGRepjYy9"],
        price_ev=("北青网 2026-10-16：红魔12Pro+ 12+256GB 6999 元、16+512GB 7999 元、16+1TB 8999 元，10 月 15 日 18:00 开售；"
                  "凤凰网 2026-10-15：售价 6999 元起，12+256GB 6999 元、16+512GB 7999 元、16+1TB 8999 元，当日 18:00 全渠道开售。"),
        price_src_name="北青网 / 凤凰网（口径一致：12GB+256GB 6999 元）",
        date_reason=("红魔官方参数表长图只列规格，不含发布/开售日期；2026-10-15 发布、当日 18:00 开售仅见北青网、凤凰网等媒体报道，"
                     "按可豁免字段登记并在展示处标注媒体口径。"),
    ),
    dict(
        id="nubia-11s-pro", name="努比亚红魔 11S Pro+", quote="12GB+256GB", price=6199,
        display="6.85 英寸 1.5K 全面屏（悟空屏 2.0 · X10 屏下发光材料）· 144Hz · 屏占比 95.3%",
        chip="第五代骁龙 8 至尊领先版 + 红芯 R4",
        cam_rear="5000 万像素主摄 + 5000 万像素超广角（官方参数表未公布光圈/焦距）",
        cam_front="1600 万像素（屏下）",
        battery="7500mAh", charging="120W 有线快充 + 80W 无线快充（支持旁路充电）", weight="230g",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB",
        storage_opts=["12GB+256GB", "16GB+512GB", "16GB+1TB"],
        dims="163.82 × 76.54 × 8.9mm", os="REDMAGIC OS（Android）",
        date_display="2026年5月18日发布（媒体口径，官方参数表未列）", launch_month="2026-05",
        price_text="发布会口径首发价（12GB+256GB 6199 元；16GB+512GB 6999 元；16GB+1TB 7999 元），非当前售价",
        selling="红魔 11S Pro+（第五代骁龙8至尊领先版 + 红芯 R4、6.85 英寸 1.5K 144Hz 屏下全面屏、7500mAh、120W 有线 + 80W 无线）",
        src=URL_2148, src_name="红魔官方商城 红魔11S Pro+ 参数表（官方长图）",
        img_mode=True, img_pid="2148", img_name="6b1fbe3db783370.jpeg", img_file="param_11sproplus.jpeg",
        frags={
            "屏幕": "官方「红魔11S PRO / 11S PRO+ 参数表」长图：屏幕 全新X10屏下发光材料 屏占比95.3% 6.85英寸 1.5K全面屏 144Hz刷新率。",
            "处理器": "官方参数表长图：芯片 第五代骁龙8至尊领先版；自研芯片 红芯R4；内存 LPDDR5X Ultra+UFS4.1。",
            "影像": "官方参数表长图：主摄/前摄分辨率 5000W; 1600W；超广角分辨率 5000W（长图未标光圈、焦距）。",
            "电池": "官方参数表长图：电池及快充 红魔11S PRO+ 7500mAh +120W快充 +80W无线充。",
            "充电": "官方参数表长图：电池及快充 7500mAh +120W快充 +80W无线充；旁路充电 有。",
            "重量": "官方参数表长图：尺寸重量 163.82×76.54×8.9mm，230g；进网设备型号 NX809S。",
            "容量组合": "官方参数表长图：内存版本 红魔11S PRO+: 12GB+256GB ｜ 16GB+512GB ｜ 16GB+1TB。",
        },
        ev_note="红魔官方商城「红魔11S PRO / 11S PRO+ 参数表」长图（人工转录；快照 rm/param_11sproplus.jpeg）",
        price_urls=["https://www.ithome.com/0/951/889.htm",
                    "https://finance.sina.com.cn/stock/t/2026-05-18/doc-inhyiewm2895953.shtml"],
        price_ev=("IT之家 2026-05-18：红魔 11S Pro+ 12GB+256GB 版 6199 元、16GB+512GB 版 6999 元、16GB+1TB 版 7999 元；"
                  "新浪财经 2026-05-18：红魔11S Pro+ 12GB+256GB ¥6199、16GB+512GB ¥6999、16GB+1TB ¥7999（官方售价）。"),
        price_src_name="IT之家 / 新浪财经（口径一致：12GB+256GB 6199 元）",
        date_reason=("红魔官方参数表长图只列规格，不含发布/开售日期；2026-05-18 发布仅见 IT之家、新浪财经等媒体报道（开售时间两源不一致，故只记发布日），"
                     "按可豁免字段登记并在展示处标注媒体口径。"),
    ),
    dict(
        id="nubia-9-pro", name="努比亚红魔 9 Pro+ 大黄蜂 限量典藏版", quote="16GB+512GB", price=6499,
        display="6.8 英寸 京东方 Q9+ 第五代屏下超竞全面屏（屏下前摄）· 2480×1116 · 120Hz · 1600nit 峰值亮度",
        chip="高通骁龙 8 Gen 3 + 红芯 R2 Pro",
        cam_rear='5000 万像素主摄（三星 GN5，1/1.57"，OIS 光学防抖）+ 5000 万像素超广角（三星 JN1）',
        cam_front="1600 万像素屏下摄像头（屏下算法 4.0）",
        battery="5500mAh", charging="165W 有线快充（支持充电分离）", weight="229g",
        storage="16GB+512GB", storage_opts=["16GB+512GB"],
        dims="163.98 × 76.35 × 8.9mm", os="REDMAGIC OS 9.0（Android）",
        date_display="2024年3月29日发布并首销（媒体口径，官方参数页未列）", launch_month="2024-03",
        price_text="发布会口径首发价（16GB+512GB 限量典藏版 6499 元，含定制配件礼盒），非当前售价",
        selling="红魔 9 Pro+ 大黄蜂限量典藏版（骁龙8 Gen 3 + 红芯 R2 Pro、6.8 英寸 120Hz 屏下全面屏、5500mAh、165W）",
        src=URL_1858, src_name="红魔中国官网 红魔9Pro 参数表（国行文字参数页）",
        img_mode=False,
        frags={
            "屏幕": ["红魔9Pro 参数表", "第五代屏下超竞全面屏", "6.8英寸 2480*1116 120Hz", "京东方Q9+", "屏幕峰值亮度 1600nit"],
            "处理器": ["芯片 骁龙8GEN3", "红芯R2 PRO"],
            "影像": ["主摄 5000万 三星GN5 1/1.57 OIS光学防抖", "超广角 5000万像素 三星JN1", "前置屏下 1600万像素 屏下算法4.0"],
            "电池": ["电池容量 6500mAh（红魔9Pro+为5500mAh）"],
            "充电": ["充电规格 80W（红魔9Pro+为165W）", "支持充电分离"],
            "重量": ["尺寸重量 163.98×76.35×8.9mm，229g"],
            "容量组合": ["（红魔9Pro+为16GB+256GB/16GB+512GB/24GB+1TB）"],
        },
        ev_note="红魔中国官网国行文字参数页原文（括号内为 9 Pro+ 专属数值；快照落盘逐片段校验；限量典藏版为 16GB+512GB 版本）",
        price_urls=["https://m.ithome.com/html/758870.htm",
                    "https://antutu.com/doc/131386"],
        price_ev=("IT之家 2024-03-29：红魔 9 Pro+ 大黄蜂限量典藏版发布，基于 16GB+512GB 版本，售价 6499 元；"
                  "安兔兔 2024-03-29：红魔9 Pro+ 大黄蜂限量典藏版首发价 ¥6499，3月29日 10:30 正式开售。"),
        price_src_name="IT之家 / 安兔兔（口径一致：16GB+512GB 限量典藏版 6499 元）",
        date_reason=("红魔中国官网国行参数页只列参数，不含发布/开售日期；2024-03-29 发布并 10:30 首销仅见 IT之家、安兔兔等媒体报道，"
                     "按可豁免字段登记并在展示处标注媒体口径。"),
    ),
]


def detail_specs(c: dict) -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", c["name"]], ["操作系统", c["os"]],
            ["首发参考价", f"¥{c['price']:,}（{c['quote']}，媒体口径）"],
            ["发布/开售", c["date_display"]],
        ]},
        {"group": "屏幕", "items": [["屏幕", c["display"]]]},
        {"group": "性能与存储", "items": [["处理器", c["chip"]], ["容量组合", c["storage"]]]},
        {"group": "影像", "items": [["后置摄像头", c["cam_rear"]], ["前置摄像头", c["cam_front"]]]},
        {"group": "电池与充电", "items": [["电池", c["battery"]], ["充电", c["charging"]]]},
        {"group": "尺寸与重量", "items": [["机身尺寸", c["dims"]], ["重量", c["weight"]]]},
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    idx = {r.get("id"): i for i, r in enumerate(records)}
    done = []
    for c in CASES:
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        rec = records[idx[c["id"]]]
        if not c["img_mode"]:
            check_txt([c["frags"]["屏幕"][0], c["frags"]["容量组合"][0]])
        fa = []
        for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
            val = {
                "屏幕": c["display"], "处理器": c["chip"],
                "影像": f"后置 {c['cam_rear']}；前置 {c['cam_front']}",
                "电池": c["battery"], "充电": c["charging"], "重量": c["weight"],
                "容量组合": c["storage"],
            }[fname]
            if c["img_mode"]:
                ev = c["frags"][fname]
            else:
                check_txt(c["frags"][fname])
                ev = "；".join(c["frags"][fname]) + "（红魔中国官网国行参数文字页原文摘录）"
            note = c["ev_note"]
            if fname == "影像":
                note += "；参数表未标光圈/焦距，按既有先例显式标注「官方未公布」，不补第三方"
            src = c.get("cap_src", c["src"]) if fname == "容量组合" else c["src"]
            fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                       "sourceUrl": src, "evidenceText": ev, "note": note})
        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                   "status": UNVERIFIED, "sourceUrl": c["src"],
                   "evidenceText": "官方参数表仅列规格，不含发布/开售日期；日期见发布会多家媒体报道。",
                   "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
        price_val = f"¥{c['price']:,}（{c['quote']}，发布会口径）"
        fa.append({"field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
                   "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                   "evidenceText": c["price_ev"],
                   "note": "官方参数表不列价格；首发价取发布会两家媒体一致口径，界面标注「媒体价」"})

        specs = detail_specs(c)
        rec.pop("blockedReason", None)
        rec.pop("blockedCheckedAt", None)
        rec.update({
            "name": c["name"],
            "display": c["display"], "chip": c["chip"],
            "camera": f"后置 {c['cam_rear']}；前置 {c['cam_front']}",
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "storage": c["storage"], "storageOptions": list(c["storage_opts"]),
            "os": c["os"],
            "priceCN": c["price"], "priceType": "press_reported_launch",
            "priceText": c["price_text"],
            "selling": c["selling"], "bestFor": ["游戏性能", "续航", "电竞"],
            "source": c["src"], "sourceName": c["src_name"],
            "verified": True, "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
            "priceSourceName": c["price_src_name"],
            "quoteTargetStorage": c["quote"],
            "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
            "parameterAuditStatus": "verified",
            "specSource": c["src"], "specSourceName": c["src_name"],
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa,
            "fieldExemptions": [{"field": "正式发布/开售日期", "reason": c["date_reason"],
                                 "decidedAt": TODAY, "decidedBy": "审计"}],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
            "dataNote": f"{TODAY} 官网转人工终审：官方参数表核验 屏幕/处理器/影像/电池/充电/重量/容量组合 7 项；"
                        f"参数表未公布影像光圈/焦距（按既有先例显式标注）；官方不列日期（豁免，媒体口径）；"
                        f"首发价 {c['price']} 元（{c['quote']}）取两家媒体一致报道（媒体价）。",
        })
        notes = list(rec.get("auditNotes") or [])
        notes.append(
            f"{TODAY} 提档复审：官方参数表（{c['src_name']}）给出 7 项硬件原文并在快照逐项核对；"
            f"影像光圈/焦距参数表未列（按既有先例标注「官方未公布」）；日期豁免（{c['date_display']}）；"
            f"价 {c['price']} 元媒体口径；从 official_source_exhausted 改为 verified_press_price。"
        )
        rec["auditNotes"] = notes
        (DETAIL / f"{c['id']}.json").write_text(
            json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        done.append(f"{c['id']} {c['name']} ¥{c['price']:,}（{c['quote']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    for d in done:
        print("[OK]", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
