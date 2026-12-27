#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第七批：小米系 7 台（REDMI 14C / Note 15 / Turbo 4 / M100 / R70m 5G / Note 14 / Turbo 3）（2026-12-28）。

口径同前：小米中国官网参数页 7 项硬件原文 `verified_official_page_reviewed`
+ 发布会/首销/上架媒体一致价 `cross_checked_press_reports`（priceType=press_reported_launch）
+ 官网参数页不列上市日期 → `fieldExemptions` 仅日期 1 项。
→ auditStatus=verified_press_price（7 项已核 + 1 项豁免 + 媒体价 = 9）。

快照：_huawei_probe/specs/mi3/（dump_many.js 渲染）。
运行：python scripts/audit_xiaomi_batch5_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "mi3"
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


def verify_field(case: dict, field: str, frags: list[str]) -> str:
    t = load(case["snap"])
    for f in frags:
        nf = re.sub(r"\s+", " ", f).strip()
        if nf not in t:
            raise SystemExit(f"[中止] {case['id']} {field} 片段未命中：{f!r}")
    return "；".join(frags) + "（官网原文摘录）"


CASES = [
    # ================= 1. REDMI 14C =================
    dict(
        id="xiaomi-14c", name="REDMI 14C", snap="redmi14c",
        spec_url="https://www.mi.com/prod/redmi-14c/specs",
        spec_name="小米官网 REDMI 14C 参数页",
        type="入门长续航", bestFor=["续航", "大屏", "性价比"],
        selling="REDMI 14C（6.88 英寸 120Hz 护眼大屏 + Helio G81-Ultra + 5160mAh）",
        display="6.88 英寸 LCD 直屏 · 1640×720 · 最高 120Hz · 全局亮度 600nit",
        chip="MediaTek Helio G81-Ultra（八核最高 2.0GHz，ARM Mali-G52 MC2）",
        cameraRear="1300 万像素高清主摄（官网参数页未公布光圈/焦距）",
        cameraFront="500 万像素柔光自拍（官网参数页未公布光圈/焦距）",
        battery="5160mAh（典型值）/ 5060mAh（额定值）",
        charging="最高支持 18W 快充（USB Type-C 双面充电接口）",
        weight="204g（板材电池盖）",
        storage="4GB+64GB / 4GB+128GB / 6GB+128GB / 8GB+256GB",
        storageOptions=["4GB+64GB", "4GB+128GB", "6GB+128GB", "8GB+256GB"],
        os="小米澎湃OS",
        dims="171.88 × 77.8 × 8.22mm",
        price=499, quote="4GB+64GB",
        price_text="上架口径价（4GB+64GB 499元；4GB+128GB 599元、6GB+128GB 699元、8GB+256GB 899元），非当前售价；官网参数页不列价格",
        date_display="2024年12月30日发布/上架（媒体口径）", launch_month="2024-12",
        date_reason="小米官网 REDMI 14C 参数页不含上市/开售日期字段；该机于 2024年12月30日发布并上架小米商城，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://m.zol.com.cn/article/9340961.html",
                    "https://internet.cnmo.com/figure/786317.html"],
        price_ev=("中关村在线 2024-12：REDMI 14C 正式发布，4GB+64GB 499 元、4GB+128GB 599 元、"
                  "6GB+128GB 699 元、8GB+256GB 899 元；CNMO 2025-01-03：12月30日 REDMI 14C 已上架小米官方商城，"
                  "4GB+64GB 售 499 元、4GB+128GB 售 599 元、6GB+128GB 售 699 元、8GB+256GB 售 899 元。"),
        price_src_name="中关村在线 / CNMO（口径一致：4GB+64GB 499 元）",
        frags={
            "屏幕": ["尺寸：6.88英寸", "分辨率：1640*720", "刷新率：最高120Hz", "全局亮度：600nit"],
            "处理器": ["MediaTek Helio G81-Ultra", "CPU：八核处理器，最高主频2.0GHz", "GPU：ARM Mali-G52 MC2"],
            "影像": ["后置1300万像素高清主摄", "前置500万柔光自拍"],
            "电池": ["5160mAh（typ）/ 5060mAh（min）"],
            "充电": ["最高支持18W快充", "USB Type-C双面充电接口"],
            "重量": ["重量：204g （板材电池盖）"],
            "容量组合": ["8GB+256GB最高可选", "内存：4GB / 6GB / 8GB", "存储：64GB / 128GB / 256GB", "无充电器版仅有4GB + 64GB 和 4GB + 128GB 版本"],
        },
    ),
    # ================= 2. REDMI Note 15 =================
    dict(
        id="xiaomi-note-15", name="REDMI Note 15", snap="redmi_note15",
        spec_url="https://www.mi.com/prod/redmi-note-15/specs",
        spec_name="小米官网 REDMI Note 15 参数页",
        type="入门长续航", bestFor=["续航", "大屏", "性价比"],
        selling="REDMI Note 15（6.77 英寸 OLED + 第三代骁龙6 + 5800mAh + 45W）",
        display="6.77 英寸 OLED 直屏 · 2392×1080 · 最高 120Hz · 峰值亮度 3200nits",
        chip="第三代骁龙6（4nm，八核最高 2.4GHz，Adreno GPU）",
        cameraRear="5000 万像素光影猎人400 主摄（1/2.88 英寸，5P 镜头，f/1.8 光圈）+ 200 万像素景深相机",
        cameraFront="800 万像素高清相机（官网参数页未公布光圈/焦距）",
        battery="5800mAh（典型值）/ 5700mAh（额定值）",
        charging="45W 有线快充（支持 PD 快充协议，标配 45W 充电器）",
        weight="178g",
        storage="6GB+128GB / 8GB+128GB / 8GB+256GB / 12GB+256GB",
        storageOptions=["6GB+128GB", "8GB+128GB", "8GB+256GB", "12GB+256GB"],
        os="Xiaomi HyperOS 2",
        dims="164 × 75.42 × 7.35mm（星辉白 7.4mm）",
        price=999, quote="6GB+128GB",
        price_text="发布会口径首销价（6GB+128GB 999元；8GB+128GB 1099元、8GB+256GB 1299元、12GB+256GB 1499元），非当前售价；官网参数页不列价格",
        date_display="2025年8月21日发布（媒体口径）", launch_month="2025-08",
        date_reason="小米官网 REDMI Note 15 参数页不含上市/开售日期字段；该机于 2025年8月21日 REDMI Note 15 系列发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://m.zol.com.cn/article/10343887.html",
                    "https://internet.cnmo.com/ent/796036.html"],
        price_ev=("中关村在线 2025-08-21：REDMI Note 15 现已开售——6GB+128GB 首销价 999 元、8GB+128GB 1099 元、"
                  "8GB+256GB 1299 元、12GB+256GB 1499 元；CNMO 2025-08-21：REDMI Note 15 提供 6+128GB 至 12+256GB 多个版本，"
                  "售价分别为 999 元、1099 元、1299 元和 1499 元。"),
        price_src_name="中关村在线 / CNMO（口径一致：6GB+128GB 999 元）",
        frags={
            "屏幕": ["尺寸：6.77 英寸", "分辨率：2392×1080", "峰值亮度：3200nit", "显示帧率：最高120Hz"],
            "处理器": ["第三代骁龙®6", "工艺制程：4nm 工艺制程", "最高主频 2.4GHz", "GPU：Adreno"],
            "影像": ["50MP传感器｜中置马达｜1/2.88″感光元件", "5P 镜头｜f/1.8光圈", "200万景深相机", "前置800万高清相机"],
            "电池": ["5800mAh(typ) / 5700mAh(min)"],
            "充电": ["45W 有线快充", "手机支持 PD 快充协议"],
            "重量": ["重量：178g"],
            "容量组合": ["12GB+256GB最高可选", "内存：6GB / 8GB / 12GB", "存储：128GB / 256GB"],
        },
    ),
    # ================= 3. REDMI Turbo 4 =================
    dict(
        id="xiaomi-turbo-4", name="REDMI Turbo 4", snap="redmi_turbo4",
        spec_url="https://www.mi.com/prod/redmi-turbo-4/specs",
        spec_name="小米官网 REDMI Turbo 4 参数页",
        type="中端性能", bestFor=["性能游戏", "续航", "性价比"],
        selling="REDMI Turbo 4（天玑 8400-Ultra + 6.67 英寸 1.5K + 6550mAh + 90W）",
        display="6.67 英寸 OLED 直屏 · 2712×1220 · 最高 120Hz · 局部峰值亮度 3200nits",
        chip="天玑 8400-Ultra（台积电 4nm，八核最高 3.25GHz，Mali-G720，MediaTek NPU 880）",
        cameraRear="5000 万像素索尼 LYT-600 主摄（1/1.95 英寸，6P，f/1.5，OIS）+ 800 万像素超广角",
        cameraFront="2000 万像素高清人像前摄（豪威 OV20B，4P，f/2.2）",
        battery="6550mAh（典型值）/ 6410mAh（额定值）",
        charging="90W 有线快充（支持 PD2.0 / PD3.0，标配 90W 充电器）",
        weight="203.5g",
        storage="12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB"],
        os="Xiaomi HyperOS 2",
        dims="160.95 × 75.24 × 8.06mm",
        price=1999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 1999元；16GB+256GB 2199元、12GB+512GB 2299元、16GB+512GB 2499元），非当前售价；官网参数页不列价格",
        date_display="2025年1月2日发布并开售（媒体口径）", launch_month="2025-01",
        date_reason="小米官网 REDMI Turbo 4 参数页不含上市/开售日期字段；该机于 2025年1月2日发布并开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/0/821/822.htm",
                    "https://www.cnmo.com/sp/786313.html"],
        price_ev=("IT之家 2025-01-02：REDMI Turbo 4 正式发布并开售，12+256GB 1999 元、16+256GB 2199 元、"
                  "12+512GB 2299 元、16+512GB 2499 元；CNMO：REDMI Turbo 4 1月2日发布并开售，¥1999 建议零售价 12GB+256GB、"
                  "¥2199 16GB+256GB、¥2299 12GB+512GB、¥2499 16GB+512GB。"),
        price_src_name="IT之家 / CNMO（口径一致：12GB+256GB 1999 元）",
        frags={
            "屏幕": ["尺寸：6.67 英寸", "分辨率：2712 x 1220", "局部峰值亮度：3200nits", "屏幕刷新率：最高 120Hz"],
            "处理器": ["天玑 8400-Ultra", "工艺制程：台积电 4nm 工艺制程", "最高主频 3.25 GHz", "GPU：Mali-G720", "MediaTek NPU 880"],
            "影像": ["5000万像素索尼大光圈主摄", "Sony's LYT-600 传感器｜6P｜f/1.5 大光圈", "800万像素超广角镜头", "2000万像素高清人像前摄", "豪威OV20B｜4P｜f/2.2"],
            "电池": ["6550mAh(typ) / 6410mAh(min)"],
            "充电": ["90W 有线快充", "手机支持 PD2.0 / PD3.0 快充协议"],
            "重量": ["重量：203.5g"],
            "容量组合": ["16GB + 512GB 最高可选", "内存：12GB / 16GB", "存储：256GB / 512GB"],
        },
    ),
    # ================= 4. REDMI M100 =================
    dict(
        id="xiaomi-m100", name="REDMI M100", snap="redmi_m100",
        spec_url="https://www.mi.com/prod/redmi-m100/specs",
        spec_name="小米官网 REDMI M100 参数页",
        type="入门长续航", bestFor=["续航", "大屏", "性价比"],
        selling="REDMI M100（6.9 英寸护眼 LCD + 第五代骁龙4 + 7900mAh + 45W）",
        display="6.9 英寸 LCD 直屏 · 1600×720 · 最高 120Hz · 典型亮度 675nits",
        chip="第五代骁龙4（4nm，八核最高 2.4GHz，Adreno GPU）",
        cameraRear="1300 万像素超清主摄（官网参数页未公布光圈/焦距）",
        cameraFront="500 万像素前置摄像头（官网参数页未公布光圈/焦距）",
        battery="7900mAh（典型值）/ 7750mAh（额定值）",
        charging="45W 有线快充 / 22.5W 有线反充",
        weight="232g",
        storage="8GB+128GB / 6GB+256GB / 8GB+256GB",
        storageOptions=["8GB+128GB", "6GB+256GB", "8GB+256GB"],
        os="Xiaomi HyperOS 3",
        dims="170.12 × 78.42 × 8.8mm",
        price=1799, quote="8GB+128GB",
        price_text="上架口径价（8GB+128GB 1799元；6GB+256GB 1999元、8GB+256GB 2199元），非当前售价；官网参数页不列价格",
        date_display="2026年8月18日上架小米商城（媒体口径）", launch_month="2026-08",
        date_reason="小米官网 REDMI M100 参数页不含上市/开售日期字段；该机于 2026年8月18日上新小米商城（IT之家）、8月19日开售（腾讯新闻），仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/0/991/307.htm",
                    "https://view.inews.qq.com/a/20260819A0A3F500"],
        price_ev=("IT之家 2026-08-18：小米 REDMI M100 今日上新小米商城，定价 1799 元起——8GB+128GB 1799 元、"
                  "6GB+256GB 1999 元、8GB+256GB 2199 元；腾讯新闻 2026-08-19：小米商城正式上架 REDMI M100 并直接开售，"
                  "定价 1799 元起，8GB+128GB 1799 元、6GB+256GB 1999 元、8GB+256GB 2199 元。"),
        price_src_name="IT之家 / 腾讯新闻（口径一致：8GB+128GB 1799 元）",
        frags={
            "屏幕": ["尺寸：6.9 英寸", "类型：LCD直屏", "分辨率：1600*720", "显示帧率：最高 120Hz", "典型亮度：675nits"],
            "处理器": ["第五代骁龙®4移动平台", "工艺制程: 4nm 工艺制程", "最高主频 2.4GHz", "GPU：Adreno GPU"],
            "影像": ["1300万像素超清主摄", "500万像素前置摄像头"],
            "电池": ["整机 7900 mAh（typ）/ 7750 mAh（min）"],
            "充电": ["最高支持 45W有线快充", "22.5W 有线反充"],
            "重量": ["重量：232g"],
            "容量组合": ["8GB+128GB | 6GB+256GB | 8GB+256GB", "8+256最高可选", "LPDDR4X 内存", "UFS 2.2 闪存"],
        },
    ),
    # ================= 5. REDMI R70m 5G =================
    dict(
        id="xiaomi-r70m-5g", name="REDMI R70m 5G", snap="redmi_r70m",
        spec_url="https://www.mi.com/prod/redmi-r70m-5g/specs",
        spec_name="小米官网 REDMI R70m 5G 参数页",
        type="入门长续航", bestFor=["续航", "大屏", "性价比"],
        selling="REDMI R70m 5G（6.9 英寸 120Hz 大屏 + 紫光展锐 T8300 + 6300mAh）",
        display="6.9 英寸 LCD 直屏 · 1600×720 · 最高 120Hz · 全局亮度 800nits",
        chip="紫光展锐 T8300（6nm，八核最高 2.2GHz，Mali G57 双核 GPU 架构）",
        cameraRear="1300 万像素高清主摄（官网参数页未公布光圈/焦距）",
        cameraFront="800 万像素前置相机（官网参数页未公布光圈/焦距）",
        battery="6300mAh（典型值）/ 6180mAh（额定值）",
        charging="15W 有线充电 / 7.5W 有线反充（支持 PD/QC 充电协议）",
        weight="210g",
        storage="6GB+128GB / 6GB+256GB / 8GB+256GB / 12GB+256GB",
        storageOptions=["6GB+128GB", "6GB+256GB", "8GB+256GB", "12GB+256GB"],
        os="Xiaomi HyperOS 3",
        dims="171.56 × 79.47 × 8.15mm",
        price=1799, quote="6GB+128GB",
        price_text="上架口径价（6GB+128GB 1799元；6GB+256GB 1999元、8GB+256GB 2299元、12GB+256GB 2599元），非当前售价；官网参数页不列价格",
        date_display="2026年4月14日上架小米官网（媒体口径）", launch_month="2026-04",
        date_reason="小米官网 REDMI R70m 5G 参数页不含上市/开售日期字段；该机于 2026年4月14日上架小米官网，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/0/938/817.htm",
                    "https://finance.sina.com.cn/tech/roll/2026-04-14/doc-inhunpmv8979798.shtml"],
        price_ev=("IT之家 2026-04-14：REDMI R70m 5G 今日上架小米官网，6GB+128GB 1799 元、6GB+256GB 1999 元、"
                  "8GB+256GB 2299 元、12GB+256GB 2599 元；新浪财经 2026-04-14：REDMI R70m 5G 提供 6GB+128GB 至 12GB+256GB "
                  "四种组合，售价 1799 元至 2599 元。"),
        price_src_name="IT之家 / 新浪财经（口径一致：6GB+128GB 1799 元）",
        frags={
            "屏幕": ["类型：HD LCD", "分辨率：1600*720", "显示帧率：最高 120Hz", "全局亮度：800nits"],
            "处理器": ["紫光展锐 T8300", "工艺制程：6nm 工艺制程", "最高主频 2.2GHz", "GPU：Mali G57 双核 GPU 架构"],
            "影像": ["1300 万像素高清主摄", "800 万像素前置相机"],
            "电池": ["6300mAh(typ) / 6180mAh(min)"],
            "充电": ["15W 充电*", "7.5W 有线反充*", "手机支持 PD/QC 充电协议"],
            "重量": ["重量：210g"],
            "容量组合": ["6+128GB｜6+256GB｜8+256GB", "12GB +256GB 最高可选", "LPDDR4x 内存", "UFS 2.2 存储"],
        },
    ),
    # ================= 6. REDMI Note 14 =================
    dict(
        id="xiaomi-note-14", name="REDMI Note 14", snap="redmi_note14",
        spec_url="https://www.mi.com/prod/redmi-note-14/specs",
        spec_name="小米官网 REDMI Note 14 参数页",
        type="入门长续航", bestFor=["续航", "性价比", "拍照视频"],
        selling="REDMI Note 14（6.67 英寸 OLED + 天玑 7025-Ultra + 5110mAh + 45W）",
        display="6.67 英寸 OLED 直屏 · 2400×1080 · 最高 120Hz · 峰值亮度 2100nits",
        chip="天玑 7025-Ultra（台积电 6nm，八核最高 2.5GHz）",
        cameraRear="5000 万像素索尼大光圈主摄（f/1.59，4in1 1.6μm，OIS+EIS）+ 200 万像素景深镜头",
        cameraFront="1600 万像素前置镜头（官网参数页未公布光圈/焦距）",
        battery="5110mAh（典型值）/ 5010mAh（额定值）",
        charging="45W 有线快充（标配 45W 充电器）",
        weight="190g",
        storage="6GB+128GB / 8GB+128GB / 8GB+256GB / 12GB+256GB",
        storageOptions=["6GB+128GB", "8GB+128GB", "8GB+256GB", "12GB+256GB"],
        os="Xiaomi HyperOS",
        dims="162.4 × 75.7 × 7.99mm",
        price=1099, quote="6GB+128GB",
        price_text="发布会口径首销价（6GB+128GB 首销 1099元，定价 1199元；8GB+128GB 首销 1199元、8GB+256GB 首销 1399元、12GB+256GB 首销 1599元，首销期 9.26–10.07 全版本闪降 100元），非当前售价；官网参数页不列价格",
        date_display="2024年9月26日发布并开售（媒体口径）", launch_month="2024-09",
        date_reason="小米官网 REDMI Note 14 参数页不含上市/开售日期字段；该机于 2024年9月26日 Redmi Note 14 系列发布会发布并于当日 19:35 开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://m.zol.com.cn/article/9034450.html",
                    "https://www.ceweekly.cn/company/2024/0927/456277.html"],
        price_ev=("中关村在线 2024-09-26：Redmi Note 14 5G 共有四个内存版本——6GB+128GB 1199 元、8GB+128GB 1299 元、"
                  "8GB+256GB 1499 元、12GB+256GB 1699 元，首销期间（9.26-10.07）全版本闪降 100 元；"
                  "中国经济周刊 2024-09-27：Redmi Note 14 5G 售价 1199 元起，新品首销期间全版本闪降 100 元。"),
        price_src_name="中关村在线 / 中国经济周刊（口径一致：6GB+128GB 定价 1199 元、首销 1099 元）",
        frags={
            "屏幕": ["尺寸：6.67 英寸", "分辨率：2400 × 1080", "峰值亮度：2100nits", "刷新率：最高支持 120Hz"],
            "处理器": ["天玑 7025-Ultra", "台积电 6nm 工艺制程", "CPU：八核处理器，最高主频 2.5 GHz"],
            "影像": ["5000 万索尼大光圈主摄", "50MP｜f/1.59｜4in1后1.6μm｜OIS+EIS 防抖", "200 万像素景深镜头", "1600 万像素前置镜头"],
            "电池": ["5110mAh（typ）/ 5010mAh（min）"],
            "充电": ["标配 45W 充电器"],
            "重量": ["重量：190g"],
            "容量组合": ["12GB+256GB最高可选", "8GB+256GB", "8GB+128GB", "6GB+128GB", "LPDDR4X 内存 + UFS2.2 闪存"],
        },
    ),
    # ================= 7. REDMI Turbo 3 =================
    dict(
        id="xiaomi-turbo-3", name="REDMI Turbo 3", snap="redmi_turbo3",
        spec_url="https://www.mi.com/prod/redmi-turbo-3/specs",
        spec_name="小米官网 REDMI Turbo 3 参数页",
        type="中端性能", bestFor=["性能游戏", "轻薄", "性价比"],
        selling="REDMI Turbo 3（第三代骁龙8s + 6.67 英寸 1.5K + 5000mAh + 90W）",
        display="6.67 英寸 OLED 直屏 · 2712×1220 · 最高 120Hz · 峰值亮度 2400nit",
        chip="第三代骁龙8s（台积电 4nm，八核最高 3.0GHz，Adreno GPU）",
        cameraRear="5000 万像素索尼 LYT-600 主摄（1/1.95 英寸，F1.59，OIS+EIS）+ 800 万像素超广角",
        cameraFront="2000 万像素高清人像相机（官网参数页未公布光圈/焦距）",
        battery="5000mAh（典型值）/ 4880mAh（额定值）",
        charging="90W 有线快充（支持 QC3+ / PD2.0 / PD3.0，标配 90W 充电器）",
        weight="179g",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        os="小米澎湃OS",
        dims="160.5 × 74.4 × 7.8mm",
        price=1999, quote="12GB+256GB",
        price_text="发布会口径建议零售价（12GB+256GB 1999元；12GB+512GB 2299元、16GB+512GB 2499元、16GB+1TB 2799元），非当前售价；官网参数页不列价格",
        date_display="2024年4月10日发布，4月15日10点开售（媒体口径）", launch_month="2024-04",
        date_reason="小米官网 REDMI Turbo 3 参数页不含上市/开售日期字段；该机于 2024年4月10日 Turbo 系列发布会发布、4月15日10点全渠道开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/0/761/77.htm",
                    "https://finance.sina.cn/tech/2024-04-10/detail-inarkfqn1823703.d.html"],
        price_ev=("IT之家 2024-04-10：Redmi Turbo 3 发布，12+256GB 1999 元、12+512GB 2299 元、16+512GB 2499 元、"
                  "16+1TB 2799 元，4月15日10点开售；新浪科技 2024-04-10：Turbo 3 售价 1999 元起，"
                  "12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB 建议零售价分别为 1999 元、2299 元、2499 元、2799 元。"),
        price_src_name="IT之家 / 新浪科技（口径一致：12GB+256GB 1999 元）",
        frags={
            "屏幕": ["尺寸：6.67 英寸", "分辨率：2712*1220", "峰值亮度：2400nit", "显示帧率：最高 120Hz"],
            "处理器": ["台积电 4nm 工艺制程", "CPU：八核处理器，最高主频 3.0GHz", "GPU：Adreno GPU", "第三代骁龙®8s 移动平台"],
            "影像": ["Sony’s LYT-600", "F1.59 大光圈", "800万像素 超广角镜头", "前置 2000 万像素高清人像相机"],
            "电池": ["5000 mAh(typ) / 4880mAh(min)"],
            "充电": ["90W 有线快充", "标配 90W 充电器，兼容 PD 充电协议"],
            "重量": ["重量：179g"],
            "容量组合": ["内存：12GB / 16GB", "存储：256GB / 512GB / 1TB", "16GB + 1TB 最高可选"],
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
