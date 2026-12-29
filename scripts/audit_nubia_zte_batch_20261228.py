#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""努比亚 Z50 Ultra / Z60 Ultra / Z60S Pro：从 official_source_exhausted 提档为 verified。

依据全部来自中兴终端官网（ztedevices.com，厂商自有域名）：
  - 官方规格页 /cn/product/nubia-<slug>/（静态文字规格，含处理器/屏幕/影像光学参数/电池/充电/重量/容量）
  - 官网新闻稿（含正式发布/开售日期与官方首发起售价）
三台均九字段官网已核，零豁免、无媒体价 → verified 档。
快照目录：_huawei_probe/specs/nb/
运行：python scripts/audit_nubia_zte_batch_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "nb"
TODAY = "2026-12-29"
VERIFIED = "verified_official_page_reviewed"
BASE = "https://www.ztedevices.com"

CASES = [
    {
        "id": "nubia-z14651464807",
        "name": "努比亚 Z50 Ultra",
        "spec_url": f"{BASE}/cn/product/nubia-z50-ultra/",
        "news_url": f"{BASE}/cn/news/nubia-z50-ultra/",
        "spec_snap": "z50-ultra.txt",
        "news_snap": "news_z50ultra.txt",
        "frag": {
            "屏幕": ["6.8英寸，AMOLED柔性直屏，FHD+（2480×1116），120Hz刷新率"],
            "处理器": ["第二代骁龙8移动平台，最高主频3.2GHz"],
            "影像": ["6400万像素（35mm焦距主摄 定制IMX787）+ 6400万像素（85mm焦距主摄）+ 5000万像素（超广角超微距二合一主摄）",
                   "前置单摄： 1600万像素"],
            "电池": ["80W快充/5000mAh (典型值)"],
            "充电": ["80W快充/5000mAh (典型值)"],
            "重量": ["163.9×76.3×8.3mm，228g"],
            "容量组合": ["8GB RAM + 256GB ROM", "12GB RAM + 256GB ROM", "12GB RAM + 512GB ROM", "16GB RAM + 1TB ROM"],
            "正式发布/开售日期": ["2023-03-07", "3月7日，努比亚正式发布其第一部Ultra旗舰机型", "3月14日全渠道正式开售"],
            "官方首发起售价": ["努比亚Z50 Ultra 8GB+ 256GB售价3999元"],
        },
        "val": {
            "屏幕": "6.8 英寸 AMOLED 柔性直屏 · FHD+ 2480×1116 · 120Hz",
            "处理器": "高通第二代骁龙 8 移动平台（最高主频 3.2GHz）",
            "影像": "后置 6400 万像素 35mm 焦距主摄（定制 IMX787）+ 6400 万像素 85mm 焦距主摄 + 5000 万像素超广角超微距二合一主摄；前置 1600 万像素",
            "电池": "5000mAh（典型值）",
            "充电": "80W 有线快充",
            "重量": "228g（163.9×76.3×8.3mm）",
            "容量组合": "8GB+256GB / 12GB+256GB / 12GB+512GB / 16GB+1TB",
            "正式发布/开售日期": "2023年3月7日发布，3月14日全渠道开售",
            "官方首发起售价": "¥3,999（8GB+256GB）",
        },
        "ev": {
            "屏幕": "官网规格页「显示屏」：6.8英寸，AMOLED柔性直屏，FHD+（2480×1116），120Hz刷新率，UL低蓝光护眼认证。",
            "处理器": "官网规格页「处理器」：第二代骁龙8移动平台，最高主频3.2GHz。",
            "影像": "官网规格页「相机」：后置三摄 6400万像素（35mm焦距主摄 定制IMX787）+ 6400万像素（85mm焦距主摄）+ 5000万像素（超广角超微距二合一主摄）；前置单摄 1600万像素。",
            "电池": "官网规格页「电池容量」：80W快充/5000mAh (典型值)。",
            "充电": "官网规格页「电池容量」：80W快充/5000mAh (典型值)。",
            "重量": "官网规格页「尺寸」：163.9×76.3×8.3mm，228g。",
            "容量组合": "官网规格页「存储」：8GB RAM + 256GB ROM / 12GB RAM + 256GB ROM / 12GB RAM + 512GB ROM / 16GB RAM + 1TB ROM。",
            "正式发布/开售日期": "中兴官网新闻《更全面 更Ultra，努比亚Z50 Ultra正式发布》（2023-03-07）：3月7日正式发布，3月14日全渠道正式开售。",
            "官方首发起售价": "中兴官网新闻：努比亚Z50 Ultra 8GB+256GB售价3999元，12GB+256GB售价4299元，12GB+512GB售价4699元，16GB+1TB售价5999元。",
        },
        "priceCN": 3999,
        "priceText": "官方首发起售价（8GB+256GB 3999 元；12GB+256GB 4299 元；12GB+512GB 4699 元；16GB+1TB 5999 元），非当前售价",
        "quoteTargetStorage": "8GB+256GB",
        "quoteTargetStorageReason": "官网新闻稿明确列出 8GB+256GB 售价 3999 元。",
        "os": "MyOS 13.0（基于 Android 13）",
        "launchMonth": "2023-03",
        "storageOptions": ["8GB+256GB", "12GB+256GB", "12GB+512GB", "16GB+1TB"],
        "selling": "努比亚 Z50 Ultra（第二代骁龙8、35mm+85mm 双定焦三主摄、第四代屏下摄像、80W+5000mAh）",
        "bestFor": ["拍照视频", "长焦人像", "屏下全面屏"],
        "specs": [
            {"group": "基本参数", "items": [
                ["产品名称", "努比亚 Z50 Ultra"], ["发布时间", "2023年3月7日"], ["开售时间", "2023年3月14日"],
                ["操作系统", "MyOS 13.0（基于 Android 13）"], ["机身颜色", "夜海 / 敦煌 / 星空典藏版 / 黑咖 / 卡其"],
            ]},
            {"group": "尺寸与重量", "items": [["尺寸", "163.9×76.3×8.3mm"], ["重量", "228g"]]},
            {"group": "屏幕", "items": [
                ["屏幕尺寸", "6.8英寸"], ["屏幕类型", "AMOLED柔性直屏"],
                ["屏幕分辨率", "FHD+（2480×1116）"], ["刷新率", "120Hz"], ["护眼认证", "UL低蓝光护眼认证"],
            ]},
            {"group": "处理器", "items": [["CPU 型号", "第二代骁龙8移动平台"], ["最高主频", "3.2GHz"]]},
            {"group": "存储", "items": [
                ["容量组合", "8GB+256GB / 12GB+256GB / 12GB+512GB / 16GB+1TB"], ["扩展", "不支持"],
            ]},
            {"group": "后置摄像头", "items": [
                ["主摄", "6400万像素（35mm焦距主摄 定制IMX787）"],
                ["长焦", "6400万像素（85mm焦距主摄）"],
                ["超广角", "5000万像素（超广角超微距二合一主摄）"],
            ]},
            {"group": "前置摄像头", "items": [["前置", "单摄 1600万像素"]]},
            {"group": "电池与充电", "items": [["电池容量", "5000mAh（典型值）"], ["有线充电", "80W快充"]]},
            {"group": "其他", "items": [
                ["接口", "Type-C 支持USB 3.1(GEN1)"], ["音频", "DTS:X® Ultra / Hi-Fi / 双扬声器"],
                ["其他", "红外遥控、NFC（eSE）、X轴线性马达"],
            ]},
        ],
    },
    {
        "id": "nubia-z19611960082",
        "name": "努比亚 Z60 Ultra",
        "spec_url": f"{BASE}/cn/product/nubia-z60-ultra/",
        "news_url": f"{BASE}/cn/news/nubia-z60-ultra/",
        "spec_snap": "z60-ultra.txt",
        "news_snap": "news_z60ultra.txt",
        "frag": {
            "屏幕": ["6.8英寸，AMOLED柔性直屏，FHD+（2480×1116），120Hz刷新率"],
            "处理器": ["第三代骁龙8，最高主频3.3GHz"],
            "影像": ["后置高定三主摄：5000万像素（18mm超广星空主摄）+ 5000万像素（35mm人文主摄）+ 6400万像素（潜望长焦主摄）",
                   "前置单摄：1200万像素"],
            "电池": ["80W快充/6000mAh（典型值）"],
            "充电": ["80W快充/6000mAh（典型值）"],
            "重量": ["163.98×76.35×8.78mm，约246克"],
            "容量组合": ["12GB RAM + 256GB ROM", "16GB RAM + 512GB ROM", "16GB RAM + 1TB ROM", "24GB RAM + 1TB ROM"],
            "正式发布/开售日期": ["2023-12-19", "12月19日，努比亚Z60 Ultra正式发布", "12月26日正式开售"],
            "官方首发起售价": ["努比亚Z60 Ultra 12GB+256GB版售价4299元"],
        },
        "val": {
            "屏幕": "6.8 英寸 AMOLED 柔性直屏 · FHD+ 2480×1116 · 120Hz",
            "处理器": "高通第三代骁龙 8（最高主频 3.3GHz）",
            "影像": "后置高定三主摄：5000 万像素（18mm 超广星空主摄）+ 5000 万像素（35mm 人文主摄）+ 6400 万像素（潜望长焦主摄）；前置 1200 万像素",
            "电池": "6000mAh（典型值）",
            "充电": "80W 有线快充",
            "重量": "约 246g（163.98×76.35×8.78mm）",
            "容量组合": "12GB+256GB / 16GB+512GB / 16GB+1TB / 24GB+1TB",
            "正式发布/开售日期": "2023年12月19日发布，12月26日全渠道开售",
            "官方首发起售价": "¥4,299（12GB+256GB）",
        },
        "ev": {
            "屏幕": "官网规格页「显示屏」：6.8英寸，AMOLED柔性直屏，FHD+（2480×1116），120Hz刷新率，1200Hz瞬时采样率。",
            "处理器": "官网规格页「处理器」：第三代骁龙8，最高主频3.3GHz。",
            "影像": "官网规格页「相机」：后置高定三主摄 5000万像素（18mm超广星空主摄）+ 5000万像素（35mm人文主摄）+ 6400万像素（潜望长焦主摄）；前置单摄 1200万像素。",
            "电池": "官网规格页「电池容量」：80W快充/6000mAh（典型值）均为内置不可拆卸。",
            "充电": "官网规格页「电池容量」：80W快充/6000mAh（典型值）均为内置不可拆卸。",
            "重量": "官网规格页「尺寸」：163.98×76.35×8.78mm，约246克。",
            "容量组合": "官网规格页「存储」：12GB RAM + 256GB ROM / 16GB RAM + 512GB ROM / 16GB RAM + 1TB ROM / 24GB RAM + 1TB ROM。",
            "正式发布/开售日期": "中兴官网新闻《全面全能，更懂影像，努比亚Z60 Ultra正式发布》（2023-12-19）：12月19日正式发布，12月26日正式开售。",
            "官方首发起售价": "中兴官网新闻：努比亚Z60 Ultra 12GB+256GB版售价4299元（京东下单直减300元活动价3999元非官方标价）；16GB+512GB版4699元，16GB+1TB版5299元，24GB+1TB版5999元。",
        },
        "priceCN": 4299,
        "priceText": "官方首发起售价（12GB+256GB 4299 元；16GB+512GB 4699 元；16GB+1TB 5299 元；24GB+1TB 5999 元），非当前售价",
        "quoteTargetStorage": "12GB+256GB",
        "quoteTargetStorageReason": "官网新闻稿明确列出 12GB+256GB 售价 4299 元（3999 元为京东限时直减活动价，不采信）。",
        "os": "MyOS 14.0（基于 Android 14）",
        "launchMonth": "2023-12",
        "storageOptions": ["12GB+256GB", "16GB+512GB", "16GB+1TB", "24GB+1TB"],
        "selling": "努比亚 Z60 Ultra（第三代骁龙8、18mm/35mm/潜望三主摄、第五代屏下摄像、6000mAh+80W）",
        "bestFor": ["拍照视频", "长焦人像", "大电池续航"],
        "specs": [
            {"group": "基本参数", "items": [
                ["产品名称", "努比亚 Z60 Ultra"], ["发布时间", "2023年12月19日"], ["开售时间", "2023年12月26日"],
                ["操作系统", "MyOS 14.0（基于 Android 14）"], ["机身颜色", "星曜 / 银河 / 星空典藏版"],
            ]},
            {"group": "尺寸与重量", "items": [["尺寸", "163.98×76.35×8.78mm"], ["重量", "约246克"]]},
            {"group": "屏幕", "items": [
                ["屏幕尺寸", "6.8英寸"], ["屏幕类型", "AMOLED柔性直屏"],
                ["屏幕分辨率", "FHD+（2480×1116）"], ["刷新率", "120Hz，1200Hz瞬时采样率"],
                ["调光", "2160Hz高频PWM调光"], ["色彩", "10.7亿色，DCI-P3广色域"],
            ]},
            {"group": "处理器", "items": [["CPU 型号", "第三代骁龙8"], ["最高主频", "3.3GHz"]]},
            {"group": "存储", "items": [
                ["容量组合", "12GB+256GB / 16GB+512GB / 16GB+1TB / 24GB+1TB"], ["扩展", "不支持"],
            ]},
            {"group": "后置摄像头", "items": [
                ["超广星空主摄", "5000万像素（18mm）"], ["人文主摄", "5000万像素（35mm）"],
                ["潜望长焦主摄", "6400万像素"],
            ]},
            {"group": "前置摄像头", "items": [["前置", "单摄 1200万像素"]]},
            {"group": "电池与充电", "items": [["电池容量", "6000mAh（典型值）"], ["有线充电", "80W快充"]]},
            {"group": "其他", "items": [
                ["接口", "Type-C"], ["防护", "支持IP68级防水"], ["其他", "红外、NFC（eSE）、物理滑动键、X轴线性马达"],
            ]},
        ],
    },
    {
        "id": "nubia-z60s-pro",
        "name": "努比亚 Z60S Pro",
        "spec_url": f"{BASE}/cn/product/nubia-z60s-pro/",
        "news_url": f"{BASE}/cn/news/2024-ai-dual-flagship-new-product-launch-event/",
        "spec_snap": "z60s-pro.txt",
        "news_snap": "news_z60spro.txt",
        "frag": {
            "屏幕": ["6.78英寸，1.5K柔性直屏OLED，120Hz刷新率，1260×2800"],
            "处理器": ["第二代骁龙8移动平台"],
            "影像": ["50MP，35mm索尼IMX906 OIS，F/1.59 + AF 50MP广角微距镜头13mm，2.5cm微距 + AF 8MP，80mm",
                   "16MP FF"],
            "电池": ["5100mAh（典型值）/80W快充"],
            "充电": ["5100mAh（典型值）/80W快充"],
            "重量": ["163.63×75.98×8.7mm，约220g"],
            "容量组合": ["8GB + 256GB", "12GB + 256GB", "16GB + 512GB", "16GB + 1TGB"],
            "正式发布/开售日期": ["2024-07-23", "7月23日，努比亚召开AI+双旗舰新品发布会", "7月26日全渠道正式开售"],
            "官方首发起售价": ["努比亚Z60S Pro提供玄武黑、碧海青、白月光三款自然配色，售价2999元起"],
        },
        "val": {
            "屏幕": "6.78 英寸 1.5K 柔性直屏 OLED · 1260×2800 · 120Hz",
            "处理器": "高通第二代骁龙 8 移动平台",
            "影像": "后置 50MP 35mm 索尼 IMX906 OIS（F/1.59，AF）+ 50MP 13mm 广角微距（2.5cm 微距，AF）+ 8MP 80mm；前置 16MP FF",
            "电池": "5100mAh（典型值）",
            "充电": "80W 有线快充",
            "重量": "约 220g（163.63×75.98×8.7mm）",
            "容量组合": "8GB+256GB / 12GB+256GB / 16GB+512GB / 16GB+1TB",
            "正式发布/开售日期": "2024年7月23日发布，7月26日全渠道开售",
            "官方首发起售价": "¥2,999 起（官方发布稿未公布各容量档位对应价）",
        },
        "ev": {
            "屏幕": "官网规格页「显示屏」：6.78英寸，1.5K柔性直屏OLED，120Hz刷新率，1260×2800，SGS低蓝光认证。",
            "处理器": "官网规格页「处理器」：第二代骁龙8移动平台。",
            "影像": "官网规格页「相机」：后置 50MP，35mm索尼IMX906 OIS，F/1.59 + AF；50MP广角微距镜头13mm，2.5cm微距 + AF；8MP，80mm；前置 16MP FF。",
            "电池": "官网规格页「电池容量」：5100mAh（典型值）/80W快充。",
            "充电": "官网规格页「电池容量」：5100mAh（典型值）/80W快充。",
            "重量": "官网规格页「尺寸」：163.63×75.98×8.7mm，约220g。",
            "容量组合": "官网规格页「存储」：8GB + 256GB / 12GB + 256GB / 16GB + 512GB / 16GB + 1TGB（官网原文如此，即 1TB）。",
            "正式发布/开售日期": "中兴官网新闻《AI星物种 全面超大升 努比亚AI+双旗舰新品正式发布》（2024-07-23）：7月23日发布，7月26日全渠道正式开售。",
            "官方首发起售价": "中兴官网新闻：努比亚Z60S Pro提供玄武黑、碧海青、白月光三款自然配色，售价2999元起（未公布各容量档位对应价格）。",
        },
        "priceCN": 2999,
        "priceText": "官方首发起售价 2999 元起（官方新闻稿仅公布起售价，未列各容量档位对应价），非当前售价",
        "quoteTargetStorage": None,
        "quoteTargetStorageReason": "官方发布稿只写「售价2999元起」，未公布起售价对应的容量档位，报价检索暂不触发。",
        "os": "MyOS 14.5",
        "launchMonth": "2024-07",
        "storageOptions": ["8GB+256GB", "12GB+256GB", "16GB+512GB", "16GB+1TB"],
        "selling": "努比亚 Z60S Pro（第二代骁龙8、35mm IMX906 OIS 三摄、卫星通话、5100mAh+80W）",
        "bestFor": ["拍照视频", "户外通信", "日常全能"],
        "specs": [
            {"group": "基本参数", "items": [
                ["产品名称", "努比亚 Z60S Pro"], ["发布时间", "2024年7月23日"], ["开售时间", "2024年7月26日"],
                ["操作系统", "MyOS 14.5"], ["机身颜色", "玄武黑 / 碧海青 / 白月光"],
            ]},
            {"group": "尺寸与重量", "items": [["尺寸", "163.63×75.98×8.7mm"], ["重量", "约220g"]]},
            {"group": "屏幕", "items": [
                ["屏幕尺寸", "6.78英寸"], ["屏幕类型", "1.5K柔性直屏OLED"],
                ["屏幕分辨率", "1260×2800"], ["刷新率", "120Hz"], ["护眼认证", "SGS低蓝光认证"],
            ]},
            {"group": "处理器", "items": [["CPU 型号", "第二代骁龙8移动平台"]]},
            {"group": "存储", "items": [["容量组合", "8GB+256GB / 12GB+256GB / 16GB+512GB / 16GB+1TB"]]},
            {"group": "后置摄像头", "items": [
                ["主摄", "50MP，35mm 索尼 IMX906 OIS，F/1.59 + AF"],
                ["广角微距", "50MP，13mm，2.5cm微距 + AF"],
                ["长焦", "8MP，80mm"],
            ]},
            {"group": "前置摄像头", "items": [["前置", "16MP FF"]]},
            {"group": "电池与充电", "items": [["电池容量", "5100mAh（典型值）"], ["有线充电", "80W快充"]]},
            {"group": "其他", "items": [
                ["接口", "USB Type-C 3.1（GEN1）"], ["卫星通信", "卫星通话"],
                ["其他", "自定义滑动键、全功能NFC（eSE）、X轴线性马达、红外"],
            ]},
        ],
    },
]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    for c in CASES:
        rid = c["id"]
        rec = next((r for r in records if r.get("id") == rid), None)
        if rec is None:
            raise SystemExit(f"[中止] 找不到 {rid}")
        spec_txt = re.sub(r"\s+", " ", (SNAP / c["spec_snap"]).read_text(encoding="utf-8", errors="ignore")).strip()
        news_txt = re.sub(r"\s+", " ", (SNAP / c["news_snap"]).read_text(encoding="utf-8", errors="ignore")).strip()
        for fname, arr in c["frag"].items():
            hay = news_txt if fname in ("正式发布/开售日期", "官方首发起售价") else spec_txt
            for f in arr:
                if re.sub(r"\s+", " ", f).strip() not in hay:
                    raise SystemExit(f"[中止] {rid} {fname} 片段未命中：{f!r}")

        fa = []
        for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
            fa.append({
                "field": fname, "value": c["val"][fname], "valueAtAudit": c["val"][fname],
                "status": VERIFIED, "sourceUrl": c["spec_url"], "evidenceText": c["ev"][fname],
                "note": "已核（中兴终端官网 产品参数规格页原文；快照逐片段校验）",
            })
        for fname in ["正式发布/开售日期", "官方首发起售价"]:
            fa.append({
                "field": fname, "value": c["val"][fname], "valueAtAudit": c["val"][fname],
                "status": VERIFIED, "sourceUrl": c["news_url"], "evidenceText": c["ev"][fname],
                "note": "已核（中兴终端官网 官方新闻稿原文）",
            })

        specs = c["specs"]
        rec.pop("blockedReason", None)
        rec.pop("blockedCheckedAt", None)
        rec.update({
            "display": c["val"]["屏幕"], "chip": c["val"]["处理器"], "camera": c["val"]["影像"],
            "battery": c["val"]["电池"], "charging": c["val"]["充电"], "weight": c["val"]["重量"],
            "storage": c["val"]["容量组合"], "storageOptions": c["storageOptions"], "os": c["os"],
            "priceCN": c["priceCN"],
            "priceType": ("official_starting_price" if c["id"] == "nubia-z60s-pro" else "official_launch_msrp"),
            "priceText": c["priceText"],
            "selling": c["selling"], "bestFor": c["bestFor"],
            "source": c["spec_url"], "sourceName": "中兴终端官网 产品参数规格页",
            "verified": True, "launchMonth": c["launchMonth"],
            "launchDateDisplay": c["val"]["正式发布/开售日期"],
            "announcementSource": c["news_url"],
            "priceSource": c["news_url"],
            "priceSourceName": "中兴终端官网 官方新闻稿",
            "quoteTargetStorage": c["quoteTargetStorage"],
            "quoteTargetStorageReason": c["quoteTargetStorageReason"],
            "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
            "specSource": c["spec_url"], "specSourceName": "中兴终端官网 产品参数规格页",
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa, "fieldExemptions": [],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
            "dataNote": f"{TODAY} 官网转人工终审：九字段全部按中兴终端官网原文核验（规格页 + 官方新闻稿），无豁免、无媒体价。",
        })
        sa = rec.get("sourceAudit")
        if isinstance(sa, dict):
            sa["officialSpecSource"] = c["spec_url"]
            sa["launchOrPriceSource"] = c["news_url"]
            sa["checkedAt"] = TODAY
        notes = list(rec.get("auditNotes") or [])
        notes.append(
            f"{TODAY} 提档复审：中兴终端官网找到「{c['name']}」完整文字参数规格页与官方发布新闻稿，"
            f"九字段（屏幕/处理器/影像含光学参数/电池/充电/重量/容量/日期/官方首发价）官网原文齐全，"
            f"从 official_source_exhausted 改为 verified。"
        )
        rec["auditNotes"] = notes
        (DETAIL / f"{rid}.json").write_text(
            json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] {rid} {c['name']}：verified，¥{c['priceCN']:,}")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
