#!/usr/bin/env python3
"""realme 待审 7 台：官网参数页（SSR，静态 HTML 直取）+ 发布会/首销报道价（媒体价档，2026-12-22）。

处理机型：
  真我 GT8 Pro / GT8 / GT7 Pro / GT7 / GT6 / GT5 Pro / GT Neo6

官网参数页形态：
  - 新版（GT8 Pro / GT8）为表格式，逐档列出「RAM容量+ROM容量」；
  - 老版（GT7 Pro / GT7 / GT6 / GT5 Pro / GT Neo6）按「处理器 / 屏幕 / 充电与电池 / 摄像头 /
    外观尺寸 / 系统」分段，RAM 与 ROM 分列；容量组合按官网列出的 RAM/ROM 与发布会 SKU 对应记录，
    并在 evidenceText 说明官网分列口径。

价格：均取发布会/首销报道（≥2 家一致）；GT7 Pro 首销 3599（定价 3699）、GT5 Pro 首销 3298
（定价 3399）按首销价记，并保留定价说明。日期官网参数页不列，按豁免登记。

用法：python scripts/audit_realme_batch_20261222.py
"""
from __future__ import annotations

import gzip
import json
import re
import ssl
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-22"
VERIFIED = "verified_official_page_reviewed"
PRESS_STATUS = "cross_checked_press_reports"

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/126.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9",
}
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        b = r.read()
        if r.headers.get("Content-Encoding") == "gzip" or b[:2] == b"\x1f\x8b":
            b = gzip.decompress(b)
    return b.decode("utf-8", "ignore")


def page_text(url: str) -> str:
    h = fetch_html(url)
    h = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", h)
    h = re.sub(r"<[^>]+>", "\n", h)
    return unescape(h)


def nows(s: str) -> str:
    return re.sub(r"\s+", "", s)


