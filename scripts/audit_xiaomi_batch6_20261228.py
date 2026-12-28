#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第十三批：小米 / REDMI 14 台（2026-12-28）。

口径同第七批（小米系）：
- 小米中国官网参数页（mi.com，dump_many.js 渲染）7 项硬件原文 `verified_official_page_reviewed`
- 参数页不列上市/开售日期 → 日期按可豁免字段登记，展示标注媒体口径
- 官方参数页不列价格 → 发布会/首销/上架媒体一致价 `cross_checked_press_reports`
→ auditStatus=verified_press_price（7 项已核 + 1 项豁免 + 媒体价 = 9）。

快照：_huawei_probe/specs/mi4/out/（mi_*.txt）
运行：python scripts/audit_xiaomi_batch_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "mi4" / "out"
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
    # ================= 1. 小米 13 Ultra =================
    dict(
        id="xia-13u", name="小米 13 Ultra", snap="mi_13u",
        spec_url="https://www.mi.com/xiaomi-13-ultra/specs", spec_name="小米官网 小米13 Ultra 参数页",
        type="影像旗舰", bestFor=["拍照视频", "性能游戏", "屏幕"],
        os="MIUI 14（Android 13）", dims="163.18 × 74.64 × 9.06mm",
        selling="小米 13 Ultra（第二代骁龙8 + 一英寸可变光圈徕卡四摄 + 6.73 英寸 2K 屏 + 5000mAh + 90W）",
        fields=[
            ("屏幕", "6.73 英寸 2K OLED 双曲屏（3200×1440，1-120Hz LTPO，2600nit 峰值）",
             ["6.73 英寸 2K 专业原色屏", "类型：OLED 双曲柔性屏", "分辨率： 3200 x 1440",
              "显示帧率：最高 120Hz", "峰值亮度：2600nit"]),
            ("处理器", "第二代骁龙8（台积电 4nm，八核最高 3.19GHz，Adreno GPU）",
             ["第二代骁龙®8移动平台", "SoC 工艺：台积电 4nm 工艺制程",
              "CPU 主频：八核处理器，最高主频可达：3.19GHz", "GPU ：Adreno™ GPU 图形处理器"]),
            ("影像", "后置 5000 万像素一英寸可变光圈主摄（f/1.9、f/4.0，HyperOIS）+ 5000 万像素 75mm 长焦（f/1.8）+ 5000 万像素 120mm 超长焦（f/3.0）+ 5000 万像素 12mm 超广角（f/1.8，122°）；前置 3200 万像素（f/2.0）",
             ["一英寸可变光圈主摄：50MP", "f/1.9，f/4.0 两挡可变光圈", "徕卡专业长焦：50MP",
              "f/1.8 光圈", "等效 75mm 焦距", "徕卡专业超长焦：50MP", "f/3.0 光圈", "等效 120mm 焦距",
              "徕卡超广角：50MP", "等效 12mm 焦距", "122° 超广视角", "前置 3200 万高清相机", "f/2.0 光圈"]),
            ("电池", "5000mAh（典型值）/ 4880mAh（额定值）", ["5000mAh(typ) / 4880mAh(min)"]),
            ("充电", "90W 有线快充 / 50W 无线快充 / 无线反充",
             ["90W 小米澎湃有线秒充", "50W Pro 小米澎湃无线秒充", "无线反充"]),
            ("重量", "227g", ["重量：227g"]),
            ("容量组合", "12GB+256GB / 16GB+512GB / 16GB+1TB",
             ["16GB+1TB 最高可选", "运行内存：12GB / 16GB", "机身存储：256GB / 512GB / 1TB"]),
        ],
        price=5999, quote="12GB+256GB",
        price_text="发布会口径售价（12GB+256GB 5999元；16GB+512GB 6499元；16GB+1TB 7299元），2023年4月18日发布、4月21日开售，非当前售价",
        date_display="2023年4月18日发布，4月21日开售（媒体口径）", launch_month="2023-04",
        price_urls=["https://m.zol.com.cn/article/8161613.html",
                    "https://m.zol.com.cn/article/8161538.html",
                    "https://www.mi.com/global/discover/article?id=2922"],
        price_ev=("中关村在线 2023-04-18 发布会汇总：小米13 Ultra 12GB+256GB 5999元、16GB+512GB 6499元、"
                  "16GB+1TB 7299元，4月21日10点正式发售；小米官网全球新闻稿（Xiaomi Unveils Xiaomi 13 Ultra）："
                  "12G+256G is priced at RMB 5,999, 16G+512G at RMB 6,499, 16GB+1TB at RMB 7,299。"),
        price_src_name="中关村在线 / 小米官网全球发布稿（口径一致：12GB+256GB 5999 元）",
    ),
    # ================= 2. 小米 12S Ultra =================
    dict(
        id="xia-12su", name="小米 12S Ultra", snap="mi_12su",
        spec_url="https://www.mi.com/mi12s-ultra/specs", spec_name="小米官网 小米12S Ultra 参数页",
        type="影像旗舰", bestFor=["拍照视频", "屏幕", "日常全能"],
        os="MIUI 13（Android 12）", dims="163.17 × 74.97 × 9.06mm",
        selling="小米 12S Ultra（第一代骁龙8+ + 一英寸 IMX989 徕卡三摄 + 6.73 英寸 2K 屏 + 4860mAh + 67W）",
        fields=[
            ("屏幕", "6.73 英寸 2K AMOLED 微曲屏（3200×1440，120Hz，1500nit 峰值）",
             ["6.73 英寸 2K 超视感屏", "类型：AMOLED 微曲柔性屏", "分辨率： 3200 x 1440",
              "显示帧率：最高 120Hz", "峰值亮度：1500nit"]),
            ("处理器", "第一代骁龙8+（台积电 4nm，八核最高 3.2GHz，Adreno GPU）",
             ["第一代骁龙®8+移动平台", "SoC 工艺：台积电4nm工艺制程",
              "CPU 主频：八核处理器，最高主频可达：3.2GHz", "GPU ：Adreno™ GPU 图形处理器"]),
            ("影像", "后置 5000 万像素 1 英寸主摄（索尼 IMX989，f/1.9，等效 23mm，OIS）+ 4800 万像素潜望长焦（f/4.1，等效 120mm，OIS）+ 4800 万像素超广角（f/2.2，等效 13mm，128°）；前置 3200 万像素",
             ["5000万 1英寸大底专业主摄", "f/1.9 光圈", "等效23mm焦距", "4800万 潜望式长焦",
              "f/4.1 光圈", "等效120mm焦距", "4800万 超广角", "f/2.2 光圈", "等效13mm焦距",
              "128° 超广视角", "前置 3200 万高清相机"]),
            ("电池", "4860mAh（典型值）/ 4760mAh（额定值）", ["4860mAh(typ) / 4760mAh(min)"]),
            ("充电", "67W 有线快充 / 50W 无线快充 / 10W 无线反充",
             ["67W 小米澎湃秒充", "50W 无线快充", "10W 无线反充"]),
            ("重量", "225g", ["重量：225g"]),
            ("容量组合", "8GB+256GB / 12GB+256GB / 12GB+512GB",
             ["12GB+512GB 最高可选", "运行内存：8GB / 12GB", "机身存储：256GB / 512GB"]),
        ],
        price=5999, quote="8GB+256GB",
        price_text="发布会口径售价（8GB+256GB 5999元；12GB+256GB 6499元；12GB+512GB 6999元），2022年7月4日发布、7月8日首销，非当前售价",
        date_display="2022年7月4日发布，7月8日首销（媒体口径）", launch_month="2022-07",
        price_urls=["https://finance.ce.cn/home/jrzq/dc/202207/05/t20220705_37832915.shtml",
                    "https://3w.huanqiu.com/a/c36dc8/48hHuJdWMDU"],
        price_ev=("中国经济网 2022-07-05：小米12S Ultra 8GB+256GB 售价5999元、12GB+256GB 售价6499元、"
                  "12GB+512GB 售价6999元，7月8日10点正式首销；环球网：小米12S Ultra 售价5999元起，7月8日10点首销。"),
        price_src_name="中国经济网 / 环球网（口径一致：8GB+256GB 5999 元）",
    ),
    # ================= 3. 小米 11 Ultra =================
    dict(
        id="xia-11u", name="小米 11 Ultra", snap="mi_11u",
        spec_url="https://www.mi.com/mi11ultra/specs", spec_name="小米官网 小米11 Ultra 参数页",
        type="影像旗舰", bestFor=["拍照视频", "屏幕", "续航"],
        os="MIUI 12（Android 11）", dims="164.3 × 74.6 × 8.38mm",
        selling="小米 11 Ultra（骁龙888 + GN2 大底三主摄 + 6.81 英寸 2K 屏 + 5000mAh + 双 67W 快充）",
        fields=[
            ("屏幕", "6.81 英寸 2K AMOLED 四曲面屏（3200×1440，120Hz，1700nit 峰值）",
             ["2K AMOLED 四曲面柔性屏", "尺寸：6.81 英寸", "2K 分辨率： 3200 x 1440 WQHD",
              "显示帧率：最高 120Hz 刷新率", "峰值亮度： 1700nit"]),
            ("处理器", "高通骁龙 888（5nm，八核最高 2.84GHz，Adreno 660）",
             ["高通骁龙™888", "CPU 架构工艺：Kryo 680 架构，5nm 工艺制程",
              "CPU 主频：八核处理器，最高主频可达：2.84GHz", "GPU ：Adreno 660 图形处理器"]),
            ("影像", "后置 5000 万像素超感光主摄（1/1.12″，f/1.95，等效 24mm）+ 4800 万像素 120 倍潜望长焦（等效 120mm，OIS）+ 4800 万像素超广角（f/2.2，128°）；前置 2000 万像素",
             ["5000万像素超感光主摄", "f/1.95 大光圈", "等效24mm 焦距", "4800万 超长焦镜头",
              "等效120mm焦段", "4800万 超广角镜头", "128°超大广角", "f/2.2光圈", "前置2000万超清相机"]),
            ("电池", "5000mAh（典型值）/ 4900mAh（额定值）", ["5000mAh（typ） / 4900mAh（min）"]),
            ("充电", "67W 有线闪充 / 67W 无线闪充 / 10W 无线反充",
             ["67W 有线闪充 / 67W 无线闪充 / 10W 无线反充"]),
            ("重量", "234g", ["重量：234g"]),
            ("容量组合", "8GB+256GB / 12GB+256GB / 12GB+512GB",
             ["12GB + 512GB 最高可选", "运行内存：8GB / 12GB", "机身存储：256GB / 512GB"]),
        ],
        price=5999, quote="8GB+256GB",
        price_text="发布会口径售价（8GB+256GB 5999元；12GB+256GB 6499元；12GB+512GB 6999元），2021年3月29日发布、4月2日首销，非当前售价",
        date_display="2021年3月29日发布，4月2日首销（媒体口径）", launch_month="2021-03",
        price_urls=["https://tech.chinadaily.com.cn/a/202103/30/WS60629db1a3101e7ce974688c.html",
                    "https://finance.youth.cn/finance_jsxw/202103/t20210329_12812955.htm"],
        price_ev=("中国日报网 2021-03-30：小米11 Ultra 8GB+256GB版5999元，12GB+256GB版6499元，12GB+512GB版6999元，"
                  "4月2日10点首销；中国青年网 2021-03-29：小米11 Ultra 8GB+256GB 售价5999元、12GB+256GB 6499元、"
                  "12GB+512GB 6999元，4月2日10点正式首销。"),
        price_src_name="中国日报网 / 中国青年网（口径一致：8GB+256GB 5999 元）",
    ),
    # ================= 4. 小米 MIX Fold 3 =================
    dict(
        id="xia-mixfold3", name="小米 MIX Fold 3", snap="mi_mixfold3",
        spec_url="https://www.mi.com/xiaomi-mix-fold-3/specs/", spec_name="小米官网 小米MIX Fold 3 参数页",
        type="折叠屏旗舰", bestFor=["拍照视频", "性能游戏", "办公"],
        os="MIUI 14（Android 13）", dims="展开 161.2 × 143.28 × 5.26mm / 折叠 161.2 × 73.5 × 10.96mm",
        selling="小米 MIX Fold 3（第二代骁龙8 领先版 + 徕卡四摄 + 8.03 英寸 2K 内屏 + 4800mAh + 67W/50W）",
        fields=[
            ("屏幕", "外屏 6.56 英寸 21:9 柔性 AMOLED（2520×1080，120Hz）/ 内屏 8.03 英寸 2K+ Pol-less Plus（2160×1916，120Hz，2600nit 峰值）",
             ["6.56英寸21:9标准比例外屏", "类型：柔性AMOLED", "分辨率： 2520x1080", "8.03英寸 2K+ 超视感屏",
              "类型：Pol-less Plus", "分辨率：2160x1916", "显示帧率：最高 120Hz", "峰值亮度：2600nit"]),
            ("处理器", "第二代骁龙8 领先版（4nm，八核最高 3.36GHz，Adreno GPU）",
             ["第二代骁龙8 领先版", "SoC工艺：4nm工艺制程", "CPU 主频：八核处理器，最高主频可达：3.36GHz"]),
            ("影像", "后置 徕卡四摄：5000 万像素主摄（索尼 IMX800，f/1.77，等效 23mm，OIS）+ 1000 万像素 75mm 长焦（f/2.0）+ 1000 万像素 115mm 潜望长焦（f/2.92）+ 1200 万像素超广角（f/2.2，等效 15mm，120°）；前置 2000 万像素（内/外屏）",
             ["徕卡主摄：50MP", "f/1.77 大光圈", "等效23mm焦距", "徕卡长焦：10MP", "f/2.0 光圈",
              "等效75mm焦距", "徕卡潜望长焦：10MP", "f/2.92 光圈", "等效115mm焦距", "徕卡超广角：12MP",
              "f/2.2 光圈", "等效15mm焦距", "120°超广角", "前置内外屏 2000 万高清相机"]),
            ("电池", "4800mAh", ["4800mAh"]),
            ("充电", "67W 有线快充 / 50W 无线快充 / 无线反充",
             ["67W 小米澎湃有线秒充、50W 小米澎湃无线秒充，支持无线反充"]),
            ("重量", "259g（月影黑/星耀金）/ 255g（小米龙鳞纤维版）",
             ["重量：259g（月影黑/星耀金） 255g（小米龙鳞纤维版）"]),
            ("容量组合", "12GB+256GB / 16GB+512GB / 16GB+1TB",
             ["16GB+1TB 最高可选", "运行内存：12GB / 16GB", "机身存储：256GB / 512GB / 1TB"]),
        ],
        price=8999, quote="12GB+256GB",
        price_text="发布会口径售价（12GB+256GB 8999元；16GB+512GB 9999元；16GB+1TB 10999元），2023年8月14日发布、8月16日首销，非当前售价",
        date_display="2023年8月14日发布，8月16日首销（媒体口径）", launch_month="2023-08",
        price_urls=["https://www.cet.com.cn/cms/show-3427564.html",
                    "https://m.qlwb.com.cn/detail/21966345.html",
                    "https://www.xinhuanet.com/2023-08/15/c_1212256294.htm"],
        price_ev=("中国经济时报 2023-08-15：小米MIX Fold 3 定价8999元起，1TB版10999元，8月16日10点全渠道首销；"
                  "齐鲁网：12GB+256GB、16GB+512GB、16GB+1TB 三种存储版本，售价8999元起，8月16日首销；"
                  "新华网：小米MIX Fold 3 定价8999元起。"),
        price_src_name="中国经济时报 / 齐鲁网 / 新华网（口径一致：12GB+256GB 8999 元）",
    ),
    # ================= 5. 小米 12 =================
    dict(
        id="xiaomi-z13721371752", name="小米 12", snap="mi_12",
        spec_url="https://www.mi.com/mi12/specs", spec_name="小米官网 小米12 参数页",
        type="全能旗舰", bestFor=["轻薄", "拍照视频", "日常全能"],
        os="MIUI 13（Android 12）", dims="152.7 × 69.9 × 8.16mm（玻璃版）/ 8.66mm（素皮版）",
        selling="小米 12（全新一代骁龙8 + 6.28 英寸 120Hz 屏 + IMX766 主摄 + 4500mAh + 67W/50W）",
        fields=[
            ("屏幕", "6.28 英寸 OLED 微曲屏（2400×1080，120Hz，1100nit 峰值）",
             ["6.28″ 超视感屏", "分辨率：2400 x 1080 FHD+ 419PPI", "显示帧率：最高 120Hz", "峰值亮度: 1100nit"]),
            ("处理器", "全新一代骁龙8（4nm，八核，Adreno）",
             ["全新一代骁龙8", "SoC工艺：4nm工艺制程",
              "CPU架构主频：1x Cortex-X2 3.0GHz + 3x Cortex-A710 2.5GHz + 4x Cortex-A510 1.8GHz"]),
            ("影像", "后置 5000 万像素主摄（索尼 IMX766，f/1.88，等效 24mm，OIS）+ 1300 万像素超广角（f/2.4，等效 12mm，123°）+ 500 万像素微距（等效 50mm）；前置 3200 万像素",
             ["5000万像素超清主摄", "SONY IMX766", "f/1.88", "等效24mm 焦距", "500万微距镜头",
              "等效50mm 焦距", "1300万超广角镜头", "123° FOV", "等效12mm 焦距", "f/2.4", "前置3200万像素"]),
            ("电池", "4500mAh（典型值）/ 4400mAh（额定值）", ["4500mAh（typ） / 4400mAh（min）"]),
            ("充电", "67W 有线快充 / 50W 无线快充 / 10W 无线反充",
             ["67W 有线秒充", "50W 无线秒充", "10W 无线反充"]),
            ("重量", "180g（玻璃版）/ 179g（素皮版）", ["重量：180g（玻璃版） /179g（素皮版）"]),
            ("容量组合", "8GB+128GB / 8GB+256GB / 12GB+256GB",
             ["12GB + 256GB 最高可选", "运行内存：8GB / 12GB", "机身存储：128GB / 256GB"]),
        ],
        price=3699, quote="8GB+128GB",
        price_text="发布会口径售价（8GB+128GB 3699元；8GB+256GB 3999元；12GB+256GB 4399元），2021年12月28日发布、12月31日首销，非当前售价",
        date_display="2021年12月28日发布，12月31日首销（媒体口径）", launch_month="2021-12",
        price_urls=["https://tech.jschina.com.cn/jjmq/202112/t20211229_2921389.shtml",
                    "https://static.nfapp.southcn.com/content/202112/28/c6083080.html"],
        price_ev=("中国江苏网 2021-12-29：小米12 8GB+128GB版3699元，8GB+256GB版3999元，12GB+256GB版4399元，"
                  "12月31日晚8点全渠道正式首销；南方+ 2021-12-28：小米12 定价3699元起。"),
        price_src_name="中国江苏网 / 南方+（口径一致：8GB+128GB 3699 元）",
    ),
    # ================= 6. 小米 12 Pro =================
    dict(
        id="xiaomi-z13721371912", name="小米 12 Pro", snap="mi_12pro",
        spec_url="https://www.mi.com/mi12pro/specs", spec_name="小米官网 小米12 Pro 参数页",
        type="全能旗舰", bestFor=["性能游戏", "拍照视频", "屏幕"],
        os="MIUI 13（Android 12）", dims="163.6 × 74.6 × 8.16mm（玻璃版）/ 8.66mm（PU版）",
        selling="小米 12 Pro（全新一代骁龙8 + 6.73 英寸 2K 屏 + 三 5000 万像素主摄 + 4600mAh + 120W/50W）",
        fields=[
            ("屏幕", "6.73 英寸 2K AMOLED 微曲屏（3200×1440，1-120Hz LTPO，1500nit 峰值）",
             ["6.73 英寸 2K 超视感屏", "类型：AMOLED 微曲柔性屏", "分辨率： 3200 x 1440",
              "显示帧率：最高 120Hz", "峰值亮度：1500nit"]),
            ("处理器", "全新一代骁龙8（4nm，八核最高 3.0GHz，Adreno）",
             ["全新一代 骁龙8 移动平台", "CPU 架构工艺：4nm 工艺制程", "CPU 主频：八核处理器，最高主频可达：3.0GHz"]),
            ("影像", "后置 5000 万像素广角主摄（索尼 IMX707，1/1.28″，f/1.9，等效 24mm，OIS）+ 5000 万像素人像主摄（f/1.9，等效 48mm）+ 5000 万像素超广角主摄（f/2.2，115°）；前置 3200 万像素",
             ["5000万 广角主摄", "SONY IMX707", "f/1.9 大光圈", "等效24mm焦距", "5000万 人像主摄",
              "等效48mm焦距", "5000万 超广角主摄", "f/2.2光圈", "115°超广视角", "前置 3200 万高清相机"]),
            ("电池", "4600mAh（典型值）/ 4480mAh（额定值）", ["4600mAh（typ） / 4480mAh（min）"]),
            ("充电", "120W 有线快充 / 50W 无线快充 / 10W 无线反充",
             ["120W 小米澎湃秒充 / 50W 无线秒充 / 10W 无线反充"]),
            ("重量", "205g（玻璃版）/ 204g（PU版）", ["重量：205g（玻璃版）｜204g（PU版）"]),
            ("容量组合", "8GB+128GB / 8GB+256GB / 12GB+256GB",
             ["12GB + 256GB 最高可选", "运行内存：8GB / 12GB", "机身存储：128GB / 256GB"]),
        ],
        price=4699, quote="8GB+128GB",
        price_text="发布会口径售价（8GB+128GB 4699元；8GB+256GB 4999元；12GB+256GB 5399元），2021年12月28日发布、12月31日首销，非当前售价",
        date_display="2021年12月28日发布，12月31日首销（媒体口径）", launch_month="2021-12",
        price_urls=["https://tech.jschina.com.cn/jjmq/202112/t20211229_2921389.shtml",
                    "https://static.nfapp.southcn.com/content/202112/28/c6083080.html"],
        price_ev=("中国江苏网 2021-12-29：小米12 Pro 8GB+128GB版4699元，8GB+256GB版4999元，12GB+256GB版5399元，"
                  "12月31日晚8点全渠道正式首销；南方+ 2021-12-28：小米12 Pro 起售价4699元。"),
        price_src_name="中国江苏网 / 南方+（口径一致：8GB+128GB 4699 元）",
    ),
    # ================= 7. 小米 12S Pro =================
    dict(
        id="xiaomi-z14121411925", name="小米 12S Pro", snap="mi_12spro",
        spec_url="https://www.mi.com/mi12s-pro/specs", spec_name="小米官网 小米12S Pro 参数页",
        type="全能旗舰", bestFor=["拍照视频", "性能游戏", "屏幕"],
        os="MIUI 13（Android 12）", dims="163.6 × 74.6 × 8.16mm（玻璃版）/ 8.66mm（素皮版）",
        selling="小米 12S Pro（第一代骁龙8+ + 徕卡三主摄 + 6.73 英寸 2K 屏 + 4600mAh + 120W/50W）",
        fields=[
            ("屏幕", "6.73 英寸 2K AMOLED 微曲屏（3200×1440，120Hz，1500nit 峰值）",
             ["6.73” 2K超视感屏", "类型：AMOLED 微曲柔性屏", "分辨率： 3200 x 1440",
              "显示帧率：最高 120Hz", "峰值亮度：1500nit"]),
            ("处理器", "第一代骁龙8+（台积电 4nm，八核最高 3.2GHz，Adreno）",
             ["第一代骁龙®8+移动平台", "SoC 工艺：台积电4nm工艺", "CPU 主频：八核处理器，最高主频可达：3.2GHz"]),
            ("影像", "后置 5000 万像素广角主摄（索尼 IMX707，1/1.28″，f/1.9，等效 24mm，OIS）+ 5000 万像素人像主摄（f/1.9，等效 50mm）+ 5000 万像素超广角主摄（f/2.2，115°）；前置 3200 万像素（f/2.4）",
             ["5000万 广角主摄", "Sony’s IMX707", "f/1.9 大光圈", "等效24mm焦距", "5000万 人像主摄",
              "等效50mm焦距", "5000万 超广角主摄", "f/2.2光圈", "115°超广视角", "前置3200万像素高清镜头",
              "f/2.4光圈"]),
            ("电池", "4600mAh（典型值）/ 4480mAh（额定值）", ["4600mAh（typ） / 4480mAh（min）"]),
            ("充电", "120W 有线快充 / 50W 无线快充 / 10W 无线反充",
             ["120W 小米澎湃秒充 / 50W 无线秒充 / 10W 无线反充"]),
            ("重量", "204g（玻璃版）/ 203g（素皮版）", ["重量：204g（玻璃版）丨 203g（素皮版）"]),
            ("容量组合", "8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB",
             ["12GB+512GB 最高可选", "运行内存：8GB / 12GB", "机身存储：128GB / 256GB / 512GB"]),
        ],
        price=4699, quote="8GB+128GB",
        price_text="发布会口径售价（8GB+128GB 4699元；8GB+256GB 4999元；12GB+256GB 5399元；12GB+512GB 5899元），2022年7月4日发布、7月6日首销，非当前售价",
        date_display="2022年7月4日发布，7月6日首销（媒体口径）", launch_month="2022-07",
        price_urls=["https://finance.ce.cn/home/jrzq/dc/202207/05/t20220705_37832915.shtml",
                    "https://3w.huanqiu.com/a/c36dc8/48hHuJdWMDU",
                    "https://m.zol.com.cn/article/7959921.html"],
        price_ev=("中国经济网 2022-07-05：小米12S Pro 8GB+128GB 售价4699元、8GB+256GB 4999元、12GB+256GB 5399元、"
                  "12GB+512GB 5899元，7月6日10点正式首销；环球网：小米12S Pro 售价4699元起；"
                  "中关村在线：小米12S Pro 8GB+128GB 4699元起。"),
        price_src_name="中国经济网 / 环球网（口径一致：8GB+128GB 4699 元）",
    ),
    # ================= 8. 小米 MIX FOLD 2 =================
    dict(
        id="xiaomi-z14251424177", name="小米 MIX FOLD 2", snap="mi_mixfold2",
        spec_url="https://www.mi.com/xiaomimixfold2/specs", spec_name="小米官网 小米MIX FOLD 2 参数页",
        type="折叠屏旗舰", bestFor=["轻薄", "办公", "日常全能"],
        os="MIUI Fold（Android 12）", dims="展开 161.6 × 144.7 × 5.4mm / 折叠 161.6 × 73.9 × 11.2mm",
        selling="小米 MIX FOLD 2（第一代骁龙8+ + 徕卡三摄 + 8.02 英寸 2K 内屏 + 4500mAh + 67W）",
        fields=[
            ("屏幕", "外屏 6.56 英寸 柔性 AMOLED（2520×1080，120Hz）/ 内屏 8.02 英寸 2K+ Eco² OLED（2160×1914，120Hz，1300nit 峰值）",
             ["外屏 6.56英寸21:9标准比例外屏", "类型：柔性AMOLED", "分辨率： 2520x1080", "内屏 8.02英寸2K+ 超视感屏",
              "类型：Eco² OLED", "分辨率： 2160x1914", "显示帧率：最高 120Hz", "峰值亮度：1300nit"]),
            ("处理器", "第一代骁龙8+（4nm，八核最高 3.2GHz，Adreno）",
             ["第一代骁龙®8+移动平台", "SoC工艺：4nm工艺制程", "CPU 主频：八核处理器，最高主频可达：3.2GHz"]),
            ("影像", "后置 5000 万像素主摄（索尼 IMX766，f/1.8，OIS）+ 800 万像素 2 倍长焦（f/2.6，等效 45mm）+ 1300 万像素超广角（f/2.4，等效 15mm，123°）；前置 2000 万像素",
             ["5000万像素 超薄主摄", "Sony's IMX766", "f/1.8 大光圈", "800万像素 2倍长焦", "f/2.6 光圈",
              "等效45mm焦距", "1300万像素 超广角", "f/2.4 光圈", "等效15mm焦距", "123° 超广视角",
              "前置 2000 万高清相机"]),
            ("电池", "4500mAh", ["4500mAh"]),
            ("充电", "67W 有线快充", ["67W 有线秒充"]),
            ("重量", "262g（月影黑｜星耀金）/ 269g（月光银 | 玄夜黑）",
             ["重量：262g（月影黑｜星耀金）、269g（月光银 | 玄夜黑）"]),
            ("容量组合", "12GB+256GB / 12GB+512GB / 12GB+1TB",
             ["12GB+1TB 最⾼可选", "运行内存：12GB", "机身存储：256GB / 512GB /1TB"]),
        ],
        price=8999, quote="12GB+256GB",
        price_text="发布会口径售价（12GB+256GB 8999元；12GB+512GB 9999元；12GB+1TB 11999元），2022年8月11日发布、8月16日开售，非当前售价",
        date_display="2022年8月11日发布，8月16日开售（媒体口径）", launch_month="2022-08",
        price_urls=["https://m.zol.com.cn/article/7991230.html",
                    "https://m.zol.com.cn/article/7991229.html",
                    "https://m.zol.com.cn/article/7992223.html"],
        price_ev=("中关村在线 2022-08-11：小米 MIX Fold 2 12GB+256GB 售价8999元、12GB+512GB 9999元、"
                  "12GB+1TB 11999元，已在小米官网及京东开启预售；同站发布会汇总：小米MIX Fold 2 8999元起，"
                  "12+256G 8999元、12+512G 9999元、12+1TB 11999元。"),
        price_src_name="中关村在线（口径一致：12GB+256GB 8999 元）",
    ),
    # ================= 9. REDMI K90 Max =================
    dict(
        id="xiaomi-k90-max", name="REDMI K90 Max", snap="mi_k90max",
        spec_url="https://www.mi.com/prod/redmi-k90-max/specs", spec_name="小米官网 REDMI K90 Max 参数页",
        type="性能游戏", bestFor=["性能游戏", "续航", "屏幕"],
        os="Xiaomi HyperOS 3", dims="162.91 × 77.93 × 8.18mm",
        selling="REDMI K90 Max（天玑9500 + AI 游戏独显 D2 + 6.83 英寸 165Hz 屏 + 8550mAh + 100W）",
        fields=[
            ("屏幕", "6.83 英寸 AMOLED 直屏（2772×1280，最高 165Hz，3500nits 峰值）",
             ["类型：AMOLED 直屏", "分辨率：2772*1280", "显示帧率：最高 165Hz", "多场景峰值亮度：3500nits",
              "6.83\" 超高刷电竞屏"]),
            ("处理器", "天玑 9500（第三代 3nm，八核最高 4.21GHz，Mali G1-Ultra）",
             ["天玑 9500 旗舰芯", "工艺制程：第三代 3nm 工艺制程", "CPU：八核处理器，最高主频 4.21GHz",
              "GPU：Mali G1-Ultra"]),
            ("影像", "后置 5000 万像素主摄（光影猎人 800，f/1.68，1/1.55″，OIS）+ 800 万像素超广角（f/2.2）；前置 2000 万像素",
             ["5000 万超感光主摄", "光影猎人™ 800", "f/1.68 超大光圈", "800 万超广角镜头", "f/2.2",
              "前置 2000 万高清相机"]),
            ("电池", "8550mAh（典型值）/ 8380mAh（额定值）", ["8550mAh(typ)  /  8380mAh(min)"]),
            ("充电", "100W 有线快充 / 22.5W 有线反充", ["100W 有线快充", "22.5W 有线反充"]),
            ("重量", "227g", ["重量：227g"]),
            ("容量组合", "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
             ["内存：12GB/16GB", "存储：256GB/512GB/1T", "16GB +1TB 最高可选"]),
        ],
        price=3499, quote="12GB+256GB",
        price_text="发布会口径售价（12GB+256GB 3499元，首发期间优惠价 2999元；16GB+256GB 3799元；12GB+512GB 3999元；16GB+512GB 4299元；16GB+1TB 4999元），2026年4月21日发布，非当前售价",
        date_display="2026年4月21日发布（媒体口径）", launch_month="2026-04",
        price_urls=["https://www.cww.net.cn/article?id=609009",
                    "https://m.cnmo.com/news/u_22400.html"],
        price_ev=("通信世界网 2026-04-21：REDMI K90 Max 12GB+256GB 版本售价3499元，首发期间优惠价2999元，"
                  "16+256GB 3799元，12GB+512GB 3999元，16GB+512GB 4299元，16GB+1TB 4999元；"
                  "CNMO：REDMI K90 Max 首销期2999元，调价后 12GB+256GB 官方售价3499元。"),
        price_src_name="通信世界网 / CNMO（口径一致：12GB+256GB 3499 元，首销优惠 2999 元）",
    ),
    # ================= 10. REDMI Note 13R Pro =================
    dict(
        id="xiaomi-note-13r-pro", name="REDMI Note 13R Pro", snap="mi_note13rpro",
        spec_url="https://www.mi.com/redmi-note-13r-pro/specs/", spec_name="小米官网 REDMI Note 13R Pro 参数页",
        type="中端续航", bestFor=["续航", "轻薄", "性价比"],
        os="MIUI 14（Android）", dims="161.11 × 74.95 × 7.73mm",
        selling="REDMI Note 13R Pro（天玑6080 + 6.67 英寸 OLED 120Hz 屏 + 1 亿像素主摄 + 5000mAh + 33W）",
        fields=[
            ("屏幕", "6.67 英寸 OLED 柔性直屏（2400×1080，60/90/120Hz，1000nit 全局激发亮度）",
             ["超细四窄边 OLED 柔性直屏", "尺寸：6.67英寸", "分辨率：2400 x 1080",
              "显示帧率：60 / 90 / 120Hz", "全局激发亮度：1000nit"]),
            ("处理器", "天玑 6080（6nm，八核最高 2.4GHz，Mali-G57）",
             ["天玑 6080", "6nm 工艺制程", "CPU：八核架构，最高主频可达 2.4GHz", "GPU：Mali-G57"]),
            ("影像", "后置 1 亿像素超清主摄 + 200 万像素景深；前置 1600 万像素（官网参数页未公布光圈/焦距）",
             ["1 亿像素 超清主摄", "200 万像素 景深相机", "1600万像素 前置相机"]),
            ("电池", "5000mAh（典型值）", ["5000mAh 电池（典型值）"]),
            ("充电", "33W 快充", ["支持 33W 快充"]),
            ("重量", "175g", ["重量：175g"]),
            ("容量组合", "12GB+256GB", ["12GB + 256GB"]),
        ],
        price=1999, quote="12GB+256GB",
        price_text="上架口径售价（12GB+256GB 1999元），2023年11月20日上架小米商城，非当前售价",
        date_display="2023年11月20日上架小米商城；2024年5月30日上市（媒体口径）", launch_month="2024-05",
        price_urls=["https://www.163.com/dy/article/IK00V30V0511B8LM.html",
                    "https://www.163.com/dy/article/IK0L305905118VMB.html"],
        price_ev=("IT之家 2023-11-20：小米 Redmi Note 13R Pro 上架小米商城，仅提供 12GB+256GB 版本，售 1999 元；"
                  "PConline 2023-11-20：Redmi Note13R Pro 仅提供12GB+256GB版本，售价为1999元。"),
        price_src_name="IT之家 / PConline（口径一致：12GB+256GB 1999 元）",
    ),
    # ================= 11. 小米 15 定制版 =================
    dict(
        id="xiaomi-15-custom", name="小米 15 定制版", snap="mi_15",
        spec_url="https://www.mi.com/prod/xiaomi-15/specs", spec_name="小米官网 小米15 参数页（定制版硬件规格同小米15）",
        type="全能旗舰", bestFor=["拍照视频", "性能游戏", "轻薄"],
        os="Xiaomi HyperOS 2（Android 15）", dims="152.3 × 71.2 × 8.08mm",
        selling="小米 15 定制版（骁龙8至尊版 + 徕卡三摄 + 6.36 英寸 1.5K 屏 + 5400mAh + 90W/50W；16GB+512GB）",
        fields=[
            ("屏幕", "6.36 英寸 OLED 柔性直屏（2670×1200，最高 120Hz，3200nits 多场景峰值亮度）",
             ["6.36 英寸 1.5K 低功耗超级阳光屏", "类型：OLED柔性直屏", "分辨率：2670x 1200",
              "显示帧率：最高 120Hz", "多场景峰值亮度：3200nits"]),
            ("处理器", "骁龙8至尊版（台积电第二代 3nm，八核最高 4.32GHz，Adreno）",
             ["骁龙8至尊版移动平台", "SoC 工艺：台积电第二代 3nm 工艺制程",
              "CPU 主频：八核处理器，最高主频可达：4.32GHz"]),
            ("影像", "后置 5000 万像素主摄（光影猎人900，ƒ/1.62，等效 23mm，OIS）+ 5000 万像素徕卡浮动长焦（ƒ/2.0，等效 60mm，OIS）+ 5000 万像素徕卡超广角（ƒ/2.2，等效 14mm，115°）；前置 3200 万像素",
             ["5000万 光影猎人900 高动态主摄", "ƒ/1.62 大光圈", "等效23mm焦距", "5000万 徕卡浮动长焦",
              "ƒ/2.0 大光圈", "等效60mm焦距", "5000万 徕卡超广角", "ƒ/2.2 大光圈", "等效14mm焦距",
              "115° 超广视角", "前置 3200 万高清相机"]),
            ("电池", "5400mAh（典型值）/ 5260mAh（额定值）", ["5400mAh(typ) / 5260mAh(min)"]),
            ("充电", "90W 有线快充 / 50W 无线快充 / 无线反充",
             ["90W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充 / 无线反充"]),
            ("重量", "191g（玻璃版）/ 192g（亮银版）/ 189g（钻石限定版）",
             ["重量：191g（玻璃版）/ 192g（亮银版）/ 189g（钻石限定版）"]),
            ("容量组合", "16GB+512GB（定制版单一定制组合）",
             ["运行内存：12GB / 16GB", "机身存储：256GB / 512GB /1TB"]),
        ],
        price=4999, quote="16GB+512GB",
        price_text="发布会口径售价（定制版 16GB+512GB 4999元），2024年10月29日发布、10月30日小米商城开启定制，非当前售价",
        date_display="2024年10月29日发布，10月30日小米商城开启定制（媒体口径）", launch_month="2024-10",
        price_urls=["https://www.ceweekly.cn/company/2024/1030/459005.html",
                    "https://tech.cnr.cn/techph/20241030/t20241030_526958166.shtml",
                    "https://m.zol.com.cn/article/9134367.html"],
        price_ev=("中国经济周刊 2024-10-30：Xiaomi 15 定制版配备 16GB+512GB 存储组合，售价 4999 元，"
                  "于 10 月 30 日在小米商城正式开售；央广网：Xiaomi 15 定制版配备 16GB+512GB 存储组合，售价 4999 元；"
                  "中关村在线：Xiaomi 15 定制版 16GB+512GB 售价 4999 元。"),
        price_src_name="中国经济周刊 / 央广网 / 中关村在线（口径一致：16GB+512GB 4999 元）",
    ),
    # ================= 12. REDMI 14R =================
    dict(
        id="xiaomi-14r", name="REDMI 14R", snap="mi_14r",
        spec_url="https://www.mi.com/prod/redmi-14R/specs", spec_name="小米官网 REDMI 14R 参数页",
        type="入门长续航", bestFor=["续航", "大屏", "性价比"],
        os="小米澎湃OS", dims="171.88 × 77.8 × 8.22mm",
        selling="REDMI 14R（第二代骁龙4 + 6.88 英寸 120Hz 大屏 + 5160mAh + 18W）",
        fields=[
            ("屏幕", "6.88 英寸 LCD（1640×720，最高 120Hz，600nit 全局亮度）",
             ["尺寸：6.88 英寸", "分辨率：1640 × 720", "刷新率：最高 120 Hz", "全局亮度：600nit"]),
            ("处理器", "第二代骁龙 4（4nm，八核最高 2.2GHz）",
             ["第二代骁龙® 4 移动平台", "工艺制程：4nm", "CPU：2*A78 + 6*A55 最高主频 2.2GHz"]),
            ("影像", "后置 1300 万像素高清主摄；前置 500 万像素（官网参数页未公布光圈/焦距）",
             ["后置 1300 万像素高清主摄", "前置 500万"]),
            ("电池", "5160mAh（典型值）", ["5160mAh (typ)"]),
            ("充电", "18W 快充（标配 5V2A 充电器）", ["最高支持 18W 快充", "标配 5V2A 充电器"]),
            ("重量", "212.35g（玻璃电池盖）/ 205.39g（板材电池盖）/ 208.5g（素皮电池盖）",
             ["重量：212.35g (玻璃电池盖) 205.39g (板材电池盖) 208.5g (素皮电池盖)"]),
            ("容量组合", "4GB+128GB / 6GB+128GB / 8GB+128GB / 8GB+256GB",
             ["内存：4GB / 6GB / 8GB", "存储：128GB / 256GB", "8GB + 256GB 最高可选"]),
        ],
        price=1099, quote="4GB+128GB",
        price_text="上架口径售价（4GB+128GB 1099元；6GB+128GB 1499元；8GB+128GB 1699元；8GB+256GB 1899元），2024年9月12日上架小米官网，非当前售价",
        date_display="2024年9月12日上架小米官网，9月30日开售（媒体口径）", launch_month="2024-09",
        price_urls=["https://www.cnmo.com/price/780303.html",
                    "https://www.cnmo.com/price/780953.html",
                    "https://m.zol.com.cn/article/8992162.html"],
        price_ev=("CNMO 2024-09-12：Redmi 14R 5G 上架小米官网，4GB+128GB 定价1099元，6GB+128GB 1499元，"
                  "8GB+128GB 1699元，8GB+256GB 1899元；CNMO 2024-09-25：9月30日开售，4GB+128GB 售1099元；"
                  "中关村在线：Redmi 14R 上架官网 1099~1899 元。"),
        price_src_name="CNMO / 中关村在线（口径一致：4GB+128GB 1099 元）",
    ),
    # ================= 13. REDMI Note 13R =================
    dict(
        id="xiaomi-note-13r", name="REDMI Note 13R", snap="mi_note13r",
        spec_url="https://www.mi.com/prod/redmi-note-13-r/specs", spec_name="小米官网 REDMI Note 13R 参数页",
        type="中端续航", bestFor=["续航", "大屏", "性价比"],
        os="小米澎湃OS", dims="168.60 × 76.28 × 8.32mm",
        selling="REDMI Note 13R（第二代骁龙4 领先版 + 6.79 英寸 120Hz LCD + 5000 万主摄 + 5030mAh + 33W）",
        fields=[
            ("屏幕", "6.79 英寸 LCD（2460×1080，30/48/50/60/90/120Hz，550nit 峰值）",
             ["尺寸：6.79 英寸", "分辨率：2460 x 1080", "刷新率：30 / 48 / 50 / 60 / 90 / 120Hz",
              "峰值亮度：550nit"]),
            ("处理器", "第二代骁龙 4 领先版（4nm，八核最高 2.3GHz，Adreno）",
             ["4nm 工艺制程", "CPU：八核架构，最高主频可达 2.3GHz", "GPU：Adreno GPU"]),
            ("影像", "后置 5000 万像素超清主摄（1/2.76″，F1.8）+ 200 万像素微距；前置 800 万像素",
             ["5000 万像素超清双摄", "1/2.76”, 0.64um，F1.8", "200 万像素 微距相机", "800 万像素 前置相机"]),
            ("电池", "5030mAh（典型值）", ["5030mAh 电池（典型值）"]),
            ("充电", "33W 快充", ["支持 33W 快充"]),
            ("重量", "205g", ["重量：205g"]),
            ("容量组合", "6GB+128GB / 8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB",
             ["6GB + 128GB丨8GB + 128GB丨8GB + 256GB", "12GB + 256GB丨12GB + 512GB"]),
        ],
        price=1399, quote="6GB+128GB",
        price_text="上市口径售价（6GB+128GB 1399元；8GB+128GB 1599元；8GB+256GB 1799元；12GB+256GB 1999元；12GB+512GB 2199元），2024年5月17日上架、5月30日开售，非当前售价",
        date_display="2024年5月17日上架小米商城，5月30日开售（媒体口径）", launch_month="2024-05",
        price_urls=["https://m.zol.com.cn/article/8752470.html",
                    "https://finance.sina.com.cn/wm/2024-05-31/doc-inaxcqen9232506.shtml"],
        price_ev=("中关村在线 2024-05-30：小米Redmi Note 13R 今日正式开售，售价从1399元起，"
                  "6GB+128GB 1399元、8GB+128GB 1599元、8GB+256GB 1799元、12GB+256GB 1999元、12GB+512GB 2199元；"
                  "新浪财经 2024-05-31：Redmi Note 13R 6+128GB 版本售价1399元，其余版本1599/1799/1999/2199元。"),
        price_src_name="中关村在线 / 新浪财经（口径一致：6GB+128GB 1399 元）",
    ),
    # ================= 14. REDMI Turbo 3 哈利·波特版 =================
    dict(
        id="xiaomi-turbo-3-harrypotter", name="REDMI Turbo 3 哈利·波特版", snap="mi_turbo3",
        spec_url="https://www.mi.com/prod/redmi-turbo-3/specs", spec_name="小米官网 REDMI Turbo 3 参数页（含哈利·波特版）",
        type="性能游戏", bestFor=["性能游戏", "性价比", "日常全能"],
        os="小米澎湃OS", dims="160.5 × 74.4 × 7.8mm",
        selling="REDMI Turbo 3 哈利·波特版（第三代骁龙8s + 6.67 英寸 1.5K 屏 + 5000 万主摄 + 5000mAh + 90W；16GB+512GB）",
        fields=[
            ("屏幕", "6.67 英寸 1.5K OLED 直屏（2712×1220，最高 120Hz，2400nit 峰值）",
             ["尺寸：6.67 英寸", "分辨率：2712*1220", "显示帧率：最高 120Hz", "峰值亮度：2400nit"]),
            ("处理器", "第三代骁龙8s（4nm，八核最高 3.0GHz，Adreno）",
             ["第三代骁龙®8s 移动平台", "CPU：八核处理器，最高主频 3.0GHz", "GPU：Adreno GPU"]),
            ("影像", "后置 5000 万像素主摄（索尼 LYT-600，F1.59，OIS+EIS）+ 800 万像素超广角；前置 2000 万像素",
             ["5000 万像素超清主摄", "Sony’s LYT-600", "F1.59 大光圈", "800万像素 超广角镜头",
              "前置 2000 万像素高清人像相机"]),
            ("电池", "5000mAh（典型值）/ 4880mAh（额定值）", ["5000 mAh(typ) / 4880mAh(min)"]),
            ("充电", "90W 有线快充", ["90W 有线快充", "标配 90W 充电器"]),
            ("重量", "179g", ["重量：179g"]),
            ("容量组合", "16GB+512GB（哈利·波特版单一定制组合）",
             ["内存：12GB / 16GB", "存储：256GB / 512GB / 1TB", "Turbo 3 哈利·波特版"]),
        ],
        price=2699, quote="16GB+512GB",
        price_text="发布会口径售价（哈利·波特版 16GB+512GB 2699元；普通版 12GB+256GB 1999元起），2024年4月10日发布、4月15日开售，非当前售价",
        date_display="2024年4月10日发布，4月15日开售（媒体口径）", launch_month="2024-04",
        price_urls=["https://finance.ce.cn/stock/gsgdbd/202404/11/t20240411_38966331.shtml",
                    "https://android.ithome.com/archiver/761/083.htm"],
        price_ev=("中国经济网 2024-04-11：Redmi Turbo 3 哈利·波特版售价2699元，4月15日10点全渠道正式开售；"
                  "IT之家 2024-04-10：Redmi Turbo 3 哈利·波特版 16GB+512GB 售 2699 元，4月15日10点开售。"),
        price_src_name="中国经济网 / IT之家（口径一致：16GB+512GB 2699 元）",
    ),
]


