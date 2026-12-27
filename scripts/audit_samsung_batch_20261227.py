#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三星存量未过审机型第一批：官网规格/概述/购买页核验（2026-12-27）。

实际入库 2 台（三星中国官网仍在线的页面）：
  - 三星 Galaxy S26+：规格页（S26+ 页签）5 项 + 概述页处理器 + 新闻稿日期；充电豁免；
    价格取发布会报道（CNMO 两篇一致）→ verified_press_price（7 项已核 + 1 项豁免 + 媒体价）。
  - 三星 Galaxy Z TriFold：商品详情页展开规格 7 项（含 45W 充电）+ 新闻稿日期；
    价格取开售报道（CNMO + 中关村在线一致）→ verified_press_price（8 项已核 + 媒体价）。

未入库（SKIP_IDS，脚本保留全部快照与取证片段，待政策/来源变化后可复用）：
  - 三星 W27 / W26 / W25 / W25 Flip：官方规格页/概述页/购买页可核 7 项（屏幕/处理器/影像/电池/重量/容量）
    并核到官方商城价，但官网不列充电功率、也无上市日期页面，需同时豁免「充电」与「日期」两项；
    页面准入栅栏（modelPassed）要求「已核+媒体价 ≥ 8」，7 项已核+2 项豁免会被挡下（合规脚本允许但页面不算过审），
    故本批不标记过审，四条保持待审，证据与官方价格留待后续口径调整再启用。

快照落盘：_huawei_probe/specs/sam/（Edge 渲染或 HTML 正文提取），脚本逐片段校验原文。
运行：python scripts/audit_samsung_batch_20261227.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "sam"
TODAY = "2026-12-27"
SKIP_IDS = {"samsung-w27", "samsung-w26", "samsung-w25", "samsung-w25-flip"}
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"

BOOK_SNAP = "File re-rendered via Edge/CDP or HTML text extract; fragments checked below."
TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / f"{key}.txt"
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[key] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[key]


def check(case: dict, field: str, snapkeys: list[str], frags: list[str]) -> str:
    for f in frags:
        nf = re.sub(r"\s+", " ", f).strip()
        if not any(nf in load(k) for k in snapkeys):
            raise SystemExit(f"[中止] {case['id']} {field} 片段未命中：{f!r}")
    return "；".join(frags) + "（三星中国官网原文摘录）"


