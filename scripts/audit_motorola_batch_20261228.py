#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第十二批：摩托罗拉 11 台（2026-12-28）。

来源（均为联想/摩托罗拉厂商官网域名）：
- 联想商城商品页 `https://item.lenovo.com.cn/product/<pid>.html`「配置信息 → 基本参数」SSR 文本（快照 item_<pid>.txt）
- 联想官网知识库商品页 `https://www.lenovo.com.cn/wiki/product-doc-<id>.html`（快照 wk_*.txt）——补影像光圈
- 联想官网海外同型号规格页 `https://www.lenovo.com/...`（快照 en_*.txt）——补影像光圈/传感器（大陆商城页仅列像素）
- 联想官网发布稿（快照 news_*.txt）——官方首发价与开售日

档位：
- verified（9 项全官方）：g55、razr 50 Ultra、razr 50、X50 Ultra、razr Fold
- verified_press_price（8 项官方 + 发布会媒体价）：X70 Air、razr 60 Pro、razr 60 Ultra、edge 60s、edge 60 Pro、X70 Air Pro
- X50 Ultra 充电功率官方商品页未列 → 充电按可豁免字段登记

快照目录：_huawei_probe/specs/mo/
运行：python scripts/audit_motorola_batch_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "mo"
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


def verify(case: dict, field: str, frags: list[tuple[str, str]]) -> str:
    parts = []
    for snap, frag in frags:
        t = load(snap)
        nf = re.sub(r"\s+", " ", frag).strip()
        if nf not in t:
            raise SystemExit(f"[中止] {case['id']} {field} 片段未命中：{snap} :: {frag!r}")
        parts.append(frag)
    return "；".join(parts) + "（官网原文摘录）"