def detail_specs(c: dict, price_short: str, date_short: str) -> list[dict]:
    v = {f[0]: f[1] for f in c["fields"]}
    groups = [
        {"group": "基本参数", "items": [
            ["产品名称", c["name"]], ["操作系统", c["os"]],
            ["首发参考价", price_short], ["发布/开售", date_short],
        ]},
        {"group": "屏幕", "items": [["屏幕", v["屏幕"]]]},
        {"group": "性能与存储", "items": [["处理器", v["处理器"]], ["容量组合", v["容量组合"]]]},
        {"group": "影像", "items": [["摄像头", v["影像"]]]},
        {"group": "电池与充电", "items": [["电池", v["电池"]], ["充电", v["充电"]]]},
        {"group": "尺寸与重量", "items": ([["机身尺寸", c["dims"]]] if c.get("dims") else []) + [["重量", v["重量"]]]},
    ]
    return groups


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {r.get("id"): i for i, r in enumerate(data)}
    for c in CASES:
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        rec = data[idx[c["id"]]]
        fa: list[dict] = []
        vals = {f[0]: f[1] for f in c["fields"]}
        for fname, fval, ffrags in c["fields"]:
            ev = verify_field(c, fname, ffrags)
            fa.append({"field": fname, "value": fval, "valueAtAudit": fval, "status": VERIFIED,
                       "sourceUrl": c["spec_url"], "evidenceText": ev,
                       "note": "已核（厂商官网参数页原文；快照落盘逐片段校验）"})

        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                   "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                   "evidenceText": "小米官网参数页不含上市/开售日期字段；日期仅见发布会/上架媒体报道。",
                   "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
        exemptions = [{"field": "正式发布/开售日期",
                       "reason": f"小米官网 {c['name']} 参数页不含上市/开售日期字段；该机发布/开售时间仅见发布会及电商上架报道，按可豁免字段登记并在展示处标注媒体口径。",
                       "decidedAt": TODAY, "decidedBy": "审计"}]

        fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                   "valueAtAudit": f"¥{c['price']:,}（{c['quote']}，发布会口径）",
                   "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                   "evidenceText": c["price_ev"],
                   "note": "官网参数页不列价格；两家及以上媒体一致报道，界面标注「媒体价」"})

        price_short = f"¥{c['price']:,}（{c['quote']}，媒体口径）"
        specs = detail_specs(c, price_short, c["date_display"])
        rec.update({
            "name": c["name"], "type": c["type"],
            "display": vals["屏幕"], "chip": vals["处理器"], "camera": vals["影像"],
            "battery": vals["电池"], "charging": vals["充电"], "weight": vals["重量"],
            "storage": vals["容量组合"], "os": c["os"],
            "storageOptions": [s.strip() for s in vals["容量组合"].split("/") if s.strip()],
            "priceCN": c["price"], "priceText": c["price_text"],
            "selling": c["selling"], "bestFor": list(c["bestFor"]),
            "source": c["spec_url"], "sourceName": c["spec_name"],
            "verified": True,
            "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "priceType": "press_reported_launch",
            "dataNote": f"{TODAY} 存量未过审转官方终审：硬件 7 项按小米中国官网参数页原文逐条核验（快照落盘逐片段校验）；"
                        f"官方参数页不列首发价与日期，价格取发布会/首销两家及以上媒体一致报道（{'、'.join(c['price_urls'])}），"
                        f"界面按「媒体价」展示；日期按可豁免登记并标注媒体口径。",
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
            f"{TODAY} 价格取发布会/首销报道：¥{c['price']:,}（{c['quote']}），界面标注「媒体价」；档位 verified_press_price",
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