CASES = [
    # ================= 1. 三星 Galaxy S26+ =================
    dict(
        id="sam-26p", name="三星 Galaxy S26+",
        spec_url="https://www.samsung.com.cn/smartphones/galaxy-s26/specs/",
        spec_name="三星中国官网 Galaxy S26 | S26+ 规格页（S26+ 页签）",
        news_url="https://www.samsung.com.cn/news/product/galaxy-s26/",
        type="全能旗舰", bestFor=["大屏", "游戏性能", "日常全能"],
        selling="大屏旗舰、Galaxy AI（第五代骁龙8至尊版 for Galaxy、4900mAh、190g）",
        display="6.7 英寸（直角）/ 6.5 英寸（圆角）第二代动态 AMOLED · 3120 × 1440（Quad HD+）· 最高 120Hz",
        chip="第五代骁龙8至尊版（for Galaxy）",
        cameraRear="5000 万像素（F1.8）+ 1000 万像素（F2.4，3 倍光学变焦）+ 1200 万像素（F2.2）",
        cameraFront="1200 万像素（F2.2，支持自动对焦）",
        battery="4900mAh（典型值）",
        charging="官方未列（三星中国规格页与发布稿均不含充电功率）",
        weight="190g", storage="12GB+256GB / 12GB+512GB",
        storageOptions=["12GB+256GB", "12GB+512GB"],
        os="Android / One UI", dims="158.4 × 75.8 × 7.3mm",
        price=7999, quote="12GB+256GB", price_mode="press",
        price_text="媒体口径首发价（12GB+256GB ¥7,999）；三星官网不列价格，按发布会报道引三星官方建议零售价",
        date_value="2026年2月26日发布并开启预约",
        date_display="2026年2月26日发布并开启预约",
        launch_month="2026-02", date_exempt=False, charge_exempt=True,
        charge_reason="三星中国官网 Galaxy S26 系列规格页与新闻稿均不公布有线/无线充电功率，只写支持充电；该数值无法由厂商侧确认，按可豁免字段登记。",
        price_urls=["https://m.cnmo.com/sp/804472.html", "https://m.cnmo.com/sp/804486.html"],
        price_ev=("手机中国（CNMO）2026-02-26《三星S26系列国行价格汇总》：三星S26+ 的 12GB+256GB 版本售价7999元，"
                  "12GB+512GB 版本售价9599元；同日手机中国发布会报道：三星Galaxy S26+ 厂商建议零售价7,999起。"),
        price_src_name="手机中国（CNMO）发布会报道（引三星官方建议零售价）",
        frags={
            "屏幕": (["sam_s26plus_spec"], ["尺寸 6.7英寸(直角)/6.5英寸(圆角)", "分辨率 3120 x 1440 (Quad HD+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz"]),
            "处理器": (["sam_s26_overview"], ["Galaxy S26与Galaxy S26+搭载第五代骁龙8至尊版（for Galaxy）处理器"]),
            "影像": (["sam_s26plus_spec"], ["后置摄像头 - 分辨率 (多重) 5000万像素+1000万像素+1200万像素", "后置摄像头 - 光圈 (多重) F1.8 , F2.4 , F2.2", "前置摄像头 - 分辨率 1200万像素", "前置摄像头 - 自动对焦 支持"]),
            "电池": (["sam_s26plus_spec"], ["电池容量 (mAh, 典型值) 4900"]),
            "重量": (["sam_s26plus_spec"], ["重量 (g) 190"]),
            "容量组合": (["sam_s26plus_spec"], ["Galaxy S26+ (12GB+256GB)", "Galaxy S26+ (12GB+512GB)"]),
            "日期": (["sam_news_s26"], ["三星电子正式发布旗下第三代AI手机Galaxy S26系列", "正式开启预约"]),
        },
    ),
    # ================= 2. 三星 W27 =================
    dict(
        id="samsung-w27", name="三星 W27",
        spec_url="https://www.samsung.com.cn/smartphones/samsung-w27/specs/",
        spec_name="三星中国官网 三星 W27 规格页",
        ov_url="https://www.samsung.com.cn/smartphones/samsung-w27/",
        buy_url="https://www.samsung.com.cn/smartphones/samsung-w27/buy/",
        type="折叠屏旗舰", bestFor=["大屏办公", "拍照视频", "商务旗舰"],
        selling="心系天下 W27（第五代骁龙8至尊版 for Galaxy、2亿像素主摄、5000mAh、展开 4.1mm）",
        display="主屏 8.0 英寸（直角）2504 × 2256 + 外屏 6.5 英寸（直角）2520 × 1080 · 第二代动态 AMOLED · 最高 120Hz",
        chip="第五代骁龙8至尊版（for Galaxy）",
        cameraRear="2 亿像素（F1.7）+ 5000 万像素（F1.9）+ 1000 万像素（F2.4，3 倍光学变焦）",
        cameraFront="1000 万像素（F2.2）+ 外屏前置 1000 万像素（F2.2）",
        battery="5000mAh（典型值）",
        charging="官方未列（三星中国规格页与发布稿均不含充电功率）",
        weight="215g", storage="16GB+512GB / 16GB+1TB",
        storageOptions=["16GB+512GB", "16GB+1TB"],
        os="One UI 9", dims="折叠 158.4 × 72.8 × 8.9mm / 展开 158.4 × 143.2 × 4.1mm",
        price=18999, quote="16GB+512GB", price_mode="official_buy",
        price_text="官方商城价（16GB+512GB ¥18,999 / 16GB+1TB ¥21,999），与发布会建议零售价一致",
        date_value="2026年10月29日发布，11月13日开售（媒体口径）",
        date_display="2026年10月29日发布，11月13日开售（媒体口径）",
        launch_month="2026-10", date_exempt=True, charge_exempt=True,
        date_reason="三星中国官网无 W27 发布稿/上市日期字段；发布与开售时间（2026年10月29日发布、11月13日开售）仅见中国经济网、消费日报、人民邮电报报道，按可豁免字段登记并在展示处标注媒体口径。",
        charge_reason="三星中国官网 W27 规格页与概述页均不公布有线/无线充电功率（无「充电/快充」条目），该数值无法由厂商页面确认，按可豁免字段登记。",
        buy_ev="三星商城购买页（samsung.com.cn）：三星 W27 512GB | 16GB ¥18,999.00；1TB | 16GB ¥21,999.00（与发布会建议零售价一致）",
        price_src_name="三星中国官网三星商城购买页（在售价）",
        frags={
            "屏幕": (["sam_w27_spec"], ["尺寸 8.0英寸(直角)/8.0英寸(圆角)", "分辨率 2504 x 2256 (QXGA+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz", "尺寸 (外屏) 6.5英寸(直角)/6.5英寸(圆角)", "分辨率 (外屏) 2520 x 1080 (FHD+)"]),
            "处理器": (["sam_w27_overview"], ["第五代骁龙8至尊版（for Galaxy）处理器强劲赋能"]),
            "影像": (["sam_w27_spec"], ["后置摄像头 - 分辨率 (多重) 2亿像素+5000万像素+1000万像素", "后置摄像头 - 光圈 (多重) F1.7 , F1.9 , F2.4", "前置摄像头 - 分辨率 1000万像素", "外部前置自拍摄像头 - 分辨率 1000万像素"]),
            "电池": (["sam_w27_spec"], ["电池容量 (mAh, 典型值) 5000"]),
            "重量": (["sam_w27_spec"], ["重量 (g) 215"]),
            "容量组合": (["sam_w27_spec"], ["三星 W27（ 16GB+1TB）", "三星 W27（ 16GB+512GB）"]),
            "价格": (["buy_w27"], ["512GB | 16GB", "1TB | 16GB", "¥18,999.00", "¥21,999.00"]),
        },
    ),
    # ================= 3. 三星 W26 =================
    dict(
        id="samsung-w26", name="三星 W26",
        spec_url="https://www.samsung.com.cn/smartphones/samsung-w26/specs/",
        spec_name="三星中国官网 三星 W26 规格页",
        ov_url="https://www.samsung.com.cn/smartphones/samsung-w26/",
        buy_url="https://www.samsung.com.cn/smartphones/samsung-w26/buy/",
        type="折叠屏旗舰", bestFor=["大屏办公", "拍照视频", "商务旗舰"],
        selling="心系天下 W26（骁龙8至尊版 for Galaxy、2亿像素主摄、4400mAh、215g 轻薄折叠）",
        display="主屏 8.0 英寸（直角）2184 × 1968 + 外屏 6.5 英寸（直角）2520 × 1080 · 第二代动态 AMOLED · 最高 120Hz",
        chip="骁龙8至尊版移动平台（for Galaxy）",
        cameraRear="2 亿像素（F1.7）+ 1200 万像素（F2.2）+ 1000 万像素（F2.4，3 倍光学变焦）",
        cameraFront="1000 万像素（F2.2）+ 外屏前置 1000 万像素（F2.2）",
        battery="4400mAh（典型值）",
        charging="官方未列（三星中国规格页与发布稿均不含充电功率）",
        weight="215g", storage="16GB+512GB / 16GB+1TB",
        storageOptions=["16GB+512GB", "16GB+1TB"],
        os="One UI 8", dims="折叠 158.4 × 72.8 × 8.9mm / 展开 158.4 × 143.2 × 4.2mm",
        price=16999, quote="16GB+512GB", price_mode="official_buy",
        price_text="官方商城价（16GB+512GB ¥16,999 / 16GB+1TB ¥18,999），与发布会建议零售价一致",
        date_value="2025年10月11日发布，10月17日开售（媒体口径）",
        date_display="2025年10月11日发布，10月17日开售（媒体口径）",
        launch_month="2025-10", date_exempt=True, charge_exempt=True,
        date_reason="三星中国官网无 W26 发布稿/上市日期字段；发布与开售时间（2025年10月11日发布、10月17日开售）仅见中国经济时报、人民邮电报、南方日报报道，按可豁免字段登记并在展示处标注媒体口径。",
        charge_reason="三星中国官网 W26 规格页与概述页均不公布有线/无线充电功率（无「充电/快充」条目），该数值无法由厂商页面确认，按可豁免字段登记。",
        buy_ev="三星商城购买页（samsung.com.cn）：三星 W26 512GB | 16GB ¥16,999.00；1TB | 16GB ¥18,999.00（与发布会建议零售价一致）",
        price_src_name="三星中国官网三星商城购买页（在售价）",
        frags={
            "屏幕": (["sam_w26_spec"], ["尺寸 8.0英寸(直角)/8.0英寸(圆角)", "分辨率 2184 x 1968 (QXGA+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz", "尺寸 (外屏) 6.5英寸(直角)/6.5英寸(圆角)", "分辨率 (外屏) 2520 x 1080 (FHD+)"]),
            "处理器": (["sam_w26_overview"], ["三星 W26搭载骁龙8至尊版移动平台（for Galaxy）"]),
            "影像": (["sam_w26_spec"], ["后置摄像头 - 分辨率 (多重) 2亿像素+1200万像素+1000万像素", "后置摄像头 - 光圈 (多重) F1.7 , F2.2 , F2.4", "前置摄像头 - 分辨率 1000万像素", "外部前置自拍摄像头 - 分辨率 1000万像素"]),
            "电池": (["sam_w26_spec"], ["电池容量 (mAh, 典型值) 4400"]),
            "重量": (["sam_w26_spec"], ["重量 (g) 215"]),
            "容量组合": (["sam_w26_spec"], ["三星 W26（ 16GB+1TB）", "三星 W26（ 16GB+512GB）"]),
            "价格": (["buy_w26"], ["512GB | 16GB", "1TB | 16GB", "¥16,999.00", "¥18,999.00"]),
        },
    ),
    # ================= 4. 三星 W25 =================
    dict(
        id="samsung-w25", name="三星 W25",
        spec_url="https://www.samsung.com.cn/smartphones/samsung-w25/specs/",
        spec_name="三星中国官网 三星 W25 规格页",
        ov_url="https://www.samsung.com.cn/smartphones/samsung-w25/",
        buy_url="https://www.samsung.com.cn/smartphones/samsung-w25/buy/",
        type="折叠屏旗舰", bestFor=["大屏办公", "拍照视频", "商务旗舰"],
        selling="心系天下 W25（第三代骁龙8 for Galaxy、2亿像素主摄、4400mAh、陶瓷背板）",
        display="主屏 8.0 英寸（直角）2184 × 1968 + 外屏 6.5 英寸（直角）2520 × 1080 · 第二代动态 AMOLED · 最高 120Hz",
        chip="第三代骁龙8移动平台（for Galaxy）",
        cameraRear="2 亿像素（F1.8）+ 1200 万像素（F2.2）+ 1000 万像素（F2.4，3 倍光学变焦）",
        cameraFront="内屏前置 400 万像素（F1.8）+ 外屏前置 1000 万像素（F2.2）",
        battery="4400mAh（典型值）",
        charging="官方未列（三星中国规格页与发布稿均不含充电功率）",
        weight="255g", storage="16GB+512GB / 16GB+1TB",
        storageOptions=["16GB+512GB", "16GB+1TB"],
        os="Android / One UI", dims="折叠 157.9 × 72.8 × 10.6mm / 展开 157.9 × 142.6 × 4.9mm",
        price=15999, quote="16GB+512GB", price_mode="official_buy",
        price_text="官方商城价（16GB+512GB ¥15,999 / 16GB+1TB ¥17,999），与发布会建议零售价一致",
        date_value="2024年11月6日发布，11月15日10:08开售（媒体口径）",
        date_display="2024年11月6日发布，11月15日开售（媒体口径）",
        launch_month="2024-11", date_exempt=True, charge_exempt=True,
        date_reason="三星中国官网无 W25 发布稿/上市日期字段；发布与开售时间（2024年11月6日发布、11月15日10:08开售）仅见 TechWeb、腾讯新闻、消费电子（CPCW）报道，按可豁免字段登记并在展示处标注媒体口径。",
        charge_reason="三星中国官网 W25 规格页与概述页均不公布有线/无线充电功率（无「充电/快充」条目），该数值无法由厂商页面确认，按可豁免字段登记。",
        buy_ev="三星商城购买页（samsung.com.cn）：三星 W25 512GB | 16GB ¥15,999.00；1TB| 16GB ¥17,999.00（与发布会建议零售价一致）",
        price_src_name="三星中国官网三星商城购买页（在售价）",
        frags={
            "屏幕": (["sam_w25_spec"], ["尺寸 8.0英寸(直角)/8.0英寸(圆角)", "分辨率 2184 x 1968 (QXGA+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz", "尺寸 (外屏) 6.5英寸(直角)/6.5英寸(圆角)", "分辨率 (外屏) 2520 x 1080 (FHD+)"]),
            "处理器": (["sam_w25_overview"], ["第三代骁龙8移动平台（for Galaxy）"]),
            "影像": (["sam_w25_spec"], ["后置摄像头 - 分辨率 (多重) 2亿像素+1200万像素+1000万像素", "后置摄像头 - 光圈 (多重) F1.8 , F2.2 , F2.4", "内屏前置摄像头-分辨率 400万像素", "外屏前置摄像头-分辨率 1000万像素"]),
            "电池": (["sam_w25_spec"], ["电池容量 (mAh, 典型值) 4400"]),
            "重量": (["sam_w25_spec"], ["重量 (g) 255"]),
            "容量组合": (["sam_w25_spec"], ["三星 W25（ 16GB+1TB）", "三星 W25（ 16GB+512GB）"]),
            "价格": (["buy_w25"], ["512GB | 16GB", "1TB| 16GB", "¥15,999.00", "¥17,999.00"]),
        },
    ),
    # ================= 5. 三星 W25 Flip =================
    dict(
        id="samsung-w25-flip", name="三星 W25 Flip",
        spec_url="https://www.samsung.com.cn/smartphones/samsung-w25-flip/specs/",
        spec_name="三星中国官网 三星 W25 Flip 规格页",
        ov_url="https://www.samsung.com.cn/smartphones/samsung-w25-flip/",
        buy_url="https://www.samsung.com.cn/smartphones/samsung-w25-flip/buy/",
        type="折叠屏旗舰", bestFor=["小折叠", "拍照视频", "商务旗舰"],
        selling="心系天下 W25 Flip（第三代骁龙8 for Galaxy、掌心折叠、4000mAh、198g）",
        display="主屏 6.7 英寸（直角）2640 × 1080 + 外屏 3.4 英寸（直角）720 × 748 · 第二代动态 AMOLED · 最高 120Hz",
        chip="第三代骁龙8移动平台（for Galaxy）",
        cameraRear="5000 万像素（F1.8）+ 1200 万像素（F2.2）",
        cameraFront="1000 万像素（F2.2）",
        battery="4000mAh（典型值）",
        charging="官方未列（三星中国规格页与发布稿均不含充电功率）",
        weight="198g", storage="12GB+512GB",
        storageOptions=["12GB+512GB"],
        os="Android / One UI", dims="展开 165.1 × 71.9 × 6.9mm / 折叠 85.1 × 71.9 × 14.9mm",
        price=9999, quote="12GB+512GB", price_mode="official_buy",
        price_text="官方商城价（12GB+512GB ¥9,999），与发布会建议零售价一致",
        date_value="2024年11月6日发布，11月15日10:08开售（媒体口径）",
        date_display="2024年11月6日发布，11月15日开售（媒体口径）",
        launch_month="2024-11", date_exempt=True, charge_exempt=True,
        date_reason="三星中国官网无 W25 Flip 发布稿/上市日期字段；发布与开售时间（2024年11月6日发布、11月15日10:08开售）仅见 TechWeb、腾讯新闻、消费电子（CPCW）报道，按可豁免字段登记并在展示处标注媒体口径。",
        charge_reason="三星中国官网 W25 Flip 规格页与概述页均不公布有线/无线充电功率（无「充电/快充」条目），该数值无法由厂商页面确认，按可豁免字段登记。",
        buy_ev="三星商城购买页（samsung.com.cn）：三星 W25 Flip 512GB | 12GB ¥9,999.00（与发布会建议零售价一致）",
        price_src_name="三星中国官网三星商城购买页（在售价）",
        frags={
            "屏幕": (["sam_w25flip_spec"], ["尺寸 6.7英寸(直角)/6.6英寸(圆角)", "分辨率 2640 x 1080 (FHD+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz", "尺寸 (外屏) 3.4英寸(直角)/3.3英寸(圆角)", "分辨率 (外屏) 720 x 748"]),
            "处理器": (["sam_w25flip_overview"], ["第三代骁龙8移动平台（for Galaxy） ，带来持久、流畅的影音、娱乐与办公体验"]),
            "影像": (["sam_w25flip_spec"], ["后置摄像头 - 分辨率 (多重) 5000万像素 + 1200万像素", "后置摄像头 - 光圈 (多重) F1.8 , F2.2", "前置摄像头 - 分辨率 1000万像素"]),
            "电池": (["sam_w25flip_spec"], ["电池容量 (mAh, 典型值) 4000"]),
            "重量": (["sam_w25flip_spec"], ["重量 (g) 198"]),
            "容量组合": (["sam_w25flip_spec"], ["内存(GB) 12 存储 (GB) 512"]),
            "价格": (["buy_w25flip"], ["512GB | 12GB", "¥9,999.00"]),
        },
    ),
    # ================= 6. 三星 Galaxy Z TriFold =================
    dict(
        id="samsung-galaxy-z-trifold", name="三星 Galaxy Z TriFold",
        spec_url="https://www.samsung.com.cn/smartphones/galaxy-z/galaxy-z-trifold-crafted-black-512gb-sm-f9680zkdchc/",
        spec_name="三星中国官网 Galaxy Z TriFold 商品详情页（展开规格参数）",
        news_url="https://www.samsung.com.cn/news/product/galaxy-z-trifold/",
        buy_url="https://www.samsung.com.cn/smartphones/galaxy-z-trifold/buy/",
        type="折叠屏旗舰", bestFor=["大屏办公", "拍照视频", "日常全能"],
        selling="三星首款三折叠（骁龙8至尊版 for Galaxy、2亿像素、5600mAh、10 英寸内屏）",
        display="内屏 10.0 英寸（直角）/ 9.9 英寸（圆角）2160 × 1584 + 外屏 6.5 英寸（直角）2520 × 1080 · 第二代动态 AMOLED · 最高 120Hz",
        chip="骁龙8至尊版移动平台（for Galaxy）",
        cameraRear="2 亿像素（F1.7）+ 1200 万像素（F2.2）+ 1000 万像素（F2.4，3 倍光学变焦）",
        cameraFront="1000 万像素（F2.2）+ 外屏前置 1000 万像素（F2.2）",
        battery="5600mAh（典型值）",
        charging="45W 有线",
        weight="309g", storage="16GB+512GB / 16GB+1TB",
        storageOptions=["16GB+512GB", "16GB+1TB"],
        os="One UI 8", dims="折叠 159.2 × 75.0 × 12.9mm / 展开 159.2 × 214.1 × 3.9–4.2mm",
        price=19999, quote="16GB+512GB", price_mode="press",
        price_text="媒体口径首发价（16GB+512GB 建议零售价 ¥19,999；16GB+1TB ¥21,999）；三星官网新闻稿不列数字价格，按开售报道引官方建议零售价",
        date_value="2025年12月2日发布，12月9日开启预约",
        date_display="2025年12月2日发布，12月9日开启预约",
        launch_month="2025-12", date_exempt=False, charge_exempt=False,
        price_urls=["https://cnmo.com/news/801394.html", "https://m.zol.com.cn/article/11018211.html"],
        price_ev=("CNMO（手机中国）2025-12-19：三星 Galaxy Z TriFold 国行版正式开售，16GB+512GB 版本定价为 19999 元，"
                  "16GB+1TB 版本定价为 21999 元；中关村在线 2025-12-19：16GB+512GB 版本建议零售价 19,999 元，"
                  "16GB+1TB 版本建议零售价 21,999 元。"),
        price_src_name="手机中国（CNMO）/ 中关村在线（开售报道，口径一致：16GB+512GB 19,999 元）",
        frags={
            "屏幕": (["sam_trifold_spec"], ["尺寸 10.0英寸（直角）/9.9英寸（圆角）", "分辨率 2160 x 1584 (QXGA+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz", "尺寸 (外屏) 6.5英寸(直角)/6.5英寸(圆角)", "分辨率 (外屏) 2520 x 1080 (FHD+)"]),
            "处理器": (["sam_trifold_page"], ["骁龙8至尊版移动平台（for Galaxy）"]),
            "影像": (["sam_trifold_spec"], ["后置摄像头 - 分辨率 (多重) 2亿像素+1200万像素+1000万像素", "后置摄像头 - 光圈 (多重) F1.7 , F2.2 , F2.4", "前置摄像头 - 分辨率 1000万像素", "外部前置自拍摄像头 - 分辨率 1000万像素"]),
            "电池": (["sam_trifold_spec"], ["电池容量 (mAh, 典型值) 5600"]),
            "充电": (["sam_trifold_page"], ["Galaxy Z TriFold标配了45W电源充电器，让您享受加速的充电体验"]),
            "重量": (["sam_trifold_spec"], ["重量 (g) 309"]),
            "容量组合": (["buy_trifold"], ["512GB | 16GB", "1TB | 16GB"]),
            "日期": (["sam_news_trifold"], ["三星电子正式发布Galaxy Z TriFold", "预计将于2025年12月9日在三星多个官方渠道开启线上预约"]),
        },
    ),
]