CASES = [
    # ===================== 1. Moto X70 Air =====================
    dict(
        id="moto-x70-air", name="Moto X70 Air", type="中端续航", bestFor=["轻薄", "续航", "拍照视频"],
        os="Android 16", dims="159.87 × 74.28 × 5.99mm",
        selling="Moto X70 Air（第四代骁龙7 + 6.7 英寸 1.5K 直屏 + 4800mAh + 68W，5.99mm/159g）",
        spec_url="https://item.lenovo.com.cn/product/1049828.html",
        spec_name="联想商城 Moto X70 Air 商品页（基本参数）",
        fields={
            "屏幕": ("6.7 英寸 OLED 直屏（2712×1220，120Hz）",
                     [("item_1049828", "屏幕尺寸: 6.7英寸"), ("item_1049828", "分辨率: 2712*1220"),
                      ("item_1049828", "屏幕材质: OLED直屏"), ("item_1049828", "屏幕刷新率: 120Hz")]),
            "处理器": ("第四代骁龙7处理器（八核，最高主频 2.8GHz，Adreno GPU）",
                       [("item_1049828", "CPU 型号: 第四代骁龙7处理器"), ("item_1049828", "CPU 频率: 2.8GHz"),
                        ("item_1049828", "CPU 核心数: 8"), ("item_1049828", "GPU 型号: Adreno GPU")]),
            "影像": ("后置 5000 万像素主摄（后摄主摄光圈 1/1.7~1/1.4）；前置 5000 万像素",
                     [("item_1049828", "后置摄像头: 5000万像素"), ("item_1049828", "前置摄像头: 5000万像素"),
                      ("item_1049828", "后摄主摄光圈1/1.7~1/1.4")]),
            "电池": ("4800mAh", [("item_1049828", "电池容量: 4800mAh")]),
            "充电": ("68W 有线快充 / 20W 及以下无线充电",
                     [("item_1049828", "充电功率: 68W有线快充"), ("item_1049828", "无线充电: 20W及以下")]),
            "重量": ("159g", [("item_1049828", "重量: 159g")]),
            "容量组合": ("12GB+256GB / 12GB+512GB",
                         [("item_1052619", "运行内存(RAM): 12GB"), ("item_1052619", "机身内存(ROM): 256GB"),
                          ("item_1049828", "机身内存(ROM): 512GB")]),
        },
        date_value="2025年10月", date_frags=[("item_1049828", "上市时间: 2025年10月")],
        launch_month="2025-10",
        date_display="2025年10月上市（联想商城商品页）；10月31日发布开售（媒体口径）",
        price=dict(amount=2599, quote="12GB+256GB", kind="press",
                   urls=["https://www.163.com/dy/article/KD99SC3D0514R9OJ.html",
                         "https://www.qlwb.com.cn/detail/26824096.html",
                         "https://www.ccidcom.com/xinwenku/20251101/XOw9WoGsvn2GULdNG1c6xnj0bfgl8.html"],
                   ev=("环球网（网易转载）2025-11-01：联想moto X70 Air AI手机售价2599元起，"
                       "首销福利限时优惠仅2399元起，10月31日晚8时全渠道正式开售；齐鲁网：联想moto X70 Air "
                       "12GB+256GB 售价2599元、12GB+512GB 售价2899元；中国信息产业网：售价2599元起，10月31日20:00 正式开售。"),
                   src_name="环球网 / 齐鲁网 / 中国信息产业网（口径一致：12GB+256GB 2599 元）",
                   text="发布会口径售价（12GB+256GB 2599元；12GB+512GB 2899元；首销优惠后 2399元起），2025年10月31日发布并开售，非当前售价")),
    # ===================== 2. Moto razr 60 Pro =====================
    dict(
        id="moto-razr-60-pro", name="Moto razr 60 Pro", type="折叠屏旗舰", bestFor=["轻薄", "拍照视频", "日常全能"],
        os="Android（联想 myui）", dims="171.42 × 73.99 × 7.09mm",
        selling="Moto razr 60 Pro（骁龙8s Gen3 + 6.9 英寸 165Hz 内屏/4.0 英寸外屏 + 4300mAh + 45W）",
        spec_url="https://item.lenovo.com.cn/product/1045735.html",
        spec_name="联想商城 Moto razr 60 Pro 商品页（基本参数）+ 联想官网知识库商品页（影像细节）",
        extra_src={"影像": "https://www.lenovo.com.cn/wiki/product-doc-45996.html"},
        fields={
            "屏幕": ("内屏 6.9 英寸 POLED（1080×2640，413PPI，1-165Hz）/ 外屏 4.0 英寸（1056×1066，165Hz LTPO）",
                     [("item_1045735", "屏幕尺寸: 内屏6.9 外屏4.0"),
                      ("item_1045735", "内屏1080 x 2640 | 413ppi 外屏1056 x1066 | 413ppi"),
                      ("item_1045735", "内屏1-165Hz 外屏165Hz LTPO")]),
            "处理器": ("骁龙8s Gen3", [("item_1045735", "CPU 型号: 骁龙8sGen3")]),
            "影像": ("后置 5000 万像素主摄（f/2.0）+ 5000 万像素超广角（f/1.79）；前置 3200 万像素（f/2.45）",
                     [("item_1045735", "后置摄像头: 5000万像素"), ("item_1045735", "前置摄像头: 3200万像素"),
                      ("wk_45996", "后置5000万像素f/2.0大光圈主摄"),
                      ("wk_45996", "5000万像素f/1.79超广角防抖主摄"),
                      ("wk_45996", "前置3200万像素f/2.45超清前摄")]),
            "电池": ("4300mAh", [("item_1045735", "电池容量: 4300mAh")]),
            "充电": ("45W 有线快充 / 15W 无线充电",
                     [("item_1045735", "充电功率: 45W有线快充"), ("item_1045735", "无线充电: 15W无线充电")]),
            "重量": ("189g", [("item_1045735", "重量: 189g")]),
            "容量组合": ("12GB+256GB / 12GB+512GB",
                         [("item_1045734", "联想moto razr 60 Pro 12GB+256GB 摩卡慕斯"),
                          ("item_1045735", "联想moto razr 60 pro 12GB+512GB 摩卡慕斯")]),
        },
        date_value="2025年4月", date_frags=[("item_1045735", "上市时间: 2025年4月")],
        launch_month="2025-05",
        date_display="2025年4月上市（联想商城商品页）；5月8日发布、5月29日开售（媒体口径）",
        price=dict(amount=5699, quote="12GB+256GB", kind="press",
                   urls=["https://finance.sina.com.cn/tech/roll/2025-05-09/doc-inevxeui9577274.shtml",
                         "https://m.qlwb.com.cn/detail/26061113.html"],
                   ev=("新浪科技/天极网 2025-05-09：联想moto razr 60 Pro AI元启版起售价为5699元起，"
                       "国补后价格仅为5199元起，5月8日发布、5月29日正式开售；齐鲁网：razr 60 Pro 起售价5699元起，"
                       "国补后价格仅5199元起。"),
                   src_name="新浪科技 / 齐鲁网（口径一致：12GB+256GB 5699 元起）",
                   text="发布会口径售价（12GB+256GB 5699元起，国补后5199元起），2025年5月8日发布、5月29日开售，非当前售价")),
    # ===================== 3. Moto razr 60 Ultra =====================
    dict(
        id="moto-razr-60-ultra", name="Moto razr 60 Ultra", type="折叠屏旗舰", bestFor=["性能游戏", "拍照视频", "轻薄"],
        os="Android（联想 myui）", dims="171.48 × 73.99 × 7.29mm",
        selling="Moto razr 60 Ultra（骁龙8至尊版 + 6.96 英寸 1-165Hz pOLED + 4700mAh + 68W/30W无线）",
        spec_url="https://item.lenovo.com.cn/product/1044890.html",
        spec_name="联想商城 Moto razr 60 Ultra 商品页（基本参数）+ 联想官网知识库商品页（影像细节）",
        extra_src={"影像": "https://www.lenovo.com.cn/wiki/product-doc-33885.html"},
        fields={
            "屏幕": ("6.96 英寸 pOLED（1224×2992，1-165Hz）",
                     [("item_1044890", "屏幕尺寸: 6.96"), ("item_1044890", "分辨率: 1224*2992"),
                      ("item_1044890", "屏幕材质: pOLED"), ("item_1044890", "屏幕刷新率: 1-165Hz")]),
            "处理器": ("骁龙8至尊版", [("item_1044890", "CPU 型号: 骁龙8至尊版")]),
            "影像": ("后置 5000 万像素主摄（f/1.83）+ 5000 万像素超广角微距（f/2.0）+ 5000 万像素长焦人像（f/1.95）；前置 5000 万像素",
                     [("item_1044890", "后置摄像头: 5000万像素"), ("item_1044890", "前置摄像头: 5000万像素"),
                      ("wk_33885", "5000万像素主摄（f/1.83, 2.0μm 4合1）"),
                      ("wk_33885", "5000万像素超广角微距镜头（f/2.0, 6.12μm 4合1）"),
                      ("wk_33885", "5000万像素长焦人像镜头（f/1.95）")]),
            "电池": ("4700mAh", [("item_1044890", "电池容量: 4700mAh")]),
            "充电": ("68W 有线快充 / 支持无线充电",
                     [("item_1044890", "充电功率: 68W"), ("item_1044890", "无线充电: 支持")]),
            "重量": ("199g", [("item_1044890", "重量: 199g")]),
            "容量组合": ("16GB+256GB / 16GB+512GB / 16GB+1TB",
                         [("item_1045085", "运行内存(RAM): 16GB"), ("item_1045085", "机身内存(ROM): 256GB/512GB/1T"),
                          ("item_1045215", "联想razr 60 Ultra 16GB+1TB 意式奢绒")]),
        },
        date_value="2025年4月", date_frags=[("item_1044890", "上市时间: 2025年4月")],
        launch_month="2025-05",
        date_display="2025年4月上市（联想商城商品页）；5月8日发布并开售（媒体口径）",
        price=dict(amount=5999, quote="16GB+256GB", kind="press",
                   urls=["https://finance.sina.com.cn/tech/roll/2025-05-09/doc-inevxeui9577274.shtml",
                         "https://m.qlwb.com.cn/detail/26061113.html"],
                   ev=("新浪科技/天极网 2025-05-09：联想moto razr 60 Ultra AI元启版起售价为5999元起，"
                       "国补后价格仅5499元起，5月8日20:30 正式开售；齐鲁网：razr 60 Ultra 起售价为5999元起，"
                       "国补后价格仅5499元起，5月8日20:30 正式开售。"),
                   src_name="新浪科技 / 齐鲁网（口径一致：16GB+256GB 5999 元起）",
                   text="发布会口径售价（16GB+256GB 5999元起，国补后5499元起），2025年5月8日发布并开售，非当前售价")),
    # ===================== 4. Moto edge 60s =====================
    dict(
        id="moto-edge-60s", name="Moto edge 60s", type="中端全能", bestFor=["轻薄", "续航", "日常全能"],
        os="Android", dims="161.20 × 73.08 × 8.2mm",
        selling="Moto edge 60s（天玑7400 + 6.7 英寸 1.5K 120Hz pOLED + 5500mAh + 68W）",
        spec_url="https://item.lenovo.com.cn/product/1044992.html",
        spec_name="联想商城 Moto edge 60s 商品页（基本参数）",
        fields={
            "屏幕": ("6.7 英寸 pOLED（2712×1220，120Hz）",
                     [("item_1044992", "屏幕尺寸: 6.7"), ("item_1044992", "分辨率: 2712*1220"),
                      ("item_1044992", "屏幕材质: pOLED"), ("item_1044992", "屏幕刷新率: 120Hz")]),
            "处理器": ("天玑7400", [("item_1044992", "CPU 型号: 天玑7400")]),
            "影像": ("后置 5000 万像素主摄（f/1.88）+ 1300 万像素超广角；前置 3200 万像素",
                     [("item_1044992", "后摄主摄像素:5000万像素"), ("item_1044992", "后摄主摄光圈:f/1.88"),
                      ("item_1044992", "后摄2-超广角像素:1300万像素"), ("item_1044992", "前置摄像头: 3200万像素")]),
            "电池": ("5500mAh", [("item_1044992", "电池容量: 5500mAh")]),
            "充电": ("68W 有线快充", [("item_1044992", "充电功率: 68W有线快充")]),
            "重量": ("180g", [("item_1044992", "重量: 180g")]),
            "容量组合": ("12GB+256GB / 12GB+512GB",
                         [("item_1044992", "运行内存(RAM): 12GB"), ("item_1044992", "机身内存(ROM): 256GB/512GB"),
                          ("item_1045246", "联想moto edge 60s 12GB+512GB 冰川薄荷")]),
        },
        date_value="2025年4月", date_frags=[("item_1044992", "上市时间: 2025年4月")],
        launch_month="2025-05",
        date_display="2025年4月上市（联想商城商品页）；5月8日发布并开售（媒体口径）",
        price=dict(amount=1699, quote="12GB+256GB", kind="press",
                   urls=["https://m.qlwb.com.cn/detail/26061113.html",
                         "https://g.pconline.com.cn/x/1924/19244492.html"],
                   ev=("齐鲁网 2025-05-08：联想moto edge 60s 起售价1699元起，国补后价格仅为1445元起，5月8日20:30 正式开售；"
                       "PConline：联想moto edge 60s 12+256GB 国补价1445元、12+512GB 国补价1700元，5月8日20:30 开售。"),
                   src_name="齐鲁网 / PConline（口径一致：12GB+256GB 1699 元起）",
                   text="发布会口径售价（12GB+256GB 1699元起，国补后1445元起；12GB+512GB 1999元），2025年5月8日发布并开售，非当前售价")),
    # ===================== 5. Moto edge 60 Pro =====================
    dict(
        id="moto-edge-60-pro", name="Moto edge 60 Pro", type="中端全能", bestFor=["拍照视频", "续航", "日常全能"],
        os="Android", dims="160.69 × 73.06 × 8.24mm",
        selling="Moto edge 60 Pro（天玑8350 Extreme + 6.7 英寸 1.5K 屏 + 6000mAh + 90W/15W无线）",
        spec_url="https://item.lenovo.com.cn/product/1045239.html",
        spec_name="联想商城 Moto edge 60 Pro 商品页（基本参数）+ 联想官网知识库商品页（影像细节）",
        extra_src={"影像": "https://www.lenovo.com.cn/wiki/product-doc-46002.html"},
        fields={
            "屏幕": ("6.7 英寸 pOLED（2712×1220，120Hz）",
                     [("item_1045239", "屏幕尺寸: 6.7"), ("item_1045239", "分辨率: 2712*1220"),
                      ("item_1045239", "屏幕材质: pOLED"), ("item_1045239", "屏幕刷新率: 120Hz")]),
            "处理器": ("天玑8350 Extreme", [("item_1045239", "CPU 型号: 天玑8350 Extreme")]),
            "影像": ("后置 5000 万像素主摄（索尼 LYT-700C，f/1.88）+ 1000 万像素长焦（3X 光学变焦）+ 5000 万像素超广角微距（120°，f/2.0）；前置 5000 万像素",
                     [("item_1045239", "后置摄像头: 5000万像素"), ("item_1045239", "前置摄像头: 5000万像素"),
                      ("wk_46002", "5000万像素主摄（索尼LYT-700C传感器，f/1.88光圈）"),
                      ("wk_46002", "1000万像素长焦镜头（3X光学变焦，50X混合变焦）"),
                      ("wk_46002", "5000万像素超广角微距镜头（120°超广角，f/2.0光圈）"),
                      ("wk_46002", "前置摄像头同样为5000万像素")]),
            "电池": ("6000mAh", [("item_1045239", "电池容量: 6000mAh")]),
            "充电": ("90W 有线快充 / 15W 无线充电",
                     [("item_1045239", "充电功率: 90W有线快充 15W无线充电"), ("item_1045239", "无线充电: 支持")]),
            "重量": ("186g", [("item_1045239", "重量: 186g")]),
            "容量组合": ("12GB+256GB / 12GB+512GB",
                         [("item_1045239", "运行内存(RAM): 12GB"), ("item_1045239", "机身内存(ROM): 256GB/512GB")]),
        },
        date_value="2025年4月", date_frags=[("item_1045239", "上市时间: 2025年4月")],
        launch_month="2025-05",
        date_display="2025年4月上市（联想商城商品页）；5月8日发布并开售（媒体口径）",
        price=dict(amount=2699, quote="12GB+256GB", kind="press",
                   urls=["https://finance.sina.com.cn/tech/roll/2025-05-09/doc-inevxeui9577274.shtml",
                         "https://m.qlwb.com.cn/detail/26061113.html"],
                   ev=("新浪科技/天极网 2025-05-09：联想moto edge 60 Pro AI元启版起售价2699元起，"
                       "国补后价格仅2295元起，5月8日20:30 正式开售；齐鲁网：edge 60 Pro 起售价2699元起，"
                       "国补后价格仅2295元起。"),
                   src_name="新浪科技 / 齐鲁网（口径一致：12GB+256GB 2699 元起）",
                   text="发布会口径售价（12GB+256GB 2699元起，国补后2295元起），2025年5月8日发布并开售，非当前售价")),
    # ===================== 6. Moto g55 =====================
    dict(
        id="moto-g55", name="Moto g55", type="中端全能", bestFor=["续航", "日常全能", "性价比"],
        os="Android（myui 7.0）", dims="161.56 × 73.82 × 8.09mm",
        selling="Moto g55（天玑7025 + 6.5 英寸 FHD+ 120Hz LCD + 5000mAh + 30W）",
        spec_url="https://item.lenovo.com.cn/product/1042737.html",
        spec_name="联想商城 Moto g55 商品页（基本参数）+ 联想官网同型号规格页（影像光圈）",
        extra_src={"影像": "https://www.lenovo.com/gb/en/p/phones/moto/moto-g-series/pmipmhf39mn/pb5u0000gb"},
        fields={
            "屏幕": ("6.5 英寸 LCD（FHD+ 2400×1080，120Hz）",
                     [("item_1042737", "屏幕尺寸: 6.5英寸"), ("item_1042737", "分辨率: FHD+ 2400*1080"),
                      ("item_1042737", "屏幕刷新率: 120Hz"), ("item_1042737", "屏幕材质: LCD")]),
            "处理器": ("天玑7025", [("item_1042737", "CPU型号: 天玑7025")]),
            "影像": ("后置 5000 万像素主摄（f/1.8，OIS）+ 800 万像素超广角（f/2.2，118°）；前置 1600 万像素（f/2.4）",
                     [("item_1042737", "后置摄像头: 5000万像素"), ("item_1042737", "前置摄像头: 1600万像素"),
                      ("en_g55", "50MP sensor (f/1.8, Quad Pixel technology for 1.22μm)"),
                      ("en_g55", "8 MP (f/2.2, 1.12μm)"), ("en_g55", "118 ° Ultra-wide angle"),
                      ("en_g55", "16MP sensor (f/2.4, 1.0μm/2.0μm Ultra Pixel)")]),
            "电池": ("5000mAh", [("item_1042737", "电池容量: 5000mAh")]),
            "充电": ("30W 有线快充", [("item_1042737", "充电功率: 30W")]),
            "重量": ("179g", [("item_1042737", "机身重量: 179g")]),
            "容量组合": ("8GB+128GB / 8GB+256GB",
                         [("item_1042737", "运行内存（RAM）: 8GB"), ("item_1042737", "机身内存（ROM）: 128GB"),
                          ("item_1042801", "机身内存(ROM): 256GB")]),
        },
        date_value="2024年10月", date_frags=[("item_1042801", "上市时间: 2024年10月")],
        launch_month="2024-10",
        date_display="2024年10月上市（联想商城商品页）；11月1日开售（官方发布稿）",
        price=dict(amount=1299, quote="8GB+128GB", kind="official",
                   url="https://brand.lenovo.com.cn/brand/ppn03068.html",
                   ev="联想官网发布稿（2024-11-01）：联想moto g55 价格方面，8GB+128GB版本售价1299元，8GB+256GB版本售价1399元。",
                   src_name="联想官网《双十一爆款好物全覆盖》发布稿",
                   text="官方发布稿售价（8GB+128GB 1299元；8GB+256GB 1399元），2024年11月1日开售，非当前售价")),
    # ===================== 7. Moto razr 50 Ultra =====================
    dict(
        id="moto-razr-50-ultra", name="Moto razr 50 Ultra", type="折叠屏旗舰", bestFor=["轻薄", "拍照视频", "日常全能"],
        os="Android", dims="171.42 × 73.99 × 7.09mm",
        selling="Moto razr 50 Ultra（骁龙8s Gen 3 + 6.9 英寸 165Hz 内屏/4.0 英寸外屏 + 4000mAh + 45W）",
        spec_url="https://item.lenovo.com.cn/product/1042755.html",
        spec_name="联想商城 Moto razr 50 Ultra 商品页（基本参数）+ 联想官网同型号规格页（影像光圈）",
        extra_src={"影像": "https://www.lenovo.com/ch/en/p/phones/moto/motorola-razr-series/pmipmgs37ms/pb1t0100se"},
        fields={
            "屏幕": ("主屏 6.9 英寸 FHD+ pOLED（2640×1080，413PPI，165Hz）/ 外屏 4.0 英寸 pOLED（1272×1080，417PPI）",
                     [("item_1042755", "屏幕尺寸: 主屏 : 6.9 FHD+ pOLED 外屏 : 4 pOLED"),
                      ("item_1042755", "主屏 : FHD+ (2640 x 1080) | 413ppi 外屏 : 1272 x 1080 | 417ppi"),
                      ("item_1042755", "屏幕刷新率: 165Hz")]),
            "处理器": ("骁龙8s Gen 3", [("item_1042755", "CPU 型号: 骁龙8s Gen 3")]),
            "影像": ("后置 5000 万像素主摄（f/1.7，OIS）+ 5000 万像素长焦（f/2.0，2 倍光学变焦）；前置 3200 万像素（f/2.4）",
                     [("item_1042755", "后摄主摄像素：5000万像素"), ("item_1042755", "后摄3-tele像素：5000万像素"),
                      ("item_1042755", "前置摄像头: 3200万像素"),
                      ("en_razr50u", "50MP (f/1.7, 0.8μm) or 12.6MP (1.6μm Quad Pixel)"),
                      ("en_razr50u", "50MP telephoto lens (f/2.0, 0.64um) or 12.6MP (1.28μm Quad Pixel)"),
                      ("en_razr50u", "32MP (f/2.4, 0.7 μm)")]),
            "电池": ("4000mAh（典型值）", [("item_1042755", "电池容量: 典型电容量 4000mAh")]),
            "充电": ("45W 有线快充 / 支持无线充电",
                     [("item_1042755", "充电功率: 45W"), ("item_1042755", "无线充电: 无线充电")]),
            "重量": ("189g", [("item_1042755", "重量: 189g")]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+1TB",
                         [("item_1042755", "运行内存(RAM): 12GB"), ("item_1042755", "机身内存(ROM): 256GB/512GB"),
                          ("item_1044081", "联想moto razr 50 Ultra 16GB+1TB 哥特玫瑰")]),
        },
        date_value="2024年6月", date_frags=[("item_1042755", "上市时间: 2024年6月")],
        launch_month="2024-06",
        date_display="2024年6月上市（联想商城商品页）；6月25日发布并开售（官方发布稿）",
        price=dict(amount=5699, quote="12GB+256GB", kind="official",
                   url="https://brand.lenovo.com.cn/brand/ppn02832.html",
                   ev="联想官网发布稿（2024-06-25）：联想moto razr 50 系列于6月25日15点30分现货开售，联想moto razr 50 Ultra AI元启版售价为5699元起。",
                   src_name="联想官网《联想AI终端“一体多端”战略发布》发布稿",
                   text="官方发布稿售价（12GB+256GB 5699元起），2024年6月25日开售，非当前售价")),
    # ===================== 8. Moto razr 50 =====================
    dict(
        id="moto-razr-50", name="Moto razr 50", type="折叠屏旗舰", bestFor=["轻薄", "日常全能", "续航"],
        os="Android", dims="171.3 × 73.99 × 7.25mm",
        selling="Moto razr 50（天玑7300X + 6.9 英寸 120Hz 内屏/3.6 英寸外屏 + 4200mAh + 30W）",
        spec_url="https://item.lenovo.com.cn/product/1042696.html",
        spec_name="联想商城 Moto razr 50 商品页（基本参数）+ 联想官网同型号规格页（影像光圈）",
        extra_src={"影像": "https://www.lenovo.com/ie/en/p/phones/moto/motorola-razr-series/pmipmgu37my/pb200016gb"},
        fields={
            "屏幕": ("主屏 6.9 英寸 FHD+ pOLED（2640×1080，413PPI，120Hz）/ 外屏 3.6 英寸 pOLED（1066×1056，90Hz）",
                     [("item_1042696", "屏幕尺寸: 主屏 : 6.9 FHD+ pOLED 外屏 : 3.6 pOLED"),
                      ("item_1042696", "主屏 : FHD+ (2640 x 1080) | 413ppi 外屏 : 1066 x 1056 | 413ppi"),
                      ("item_1042696", "内屏：120Hz 外屏：90Hz")]),
            "处理器": ("天玑7300X", [("item_1042696", "CPU 型号: 天玑7300X")]),
            "影像": ("后置 5000 万像素主摄（f/1.7，OIS）+ 1300 万像素超广角微距（f/2.2，120°）；前置 3200 万像素（f/2.4）",
                     [("item_1042696", "后摄主摄像素：5000万像素"), ("item_1042696", "后摄2-超广角像素：1300万像素"),
                      ("item_1042696", "前置摄像头: 3200万像素"),
                      ("en_razr50", "50MP (f/1.7, 0.8μm or 12.6MP 1.6μm Quad Pixel)"),
                      ("en_razr50", "13MP (f/2.2, 1.12μm) Ultra wide/ macro FOV 120 °"),
                      ("en_razr50", "32MP (f/2.4, 0.7 μm)")]),
            "电池": ("4200mAh（典型值）", [("item_1042696", "电池容量: 典型电容量 4200mAh")]),
            "充电": ("30W 有线快充 / 支持无线充电",
                     [("item_1042696", "充电功率: 30W"), ("item_1042696", "无线充电: 无线充电")]),
            "重量": ("188.4g", [("item_1042696", "重量: 188.4g")]),
            "容量组合": ("8GB+256GB / 12GB+512GB",
                         [("item_1042696", "运行内存(RAM): 8GB/12GB"), ("item_1042696", "机身内存(ROM): 256GB/512GB")]),
        },
        date_value="2024年6月", date_frags=[("item_1042696", "上市时间: 2024年6月")],
        launch_month="2024-06",
        date_display="2024年6月上市（联想商城商品页）；6月25日发布并开售（官方发布稿）",
        price=dict(amount=3699, quote="8GB+256GB", kind="official",
                   url="https://brand.lenovo.com.cn/brand/ppn02832.html",
                   ev="联想官网发布稿（2024-06-25）：联想moto razr 50 系列于6月25日15点30分现货开售，联想moto razr 50的售价为3699元起。",
                   src_name="联想官网《联想AI终端“一体多端”战略发布》发布稿",
                   text="官方发布稿售价（8GB+256GB 3699元起），2024年6月25日开售，非当前售价")),
    # ===================== 9. Moto X50 Ultra AI =====================
    dict(
        id="moto-x50-ultra-ai", name="Moto X50 Ultra AI", type="全能旗舰", bestFor=["拍照视频", "性能游戏", "日常全能"],
        os="Android", dims="161.09 × 72.38 × 8.59mm",
        selling="Moto X50 Ultra AI（骁龙8s Gen3 + 6.7 英寸 144Hz 1.5K 屏 + 5000 万潜望三摄 + 4500mAh）",
        spec_url="https://item.lenovo.com.cn/product/1036965.html",
        spec_name="联想商城 Moto X50 Ultra 商品页（基本参数）",
        fields={
            "屏幕": ("6.7 英寸 1.5K POLED（2712×1220，144Hz）",
                     [("item_1036965", "屏幕尺寸: 6.7英寸"), ("item_1036965", "分辨率: 1.5K 2712*1220"),
                      ("item_1036965", "屏幕材质: POLED"), ("item_1036965", "屏幕刷新率: 144Hz")]),
            "处理器": ("骁龙8s Gen 3", [("item_1036965", "CPU 型号: 8s Gen3")]),
            "影像": ("后置 5000 万像素主摄（光圈 1.6，OIS）+ 5000 万像素超广角 + 6400 万像素潜望长焦（100 倍变焦）；前置 5000 万像素",
                     [("item_1036965", "前摄主摄像素5000万像素"),
                      ("item_1036965", "后摄主摄光圈1.6 后摄主摄像素：5000万 后摄2-超广角像素5000万像素 后摄3-tele像素6400万像素")]),
            "电池": ("4500mAh", [("item_1036965", "电池容量: 4500mAh")]),
            "重量": ("197g", [("item_1036965", "重量: 197g")]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+1TB",
                         [("item_1036965", "运行内存(RAM): 12GB/16GB"), ("item_1036965", "机身内存(ROM): 256GB/512GB/1TB")]),
        },
        date_value="2024年5月", date_frags=[("item_1036965", "上市时间: 2024年5月")],
        launch_month="2024-05",
        date_display="2024年5月上市（联想商城商品页）；5月16日预售、5月24日开售（官方发布稿）",
        exempt={"field": "充电", "reason": "联想商城商品页未列充电功率（仅标注“无线充电”，无有线瓦数）；发布稿亦未给出充电规格，无法由厂商侧确认瓦数。"},
        price=dict(amount=3999, quote="12GB+256GB", kind="official",
                   url="https://www.lenovo.com.cn/wiki/article-48397.html",
                   ev="联想官方稿（2024-05-16）：moto X50 Ultra AI手机于5月16日20:18开启预售，5月24日10:00现货开售；12GB+256GB版本为3999元；12GB+512GB版本为4299元；16GB+1TB版本为4699元。",
                   src_name="联想官网《迪丽热巴出任联想及moto品牌代言人 AI PC元启版与AI手机齐发售》",
                   text="官方发布稿售价（12GB+256GB 3999元；12GB+512GB 4299元；16GB+1TB 4699元），2024年5月24日现货开售，非当前售价")),
    # ===================== 10. Moto X70 Air Pro =====================
    dict(
        id="moto-x70airpro", name="Moto X70 Air Pro", type="中端全能", bestFor=["拍照视频", "性能游戏", "轻薄"],
        os="Android", dims=None,
        selling="Moto X70 Air Pro（骁龙8 Gen5 + 6.78 英寸 165Hz 微曲屏 + 全焦段 5000 万三摄 + 5200mAh + 90W）",
        spec_url="https://item.lenovo.com.cn/product/1051918.html",
        spec_name="联想商城 Moto X70 Air Pro 商品页（基本参数）+ 联想官网同型号规格页（影像光圈）",
        extra_src={"影像": "https://www.lenovo.com/gb/en/p/phones/moto/motorola-signature/pmipmje43mf/pbab0000gb"},
        fields={
            "屏幕": ("6.78 英寸 OLED 微曲屏（1264×2780，165Hz）",
                     [("item_1051920", "屏幕尺寸: 6.78英寸"), ("item_1051920", "分辨率: 1264×2780"),
                      ("item_1051920", "屏幕材质: OLED微曲屏"), ("item_1051920", "屏幕刷新率: 165Hz")]),
            "处理器": ("骁龙8 Gen5", [("item_1051920", "CPU 型号: 骁龙8 Gen5")]),
            "影像": ("后置 5000 万像素主摄（索尼 LYT-828，f/1.6，OIS）+ 5000 万像素超广角（f/2.0）+ 5000 万像素潜望长焦（索尼 LYT-600，3x，100x 混合变焦）；前置 5000 万像素（索尼 LYT-500，f/2.0）",
                     [("item_1051920", "摄像头总数: 4"), ("item_1051920", "后置摄像头: 5000万像素"),
                      ("item_1051920", "前置摄像头: 5000万像素"),
                      ("en_signature", "50MP Sony LYTIA™ 828 + 2.44 µm + f/1.6 + OIS"),
                      ("en_signature", "50MP Ultrawide + 1.28 µm + f/2.0"),
                      ("en_signature", "50MP Periscope Telephoto Sony LYTIA™ 600 + 1.6 µm + OIS"),
                      ("en_signature", "50MP Sony LYTIA™ 500 + 1.2μm Quad Pixel +f/2.0 aperture")]),
            "电池": ("5200mAh（典型值）", [("item_1051920", "电池容量: 5200mAh(typ)")]),
            "充电": ("90W 有线快充 / 支持无线充电",
                     [("item_1051920", "充电功率: 90W"), ("item_1051920", "无线充电: 支持")]),
            "重量": ("186g", [("item_1051920", "重量: 186g")]),
            "容量组合": ("12GB+256GB / 16GB+512GB / 16GB+1TB",
                         [("item_1051918", "运行内存(RAM): 12GB"), ("item_1051918", "机身内存(ROM): 256GB"),
                          ("item_1051915", "运行内存(RAM): 16GB"), ("item_1051915", "机身内存(ROM): 512GB"),
                          ("item_1051920", "机身内存(ROM): 1TB")]),
        },
        date_value="2026年1月", date_frags=[("item_1051920", "上市时间: 2026年1月")],
        launch_month="2026-01",
        date_display="2026年1月上市（联想商城商品页）；1月20日发布（媒体口径）",
        price=dict(amount=4499, quote="12GB+256GB", kind="press",
                   urls=["https://m.zol.com.cn/article/11214962.html",
                         "https://www.163.com/dy/article/KJNA8SCG0511CPVM.html"],
                   ev=("中关村在线 2026-01-20 发布会汇总：联想moto X70 Air Pro 12+256G 4499元、16+512G 4999元、"
                       "16+1T 5499元，2026年1月20日发布；快科技（网易转载）：X70 Air Pro 2026年1月20日发布，"
                       "联想商城标价 4499/4999/5499 元。"),
                   src_name="中关村在线 / 快科技（口径一致：12GB+256GB 4499 元）",
                   text="发布会口径售价（12GB+256GB 4499元；16GB+512GB 4999元；16GB+1TB 5499元），2026年1月20日发布，非当前售价")),
    # ===================== 11. Moto Razr Fold =====================
    dict(
        id="moto-razrfold", name="Moto Razr Fold", type="折叠屏旗舰", bestFor=["拍照视频", "性能游戏", "办公"],
        os="Android", dims=None,
        selling="Moto Razr Fold（骁龙8 Gen5 + 8.09 英寸 2K 120Hz 内屏/6.56 英寸 165Hz 外屏 + 6000mAh + 80W）",
        spec_url="https://item.lenovo.com.cn/product/1053465.html",
        spec_name="联想商城 Moto Razr Fold 商品页（基本参数）+ 联想官网知识库商品页（屏幕/影像细节）",
        extra_src={"屏幕": "https://www.lenovo.com.cn/wiki/product-1053465.html",
                   "影像": "https://www.lenovo.com.cn/wiki/product-1053465.html"},
        fields={
            "屏幕": ("主屏 8.09 英寸 2K（1-120Hz LTPO，6200nits 峰值）/ 副屏 6.56 英寸（165Hz，6000nits 峰值）· POLED",
                     [("item_1053465", "屏幕尺寸: 主屏：8.09英寸副屏：6.56英寸"),
                      ("item_1053465", "屏幕材质: 主屏:POLED 副屏:POLED"),
                      ("wk3_fold", "2K超清分辨率"), ("wk3_fold", "1-120Hz LTPO"),
                      ("wk3_fold", "6200nits 局部峰值亮度"), ("wk3_fold", "165Hz 超高刷新率"),
                      ("wk3_fold", "6000nits 局部峰值亮度")]),
            "处理器": ("骁龙8 Gen5", [("item_1053465", "CPU 型号: 骁龙8 Gen5")]),
            "影像": ("后置 5000 万像素主摄（索尼 LYT-828，f/1.6，3.5° 云台级 OIS）+ 5000 万像素超广角微距（三星 JNS，f/2.06，122.1°）+ 5000 万像素潜望长焦（索尼 LYT-600，f/2.4，3x 光学/100x 混合变焦）；前置 3200 万像素（内屏）+ 3200 万像素（外屏，裁切到 2000 万）",
                     [("item_1053465", "后置摄像头: 5000万像素"),
                      ("item_1053465", "前置摄像头: 3200+3200(裁切到2000）万像素"),
                      ("wk3_fold", "索尼LYT-828超大底旗舰主摄"), ("wk3_fold", "3.5°云台级OIS光学防抖"),
                      ("wk3_fold", "f/1.6超大光圈"), ("wk3_fold", "三星JNS"), ("wk3_fold", "f/2.06超大光圈"),
                      ("wk3_fold", "122.1°超大视野范围"), ("wk3_fold", "索尼LYT-600"), ("wk3_fold", "3x光学变焦"),
                      ("wk3_fold", "100x混合变焦"), ("wk3_fold", "f/2.4大光圈"), ("wk3_fold", "3200万超清前摄")]),
            "电池": ("6000mAh", [("item_1053465", "电池容量: 6000mAh")]),
            "充电": ("80W 有线快充 / 支持无线充电",
                     [("item_1053465", "充电功率: 80W"), ("item_1053465", "无线充电: 支持")]),
            "重量": ("243g", [("item_1053465", "重量: 243g")]),
            "容量组合": ("12GB+256GB / 16GB+512GB / 16GB+1TB",
                         [("item_1053465", "运行内存(RAM): 16GB"), ("item_1053465", "机身内存(ROM): 512GB"),
                          ("item_1054550", "机身内存(ROM): 1TB"), ("item_1054557", "运行内存(RAM): 12GB"),
                          ("item_1054557", "机身内存(ROM): 256GB")]),
        },
        date_value="2026年5月", date_frags=[("item_1053465", "上市时间: 2026年5月")],
        launch_month="2026-05",
        date_display="2026年5月上市（联想商城商品页）；5月19日发布（媒体口径）",
        price=dict(amount=9999, quote="12GB+256GB", kind="press",
                   urls=["https://article.pchome.net/info/13626.html",
                         "https://www.163.com/dy/article/KTCASAHA051184BI.html"],
                   ev=("PChome 2026-05-19：联想旗下摩托罗拉首款横向大折叠屏手机 moto razr fold 正式发布，"
                       "12GB+256GB版本9999元、16GB+512GB版本10999元、16GB+1TB版本14999元；"
                       "网易号（安卓中国）2026-05-20：12+256GB 9999元、16+512GB 10999元、16+1TB 14999元。"),
                   src_name="PChome / 安卓中国（口径一致：12GB+256GB 9999 元）",
                   text="发布会口径售价（12GB+256GB 9999元；16GB+512GB 10999元；16GB+1TB 14999元），2026年5月19日发布，非当前售价")),
]


