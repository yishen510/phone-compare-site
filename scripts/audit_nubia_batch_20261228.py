#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第八批：努比亚/中兴系 5 台（Flip 5G / Flip 2 / Z70 Ultra / Z70S Ultra / Z80 Ultra）（2026-12-28）。

来源：中兴手机官网（ztedevices.com / zte.com.cn / nubia.com）官方产品页 + 参数页 + 官方新闻稿。
- Flip 5G / Z70 Ultra / Z80 Ultra：9 项全部官方已核（含官方价格、官方发布日期）→ auditStatus=verified
- Flip 2：官方参数页 + 中兴官网新闻稿，充电功率官方未公布 → 8 项已核 + 充电豁免 → auditStatus=verified
- Z70S Ultra 摄影师版：硬件与日期官方已核，官方新闻只写国补到手价、未列原价 → 价格取两家媒体 → verified_press_price

快照：_huawei_probe/specs/nu/*.txt（由对应 html 去标签/去转义得到）。
运行：python scripts/audit_nubia_batch_20261228.py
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


CASES = [
    # ================= 1. 努比亚 Flip 5G =================
    dict(
        id="nubia-flip", name="努比亚 Flip 5G", audit="verified",
        prod_url="https://www.ztedevices.com/cn/product/nubia-flip-5g/",
        prod_name="中兴手机官网 nubia Flip 5G 产品页",
        price_url="https://www.ztedevices.com/cn/news/ai-for-all-2024-new-product-launch-event/",
        price_name="中兴手机官网新闻稿《AI FOR ALL 努比亚“三机齐发”迈向全民AI时代》（2024-04-09）",
        type="小折叠", bestFor=["轻薄", "自拍", "颜值"],
        selling="努比亚 Flip 5G（6.9 英寸 120Hz 折叠屏 + 第一代骁龙7 + 4310mAh + 33W）",
        display="6.9 英寸 OLED 柔性折叠屏 · FHD+（2790×1188）· 120Hz 刷新率 · 10.7 亿色 · DCI-P3 广色域",
        chip="第一代骁龙7移动平台（最高主频 2.4GHz）",
        cameraRear="后置双摄：5000 万像素 + 200 万像素（官网产品页未公布光圈/焦距）",
        cameraFront="前置单摄 1600 万像素（官网产品页未公布光圈/焦距）",
        battery="4310mAh（典型值）",
        charging="33W 快充",
        weight="约 209 克",
        storage="8GB+256GB / 12GB+256GB / 12GB+512GB",
        storageOptions=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
        os="MyOS 13（基于 Android 13）",
        dims="170 × 75.5 × 7.0mm（展开）/ 87.6 × 75.5 × 15.0mm（折叠）",
        price=2999, quote="8GB+256GB",
        price_text="官方上市价（8GB+256GB 2999元；12GB+256GB 3299元、12GB+512GB 3699元），非当前售价",
        date_display="2024年4月9日发布，4月16日全渠道正式开售", launch_month="2024-04",
        price_ev="中兴手机官网新闻稿（2024-04-09）：努比亚Flip将于4月16日全渠道正式开售，8GB+256GB版售价2999元，12GB+256GB售价3299元，12GB+512GB售价3699元。",
        price_src_name="中兴手机官网新闻稿（官方价）",
        frags={
            "屏幕": [("prod_flip", "6.9英寸，OLED柔性折叠屏，FHD+（2790×1188），120Hz刷新率，10.7亿色，DCI-P3广色域")],
            "处理器": [("prod_flip", "第一代骁龙7移动平台，最高主频2.4GHz")],
            "影像": [("prod_flip", "前置单摄：1600万像素"), ("prod_flip", "后置双摄：5000万像素 + 200万像素")],
            "电池": [("prod_flip", "4310mAh（典型值）/33W快充")],
            "充电": [("prod_flip", "4310mAh（典型值）/33W快充")],
            "重量": [("prod_flip", "170×75.5×7.0mm（展开），87.6×75.5×15.0mm（折叠），约209克")],
            "容量组合": [("prod_flip", "8GB RAM + 256GB ROM 12GB RAM + 256GB ROM 12GB RAM + 512GB ROM")],
            "日期": [("news_flip5", "4月16日全渠道正式开售"), ("news_flip5", "2024-04-09")],
            "价格": [("news_flip5", "8GB+256GB版售价2999元，12GB+256GB售价3299元，12GB+512GB售价3699元")],
        },
    ),
    # ================= 2. 努比亚 Flip 2 =================
    dict(
        id="nubia-flip-2", name="努比亚 Flip 2", audit="verified", exempt=["充电"],
        prod_url="https://www.nubia.com/cn/products/smartphones/nubia/nubia-flip-2-5g",
        prod_name="努比亚官网 nubia Flip 2 参数页",
        price_url="https://www.zte.com.cn/china/about/news/20250305c2.html",
        price_name="中兴官网新闻稿《努比亚Flip 2上市 国民小折叠 真AI随声动 售价3399元起》（2025-03-05）",
        type="小折叠", bestFor=["轻薄", "自拍", "颜值"],
        selling="努比亚 Flip 2（6.9 英寸折叠屏 + 天玑7300X + 4325mAh + 3 英寸外屏）",
        display="6.9 英寸 AMOLED 折叠屏 · 2790×1188 · 439PPI",
        chip="天玑7300X",
        cameraRear="后置双摄：主摄 5000 万像素（F1.59 大光圈）+ 景深 200 万像素",
        cameraFront="前置 3200 万像素（官网参数页未公布光圈/焦距）",
        battery="4325mAh（典型值）",
        charging="—（官网参数页未列充电功率，按豁免处理）",
        weight="约 193 克",
        storage="8GB+256GB / 12GB+256GB / 12GB+512GB",
        storageOptions=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
        os="Android 14",
        dims="169.4 × 76 × 7.2mm",
        price=3399, quote="8GB+256GB",
        price_text="官方上市价（8GB+256GB 3399元；国补后到手价 2899元起），非当前售价",
        date_display="2025年3月4日发布，即日起全渠道开售", launch_month="2025-03",
        price_ev="中兴官网新闻稿（2025-03-05）：3月4日，“国民小折叠，真AI随声动”努比亚Flip 2正式发布……内存提供8GB+256GB / 12GB+256GB / 12GB+512GB三种版本选择，售价3399元起，国补后到手价2899元起。",
        price_src_name="中兴官网新闻稿（官方价）",
        exempt_reason="努比亚官网参数页只列充电接口类型（type-c），未列有线充电功率；中兴官网新闻稿亦未给出瓦数，按可豁免字段登记，界面不写具体功率。",
        frags={
            "屏幕": [("pm_flip2", "6.9英寸"), ("pm_flip2", "AMOLED"), ("pm_flip2", "2790*1188 439PPI")],
            "处理器": [("pm_flip2", "天玑7300X")],
            "影像": [("pm_flip2", "后置双摄（主摄5000万像素+景深200万像素）"), ("pm_flip2", "3200万像素"),
                     ("news_flip2", "5000万像素F1.59大光圈")],
            "电池": [("pm_flip2", "4325mAh（典型值）")],
            "重量": [("pm_flip2", "约193")],
            "容量组合": [("pm_flip2", "8GB、12GB可选"), ("pm_flip2", "256GB、512GB可选"),
                        ("news_flip2", "8GB+256GB / 12GB+256GB / 12GB+512GB")],
            "日期": [("news_flip2", "努比亚Flip 2正式发布"), ("news_flip2", "即日起"), ("news_flip2", "3月4日")],
            "价格": [("news_flip2", "售价3399元起"), ("news_flip2", "8GB+256GB / 12GB+256GB / 12GB+512GB")],
        },
    ),
    # ================= 3. 努比亚 Z70 Ultra =================
    dict(
        id="nubia-z70u", name="努比亚 Z70 Ultra", audit="verified",
        prod_url="https://www.ztedevices.com/cn/product/nubia-z70-ultra/",
        prod_name="中兴手机官网 努比亚 Z70 Ultra 产品页",
        price_url="https://www.ztedevices.com/cn/news/nubia-z70-ultra-launch/",
        price_name="中兴手机官网新闻稿《全面好屏 真Ai 努比亚Z70 Ultra正式发布》（2024-11-21）",
        type="影像旗舰", bestFor=["拍照视频", "屏幕", "性能游戏"],
        selling="努比亚 Z70 Ultra（6.85 英寸 1.5K 真全面屏 + 骁龙8至尊版 + 35mm 主摄 + 6150mAh）",
        display="6.85 英寸 1.5K AMOLED 柔性直屏（2688×1216）· 144Hz 刷新率 · 屏下摄像",
        chip="骁龙® 8至尊版移动平台（最高主频 4.32GHz）",
        cameraRear="后置三摄：5000 万像素 35mm 主摄（IMX906，OIS，可变光圈 f/1.59-f/4.0）+ 5000 万像素 13mm 超广主摄（f/2.0，122° 超广角）+ 6400 万像素潜望主摄（OIS，f/2.48）",
        cameraFront="前置单摄 1600 万像素（f/2.0）",
        battery="6150mAh（典型值）",
        charging="80W 快充",
        weight="约 228 克",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB / 24GB+1TB",
        storageOptions=["12GB+256GB", "16GB+512GB", "16GB+1TB", "24GB+1TB"],
        os="Nebula AIOS",
        dims="164.3 × 77.1 × 8.6mm",
        price=4599, quote="12GB+256GB",
        price_text="官方上市价（12GB+256GB 4599元；16GB+512GB 4999元、16GB+1TB 5599元、24GB+1TB 6299元；星空典藏版 16GB+1TB 5999元），非当前售价",
        date_display="2024年11月21日发布，11月25日全渠道正式开售", launch_month="2024-11",
        price_ev="中兴手机官网新闻稿（2024-11-21）：即日起，努比亚Z70 Ultra将在中兴商城、京东、天猫、抖音等各大渠道开启预售，并于11月25日全渠道正式开售。努比亚Z70 Ultra 12GB+256GB版售价4599元，16GB+512GB版4999元，16GB+1TB版5599元，24GB+1TB版6299元。",
        price_src_name="中兴手机官网新闻稿（官方价）",
        frags={
            "屏幕": [("prod_z70u", "6.85英寸，1.5K AMOLED 柔性直屏（2688×1216），144Hz刷新率，屏下摄像")],
            "处理器": [("prod_z70u", "骁龙® 8至尊版移动平台 最高主频4.32GHz")],
            "影像": [("prod_z70u", "前置单摄：1600万像素（f/2.0）"),
                     ("prod_z70u", "5000万像素（35mm主摄，IMX906，OIS，可变光圈f/1.59-f/4.0，DAG HDR，全像素对焦）"),
                     ("prod_z70u", "5000万像素（13mm超广主摄，f/2.0，122°超广角，AF，2.5cm微距）"),
                     ("prod_z70u", "6400万像素（潜望主摄，OIS，f/2.48）")],
            "电池": [("prod_z70u", "6150mAh（典型值）/ 80W快充")],
            "充电": [("prod_z70u", "6150mAh（典型值）/ 80W快充")],
            "重量": [("prod_z70u", "重量：约228g")],
            "容量组合": [("prod_z70u", "12GB RAM + 256GB ROM 16GB RAM + 512GB ROM 16GB RAM + 1TGB ROM 24GB RAM + 1TGB ROM")],
            "日期": [("news_z70u", "2024-11-21"), ("news_z70u", "11月25日全渠道正式开售")],
            "价格": [("news_z70u", "12GB+256GB版售价4599元")],
        },
    ),
    # ================= 4. 努比亚 Z70S Ultra 摄影师版 =================
    dict(
        id="nubia-z70s-ultra", name="努比亚 Z70S Ultra 摄影师版", audit="verified_press_price",
        prod_url="https://www.ztedevices.com/cn/product/nubia-z70s-ultra/",
        prod_name="中兴手机官网 努比亚 Z70S Ultra 摄影师版 产品页",
        date_url="https://www.ztedevices.com/cn/news/2025-nubia-ai-dual-flagship-new-product-launch-event/",
        date_name="中兴手机官网新闻稿《AI双旗舰 努比亚Z70S Ultra摄影师版与努比亚平板 Pro发布》（2025-04-28）",
        price_urls=["https://www.ithome.com/0/849/518.htm",
                    "https://www.163.com/dy/article/JU8TAE0M051189P5.html"],
        price_name="IT之家 / 中关村在线（网易号）（口径一致：12GB+256GB 4599 元）",
        type="影像旗舰", bestFor=["拍照视频", "屏幕", "续航"],
        selling="努比亚 Z70S Ultra 摄影师版（6.85 英寸 1.5K 真全面屏 + 骁龙8至尊版 + 35mm 主摄 + 6600mAh）",
        display="6.85 英寸 1.5K AMOLED 柔性直屏（2688×1216）· 144Hz 刷新率 · 屏下摄像",
        chip="骁龙® 8至尊版移动平台（最高主频 4.32GHz）",
        cameraRear="后置三摄：5000 万像素 35mm 主摄（1/1.3 英寸，OIS，f/1.7）+ 5000 万像素 13mm 超广主摄（f/2.0，122° 超广角）+ 6400 万像素潜望主摄（OIS，f/2.48）",
        cameraFront="前置单摄 1600 万像素（f/2.0）",
        battery="6600mAh（典型值）",
        charging="80W 快充",
        weight="约 228 克",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB / 24GB+1TB",
        storageOptions=["12GB+256GB", "16GB+512GB", "16GB+1TB", "24GB+1TB"],
        os="Nebula AIOS",
        dims="164.3 × 77.1 × 8.6mm",
        price=4599, quote="12GB+256GB",
        price_text="发布会口径售价（12GB+256GB 4599元，国补到手价 4099元；16GB+512GB 4999元、16GB+1TB 5599元、24GB+1TB 6299元），非当前售价；官方新闻稿只写国补到手价 4099 元起",
        date_display="2025年4月28日发布并正式开售", launch_month="2025-04",
        price_ev="IT之家 2025-04-28：努比亚发布了 Z70S Ultra 摄影师版手机，售价 4599 元起，国补后 4099 元起；中关村在线（网易号）2025-04-28：12GB+256GB 4599 元（国补到手价 4099 元）、16GB+512GB 4999 元、16GB+1TB 5599 元、24GB+1TB 6299 元。",
        price_src_name="IT之家 / 中关村在线（口径一致：12GB+256GB 4599 元）",
        frags={
            "屏幕": [("prod_z70s", "6.85英寸，1.5K AMOLED 柔性直屏（2688×1216），144Hz刷新率，屏下摄像")],
            "处理器": [("prod_z70s", "骁龙® 8至尊版移动平台，最高主频4.32GHz")],
            "影像": [("prod_z70s", "前置单摄：1600万像素（f/2.0）"),
                     ("prod_z70s", "后置三摄：5000万像素（35mm主摄，1/1.3大底，OIS，f/1.7，1.2微米大像素）+ 5000万像素（13mm超广主摄，f/2.0，122°超广角，AF，2.5cm微距）+ 6400万像素（潜望主摄，OIS，f/2.48）")],
            "电池": [("prod_z70s", "6600mAh（典型值）/ 80W快充")],
            "充电": [("prod_z70s", "6600mAh（典型值）/ 80W快充")],
            "重量": [("prod_z70s", "重量：约228g")],
            "容量组合": [("prod_z70s", "12GB RAM + 256GB ROM 16GB RAM + 512GB ROM 16GB RAM + 1TGB ROM 24GB RAM + 1TGB ROM")],
            "日期": [("news_z70s", "4月28日"), ("news_z70s", "正式开售")],
            "价格": None,
        },
    ),
    # ================= 5. 努比亚 Z80 Ultra =================
    dict(
        id="nubia-z80-ultra", name="努比亚 Z80 Ultra", audit="verified",
        prod_url="https://www.ztedevices.com/cn/product/nubia-z80-ultra/",
        prod_name="中兴手机官网 努比亚 Z80 Ultra 产品页",
        price_url="https://www.zte.com.cn/content/zte-site/www-zte-com-cn/china/about/news/20251022C1.html",
        price_name="中兴官网新闻稿《努比亚Z80 Ultra正式发布 能拍能打 绝世有双》（2025-10-22）",
        type="影像旗舰", bestFor=["拍照视频", "性能游戏", "屏幕"],
        selling="努比亚 Z80 Ultra（6.85 英寸 1.5K 全面屏 + 第五代骁龙8至尊版 + 35mm+18mm 双主摄 + 7200mAh）",
        display="6.85 英寸 1.5K AMOLED 柔性直屏（2688×1216）· 144Hz 刷新率 · 屏下摄像",
        chip="第五代骁龙® 8至尊版移动平台",
        cameraRear="后置三摄：5000 万像素 35mm 人文主摄（1/1.3 英寸，OIS，f/1.7）+ 5000 万像素 18mm 超广主摄（1/1.55 英寸，f/1.8，100° 超广角）+ 6400 万像素潜望长焦主摄（OIS，f/2.48，1/2 英寸）",
        cameraFront="前置单摄 1600 万像素（f/2.0）",
        battery="7200mAh（典型值）",
        charging="90W 有线快充 / 80W 无线快充",
        weight="约 227 克",
        storage="12GB+512GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+512GB", "16GB+512GB", "16GB+1TB"],
        os="星云AIOS 2.0",
        dims="164.5 × 77.2 × 8.6mm",
        price=4999, quote="12GB+512GB",
        price_text="官方上市价（12GB+512GB 4999元；16GB+512GB 5299元、16GB+1TB 5699元；星空典藏版 16GB+512GB 5599元/16GB+1TB 5999元、洛天依限定版 16GB+512GB 5799元），非当前售价",
        date_display="2025年10月22日发布并正式开售", launch_month="2025-10",
        price_ev="中兴官网新闻稿（2025-10-22）：即日起，努比亚Z80 Ultra在中兴商城、京东、天猫、抖音、拼多多等各大渠道正式开售，12GB+512GB版售价4999元，16GB+512GB版售价5299元，16GB+1TB版售价5699元。",
        price_src_name="中兴官网新闻稿（官方价）",
        frags={
            "屏幕": [("prod_z80", "6.85英寸，1.5K AMOLED 柔性直屏（2688×1216），144Hz刷新率，屏下摄像")],
            "处理器": [("prod_z80", "第五代骁龙® 8至尊版移动平台")],
            "影像": [("prod_z80", "前置单摄：1600万像素（f/2.0）"),
                     ("prod_z80", "后置三摄：5000万像素（35mm人文主摄，1/1.3大底，OIS，f/1.7，1.2微米大像素）+ 5000万像素（18mm超广主摄，1/1.55大底，f/1.8，100°超广角，AF，5.5cm微距）+ 6400万像素（潜望长焦主摄，OIS，f/2.48，1/2大底）")],
            "电池": [("prod_z80", "7200mAh（典型值），90W有线快充，80W无线快充")],
            "充电": [("prod_z80", "7200mAh（典型值），90W有线快充，80W无线快充")],
            "重量": [("prod_z80", "重量：约227g")],
            "容量组合": [("prod_z80", "12GB RAM + 512GB ROM 16GB RAM + 512GB ROM 16GB RAM + 1TGB ROM")],
            "日期": [("news_z80", "10月22日"), ("news_z80", "2025-10-22")],
            "价格": [("news_z80", "12GB+512GB版售价4999元")],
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
        press = c["audit"] == "verified_press_price"
        exempt = list(c.get("exempt") or [])
        fa: list[dict] = []
        vals = {
            "屏幕": c["display"], "处理器": c["chip"],
            "影像": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
            "电池": c["battery"], "充电": c["charging"], "重量": c["weight"],
            "容量组合": c["storage"],
        }
        for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
            if fname in exempt:
                fa.append({"field": fname, "value": vals[fname], "valueAtAudit": "官方未列",
                           "status": UNVERIFIED, "sourceUrl": c["prod_url"],
                           "evidenceText": "努比亚官方参数页仅列充电接口类型，未列充电功率。",
                           "note": "官方未列，按可豁免字段处理"})
                continue
            ev = verify_field(c, fname, c["frags"][fname])
            fa.append({"field": fname, "value": vals[fname], "valueAtAudit": vals[fname], "status": VERIFIED,
                       "sourceUrl": c["prod_url"], "evidenceText": ev,
                       "note": "已核（厂商官网原文；快照落盘逐片段校验）"})

        ev = verify_field(c, "日期", c["frags"]["日期"])
        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": c["date_display"],
                   "status": VERIFIED, "sourceUrl": c.get("date_url") or c.get("price_url"), "evidenceText": ev,
                   "note": "已核（厂商官网发布稿/参数页原文）"})
        exemptions = [{"field": "充电", "reason": c["exempt_reason"], "decidedAt": TODAY, "decidedBy": "审计"}] if exempt else []

        if press:
            fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                       "valueAtAudit": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                       "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                       "evidenceText": c["price_ev"],
                       "note": "官方新闻稿只写国补到手价、未列原价；两家媒体一致报道，界面标注「媒体价」"})
            price_short = f"¥{c['price']:,}（{c['quote']}，媒体口径）"
        else:
            ev = verify_field(c, "价格", c["frags"]["价格"])
            fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}，官方建议零售价）",
                       "valueAtAudit": f"¥{c['price']:,}（{c['quote']}，官方建议零售价）",
                       "status": VERIFIED, "sourceUrl": c["price_url"], "evidenceText": ev,
                       "note": "已核（厂商官网新闻稿原文）"})
            price_short = f"¥{c['price']:,}（{c['quote']}，官方价）"

        specs = detail_specs(c, price_short, c["date_display"])
        notes = [
            f"{TODAY} 存量未过审转官方终审：屏幕/处理器/影像/电池/充电/重量/容量组合 按中兴手机官网产品页/参数页原文核验（快照落盘逐片段校验）",
            f"{TODAY} 发布日期与上市价格取自厂商官网新闻稿/{'参数页' if not press else '媒体'}：{c['date_display']}，¥{c['price']:,}（{c['quote']}）",
        ]
        if press:
            notes.append(f"{TODAY} 官方新闻稿只写国补到手价、未列原价，价格取两家媒体一致报道（{'、'.join(c['price_urls'])}），档位 verified_press_price，界面标注「媒体价」")
        if exempt:
            notes.append(f"{TODAY} 充电功率官方参数页与新闻稿均未公布，按可豁免字段登记并写明理由")

        update = {
            "name": c["name"], "type": c["type"],
            "display": c["display"], "chip": c["chip"],
            "camera": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "storage": c["storage"], "os": c["os"],
            "storageOptions": list(c["storageOptions"]),
            "priceCN": c["price"], "priceText": c["price_text"],
            "selling": c["selling"], "bestFor": list(c["bestFor"]),
            "source": c["prod_url"], "sourceName": c["prod_name"],
            "verified": True,
            "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "priceType": "press_reported_launch" if press else "official_launch_msrp",
            "dataNote": f"{TODAY} 存量未过审转官方终审：硬件按厂商官网页面原文逐条核验（快照落盘），"
                        f"官方产品页/新闻稿见 source 与 fieldAudit.sourceUrl。",
            "announcementSource": c["price_urls"][0] if press else c["price_url"],
            "priceSource": c["price_urls"][0] if press else c["price_url"],
            "priceSourceName": c["price_src_name"],
            "quoteTargetStorage": c["quote"],
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": c["audit"],
            "priceAuditStatus": "press_reported" if press else "verified",
            "parameterAuditStatus": "verified",
            "specSource": c["prod_url"], "specSourceName": c["prod_name"],
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa, "fieldExemptions": exemptions,
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        }
        rec.update(update)
        old = list(rec.get("auditNotes") or [])
        rec["auditNotes"] = old + notes
        (DETAIL / f"{c['id']}.json").write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"[OK] {c['id']} {c['name']}：{c['audit']}，¥{c['price']:,}（{c['quote']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
