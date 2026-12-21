#!/usr/bin/env python3
"""小米 / REDMI 7 台：硬件改走小米官网参数页 + 首发价按媒体发布报道一致（2026-12-21）。

机型：小米 17 / 17 Pro / 17 Pro Max / 17 Ultra / 小米 15 / REDMI K90 / REDMI K90 Pro Max
官方来源：https://www.mi.com/prod/<slug>/specs （渲染后逐项原文，同小米 18 逻辑）
价格：小米官网参数页不列价，且商城当前价已偏离首发价（如 Xiaomi 15 现在 3599 vs 首发 4499；
      K90 现在 2399 vs 首发 2599），故首发价取发布会报道 ≥2 家一致，记 cross_checked_press_reports。
日期：小米官网参数页不列发布/开售日期 → 按可豁免字段登记（展示写媒体口径）。

价格修正：REDMI K90 12+256 首发价 2599 元（原库 2399 是当前渠道价）。

用法：python scripts/audit_xiaomi_spec_batch_20261221.py
幂等：同 id 存在则整条覆盖（保留旧 type/bestFor）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-21"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"


def su(slug: str) -> str:
    return f"https://www.mi.com/prod/{slug}/specs"


CASES = [
    dict(
        id="xia-17", name="小米 17", slug="xiaomi-17", launchMonth="2025-09", price=4499, entry="12GB+256GB",
        display="6.3 英寸 OLED 柔性直屏 · 2656×1220 · 最高 120Hz",
        display_ev="屏幕显示：6.3 英寸 1.5K 低功耗超级阳光屏；类型 OLED 柔性直屏；分辨率 2656 x 1220；显示帧率 最高 120Hz；触控采样率 最高 300Hz；多场景峰值亮度 3500nits",
        chip="第五代骁龙8至尊版移动平台（台积电第三代 3nm）",
        chip_ev="移动平台：第五代骁龙 8 至尊版移动平台；SoC 工艺 第三代 3nm；CPU 八核最高主频 4.6GHz；GPU Adreno",
        camera="徕卡 5000 万光影猎人 950 主摄（f/1.67，OIS）+ 5000 万徕卡浮动长焦（60mm，f/2.0，OIS）+ 5000 万徕卡超广角（102°，f/2.4）；前置 5000 万超感光（f/2.2，AF）",
        camera_ev="影像系统：5000万 光影猎人 950 高动态主摄（ƒ/1.67，OIS，QPD）；5000万 徕卡浮动长焦（ƒ/2.0，等效60mm，OIS）；5000万 徕卡超广角（ƒ/2.4，102°）；前置 5000万 超感光（ƒ/2.2，90°，AF）",
        battery="7000mAh（典型值） / 6860mAh（额定）", battery_ev="充电续航：7000mAh(typ) / 6860mAh(min)，单电芯高能量密度硅碳电池",
        charging="100W 有线 / 50W 无线，22.5W 有线/无线反充",
        charging_ev="有线充电：100W 小米澎湃有线秒充 / PPS 100W / 22.5W 有线反向快充；无线充电：50W 小米澎湃无线秒充 / 22.5W 无线反向快充",
        weight="191g", weight_ev="外观尺寸：长 151.1mm、宽 71.8mm、厚 8.06mm、重量 191g",
        storage=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：运行内存 12GB / 16GB LPDDR5X；机身存储 256GB / 512GB / 1TB UFS 4.1；16GB+1TB 最高可选",
        os="Xiaomi HyperOS 3", date_display="2025年9月25日发布，9月27日开售",
        prices="12GB+256GB 4499 元、12GB+512GB 4799 元、16GB+512GB 4999 元、16GB+1TB 5299 元",
        price_ev="IT之家 2025-09-25 发布报道：小米 17 12GB+256GB 首发价 4499 元、12GB+512GB 4799 元、16GB+512GB 4999 元；IT之家 2025-09-26 报道 16GB+1TB 版建议零售价 5299 元。",
        price_srcs=["https://www.ithome.com/0/885/831.htm", "https://www.ithome.com/0/886/91.htm"],
        specs=[["屏幕", "6.3 英寸 OLED 柔性直屏 · 2656×1220 · 最高 120Hz · 3500nits"],
               ["处理器", "第五代骁龙8至尊版移动平台（第三代 3nm，最高 4.6GHz）"],
               ["后置摄像头", "5000万 光影猎人 950 主摄（f/1.67，OIS）+ 5000万 浮动长焦（60mm）+ 5000万 超广角（102°）"],
               ["前置摄像头", "5000万 超感光（f/2.2，90°，AF）"],
               ["电池", "7000mAh(typ) / 6860mAh(min)"],
               ["充电", "100W 有线 / 50W 无线，22.5W 有线/无线反充"],
               ["重量", "191g"],
               ["存储组合", "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB（LPDDR5X + UFS 4.1）"],
               ["操作系统", "Xiaomi HyperOS 3"],
               ["其他", "3D 超声波指纹、IP68、USB 3.2 Gen1、Wi-Fi 7、蓝牙 5.4"]],
    ),
    dict(
        id="xia-17p", name="小米 17 Pro", slug="xiaomi-17-pro", launchMonth="2025-09", price=4999, entry="12GB+256GB",
        display="主屏 6.3 英寸 AMOLED 直屏（2656×1220）+ 背屏 2.7 英寸（904×572）· 最高 120Hz",
        display_ev="屏幕显示：正屏 6.3″ 1.5K 低功耗超级阳光屏 AMOLED 2656 x 1220，最高 120Hz；背屏 2.7″ AMOLED 904 x 572，最高 120Hz；多场景峰值亮度 3500nits",
        chip="第五代骁龙8至尊版移动平台（台积电第三代 3nm）",
        chip_ev="移动平台：第五代骁龙8至尊版移动平台；SoC 第三代 3nm；CPU 第三代高通 Oryon 最高主频 4.60GHz；GPU Adreno",
        camera="徕卡 5000 万超动态主摄（光影猎人 950L，1/1.28\"，f/1.67，OIS）+ 5000 万徕卡浮动潜望长焦（5 倍光学，f/3.0，OIS）+ 5000 万徕卡超广角（102°，f/2.4）；前置 5000 万",
        camera_ev="影像系统：徕卡超高动态主摄 50MP（光影猎人950L，1/1.28\"，ƒ/1.67，OIS）；徕卡浮动潜望长焦 50MP（ƒ/3.0，5 倍光学变焦，OIS）；徕卡超广角 50MP（ƒ/2.4，102°）；前置 5000 万（ƒ/2.2，AF）",
        battery="6300mAh（典型值） / 6150mAh（额定）", battery_ev="充电续航：6300mAh(typ) / 6150mAh(min)，内置高能量密度电池",
        charging="100W 有线 / 50W 无线，22.5W 有线/无线反充",
        charging_ev="充电续航：100W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充；22.5W 有线/无线反充",
        weight="192g", weight_ev="外观尺寸：长 151.1mm、宽 71.8mm、厚 8.0mm、重量 192g",
        storage=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：运行内存 12GB / 16GB LPDDR5X；机身存储 256GB / 512GB / 1TB UFS 4.1",
        os="Xiaomi HyperOS 3", date_display="2025年9月25日发布，9月27日 10:00 开售",
        prices="12GB+256GB 4999 元、12GB+512GB 5299 元、16GB+512GB 5599 元、16GB+1TB 5999 元",
        price_ev="IT之家 2025-09-25 报道：小米 17 Pro 发布，售价 4999 元起；中关村在线参数页可选版本逐档：12GB+256GB 4999 元、12GB+512GB 5299 元、16GB+512GB 5599 元、16GB+1TB 5999 元。",
        price_srcs=["https://www.ithome.com/0/885/833.htm", "https://wap.zol.com.cn/2143/2142374/index.html"],
        specs=[["屏幕", "主屏 6.3 英寸 AMOLED 2656×1220 / 背屏 2.7 英寸 904×572，均 120Hz"],
               ["处理器", "第五代骁龙8至尊版移动平台（第三代 3nm，最高 4.60GHz）"],
               ["后置摄像头", "5000万 光影猎人 950L 超动态主摄（OIS）+ 5000万 浮动潜望长焦（5x，OIS）+ 5000万 超广角（102°）"],
               ["前置摄像头", "5000万（f/2.2，AF）"],
               ["电池", "6300mAh(typ) / 6150mAh(min)"],
               ["充电", "100W 有线 / 50W 无线，22.5W 有线/无线反充"],
               ["重量", "192g"],
               ["存储组合", "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB"],
               ["操作系统", "Xiaomi HyperOS 3"],
               ["其他", "妙享背屏、UWB、3D 超声波指纹、IP68、USB 3.2 Gen1"]],
    ),
    dict(
        id="xia-17pm", name="小米 17 Pro Max", slug="xiaomi-17-pro-max", launchMonth="2025-09", price=5999, entry="12GB+512GB",
        display="主屏 6.9 英寸 AMOLED 直屏（2608×1200）+ 背屏 2.9 英寸（976×596）· 最高 120Hz",
        display_ev="屏幕显示：正屏 6.9″ 低功耗超级阳光屏 AMOLED 2608 x 1200 超级像素，最高 120Hz；背屏 2.9″ AMOLED 976 x 596，最高 120Hz；多场景峰值亮度 3500nits",
        chip="第五代骁龙8至尊版移动平台（台积电第三代 3nm）",
        chip_ev="移动平台：第五代骁龙8至尊版移动平台；SoC 台积电第三代 3nm；CPU 第三代高通 Oryon 最高主频 4.60GHz；GPU Adreno",
        camera="徕卡 5000 万超动态主摄（光影猎人 950L，1/1.28\"，f/1.67，OIS）+ 5000 万徕卡超聚光潜望长焦（5 倍，1/2\"，f/2.6，OIS）+ 5000 万徕卡超广角（102°）；前置 5000 万",
        camera_ev="影像系统：徕卡超高动态主摄 50MP（光影猎人950L，ƒ/1.67，OIS）；徕卡超聚光潜望长焦 50MP（1/2″，ƒ/2.6，5 倍光学变焦，OIS）；徕卡超广角 50MP（ƒ/2.4，102°）；前置 5000 万",
        battery="7500mAh（典型值） / 7330mAh（额定）", battery_ev="充电续航：7500mAh(typ) / 7330mAh(min)，内置高能量密度电池",
        charging="100W 有线 / 50W 无线，22.5W 有线/无线反充",
        charging_ev="充电续航：100W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充；22.5W 有线/无线反充",
        weight="219g", weight_ev="外观尺寸：长 162.9mm、宽 77.6mm、厚 8.0mm、重量 219g",
        storage=["12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：运行内存 12GB / 16GB LPDDR5X；机身存储 512GB / 1TB UFS 4.1",
        os="Xiaomi HyperOS 3", date_display="2025年9月25日发布，9月27日 10:00 开售",
        prices="12GB+512GB 5999 元、16GB+512GB 6299 元、16GB+1TB 6999 元",
        price_ev="IT之家 2025-09-25 报道：小米 17 Pro Max 售价 5999 元起；中关村在线参数页可选版本逐档：12GB+512GB 5999 元、16GB+512GB 6299 元、16GB+1TB 6999 元。",
        price_srcs=["https://android.ithome.com/archiver/0/885/835.htm", "https://wap.zol.com.cn/2143/2142375/index.html"],
        specs=[["屏幕", "主屏 6.9 英寸 AMOLED 2608×1200 / 背屏 2.9 英寸 976×596，均 120Hz"],
               ["处理器", "第五代骁龙8至尊版移动平台（第三代 3nm，最高 4.60GHz）"],
               ["后置摄像头", "5000万 光影猎人 950L 超动态主摄（OIS）+ 5000万 超聚光潜望长焦（5x，OIS）+ 5000万 超广角"],
               ["前置摄像头", "5000万（f/2.2，AF）"],
               ["电池", "7500mAh(typ) / 7330mAh(min)"],
               ["充电", "100W 有线 / 50W 无线，22.5W 有线/无线反充"],
               ["重量", "219g"],
               ["存储组合", "12GB+512GB / 16GB+512GB / 16GB+1TB"],
               ["操作系统", "Xiaomi HyperOS 3"],
               ["其他", "妙享背屏、UWB、3D 超声波指纹、IP68"]],
    ),
    dict(
        id="xia-17u", name="小米 17 Ultra", slug="xiaomi-17-ultra", launchMonth="2025-12", price=6999, entry="12GB+512GB",
        display="6.9 英寸 AMOLED 直屏 · 2608×1200 超级像素 · 最高 120Hz",
        display_ev="屏幕显示：6.9 英寸低功耗阳光屏 超级像素；AMOLED；分辨率 2608 x 1200；显示帧率 最高 120Hz；触控采样率 最高 300Hz；多场景峰值亮度 3500nits",
        chip="第五代骁龙8至尊版移动平台（台积电第三代 3nm）",
        chip_ev="移动平台：第五代骁龙8至尊版移动平台；SoC 台积电第三代 3nm；CPU 高通第三代 Oryon 最高主频 4.60GHz；GPU Adreno",
        camera="徕卡 1 英寸光影大师主摄（光影猎人 1050L，f/1.67，OIS）+ 徕卡 2 亿像素光学变焦长焦（1/1.4\"，OIS）+ 5000 万徕卡超广角（115°，f/2.2）；前置 5000 万",
        camera_ev="影像系统：徕卡1英寸光影大师 50MP（光影猎人1050L，ƒ/1.67，OIS）；徕卡2亿像素光学变焦（1/1.4″，OIS）；徕卡超广角 50MP（ƒ/2.2，115°）；前置 5000 万",
        battery="6800mAh（典型值） / 6660mAh（额定）", battery_ev="续航与充电：6800mAh(typ) / 6660mAh(min)，内置高能量密度电池",
        charging="90W 有线 / 50W 无线，22.5W 有线反充",
        charging_ev="续航与充电：90W 小米澎湃有线秒充、50W 小米澎湃无线秒充、22.5W 有线反充、支持无线反充",
        weight="223.4g（黑/白/冷烟紫）/ 224g（星空绿）", weight_ev="外观尺寸：长 162.9mm、宽 77.6mm、厚 8.29mm、重量 223.4g（黑色、白色、冷烟紫）；224g（星空绿）",
        storage=["12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：运行内存 12GB / 16GB LPDDR5X；机身存储 512GB / 1TB UFS 4.1；16GB+1TB 最高可选",
        os="Xiaomi HyperOS 3", date_display="2025年12月25日发布，12月27日 10:00 开售",
        prices="12GB+512GB 6999 元、16GB+512GB 7499 元、16GB+1TB 8499 元",
        price_ev="IT之家 2025-12-25 发布报道：小米 17 Ultra 12GB+512GB 6999 元、16GB+512GB 7499 元、16GB+1TB 8499 元；IT之家发布会汇总同价。",
        price_srcs=["https://www.ithome.com/0/908/12.htm", "https://www.ithome.com/0/908/38.htm"],
        specs=[["屏幕", "6.9 英寸 AMOLED 直屏 · 2608×1200 超级像素 · 最高 120Hz"],
               ["处理器", "第五代骁龙8至尊版移动平台（第三代 3nm，最高 4.60GHz）"],
               ["后置摄像头", "5000万 徕卡 1 英寸光影大师（光影猎人 1050L，OIS）+ 2 亿像素光学变焦长焦 + 5000万 超广角（115°）"],
               ["前置摄像头", "5000万（f/2.2）"],
               ["电池", "6800mAh(typ) / 6660mAh(min)"],
               ["充电", "90W 有线 / 50W 无线，22.5W 有线反充"],
               ["重量", "223.4g（黑/白/冷烟紫）/ 224g（星空绿）"],
               ["存储组合", "12GB+512GB / 16GB+512GB / 16GB+1TB"],
               ["操作系统", "Xiaomi HyperOS 3"],
               ["其他", "3D 超声波指纹、IP66/IP68/IP69、USB 3.2 Gen2、UWB"]],
    ),
    dict(
        id="xia-15", name="小米 15", slug="xiaomi-15", launchMonth="2024-10", price=4499, entry="12GB+256GB",
        display="6.36 英寸 OLED 柔性直屏 · 2670×1200 · 最高 120Hz",
        display_ev="屏幕显示：6.36 英寸 1.5K 低功耗超级阳光屏；类型 OLED 柔性直屏；分辨率 2670 x 1200；显示帧率 最高 120Hz；触控采样率 最高 300Hz；多场景峰值亮度 3200nits",
        chip="骁龙8至尊版移动平台（台积电第二代 3nm）",
        chip_ev="移动平台：骁龙8至尊版移动平台；SoC 台积电第二代 3nm；CPU 八核最高主频 4.32GHz；GPU Adreno",
        camera="5000 万光影猎人 900 主摄（f/1.62，OIS）+ 5000 万徕卡浮动长焦（60mm，f/2.0，OIS）+ 5000 万徕卡超广角（14mm，115°，f/2.2）；前置 3200 万",
        camera_ev="影像系统：5000万 光影猎人900 主摄（ƒ/1.62，OIS，QPD）；5000万 徕卡浮动长焦（ƒ/2.0，60mm，OIS）；5000万 徕卡超广角（ƒ/2.2，14mm，115°）；前置 3200 万",
        battery="5400mAh（典型值） / 5260mAh（额定）", battery_ev="充电续航：5400mAh(typ) / 5260mAh(min)，单电芯高能量密度硅碳电池",
        charging="90W 有线 / 50W 无线 / 无线反充",
        charging_ev="充电续航：90W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充 / 无线反充",
        weight="191g（玻璃版）/ 192g（亮银版）/ 189g（钻石限定版）",
        weight_ev="外观尺寸：长 152.3mm、宽 71.2mm、厚 8.08/8.48/8.36mm；重量 191g（玻璃版）/ 192g（亮银版）/ 189g（钻石限定版）",
        storage=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：运行内存 12GB / 16GB LPDDR5X；机身存储 256GB / 512GB / 1TB UFS 4.0",
        os="Xiaomi HyperOS 2", date_display="2024年10月29日发布，10月31日 10:00 开售",
        prices="12GB+256GB 4499 元、12GB+512GB 4799 元、16GB+512GB 4999 元、16GB+1TB 5499 元",
        price_ev="IT之家 2024-10-29 发布报道：小米 15 12GB+256GB 4499 元、12GB+512GB 4799 元、16GB+512GB 4999 元、16GB+1TB 5499 元；IT之家发布会汇总同价（亮银版每档 +200 元）。",
        price_srcs=["https://www.ithome.com/0/806/219.htm", "https://digi.ithome.com/archiver/806/269.htm"],
        specs=[["屏幕", "6.36 英寸 OLED 柔性直屏 · 2670×1200 · 最高 120Hz · 3200nits"],
               ["处理器", "骁龙8至尊版移动平台（台积电第二代 3nm，最高 4.32GHz）"],
               ["后置摄像头", "5000万 光影猎人 900 主摄（f/1.62，OIS）+ 5000万 浮动长焦（60mm）+ 5000万 超广角（115°）"],
               ["前置摄像头", "3200万"],
               ["电池", "5400mAh(typ) / 5260mAh(min)"],
               ["充电", "90W 有线 / 50W 无线 / 无线反充"],
               ["重量", "191g（玻璃版）/ 192g（亮银版）/ 189g（钻石限定版）"],
               ["存储组合", "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB（UFS 4.0）"],
               ["操作系统", "Xiaomi HyperOS 2"],
               ["其他", "3D 超声波指纹、IP68、USB 3.2 Gen1"]],
    ),
    dict(
        id="red-k90", name="REDMI K90", slug="redmi-k90", launchMonth="2025-10", price=2599, entry="12GB+256GB",
        display="6.59 英寸 OLED 直屏 · 2510×1156 超级像素 · 最高 120Hz",
        display_ev="屏幕显示：尺寸 6.59 英寸；类型 OLED 直屏；分辨率 2510x1156 超级像素；显示帧率 最高 120Hz；触控采样率 最高 480Hz；多场景峰值亮度 3500nits",
        chip="骁龙®8 至尊版移动平台（台积电 3nm）",
        chip_ev="处理器：骁龙®8 至尊版移动平台；工艺制程 台积电 3nm；CPU 八核最高主频 4.32GHz；GPU Adreno",
        camera="光影猎人 800 5000 万高动态主摄（1/1.55\"，f/1.88，OIS）+ 5000 万 2.5 倍长焦（f/2.2）+ 800 万超广角（120°，f/2.2）；前置 2000 万",
        camera_ev="影像系统：光影猎人 800 高动态主摄 5000万（1/1.55\"，OIS，4in1 2.0μm，f/1.88）；长焦 5000万（f/2.2）；超广角 800万（FOV120°，f/2.2）；前置 2000万",
        battery="7100mAh（典型值） / 6960mAh（额定）", battery_ev="续航充电：7100mAh（typ）/ 6960mAh(min），内置锂离子聚合物电池",
        charging="100W 有线快充，22.5W 有线反充",
        charging_ev="续航充电：100W 有线快充，22.5W 有线反充；标配 100W 超低功耗氮化镓充电器",
        weight="206g", weight_ev="外观尺寸：长 157.49mm、宽 75.25mm、厚 8.0mm、重量 206g",
        storage=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存与容量：内存 12GB / 16GB；存储 256GB / 512GB / 1T；16GB+1TB 最高可选",
        os="Xiaomi HyperOS 3", date_display="2025年10月23日发布并开售",
        prices="12GB+256GB 2599 元、16GB+256GB 2899 元、12GB+512GB 3199 元、16GB+512GB 3499 元、16GB+1TB 3999 元",
        price_ev="IT之家 2025-10-23 发布报道：REDMI K90 标准版 12GB+256GB 2599 元、16GB+256GB 2899 元、12GB+512GB 3199 元、16GB+512GB 3499 元、16GB+1TB 3999 元；中关村在线当前渠道价已调低至 2399 元，不作首发价。",
        price_srcs=["https://www.ithome.com/0/891/873.htm", "https://www.ithome.com/tags/%e5%b0%8f%e7%b1%b3%20REDMI%20K90/"],
        specs=[["屏幕", "6.59 英寸 OLED 直屏 · 2510×1156 超级像素 · 最高 120Hz"],
               ["处理器", "骁龙®8 至尊版移动平台（台积电 3nm，最高 4.32GHz）"],
               ["后置摄像头", "5000万 光影猎人 800 主摄（OIS）+ 5000万 2.5 倍长焦 + 800万 超广角（120°）"],
               ["前置摄像头", "2000万"],
               ["电池", "7100mAh(typ) / 6960mAh(min)"],
               ["充电", "100W 有线，22.5W 反充"],
               ["重量", "206g"],
               ["存储组合", "12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB"],
               ["操作系统", "Xiaomi HyperOS 3"],
               ["其他", "3D 超声波指纹、IP68、USB Type-C"]],
    ),
    dict(
        id="redmi-k90pm", name="REDMI K90 Pro Max", slug="redmi-k90-pro-max", launchMonth="2025-10", price=3999, entry="12GB+256GB",
        display="6.9 英寸 OLED 直屏 · 2608×1200 超级像素 · 最高 120Hz",
        display_ev="屏幕显示：类型 OLED 直屏；分辨率 2608*1200 超级像素；显示帧率 最高 120Hz；触控采样率 最高 480Hz；多场景峰值亮度 3500nits；玻璃盖板 小米龙晶玻璃",
        chip="第五代骁龙®8至尊版（台积电第三代 3nm）+ AI 独显芯片 D2",
        chip_ev="处理器：第五代骁龙®8至尊版移动平台；工艺制程 台积电第三代 3nm；CPU 第三代高通 Oryon 最高主频 4.6GHz；AI 独显芯片 D2",
        camera="5000 万光影猎人 950 主摄（1/1.31\"，f/1.67，OIS）+ 5000 万 5 倍潜望长焦（f/3.0，OIS）+ 5000 万旗舰超广角（f/2.4）；前置 3200 万",
        camera_ev="影像系统：50MP 光影猎人 950 主摄（1/1.31″，OIS）；50MP 5X 潜望长焦（ƒ/3.0，OIS）；50MP 旗舰超广角（ƒ/2.4）；3200 万像素高清人像前摄",
        battery="7560mAh（典型值） / 7420mAh（额定）", battery_ev="续航充电：7560mAh(typ) / 7420mAh(min)，内置锂离子聚合物电池",
        charging="100W 有线 / 50W 无线，22.5W 有线/无线反充",
        charging_ev="续航充电：100W 有线秒充、50W 无线秒充、22.5W 有线/无线反充",
        weight="218g（黑、流金白）/ 220g（丹宁色）", weight_ev="外观尺寸：长 163.33mm、宽 77.82mm、厚 7.9mm、重量 218g；丹宁色厚 8.3mm、重 220g",
        storage=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存与容量：内存 12GB / 16GB；存储 256GB / 512GB / 1T；UFS 4.1",
        os="Xiaomi HyperOS 3", date_display="2025年10月23日发布并开售",
        prices="12GB+256GB 3999 元、12GB+512GB 4499 元、16GB+512GB 4799 元、16GB+1TB 5299 元",
        price_ev="IT之家 2025-10-23 发布报道：REDMI K90 Pro Max 12GB+256GB 3999 元、12GB+512GB 4499 元、16GB+512GB 4799 元、16GB+1TB 5299 元；中关村在线逐档价目同价（冠军版 16+1TB 5499 元）。",
        price_srcs=["https://www.ithome.com/0/891/876.htm", "https://wap.zol.com.cn/2146/2145334/index.html"],
        specs=[["屏幕", "6.9 英寸 OLED 直屏 · 2608×1200 超级像素 · 最高 120Hz"],
               ["处理器", "第五代骁龙®8至尊版 + AI 独显芯片 D2（第三代 3nm）"],
               ["后置摄像头", "5000万 光影猎人 950 主摄（OIS）+ 5000万 5 倍潜望长焦（OIS）+ 5000万 超广角"],
               ["前置摄像头", "3200万"],
               ["电池", "7560mAh(typ) / 7420mAh(min)"],
               ["充电", "100W 有线 / 50W 无线，22.5W 有线/无线反充"],
               ["重量", "218g（黑、流金白）/ 220g（丹宁色）"],
               ["存储组合", "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB"],
               ["操作系统", "Xiaomi HyperOS 3"],
               ["其他", "2.1 立体声（Bose 调音）、3D 超声波指纹、IP68"]],
    ),
]


def build(c: dict, old: dict | None = None) -> dict:
    url = su(c["slug"])
    fa = []

    def v(field, value, ev):
        fa.append({"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
                   "sourceUrl": url, "evidenceText": ev, "note": "已核（小米官网参数页原文）"})

    v("屏幕", c["display"], "小米官网参数页：" + c["display_ev"])
    v("处理器", c["chip"], "小米官网参数页：" + c["chip_ev"])
    v("影像", c["camera"], "小米官网参数页：" + c["camera_ev"])
    v("电池", c["battery"], "小米官网参数页：" + c["battery_ev"])
    v("充电", c["charging"], "小米官网参数页：" + c["charging_ev"])
    v("重量", c["weight"], "小米官网参数页：" + c["weight_ev"])
    v("容量组合", " / ".join(c["storage"]), "小米官网参数页：" + c["storage_ev"])
    fa.append({"field": "正式发布/开售日期", "value": "官方未列（媒体口径：" + c["date_display"] + "）",
               "valueAtAudit": "官方未列", "status": "unverified_missing_or_insufficient_official_evidence",
               "sourceUrl": url,
               "evidenceText": "小米官网参数页不列发布或开售日期；媒体发布报道：" + c["date_display"] + "。",
               "note": "官网未列日期，按可豁免字段处理"})
    fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
               "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）", "status": PRESS,
               "sourceUrl": c["price_srcs"][0], "sourceUrls": c["price_srcs"],
               "evidenceText": c["price_ev"],
               "note": "发布会报道首发价，≥2 家一致；非当前渠道价"})

    specs = [{"group": "官网参数（摘要）", "items": c["specs"]}]
    return {
        "id": c["id"], "brand": "Xiaomi", "name": c["name"], "year": int(c["launchMonth"][:4]),
        "type": (old or {}).get("type") or "全能旗舰", "market": "中国大陆正式销售",
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": " / ".join(c["storage"]), "os": c["os"], "priceCN": c["price"],
        "priceText": f"媒体口径首发价（{c['entry']} ¥{c['price']:,}）；小米官网参数页不列价格，取发布会报道首发价",
        "selling": f"{c['display'].split(' · ')[0]} · {c['chip'].split('（')[0]} · {c['battery'].split('（')[0]}",
        "bestFor": (old or {}).get("bestFor") or ["日常全能"],
        "source": url, "sourceName": f"小米官网 {c['name']} 参数页",
        "verified": True, "launchMonth": c["launchMonth"], "launchDateDisplay": c["date_display"] + "（媒体口径）",
        "priceType": "press_reported_launch", "livePrice": None, "livePriceStatus": "not_connected",
        "livePriceCheckedAt": None, "storageOptions": c["storage"], "chinaOfficial": True,
        "dataNote": "硬件七项与容量组合取小米官网参数页（渲染读取原文）；价格按发布会报道首发价（媒体口径，≥2 家一致）；"
                    "官网参数页不列日期，按豁免登记。",
        "announcementSource": c["price_srcs"][0], "priceSource": c["price_srcs"][0],
        "priceSourceName": "发布会报道（媒体口径，≥2 家一致）",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["entry"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified_press_price",
        "auditNotes": [
            f"{TODAY} 硬件七项+容量组合逐项对照小米官网参数页 {url}（渲染读取原文）",
            f"{TODAY} 首发价 {c['prices']}；证据：{c['price_ev']}",
            f"{TODAY} 官网参数页不列价格，首发价按媒体发布报道口径记 cross_checked_press_reports",
            f"{TODAY} 官网参数页不列发布/开售日期，登记豁免；展示日期写明媒体口径（{c['date_display']}）",
        ],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": url, "specSourceName": "小米官网参数页（渲染读取）",
        "specFieldCount": len(c["specs"]), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "fieldExemptions": [{
            "field": "正式发布/开售日期",
            "reason": "小米官网参数页只列硬件规格，不含发布/开售日期字段，官网侧无日期原文可引；按可豁免字段登记并在展示处标注媒体口径。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
    }


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: i for i, p in enumerate(data)}
    for c in CASES:
        if c["id"] in idx:
            r = build(c, data[idx[c["id"]]])
            data[idx[c["id"]]] = r
        else:
            r = build(c)
            data.append(r)
        print(f"[更新] {r['id']:18s} {r['name']} ¥{r['priceCN']}")
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次 {len(CASES)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