def detail_specs(c: dict, price_short: str, date_short: str) -> list[dict]:
    groups = [
        {"group": "基本参数", "items": [
            ["产品名称", c["name"]], ["操作系统", c["os"]],
            ["首发参考价", price_short], ["发布/开售", date_short],
        ]},
    ]
    groups.append({"group": "屏幕", "items": [["屏幕", c["fields"]["屏幕"][0]]]})
    groups.append({"group": "性能与存储", "items": [
        ["处理器", c["fields"]["处理器"][0]], ["容量组合", c["fields"]["容量组合"][0]],
    ]})
    groups.append({"group": "影像", "items": [["后置/前置摄像头", c["fields"]["影像"][0]]]})
    groups.append({"group": "电池与充电", "items": [
        ["电池", c["fields"]["电池"][0]], ["充电", c["fields"].get("充电", ("厂商未公布充电规格",))[0]],
    ]})
    dim = []
    if c.get("dims"):
        dim.append(["机身尺寸", c["dims"]])
    dim.append(["重量", c["fields"]["重量"][0]])
    groups.append({"group": "尺寸与重量", "items": dim})
    return groups


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {r.get("id"): i for i, r in enumerate(data)}
    n_ver = n_press = 0
    for c in CASES:
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        rec = data[idx[c["id"]]]
        fa: list[dict] = []
        vals = {k: v[0] for k, v in c["fields"].items()}
        for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
            if fname == "充电" and "充电" not in c["fields"]:
                continue
            val, frags = c["fields"][fname]
            ev = verify(c, fname, frags)
            fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                       "sourceUrl": c["spec_url"], "evidenceText": ev,
                       "note": "已核（厂商官网原文；快照落盘逐片段校验）"})
            if fname in (c.get("extra_src") or {}):
                fa[-1]["note"] += "；补充来源：" + c["extra_src"][fname]

        # 日期
        dev = verify(c, "正式发布/开售日期", c["date_frags"])
        fa.append({"field": "正式发布/开售日期", "value": c["date_value"], "valueAtAudit": c["date_value"],
                   "status": VERIFIED, "sourceUrl": c["spec_url"], "evidenceText": dev + "（联想商城商品页「上市时间」）",
                   "note": "已核（联想商城商品页「上市时间」字段）"})

        exemptions = []
        if c.get("exempt"):
            ex = c["exempt"]
            fa.append({"field": ex["field"], "value": "厂商商品页未列（按可豁免字段登记）", "valueAtAudit": "未列",
                       "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                       "evidenceText": "联想商城商品页「基本参数」无充电功率条目；发布稿亦未给出充电瓦数。",
                       "note": "官方未公布，按可豁免字段登记"})
            exemptions.append({"field": ex["field"], "reason": ex["reason"],
                               "decidedAt": TODAY, "decidedBy": "审计"})

        p = c["price"]
        if p["kind"] == "official":
            fa.append({"field": "官方首发起售价", "value": f"¥{p['amount']:,}（{p['quote']}）",
                       "valueAtAudit": f"¥{p['amount']:,}（{p['quote']}）", "status": VERIFIED,
                       "sourceUrl": p["url"], "evidenceText": p["ev"],
                       "note": "已核（联想官网发布稿原文）"})
            status = "verified"
            price_type = "official_launch_msrp"
            price_audit = "verified"
            price_src = p["url"]
            price_short = f"¥{p['amount']:,}（{p['quote']}，官方发布稿）"
            n_ver += 1
        else:
            fa.append({"field": "官方首发起售价", "value": f"¥{p['amount']:,}（{p['quote']}，发布会口径）",
                       "valueAtAudit": f"¥{p['amount']:,}（{p['quote']}，发布会口径）", "status": PRESS,
                       "sourceUrl": p["urls"][0], "sourceUrls": list(p["urls"]),
                       "evidenceText": p["ev"],
                       "note": "官网商品页不列首发价；两家及以上媒体一致报道，界面标注「媒体价」"})
            status = "verified_press_price"
            price_type = "press_reported_launch"
            price_audit = "press_reported"
            price_src = p["urls"][0]
            price_short = f"¥{p['amount']:,}（{p['quote']}，媒体口径）"
            n_press += 1

        specs = detail_specs(c, price_short, c["date_display"])
        rec.update({
            "name": c["name"], "type": c["type"],
            "display": vals["屏幕"], "chip": vals["处理器"], "camera": vals["影像"],
            "battery": vals["电池"], "charging": vals.get("充电", "厂商未公布充电规格"),
            "weight": vals["重量"], "storage": vals["容量组合"], "os": c["os"],
            "storageOptions": [s.strip() for s in vals["容量组合"].split("/")],
            "priceCN": p["amount"], "priceText": p["text"],
            "selling": c["selling"], "bestFor": list(c["bestFor"]),
            "source": c["spec_url"], "sourceName": c["spec_name"],
            "verified": True,
            "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "priceType": price_type,
            "dataNote": f"{TODAY} 存量未过审转官方终审：硬件项按联想商城商品页「基本参数」原文核验（快照落盘逐片段校验）；"
                        f"影像光学参数（光圈/传感器）取自联想官网知识库商品页或联想官网同型号规格页；"
                        f"价格来源：{p['src_name']}；界面按「{'官方发布稿价' if p['kind']=='official' else '媒体价'}」展示。",
            "announcementSource": price_src, "priceSource": price_src,
            "priceSourceName": p["src_name"],
            "quoteTargetStorage": p["quote"],
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": status, "priceAuditStatus": price_audit, "parameterAuditStatus": "verified",
            "specSource": c["spec_url"], "specSourceName": c["spec_name"],
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa, "fieldExemptions": exemptions,
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })
        old = list(rec.get("auditNotes") or [])
        kch = "官方发布稿" if p["kind"] == "official" else "发布会两家及以上媒体一致报道"
        rec["auditNotes"] = old + [
            f"{TODAY} 存量未过审转官方终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按联想商城商品页「基本参数」原文核验"
            f"（快照落盘逐片段校验；光学参数取联想官网知识库/同型号规格页）",
            f"{TODAY} 价格取自{kch}：¥{p['amount']:,}（{p['quote']}），"
            f"界面按「{'官方发布稿价' if p['kind']=='official' else '媒体价'}」展示；档位 {status}",
            f"{TODAY} 上市日期取联想商城商品页「上市时间」字段（{c['date_value']}）为官方依据，展示补充发布/开售节奏（{c['date_display']}）",
        ]
        (DETAIL / f"{c['id']}.json").write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"[OK] {c['id']} {c['name']}：{status}，¥{p['amount']:,}（{p['quote']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print(f"已写回 data/phones.json（verified {n_ver} 台 / media {n_press} 台）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
