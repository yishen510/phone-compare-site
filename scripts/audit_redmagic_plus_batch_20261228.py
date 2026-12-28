#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""红魔 9S Pro+ / 10S Pro+ / 11 Pro+：从 official_source_exhausted 提档为 verified_press_price（2026-12-28）。

来源：
  9S Pro+  —— 红魔国行文字参数页 https://www.nubia.com/product/detail/1896/2646?type=params
              （「红魔9SPro 参数表」原文括号标注：充电规格 80W（红魔9SPro+为165W）、电池容量 6500mAh（红魔9SPro+为5500mAh）、
                内存版本 …（红魔9SPro+为16GB+512GB/24GB+1TB）、尺寸重量 163.98×76.35×8.9mm，229g）
              CDN 镜像页 https://cdn-shop.redmagic.com/4b3403665fea6/p_1898.html 快照 rm/p_1898.html
  10S Pro+ —— 官方商城「红魔10SPro 参数表」长图 https://cdn-shop.redmagic.com/4b3403665fea6/p_2009.html
              长图 https://cdn-shop.redmagic.com/active/6b1fac4fdf8ef71.jpg（快照 rm/param_10sproplus.jpg，人工转录）
              左列 10S PRO / 10S PRO+：骁龙8至尊领先版、LPDDR5T+UFS4.1 Pro、红芯R3 Pro；6.85英寸 1.5K 144Hz 95.3% 2000nit；
              10S Pro+ 7500mAh+120W快充（10S Pro 为 7050mAh+80W）；主摄/前摄 5000W;1600W，超广角 5000W；
              163.42×76.14×8.9mm，229g；进网型号 NX789J。
  11 Pro+  —— 官方商城「红魔11Pro 参数表」长图 https://cdn-shop.redmagic.com/4b3403665fea6/p_2049.html
              长图 https://cdn-shop.redmagic.com/active/6b1fac4f859ec5.jpg（快照 rm/param_11proplus.jpg，人工转录）
              左列 11PRO / 11PRO+：第五代骁龙8至尊版、LPDDR5T+UFS4.1 Pro、红芯R4；6.85英寸 1.5K 144Hz 95.3%；
              11Pro+ 7500mAh + 120W快充 + 80W无线快充；主摄/前摄 5000W;1600W，超广角 5000W；
              163.82×76.54×8.9mm，230g；进网型号 NX809J。
  ※ 三份官方参数表都只列像素、未标光圈/焦距 → 沿用既有先例显式写「官方未公布」。
  ※ 日期与价格均按可豁免 + 媒体价处理：
      9S Pro+ 2024-07-03 发布 / 07-09 开售，16+512 ¥5799（腾讯新闻 + 安兔兔）
      10S Pro+ 2025-05-26 发布并首发，16+512 ¥5999（新华网 + 新浪财经）
      11 Pro+ 2025-10-17 发布，12+256 ¥5699（腾讯新闻/ZOL + IT之家）

运行：python scripts/audit_redmagic_plus_batch_20261228.py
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

NUBIA_URL = "https://www.nubia.com/product/detail/1896/2646?type=params"
CDN_1898 = "https://cdn-shop.redmagic.com/4b3403665fea6/p_1898.html"
CDN_2009 = "https://cdn-shop.redmagic.com/4b3403665fea6/p_2009.html"
CDN_2049 = "https://cdn-shop.redmagic.com/4b3403665fea6/p_2049.html"


def _check_text(frags: list[str]) -> None:
    t = re.sub(r"\s+", " ", (RM / "cn_9spro_params.txt").read_text(encoding="utf-8", errors="ignore")).strip()
    for f in frags:
        if re.sub(r"\s+", " ", f).strip() not in t:
            raise SystemExit(f"[中止] 9S Pro+ 片段未命中：{f!r}")


def _check_img(pid: str, img_name: str, img_file: str) -> None:
    page = (RM / f"p_{pid}.html").read_text(encoding="utf-8", errors="ignore")
    if img_name not in page or "参数表" not in page:
        raise SystemExit(f"[中止] p_{pid}.html 未引用参数表长图 {img_name}")
    p = RM / img_file
    if not p.exists() or p.stat().st_size < 100_000:
        raise SystemExit(f"[中止] 参数长图快照缺失或过小：{p}")