def build_specs(c: dict, price_short: str, date_short: str) -> list[dict]:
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
        if c["id"] in SKIP_IDS:
            print(f"[SKIP] {c['id']} {c['name']}：7 项已核 + 2 项豁免会被页面准入栅栏挡下（需 ≥8 项已核+媒体价），保持待审")
            continue
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        rec = data[idx[c["id"]]]
        fa: list[dict] = []
        field_vals = {
            "屏幕": (c["display"], c["spec_url"]),
            "处理器": (c["chip"], c.get("ov_url") or c.get("spec_url")),
            "影像": (f"后置 {c['cameraRear']}；前置 {c['cameraFront']}", c["spec_url"]),
            "电池": (c["battery"], c["spec_url"]),
            "重量": (c["weight"], c["spec_url"]),
            "容量组合": (c["storage"], c["buy_url"] if c["id"] == "samsung-galaxy-z-trifold" else c["spec_url"]),
        }
        # 屏幕/处理器/影像/电池/重量/容量组合
        for fname in ["屏幕", "处理器", "影像", "电池", "重量", "容量组合"]:
            val, url = field_vals[fname]
            snaps, frags = c["frags"][fname]
            ev = check(c, fname, snaps, frags)
            fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                       "sourceUrl": url, "evidenceText": ev,
                       "note": "已核（三星中国官网原文；快照落盘逐片段校验）"})

        # 充电
        if c.get("charge_exempt"):
            fa.append({"field": "充电", "value": c["charging"], "valueAtAudit": "官方未列",
                       "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                       "evidenceText": "三星中国官网规格页与概述页均无「充电/快充」条目，仅标注电池容量。",
                       "note": "官方未列，按可豁免字段处理"})
        else:
            snaps, frags = c["frags"]["充电"]
            ev = check(c, "充电", snaps, frags)
            fa.append({"field": "充电", "value": c["charging"], "valueAtAudit": c["charging"],
                       "status": VERIFIED, "sourceUrl": c["spec_url"], "evidenceText": ev,
                       "note": "已核（三星中国官网商品详情页原文）"})

        # 日期
        if c.get("date_exempt"):
            fa.append({"field": "正式发布/开售日期", "value": c["date_value"], "valueAtAudit": "官方未列",
                       "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                       "evidenceText": "三星中国官网规格页/概述页不含上市与开售日期字段；日期仅见发布会/开售报道。",
                       "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
        else:
            snaps, frags = c["frags"]["日期"]
            ev = check(c, "日期", snaps, frags)
            fa.append({"field": "正式发布/开售日期", "value": c["date_value"], "valueAtAudit": c["date_value"],
                       "status": VERIFIED, "sourceUrl": c["news_url"], "evidenceText": ev,
                       "note": "已核（三星中国官网新闻稿原文）"})

        # 价格
        if c["price_mode"] == "official_buy":
            snaps, frags = c["frags"]["价格"]
            ev = check(c, "价格", snaps, frags)
            # evidence 用页面原文片段拼接（避免自造数字）
            ev = "三星商城购买页（samsung.com.cn）：" + "；".join(frags) + "（三星中国官网原文摘录）"
            fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}）",
                       "valueAtAudit": f"¥{c['price']:,}（{c['quote']}）", "status": VERIFIED,
                       "sourceUrl": c["buy_url"], "evidenceText": c["buy_ev"],
                       "note": "已核（三星中国官网商城购买页在售价，与发布会建议零售价一致）"})
            ptype, patype, astatus = "official_launch_msrp", "verified", "verified"
        else:
            fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}）",
                       "valueAtAudit": f"¥{c['price']:,}（{c['quote']}）", "status": PRESS,
                       "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                       "evidenceText": c["price_ev"],
                       "note": "官网不列价格；两家媒体一致报道，界面标注「媒体价」"})
            ptype, patype, astatus = "press_reported_launch", "press_reported", "verified_press_price"

        exemptions = []
        if c.get("charge_exempt"):
            exemptions.append({"field": "充电", "reason": c["charge_reason"], "decidedAt": TODAY, "decidedBy": "审计"})
        if c.get("date_exempt"):
            exemptions.append({"field": "正式发布/开售日期", "reason": c["date_reason"], "decidedAt": TODAY, "decidedBy": "审计"})

        price_short = (f"¥{c['price']:,}（{c['quote']}，官方商城价）" if c["price_mode"] == "official_buy"
                       else f"¥{c['price']:,}（{c['quote']}，媒体口径）")
        specs = build_specs(c, price_short, c["date_display"])
        rec.update({
            "name": c["name"], "type": c["type"], "display": c["display"], "chip": c["chip"],
            "camera": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "storage": c["storage"], "os": c["os"], "storageOptions": list(c["storageOptions"]),
            "priceCN": c["price"], "priceText": c["price_text"],
            "selling": c["selling"], "bestFor": list(c["bestFor"]),
            "verified": True,
            "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "priceType": ptype, "auditStatus": astatus,
            "priceAuditStatus": patype, "parameterAuditStatus": "verified",
            "source": c["spec_url"], "sourceName": c["spec_name"],
            "specSource": c["spec_url"], "specSourceName": c["spec_name"],
            "specCollectedAt": TODAY, "specFieldCount": sum(len(g["items"]) for g in specs),
            "specs": specs, "fieldAudit": fa, "fieldExemptions": exemptions,
            "eligibleForRanking": True, "eligibleForRecommendation": True,
            "quoteTargetStorage": c["quote"],
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "dataNote": (f"{TODAY} 三星存量转官方终审：屏幕/处理器/影像/电池/重量/容量组合等按三星中国官网规格页、"
                         f"概述页与商城购买页原文逐项核验（快照落盘）；"
                         + ("价格为官网商城在售价（与发布会建议零售价一致）。" if c["price_mode"] == "official_buy"
                            else "官网不列价格，价格取发布会/开售报道两家媒体一致口径（媒体价）。")),
        })
        if c["price_mode"] == "official_buy":
            rec["priceSource"] = c["buy_url"]
            rec["priceSourceName"] = c["price_src_name"]
        else:
            rec["priceSource"] = c["price_urls"][0]
            rec["priceSourceName"] = c["price_src_name"]
            rec["announcementSource"] = c["news_url"] if c.get("news_url") else c["price_urls"][0]

        old = list(rec.get("auditNotes") or [])
        new_notes = [
            f"{TODAY} 三星存量第一批：屏幕/处理器/影像/电池/重量/容量组合按三星中国官网原文核验（快照落盘逐片段校验）",
        ]
        if not c.get("charge_exempt"):
            new_notes.append(f"{TODAY} 充电按官网商品详情页原文核验：{c['charging']}")
        if not c.get("date_exempt"):
            new_notes.append(f"{TODAY} 日期按官网新闻稿原文核验：{c['date_value']}")
        if c["price_mode"] == "official_buy":
            new_notes.append(f"{TODAY} 价格按三星商城购买页在售价核验：¥{c['price']:,}（{c['quote']}），与发布会建议零售价一致")
        else:
            new_notes.append(f"{TODAY} 价格取发布会/开售报道两家一致（媒体口径）：¥{c['price']:,}（{c['quote']}）；档位 {astatus}")
        for ex in exemptions:
            new_notes.append(f"{TODAY} 字段「{ex['field']}」登记豁免：{ex['reason'][:40]}…")
        rec["auditNotes"] = old + new_notes

        (DETAIL / f"{c['id']}.json").write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"[OK] {c['id']} {c['name']}：{astatus}，¥{c['price']:,}（{c['quote']}）"
              + ("" if c["price_mode"] == "official_buy" else " [媒体价]"))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"), encoding="utf-8", newline="")
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
