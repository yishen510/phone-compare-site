#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第六批：魅族 6 台官网核验（2026-12-28）。

范围：魅族 22 / 魅族 21 PRO / 魅族 21 Note / 魅族 Note 16 / 魅族 Note 16 Pro / 魅族 Lucky 08
口径：魅族官网参数页（www.meizu.com/<slug>/spec，SSR 静态 HTML，文本快照落盘 `_huawei_probe/specs/mz_*_spec.txt`）
     7 项硬件原文 `verified_official_page_reviewed`
     + 发布会/首销媒体一致价 `cross_checked_press_reports`（priceType=press_reported_launch）
     + 参数页不含上市日期 → `fieldExemptions` 仅日期 1 项。
→ auditStatus=verified_press_price（7 项已核 + 1 项豁免 + 媒体价 = 9）。

充电字段只写官网原文能支持的事实（有线协议/无线瓦数/是否支持无线），不臆造未标明的瓦数。
运行：python scripts/audit_meizu_batch_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs"
TODAY = "2026-12-28"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"

TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / f"mz_{key}_spec.txt"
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
    # ================= 1. 魅族 22 =================
    dict(
        id="meizu-22", name="魅族 22", snap="22",
        spec_url="https://www.meizu.com/22/spec",
        spec_name="魅族官网 魅族 22 参数页",
        type="小屏旗舰", bestFor=["拍照视频", "日常全能", "小屏手感"],
        selling="魅族 22（6.3 英寸小屏旗舰 + 第四代骁龙8s + 四颗 5000 万像素 + 5510mAh + 80W/66W 无线）",
        display="6.3 英寸 OLED 直屏 · 2670×1200 · LTPO 1~120Hz 自适应 · 局部峰值亮度6000nits",
        chip="第四代骁龙8s（台积电4nm，最高主频3.21GHz，Adreno 825）",
        cameraRear="5000 万像素 OV50H 主摄（ƒ/1.68，24mm，7P）+ 5000 万像素 OV50D 超广角（ƒ/2.05，13mm，122°）+ 5000 万像素 IMX882 潜望长焦（ƒ/2.48，72mm，3 倍光学变焦）",
        cameraFront="5000 万像素 OV50D（ƒ/2.1，90° FOV，6P）",
        battery="5510mAh（典型值）",
        charging="80W 有线 + 66W 无线闪充（支持最高 10W 反向无线充电）",
        weight="190g",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        os="Flyme AIOS 2",
        dims="152 × 71 × 8.15mm",
        price=2999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 2999元；12GB+512GB 3299元、16GB+512GB 3399元、16GB+1TB 4199元），非当前售价；官网参数页不列价格",
        date_display="2025年9月15日发布（媒体口径）", launch_month="2025-09",
        date_reason="魅族官网 魅族 22 参数页不含上市/开售日期字段；该机于 2025年9月15日魅族「归航」发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.nfnews.com/content/46Nd21pOym.html",
                    "https://www.time-weekly.com/post/323917"],
        price_ev=("南方+（南方日报）2025-09：魅族 22 在 9 月 15 日发布会正式推出，最低配 12GB+256GB 版本 2999 元、"
                  "最高配 16GB+1TB 版本 4199 元；时代周报：魅族 22 共四档——12GB+256GB 2999 元、12GB+512GB 3299 元、"
                  "16GB+512GB 3399 元、16GB+1TB 4199 元，归航·中华旗舰限定版 16GB+512GB 4199 元。"),
        price_src_name="南方+ / 时代周报（口径一致：12GB+256GB 2999 元）",
        frags={
            "屏幕": ["屏幕 尺寸 6.3英寸", "分辨率 2670*1200", "LTPO 1~120Hz 自适应", "屏幕材质 OLED"],
            "处理器": ["第四代骁龙 8s 移动平台", "4nm 工艺制程", "3.21GHz 最高主频", "Adreno 825 图形处理器"],
            "影像": ["主摄：OV50H 满血版 + 5000万像素 + ƒ/1.68 + 等效焦距 24mm", "超广角：OV50D + 5000万像素 + ƒ/2.05 + 13mm", "长焦：IMX882 + 5000万像素 + ƒ/2.48 + 72mm", "前置相机 OV50D + 5000 万像素 + ƒ/2.1"],
            "电池": ["5510mAh （典型值）"],
            "充电": ["80W 有线+66W 无线闪充", "66W Super Wireless mCharge 无线超充，支持最高 10W 反向无线充电"],
            "重量": ["重量 190g"],
            "容量组合": ["容量 12GB+256GB/12GB+512GB/16GB+512GB/16GB+1TB"],
        },
    ),
    # ================= 2. 魅族 21 PRO =================
    dict(
        id="meizu-21-pro", name="魅族 21 Pro", snap="21pro",
        spec_url="https://www.meizu.com/21pro/spec",
        spec_name="魅族官网 魅族 21 PRO 参数页",
        type="全能旗舰", bestFor=["大屏", "拍照视频", "商务旗舰"],
        selling="魅族 21 PRO（6.79 英寸 21:9 2K+ 直屏 + 第三代骁龙8 + 5050mAh + 50W 无线超充）",
        display="6.79 英寸 LTPO OLED 直屏 · 3192×1368 · 1~120Hz 自适应 · PPI 512",
        chip="第三代骁龙8（台积电4nm，最高主频3.3GHz，Adreno 750）",
        cameraRear="5000 万像素主摄/广角（ƒ/1.9，24mm，7P）+ 1300 万像素超广角/微距（ƒ/2.4，15mm，122°）+ 1000 万像素长焦（ƒ/2.0，72mm，3 倍光学变焦）",
        cameraFront="3200 万像素（ƒ/2.4，5P）",
        battery="5050mAh（典型值）",
        charging="50W 无线超充（支持最高 10W 反向无线充电）；有线 Super mCharge（官网列 QC4+ 最高 20V⎓4A Max / 11V⎓6A Max）",
        weight="214g（玻璃版）/ 208g（有机硅版）",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "16GB+512GB", "16GB+1TB"],
        os="Flyme AIOS",
        dims="164.98 × 74.42 × 7.98mm",
        price=4999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 4999元；16GB+512GB 5399元、16GB+1TB 5899元），非当前售价；官网参数页不列价格",
        date_display="2024年2月29日发布，3月2日10:00开售（媒体口径）", launch_month="2024-02",
        date_reason="魅族官网 魅族 21 PRO 参数页不含上市/开售日期字段；该机于 2024年2月29日魅族特别活动发布、3月2日开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.news.cn/tech/20240301/e02e224729e54e7282dde2985d7dad6b/c.html",
                    "https://www.inewsweek.cn/auto/2024-03-01/21346.shtml"],
        price_ev=("新华网 2024-03-01：2 月 29 日星纪魅族集团正式发布魅族 21 PRO，配置 12GB+256GB 起，售价 4999 元起；"
                  "中国新闻周刊 2024-03-01：魅族 21 PRO 12GB+256GB 售价 4999 元、16GB+512GB 售价 5399 元、"
                  "16GB+1TB 售价 5899 元，3 月 2 日上午 10:00 现货开售。"),
        price_src_name="新华网 / 中国新闻周刊（口径一致：12GB+256GB 4999 元）",
        frags={
            "屏幕": ["屏幕 尺寸 6.79 英寸", "分辨率 3192x1368", "刷新率 LTPO 1~120Hz自适应"],
            "处理器": ["高通第三代骁龙® 8移动平台", "台积电 4nm 工艺制程", "3.3GHz 最高主频", "Adreno™ 750 图形处理器"],
            "影像": ["主摄/广角：5000 万像素+ƒ/1.9+等效焦距 24mm", "超广角/微距：1300万像素+ƒ/2.4+等效焦距 15mm", "长焦：1000万像素+ƒ/2.0+等效焦距 72mm", "前置相机 3200 万像素 + ƒ/2.4"],
            "电池": ["电池 容量 5050mAh（典型值）"],
            "充电": ["无线充电 50W Super Wireless mCharge 无线超充，支持最高 10W 反向无线充电", "QC4+：5V⎓3A 或 9V⎓3A 或 11V⎓6A Max 或 20V⎓4A Max"],
            "重量": ["重量 214g（玻璃） 208g（有机硅）"],
            "容量组合": ["容量 12GB+256GB / 16GB+512GB / 16GB+1TB"],
        },
    ),
    # ================= 3. 魅族 21 Note =================
    dict(
        id="meizu-21-note", name="魅族 21 Note", snap="21note",
        spec_url="https://www.meizu.com/21note/spec",
        spec_name="魅族官网 魅族 21 Note 参数页",
        type="性能旗舰", bestFor=["续航", "游戏性能", "性价比"],
        selling="魅族 21 Note（6.78 英寸 1.5K 144Hz 直屏 + 第二代骁龙8 + 5500mAh）",
        display="6.78 英寸 8T LTPO 直屏 · 2780×1264 · 最高144Hz（1~120Hz 自适应）· 局部峰值亮度5000nits",
        chip="第二代骁龙8（台积电4nm，最高主频3.2GHz，Adreno 740）",
        cameraRear="5000 万像素主摄（ƒ/1.68，24mm，6P，OIS）+ 1300 万像素超广角/微距（ƒ/2.4，15mm，122°）",
        cameraFront="1600 万像素（ƒ/2.45，5P）",
        battery="5500mAh（典型值）",
        charging="不支持无线充电；有线 Super mCharge / PD3.0 PPS（QC4+ 最高 20V⎓3.25A MAX）",
        weight="205g",
        storage="16GB+256GB / 16GB+512GB",
        storageOptions=["16GB+256GB", "16GB+512GB"],
        os="Flyme AIOS",
        dims="162.39 × 76.89 × 8.20mm",
        price=2599, quote="16GB+256GB",
        price_text="发布会口径首发价（16GB+256GB 2599元；16GB+512GB 2799元），非当前售价；官网参数页不列价格",
        date_display="2024年5月16日发布，5月20日20:00开售（媒体口径）", launch_month="2024-05",
        date_reason="魅族官网 魅族 21 Note 参数页不含上市/开售日期字段；该机于 2024年5月16日发布会发布、5月20日20:00 全渠道开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.news.cn/auto/20240520/5979efc4259449f399449b252b2e73af/c.html",
                    "https://wap.zol.com.cn/2003/2002132/index.html"],
        price_ev=("新华网 2024-05-16：魅族 21 Note 16GB+256GB 售价 2599 元、16GB+512GB 售价 2799 元，"
                  "5 月 20 日 20:00 全渠道正式开售；中关村在线可选版本同列 16GB+256GB 2599 元、16GB+512GB 2799 元。"),
        price_src_name="新华网 / 中关村在线（口径一致：16GB+256GB 2599 元）",
        frags={
            "屏幕": ["屏幕 尺寸 6.78 英寸", "分辨率 2780*1264", "刷新率 最高支持 144Hz，(1~120Hz 自适应刷新）", "局部峰值最高亮度 5000nit"],
            "处理器": ["高通第二代骁龙®8移动平台", "台积电 4nm 工艺制程", "3.2GHz 最高主频", "Adreno™ 740 图形处理器"],
            "影像": ["主摄/广角：5000 万像素+ƒ/1.68+等效焦距 24mm", "超广角/微距：1300万像素+ƒ/2.4+等效焦距 15mm", "前置相机 1600 万像素 + ƒ/2.45"],
            "电池": ["电池 容量 5500mAh（典型值）"],
            "充电": ["无线充电 不支持", "QC4+: 5V⎓3A 或 9V⎓3A 或 12V⎓3A 或 15V⎓2A 或 20V⎓3.25A MAX"],
            "重量": ["重量 205g"],
            "容量组合": ["容量 16GB+256GB /16GB+512GB"],
        },
    ),
    # ================= 4. 魅族 Note 16 =================
    dict(
        id="meizu-note-16", name="魅族 Note 16", snap="note16",
        spec_url="https://www.meizu.com/note16/spec",
        spec_name="魅族官网 魅族 Note 16 参数页",
        type="入门长续航", bestFor=["续航", "性价比", "耐用防护"],
        selling="魅族 Note 16（6.78 英寸 LCD + 紫光展锐 T8200 + 6600mAh）",
        display="6.78 英寸 LCD 直屏 · 2460×1080 · 最高120Hz · 全局激发亮度1600nits",
        chip="紫光展锐 T8200 Flyme 特调满血版（6nm，最高主频2.3GHz，Mali-G57）",
        cameraRear="5000 万像素主摄（ƒ/1.8，25.4mm，5P，AF）+ 200 万像素景深（ƒ/2.4，3P）",
        cameraFront="800 万像素（ƒ/2.0，4P）",
        battery="6600mAh（典型值）",
        charging="不支持无线充电；有线 QC3+（最高 11V⎓3.6A MAX）",
        weight="216.9g",
        storage="8GB+128GB / 8GB+256GB / 12GB+256GB",
        storageOptions=["8GB+128GB", "8GB+256GB", "12GB+256GB"],
        os="Flyme AIOS 2",
        dims="167.56 × 75.77 × 9.18mm",
        price=799, quote="8GB+128GB",
        price_text="发布会口径首发价（8GB+128GB 799元；8GB+256GB 999元、12GB+256GB 1099元），百大职业专项补贴后 699元起，国补价 594.15元起；非当前售价；官网参数页不列价格",
        date_display="2025年5月13日发布（媒体口径）", launch_month="2025-05",
        date_reason="魅族官网 魅族 Note 16 参数页不含上市/开售日期字段；该机于 2025年5月13日魅族 Note 16 系列发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.hebtv.com/0/0rmhlm/sydw/zw/hbfc/11877655.shtml",
                    "https://www.zgswcn.com/news.html?aid=268649"],
        price_ev=("河北广播电视台 2025-05：魅族 Note 16 有 8GB+128GB、8GB+256GB、12GB+256GB 三个版本，"
                  "售价分别是 799 元、999 元、1099 元（叠加国补后分别为 694.15 元、764.15 元、934.15 元）；"
                  "中国商报 2025-05-13：参与百大职业专项补贴后 8GB+128GB 售价 699 元（国补价 594.15 元）、"
                  "8GB+256GB 899 元（国补价 764.15 元）、12GB+256GB 1099 元（国补价 934.15 元）。"),
        price_src_name="河北广播电视台 / 中国商报（原价口径一致：8GB+128GB 799 元）",
        frags={
            "屏幕": ["尺寸 6.78 英寸", "分辨率 2460*1080", "刷新率 最高支持 120Hz", "屏幕材质 LCD"],
            "处理器": ["紫光展锐 T8200 Flyme 特调满血版", "6nm 工艺制程", "2.3GHz 最高主频", "Mali-G57 图形处理器"],
            "影像": ["主摄：5000万像素 + ƒ/1.8 + 等效焦距 25.4mm", "景深：200万像素 + ƒ/2.4 + 3 片式镜头", "前置相机 800 万像素 + ƒ/2.0"],
            "电池": ["电池 容量 6600mAh（典型值）"],
            "充电": ["无线充电 不支持", "QC3+:5V⎓3A 或 9V⎓2A 或 3.6A*11V MAX"],
            "重量": ["重量 216.9g"],
            "容量组合": ["容量 8GB+128GB/8GB+256GB/12GB+256GB"],
        },
    ),
    # ================= 5. 魅族 Note 16 Pro =================
    dict(
        id="meizu-note-16-pro", name="魅族 Note 16 Pro", snap="note16pro",
        spec_url="https://www.meizu.com/note16pro/spec",
        spec_name="魅族官网 魅族 Note 16 Pro 参数页",
        type="中端耐用长续航", bestFor=["续航", "耐用防护", "性价比"],
        selling="魅族 Note 16 Pro（第三代骁龙7s + 6.78 英寸 1.5K 144Hz + 6200mAh + 80W 超充）",
        display="6.78 英寸 OLED 直屏 · 2720×1224 · 最高144Hz · 局部峰值亮度4500nits",
        chip="第三代骁龙7s（台积电4nm，最高主频2.5GHz，Adreno 810）",
        cameraRear="5000 万像素主摄（ƒ/1.8，25.25mm，5P，AF）+ 800 万像素超广角（ƒ/2.2，15.43mm，5P）",
        cameraFront="800 万像素（ƒ/2.05，4P）",
        battery="6200mAh（典型值）",
        charging="不支持无线充电；有线 Super mCharge（最高 11V⎓7.3A Max / 20V⎓4A Max）",
        weight="197.5g",
        storage="8GB+256GB / 12GB+256GB / 12GB+512GB / 16GB+512GB",
        storageOptions=["8GB+256GB", "12GB+256GB", "12GB+512GB", "16GB+512GB"],
        os="Flyme AIOS 2",
        dims="163.81 × 76.21 × 8.40mm",
        price=1499, quote="8GB+256GB",
        price_text="发布会口径首发价（8GB+256GB 1499元；12GB+256GB 1699元、12GB+512GB 1899元、16GB+512GB 2099元），国补价另算；非当前售价；官网参数页不列价格",
        date_display="2025年5月13日发布（媒体口径）", launch_month="2025-05",
        date_reason="魅族官网 魅族 Note 16 Pro 参数页不含上市/开售日期字段；该机于 2025年5月13日魅族 Note 16 系列发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.zgswcn.com/news.html?aid=268649",
                    "https://huacheng.gz-cmc.com/pages/2025/05/13/SF1382137846f7db92810b4591a6affd.html"],
        price_ev=("中国商报 2025-05-13：魅族 Note 16 Pro 8GB+256GB 售价 1499 元（国补价 1274.15 元）、"
                  "12GB+256GB 1699 元（国补价 1444.15 元）、12GB+512GB 1899 元（国补价 1614.15 元）、"
                  "16GB+512GB 2099 元（国补价 1784.15 元）；新花城（广州日报）同日报道同价（8GB+256GB 1499 元起）。"),
        price_src_name="中国商报 / 新花城（口径一致：8GB+256GB 1499 元）",
        frags={
            "屏幕": ["尺寸 6.78 英寸", "分辨率 2720*1224", "刷新率 最高支持 144Hz", "局部峰值最高亮度 4500nit"],
            "处理器": ["高通第三代骁龙® 7s 移动平台", "台积电 4nm 工艺制程", "2.5GHz 最高主频", "Adreno™ 810 图形处理器"],
            "影像": ["主摄：5000万像素 + ƒ/1.8 + 等效焦距 25.25mm", "超广角：800万像素 + ƒ/2.2 + 等效焦距 15.43mm", "前置相机 800 万像素 + ƒ/2.05"],
            "电池": ["电池 容量 6200mAh（典型值）"],
            "充电": ["无线充电 不支持", "Super mcharge：5V/3A 或 9V/3A 或 11V/7.3A Max 或 20V/4A Max"],
            "重量": ["重量 197.5g"],
            "容量组合": ["容量 8GB+256GB/12GB+256GB/12GB+512GB/16GB+512GB"],
        },
    ),
    # ================= 6. 魅族 Lucky 08 =================
    dict(
        id="meizu-lucky-08", name="魅族 Lucky 08", snap="lucky08",
        spec_url="https://www.meizu.com/lucky08/spec",
        spec_name="魅族官网 魅族 Lucky 08 参数页",
        type="中端长续航", bestFor=["续航", "大屏", "性价比"],
        selling="魅族 Lucky 08（6.78 英寸 1.5K 144Hz 直屏 + 第二代骁龙7s + 6000mAh + 1.08 亿像素）",
        display="6.78 英寸 8T LTPO 直屏 · 2780×1264 · 最高144Hz（1~120Hz 自适应）· 局部峰值亮度5000nits",
        chip="第二代骁龙7s（台积电4nm，最高主频2.4GHz，Adreno 710）",
        cameraRear="1.08 亿像素主摄（ƒ/1.67，23.62mm，6P，AF）+ 200 万像素景深（ƒ/2.4，21.88mm，3P）",
        cameraFront="800 万像素（ƒ/2.0，4P）",
        battery="6000mAh（典型值）",
        charging="不支持无线充电；有线 QC3+ / PD3.0 PPS（最高 11V⎓3A）",
        weight="202g",
        storage="8GB+256GB / 12GB+256GB / 12GB+512GB",
        storageOptions=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
        os="Flyme AIOS",
        dims="162.99 × 77.49 × 8.60mm",
        price=1599, quote="8GB+256GB",
        price_text="发布会口径首发价（8GB+256GB 1599元；12GB+256GB 1799元、12GB+512GB 2099元），非当前售价；官网参数页不列价格",
        date_display="2024年9月25日发布，9月27日10:00首销（媒体口径）", launch_month="2024-09",
        date_reason="魅族官网 魅族 Lucky 08 参数页不含上市/开售日期字段；该机于 2024年9月25日星纪魅族 AI 生态发布会发布、9月27日首销，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www1.xinhuanet.com/auto/20240926/3851c92b19fe45b3bc750130d17d5494/c.html",
                    "https://m.chinanews.com/wap/detail/cht/zw/10292632.shtml"],
        price_ev=("新华网 2024-09-25：星纪魅族 AI 生态发布会发布魅族 Lucky 08，8GB+256GB 版本售价 1599 元、"
                  "12GB+256GB 版本售价 1799 元、12GB+512GB 版本售价 2099 元，9月25日16:30 预售、9月27日10:00 首销；"
                  "中国新闻网：魅族 Lucky 08 售价 1599 元起，9月27日现货开售。"),
        price_src_name="新华网 / 中国新闻网（口径一致：8GB+256GB 1599 元）",
        frags={
            "屏幕": ["尺寸 6.78 英寸", "分辨率 2780*1264", "刷新率 最高支持 144Hz，(1~120Hz 自适应刷新）", "局部峰值最高亮度 5000nits"],
            "处理器": ["高通第二代骁龙® 7s 移动平台", "台积电 4nm 工艺制程", "2.4GHz 最高主频", "Adreno™ 710 图形处理器"],
            "影像": ["主摄：1.08 亿像素 + ƒ/1.67 + 等效焦距 23.62mm", "景深：200万像素 + ƒ/2.4 + 等效焦距 21.88mm + 3 片式镜头", "前置相机 800 万像素 + ƒ/2.0"],
            "电池": ["电池 容量 6000mAh（典型值）"],
            "充电": ["无线充电 不支持", "QC3+: 3.6～11V/3A，PD3.0: 5V/3A 或 9V/2A"],
            "重量": ["重量 202g"],
            "容量组合": ["容量 8GB+256GB / 12GB+256GB / 12GB+512GB"],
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
                       "note": "已核（魅族官网参数页原文；快照落盘逐片段校验）"})

        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                   "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                   "evidenceText": "魅族官网参数页不含上市/开售日期字段；日期仅见发布会/首销报道。",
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
            "dataNote": f"{TODAY} 存量未过审转官方终审：硬件 7 项按魅族官网参数页原文逐条核验（快照落盘），"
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
            f"{TODAY} 存量未过审转官方终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按魅族官网参数页原文核验（快照落盘逐片段校验）",
            f"{TODAY} 价格取发布会报道两家口径一致：¥{c['price']:,}（{c['quote']}），界面标注「媒体价」；档位 verified_press_price",
            f"{TODAY} 魅族官网参数页不含上市/开售日期，日期按可豁免字段登记，展示标注媒体口径（{c['date_display']}）",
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
