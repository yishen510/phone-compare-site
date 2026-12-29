#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""vivo Y36c / Y36t：从 official_source_exhausted 提档为 verified_press_price。

依据：
  A. vivo 官方商城机型对比页（渲染后快照 _huawei_probe/specs/vv/compare_y36c_y36t.txt）：
     https://shop.vivo.com.cn/wap/compare?spuId=10010162&skuId=133926&rightSpuId=10009726&rightSkuId=132262
     同页左右两栏分别给出 Y36c 与 Y36t 的处理器/电池/充电/屏幕/前后摄/机身尺寸重量/上市时间/版本与价格。
     光学参数官方未列 → 按 2026-12-29 固化口径如实标注「官方未公布光圈/焦距」，仍计入已核。
  B. 媒体首发价两源一致（IT之家 + 百度百科/中关村在线），零豁免。
档位：8 项官网已核 + 1 项媒体价 = 9 → verified_press_price。
运行：python scripts/audit_vivo_y36_batch_20261229.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "vv" / "compare_y36c_y36t.txt"
TODAY = "2026-12-29"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"
SPEC_URL = "https://shop.vivo.com.cn/wap/compare?spuId=10010162&skuId=133926&rightSpuId=10009726&rightSkuId=132262"

CASES = [
    {
        "id": "vivo-y36c",
        "name": "vivo Y36c",
        "frag": [
            "vivo Y36c", "天玑 6300", "5000mAh",
            "15W充电（最大支持输入充电规格5V/3A，兼容9V/1.67A，5V/2A）",
            "6.56英寸", "500万像素",
            "5000万像素+8万像素（注：8万像素摄像头不参与实际成像，仅具备光感辅助检测功能）",
            "163.63mm×75.58mm×8.53mm(菱光紫、远山青)；163.63mm×75.58mm×8.39mm(月影黑)",
            "约185g", "2024年8月", "6GB+128GB", "8GB+256GB",
        ],
        "val": {
            "屏幕": "6.56 英寸 LCD（官方商城对比页：屏幕尺寸 6.56英寸、屏幕材质 LCD）",
            "处理器": "联发科天玑 6300（八核）",
            "影像": "后置 5000 万像素主摄 + 8 万像素光感辅助镜头（不参与实际成像）；前置 500 万像素（官方商城对比页未公布光圈/焦距）",
            "电池": "5000mAh（典型值）；4880mAh（额定值）",
            "充电": "15W 有线充电（最大支持输入 5V/3A，兼容 9V/1.67A、5V/2A）",
            "重量": "约 185g（163.63×75.58×8.53mm 菱光紫/远山青；8.39mm 月影黑）",
            "容量组合": "6GB+128GB / 8GB+128GB / 8GB+256GB / 12GB+256GB",
            "正式发布/开售日期": "2024年8月上市（官方商城对比页仅核实到月份）",
        },
        "ev": {
            "屏幕": "vivo 官方商城机型对比页「vivo Y36c」栏：屏幕尺寸 6.56英寸；屏幕材质 LCD。",
            "处理器": "vivo 官方商城机型对比页「vivo Y36c」栏：处理器 / CPU型号 天玑 6300；CPU核心数 八核处理器。",
            "影像": "vivo 官方商城机型对比页「vivo Y36c」栏：后置摄像头 5000万像素+8万像素（注：8万像素摄像头不参与实际成像，仅具备光感辅助检测功能）；前置摄像头 500万像素。页面未公布光圈/焦距。",
            "电池": "vivo 官方商城机型对比页「vivo Y36c」栏：电池容量（典型值）5000mAh；电池容量（额定值）4880mAh。",
            "充电": "vivo 官方商城机型对比页「vivo Y36c」栏：充电规格 15W充电（最大支持输入充电规格5V/3A，兼容9V/1.67A，5V/2A）。",
            "重量": "vivo 官方商城机型对比页「vivo Y36c」栏：机身重量 约185g；机身尺寸 163.63mm×75.58mm×8.53mm(菱光紫、远山青)；163.63mm×75.58mm×8.39mm(月影黑)。",
            "容量组合": "vivo 官方商城机型对比页「vivo Y36c」栏列出 6GB+128GB、8GB+128GB、8GB+256GB、12GB+256GB 四档版本。",
            "正式发布/开售日期": "vivo 官方商城机型对比页「vivo Y36c」栏：上市时间 2024年8月（官方仅核实到月份）。",
        },
        "priceCN": 899,
        "quoteTargetStorage": "6GB+128GB",
        "priceText": "媒体口径首发价 ¥899（6GB+128GB；8GB+128GB 首发 949 元、8GB+256GB 首发 1049 元、12GB+256GB 首发 1199 元），非当前售价",
        "priceUrls": [
            "https://ithome.com/0/792/21.htm",
            "https://baike.baidu.com/item/vivo%20Y36c/65609085",
        ],
        "priceEv": "IT之家《vivo Y36c 手机发布：天玑 6300、6.56 英寸 90Hz 高刷 LCD 屏，899 元起》（2024-08-29）列「6GB+128GB：售价 899 元；首发价 899 元」；百度百科同记「上市起售价为899元（6GB+128GB版本）」，两源口径一致。",
        "launchMonth": "2024-08",
        "launchDateDisplay": "2024年8月上市（官方仅核实到月份）",
        "os": "OriginOS 4",
        "storageOptions": ["6GB+128GB", "8GB+128GB", "8GB+256GB", "12GB+256GB"],
        "selling": "vivo Y36c（天玑 6300、6.56 英寸 90Hz LCD、5000mAh + 15W、约 185g）",
        "bestFor": ["长续航", "日常通话", "入门 5G"],
        "specs": [
            {"group": "基本参数", "items": [
                ["产品名称", "vivo Y36c"], ["上市时间", "2024年8月"], ["操作系统", "OriginOS 4"],
                ["机身颜色", "月影黑 / 远山青 / 菱光紫"],
            ]},
            {"group": "尺寸与重量", "items": [
                ["机身尺寸", "163.63×75.58×8.53mm（菱光紫、远山青）；163.63×75.58×8.39mm（月影黑）"],
                ["机身重量", "约185g"],
            ]},
            {"group": "屏幕", "items": [["屏幕尺寸", "6.56英寸"], ["屏幕材质", "LCD"]]},
            {"group": "处理器", "items": [["CPU 型号", "天玑 6300"], ["CPU 核心数", "八核处理器"]]},
            {"group": "存储", "items": [["容量组合", "6GB+128GB / 8GB+128GB / 8GB+256GB / 12GB+256GB"]]},
            {"group": "摄像头", "items": [
                ["后置摄像头", "5000万像素+8万像素（8万像素摄像头不参与实际成像，仅具备光感辅助检测功能）"],
                ["前置摄像头", "500万像素"], ["光圈/焦距", "官方商城对比页未公布"],
            ]},
            {"group": "电池与充电", "items": [
                ["电池容量（典型值）", "5000mAh（3.91V，19.55Wh）"],
                ["电池容量（额定值）", "4880mAh（3.91V，19.09Wh）"],
                ["充电规格", "15W充电（最大 5V/3A，兼容 9V/1.67A、5V/2A）"],
            ]},
            {"group": "其他", "items": [["解锁方式", "侧边指纹、面部识别"]]},
        ],
    },
    {
        "id": "vivo-y36t",
        "name": "vivo Y36t",
        "frag": [
            "vivo Y36t", "曦力 G85", "5000mAh",
            "15W充电（最大支持输入充电规格5V/3A，兼容9V/1.67A，5V/2A）",
            "6.56英寸", "500万像素",
            "1300万像素+8万像素（注：8万像素摄像头不参与实际成像，仅具备光感辅助检测功能）",
            "163.63mm×75.58mm×8.39mm", "约185g", "2024年5月", "6GB+128GB",
        ],
        "val": {
            "屏幕": "6.56 英寸 LCD（官方商城对比页：屏幕尺寸 6.56英寸、屏幕材质 LCD）",
            "处理器": "联发科曦力 Helio G85（八核）",
            "影像": "后置 1300 万像素主摄 + 8 万像素光感辅助镜头（不参与实际成像）；前置 500 万像素（官方商城对比页未公布光圈/焦距）",
            "电池": "5000mAh（典型值）；4880mAh（额定值）",
            "充电": "15W 有线充电（最大支持输入 5V/3A，兼容 9V/1.67A、5V/2A）",
            "重量": "约 185g（163.63×75.58×8.39mm）",
            "容量组合": "6GB+128GB",
            "正式发布/开售日期": "2024年5月上市（官方商城对比页仅核实到月份）",
        },
        "ev": {
            "屏幕": "vivo 官方商城机型对比页「vivo Y36t」栏：屏幕尺寸 6.56英寸；屏幕材质 LCD。",
            "处理器": "vivo 官方商城机型对比页「vivo Y36t」栏：处理器 / CPU型号 曦力 G85；CPU核心数 八核处理器。",
            "影像": "vivo 官方商城机型对比页「vivo Y36t」栏：后置摄像头 1300万像素+8万像素（注：8万像素摄像头不参与实际成像，仅具备光感辅助检测功能）；前置摄像头 500万像素。页面未公布光圈/焦距。",
            "电池": "vivo 官方商城机型对比页「vivo Y36t」栏：电池容量（典型值）5000mAh；电池容量（额定值）4880mAh。",
            "充电": "vivo 官方商城机型对比页「vivo Y36t」栏：充电规格 15W充电（最大支持输入充电规格5V/3A，兼容9V/1.67A，5V/2A）。",
            "重量": "vivo 官方商城机型对比页「vivo Y36t」栏：机身重量 约185g；机身尺寸 163.63mm×75.58mm×8.39mm。",
            "容量组合": "vivo 官方商城机型对比页「vivo Y36t」栏：版本 6GB+128GB。",
            "正式发布/开售日期": "vivo 官方商城机型对比页「vivo Y36t」栏：上市时间 2024年5月（官方仅核实到月份）。",
        },
        "priceCN": 799,
        "quoteTargetStorage": "6GB+128GB",
        "priceText": "媒体口径官方标价 ¥799（6GB+128GB；上市新品特惠 50 元、到手 749 元为促销价，不采信），非当前售价",
        "priceUrls": [
            "https://www.163.com/dy/article/J2SMJUEU0511B8LM.html",
            "https://baike.baidu.com/item/vivo%20Y36t/64458925",
        ],
        "priceEv": "IT之家经网易号转载《vivo Y36t 手机上市：联发科 Helio G85 + 水滴屏，首发价 749 元》（2024-05-23）写「官方售价 799 元，新品特惠 50 元，到手价 749 元」；百度百科同记「2024年5月23日上架电商平台，官方售价799元」，两源口径一致。",
        "launchMonth": "2024-05",
        "launchDateDisplay": "2024年5月上市（官方仅核实到月份）",
        "os": "OriginOS 4",
        "storageOptions": ["6GB+128GB"],
        "selling": "vivo Y36t（曦力 Helio G85、6.56 英寸 LCD、5000mAh + 15W、约 185g）",
        "bestFor": ["长续航", "日常通话", "入门 4G"],
        "specs": [
            {"group": "基本参数", "items": [
                ["产品名称", "vivo Y36t"], ["上市时间", "2024年5月"], ["操作系统", "OriginOS 4"],
                ["机身颜色", "太空黑 / 宝石绿"],
            ]},
            {"group": "尺寸与重量", "items": [
                ["机身尺寸", "163.63×75.58×8.39mm"], ["机身重量", "约185g"],
            ]},
            {"group": "屏幕", "items": [["屏幕尺寸", "6.56英寸"], ["屏幕材质", "LCD"]]},
            {"group": "处理器", "items": [["CPU 型号", "曦力 G85（Helio G85）"], ["CPU 核心数", "八核处理器"]]},
            {"group": "存储", "items": [["容量组合", "6GB+128GB"]]},
            {"group": "摄像头", "items": [
                ["后置摄像头", "1300万像素+8万像素（8万像素摄像头不参与实际成像，仅具备光感辅助检测功能）"],
                ["前置摄像头", "500万像素"], ["光圈/焦距", "官方商城对比页未公布"],
            ]},
            {"group": "电池与充电", "items": [
                ["电池容量（典型值）", "5000mAh（3.91V，19.55Wh）"],
                ["电池容量（额定值）", "4880mAh（3.91V，19.09Wh）"],
                ["充电规格", "15W充电（最大 5V/3A，兼容 9V/1.67A、5V/2A）"],
            ]},
            {"group": "其他", "items": [["解锁方式", "面部识别（Face Wake）"]]},
        ],
    },
]


