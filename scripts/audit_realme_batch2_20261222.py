#!/usr/bin/env python3
"""realme 待审 8 台（第二批）：官网参数页原文 + 发布会/首销价（2026-12-22）。

机型：
  真我 Neo8 / Neo7 Turbo / Neo7x / Neo7 SE / Neo7 / GT5 / GT2 Pro / GT Neo5

口径要点：
  - 官网参数页（实发 SSR 静态 HTML）逐条 token 校验；老机型（GT5/GT Neo5/GT2 Pro）官网按
    RAM/ROM 分列或分版本，容量组合按官网列出的容量 + 发布会 SKU 记录，版本差异写入说明；
  - GT2 Pro 用 realme 官网新闻稿（/cn/newsroom/GT2-Pro）原价目表，走官方价档（verified）；
  - 其余 7 台走两家媒体一致的媒体价档（verified_press_price）；
  - Neo8 首销 2399、Neo7 Turbo 1999、Neo7x 1299、Neo7 SE 1799、Neo7 2099、GT5 2999、GT Neo5 2499。

用法：python scripts/audit_realme_batch2_20261222.py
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
        id="realme-neo8", name="真我 Neo8", slug="realme-neo-8",
        entry="12GB+256GB", price=2399,
        combos=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        display="6.78 英寸 AMOLED 柔性直屏 · 2772×1272 · 165Hz",
        chip="第五代骁龙®8 移动平台（8 核心，最高 3.8GHz）",
        camera="后置 5000 万像素广角主摄（f/1.8，24mm，6P，AF，两轴 OIS）+ 800 万像素超广角（f/2.2，16mm，5P，112°）"
               "+ 5000 万像素长焦（f/2.8，80mm，4P，AF，两轴 OIS）；前置 1600 万像素（f/2.4，23mm，4P）",
        battery="8000mAh（典型值）/ 7750mAh（额定值）",
        charging="80W 有线超级闪充（UFCS 80W）",
        weight="约 215 克", os="realme UI 7.0",
        tokens=["6.78 英寸", "FHD+ 2772×1272 像素，450 PPI", "最高支持165Hz刷新率", "AMOLED 柔性屏",
                "第五代骁龙®8移动平台，8 核心（2 超大核+6 大核）", "最高主频 3.8GHz",
                "5000万像素广角摄像头：f/1.8，等效焦距 24 毫米，6P 镜头，支持 AF 自动对焦，支持两轴 OIS 防抖",
                "800万像素超广角摄像头：f/2.2，等效焦距 16 毫米，5P 镜头，112° 广视角",
                "5000万像素长焦摄像头：f/2.8，等效焦距 80 毫米，4P 镜头，支持 AF 自动对焦，支持两轴 OIS 防抖",
                "1600 万像素摄像头：f/2.4，等效焦距 23 毫米，4P 镜头",
                "8000mAh/29.76Wh(典型值)", "7750mAh/28.83Wh(额定值)",
                "最大支持： 80 W 超级闪充，80 W UFCS 融合快充", "约 215 克", "realme UI 7.0"],
        combo_ev="官网参数页「存储 RAM容量+ROM容量」：12GB+256GB，16GB+256GB，12GB+512GB，16GB+512GB，16GB+1TB。",
        date_display="2026 年 1 月 22 日发布并开售（媒体口径）", launch_month="2026-01",
        price_tiers="12+256GB 2399 元、16+256GB 2699 元、12+512GB 2899 元、16+512GB 3199 元、16+1TB 3699 元（首销立减 200 元后）",
        price_srcs=["https://www.nfnews.com/content/voDDa5Qmow.html",
                    "https://finance.sina.com.cn/tech/2026-01-22/doc-inhietyr7203364.shtml"],
        price_ev="南方+ 2026-01-22：「最低配置(12GB+256GB)首销价2399元，国补到手价2039.15元」；"
                 "新浪科技同日稿：「首销立减200元，首销价2399元起，国补后到手价2039.15元起」，并列出 16+256 2699、12+512 2899、16+512 3199、16+1TB 3699。",
        note_price="原库无价（price_pending），按首销价补齐",
    ),
    dict(
        id="realme-neo7-turbo", name="真我 Neo7 Turbo", slug="realme-neo-7-turbo",
        entry="12GB+256GB", price=1999,
        combos=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB"],
        display="6.80 英寸护眼直屏 · 2800×1280 · 144Hz",
        chip="MediaTek 天玑9400e（4nm，全大核，最高 3.4GHz）",
        camera="后置 5000 万像素主摄（IMX882，1/1.953\"，f/1.8，26mm，5P，OIS）+ 800 万像素超广角（OV08D10，112°，f/2.2，5P）；"
               "前置 1600 万像素（IMX480，f/2.4，23mm，4P）",
        battery="7200mAh（典型值）/ 7040mAh（额定值）",
        charging="100W 有线超级闪充",
        weight="约 205 克", os="realme UI 6.0（Android 15）",
        tokens=["天玑9400e", "CPU：4nm工艺制程，64位数全大核架构，最高主频3.4GHz",
                "屏幕尺寸：6.80英寸", "屏幕分辨率：FHD+ 2800×1280像素", "144Hz 1.5K护眼直屏",
                "50MP 超清主摄", "索尼IMX882", "传感器尺寸：1/1.953’’", "光圈：f/1.8", "等效焦距：26mm",
                "8MP超广角镜头", "OMNIVISION OV08D10", "FOV：112°", "光圈：f/2.2",
                "16MP超清前置摄像头", "传感器：索尼IMX480", "传感器光圈：f/2.4",
                "100W超级闪充", "7200mAh泰坦电池（典型值）", "电池容量额定值：7040mAh",
                "灰色: 约205g", "realme UI 6.0", "运行内存：12GB/16GB", "存储空间：256GB/512GB"],
        combo_ev="官网参数页「内存与容量」：运行内存 12GB/16GB；存储空间 256GB/512GB（官网分列）；"
                 "在售 SKU：12GB+256GB、16GB+256GB、12GB+512GB、16GB+512GB。",
        date_display="2025 年 5 月 29 日发布、5 月 31 日开售（媒体口径）", launch_month="2025-05",
        price_tiers="12+256GB 1999 元、16+256GB 2299 元、12+512GB 2499 元、16+512GB 2699 元",
        price_srcs=["https://www.163.com/dy/article/K0O4QCIR051189P5.html",
                    "https://finance.sina.com.cn/tech/roll/2025-05-29/doc-ineyfkha9637631.shtml"],
        price_ev="网易（发布会汇总）2025-05-29：「12GB+256GB 1999元、16GB+256GB 2299元、12GB+512GB 2499元、16GB+512GB 2699元，5月31日10:00开售」；"
                 "新浪财经同日稿：「真我Neo7 Turbo 12GB+256GB版1999元」并写 5月31日10:00 全渠道开售。",
        note_price="原库 2595 元为 ZOL 参考价，纠正为首发 1999 元起",
    ),
    dict(
        id="realme-neo7x", name="真我 Neo7x", slug="realme-neo-7x",
        entry="8GB+256GB", price=1299,
        combos=["8GB+256GB", "12GB+512GB"],
        display="6.67 英寸 AMOLED 电竞直屏 · 2400×1080 · 120Hz",
        chip="第四代骁龙®6 性能芯（最高 2.3GHz）",
        camera="后置 5000 万像素摄像头（OV50D40，1/2.88\"，F1.8，27mm，5P）；前置 1600 万像素（F2.4，4P）",
        battery="6000mAh（典型值）/ 5860mAh（额定值）",
        charging="45W 有线智慧快充",
        weight="约 194 克", os="realme UI 6.0（Android 15）",
        tokens=["第四代骁龙® 6 性能芯", "2.3GHz最高主频", "120Hz AMOLED 电竞直屏",
                "屏幕尺寸：6.67 英寸", "分辨率：1080*2400",
                "5000 万超清影像", "传感器：OV50D40", "传感器尺寸：1/2.88\"", "光圈：F1.8",
                "1600 万像素超清自拍相机", "光圈：f2.4",
                "45W 智慧快充", "6000mAh 泰坦电池（典型值）", "电池容量额定值  5860mAh",
                "重量≈194g", "realme UI 6.0", "运行内存： 8GB、12GB", "存储空间：128GB、256GB、512GB"],
        combo_ev="官网参数页「内存与容量」：运行内存 8GB/12GB；存储空间 128GB/256GB/512GB（官网分列）；"
                 "在售 SKU：8GB+256GB、12GB+512GB。",
        date_display="2025 年 2 月 25 日发布并预售（媒体口径）", launch_month="2025-02",
        price_tiers="8+256GB 1299 元、12+512GB 1599 元（首销价）",
        price_srcs=["https://www.ithome.com/0/833/526.htm",
                    "https://g.pconline.com.cn/x/188/18889842.html"],
        price_ev="IT之家 2025-02-25：「8+256GB 1299 元；12+512GB 1599 元」；"
                 "太平洋科技同日稿：「8+256GB 售价1299元；12+512GB 售价1599元」。",
        note_price="原库无价（price_unavailable），按首销价补齐",
    ),
    dict(
        id="realme-neo7-se", name="真我 Neo7 SE", slug="realme-neo-7-se",
        entry="8GB+256GB", price=1799,
        combos=["8GB+256GB", "12GB+256GB", "12GB+512GB", "16GB+512GB"],
        display="6.78 英寸护眼电竞直屏 · 450PPI 超视网膜分辨率 · 局部峰值亮度 6000nit",
        chip="MediaTek 天玑8400-MAX（4nm，8 核，最高 3.25GHz）",
        camera="后置 5000 万像素主摄（IMX882，1/1.953\"，f/1.8，26mm，5P，OIS）+ 800 万像素超广角（112°，f/2.2，5P）；"
               "前置 1600 万像素（f/2.4，23mm，4P）",
        battery="7000mAh（典型值）/ 6850mAh（额定值）",
        charging="80W 有线智慧闪充",
        weight="约 212 克", os="realme UI 6.0（Android 15）",
        tokens=["MediaTek 天玑8400-MAX", "CPU: 4nm工艺，八核 64 位，3.25GHz 最高主频",
                "屏幕尺寸：6.78 英寸", "分辨率：450PPI 超视网膜分辨率", "局部峰值亮度：6000nit",
                "5000 万像素超清主摄", "索尼 IMX882", "传感器尺寸：1/1.953”", "等效焦距：26mm", "光圈：f/1.8",
                "800 万像素超广角摄像头", "等效焦距：16mm", "FOV：112°", "光圈：f/2.2",
                "索尼 1600 万像素超清自拍相机", "光圈：f/2.4",
                "80W 智慧闪充", "7000mAh 长续航（典型值）", "电池容量额定值 6850mAh",
                "重量:  约212g", "realme UI 6.0", "运行内存：8GB/12GB/16GB", "存储空间：256/512GB UFS4.0"],
        combo_ev="官网参数页「内存与容量」：运行内存 8GB/12GB/16GB；存储空间 256GB/512GB（官网分列）；"
                 "发布会在售 SKU：8GB+256GB、12GB+256GB、12GB+512GB、16GB+512GB。",
        date_display="2025 年 2 月 25 日发布并开售（媒体口径）", launch_month="2025-02",
        price_tiers="8+256GB 1799 元、12+256GB 1899 元、12+512GB 2199 元、16+512GB 2499 元",
        price_srcs=["https://www.ithome.com/0/833/523.htm",
                    "https://finance.sina.cn/tech/2025-02-25/detail-inemswwc1195445.d.html"],
        price_ev="IT之家 2025-02-25：「8GB+256GB 定价 1799 元；12GB+256GB 1899 元；12GB+512GB 2199 元；16GB+512GB 2499 元」；"
                 "新浪财经同日稿逐档同价。",
        note_price="原库无价，按发布会首销价补齐",
    ),
    dict(
        id="realme-neo7", name="真我 Neo7", slug="realme-neo-7",
        entry="12GB+256GB", price=2099,
        combos=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        display="6.78 英寸 1.5K 直屏 · 2780×1264 · 局部峰值亮度 6000nit",
        chip="MediaTek 天玑9300+（4nm，8 核，最高 3.4GHz）",
        camera="后置 5000 万像素主摄（IMX882，1/1.953\"，f/1.88，26mm，5P，OIS）+ 800 万像素超广角（112°，f/2.2，5P）；"
               "前置 1600 万像素（f/2.4，23mm，4P）",
        battery="7000mAh（典型值）/ 6850mAh（额定值）",
        charging="80W 有线智慧闪充",
        weight="约 213 克", os="realme UI 6.0（Android 15）",
        tokens=["MediaTek 天玑9300+", "CPU: 4nm ，八核 64 位，3.4GHz 最高主频",
                "屏幕尺寸：6.78 英寸", "分辨率：1.5k 2780*1264", "局部峰值亮度：6000nit",
                "5000 万像素超清主摄", "索尼 IMX882", "传感器尺寸：1/1.953”", "等效焦距：26mm", "光圈：f/1.88",
                "800 万像素超广角摄像头", "等效焦距：16mm", "FOV：112°", "光圈：f/2.2",
                "索尼 1600 万像素超清自拍相机", "光圈：f/2.4",
                "80W 智慧闪充", "7000mAh 长续航（典型值）", "电池容量额定值 6850mAh",
                "重量:  213g", "realme UI 6.0", "运行内存：12/16GB", "存储空间：256/512GB/1TB"],
        combo_ev="官网参数页「内存与容量」：运行内存 12GB/16GB；存储空间 256GB/512GB/1TB（官网分列）；"
                 "发布会在售 SKU：12GB+256GB、16GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB。",
        date_display="2024 年 12 月 11 日发布、12 月 16 日开售（媒体口径）", launch_month="2024-12",
        price_tiers="12+256GB 2099 元（首销限时价）、16+256GB 2299 元、12+512GB 2499 元、16+512GB 2799 元、16+1TB 3299 元",
        price_srcs=["https://www.sznews.com/news/content/2024-12/11/content_31387161.htm",
                    "https://m.cnmo.com/news/u_20488.html"],
        price_ev="深圳新闻网 2024-12-11：「12GB+256GB 首销限时价2099元；16GB+256GB 2299元；12GB+512GB 2499元；16GB+512GB 2799元；16+1T 3299元」；"
                 "手机中国同日稿逐档同价，并写 12 月 16 日全渠道开售。",
        note_price="原库无价，按发布会逐档价补齐",
    ),
    dict(
        id="realme-z18571856215", name="真我 GT5", slug="realme-gt-5",
        entry="12GB+256GB", price=2999,
        combos=["12GB+256GB", "16GB+512GB", "24GB+1TB"],
        display="6.74 英寸 AMOLED 直屏 · 2772×1240 · 144Hz",
        chip="第二代骁龙® 8 旗舰芯（4nm，8 核，最高 3.2GHz）",
        camera="后置 5000 万像素主摄（IMX890，1/1.56\"，f/1.88，24mm，6P，OIS）+ 800 万像素超广角（112°，f/2.2，5P）"
               "+ 200 万像素微距（f/2.4，22mm，3P）；前置 1600 万像素（S5K3P9，f/2.45）",
        battery="5240mAh（150W 版典型值，2×2620mAh）/ 5080mAh（额定值）；240W 版 4600mAh",
        charging="150W 有线光速秒充（240W 版为 240W 满级秒充）",
        weight="约 205 克", os="realme UI 4.0（Android 13）",
        tokens=["第二代骁龙® 8 旗舰芯", "CPU：4nm 制程工艺，八核处理器，1颗 3.2GHz L2超大核",
                "屏幕尺寸：6.74英寸", "分辨率： 2772*1240", "刷新率：最高144Hz",
                "索尼 IMX 890 OIS 主摄", "像素：5000 万", "等效焦距：24mm", "光圈： f/1.88",
                "112° 超大广角", "像素：800 万", "光圈：f/2.2",
                "微距镜头", "像素：200 万", "光圈：f/2.4",
                "1600 万前置摄像头", "传感器：Samsung S5K3P9", "光圈：f/2.45",
                "150W 光速秒充", "2*2620mAh 等效于 5240mAh（典型值）", "2*2540mAh 等效于 5080mAh（额定值）",
                "240W 满级秒充", "2*2300mAh 等效于 4600mAh（典型值）",
                "重量 ≈ 205 克", "realme UI 4.0", "RAM：12GB/16GB", "RAM：24GB", "ROM：256GB/512GB", "ROM：1TB"],
        combo_ev="官网参数页「内存与容量」：真我GT5 240W 配置 RAM 24GB/ROM 1TB；真我GT5 配置 RAM 12GB/16GB、ROM 256GB/512GB（官网分列/分版本）；"
                 "发布会在售 SKU：12GB+256GB、16GB+512GB（150W 版）、24GB+1TB（240W 版）。",
        date_display="2023 年 8 月 28 日发布、9 月 4 日开售（媒体口径）", launch_month="2023-09",
        price_tiers="150W 版 12+256GB 2999 元、16+512GB 3299 元；240W 版 24GB+1TB 3799 元",
        price_srcs=["https://www.bjnews.com.cn/detail/1693231389168829.html",
                    "https://wap.zol.com.cn/1857/1856215/index.html"],
        price_ev="新京报 2023-08-28：「真我GT5 240W秒充版：24GB+1TB 3799元；150W秒充版：16GB+512GB 3299元，12GB+256GB 2999元」；"
                 "中关村在线参数/报价页列 12GB+256GB 2999元、16GB+512GB 3299元、24GB+1TB 3799元。",
        note_price="原库 2999 元正确，补来源；150W/240W 双版本差异写入 battery/charging",
    ),
    dict(
        id="realme-z13971396428", name="真我 GT2 Pro", slug="realme-gt-2-pro",
        entry="8GB+128GB", price=3699, official_price=True,
        combos=["8GB+128GB", "8GB+256GB", "12GB+256GB", "12GB+512GB"],
        display="6.7 英寸 AMOLED 直屏 · 3216×1440 · 1-120Hz 智能动态刷新率",
        chip="全新一代骁龙 8 旗舰处理器（4nm，8 核，X2 超大核 3.0GHz）",
        camera="后置 5000 万像素主摄（IMX766，1/1.56\"，F1.8，23.6mm，6P，OIS）+ 5000 万像素超广角（150°，F2.2，15mm，6P）"
               "+ 40 倍显微镜镜头（最高 40 倍，物距 4.7mm）；前置 3200 万像素（IMX615，F2.4）",
        battery="5000mAh（典型值，2×2500mAh）/ 4880mAh（额定值，2×2440mAh）",
        charging="65W 有线智慧闪充",
        weight="约 189 克（大师·纸/大师·森）/ 约 199 克（锻黑/钛蓝）", os="realme UI 3.0（Android 12）",
        tokens=["全新一代骁龙 8 旗舰处理器", "CPU：4nm 制程工艺，八核处理器，X2 超大核峰值主频 3.0 GHz",
                "屏幕尺寸：6.7英寸", "分辨率： WQHD+ 1440x3216", "刷新率：1-120Hz 智能动态刷新率",
                "索尼 IMX 766 OIS 主摄", "像素：5000 万", "等效焦距：23.6mm", "光圈： F1.8",
                "150° 超大广角", "像素：5000万", "光圈：F2.2",
                "40 倍显微镜镜头", "物距：4.7mm",
                "3200 万前置摄像头", "传感器：SONY IMX615", "光圈：F2.4",
                "65W 智慧闪充", "2*2500mAh 等效于 5000mAh（典型值）", "2*2440mAh 等效于 4880mAh（额定值）",
                "重量≈ 199 克", "重量≈ 189 克", "realme UI 3.0", "RAM：8GB/12GB", "ROM：128GB/256GB/512GB"],
        combo_ev="官网参数页「内存与容量」：RAM 8GB/12GB；ROM 128GB/256GB/512GB（官网分列）；"
                 "官网新闻稿公布 SKU：8GB+128GB、8GB+256GB、12GB+256GB、12GB+512GB。",
        date_display="2022 年 1 月 4 日发布、1 月 7 日开售（官方新闻稿）", launch_month="2022-01",
        price_tiers="定价 8+128GB 3899 元、8+256GB 4199 元、12+256GB 4499 元、12+512GB 4999 元；首销价 3699 / 3999 / 4299 / 4799 元",
        price_srcs=["https://www.realme.com/cn/newsroom/GT2-Pro"],
        price_ev="realme 官网新闻稿《为年轻人定制的高端旗舰 真我GT2 Pro售价3699元起》：「真我GT2 Pro售价：8+128GB 3899元，8+256GB 4199元，12+256GB 4499元，12+512GB 4999元；全版本首销限时立减200元……首销价分别为：8+128GB 3699元，8+256GB 3999元，12+256GB 4299元，12+512GB 4799元」。",
        note_price="原库 2799 元非首发价（第三方/渠道价）；改按官网新闻稿首销价 3699 元（定价 3899 元）",
    ),
    dict(
        id="realme-z14581457605", name="真我 GT Neo5", slug="realme-gt-neo-5",
        entry="8GB+256GB", price=2499,
        combos=["8GB+256GB", "12GB+256GB", "16GB+256GB", "16GB+1TB"],
        display="6.74 英寸 AMOLED 直屏 · 2772×1240 · 144Hz",
        chip="骁龙® 8+ 5G 旗舰芯（4nm，8 核，最高 3.0GHz）",
        camera="后置 5000 万像素主摄（IMX890，1/1.56\"，f/1.88，23.6mm，6P，OIS）+ 800 万像素超广角（112°，f/2.2，5P）"
               "+ 200 万像素显微镜镜头（5.5mm，f/3.3，3P）；前置 1600 万像素（S5K3P9，F2.45）",
        battery="5000mAh（150W 版典型值，2×2500mAh）/ 4850mAh（额定值）；240W 版 4600mAh",
        charging="150W 有线光速秒充（240W 版为 240W 满级秒充）",
        weight="约 199 克", os="realme UI 4.0（Android 13）",
        tokens=["骁龙® 8+ 5G 旗舰芯", "GPU：Adreno GPU 730",
                "屏幕尺寸：6.74英寸", "分辨率： 2772*1240", "刷新率：最高144Hz",
                "索尼 IMX 890 OIS 主摄", "像素：5000 万", "等效焦距：23.6mm", "光圈： f/1.88",
                "112° 超大广角", "像素：800 万", "光圈：f/2.2",
                "5.5 mm显微镜镜头", "像素：200 万", "光圈：f/3.3",
                "1600 万前置摄像头", "传感器：Samsung S5K3P9", "光圈：F2.45",
                "150W 光速秒充", "2*2500mAh 等效于 5000mAh（典型值）", "2*2425mAh 等效于 4850mAh（额定值）",
                "240W 满级秒充", "2*2300mAh 等效于 4600mAh（典型值）",
                "重量 ≈ 199 克", "realme UI 4.0", "RAM：8GB/12GB/16GB", "ROM：256GB", "RAM：16GB", "ROM：256GB/1TB"],
        combo_ev="官网参数页「内存与容量」：150W 版 RAM 8GB/12GB/16GB + ROM 256GB；240W 版 RAM 16GB + ROM 256GB/1TB；"
                 "发布会在售 SKU：8GB+256GB、12GB+256GB、16GB+256GB（150W 版）、16GB+256GB（240W 版）、16GB+1TB（240W 版）。",
        date_display="2023 年 2 月 9 日发布、2 月 15 日开售（媒体口径）", launch_month="2023-02",
        price_tiers="150W 版 8+256GB 2499 元、12+256GB 2699 元、16+256GB 2899 元；240W 版 16+256GB 3199 元、16+1TB 3499 元",
        price_srcs=["https://economy.southcn.com/node_b416e11004/8b9b8d0902.shtml",
                    "https://ithome.com/0/673/276.htm"],
        price_ev="南方经济 2023-02-09：「150W+5000mAh 版：8GB+256GB 首销价2499元；12GB+256GB 2699元；16GB+256GB 2899元。240W+4600mAh 版：16GB+256GB 3199元；16GB+1TB 3499元」；"
                 "IT之家 2023-02-14 开售稿逐档同价。",
        note_price="原库 2499 元正确，补来源与容量档；150W/240W 双版本差异写入 battery/charging",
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
            ram, rom = combo.split("GB+")[0] + "GB", combo.split("GB+")[1]
            rom_num = re.match(r"\d+", rom).group(0)
            if nows(ram) not in body_nows or (nows(rom) not in body_nows and nows(rom_num) not in body_nows):
                raise ValueError(f"{c['name']} 官网页缺少容量档：{combo}")
    official_price = bool(c.get("official_price"))
    price_srcs = list(c["price_srcs"])
    for u in price_srcs[1:] if official_price else price_srcs:
        html = fetch_html(u)
        if str(c["price"]) not in html:
            raise ValueError(f"{c['name']} 价格来源 {u} 未见 {c['price']}")
    if official_price:
        html = fetch_html(price_srcs[0])
        if str(c["price"]) not in html or str(c["price"] + 200) not in html:
            raise ValueError(f"{c['name']} 官方新闻稿未见首销价/定价")
    price_value = f"¥{c['price']:,}（{c['entry']}，{'首销价' if not official_price else '官方新闻稿首销价'}）"
    p = dict(old or {})
    p.update({
        "id": c["id"], "brand": "realme", "name": c["name"],
        "year": int(c["launch_month"][:4]), "market": "中国大陆正式销售",
        "type": p.get("type") or "性能旗舰",
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
        "os": c["os"], "priceCN": c["price"],
        "priceType": "official_launch_msrp" if official_price else "press_reported_launch",
        "priceText": ("官方新闻稿首发价：首销价 %d 元（%s）；%s" % (c["price"], c["entry"], c["price_tiers"]))
                     if official_price else f"首销价 {c['price']} 元（{c['entry']}）；{c['price_tiers']}",
        "selling": f"{c['display'].split(' · ')[0]} · {c['chip'].split('（')[0]} · {c['battery'].split('（')[0]}",
        "bestFor": p.get("bestFor") or ["性能旗舰", "游戏性能"],
        "source": url, "sourceName": f"realme 中国官网 {c['name']} 参数页",
        "priceSource": price_srcs[0], "announcementSource": price_srcs[0],
        "priceSourceName": "realme 官网新闻稿（官方价目表）" if official_price else "发布会/首销媒体报道（媒体口径，≥2 家一致）",
        "verified": True, "auditStatus": "verified" if official_price else "verified_press_price",
        "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
        "livePrice": None, "livePriceStatus": "not_connected", "livePriceCheckedAt": None,
        "chinaOfficial": True,
        "dataNote": "硬件七项、容量组合与系统取自 realme 官网参数页（SSR，逐条 token 校验）；"
                    + ("价格取 realme 官网新闻稿原价目表；" if official_price else "官网参数页不列价格，价格按发布会/首销报道（≥2 家一致，媒体口径）记录；")
                    + "日期按可豁免字段登记并在展示处标注媒体口径。",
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
            f"{TODAY} " + ("官网新闻稿给出官方价目表，按官方首发价档记录" if official_price else f"官网参数页不列价格，首发价按两家媒体一致口径记 {PRESS_STATUS}") + f"；{c['note_price']}",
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
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": price_srcs[0],
         "evidenceText": f"realme 官网参数页不列日期；证据：{c['price_ev']}",
         "note": "官网参数页无日期，按豁免处理；展示标注媒体口径"},
        {"field": "官方首发起售价", "value": price_value, "valueAtAudit": price_value,
         "status": VERIFIED if official_price else PRESS_STATUS,
         **({"sourceUrl": price_srcs[0]} if official_price else {"sourceUrls": list(price_srcs)}),
         "evidenceText": c["price_ev"],
         "note": "官方新闻稿价目表" if official_price else "媒体口径首发价（≥2 家一致）"},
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
        print(f"[更新] {p['id']:18s} {p['name']} ¥{p['priceCN']}（{c['entry']}） {p['auditStatus']}")
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次 {len(CASES)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