CASES = [
    dict(
        id="nubia-9s-pro", name="努比亚红魔 9S Pro+", quote="16GB+512GB", price=5799,
        display="6.8 英寸 京东方 Q9+ 第六代 UDC 全面超竞屏（屏下前摄）· 2480×1116 · 120Hz · 1600nit 峰值亮度",
        chip="高通骁龙 8 Gen 3 领先版 + 红芯 R2 Pro",
        cam_rear='5000 万像素主摄（三星 GN5，1/1.57"，OIS 光学防抖）+ 5000 万像素超广角（三星 JN1）',
        cam_front="1600 万像素屏下摄像头（屏下算法 4.0）",
        battery="5500mAh", charging="165W（支持充电分离）", weight="229g",
        storage="16GB+512GB / 24GB+1TB", storage_opts=["16GB+512GB", "24GB+1TB"],
        dims="163.98 × 76.35 × 8.9mm", os="REDMAGIC OS 9.5（Android）",
        date_display="2024年7月3日发布，7月9日10:00开售（媒体口径，官网参数页未列）", launch_month="2024-07",
        price_text="发布会口径首发价（16GB+512GB 5799 元；氘锋透明版 5999 元；24GB+1TB 6999 元），非当前售价",
        selling="红魔 9S Pro+（骁龙8 Gen 3 领先版 + 红芯 R2 Pro、6.8 英寸 120Hz 屏下全面屏、5500mAh、165W）",
        src=NUBIA_URL, src_name="红魔中国官网 红魔9SPro 参数表（国行文字参数页）",
        verified=True, img_mode=False,
        frags={
            "屏幕": ["红魔9SPro 参数表", "第六代UDC全面超竞屏", "6.8英寸 2480*1116 120Hz", "屏幕峰值亮度 1600nit"],
            "处理器": ["芯片 骁龙8GEN3 领先版", "红芯R2 PRO"],
            "影像": ["主摄 5000万 三星GN5 1/1.57 OIS光学防抖", "超广角 5000万像素 三星JN1", "前置屏下 1600万像素 屏下算法4.0"],
            "电池": ["电池容量 6500mAh（红魔9SPro+为5500mAh）"],
            "充电": ["充电规格 80W（红魔9SPro+为165W）", "支持充电分离"],
            "重量": ["尺寸重量 163.98×76.35×8.9mm，229g"],
            "容量组合": ["（红魔9SPro+为16GB+512GB/24GB+1TB）"],
        },
        ev_note="红魔中国官网国行文字参数页原文（括号内为 9S Pro+ 专属数值；快照落盘逐片段校验）",
        price_urls=["https://news.qq.com/rain/a/20240703A0A12T00",
                    "https://www.antutu.com/doc/132228"],
        price_ev=("腾讯新闻 2024-07-03：红魔 9S Pro+ 白昼武士/暗夜骑士 16GB+512GB 售价 5799 元，氘锋透明银翼/暗夜 16GB+512GB 售价 5999 元，"
                  "暗夜骑士 24GB+1TB 售价 6999 元；安兔兔 2024-07-03 同口径报道。"),
        price_src_name="腾讯新闻 / 安兔兔（口径一致：16GB+512GB 5799 元）",
        date_reason=("红魔中国官网国行参数页只列参数，不含上市/开售日期；2024-07-03 发布、7-9 10:00 开售仅见腾讯新闻、安兔兔等媒体报道，"
                     "按可豁免字段登记并在展示处标注媒体口径。"),
    ),
    dict(
        id="nubia-10s-pro", name="努比亚红魔 10S Pro+", quote="16GB+512GB", price=5999,
        display="6.85 英寸 1.5K 全面屏（第七代屏下技术）· 144Hz · 屏占比 95.3% · 2000nit 峰值亮度",
        chip="高通骁龙 8 至尊领先版 + 红芯 R3 Pro",
        cam_rear="5000 万像素主摄 + 5000 万像素超广角（官方参数表未公布光圈/焦距）",
        cam_front="1600 万像素（屏下）",
        battery="7500mAh", charging="120W 有线快充（支持旁路充电）", weight="229g",
        storage="16GB+512GB / 24GB+1TB", storage_opts=["16GB+512GB", "24GB+1TB"],
        dims="163.42 × 76.14 × 8.9mm", os="REDMAGIC OS 10.5（Android）",
        date_display="2025年5月26日发布并首发（媒体口径，官方参数表未列）", launch_month="2025-05",
        price_text="发布会口径首发价（16GB+512GB 5999 元，氘锋透明版原价 6299 元 / 首发价 5999 元；24GB+1TB 7499 元），非当前售价",
        selling="红魔 10S Pro+（骁龙8至尊领先版 + 红芯 R3 Pro、6.85 英寸 1.5K 144Hz 屏下全面屏、7500mAh、120W）",
        src=CDN_2009, src_name="红魔官方商城 红魔10SPro 参数表（官方长图）",
        verified=True, img_mode=True, img_pid="2009", img_name="6b1fac4fdf8ef71.jpg", img_file="param_10sproplus.jpg",
        frags={
            "屏幕": "官方「红魔10SPro 参数表」长图（左列 红魔10S PRO / 10S PRO+）：屏幕 第七代屏下技术 屏占比95.3% 6.85英寸 1.5K全面屏 144Hz刷新率 2000nit峰值亮度。",
            "处理器": "官方「红魔10SPro 参数表」长图：芯片 骁龙8至尊领先版；内存 LPDDR5T+UFS4.1 Pro；自研芯片 红芯R3 Pro。",
            "影像": "官方「红魔10SPro 参数表」长图：主摄/前摄分辨率 5000W; 1600W；超广角分辨率 5000W（长图未标光圈、焦距）。",
            "电池": "官方「红魔10SPro 参数表」长图：电池及快充 红魔10S PRO+ 7500mAh+120W快充（10S PRO 为 7050mAh+80W快充）。",
            "充电": "官方「红魔10SPro 参数表」长图：电池及快充 红魔10S PRO+ 7500mAh+120W快充；旁路充电 有。",
            "重量": "官方「红魔10SPro 参数表」长图：尺寸重量 163.42×76.14×8.9mm，229g；进网设备型号 NX789J。",
            "容量组合": "官方「红魔10SPro 参数表」长图：内存版本 红魔10S PRO+: 16GB+512GB ｜ 24GB+1TB。",
        },
        ev_note="红魔官方商城「红魔10SPro 参数表」长图（人工转录；快照 rm/param_10sproplus.jpg）",
        price_urls=["https://news.cn/tech/20250526/d382fdfd1a8542deafece2664007b587/c.html",
                    "https://finance.sina.com.cn/tech/roll/2025-05-26/doc-inexwtce9851181.shtml"],
        price_ev=("新华网 2025-05-26：红魔10S Pro+ 黑暗量子 16GB+512GB 售价 5999 元，氘锋透明银翼/暗夜 16GB+512GB 6299 元（首发价 5999 元），"
                  "24GB+1TB 售价 7499 元；新浪财经 2025-05-26 同口径报道。"),
        price_src_name="新华网 / 新浪财经（口径一致：16GB+512GB 5999 元）",
        date_reason=("红魔官方参数表长图只列规格，不含发布/开售日期；2025-05-26 发布并首发仅见新华网、新浪财经等媒体报道，"
                     "按可豁免字段登记并在展示处标注媒体口径。"),
    ),
    dict(
        id="nubia-11pro", name="努比亚红魔 11Pro+", quote="12GB+256GB", price=5699,
        display="6.85 英寸 1.5K 全面屏（悟空屏 2.0 · 京东方 X10 发光材料）· 144Hz · 屏占比 95.3%",
        chip="第五代骁龙 8 至尊版 + 红芯 R4",
        cam_rear="5000 万像素主摄 + 5000 万像素超广角（官方参数表未公布光圈/焦距）",
        cam_front="1600 万像素（屏下）",
        battery="7500mAh", charging="120W 有线快充 + 80W 无线快充（支持旁路充电）", weight="230g",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB / 24GB+1TB",
        storage_opts=["12GB+256GB", "16GB+512GB", "16GB+1TB", "24GB+1TB"],
        dims="163.82 × 76.54 × 8.9mm", os="REDMAGIC OS 11（Android）",
        date_display="2025年10月17日发布（媒体口径，官方参数表未列）", launch_month="2025-10",
        price_text="发布会口径首发价（12GB+256GB 5699 元；16GB+512GB 6499 元；16GB+1TB 6999 元；24GB+1TB 7699 元），非当前售价",
        selling="红魔 11 Pro+（第五代骁龙8至尊版 + 红芯 R4、6.85 英寸 1.5K 144Hz 屏下全面屏、7500mAh、120W 有线 + 80W 无线）",
        src=CDN_2049, src_name="红魔官方商城 红魔11Pro 参数表（官方长图）",
        verified=True, img_mode=True, img_pid="2049", img_name="6b1fac4f859ec5.jpg", img_file="param_11proplus.jpg",
        frags={
            "屏幕": "官方「红魔11Pro 参数表」长图（左列 红魔11 PRO / 11 PRO+）：屏幕 全新X10屏下发光材料 屏占比95.3% 6.85英寸 1.5K全面屏 144Hz刷新率。",
            "处理器": "官方「红魔11Pro 参数表」长图：芯片 第五代骁龙8至尊版；内存 LPDDR5T+UFS4.1 Pro；自研芯片 红芯R4。",
            "影像": "官方「红魔11Pro 参数表」长图：主摄/前摄分辨率 5000W; 1600W；超广角分辨率 5000W（长图未标光圈、焦距）。",
            "电池": "官方「红魔11Pro 参数表」长图：电池及快充 红魔11 PRO+ 7500mAh +120W快充 +80W无线快充。",
            "充电": "官方「红魔11Pro 参数表」长图：电池及快充 7500mAh +120W快充 +80W无线快充；旁路充电 有。",
            "重量": "官方「红魔11Pro 参数表」长图：尺寸重量 163.82×76.54×8.9mm，230g；进网设备型号 NX809J。",
            "容量组合": "官方「红魔11Pro 参数表」长图：内存版本 红魔11 PRO+: 12GB+256GB ｜ 16GB+512GB ｜ 24GB+1TB。",
        },
        ev_note="红魔官方商城「红魔11Pro 参数表」长图（人工转录；快照 rm/param_11proplus.jpg）",
        price_urls=["https://news.qq.com/rain/a/20251017A0918H00",
                    "https://www.ithome.com/0/890/526.htm"],
        price_ev=("腾讯新闻（中关村在线）2025-10-17：红魔 11 Pro+ 12+256GB 5699 元、16+512GB 6499 元、16+1TB 6999 元、24+1TB 7699 元；"
                  "IT之家 2025-10-18：红魔 11 Pro+ 12+256GB 5699 元、16+512GB 6499 元、16+1TB 6999 元、24+1TB 7699 元。"),
        price_src_name="腾讯新闻（中关村在线）/ IT之家（口径一致：12GB+256GB 5699 元）",
        date_reason=("红魔官方参数表长图只列规格，不含发布/开售日期；2025-10-17 发布仅见腾讯新闻（中关村在线）、IT之家等媒体报道，"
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
        if c["img_mode"]:
            _check_img(c["img_pid"], c["img_name"], c["img_file"])
        else:
            _check_text(c["frags"].values().__iter__().__next__())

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
                frags = c["frags"][fname]
                for f in frags:
                    if re.sub(r"\s+", " ", f).strip() not in re.sub(
                            r"\s+", " ", (RM / "cn_9spro_params.txt").read_text(encoding="utf-8", errors="ignore")).strip():
                        raise SystemExit(f"[中止] {c['id']} {fname} 片段未命中：{f!r}")
                ev = "；".join(frags) + "（红魔中国官网国行参数文字页原文摘录）"
            note = c["ev_note"]
            if fname == "影像":
                note += "；参数表未标光圈/焦距，按既有先例显式标注「官方未公布」，不补第三方"
            fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                       "sourceUrl": c["src"], "evidenceText": ev, "note": note})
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
            f"影像光圈/焦距参数表未列（按 WIKO 80 Pro、一加 Ace 2 Pro、红魔 10 Pro/11 Air 先例标注「官方未公布」）；"
            f"日期豁免（{c['date_display']}）；价 {c['price']} 元媒体口径；从 official_source_exhausted 改为 verified_press_price。"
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