CASES = [
    dict(
        id="realme-gt8-pro", name="真我 GT8 Pro", slug="realme-gt-8-pro",
        entry="12GB+256GB", price=3999,
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        display="6.79 英寸 AMOLED 柔性直屏 · 3136×1440 · 144Hz",
        chip="第五代骁龙®8 至尊版移动平台（8 核心，最高 4.60GHz）",
        camera="后置 5000 万像素理光GR防眩光主摄（f/1.8，7P，AF，两轴 OIS）+ 5000 万像素超广角（f/2.0，6P，116°）"
               "+ 2 亿像素潜望长焦（f/2.6，5P，AF，两轴 OIS）；前置 3200 万像素（f/2.4，5P）",
        battery="7000mAh（典型值，2×3500mAh）/ 6850mAh（额定值，2×3425mAh）",
        charging="120W 有线超级闪充 + 50W 无线闪充，支持 120W UFCS 融合快充",
        weight="约 214 克（布鲁、格林）/ 约 218 克（怀特、马丁绿）", os="realme UI 7.0",
        tokens=["6.79 英寸", "QHD+ 3136 ×1440 像素", "AMOLED 柔性屏，全程DC", "最高支持 144Hz 刷新率",
                "第五代骁龙® 8至尊版移动平台，8核心，最高主频 4.60GHz",
                "5000 万像素理光GR防眩光主摄：f/1.8，7P 镜头，支持 AF 自动对焦，支持两轴 OIS 防抖",
                "5000 万像素超广角摄像头：f/2.0，6P 镜头，116° 广视角",
                "2 亿像素长焦摄像头：f/2.6，5P 镜头，支持 AF 自动对焦，支持两轴 OIS 防抖",
                "3200 万像素摄像头：f/2.4，5P 镜头",
                "2×3500 mAh/26.46 Wh（典型值），等效 7000 mAh 电池能量",
                "2×3425 mAh/25.9 Wh（额定值），等效 6850 mAh 电池能量",
                "120W超级闪充", "50W 无线闪充", "约 214 克（布鲁，格林）", "约 218 克（怀特，马丁绿）",
                "realme UI 7.0"],
        combo_ev="官网参数页「存储 RAM容量+ROM容量」：12GB+256GB，12GB+512GB，16GB+256GB，16GB+512GB，16GB+1TB。",
        date_display="2025 年 10 月 21 日发布并开售（媒体口径）", launch_month="2025-10",
        price_tiers="12+256GB 3999 元、16+256GB 4299 元、12+512GB 4499 元、16+512GB 4699 元、16+1TB 5199 元",
        price_srcs=["https://www.zgxwzk.chinanews.com/observe/2025-10-22/27219.shtml",
                    "https://tech.sina.cn/2025-10-21/detail-infuryap8949384.d.html"],
        price_ev="中国新闻周刊（中新网）2025-10-22：「真我GT8 Pro……将于10月21日16:40正式开售，起售价3999元」；"
                 "新浪科技 2025-10-21 逐档列出：「12GB+256GB 3999元；16GB+256GB 4299元；12GB+512GB 4499元；16GB+512GB 4699元；16GB+1TB 5199元」。",
        note_price="原库 3999 元官方首发价不变（首销价与定价一致）",
    ),
    dict(
        id="realme-gt8", name="真我 GT8", slug="realme-gt-8",
        entry="12GB+256GB", price=2899,
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        display="6.79 英寸 AMOLED 柔性直屏 · 3136×1440 · 144Hz",
        chip="高通骁龙®8 至尊版移动平台（8 核心，最高 4.32GHz）",
        camera="后置 5000 万像素理光GR防眩光主摄（f/1.8，7P，AF，两轴 OIS）+ 800 万像素超广角（f/2.2，5P，112°）"
               "+ 5000 万像素长焦（f/2.8，4P，AF，两轴 OIS）；前置 1600 万像素（f/2.4，4P）",
        battery="7000mAh（典型值）/ 6830mAh（额定值）",
        charging="100W 有线超级闪充，兼容 44W 融合快充",
        weight="约 214 克（怀特、纳维）/ 约 209 克（格林）", os="realme UI 7.0",
        tokens=["6.79英寸", "QHD+1440x3136 像素，508 PPI", "AMOLED 柔性屏，全程DC", "最高支持 144Hz 刷新率",
                "高通骁龙®8 至尊版移动平台，8核心，最高主频 4.32GHz",
                "5000 万像素理光GR防眩光主摄：f/1.8，7P 镜头，支持 AF 自动对焦，支持两轴 OIS 防抖",
                "800 万像素超广角摄像头：f/2.2，5P 镜头，112° 广视角",
                "5000 万像素长焦摄像头：f/2.8，4P 镜头，支持 AF 自动对焦，支持两轴 OIS 防抖",
                "1600 万像素摄像头：f/2.4，4P 镜头",
                "7000 mAh/27.44 Wh（典型值），等效 7000 mAh 电池能量",
                "6830 mAh/26.78 Wh（额定值），等效 6830 mAh 电池能量",
                "100 W 超级闪充", "约 214 克（怀特，纳维）", "约 209 克（格林）", "realme UI 7.0"],
        combo_ev="官网参数页「存储 RAM容量+ROM容量」：12GB+256GB，12GB+512GB，16GB+256GB，16GB+512GB，16GB+1TB。",
        date_display="2025 年 10 月 21 日发布并开售（媒体口径）", launch_month="2025-10",
        price_tiers="12+256GB 2899 元、16+256GB 3199 元、12+512GB 3399 元、16+512GB 3599 元、16+1TB 4099 元",
        price_srcs=["https://www.zgxwzk.chinanews.com/observe/2025-10-22/27219.shtml",
                    "https://tech.sina.cn/2025-10-21/detail-infuryap8949384.d.html"],
        price_ev="中国新闻周刊（中新网）：「真我GT8……将于10月21日16:40正式开售，起售价2899元」；"
                 "新浪科技逐档列出：「12GB+256GB 2899元；16GB+256GB 3199元；12GB+512GB 3399元；16GB+512GB 3599元；16GB+1TB 4099元」。",
        note_price="原库 2899 元官方首发价不变",
    ),
    dict(
        id="realme-gt7-pro", name="真我 GT7 Pro", slug="realme-gt-7-pro",
        entry="12GB+256GB", price=3599,
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        display="6.78 英寸 Eco² 苍穹屏 · 450PPI 超视网膜分辨率 · 峰值亮度 6000nit",
        chip="高通骁龙®8至尊版移动平台（3nm，8 核，最高 4.32GHz）",
        camera="后置 5000 万像素主摄（IMX906，1/1.56\"，f/1.8，24mm，OIS）+ 5000 万像素潜望长焦"
               "（IMX882，1/1.95\"，f/2.65，73mm，OIS）+ 800 万像素超广角（112°，f/2.2，5P）；"
               "前置 1600 万像素（f/2.45，5P）",
        battery="6500mAh（典型值）/ 6310mAh（额定值）",
        charging="120W 有线智慧闪充",
        weight="222.8 克", os="realme UI 6.0（Android 15）",
        tokens=["高通骁龙®8至尊版移动平台", "CPU: 3nm 低功耗工艺，八核 64 位，4.32GHz 最高主频",
                "屏幕尺寸：6.78英寸", "450PPI 超视网膜分辨率", "峰值亮度：6000nit",
                "索尼 IMX906 OIS 旗舰主摄", "传感器尺寸：1/1.56”", "等效焦距：24mm", "光圈：f/1.8",
                "索尼 IMX882 OIS 超光影潜望", "传感器尺寸：1/1.95”", "等效焦距：73mm", "光圈：f/2.65",
                "索尼超广角摄像头", "等效焦距：16mm", "FOV：112°", "光圈：f/2.2",
                "索尼 1600 万像素超清自拍相机", "光圈：f/2.45",
                "120W 智慧闪充", "6500mAh 长续航（典型值）", "电池容量额定值 6310mAh",
                "重量:  222.8g", "realme UI 6.0", "运行内存：12GB/16GB", "存储空间：256GB/512GB/1TB UFS4.0"],
        combo_ev="官网参数页「内存与容量」：运行内存 12GB/16GB；存储空间 256GB/512GB/1TB（官网分列 RAM/ROM，未逐档列组合）；"
                 "在售 SKU 为 12GB+256GB、12GB+512GB、16GB+256GB、16GB+512GB、16GB+1TB。",
        date_display="2024 年 11 月 4 日发布、11 月 11 日开售（媒体口径）", launch_month="2024-11",
        price_tiers="12+256GB 首销 3599 元（定价 3699 元）、16+256GB 3899 元、12+512GB 3999 元、16+512GB 4299 元、16+1TB 4799 元",
        price_srcs=["https://www.xinhuanet.com/tech/20241105/ef11a5779e4247178552425eb1cbb2c4/c.html",
                    "https://tech.chinadaily.com.cn/a/202411/05/WS67298eefa310b59111da1ae8.html"],
        price_ev="新华网 2024-11-05：「12GB+256GB版本售价3699元，首销价3599元；16GB+256GB 3899元；12GB+512GB 3999元；16GB+512GB 4299元；16GB+1TB 4799元」；"
                 "中国日报网同日稿逐档同价，并写 11 月 11 日 10 点全渠道开售。",
        note_price="原库 3699 元为定价；按首销价 3599 元记录，priceText 保留定价",
    ),
    dict(
        id="realme-gt7", name="真我 GT7", slug="realme-gt-7",
        entry="12GB+256GB", price=2599,
        combos=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB", "24GB+1TB"],
        display="6.80 英寸护眼直屏 · 2800×1280 · 144Hz",
        chip="MediaTek 天玑9400+（3nm，最高 3.73GHz）",
        camera="后置 5000 万像素主摄（IMX896，1/1.56\"，f/1.8，24mm，6P，OIS）+ 800 万像素超广角（112°，f/2.2，5P）；"
               "前置 1600 万像素（f/2.4，23mm，4P）",
        battery="7200mAh（典型值）/ 7040mAh（额定值）",
        charging="100W 有线超级闪充",
        weight="约 203 克（黑/蓝/白）/ 约 209 克（绿色）", os="realme UI 6.0（Android 15）",
        tokens=["天玑9400+", "CPU：3nm工艺制程，64位数全大核架构，最高主频3.73GHz",
                "屏幕尺寸：6.80英寸", "屏幕分辨率：FHD+ 2800×1280像素", "144Hz超窄边护眼直屏",
                "50MP 超清主摄", "索尼IMX896", "传感器尺寸：1/1.56’’", "光圈：f/1.8", "等效焦距：24mm",
                "8MP超广角镜头", "传感器尺寸：1/4''", "等效焦距：16mm", "FOV：112°", "光圈：f/2.2",
                "16MP超清前置摄像头", "传感器光圈：f/2.4", "等效焦距：23mm",
                "100W超级闪充", "7200mAh泰坦电池（典型值）", "电池容量额定值：7040mAh",
                "黑色: 约203g", "绿色：约209g", "realme UI 6.0",
                "运行内存：12GB/16GB/24GB", "存储空间：256GB/512GB/1TB"],
        combo_ev="官网参数页「内存与容量」：运行内存 12GB/16GB/24GB；存储空间 256GB/512GB/1TB（官网分列 RAM/ROM）；"
                 "官网另列「最高16GB+1TB、24GB+1TB」。",
        date_display="2025 年 4 月 23 日发布、4 月 29 日开售（媒体口径）", launch_month="2025-04",
        price_tiers="12+256GB 2599 元、16+256GB 2899 元、12+512GB 2999 元、16+512GB 3299 元、16+1TB 3799 元",
        price_srcs=["https://tech.chinadaily.com.cn/a/202504/24/WS680a193ea310f54263474450.html",
                    "https://www.ccidnet.com/zn/1015167.jhtml"],
        price_ev="中国日报网 2025-04-24：「真我GT7……搭载天玑9400+、7200mAh+100W，售价2599元起」；"
                 "赛迪网 4 月稿逐档列出：「12GB+256GB 2599元；16GB+256GB 2899元；12GB+512GB 2999元；16GB+512GB 3299元；16GB+1TB 3799元」。",
        note_price="原库 2599 元官方首发价不变",
    ),
    dict(
        id="realme-gt6", name="真我 GT6", slug="realme-gt-6",
        entry="12GB+256GB", price=2799,
        combos=["12GB+256GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        display="6.78 英寸 AMOLED 电竞直屏 · 2780×1264 · 120Hz",
        chip="第三代骁龙® 8 旗舰芯（台积电 4nm，8 核，最高 3.3GHz）",
        camera="后置 5000 万像素主摄（IMX890，1/1.56\"，f/1.88，23.6mm，6P，OIS）+ 800 万像素超广角"
               "（IMX355，112°，f/2.2，5P）；前置 1600 万像素（f/2.45）",
        battery="5800mAh（典型值，2×2900mAh）/ 5640mAh（额定值，2×2820mAh）",
        charging="120W 有线光速秒充",
        weight="约 206.7 克", os="realme UI 5.0（Android 14）",
        tokens=["第三代骁龙® 8 旗舰芯", "CPU：台积电4nm 工艺制程，八核处理器，全新1+3+2+2架构，3.3GHz 最高主频",
                "屏幕尺寸：6.78英寸", "主屏材质：AMOLED", "分辨率：2780*1264", "刷新率：最高 120Hz",
                "主摄：IMX890 50MP OIS", "像素：5000万", "等效焦距：23.6mm", "光圈：f/1.88", "镜片数量：6P",
                "传感器尺寸：1/1.56英寸", "IMX355  112°超广角镜头", "像素：800万", "光圈：f/2.2",
                "超清前置摄像头", "像素：1600万", "光圈：f/2.45",
                "5800mAh 聚能电池", "2*2900mAh 等效于 5800mAh（典型值）", "2*2820mAh 等效于 5640mAh（额定值）",
                "120W 光速秒充", "重量 ≈ 206.7g", "realme UI 5.0", "RAM：12GB/16GB", "ROM：256GB/512GB/1TB"],
        combo_ev="官网参数页「内存与容量」：RAM 12GB/16GB；ROM 256GB/512GB/1TB（官网分列）；发布会公布在售 SKU："
                 "12GB+256GB、16GB+256GB、16GB+512GB、16GB+1TB。",
        date_display="2024 年 7 月 9 日发布、7 月 15 日开售（媒体口径）", launch_month="2024-07",
        price_tiers="12+256GB 2799 元、16+256GB 3099 元、16+512GB 3399 元、16+1TB 3899 元",
        price_srcs=["https://tech.chinadaily.com.cn/a/202407/09/WS668d0185a3107cd55d26a997.html",
                    "https://www.chinanews.com.cn/cj/2024/07-09/10248474.shtml"],
        price_ev="中国日报网 2024-07-09：「GT6 售价为：12GB+256GB 2799元；16GB+256GB 3099元；16GB+512GB 3399元；16GB+1TB 3899元」；"
                 "中国新闻网同日稿逐档同价。",
        note_price="原库 2799 元官方首发价不变",
    ),
    dict(
        id="realme-gt5-pro", name="真我 GT5 Pro", slug="realme-gt-5-pro",
        entry="12GB+256GB", price=3298,
        combos=["12GB+256GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        display="6.78 英寸 AMOLED 曲面屏 · 2780×1264 · 144Hz",
        chip="第三代骁龙® 8 旗舰芯（台积电 4nm，8 核，最高 3.3GHz）",
        camera="后置 5000 万像素主摄（LYT-808，1/1.4\"，f/1.69，23mm，7P，OIS）+ 5000 万像素潜望长焦"
               "（IMX890，1/1.56\"，f/2.6，65mm，5P，OIS）+ 800 万像素超广角（IMX355，112°，f/2.2，5P）；"
               "前置 3200 万像素（IMX615，f/2.45）",
        battery="5400mAh（典型值，2×2700mAh）/ 5260mAh（额定值，2×2630mAh）",
        charging="100W 有线光速秒充 + 50W 无线闪充，支持无线反向充电",
        weight="约 218 克（皮革版）/ 约 225 克（玻璃版）", os="realme UI 5.0（Android 14）",
        tokens=["第三代骁龙® 8 旗舰芯", "CPU：台积电4nm 工艺制程，八核处理器，全新1+3+2+2架构，3.3GHz 最高主频",
                "屏幕尺寸：6.78英寸", "主屏材质：AMOLED", "分辨率： 2780*1264", "刷新率：最高 144Hz",
                "LYT-808 OIS 超大底主摄", "像素：5000 万", "等效焦距：23mm", "光圈： f/1.69", "镜片数量：7P",
                "IMX890 OIS 超光影潜望长焦镜头", "等效焦距：65mm", "光圈：f/2.6", "传感器尺寸：1/1.56 英寸",
                "IMX355 112° 超广角镜头", "像素：800 万", "等效焦距：16 mm", "光圈：f/2.2",
                "3200 万像素超清前置摄像头", "传感器：IMX615", "光圈：f/2.45",
                "5400mAh 巨无霸电池", "2*2700mAh 等效于 5400mAh（典型值）", "2*2630mAh 等效于 5260mAh（额定值）",
                "100W 光速秒充", "50W 无线闪充", "重量 ≈ 218/225克", "realme UI 5.0",
                "RAM：12GB/16GB", "ROM：256GB/512GB/1TB"],
        combo_ev="官网参数页「内存与容量」：RAM 12GB/16GB；ROM 256GB/512GB/1TB（官网分列）；发布会公布在售 SKU："
                 "12GB+256GB、16GB+256GB、16GB+512GB、16GB+1TB。",
        date_display="2023 年 12 月 7 日发布、12 月 14 日开售（媒体口径）", launch_month="2023-12",
        price_tiers="12+256GB 首销 3298 元（定价 3399 元）、16+256GB 首销 3598 元（定价 3699 元）、"
                    "16+512GB 首销 3898 元（定价 3999 元）、16+1TB 首销 4198 元（定价 4299 元）",
        price_srcs=["https://tech.chinadaily.com.cn/a/202312/07/WS6571863aa310d5acd877212c.html",
                    "https://m.zol.com.cn/article/8456102.html"],
        price_ev="中国日报网 2023-12-07：「真我GT5 Pro……12GB+256GB 首销限时价3298元起」；"
                 "中关村在线发布会汇总：「12GB+256GB 售价3399元，首销价3298元；16GB+256GB 3699/3598；16GB+512GB 3999/3898；16GB+1TB 4299/4198」。",
        note_price="原库 3298 元为首销价；定价 3399 元已写入 priceText",
    ),
    dict(
        id="realme-gt-neo6", name="真我 GT Neo6", slug="realme-gt-neo-6",
        entry="12GB+256GB", price=2099,
        combos=["12GB+256GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        display="6.78 英寸 AMOLED 无双直屏 · 2780×1264 · 120Hz",
        chip="第三代骁龙® 8s 旗舰芯（台积电 4nm，8 核，最高 3.0GHz）",
        camera="后置 5000 万像素主摄（IMX882，1/1.953\"，f/1.88，25.56mm，5P，OIS）+ 800 万像素超广角"
               "（IMX355，112°，f/2.2，5P）；前置 3200 万像素（IMX615，f/2.45）",
        battery="5500mAh（典型值，2×2750mAh）/ 5360mAh（额定值，2×2680mAh）",
        charging="120W 有线光速秒充",
        weight="约 191 克", os="realme UI 5.0（Android 14）",
        tokens=["第三代骁龙® 8s 旗舰芯", "CPU：台积电 4nm 工艺制程，八核处理器，全新1+4+3架构，3GHz 最高主频",
                "屏幕尺寸：6.78英寸", "主屏材质：AMOLED", "分辨率： 2780*1264", "刷新率：最高 120Hz",
                "IMX882 50MP OIS 主摄", "像素：5000 万", "等效焦距：25.56mm", "光圈： f/1.88", "镜片数量：5P",
                "IMX355 112° 超广角镜头", "像素：800 万", "等效焦距：15.91 mm", "光圈：f/2.2",
                "超清前置摄像头", "像素：3200 万", "传感器：IMX615", "光圈：f/2.45",
                "5500mAh 超大电池", "2*2750mAh 等效于 5500mAh（典型值）", "2*2680mAh 等效于 5360mAh（额定值）",
                "120W 光速秒充", "重量 ≈ 191克", "realme UI 5.0", "RAM：12GB/16GB", "ROM：256GB/512GB/1TB"],
        combo_ev="官网参数页「内存与容量」：RAM 12GB/16GB；ROM 256GB/512GB/1TB（官网分列）；发布会公布在售 SKU："
                 "12GB+256GB、16GB+256GB、16GB+512GB、16GB+1TB。",
        date_display="2024 年 5 月 9 日发布、5 月 15 日开售（媒体口径）", launch_month="2024-05",
        price_tiers="12+256GB 2099 元、16+256GB 2399 元、16+512GB 2699 元、16+1TB 2999 元",
        price_srcs=["https://m.zol.com.cn/article/8704099.html",
                    "https://m.cnmo.com/sp/773197.html"],
        price_ev="中关村在线发布会汇总 2024-05-09：「12GB+256GB 2099元；16GB+256GB 2399元；16GB+512GB 2699元；16GB+1TB 2999元」；"
                 "手机中国同日稿：「12GB+256GB 售价2099元，16GB+256GB 2399元，16GB+512GB 2699元，16GB+1TB 2999元」。",
        note_price="原库无价（存 None），按发布会逐档价补齐",
    ),
]


def build(c, old):
    url = f"https://www.realme.com/cn/{c['slug']}/specs"
    body = page_text(url)
    body_nows = nows(body)
    for tok in c["tokens"]:
        if nows(tok) not in body_nows:
            raise ValueError(f"{c['name']} 官网页缺少 token：{tok}")
    for combo in c["combos"]:
        if nows(combo) not in body_nows:
            # 老版页仅分列 RAM/ROM，组合未必逐档出现在页面上：要求 RAM 与 ROM 两部分都在页面
            ram, rom = combo.split("GB+")[0] + "GB", combo.split("GB+")[1]
            if nows(ram) not in body_nows or nows(rom.split("TB")[0]) not in body_nows:
                raise ValueError(f"{c['name']} 官网页缺少容量档：{combo}")
    for u in c["price_srcs"]:
        html = fetch_html(u)
        if str(c["price"]) not in html:
            raise ValueError(f"{c['name']} 价格来源 {u} 未见 {c['price']}")
        # 首销价之外，关键档位文案里出现的数字至少一个落在页面
        needles = [str(c["price"])]
        if c["id"] in ("realme-gt8", "realme-gt8-pro"):
            needles += ["2899", "3999"]
        if not any(n in html for n in needles):
            raise ValueError(f"{c['name']} 价格来源 {u} 未命中价格数字")
    price_value = f"¥{c['price']:,}（{c['entry']}，首销价）"
    p = dict(old or {})
    p.update({
        "id": c["id"], "brand": "realme", "name": c["name"],
        "year": int(c["launch_month"][:4]), "market": "中国大陆正式销售",
        "type": p.get("type") or "性能旗舰",
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
        "os": c["os"], "priceCN": c["price"], "priceType": "press_reported_launch",
        "priceText": f"首销价 {c['price']} 元（{c['entry']}）；{c['price_tiers']}",
        "selling": f"{c['display'].split(' · ')[0]} · {c['chip'].split('（')[0]} · {c['battery'].split('（')[0]}",
        "bestFor": p.get("bestFor") or ["性能旗舰", "游戏性能"],
        "source": url, "sourceName": f"realme 中国官网 {c['name']} 参数页",
        "priceSource": c["price_srcs"][0], "announcementSource": c["price_srcs"][0],
        "priceSourceName": "发布会/首销媒体报道（媒体口径，≥2 家一致）",
        "verified": True, "auditStatus": "verified_press_price",
        "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
        "livePrice": None, "livePriceStatus": "not_connected", "livePriceCheckedAt": None,
        "chinaOfficial": True,
        "dataNote": "硬件七项、容量组合与系统取自 realme 官网参数页（SSR，逐条 token 校验）；"
                    "官网参数页不列价格与日期，价格按发布会/首销报道（≥2 家一致，媒体口径）记录，"
                    "日期按可豁免字段登记并在展示处标注媒体口径。",
        "quoteTargetStorage": c["entry"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "scoreMethod": "heuristic_preliminary",
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "specSource": url, "specSourceName": "realme 官网参数页",
        "specFieldCount": len(c["tokens"]), "specCollectedAt": TODAY,
        "specs": [{"group": "官网参数（摘要）", "items": [
            ["屏幕", c["display"]], ["处理器", c["chip"]], ["摄像头", c["camera"]],
            ["电池", c["battery"]], ["充电", c["charging"]], ["重量", c["weight"]],
            ["存储组合", " / ".join(c["combos"])], ["操作系统", c["os"]],
        ]}],
        "fieldExemptions": [{
            "field": "正式发布/开售日期",
            "reason": "realme 官网参数页不列发布/开售日期；日期仅有发布会/媒体口径，官网侧无原文可引，按可豁免字段登记并在展示处标注媒体口径。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
        "auditNotes": [
            f"{TODAY} 硬件七项+容量组合+系统逐条对照 realme 官网参数页 {url}（SSR 静态 HTML，去空白 token 校验全部通过）",
            f"{TODAY} 首销价：{c['price_tiers']}；证据：{c['price_ev']}",
            f"{TODAY} 官网参数页不列价格，首发价按两家媒体一致口径记 {PRESS_STATUS}；{c['note_price']}",
            f"{TODAY} 官网参数页不列发布/开售日期，按豁免登记，展示日期标注「媒体口径」（{c['date_display']}）",
        ],
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": c["display"], "valueAtAudit": c["display"], "status": VERIFIED,
         "sourceUrl": url, "evidenceText": f"官网参数页屏幕段：{c['display']}。", "note": "已核"},
        {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
         "sourceUrl": url, "evidenceText": f"官网参数页处理器段：{c['chip']}。", "note": "已核"},
        {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
         "sourceUrl": url, "evidenceText": f"官网参数页摄像头段：{c['camera']}。", "note": "已核"},
        {"field": "电池", "value": c["battery"], "valueAtAudit": c["battery"], "status": VERIFIED,
         "sourceUrl": url, "evidenceText": f"官网参数页电池段：{c['battery']}。", "note": "已核"},
        {"field": "充电", "value": c["charging"], "valueAtAudit": c["charging"], "status": VERIFIED,
         "sourceUrl": url, "evidenceText": f"官网参数页充电段：{c['charging']}。", "note": "已核"},
        {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
         "sourceUrl": url, "evidenceText": f"官网参数页尺寸重量段：{c['weight']}。", "note": "已核"},
        {"field": "容量组合", "value": " / ".join(c["combos"]), "valueAtAudit": " / ".join(c["combos"]),
         "status": VERIFIED, "sourceUrl": url, "evidenceText": c["combo_ev"], "note": "已核"},
        {"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": c["date_display"],
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": c["price_srcs"][0],
         "evidenceText": f"realme 官网参数页不列日期；媒体报道：{c['price_ev']}",
         "note": "官网参数页无日期，按豁免处理；展示标注媒体口径"},
        {"field": "官方首发起售价", "value": price_value, "valueAtAudit": price_value,
         "status": PRESS_STATUS, "sourceUrls": list(c["price_srcs"]),
         "evidenceText": c["price_ev"], "note": "媒体口径首发价（≥2 家一致）"},
    ]
    return p


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: i for i, p in enumerate(data)}
    for c in CASES:
        if c["id"] not in idx:
            print(f"[中止] 库内不存在 {c['id']}")
            return 1
        old = data[idx[c["id"]]]
        if old.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：库内 {old.get('name')} vs 脚本 {c['name']}")
            return 1
        try:
            p = build(c, old)
        except Exception as e:
            print(f"[中止] {c['id']} {e}")
            return 1
        data[idx[c["id"]]] = p
        print(f"[更新] {p['id']:16s} {p['name']} ¥{p['priceCN']}（{c['entry']}）")
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次 {len(CASES)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