def main() -> int:
    snap = re.sub(r"\s+", " ", SNAP.read_text(encoding="utf-8", errors="ignore")).strip()
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    for c in CASES:
        rid = c["id"]
        rec = next((r for r in records if r.get("id") == rid), None)
        if rec is None:
            raise SystemExit(f"[中止] 找不到 {rid}")
        for f in c["frag"]:
            if re.sub(r"\s+", " ", f).strip() not in snap:
                raise SystemExit(f"[中止] {rid} 快照片段未命中：{f!r}")
        for u in c["priceUrls"]:
            if not u.startswith("https://"):
                raise SystemExit(f"[中止] {rid} 媒体来源非 https：{u}")

        hw = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期"]
        fa = [{
            "field": fname, "value": c["val"][fname], "valueAtAudit": c["val"][fname],
            "status": VERIFIED, "sourceUrl": SPEC_URL, "evidenceText": c["ev"][fname],
            "note": "已核（vivo 官方商城机型对比页原文；快照逐片段校验，影像光圈/焦距按 2026-12-29 固化口径标注）",
        } for fname in hw]
        fa.append({
            "field": "官方首发起售价", "value": f"¥{c['priceCN']:,}（{c['quoteTargetStorage']}）",
            "valueAtAudit": f"¥{c['priceCN']:,}（{c['quoteTargetStorage']}）",
            "status": PRESS, "sourceUrls": c["priceUrls"], "evidenceText": c["priceEv"],
            "note": "媒体口径（两家权威媒体首发价一致；官方商城对比页仅显示当前价，不作首发价）",
        })

        specs = c["specs"]
        rec.pop("blockedReason", None)
        rec.pop("blockedCheckedAt", None)
        rec.update({
            "display": c["val"]["屏幕"], "chip": c["val"]["处理器"], "camera": c["val"]["影像"],
            "battery": c["val"]["电池"], "charging": c["val"]["充电"], "weight": c["val"]["重量"],
            "storage": c["val"]["容量组合"], "storageOptions": c["storageOptions"], "os": c["os"],
            "priceCN": c["priceCN"], "priceType": "press_reported_launch",
            "priceText": c["priceText"],
            "selling": c["selling"], "bestFor": c["bestFor"],
            "source": SPEC_URL, "sourceName": "vivo 官方商城 机型对比页",
            "verified": True, "launchMonth": c["launchMonth"],
            "launchDateDisplay": c["launchDateDisplay"],
            "announcementSource": SPEC_URL,
            "priceSource": c["priceUrls"][0],
            "priceSourceName": "IT之家（媒体首发价，两源交叉）",
            "quoteTargetStorage": c["quoteTargetStorage"],
            "quoteTargetStorageReason": "IT之家与百度百科均明确该容量档位对应的首发/官方标价。",
            "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
            "parameterAuditStatus": "verified",
            "specSource": SPEC_URL, "specSourceName": "vivo 官方商城 机型对比页",
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa, "fieldExemptions": [],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
            "dataNote": f"{TODAY} 提档复审：八项硬件/日期按 vivo 官方商城机型对比页原文核验（影像光圈/焦距官网未公布，按固化口径标注），首发价取两家媒体一致口径，零豁免。",
        })
        sa = rec.get("sourceAudit")
        if isinstance(sa, dict):
            sa["officialSpecSource"] = SPEC_URL
            sa["launchOrPriceSource"] = c["priceUrls"][0]
            sa["checkedAt"] = TODAY
        notes = list(rec.get("auditNotes") or [])
        notes.append(
            f"{TODAY} 提档复审：找到 vivo 官方商城静态机型对比页（渲染后可读），"
            f"「{c['name']}」栏列出处理器/屏幕/前后摄/电池/充电/重量/容量/上市时间，"
            f"影像光圈焦距官方未列按固化口径标注；首发价 ¥{c['priceCN']:,}（{c['quoteTargetStorage']}）"
            f"由 IT之家与百度百科两源一致确认 → 从 official_source_exhausted 改为 verified_press_price。"
        )
        rec["auditNotes"] = notes
        (DETAIL / f"{rid}.json").write_text(
            json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] {rid} {c['name']}：verified_press_price，¥{c['priceCN']:,}（{c['quoteTargetStorage']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
