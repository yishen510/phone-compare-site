#!/usr/bin/env python3
"""小米第三批 7 台：官网参数页真身数据（mishop-pc entry JS 提取）+ 发布会报道价（2026-12-22）。

本轮解决的 7 台：
  REDMI K100 Pro / K100 Pro Max / 小米 18 Pro / 18 Pro Max / 18 Fold / 小米 17T / 小米 15 Pro
这些机型的 www.mi.com/prod/<slug>/specs 在外层渲染为空白，但官方参数页真实页面是
  https://mishop-pc.cnbj1.mi-fds.com/mishop-pc/production/mishop_pc/src/pages/<slug>/specs/index.html
其引用的 entry JS 内联了全部参数原文（同一官网源），提取后逐项核对。

价格取发布会报道（≥2 家一致），优先首销/暑促实际价，不取当前渠道价与国补价。
日期：小米官网参数页不列发布/开售日期，按可豁免字段登记。

用法：python scripts/audit_xiaomi_spec_batch3_20261222.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-22"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"


def su(slug: str) -> str:
    return f"https://www.mi.com/prod/{slug}/specs"


CASES = [
    dict(
        id="red-k100-pro", name="REDMI K100 Pro", slug="redmi-k100-pro", launchMonth="2026-08",
        date_display="2026年8月11日发布", price=3699, entry="12GB+256GB",
        display="6.59 英寸 AMOLED 直屏 · 2510×1156 超级像素 · 最高 185Hz",
        display_ev="屏幕显示：6.59 英寸电竞高刷屏；类型 AMOLED 直屏；分辨率 2510 x 1156 新一代超级像素；显示帧率 最高 185Hz；触控采样率 最高 480Hz；瞬时触控采样率 最高 4800Hz；多场景峰值亮度 4500nits",
        chip="第五代骁龙®8至尊版 V Series（SM8850-1-AB，台积电第三代 3nm）+ AI 游戏独显 D2",
        chip_ev="处理器：第五代骁龙®8至尊版 V Series（SM8850-1-AB）；工艺制程 台积电第三代 3nm；CPU 第三代高通 Oryon 最高主频 4.6GHz；GPU Adreno；插帧芯片 AI 游戏独显 D2（台积电 12nm）",
        camera="2 亿像素旗舰主摄（1/1.56\"，f/1.68，OIS）+ 5000 万 2.5X 黄金长焦（f/2.0，OIS）+ 800 万超广角（112°，f/2.2）；前置 3200 万",
        camera_ev="影像系统：200MP 旗舰主摄（1/1.56 英寸大底，ƒ/1.68，16in1 2μm，OIS，6P）；50MP 2.5X 黄金长焦（1/2.75 英寸，ƒ/2.0，OIS，10cm 长焦微距）；8MP 超广角（112°，ƒ/2.2）；前置 32MP 高清相机",
        battery="8580mAh（典型值） / 8410mAh（额定）", battery_ev="续航充电：8580mAh(typ) / 8410mAh(min)，内置锂离子聚合物电池",
        charging="100W 有线 + 50W 无线，27W 有线反充 / 22.5W 无线反充",
        charging_ev="续航充电：100W 有线快充、50W 无线快充、27W 有线反充、22.5W 无线反充",
        weight="218g", weight_ev="外观尺寸：长 157.49mm、宽 75.25mm、厚 8.55mm、重量 218g",
        storage=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB"],
        storage_ev="内存与容量：内存 12GB/16GB（LPDDR5X Ultra）；存储 256GB/512GB（UFS 4.1）；16GB+512GB 最高可选",
        os="Xiaomi HyperOS 4",
        prices="12GB+256GB 首销 3699 元（定价 3999）、16GB+256GB 首销 4099 元（4399）、12GB+512GB 首销 4299 元（4599）、16GB+512GB 首销 4699 元（4999）",
        price_ev="IT之家 2026-08-11 发布会报道：REDMI K100 Pro 12+256GB 3999 元（首销 3699 元，国补 3199 元）、16+256GB 4399 元（首销 4099 元）、12+512GB 4599 元（首销 4299 元）、16+512GB 4999 元（首销 4699 元）；同站另一篇发布会汇总同价。",
        price_srcs=["https://www.ithome.com/0/988/472.htm", "https://www.ithome.com/0/988/527.htm"],
        specs=[["屏幕", "6.59 英寸 AMOLED 直屏 · 2510×1156 · 最高 185Hz"],
               ["处理器", "第五代骁龙8至尊版 V Series（第三代 3nm）+ AI 游戏独显 D2"],
               ["后置摄像头", "2亿 主摄（1/1.56\"，f/1.68，OIS）+ 5000万 2.5X 长焦（OIS）+ 800万 超广角"],
               ["前置摄像头", "3200万"],
               ["电池", "8580mAh(typ) / 8410mAh(min)"],
               ["充电", "100W 有线 + 50W 无线；27W/22.5W 反充"],
               ["重量", "218g"],
               ["存储组合", "12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB"],
               ["操作系统", "Xiaomi HyperOS 4"],
               ["其他", "3D 超声波指纹、IP68、双 1115F 超线性对称双扬、T1+ 信号芯片"]],
    ),
    dict(
        id="red-k100pm", name="REDMI K100 Pro Max", slug="redmi-k100-pro-max", launchMonth="2026-08",
        date_display="2026年8月11日发布", price=4199, entry="12GB+256GB",
        display="6.9 英寸 AMOLED 直屏 · 2608×1200 超级像素 · 最高 185Hz",
        display_ev="屏幕显示：6.9 英寸电竞高刷屏；类型 AMOLED 直屏；分辨率 2608 x 1200 新一代超级像素；显示帧率 最高 185Hz；触控采样率 最高 480Hz；瞬时触控采样率 最高 4800Hz；多场景峰值亮度 4500nits",
        chip="第五代骁龙®8至尊版（台积电第三代 3nm）+ AI 游戏独显 D2",
        chip_ev="处理器：第五代骁龙®8至尊版移动平台；工艺制程 台积电第三代 3nm；CPU 第三代高通 Oryon 最高主频 4.6GHz；GPU Adreno；插帧芯片 AI 游戏独显 D2（台积电 12nm）",
        camera="2 亿像素旗舰主摄（1/1.56\"，f/1.68，OIS）+ 5000 万 5X 潜望长焦（f/3.0，OIS）+ 5000 万高清超广角（102°，f/2.4）；前置 3200 万",
        camera_ev="影像系统：200MP 旗舰主摄（1/1.56 英寸，ƒ/1.68，OIS，6P）；50MP 5X 潜望长焦（1/2.75 英寸，ƒ/3.0，OIS，10X 无损变焦）；50MP 高清超广角（ƒ/2.4，102°）；前置 32MP 高清相机",
        battery="9070mAh（典型值） / 8870mAh（额定）", battery_ev="续航充电：9070mAh(typ) / 8870mAh(min)，内置锂离子聚合物电池",
        charging="100W 有线 + 50W 无线，27W 有线反充 / 22.5W 无线反充",
        charging_ev="续航充电：100W 有线快充、50W 无线快充、27W 有线反充、22.5W 无线反充",
        weight="238g", weight_ev="外观尺寸：长 163.49mm、宽 77.94mm、厚 8.45mm、重量 238g",
        storage=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：内存 12GB/16GB（LPDDR5X Ultra）；存储 256GB/512GB/1TB（UFS 4.1）；16GB+1TB 最高可选",
        os="Xiaomi HyperOS 4",
        prices="12GB+256GB 首销 4199 元（定价 4499）、16GB+256GB 首销 4599 元（4899）、12GB+512GB 首销 4799 元（5099）、16GB+512GB 首销 5199 元（5499）、16GB+1TB 5999 元",
        price_ev="IT之家 2026-08-11 发布会报道：REDMI K100 Pro Max 12+256GB 4499 元（首销 4199 元，国补 3699 元）、16+256GB 4899 元（首销 4599 元）、12+512GB 5099 元（首销 4799 元）、16+512GB 5499 元（首销 5199 元）、16+1TB 5999 元（国补 5499 元，限量两万台）。",
        price_srcs=["https://www.ithome.com/0/988/472.htm", "https://www.ithome.com/0/988/527.htm"],
        specs=[["屏幕", "6.9 英寸 AMOLED 直屏 · 2608×1200 · 最高 185Hz"],
               ["处理器", "第五代骁龙8至尊版（第三代 3nm）+ AI 游戏独显 D2"],
               ["后置摄像头", "2亿 主摄（1/1.56\"，OIS）+ 5000万 5X 潜望长焦（OIS）+ 5000万 超广角（102°）"],
               ["前置摄像头", "3200万"],
               ["电池", "9070mAh(typ) / 8870mAh(min)"],
               ["充电", "100W 有线 + 50W 无线；27W/22.5W 反充"],
               ["重量", "238g"],
               ["存储组合", "12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB"],
               ["操作系统", "Xiaomi HyperOS 4"],
               ["其他", "3D 超声波指纹、IP68、2.1 立体声（双 1115D + 1620 低音炮）"]],
    ),
    dict(
        id="xia-18p", name="小米 18 Pro", slug="xiaomi-18-pro", launchMonth="2026-09",
        date_display="2026年9月23日发布并开售", price=5999, entry="12GB+256GB",
        display="主屏 6.4 英寸 AMOLED 直屏（2436×1120 超级像素）+ 背屏 2.7 英寸（912×596）· 最高 120Hz",
        display_ev="屏幕显示：正屏 6.4 英寸 超级像素2.0 智能防窥屏；类型 AMOLED；分辨率 2436 x 1120 超级像素；显示帧率 最高 120Hz；触控采样率 最高 300Hz；多场景峰值亮度 4000nits；背屏 2.7 英寸 912 x 596",
        chip="第六代骁龙8至尊版（台积电 2nm）",
        chip_ev="移动平台：第六代骁龙8至尊版；SoC 工艺 台积电2nm；CPU 高通第四代 Oryon 架构最高主频 5GHz；GPU Adreno；AI 高通 AI 引擎",
        camera="徕卡 2 亿超清大底主摄（光影猎人 960，1/1.28\"，f/1.67，OIS）+ 徕卡 2 亿超大底潜望长焦（1/1.56\"，f/2.4，3.2 倍光学，OIS）+ 5000 万徕卡超广角（17mm，102°，f/2.4）；前置 5000 万",
        camera_ev="影像系统：徕卡 2 亿超清大底主摄 200MP（光影猎人 960，1/1.28\"，ƒ/1.67，23mm，OIS，1G+6P）；徕卡 2 亿超大底潜望长焦 200MP（1/1.56\"，ƒ/2.4，3.2 倍光学变焦，12cm 长焦微距，OIS）；徕卡超广角 50MP（ƒ/2.4，17mm，102°）；前置 5000 万高清相机",
        battery="7000mAh（典型值） / 6860mAh（额定）", battery_ev="续航与充电：7000mAh(typ) / 6860mAh(min)，内置高能量密度电池",
        charging="100W 有线 + 50W 无线，27W 有线反充，支持无线反充",
        charging_ev="续航与充电：100W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充；27W 有线反充；支持无线反充",
        weight="203g（玻纤：黑/白/冰桃粉）/ 208g（玻璃：星河蓝/透明版）",
        weight_ev="外观尺寸：长度 151.8mm、宽度 72mm、厚度 玻纤 8.46mm / 玻璃 8.56mm；重量 玻纤 203g / 玻璃 208g",
        storage=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：运行内存 12GB/16GB LPDDR5X；机身存储 256GB/512GB/1TB UFS 4.1；16GB+1TB 最高可选",
        os="Xiaomi HyperOS 4",
        prices="12GB+256GB 5999 元、12GB+512GB 6999 元、16GB+512GB 7999 元、16GB+1TB 8999 元（透明版 9999 元）",
        price_ev="IT之家报道：Xiaomi 18 Pro 12GB+256GB 起售价 5999 元（国补到手 5499 元）、12GB+512GB 6999 元、16GB+512GB 7999 元、16GB+1TB 8999 元、16GB+1TB 透明版 9999 元；太平洋科技同价（5999 元起）。",
        price_srcs=["https://m.ithome.com/html/1006426.htm", "https://www.ithome.com/1/039/924.htm"],
        specs=[["屏幕", "主屏 6.4 英寸 AMOLED 2436×1120 超级像素 / 背屏 2.7 英寸 912×596，最高 120Hz"],
               ["处理器", "第六代骁龙8至尊版（台积电 2nm，最高 5GHz）"],
               ["后置摄像头", "徕卡 2亿 主摄（光影猎人 960，1/1.28\"，f/1.67，OIS）+ 徕卡 2亿 潜望长焦（1/1.56\"，3.2x，OIS）+ 5000万 超广角"],
               ["前置摄像头", "5000万"],
               ["电池", "7000mAh(typ) / 6860mAh(min)"],
               ["充电", "100W 有线 / 50W 无线，27W 有线反充，无线反充"],
               ["重量", "203g（玻纤）/ 208g（玻璃）"],
               ["存储组合", "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB"],
               ["操作系统", "Xiaomi HyperOS 4"],
               ["其他", "智能防窥屏、AI 百变背屏、3D 超声波指纹、Wi-Fi 7、蓝牙 6.0"]],
    ),
    dict(
        id="xia-18pm", name="小米 18 Pro Max", slug="xiaomi-18-pro-max", launchMonth="2026-09",
        date_display="2026年9月23日发布并开售", price=6999, entry="12GB+256GB",
        display="主屏 6.9 英寸 AMOLED 直屏（2624×1208 超级像素）+ 背屏 2.9 英寸（976×596）· 最高 120Hz",
        display_ev="屏幕显示：正屏 6.9 英寸 超级像素2.0 智能防窥屏；类型 AMOLED；分辨率 2624 x 1208 超级像素；显示帧率 最高 120Hz；触控采样率 最高 300Hz；多场景峰值亮度 4000nits；背屏 2.9 英寸 976 x 596",
        chip="第六代骁龙8超级至尊版（台积电 2nm）",
        chip_ev="移动平台：第六代骁龙8超级至尊版；SoC 工艺 台积电2nm；CPU 高通第四代 Oryon 架构最高主频 5GHz；GPU 图形处理器；AI 高通 AI 引擎",
        camera="徕卡 2 亿高动态大底主摄（光影猎人 960L，1/1.28\"，f/1.67，OIS）+ 徕卡 2 亿超大底潜望长焦（1/1.56\"，f/2.4，3.2 倍光学，OIS）+ 5000 万徕卡超广角（17mm，102°，f/2.4）；前置 5000 万",
        camera_ev="影像系统：徕卡 2 亿高动态大底主摄 200MP（光影猎人 960L，1/1.28\"，ƒ/1.67，23mm，OIS，1G+6P）；徕卡 2 亿超大底潜望长焦 200MP（1/1.56\"，ƒ/2.4，3.2 倍光学变焦，12cm 长焦微距，OIS）；徕卡超广角 50MP（ƒ/2.4，17mm，102°）；前置 5000 万高清相机",
        battery="8500mAh（典型值） / 8350mAh（额定）", battery_ev="续航与充电：8500mAh(typ) / 8350mAh(min)，内置高能量密度电池",
        charging="100W 有线 + 50W 无线，27W 有线反充",
        charging_ev="续航与充电：100W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充；27W 有线反充",
        weight="235g（玻纤：黑/白/冰桃粉）/ 240g（玻璃：星河蓝/透明版）",
        weight_ev="外观尺寸：长度 163.39mm、宽度 77.6mm、厚度 玻纤 8.39mm / 玻璃 8.47mm；重量 玻纤 235g / 玻璃 240g",
        storage=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：运行内存 12GB/16GB LPDDR5X；机身存储 256GB/512GB/1TB UFS 4.1；16GB+1TB 最高可选",
        os="Xiaomi HyperOS 4",
        prices="12GB+256GB 6999 元、12GB+512GB 7999 元、16GB+512GB 8999 元、16GB+1TB 9999 元（透明版 10999 元）",
        price_ev="IT之家 2026-09-23 发布报道：小米 18 Pro Max 12GB+256GB 定价 6999 元、12GB+512GB 7999 元、16GB+512GB 8999 元、16GB+1TB 9999 元；IT之家同站机型页列 16GB+1TB 透明版 10999 元；太平洋科技同价（6999 元起）。",
        price_srcs=["https://www.ithome.com/1/006/425.htm", "https://www.ithome.com/1/042/376.htm"],
        specs=[["屏幕", "主屏 6.9 英寸 AMOLED 2624×1208 超级像素 / 背屏 2.9 英寸 976×596，最高 120Hz"],
               ["处理器", "第六代骁龙8超级至尊版（台积电 2nm，最高 5GHz）"],
               ["后置摄像头", "徕卡 2亿 主摄（光影猎人 960L，1/1.28\"，f/1.67，OIS）+ 徕卡 2亿 潜望长焦（1/1.56\"，3.2x，OIS）+ 5000万 超广角"],
               ["前置摄像头", "5000万"],
               ["电池", "8500mAh(typ) / 8350mAh(min)"],
               ["充电", "100W 有线 / 50W 无线，27W 有线反充"],
               ["重量", "235g（玻纤）/ 240g（玻璃）"],
               ["存储组合", "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB"],
               ["操作系统", "Xiaomi HyperOS 4"],
               ["其他", "智能防窥屏、AI 百变背屏、3D 超声波指纹、立体声三扬声器"]],
    ),
    dict(
        id="xiaomi-18-fold", name="小米 18 Fold", slug="xiaomi-18-fold", launchMonth="2026-09",
        date_display="2026年9月7日发布", price=10999, entry="12GB+256GB",
        display="外屏 5.38 英寸 AMOLED（1712×1168 · 120Hz）/ 内屏 7.58 英寸 AMOLED Pol-less（2364×1672 超级像素）",
        display_ev="屏幕显示：外屏 5.38 英寸 低功耗超级阳光屏 AMOLED 1712 x 1168 超级像素，最高 120Hz；内屏 7.58 英寸 低功耗超级阳光屏 AMOLED（Pol-less）2364 x 1672 超级像素，触控采样率 最高 240Hz；多场景峰值亮度 4000nits",
        chip="玄戒O3 AI 旗舰 SoC（台积电 3nm，10 核全大核最高 4.35GHz）",
        chip_ev="移动平台：玄戒O3 AI 旗舰 SoC；SoC 工艺 台积电 3nm；CPU 10 核全大核处理器最高主频 4.35GHz；GPU 16 核 G2-Ultra NX；NPU 4 核玄戒 NPU",
        camera="徕卡 2 亿像素主摄（f/1.7，23mm，OIS）+ 徕卡 5000 万潜望长焦（f/2.8，3.5 倍光学 / 7 倍光学质感变焦，OIS）+ 徕卡 5000 万超广角（f/2.4）；前置 1600 万（f/2.2，90°）",
        camera_ev="影像系统：徕卡主摄 200MP（ƒ/1.7，23mm，OIS，超透玻璃镜片）；徕卡潜望长焦 50MP（ƒ/2.8，3.5 倍光学变焦、7 倍光学质感变焦，OIS）；徕卡超广角 50MP（ƒ/2.4）；前置 1600 万（ƒ/2.2，90°）",
        battery="6000mAh（典型值） / 5875mAh（额定）", battery_ev="续航与充电：6000mAh(typ)/5875mAh(min)，内置并联双电芯高能量密度电池",
        charging="67W 有线 + 50W 无线，支持 50W PPS", charging_ev="续航与充电：67W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充；支持 PPS 通用 50W 快充协议",
        weight="219g", weight_ev="外观尺寸：长 117.8mm、宽 163.8mm（展开）83.6mm（闭合）、厚 5.02mm（展开）10.68mm（闭合）、重量 219g",
        storage=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：12GB(LPDDR5X)+256GB(UFS4.1)、12GB(LPDDR5X)+512GB(UFS4.1)、16GB(LPDDR5X)+512GB(UFS4.1)、16GB(LPDDR6)+1024GB(UFS4.1)；16GB+1024GB 最高可选",
        os="Xiaomi HyperOS 4",
        prices="12GB+256GB 10999 元、12GB+512GB 11999 元、16GB+512GB 12999 元、16GB+1TB 14999 元（陶瓷特别版 15999 元）",
        price_ev="IT之家报道：小米 18 Fold 售价 10999 元起：12GB+256GB 10999 元、12GB+512GB 11999 元、16GB+512GB 12999 元、16GB+1TB（LPDDR6）14999 元、16GB+1TB 陶瓷特别版 15999 元；IT之家另一篇报道同价。",
        price_srcs=["https://www.ithome.com/1/034/287.htm", "https://www.ithome.com/1/039/530.htm"],
        specs=[["屏幕", "外屏 5.38 英寸 AMOLED 1712×1168 120Hz / 内屏 7.58 英寸 AMOLED Pol-less 2364×1672 超级像素"],
               ["处理器", "玄戒O3（台积电 3nm，10 核全大核最高 4.35GHz，GPU 16 核 G2-Ultra NX）"],
               ["后置摄像头", "徕卡 2亿 主摄（f/1.7，OIS）+ 徕卡 5000万 潜望长焦（3.5x，OIS）+ 徕卡 5000万 超广角"],
               ["前置摄像头", "1600万（f/2.2，90°）"],
               ["电池", "6000mAh(typ) / 5875mAh(min)"],
               ["充电", "67W 有线 / 50W 无线"],
               ["重量", "219g"],
               ["存储组合", "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB（1TB 为 LPDDR6）"],
               ["操作系统", "Xiaomi HyperOS 4"],
               ["其他", "侧边指纹、UWB 超宽带、小米龙骨转轴、立体双扬声器、IP68"]],
    ),
    dict(
        id="xia-17t", name="小米 17T", slug="xiaomi-17t", launchMonth="2026-06",
        date_display="2026年6月8日发布", price=2999, entry="12GB+256GB",
        display="6.59 英寸 OLED 柔性直屏 · 2756×1268 · 最高 120Hz",
        display_ev="屏幕显示：6.59 英寸 1.5K 超级阳光屏；类型 OLED 柔性直屏；分辨率 2756 x 1268；显示帧率 最高 120Hz；触控报点率 最高 480Hz；多场景峰值亮度 3500nits",
        chip="MediaTek 天玑 8500-Ultra（台积电 4nm）",
        chip_ev="移动平台：天玑 8500-Ultra 旗舰移动平台；SoC 工艺 台积电 4nm；CPU 八核最高主频 3.4GHz；GPU Mali-G720",
        camera="徕卡 5000 万光影猎人 800 高动态主摄（1/1.55\"，f/1.7，OIS）+ 徕卡 5000 万 5X 潜望长焦（f/3.0，115mm，OIS）+ 1200 万徕卡超广角（120°，f/2.2）；前置 3200 万",
        camera_ev="影像系统：5000万 光影猎人 800 高动态主摄（1/1.55\"，ƒ/1.7，23mm，OIS，QPD）；5000万 徕卡 5X 潜望长焦（ƒ/3.0，115mm，OIS，30cm 微距）；1200万 徕卡超广角（120°，ƒ/2.2）；前置 3200 万超清",
        battery="7000mAh（典型值）", battery_ev="续航与充电：7000mAh 小米金沙江电池",
        charging="67W 有线快充，22.5W 有线反充", charging_ev="续航与充电：67W 小米澎湃有线秒充 / PPS 协议 50W 快充 / 22.5W 有线反向快充",
        weight="203g", weight_ev="外观尺寸：长度 157.63mm、宽度 75.19mm、厚度 8.17mm、重量 203g",
        storage=["12GB+256GB", "12GB+512GB"], storage_ev="内存容量：运行内存 12GB LPDDR5X；机身存储 256GB/512GB UFS 4.1；12GB+512GB 最高可选",
        os="Xiaomi HyperOS 3",
        prices="12GB+256GB 暑促价 2999 元（定价 3299）、12GB+512GB 暑促价 3499 元（定价 3799）",
        price_ev="IT之家 2026-06-08 发布报道：小米 17T 12GB+256GB 定价 3299 元、暑期特惠价 2999 元（国补 2549.15 元）；12GB+512GB 定价 3799 元、暑期特惠价 3499 元（国补 2999 元）。",
        price_srcs=["https://www.ithome.com/0/961/385.htm", "https://android.ithome.com/archiver/0/961/385.htm"],
        specs=[["屏幕", "6.59 英寸 OLED 柔性直屏 · 2756×1268 · 最高 120Hz"],
               ["处理器", "天玑 8500-Ultra（台积电 4nm，最高 3.4GHz）"],
               ["后置摄像头", "5000万 光影猎人 800 主摄（1/1.55\"，OIS）+ 5000万 徕卡 5X 潜望长焦（115mm，OIS）+ 1200万 超广角"],
               ["前置摄像头", "3200万"],
               ["电池", "7000mAh"],
               ["充电", "67W 有线，22.5W 有线反充"],
               ["重量", "203g"],
               ["存储组合", "12GB+256GB / 12GB+512GB"],
               ["操作系统", "Xiaomi HyperOS 3"],
               ["其他", "光学屏下指纹、IP68、立体声双扬声器、Wi-Fi 6"]],
    ),
    dict(
        id="xia-15p", name="小米 15 Pro", slug="xiaomi-15-pro", launchMonth="2024-10",
        date_display="2024年10月29日发布，10月31日开售", price=5299, entry="12GB+256GB",
        display="6.73 英寸 AMOLED 全等深微曲屏 · 3200×1440 · 最高 120Hz",
        display_ev="屏幕显示：6.73 英寸 2K 低功耗超级阳光屏；类型 AMOLED（全等深微曲屏）；分辨率 3200 x 1440；显示帧率 最高 120Hz；触控采样率 最高 300Hz；多场景峰值亮度 3200nits",
        chip="骁龙8至尊版移动平台（台积电第二代 3nm）",
        chip_ev="移动平台：骁龙8至尊版移动平台；SoC 工艺 台积电第二代 3nm；CPU 八核最高主频 4.32GHz；GPU 图形处理器；AI 高通 AI 引擎",
        camera="5000 万光影猎人 900 高动态主摄（f/1.44，23mm，OIS）+ 5000 万 120mm 徕卡潜望长焦（f/2.5，OIS）+ 5000 万 115° 徕卡超广角（14mm，f/2.2）；前置 3200 万",
        camera_ev="影像系统：光影猎人900 高动态主摄 50MP（ƒ/1.44，23mm，OIS，QPD，7P）；120mm 徕卡潜望长焦 50MP（ƒ/2.5，OIS，30cm 微距）；115° 徕卡超广角 50MP（ƒ/2.2，14mm，AF）；前置 3200 万高清相机",
        battery="6100mAh（典型值） / 5960mAh（额定）", battery_ev="续航与充电：6100mAh(typ) / 5960mAh(min)，内置单电芯高能量密度电池",
        charging="90W 有线 + 50W 无线", charging_ev="续航与充电：90W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充；支持 MI FC 2.0 快充",
        weight="213g（普通版）/ 219g（亮银版）", weight_ev="外观尺寸：长 161.3mm、宽 75.3mm、厚 8.35mm（普通版）/ 8.73mm（亮银版）；重量 213g（普通版）/ 219g（亮银版）",
        storage=["12GB+256GB", "16GB+512GB", "16GB+1TB"],
        storage_ev="内存容量：运行内存 12GB/16GB LPDDR5X；机身存储 256GB/512GB/1TB UFS 4.0；16GB+1TB 最高可选",
        os="Xiaomi HyperOS 2",
        prices="12GB+256GB 5299 元、16GB+512GB 5799 元、16GB+1TB 6499 元（亮银版各 +200 元）",
        price_ev="IT之家 2024-10-29 发布报道：小米 15 Pro 12GB+256GB 5299 元、16GB+512GB 5799 元、16GB+1TB 6499 元（亮银版加 200 元），10 月 31 日 10 点开售；央广网等发布会报道同价。",
        price_srcs=["https://www.ithome.com/0/806/230.htm", "https://www.cnr.cn/tech/techph/20241030/t20241030_526958166.shtml"],
        specs=[["屏幕", "6.73 英寸 AMOLED 全等深微曲屏 · 3200×1440 · 最高 120Hz · 3200nits"],
               ["处理器", "骁龙8至尊版移动平台（台积电第二代 3nm，最高 4.32GHz）"],
               ["后置摄像头", "5000万 光影猎人 900 主摄（f/1.44，OIS）+ 5000万 120mm 潜望长焦（f/2.5，OIS）+ 5000万 115° 超广角"],
               ["前置摄像头", "3200万"],
               ["电池", "6100mAh(typ) / 5960mAh(min)"],
               ["充电", "90W 有线 / 50W 无线"],
               ["重量", "213g（普通版）/ 219g（亮银版）"],
               ["存储组合", "12GB+256GB / 16GB+512GB / 16GB+1TB（UFS 4.0）"],
               ["操作系统", "Xiaomi HyperOS 2"],
               ["其他", "3D 超声波指纹、IP68、USB 3.2 Gen2、龙晶玻璃 2.0"]],
    ),
]


def build(c: dict, old: dict | None = None) -> dict:
    url = su(c["slug"])
    fa = []

    def v(field, value, ev):
        fa.append({"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
                   "sourceUrl": url, "evidenceText": ev, "note": "已核（小米官网参数页原文，entry JS 提取）"})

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
               "evidenceText": c["price_ev"], "note": "发布会报道首发/首销价，≥2 家一致；非当前渠道价"})
    return {
        "id": c["id"], "brand": "Xiaomi", "name": c["name"], "year": int(c["launchMonth"][:4]),
        "type": (old or {}).get("type") or "全能旗舰", "market": "中国大陆正式销售",
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": " / ".join(c["storage"]), "os": c["os"], "priceCN": c["price"],
        "priceText": f"媒体口径首发价（{c['entry']} ¥{c['price']:,}）；小米官网参数页不列价格，取发布会报道首销/暑促价",
        "selling": f"{c['display'].split(' · ')[0]} · {c['chip'].split('（')[0]} · {c['battery'].split('（')[0]}",
        "bestFor": (old or {}).get("bestFor") or ["日常全能", "拍照视频"],
        "source": url, "sourceName": f"小米官网 {c['name']} 参数页",
        "verified": True, "launchMonth": c["launchMonth"], "launchDateDisplay": c["date_display"] + "（媒体口径）",
        "priceType": "press_reported_launch", "livePrice": None, "livePriceStatus": "not_connected",
        "livePriceCheckedAt": None, "storageOptions": c["storage"], "chinaOfficial": True,
        "dataNote": "硬件七项与容量组合取小米官网参数页（mishop-pc 参数页 entry JS 内联原文，渲染外层空白时改从官网静态资源提取）；"
                    "价格按发布会报道首发/首销价（媒体口径，≥2 家一致）；官网参数页不列日期，按豁免登记。",
        "announcementSource": c["price_srcs"][0], "priceSource": c["price_srcs"][0],
        "priceSourceName": "发布会报道（媒体口径，≥2 家一致）",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["entry"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified_press_price",
        "auditNotes": [
            f"{TODAY} 硬件七项+容量组合逐项对照小米官网参数页 {url}（外层空白，改取官网 mishop-pc entry JS 内联原文）",
            f"{TODAY} 首发价 {c['prices']}；证据：{c['price_ev']}",
            f"{TODAY} 官网参数页不列价格，首发价按媒体发布报道口径记 cross_checked_press_reports",
            f"{TODAY} 官网参数页不列发布/开售日期，登记豁免；展示日期写明媒体口径（{c['date_display']}）",
        ],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": url, "specSourceName": "小米官网参数页（mishop-pc entry JS 原文）",
        "specFieldCount": len(c["specs"]), "specCollectedAt": TODAY,
        "specs": [{"group": "官网参数（摘要）", "items": c["specs"]}], "fieldAudit": fa,
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "fieldExemptions": [{
            "field": "正式发布/开售日期",
            "reason": "小米官网参数页只列硬件规格，不含发布/开售日期字段，官网侧无日期原文可引；按可豁免字段登记并在展示处标注媒体口径。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
    }


# 库内旧重复条目：同一款机型早先以中关村在线/第三方参考价入库（未过审），
# 本批已用官网参数页+发布会价补齐同一台，旧 id 必须移除，否则同款出现两张卡、
# 推荐段参考池也会把"已过审机型"再列一遍（check_ux_p2 的「参考排序不会重复正式候选」）。
DROP_IDS = ("redmi-k100-pro", "xiaomi-17t")


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    for did in DROP_IDS:
        before = len(data)
        data = [p for p in data if p["id"] != did]
        if len(data) != before:
            print(f"[去重] 移除旧重复条目 {did}")
        for sub in ("data/detail", "_site/data/detail"):
            f = ROOT / sub / f"{did}.json"
            if f.exists():
                f.unlink()
                print(f"[去重] 删除旧详情 {sub}/{did}.json")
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
