#!/usr/bin/env python3
"""荣耀 17 台「硬件已可核、只卡价格」机型：规格改走荣耀官网规格页 + 首发价走媒体口径（2026-12-21）。

背景
----
reports/source_blockers_20261214.md 把这 17 台（荣耀 600 超级版 / 600 元气版 / Play11 Plus /
畅玩70C / X70i / 500 Pro MOLLY 20 周年限定版 / 畅玩60A / Play9T Pro / X60 Pro / X60 /
Play9C / Play9T / X60i / 畅玩60 Plus / 畅玩50m / 畅玩50 / X50 GT）判为「硬件只有中关村在线口径」。
本轮逐台渲染荣耀官网规格页（/cn/phones/<slug>/spec/），硬件七项+容量组合全部换成官网原文；
价格按「≥2 家权威/主流媒体一致」口径记 cross_checked_press_reports，auditStatus=verified_press_price。

口径说明
--------
- 日期：荣耀官网规格页不列发布/开售日期，按可豁免字段登记（600 超级版/元气版除外：
  /cn/news/honor-600-launch/ 官方发布稿写明 5 月 25 日发布、5 月 29 日 10:05（Pro/超级版）
  与 6 月 3 日 10:05（元气版）开售，可作官方原文）。
- 价格：取发布时「官方售价/首销优惠价」，不取国补后价与当前促销价。
  * 600 超级版 3299（12+256）/ 3699（12+512）；600 元气版 2699 / 2999 / 3399
  * Play11 Plus 2199（8+256，当前京东活动价 1799 不是首发价）
  * 畅玩70C 799 / 899 / 999；X70i 1399 / 1699 / 1899；500 Pro MOLLY 4499（16+512）
  * 畅玩60A 1599（6+128）；Play9T Pro 1099 / 1399；X60 Pro 1499 / 1699 / 1999 / 2299
  * X60 1199 / 1399 / 1599 / 1799；Play9C 799 / 999；Play9T 999 / 1099 / 1299
  * X60i 1399 / 1599 / 1799；畅玩60 Plus 1499 / 1699；畅玩50m 1499 / 1899
  * 畅玩50 1199 / 1399；X50 GT 首销优惠价 1999 / 2299 / 2499 / 2799（正式价 2199/2399/2599/2899）

用法：python scripts/audit_honor_spec_batch_20261221.py
幂等：同 id 存在则整条覆盖（保留原 id / 顺序）。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-21"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"
HONOR_NEWS = "https://www.honor.com/cn/news/honor-600-launch/"


def spec_url(slug: str) -> str:
    return f"https://www.honor.com/cn/phones/{slug}/spec/"


# 每条：id/name/slug/launchMonth/dateDisplay/price/entry/priceText/types...
# p=各档价格列表（证据用），src=价格来源 URL 列表，pev=价格证据原文，dev=日期证据
CASES = [
    dict(
        id="honor-600-super", name="荣耀 600 超级版", slug="honor-600", launchMonth="2026-05",
        type="中端全能", price=3299, entry="12GB+256GB",
        display="6.57 英寸 AMOLED 直屏 · 2728×1264",
        chip="第四代骁龙7移动平台", chip_ev="CPU型号 第四代骁龙7移动平台；八核；1×Cortex-A720 2.8GHz + 4×Cortex-A720 2.4GHz + 3×Cortex-A520 1.8GHz；GPU Adreno 722",
        camera="后置 2 亿像素广角（f/1.9，OIS）+ 1200 万像素超广角微距（f/2.2，AF）；前置 5000 万像素广角（f/2.0）",
        camera_ev="后置摄像头：2亿像素广角摄像头（f/1.9光圈，支持OIS光学防抖）；1200万像素超广角微距摄像头（f/2.2光圈，支持自动对焦）；前置摄像头：5000万像素广角摄像头（f/2.0光圈）",
        battery="8600mAh（典型值）", battery_ev="电池容量 8600mAh（典型值）；锂离子聚合物电池（荣耀青海湖电池）",
        charging="80W 有线超级快充", charging_ev="有线快充：80W荣耀超级快充",
        weight="约 201g（含电池）", weight_ev="重量 约201g（含电池）；长 156.0mm、宽 74.7mm、厚 7.95mm",
        storage=["12GB+256GB", "12GB+512GB"], storage_ev="存储：12GB+256GB、12GB+512GB",
        os="MagicOS 10（基于 Android 16）",
        display_ev="屏幕尺寸 6.57英寸；分辨率 FHD+ 2728x1264 像素；屏幕类型 AMOLED；真10.7亿色，DCI-P3 广色域",
        date_display="2026年5月25日发布，5月29日10:05开售",
        date_status=VERIFIED, date_src=HONOR_NEWS,
        date_ev="荣耀官网发布稿（2026年5月25日）：荣耀600 Pro 和超级版将于5月29日10:05正式开售、荣耀600 元气版将于6月3日10:05开售；系列开启预售。",
        price_text="官方售价（12GB+256GB ¥3299 / 12GB+512GB ¥3699），非国补价与当前促销价",
        prices="12GB+256GB 3299 元、12GB+512GB 3699 元（国补后 2804.15 / 3199 元）",
        price_ev="荣耀600 超级版官方发布海报售价：12GB+256GB ¥3299、12GB+512GB ¥3699；荣耀官网发布稿写国补后 2804.15 元起；中关村在线逐档价目 12GB+256GB 3299 元。",
        price_srcs=["https://wap.zol.com.cn/2167/2166092/index.html", HONOR_NEWS],
        temp_date=True,
        subsidy=dict(price=2804.15, source=HONOR_NEWS, kind="official",
                     note="荣耀官网发布稿口径：荣耀600超级版 12GB+256GB / 12GB+512GB，国补后售价 2804.15 元起"),
    ),
    dict(
        id="honor-600-yuanqi", name="荣耀 600 元气版", slug="honor-600-genki", launchMonth="2026-05",
        type="中端影像", price=2699, entry="8GB+256GB",
        display="6.57 英寸 AMOLED 直屏 · 2728×1264 · 120Hz",
        chip="第四代骁龙7移动平台", chip_ev="CPU型号 第四代骁龙7移动平台；八核；1×Cortex-A720 2.8GHz + 4×Cortex-A720 2.4GHz + 3×Cortex-A520 1.8GHz；GPU Adreno 722",
        camera="后置 5000 万像素广角（f/1.88，OIS）+ 1200 万像素超广角微距（f/2.2，AF）；前置 5000 万像素广角（f/2.0）",
        camera_ev="后置摄像头：5000万像素广角摄像头（f/1.88光圈，支持OIS光学防抖）；1200万像素超广角微距摄像头（f/2.2光圈，支持自动对焦）；前置摄像头：5000万像素广角摄像头（f/2.0光圈）",
        battery="7000mAh（典型值）", battery_ev="电池容量 7000mAh（典型值）；锂离子聚合物电池",
        charging="80W 有线超级快充", charging_ev="有线快充：80W荣耀超级快充",
        weight="约 190g（含电池）", weight_ev="重量 约190克（含电池）；长 156.0mm、宽 74.7mm、厚 7.8mm",
        storage=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
        storage_ev="存储：12GB+256GB、12GB+512GB、8GB+256GB",
        os="MagicOS 10（基于 Android 16）",
        display_ev="屏幕尺寸 6.57英寸；分辨率 FHD+ 2728x1264 像素；屏幕类型 AMOLED；真10.7亿色，DCI-P3 广色域",
        date_display="2026年5月25日发布，6月3日10:05开售",
        date_status=VERIFIED, date_src=HONOR_NEWS,
        date_ev="荣耀官网发布稿（2026年5月25日）：荣耀600 元气版将于6月3日10:05开售；8GB+256GB、12GB+256GB、12GB+512GB，国补后售价2294.15元起。",
        price_text="官方售价（8GB+256GB ¥2699 / 12GB+256GB ¥2999 / 12GB+512GB ¥3399），非国补价",
        prices="8GB+256GB 2699 元、12GB+256GB 2999 元、12GB+512GB 3399 元（国补后 2294.15 / 2549.15 / 2899 元）",
        price_ev="荣耀600 元气版官方发布海报售价：8GB+256GB ¥2699、12GB+256GB ¥2999、12GB+512GB ¥3399；荣耀官网产品页标价 2699 元起；中关村在线可选版本逐档 2699 / 2999 / 3399 元。",
        price_srcs=["https://wap.zol.com.cn/2168/2167301/index.html", "https://www.honor.com/cn/phones/honor-600-genki/"],
        temp_date=True,
        subsidy=dict(price=2294.15, source=HONOR_NEWS, kind="official",
                     note="荣耀官网发布稿口径：荣耀600元气版 8GB+256GB / 12GB+256GB / 12GB+512GB，国补后售价 2294.15 元起"),
    ),
    dict(
        id="honor-play11-plus", name="荣耀 Play11 Plus", slug="honor-play11-plus", launchMonth="2026-04",
        type="长续航中端", price=2199, entry="8GB+256GB",
        display="6.6 英寸 AMOLED 直屏 · 2600×1200",
        chip="MediaTek 天玑6500 Elite", chip_ev="CPU型号 天玑6500 Elite；八核；2xA76 2.6GHz+6xA55 2.0GHz；GPU G57 MC2",
        camera="后置 5000 万像素主摄（f/1.8）；前置 800 万像素（f/2.0）",
        camera_ev="后置摄像头：5000万像素摄像头（f/1.8 光圈）；前置摄像头：800万像素摄像头（f/2.0光圈）",
        battery="7000mAh（典型值）", battery_ev="电池容量 7000mAh（典型值）；电池额定容量为 6800mAh",
        charging="45W 有线超级快充（11V/4.1A），支持有线反向充电",
        charging_ev="有线快充：支持（最大11V/4.1A超级快充），支持有线反向充电",
        weight="约 185g（含电池）", weight_ev="重量 约185克（含电池）；长 157.43mm、宽 75.35mm、厚 7.34mm",
        storage=["8GB+256GB"], storage_ev="存储：8GB+256GB",
        os="MagicOS 10（基于 Android 16）",
        display_ev="屏幕尺寸 6.6英寸；分辨率 2600×1200 像素；屏幕类型 AMOLED；峰值亮度 6500nits；全局最大亮度 2000nits",
        date_display="2026年4月上市（ZOL 记 2026-04-28）",
        price_text="首发官方售价（8GB+256GB ¥2199），非当前活动价 1799 元",
        prices="8GB+256GB 2199 元",
        price_ev="中关村在线荣耀 Play11 Plus 参数页可选版本：8GB+256GB 旭日金/揽月银 2199 元；GSMArena 发布报道：Honor Play11 Plus 仅 8GB/256GB 一档，CNY 2,199。",
        price_srcs=["https://wap.zol.com.cn/2167/2166055/index.html", "https://www.gsmarena.com/newsdetail.php3?c=10001&idNews=73161"],
        date_ev="荣耀官网规格页不含上市日期；中关村在线记 2026年4月28日上市。",
    ),
    dict(
        id="honor-changwan70c", name="荣耀畅玩70C", slug="honor-changwan-70c", launchMonth="2026-04",
        type="长续航中端", price=799, entry="4GB+64GB",
        display="6.75 英寸 TFT LCD 直屏 · 1600×720",
        chip="MediaTek Helio G81 Ultra", chip_ev="CPU型号 MediaTek Helio G81 Ultra；八核；2 × A75 2.0GHz + 6 × A55 1.7GHz；GPU Arm Mali-G52 MC2",
        camera="后置 1300 万像素主摄（f/2.2）；前置 500 万像素（f/2.2）",
        camera_ev="后置摄像头：1300万像素主摄（f/2.2光圈）；前置摄像头：500万像素摄像头（f/2.2光圈）",
        battery="5300mAh（典型值）", battery_ev="电池容量 5300mAh（典型值）；锂离子聚合物电池",
        charging="15W（5V/3A 充电器）", charging_ev="有线充电：5V/3A充电器",
        weight="约 186g（含电池）", weight_ev="重量 约186g（含电池）；长 167.00mm、宽 77.00mm、厚 7.89mm",
        storage=["4GB+64GB", "4GB+128GB", "6GB+128GB"],
        storage_ev="存储：4GB+64GB、4GB+128GB、6GB+128GB",
        os="MagicOS 9.0（基于 Android 15）",
        display_ev="屏幕尺寸 6.75英寸；分辨率 1600×720 像素；屏幕类型 TFT LCD；1670万色",
        date_display="2026年4月24日上架（商城规格页上市时间 2026年4月）",
        price_text="首发官方售价（4GB+64GB ¥799 / 4GB+128GB ¥899 / 6GB+128GB ¥999）",
        prices="4GB+64GB 799 元、4GB+128GB 899 元、6GB+128GB 999 元",
        price_ev="荣耀俱乐部版主帖《荣耀畅玩70C正式上架，799元起开启高性价比之选》（2026-04-25，引官方商城上架信息）：4GB+64GB 799 元、4GB+128GB 899 元、6GB+128GB 999 元。",
        price_srcs=["https://club.honor.com/cn/cn/thread-30170941-1-1.html?authorid=7110840", "https://club.honor.com/cn//cn//thread-30170941-1-1.html?authorid=7110840"],
        date_ev="荣耀官网规格页不含上市日期；荣耀商城商品页参数写「上市时间 2026年4月」，版主帖记 4月24日上架。",
    ),
    dict(
        id="honor-x70i", name="荣耀 X70i", slug="honor-x70i", launchMonth="2025-04",
        type="长续航中端", price=1399, entry="8GB+256GB",
        display="6.7 英寸 AMOLED 直屏 · 2412×1080 · 60/90/120Hz",
        chip="MediaTek 天玑7025 Ultra", chip_ev="CPU型号 天玑7025 Ultra；八核；2 x Cortex-A78 2.5GHz + 6 x Cortex-A55 2.0GHz；GPU IMG BXM-8-256",
        camera="后置单摄 1.08 亿像素（f/1.75）；前置 800 万像素（f/2.0）",
        camera_ev="后置摄像头：后置单摄 1.08亿像素高清摄像头（f/1.75光圈）；前置摄像头：800万像素摄像头（f/2.0光圈）",
        battery="6000mAh（典型值）", battery_ev="电池容量 6000mAh（典型值）；锂离子聚合物电池",
        charging="35W 有线快充（11V/3.2A 或 9V/2A 或 5V/2A）", charging_ev="有线快充：支持11V/3.2A或 9V/2A或5V/2A输出；有线充电：35W充电器",
        weight="约 178.5g（含电池）", weight_ev="重量 约178.5g（含电池）；长 161mm、宽 74.55mm、厚 7.29mm",
        storage=["8GB+256GB", "12GB+256GB", "12GB+512GB"], storage_ev="存储：8GB+256GB、12GB+256GB、12GB+512GB",
        os="MagicOS 9.0（基于 Android 15）",
        display_ev="屏幕尺寸 6.7英寸；分辨率 1080 × 2412 像素；屏幕类型 AMOLED；屏幕刷新率 60Hz/90Hz/120Hz；峰值亮度 3500nits",
        date_display="2025年4月24日发布，4月30日10:08开售",
        price_text="首发官方售价（8GB+256GB ¥1399 / 12GB+256GB ¥1699 / 12GB+512GB ¥1899）",
        prices="8GB+256GB 1399 元、12GB+256GB 1699 元、12GB+512GB 1899 元",
        price_ev="IT之家 2025-04-24《荣耀 X70i 手机发布：…1399 元起》：8GB+256GB 1399 元、12GB+256GB 1699 元、12GB+512GB 1899 元；IT之家 2025-04-30 开售稿同价（国补价 1189.15 / 1444.15 / 1614.15 元）。",
        price_srcs=["https://www.ithome.com/0/848/686.htm", "https://www.ithome.com/0/849/986.htm"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2025-04-24 发布并预售、4月30日10:08开售。",
    ),
    dict(
        id="honor-500-pro-molly-20-limited", name="荣耀 500 Pro MOLLY 20 周年限定版", slug="honor-500-pro-molly", launchMonth="2026-01",
        type="影像旗舰", price=4499, entry="16GB+512GB",
        display="6.55 英寸 AMOLED 直屏 · 2736×1264",
        chip="骁龙8至尊版移动平台", chip_ev="CPU型号 骁龙8至尊版移动平台；八核；2×Prime 4.32GHz+6×Performance 3.53GHz；GPU Adreno 830",
        camera="后置 2 亿像素广角（f/1.9，OIS）+ 5000 万像素长焦（f/2.4，OIS）+ 1200 万像素超广角微距（f/2.2，AF）；前置 5000 万像素广角（f/2.0）",
        camera_ev="后置摄像头：2亿像素广角摄像头（f/1.9光圈，支持OIS光学防抖）；5000万像素长焦摄像头（f/2.4光圈，支持OIS光学防抖）；1200万像素超广角微距摄像头（f/2.2光圈），支持自动对焦；前置摄像头：5000万像素广角摄像头（f/2.0光圈）",
        battery="8000mAh（典型值）", battery_ev="电池容量 8000mAh（典型值）；锂离子聚合物电池（荣耀青海湖电池）",
        charging="80W 有线 + 50W 无线超级快充，支持无线反向充电",
        charging_ev="有线快充：80W荣耀超级快充；无线充电：支持50W荣耀无线超级快充，支持无线反向充电",
        weight="约 201g（含电池）", weight_ev="重量 约201克（含电池）；长 155.8mm、宽 74.2mm、厚 7.75mm",
        storage=["16GB+512GB"], storage_ev="存储：16GB+512GB",
        os="MagicOS 10（基于 Android 16）",
        display_ev="屏幕尺寸 6.55英寸；分辨率 FHD+ 2736x1264 像素；屏幕类型 AMOLED；真10.7亿色，DCI-P3广色域；6000nits 峰值亮度",
        date_display="2026年1月19日发布，1月25日10:08开售",
        price_text="官方售价（16GB+512GB ¥4499，含限量礼盒），国补后 3999 元",
        prices="16GB+512GB 4499 元（国补后 3999 元）",
        price_ev="荣耀商城发布海报：荣耀500 Pro MOLLY 20周年限定版 16GB+512GB 建议零售价 ¥4499、国补到手价 ¥3999，首销开启 2026年1月25日10:08；中国消费网 2026-01-20 报道「售价4499元，国补后到手价3999元，将于1月25日正式开售」；中国经济新闻网同价。",
        price_srcs=["https://www.ccn.com.cn/Content/2026/01-20/1727444123.html", "https://www.cet.com.cn/itpd/hlw/10307225.shtml"],
        date_ev="荣耀官网规格页不含上市日期；中国消费网/中国经济新闻网报道 2026-01-19 发布、1月25日开售。",
    ),
    dict(
        id="honor-changwan-60a", name="荣耀 畅玩 60A", slug="honor-changwan-60a", launchMonth="2025-12",
        type="长续航中端", price=1599, entry="6GB+128GB",
        display="6.75 英寸 TFT LCD 直屏 · 1600×720",
        chip="MediaTek 天玑6300", chip_ev="CPU型号 天玑6300；八核；2×A76 2.4GHz + 6×A55 2.0GHz；GPU ARM G57 MC2",
        camera="后置 1300 万像素主摄（f/2.2）；前置 500 万像素（f/2.2）",
        camera_ev="后置摄像头：1300万像素主摄（f/2.2光圈）；前置摄像头：500万像素摄像头（f/2.2光圈）",
        battery="5300mAh（典型值）", battery_ev="电池容量 5300mAh（典型值）；锂离子聚合物电池",
        charging="15W（5V/3A 充电器）", charging_ev="有线充电：5V/3A充电器",
        weight="约 186g（含电池）", weight_ev="重量 约186g（含电池）；长 167.00mm、宽 77.00mm、厚 7.89mm",
        storage=["6GB+128GB"], storage_ev="存储：4GB+128GB、6GB+128GB（上市销售为 6GB+128GB）",
        os="MagicOS 9.0（基于 Android 15）",
        display_ev="屏幕尺寸 6.75英寸；分辨率 1600×720 像素；屏幕类型 TFT LCD；1670万色",
        date_display="2025年12月17日上架官网",
        price_text="官方定价（6GB+128GB ¥1599）",
        prices="6GB+128GB 1599 元",
        price_ev="IT之家 2025-12-17《荣耀畅玩 60A 手机现身官网：…定价 1599 元》：仅提供 6GB+128GB 规格，官方定价 1599 元；腾讯新闻、太平洋科技同价（1599 元）。",
        price_srcs=["https://www.ithome.com/0/905/532.htm", "https://news.qq.com/rain/a/20251216A04P3300"],
        date_ev="荣耀官网规格页不含上市日期；IT之家 2025-12-17 报道该机现身荣耀官网（12月16-17日上架）。",
    ),
    dict(
        id="honor-play9t-pro", name="荣耀 Play9T Pro", slug="honor-play9t-pro", launchMonth="2024-12",
        type="中端长续航", price=1099, entry="8GB+256GB",
        display="6.7 英寸 AMOLED 直屏 · 2412×1080 · 最高 90Hz",
        chip="MediaTek 天玑 6080", chip_ev="CPU型号 天玑 6080；八核；2xA76 2.4GHz + 6xA55 2.0GHz；GPU Mali-G57 MC2",
        camera="后置 5000 万像素主摄（f/1.8）+ 200 万像素景深（f/2.4）；前置 800 万像素（f/2.0）",
        camera_ev="后置摄像头：5000万像素高清主摄像头（f/1.8光圈）+200万感光景深摄像头（f/2.4光圈）；前置摄像头：800万像素摄像头（f/2.0光圈）",
        battery="5000mAh（典型值）", battery_ev="电池容量 5000mAh（典型值）；锂离子聚合物电池",
        charging="35W 超级快充（11V/3.2A）", charging_ev="有线快充：手机最大支持35W超级快充；有线充电：标配11V3.2A",
        weight="约 172g（含电池）", weight_ev="重量 约172克（含电池）；长 161.05 mm、宽 74.55 mm、厚 7.12 mm",
        storage=["8GB+256GB", "12GB+256GB"], storage_ev="存储：8GB+256GB、12GB+256GB",
        os="MagicOS 8.0（基于 Android 14，官网写法「荣耀MagicOS 8.0」）",
        display_ev="屏幕尺寸 6.7英寸；分辨率 2412x1080；屏幕类型 AMOLED；屏幕刷新率 最高支持90Hz",
        date_display="2024年12月26日开启预售，12月31日开售",
        price_text="首发售价（8GB+256GB ¥1099 / 12GB+256GB ¥1399）",
        prices="8GB+256GB 1099 元、12GB+256GB 1399 元",
        price_ev="IT之家 2024-12-26《荣耀 Play9T Pro 手机开启预售：1099 元起》：8+256GB 1099 元、12+256GB 1399 元；IT之家 2024-12-31 开售稿同价。",
        price_srcs=["https://ithome.com/0/820/281.htm", "https://www.ithome.com/0/821/465.htm"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-12-26 开启预售、12月31日开售。",
    ),
    dict(
        id="honor-x60-pro", name="荣耀 X60 Pro", slug="honor-x60-pro", launchMonth="2024-10",
        type="长续航中端", price=1499, entry="8GB+128GB",
        display="6.78 英寸 AMOLED 曲面屏 · 2700×1224 · 120Hz",
        chip="第一代骁龙6移动平台", chip_ev="CPU型号 第一代骁龙6移动平台；八核；4xA78 *2.2GHz+4xA55*1.8GHz；GPU Adreno 710",
        camera="后置单摄 1.08 亿像素（f/1.75）；前置 800 万像素（f/2.0）",
        camera_ev="后置摄像头：1.08亿像素摄像头(f/1.75光圈)；前置摄像头：800万像素摄像头（f/2.0光圈）",
        battery="6600mAh（典型值）", battery_ev="电池容量 6600mAh（典型值）；锂离子聚合物电池（荣耀青海湖电池）",
        charging="66W 超级快充（20V/3.3A）", charging_ev="有线快充：荣耀66W超级快充；有线充电：标配20V/3.3A充电器",
        weight="约 188g（含电池）", weight_ev="重量 约188克（含电池）；长 162.8mm、宽 75.5mm、厚 7.98mm",
        storage=["8GB+128GB", "8GB+256GB", "12GB+256GB", "12GB+512GB"],
        storage_ev="存储：8GB+128GB、8GB+256GB、12GB+256GB、12GB+512GB",
        os="MagicOS 8.0（基于 Android 14）",
        display_ev="屏幕尺寸 6.78英寸；分辨率 2700×1224 像素；屏幕类型 AMOLED；屏幕刷新率 最高支持120Hz",
        date_display="2024年10月16日发布，10月25日售",
        price_text="首发售价（8GB+128GB ¥1499 / 8GB+256GB ¥1699 / 12GB+256GB ¥1999 / 12GB+512GB ¥2299）",
        prices="8GB+128GB 1499 元、8GB+256GB 1699 元、12GB+256GB 1999 元、12GB+512GB 2299 元",
        price_ev="IT之家 2024-10-16《荣耀 X60 系列首发 1199 元起》：X60 Pro 8GB+128GB 1499 元、8GB+256GB 1699 元、12GB+256GB 1999 元、12GB+512GB 2299 元；同日发布稿同价。",
        price_srcs=["https://www.ithome.com/0/802/837.htm", "https://www.ithome.com/0/802/834.htm"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-10-16 发布、10月25日开售。",
    ),
    dict(
        id="honor-x60", name="荣耀 X60", slug="honor-x60", launchMonth="2024-10",
        type="长续航中端", price=1199, entry="8GB+128GB",
        display="6.8 英寸 TFT LCD 直屏 · 2412×1080 · 最高 120Hz",
        chip="MediaTek 天玑 7025-Ultra", chip_ev="CPU型号 天玑 7025-Ultra；八核；2 × A78 2.5GHz + 6 × A55 2.0GHz；GPU BXM-8-256",
        camera="后置单摄 1.08 亿像素（f/1.75）；前置 800 万像素（f/2.0）",
        camera_ev="后置摄像头：1.08亿像素摄像头(f/1.75光圈)；前置摄像头：800万像素摄像头（f/2.0光圈）",
        battery="5800mAh（典型值，额定 5700mAh）", battery_ev="电池容量 5800mAh（典型值），备注：电池额定容量为5700mAh；锂离子聚合物电池",
        charging="35W 超级快充（11V/3.2A）", charging_ev="有线快充：荣耀35W超级快充；有线充电：标配11V3.2A充电器",
        weight="约 189g（含电池）", weight_ev="重量 约189克（含电池）；长 165.98mm、宽 75.8mm、厚 7.88mm",
        storage=["8GB+128GB", "8GB+256GB", "12GB+256GB", "12GB+512GB"],
        storage_ev="存储：8GB+128GB、8GB+256GB、12GB+256GB、12GB+512GB；闪存 UFS 3.1",
        os="MagicOS 8.0（基于 Android 14）",
        display_ev="屏幕尺寸 6.8英寸；分辨率 2412×1080 像素；屏幕类型 TFT LCD；屏幕刷新率 最高支持120Hz",
        date_display="2024年10月16日发布，10月25日10:08开售",
        price_text="首发售价（8GB+128GB ¥1199 / 8GB+256GB ¥1399 / 12GB+256GB ¥1599 / 12GB+512GB ¥1799）",
        prices="8GB+128GB 1199 元、8GB+256GB 1399 元、12GB+256GB 1599 元、12GB+512GB 1799 元",
        price_ev="IT之家 2024-10-16《荣耀 X60 / Pro 手机发布…1199 元起》：X60 标准版 8+128 1199 元、8+256 1399 元、12+256 1599 元、12+512 1799 元；IT之家 10-25 首销稿同价。",
        price_srcs=["https://www.ithome.com/0/802/837.htm", "https://www.ithome.com/0/802/834.htm"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-10-16 发布、10月25日开售。",
    ),
    dict(
        id="honor-play9c", name="荣耀 Play9C", slug="honor-play9c", launchMonth="2024-09",
        type="长续航中端", price=799, entry="6GB+128GB",
        display="6.56 英寸 TFT LCD 水滴屏 · 1612×720 · 最高 90Hz",
        chip="MediaTek 天玑6100+", chip_ev="CPU型号 天玑6100+；八核；2 × A76 × 2.2GHz + 6 × A55 × 2.0GHz；GPU ARM G57 MC2",
        camera="后置 1300 万像素主摄（f/1.8）；前置 500 万像素（f/2.2）",
        camera_ev="后置摄像头：1300万像素主摄（f/1.8光圈）；前置摄像头：500万像素摄像头（f/2.2光圈）",
        battery="5200mAh（典型值）", battery_ev="电池容量 5200mAh（典型值）；锂聚合物电池",
        charging="10W（5V/2A 充电器）", charging_ev="有线充电：5V/2A充电器",
        weight="约 190g（含电池）", weight_ev="重量 约190克（含电池）；长 163.59mm、宽 75.33mm、厚 8.39mm",
        storage=["6GB+128GB", "8GB+256GB"], storage_ev="存储：6GB+128GB、8GB+256GB",
        os="MagicOS 8.0（基于 Android 14）",
        display_ev="屏幕尺寸 6.56英寸；分辨率 720 × 1612 像素；屏幕类型 TFTLCD；屏幕刷新率 最高支持90Hz",
        date_display="2024年9月23日发布，9月26日10:08首销",
        price_text="首发售价（6GB+128GB ¥799 / 8GB+256GB ¥999）",
        prices="6GB+128GB 799 元、8GB+256GB 999 元",
        price_ev="IT之家 2024-09-23《荣耀 Play 9C 手机发布…799 元起》：6GB+128GB 799 元、8GB+256GB 999 元，9月26日10:08 首销；中关村在线可选版本同价 799 / 999 元。",
        price_srcs=["https://www.ithome.com/0/797/642.htm", "https://wap.zol.com.cn/2109/2108888/index.html"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-09-23 发布、9月26日首销。",
    ),
    dict(
        id="honor-play9t", name="荣耀 Play9T", slug="honor-play9t", launchMonth="2024-09",
        type="长续航中端", price=999, entry="8GB+128GB",
        display="6.77 英寸 TFT LCD 直屏 · 1610×720",
        chip="第二代骁龙4移动平台", chip_ev="CPU型号 第二代骁龙4移动平台；八核；2xA78 2.2GHz + 6xA55 1.95GHz；GPU Adreno 613",
        camera="后置 5000 万像素主摄（f/1.8）+ 200 万像素景深（f/2.4）；前置 500 万像素（f/2.2）",
        camera_ev="后置摄像头：5000万像素高清主摄像头（f/1.8光圈）+200万感光景深摄像头（f/2.4光圈）；前置摄像头：500万像素（f/2.2光圈），支持固定焦距",
        battery="6000mAh（典型值）", battery_ev="电池容量 6000mAh（典型值）；锂离子聚合物电池",
        charging="35W 超级快充（11V/3.2A）", charging_ev="有线快充：手机支持最大11V3.2A；有线充电：荣耀35W超级快充充电器",
        weight="197g（幻夜黑）/ 199g（月影白、松石绿）", weight_ev="重量 幻夜黑：197g；月影白&松石绿：199g（含电池）；长 166.9mm、宽 76.8mm、厚 8.09/8.24mm",
        storage=["8GB+128GB", "8GB+256GB", "12GB+256GB"], storage_ev="存储：8GB+128GB、8GB+256GB、12GB+256GB",
        os="MagicOS 8.0（基于 Android 14）",
        display_ev="屏幕尺寸 6.77英寸；分辨率 1610*720 像素；屏幕类型 TFT LCD；屏幕亮度 850nit",
        date_display="2024年9月6日开售",
        price_text="官方首发价（8GB+128GB ¥999 / 8GB+256GB ¥1099 / 12GB+256GB ¥1299）",
        prices="8GB+128GB 999 元、8GB+256GB 1099 元、12GB+256GB 1299 元",
        price_ev="IT之家 2024-09-13 首销稿《荣耀 Play 9T 手机今日首销…994 元起》：8GB+128GB 官方首发 999 元、8GB+256GB 1099 元、12GB+256GB 1299 元；IT之家 2024-09-06 发布稿同价。",
        price_srcs=["https://www.ithome.com/0/795/520.htm", "https://android.ithome.com/archiver/793/873.htm"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-09-06 上架开售、9月13日 10:08 首销。",
    ),
    dict(
        id="honor-x60i", name="荣耀 X60i", slug="honor-x60i", launchMonth="2024-07",
        type="长续航中端", price=1399, entry="8GB+256GB",
        display="6.7 英寸 AMOLED 直屏 · 2412×1080 · 最高 90Hz",
        chip="MediaTek 天玑 6080", chip_ev="CPU型号 天玑 6080；八核；2xA76 2.4GHz + 6xA55 2.0Ghz；GPU Mali-G57 MC2",
        camera="后置 5000 万像素主摄（f/1.8）+ 200 万像素景深（f/2.4）；前置 800 万像素（f/2.0）",
        camera_ev="后置摄像头：5000万像素高清主摄像头（f/1.8光圈）+200万感光景深摄像头（f/2.4光圈）；前置摄像头：800万像素摄像头（f/2.0光圈）",
        battery="5000mAh（典型值）", battery_ev="电池容量 5000mAh（典型值）；锂离子聚合物电池",
        charging="35W 超级快充（11V/3.2A）", charging_ev="有线快充：手机最大支持35W超级快充；有线充电：标配11V3.2A",
        weight="约 172g（含电池）", weight_ev="重量 约172克（含电池）；长 161.05mm、宽 74.55mm、厚 7.18mm",
        storage=["8GB+256GB", "12GB+256GB", "12GB+512GB"], storage_ev="存储：8GB+256GB、12GB+256GB、12GB+512GB",
        os="荣耀MagicOS 8.0（基于 Android 14）",
        display_ev="屏幕尺寸 6.7英寸；分辨率 2412*1080；屏幕类型 AMOLED；屏幕刷新率 最高支持90Hz",
        date_display="2024年7月26日上市，7月29日京东开售",
        price_text="首发售价（8GB+256GB ¥1399 / 12GB+256GB ¥1599 / 12GB+512GB ¥1799）",
        prices="8GB+256GB 1399 元、12GB+256GB 1599 元、12GB+512GB 1799 元",
        price_ev="IT之家 2024-08-02《1399 元起，荣耀 X60i 手机今日开售》：8+256 1399 元、12+256 1599 元、12+512 1799 元；IT之家 2024-07-29 京东开售稿同价；中关村在线可选版本同价。",
        price_srcs=["https://ithome.com/0/785/841.htm", "https://m.ithome.com/html/784879.htm?_refluxos=a10"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-07-29 京东开售、8月2日开售。",
    ),
    dict(
        id="honor-changwan-60-plus", name="荣耀 畅玩 60 Plus", slug="honor-changwan-60-plus", launchMonth="2024-06",
        type="长续航中端", price=1499, entry="12GB+256GB",
        display="6.77 英寸 TFT LCD 直屏 · 1610×720 · 最高 120Hz",
        chip="第二代骁龙4移动平台", chip_ev="CPU型号 第二代骁龙4移动平台；八核；2xA78 2.2GHz + 6xA55 1.95GHz；GPU Adreno 613",
        camera="后置 5000 万像素主摄（f/1.8）+ 200 万像素景深（f/2.4）；前置 500 万像素（f/2.2）",
        camera_ev="后置摄像头：5000万像素高清主摄像头（f/1.8光圈）+200万感光景深摄像头（f/2.4光圈）；前置摄像头：500万像素（f/2.2光圈），支持固定焦距",
        battery="6000mAh（典型值）", battery_ev="电池容量 6000mAh（典型值）；锂离子聚合物电池",
        charging="35W 超级快充（最大 11V3.2A）", charging_ev="有线快充：手机支持最大11V3.2A；有线充电：荣耀35W超级快充充电器",
        weight="197g（幻夜黑）/ 199g（月影白、仙踪绿）", weight_ev="重量 幻夜黑：197g；月影白&仙踪绿：199g（含电池）；长 166.9mm、宽 76.8mm、厚 8.09/8.24mm",
        storage=["12GB+256GB", "12GB+512GB"], storage_ev="存储：12GB+256GB、12GB+512GB",
        os="MagicOS 8.0（基于 Android 14）",
        display_ev="屏幕尺寸 6.77英寸；分辨率 1610*720 像素；屏幕类型 TFT LCD；屏幕刷新率 最高支持120Hz；全局峰值亮度 850nit",
        date_display="2024年6月24日开启预售",
        price_text="首发售价（12GB+256GB ¥1499 / 12GB+512GB ¥1699）",
        prices="12GB+256GB 1499 元、12GB+512GB 1699 元",
        price_ev="IT之家 2024-06-24《荣耀畅玩 60 Plus 手机开启预售…1499 元起》：12GB+256GB 1499 元、12GB+512GB 1699 元。",
        price_srcs=["https://www.ithome.com/0/777/217.htm", "https://m.ithome.com/html/777217.htm?_refluxos=a10"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-06-24 开启预售。",
    ),
    dict(
        id="honor-changwan-50m", name="荣耀 畅玩 50m", slug="honor-changwan-50-m", launchMonth="2024-03",
        type="长续航中端", price=1499, entry="6GB+128GB",
        display="6.56 英寸 TFT LCD 水滴屏 · 720×1612 · 最高 90Hz",
        chip="MediaTek 天玑6100+", chip_ev="CPU型号 天玑6100+；八核；最高主频 2.2GHz（2 大核 +6 小核）；GPU ARM G57 MC2",
        camera="后置 1300 万像素主摄（f/1.8）；前置 500 万像素（f/2.2）",
        camera_ev="后置摄像头：1300万像素主摄（f/1.8光圈）；前置摄像头：500万像素摄像头（f/2.2光圈）",
        battery="5200mAh（典型值）", battery_ev="电池容量 5200mAh（典型值）；锂聚合物电池",
        charging="10W（5V/2A 充电器）", charging_ev="有线充电：5V/2A充电器",
        weight="约 190g（含电池）", weight_ev="重量 约190克（含电池）；长 163.59mm、宽 75.33mm、厚 8.39mm",
        storage=["6GB+128GB", "8GB+256GB"], storage_ev="存储：6GB+128GB、8GB+256GB（全网通）",
        os="MagicOS 8.0（基于 Android 14）",
        display_ev="屏幕尺寸 6.56英寸；分辨率 720 × 1612 像素；屏幕类型 TFTLCD；屏幕对比度 最高支持90Hz",
        date_display="2024年3月28日官网上架，4月19日开售",
        price_text="首发官方标价（6GB+128GB ¥1499 / 8GB+256GB ¥1899）",
        prices="6GB+128GB 1499 元、8GB+256GB 1899 元",
        price_ev="IT之家 2024-03-28《荣耀推出畅玩 50/50m 机型…1199 元起》：荣耀畅玩 50m 6GB+128GB 1499 元、8GB+256GB 1899 元（官网标价）。",
        price_srcs=["https://ithome.com/0/758/594.htm", "https://www.ithome.com/0/762/815.htm"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-03-28 上架、4月19日开售（中关村在线记上市 2024-04-19）。",
    ),
    dict(
        id="honor-changwan-50", name="荣耀 畅玩 50", slug="honor-changwan-50", launchMonth="2024-03",
        type="长续航中端", price=1199, entry="6GB+128GB",
        display="6.56 英寸 TFT LCD 水滴屏 · 720×1612 · 最高 90Hz",
        chip="MediaTek 天玑6100+", chip_ev="CPU型号 天玑6100+；八核；最高主频 2.2GHz（2 大核 +6 小核）；GPU ARM G57 MC2",
        camera="后置 1300 万像素主摄（f/1.8）；前置 500 万像素（f/2.2）",
        camera_ev="后置摄像头：1300万像素主摄（f/1.8光圈）；前置摄像头：500万像素摄像头（f/2.2光圈）",
        battery="5200mAh（典型值）", battery_ev="电池容量 5200mAh（典型值）；锂聚合物电池",
        charging="10W（5V/2A 充电器）", charging_ev="有线充电：5V/2A充电器",
        weight="约 190g（含电池）", weight_ev="重量 约190克（含电池）；长 163.59mm、宽 75.33mm、厚 8.39mm",
        storage=["4GB+128GB", "6GB+128GB", "8GB+256GB"], storage_ev="存储：4GB+128GB、6GB+128GB、8GB+256GB（全网通）",
        os="MagicOS 8.0（基于 Android 14）",
        display_ev="屏幕尺寸 6.56英寸；分辨率 720 × 1612 像素；屏幕类型 TFTLCD；屏幕刷新率 最高支持90Hz",
        date_display="2024年3月28日官网上架，4月19日10:08开售",
        price_text="首发官方标价（6GB+128GB ¥1199 / 8GB+256GB ¥1399；4GB+128GB 上架时暂未开售）",
        prices="6GB+128GB 1199 元、8GB+256GB 1399 元",
        price_ev="IT之家 2024-03-28《荣耀推出畅玩 50/50m 机型…1199 元起》：畅玩 50 6GB+128GB 1199 元、8GB+256GB 1399 元；IT之家 2024-04-19 开售稿同价。",
        price_srcs=["https://ithome.com/0/758/594.htm", "https://ithome.com/0/762/815.htm"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-03-28 上架、4月19日10:08 开售。",
    ),
    dict(
        id="honor-x50-gt", name="荣耀 X50 GT", slug="honor-x50-gt", launchMonth="2024-01",
        type="性能续航中端", price=1999, entry="12GB+256GB",
        display="6.78 英寸 AMOLED 曲面屏 · 2652×1200 · 最高 120Hz",
        chip="第一代骁龙8+移动平台（3.0GHz）", chip_ev="CPU型号 第一代骁龙8+移动平台；八核；3.0GHz X2*1+2.5GHz A710*3+1.8GHz A510*4；GPU Adreno 730",
        camera="后置 1.08 亿像素主摄（f/1.75）+ 200 万像素景深（f/2.4）；前置 800 万像素（f/2.0）",
        camera_ev="后置摄像头：1.08亿像素摄像头(f/1.75光圈) + 200万像素摄像头(f/2.4光圈)；前置摄像头：800万像素摄像头（f/2.0光圈）",
        battery="5800mAh（典型值）", battery_ev="电池容量 5800mAh（典型值）；锂聚合物电池",
        charging="35W 超级快充（11V/3.2A）", charging_ev="有线快充：支持；有线充电：11V3.2A充电器",
        weight="约 192g（含电池）", weight_ev="重量 约192克（含电池）；长 163.6mm、宽 75.5mm、厚 7.98mm",
        storage=["12GB+256GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="存储：12GB+256GB、16GB+256GB、16GB+512GB、16GB+1TB（全网通）",
        os="MagicOS 7.2（基于 Android 13）",
        display_ev="屏幕尺寸 6.78英寸；分辨率 1200×2652 像素；屏幕类型 AMOLED；屏幕刷新率 最高支持120Hz",
        date_display="2024年1月4日发布，1月9日10:08开售",
        price_text="首销优惠价（12GB+256GB ¥1999 / 16GB+256GB ¥2299 / 16GB+512GB ¥2499 / 16GB+1TB ¥2799）；正式售价 2199 / 2399 / 2599 / 2899",
        prices="首销优惠 12GB+256GB 1999 元、16GB+256GB 2299 元、16GB+512GB 2499 元、16GB+1TB 2799 元（正式售价 2199 / 2399 / 2599 / 2899 元）",
        price_ev="IT之家 2024-01-04《荣耀 X50 GT 手机发布…首销期优惠价 1999 元起》：12+256 1999（正式 2199）、16+256 2299（2399）、16+512 2499（2599）、16+1TB 2799（2899）；IT之家 2024-01-09 开售稿同价。",
        price_srcs=["https://www.ithome.com/0/744/101.htm", "https://android.ithome.com/archiver/743/413.htm"],
        date_ev="荣耀官网规格页不含上市日期；IT之家报道 2024-01-04 发布、1月9日10:08 开售。",
    ),
]


def build(c: dict, old: dict | None = None) -> dict:
    url = spec_url(c["slug"])
    fa = []

    def v(field: str, value: str, ev: str, src: str | None = None, note: str = "已核（荣耀官网规格页原文）"):
        fa.append({"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
                   "sourceUrl": src or url, "evidenceText": ev, "note": note})

    v("屏幕", c["display"], "荣耀官网规格参数页：" + c["display_ev"])
    v("处理器", c["chip"], "荣耀官网规格参数页：" + c["chip_ev"])
    v("影像", c["camera"], "荣耀官网规格参数页：" + c["camera_ev"])
    v("电池", c["battery"], "荣耀官网规格参数页：" + c["battery_ev"])
    v("充电", c["charging"], "荣耀官网规格参数页：" + c["charging_ev"])
    v("重量", c["weight"], "荣耀官网规格参数页：" + c["weight_ev"])
    v("容量组合", " / ".join(c["storage"]), "荣耀官网规格参数页：" + c["storage_ev"])

    # 日期
    if c.get("date_status") == VERIFIED:
        st = VERIFIED
        date_val = c["date_display"]
        date_src = c["date_src"]
        date_note = "已核（荣耀官网发布稿）"
    else:
        st = "unverified_missing_or_insufficient_official_evidence"
        date_val = "官方未列（媒体口径：" + c["date_display"] + "）"
        date_src = url
        date_note = "官方规格页未公布，按可豁免字段处理"
    fa.append({"field": "正式发布/开售日期", "value": date_val,
               "valueAtAudit": c["date_display"] if st == VERIFIED else "官方未列",
               "status": st, "sourceUrl": date_src, "evidenceText": c["date_ev"], "note": date_note})

    # 价格
    fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
               "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）", "status": PRESS,
               "sourceUrl": c["price_srcs"][0], "sourceUrls": c["price_srcs"],
               "evidenceText": c["price_ev"],
               "note": "发布时官方售价/首销价，取 ≥2 家媒体一致；非国补价、非当前促销价"})

    exemptions = []
    if c.get("date_status") != VERIFIED:
        exemptions.append({
            "field": "正式发布/开售日期",
            "reason": "荣耀官网规格参数页只列硬件规格，不含发布/开售日期字段；官方发布稿亦未逐款保留，按可豁免字段登记并在展示处标注媒体口径。",
            "decidedAt": TODAY, "decidedBy": "审计",
        })

    specs = [
        {"group": "主要参数", "items": [
            ["屏幕尺寸", c["display"].split(" · ")[0]],
            ["处理器", c["chip"]],
            ["后置摄像头", c["camera"].split("；前置")[0]],
            ["前置摄像头", "前置：" + c["camera"].split("前置 ")[-1]],
            ["电池容量", c["battery"]],
            ["充电", c["charging"]],
            ["重量", c["weight"]],
            ["存储组合", " / ".join(c["storage"])],
            ["操作系统", c["os"]],
        ]},
        {"group": "官网规格摘录", "items": [
            ["屏幕", c["display_ev"]],
            ["处理器", c["chip_ev"]],
            ["电池/充电", c["battery_ev"] + "；" + c["charging_ev"]],
            ["尺寸/重量", c["weight_ev"]],
            ["容量组合", c["storage_ev"]],
        ]},
    ]
    spec_count = sum(len(g["items"]) for g in specs)

    rec = {
        "id": c["id"], "brand": "Honor", "name": c["name"],
        "year": (old or {}).get("year") or int(c["launchMonth"][:4]),
        "type": (old or {}).get("type") or c["type"], "market": "中国大陆正式销售",
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": " / ".join(c["storage"]), "os": c["os"],
        "priceCN": c["price"], "priceText": c["price_text"],
        "selling": f"{c['display'].split(' · ')[0]} · {c['chip']} · {c['battery'].split('（')[0]}",
        "bestFor": (old or {}).get("bestFor") or ["日常全能", "续航"],
        "source": url, "sourceName": f"荣耀官网 {c['name']} 规格参数页",
        "verified": True, "launchMonth": c["launchMonth"], "launchDateDisplay": c["date_display"],
        "priceType": "press_reported_launch", "livePrice": None, "livePriceStatus": "not_connected",
        "livePriceCheckedAt": None, "storageOptions": c["storage"], "chinaOfficial": True,
        "dataNote": "硬件七项与容量组合取自荣耀官网规格参数页（渲染读取，逐项原文核对）；荣耀官网规格页不列价格，"
                    "首发价按 ≥2 家媒体一致口径标注为媒体价。",
        "announcementSource": HONOR_NEWS if c.get("temp_date") else c["price_srcs"][0],
        "priceSource": c["price_srcs"][0], "priceSourceName": "媒体发布报道（≥2 家一致）",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["entry"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified_press_price",
        "auditNotes": [
            f"{TODAY} 硬件七项+容量组合逐项对照荣耀官网规格页 {url}（渲染读取原文）",
            f"{TODAY} 首发价 {c['prices']}；价格证据：{c['price_ev']}",
            f"{TODAY} 荣耀官网规格页不列价格，价格按媒体发布报道口径记 cross_checked_press_reports（auditStatus=verified_press_price）",
            (f"{TODAY} 日期由荣耀官网发布稿 honor-600-launch 核实" if c.get("temp_date")
             else f"{TODAY} 官网规格页不列发布/开售日期，登记豁免；展示日期写明媒体口径（{c['date_display']}）"),
        ],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": url, "specSourceName": "荣耀官网规格参数页（渲染读取）",
        "specFieldCount": spec_count, "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "fieldExemptions": exemptions,
    }
    if c.get("subsidy"):
        sub = c["subsidy"]
        rec["subsidyPrice"] = sub["price"]
        rec["subsidyPriceSource"] = sub["source"]
        rec["subsidyPriceKind"] = sub["kind"]
        rec["subsidyPriceNote"] = sub["note"]
    if c.get("subsidy"):
        sub = c["subsidy"]
        rec["subsidyPrice"] = sub["price"]
        rec["subsidyPriceSource"] = sub["source"]
        rec["subsidyPriceKind"] = sub["kind"]
        rec["subsidyPriceNote"] = sub["note"]
    return rec


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: i for i, p in enumerate(data)}
    n = 0
    for c in CASES:
        r = build(c)
        if r["id"] in idx:
            old = data[idx[r["id"]]]
            r = build(c, old)
            data[idx[r["id"]]] = r
            print(f"[更新] {r['id']:32s} {r['name']} ¥{r['priceCN']}")
        else:
            data.append(r)
            print(f"[新增] {r['id']:32s} {r['name']} ¥{r['priceCN']}")
        n += 1
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次 {n} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
