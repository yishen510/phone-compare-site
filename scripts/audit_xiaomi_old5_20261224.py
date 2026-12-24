# -*- coding: utf-8 -*-
"""小米 / Redmi 5 台（老机型）按官网参数页逐项核 + 发布会报道价（2026-12-24）。
对象：xia-13 / xia-13p / redmi-k70-pro / redmi-k70 / redmi-k60-pro
来源：小米官网参数页（Edge 渲染落盘：_jst/tmp/mi5/mi-*.txt）+ 发布会媒体报价（2 家一致）。
"""
from __future__ import annotations

import gzip
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TMP = ROOT / "_jst" / "tmp" / "mi5"
TODAY = "2026-12-24"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"

IT13 = "https://www.ithome.com/0/660/339.htm"
IT13P = "https://www.ithome.com/0/660/343.htm"
CNMO13 = "https://m.cnmo.com/internet/tech/745568.html"
IT13SELL = "https://www.ithome.com/0/660/374.htm"
ITK70P = "https://m.ithome.com/html/735941.htm"
ITK70 = "https://m.ithome.com/html/735998.htm"
CDK70 = "https://tech.chinadaily.com.cn/a/202311/30/WS65682408a310d5acd877108c.html"
CNMOK60 = "https://m.cnmo.com/internet/tech/746620.html"
ZOLK60 = "https://m.zol.com.cn/article/8097151.html"
ZOL13P = "https://detail.zol.com.cn/1428/1427190/param.shtml"

CASES = {
    "xia-13": {
        "slug": "mi-xia13",
        "url": "https://www.mi.com/xiaomi-13/specs",
        "display": "6.36 英寸 OLED 柔性直屏 · 2400×1080 · 最高 120Hz",
        "camera": "后置徕卡三摄：50MP 主摄（1/1.49″，f/1.8，HyperOIS）+ 10MP 长焦（75mm，f/2.0，OIS）+ 12MP 超广角（15mm，f/2.2）；前置 32MP",
        "battery": "4500mAh（典型值）/ 4400mAh（额定值）",
        "charging": "67W 有线秒充 / 50W 无线秒充 / 10W 无线反充",
        "weight": "189g（玻璃版）/ 185g（科技纳米皮版）",
        "chip": "第二代骁龙 8 移动平台",
        "storage": "8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB",
        "storageOptions": ["8GB+128GB", "8GB+256GB", "12GB+256GB", "12GB+512GB"],
        "fields": {
            "屏幕": {"value": "6.36 英寸 OLED 柔性直屏，2400×1080，最高 120Hz，触控采样率最高 240Hz，峰值亮度 1900nit",
                     "ev": "官网参数页「屏幕显示」：尺寸 6.36 英寸专业旗舰屏；类型 OLED 柔性直屏；分辨率 2400 × 1080；显示帧率最高 120Hz；触控采样率最高 240Hz；峰值亮度 1900nit。",
                     "must": ["6.36″专业旗舰屏", "类型：OLED 柔性直屏", "分辨率：2400 x 1080", "显示帧率：最高 120Hz", "触控采样率：最高 240Hz", "峰值亮度：1900nit"]},
            "处理器": {"value": "第二代骁龙 8 移动平台",
                     "ev": "官网参数页「移动平台」：第二代骁龙®8移动平台；CPU 主频：八核处理器，最高主频可达 3.19GHz。",
                     "must": ["第二代骁龙®8移动平台", "八核处理器，最高主频可达3.19GHz"]},
            "影像": {"value": "后置徕卡三摄：5000 万像素主摄（1/1.49″，f/1.8，HyperOIS 光学防抖）+ 1000 万像素长焦（75mm，f/2.0，OIS）+ 1200 万像素超广角（15mm，f/2.2）；前置 3200 万像素（f/2.0）",
                    "ev": "官网参数页「影像系统」：徕卡主摄 54MP/50MP（total/effective）传感器、1/1.49 inch、f/1.8、HyperOIS 超级光学防抖；徕卡长焦 10MP 传感器、75mm 等效焦距、f/2.0、OIS 光学防抖；徕卡超广角 12MP 传感器、15mm 等效焦距、f/2.2；前置 3200 万像素高清镜头（f/2.0）。",
                    "must": ["徕卡主摄：54MP / 50MP", "1/1.49 inch", "f/1.8丨HyperOIS 超级光学防抖", "75mm等效焦距丨f/2.0丨OIS光学防抖", "15mm等效焦距丨f/2.2", "前置3200万像素高清镜头"]},
            "电池": {"value": "4500mAh（典型值）/ 4400mAh（额定值）",
                    "ev": "官网参数页「续航与充电」：4500mAh（typ）/ 4400mAh（min），内置单电芯高能量密度电池，不可拆卸。",
                    "must": ["4500mAh（typ） / 4400mAh（min）"]},
            "充电": {"value": "67W 有线秒充 / 50W 无线秒充 / 10W 无线反充",
                    "ev": "官网参数页「续航与充电」：67W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充 / 10W 无线反充。",
                    "must": ["67W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充 / 10W 无线反充"]},
            "重量": {"value": "189g（玻璃版）/ 185g（科技纳米皮版）",
                    "ev": "官网参数页「外观尺寸」：重量 189g（玻璃）丨 185g（科技纳米皮）。",
                    "must": ["重量：189g（玻璃）丨185g（科技纳米皮）"]},
            "容量组合": {"value": "8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB",
                     "ev": "官网参数页「内存容量」：运行内存 8GB / 12GB；机身存储 128GB / 256GB / 512GB；发布会价格报道列 8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB 四档。",
                     "must": ["运行内存：8GB / 12GB", "机身存储：128GB / 256GB / 512GB"]},
        },
        "price": {"value": "¥3,999（8GB+128GB，起售）",
                  "srcs": [IT13, CNMO13],
                  "ev": "IT之家 2022-12-11 发布会稿：小米 13 售价 8GB+128GB 3999 元、8GB+256GB 4299 元、12GB+256GB 4599 元、12GB+512GB 4999 元；手机中国同日稿同价目表并注 12 月 14 日开售。",
                  "checks": {IT13: ["3999", "4299", "4599", "4999"], CNMO13: ["3999", "4299", "4599", "4999", "12月14日"]}},
        "priceText": "媒体口径首发价：8GB+128GB 3999 元起（官网规格页不列价格）",
        "priceSourceName": "IT之家 / 手机中国发布会报道（媒体口径，两家一致）",
        "date_value": "2022 年 12 月 11 日发布、12 月 14 日开售（媒体口径）",
        "date_url": IT13SELL,
        "date_ev": "官网参数页不列发布/开售日期；IT之家 2022-12-12 稿：小米 13 / 13 Pro 将于 12 月 14 日正式开卖（媒体口径）。",
        "exempt_reason": "小米官网参数页只列规格、不列发布/开售日期；2022-12-11 发布、12 月 14 日开售仅有发布会/媒体口径与第三方参数站记录，官网侧无原文可引，按可豁免字段登记并在展示处标注媒体口径。",
    },
    "xia-13p": {
        "slug": "mi-xia13p",
        "url": "https://www.mi.com/xiaomi-13-pro/specs",
        "display": "6.73 英寸 OLED 双曲柔性屏 · 3200×1440 · 最高 120Hz",
        "camera": "后置徕卡三摄：50MP 主摄（1 英寸 IMX989，f/1.9，HyperOIS）+ 50MP 75mm 浮动长焦（f/2.0）+ 50MP 超广角（115°，f/2.2）；前置 32MP",
        "battery": "4820mAh（典型值）/ 4700mAh（额定值）",
        "charging": "120W 有线秒充 / 50W 无线秒充 / 10W 无线反充",
        "weight": "229g（陶瓷版）/ 210g（科技纳米皮版）",
        "chip": "第二代骁龙 8 移动平台",
        "storage": "8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB",
        "storageOptions": ["8GB+128GB", "8GB+256GB", "12GB+256GB", "12GB+512GB"],
        "fields": {
            "屏幕": {"value": "6.73 英寸 OLED 双曲柔性屏，3200×1440，最高 120Hz，触控采样率 240Hz，LTPO，峰值亮度 1900nit",
                     "ev": "官网参数页「屏幕显示」：6.73 英寸 2K 超视感屏；类型 OLED 双曲柔性屏；分辨率 3200 × 1440；显示帧率最高 120Hz；触控采样率最高 240Hz；LTPO；峰值亮度 1900nit。",
                     "must": ["6.73 英寸 2K 超视感屏", "类型：OLED 双曲柔性屏", "分辨率： 3200 x 1440", "显示帧率：最高 120Hz", "触控采样率：最高 240Hz", "峰值亮度：1900nit", "LTPO"]},
            "处理器": {"value": "第二代骁龙 8 移动平台",
                     "ev": "官网参数页「移动平台」：第二代骁龙®8移动平台；SoC 工艺：台积电 4nm 工艺制程；CPU 主频：八核处理器，最高主频可达 3.19GHz。",
                     "must": ["第二代骁龙®8移动平台", "台积电 4nm 工艺制程", "最高主频可达：3.19GHz"]},
            "影像": {"value": "后置徕卡三摄：5000 万像素主摄（1 英寸 IMX989，f/1.9，HyperOIS 光学防抖）+ 5000 万像素 75mm 浮动长焦（f/2.0）+ 5000 万像素超广角（115°，f/2.2）；前置 3200 万像素",
                    "ev": "官网参数页「影像系统」：1 英寸大底专业主摄 50MP、Sony's IMX989、f/1.9 光圈、等效 23mm 焦距、HyperOIS 超级光学防抖；徕卡 75mm 浮动长焦 50MP、f/2 光圈、等效 75mm 焦距；徕卡超广角 50MP、f/2.2 光圈、等效 14mm 焦距、115° 超广视角；前置 3200 万高清相机。",
                    "must": ["1 英寸大底专业主摄：50MP", "Sony's IMX989", "f/1.9 光圈", "徕卡 75mm 浮动长焦：50MP", "f/2 光圈", "徕卡超广角：50MP", "f/2.2 光圈", "115° 超广视角", "前置 3200 万高清相机"]},
            "电池": {"value": "4820mAh（典型值）/ 4700mAh（额定值）",
                    "ev": "官网参数页「续航与充电」：4820mAh(typ) / 4700mAh(min)，内置单电芯高能量密度电池，不可拆卸。",
                    "must": ["4820mAh(typ) / 4700mAh(min)"]},
            "充电": {"value": "120W 有线秒充 / 50W 无线秒充 / 10W 无线反充",
                    "ev": "官网参数页「续航与充电」：120W 小米澎湃有线秒充 / 50W Pro 小米澎湃无线秒充 / 10W 无线反充。",
                    "must": ["120W 小米澎湃有线秒充 / 50W Pro 小米澎湃无线秒充 / 10W 无线反充"]},
            "重量": {"value": "229g（陶瓷版）/ 210g（科技纳米皮版）",
                    "ev": "官网参数页「外观尺寸」：重量 229g（陶瓷）丨 210g（科技纳米皮）。",
                    "must": ["重量：229g（陶瓷）丨 210g（科技纳米皮）"]},
            "容量组合": {"value": "8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB",
                     "ev": "官网参数页「内存容量」：运行内存 8GB / 12GB；机身存储 128GB / 256GB / 512GB；发布会价格报道列 8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB 四档。",
                     "must": ["运行内存：8GB / 12GB", "机身存储：128GB / 256GB / 512GB"]},
        },
        "price": {"value": "¥4,999（8GB+128GB，起售）",
                  "srcs": [IT13P, CNMO13],
                  "ev": "IT之家 2022-12-11 发布会稿：小米 13 Pro 售价 8GB+128GB 4999 元、8GB+256GB 5399 元、12GB+256GB 5799 元、12GB+512GB 6299 元；手机中国同日稿同价目表。",
                  "checks": {IT13P: ["4999", "5399", "5799", "6299"], CNMO13: ["4999", "5399", "5799", "6299"]}},
        "priceText": "媒体口径首发价：8GB+128GB 4999 元起（官网规格页不列价格）",
        "priceSourceName": "IT之家 / 手机中国发布会报道（媒体口径，两家一致）",
        "date_value": "2022 年 12 月 11 日发布、12 月 14 日开售（媒体口径）",
        "date_url": IT13SELL,
        "date_ev": "官网参数页不列发布/开售日期；IT之家 2022-12-12 稿：小米 13 / 13 Pro 将于 12 月 14 日正式开卖（媒体口径）。",
        "exempt_reason": "小米官网参数页只列规格、不列发布/开售日期；2022-12-11 发布、12 月 14 日开售仅有发布会/媒体口径与第三方参数站记录，官网侧无原文可引，按可豁免字段登记并在展示处标注媒体口径。",
    },
    "redmi-k70-pro": {
        "slug": "mi-k70pro",
        "url": "https://www.mi.com/redmi-k70-pro/specs",
        "display": "6.67 英寸 2K OLED 直屏 · 3200×1440 · 最高 120Hz",
        "camera": "后置 50MP 主摄（光影猎人 800，1/1.55″，F1.6，OIS）+ 50MP 2X 人像 + 12MP 超广角；前置 16MP",
        "battery": "5000mAh（典型值）",
        "charging": "120W 有线快充",
        "weight": "209g / 211g（K70 Pro 兰博基尼汽车 SQUADRA CORSE）",
        "chip": "第三代骁龙 8 移动平台",
        "storage": "12GB+256GB / 16GB+256GB / 16GB+512GB / 24GB+1TB",
        "storageOptions": ["12GB+256GB", "16GB+256GB", "16GB+512GB", "24GB+1TB"],
        "fields": {
            "屏幕": {"value": "6.67 英寸 2K OLED 直屏，3200×1440，最高 120Hz，触控采样率最高 2160Hz，峰值亮度 4000nit，3840Hz 高频 PWM 调光",
                     "ev": "官网参数页「屏幕与指纹」：尺寸 6.67 英寸；分辨率 3200*1440；显示帧率最高 120Hz；触控采样率最高 2160Hz；峰值亮度 4000nit；超高频 PWM 调光最高 3840Hz。",
                     "must": ["尺寸：6.67 英寸", "分辨率：3200*1440", "显示帧率：最高 120Hz", "触控采样率：最高 2160Hz*", "峰值亮度：4000nit", "超高频 PWM 调光：最高 3840Hz"]},
            "处理器": {"value": "第三代骁龙 8 移动平台",
                     "ev": "官网参数页「处理器」：第三代骁龙®8 移动平台；台积电 4nm 工艺制程；CPU 八核处理器，最高主频 3.3GHz。",
                     "must": ["第三代骁龙®8 移动平台", "台积电 4nm 工艺制程", "最高主频 3.3GHz"]},
            "影像": {"value": "后置 5000 万像素主摄（光影猎人 800，1/1.55″，F1.6，OIS 光学防抖）+ 5000 万像素 2X 人像镜头 + 1200 万像素超广角；前置 1600 万像素",
                    "ev": "官网参数页「影像系统」：5000 万像素超清主摄 光影猎人™ 800 传感器、1/1.55\" 大底、F1.6 大光圈、OIS 光学防抖；5000 万像素 2X 人像镜头；1200 万像素超广角镜头；前置 1600 万像素高清人像相机。",
                    "must": ["5000万像素 超清主摄 光影猎人™ 800 传感器", "F1.6 大光圈", "OIS 光学防抖", "5000万像素 2X 人像镜头", "1200万像素 超广角镜头", "前置 1600万像素高清人像相机"]},
            "电池": {"value": "5000mAh（典型值）",
                    "ev": "官网参数页「充电与电池」：5000mAh（typ），内置锂离子聚合物电池，不可拆卸。",
                    "must": ["5000mAh（typ）"]},
            "充电": {"value": "120W 有线快充",
                    "ev": "官网参数页「充电与电池」：120W 有线快充；标配 120W 充电器，兼容 PD 充电协议。",
                    "must": ["120W 有线快充", "标配 120W 充电器"]},
            "重量": {"value": "209g / 211g（K70 Pro 兰博基尼汽车 SQUADRA CORSE）",
                    "ev": "官网参数页「外观尺寸」：重量 209g；重量 211g（K70 Pro 兰博基尼汽车 SQUADRA CORSE）。",
                    "must": ["重量：209g", "重量：211g"]},
            "容量组合": {"value": "12GB+256GB / 16GB+256GB / 16GB+512GB / 24GB+1TB",
                     "ev": "官网参数页「内存与容量」：内存 12GB / 16GB / 24GB；存储 256GB / 512GB / 1TB；发布会价目列 12GB+256GB / 16GB+256GB / 16GB+512GB / 24GB+1TB 四档。",
                     "must": ["内存: 12GB / 16GB / 24GB", "存储：256GB / 512GB / 1TB"]},
        },
        "price": {"value": "¥3,299（12GB+256GB，起售）",
                  "srcs": [ITK70P, CDK70],
                  "ev": "IT之家 2023-11-29 发布会稿：Redmi K70 Pro 12GB+256GB 3299 元、16GB+256GB 3599 元、16GB+512GB 3899 元、24GB+1TB 4399 元；中国日报网 2023-11-30：K70 Pro 定价 3299 元起，12 月 1 日全平台首销。",
                  "checks": {ITK70P: ["3299", "3599", "3899", "4399"], CDK70: ["3299"]}},
        "priceText": "媒体口径首发价：12GB+256GB 3299 元起（官网规格页不列价格）",
        "priceSourceName": "IT之家 / 中国日报网发布会报道（媒体口径，两家一致）",
        "date_value": "2023 年 11 月 29 日发布、12 月 1 日首销（媒体口径）",
        "date_url": CDK70,
        "date_ev": "官网参数页不列发布/开售日期；中国日报网 2023-11-30 报道：Redmi K70 Pro、K70 将于 12 月 1 日全平台首销（媒体口径）。",
        "exempt_reason": "小米官网参数页只列规格、不列发布/开售日期；2023-11-29 发布、12 月 1 日首销仅有发布会/媒体口径与第三方参数站记录，官网侧无原文可引，按可豁免字段登记并在展示处标注媒体口径。",
    },
    "redmi-k70": {
        "slug": "mi-k70",
        "url": "https://www.mi.com/redmi-k70/specs",
        "display": "6.67 英寸 2K OLED 直屏 · 3200×1440 · 最高 120Hz",
        "camera": "后置 50MP 主摄（光影猎人 800，1/1.55″，F1.6，OIS）+ 8MP 超广角 + 2MP 微距；前置 16MP",
        "battery": "5000mAh（典型值）",
        "charging": "120W 有线快充",
        "weight": "209g",
        "chip": "第二代骁龙 8 移动平台",
        "storage": "12GB+256GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
        "storageOptions": ["12GB+256GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        "fields": {
            "屏幕": {"value": "6.67 英寸 2K OLED 直屏，3200×1440，最高 120Hz，触控采样率最高 2160Hz，峰值亮度 4000nit，3840Hz 高频 PWM 调光",
                     "ev": "官网参数页「屏幕与指纹」：尺寸 6.67 英寸；分辨率 3200*1440；显示帧率最高 120Hz；瞬时触控采样率最高 2160Hz；峰值亮度 4000nit；超高频 PWM 调光最高 3840Hz。",
                     "must": ["尺寸：6.67 英寸", "分辨率：3200*1440", "显示帧率：最高 120Hz", "瞬时触控采样率：最高 2160Hz*", "峰值亮度：4000nit*", "超高频 PWM 调光：最高 3840Hz"]},
            "处理器": {"value": "第二代骁龙 8 移动平台",
                     "ev": "官网参数页「处理器」：第二代骁龙® 8 移动平台；台积电 4nm 工艺制程；CPU 八核处理器，最高主频 3.19GHz。",
                     "must": ["第二代骁龙® 8 移动平台", "台积电 4nm 工艺制程", "最高主频 3.19GHz"]},
            "影像": {"value": "后置 5000 万像素主摄（光影猎人 800，1/1.55″，F1.6，OIS 光学防抖）+ 800 万像素超广角镜头 + 200 万像素微距镜头；前置 1600 万像素",
                    "ev": "官网参数页「影像系统」：5000 万像素超清主摄 光影猎人™800 传感器、1/1.55'' 大底、F1.6 大光圈、OIS 光学防抖；800 万像素超广角镜头；200 万像素微距镜头；前置 1600 万像素高清人像相机。",
                    "must": ["5000万像素 超清主摄 光影猎人™800 传感器", "F1.6 大光圈", "OIS 光学防抖", "800万像素 超广角镜头", "200万像素 微距镜头", "前置 1600 万像素高清人像相机"]},
            "电池": {"value": "5000mAh（典型值）",
                    "ev": "官网参数页「充电与电池」：5000mAh（typ），内置锂离子聚合物电池，不可拆卸。",
                    "must": ["5000mAh（typ）"]},
            "充电": {"value": "120W 有线快充",
                    "ev": "官网参数页「充电与电池」：120W 有线快充；标配 120W 充电器，兼容 PD 充电协议。",
                    "must": ["120W 有线快充", "标配 120W 充电器"]},
            "重量": {"value": "209g",
                    "ev": "官网参数页「外观尺寸」：重量 209g。",
                    "must": ["重量：209g"]},
            "容量组合": {"value": "12GB+256GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                     "ev": "官网参数页「内存容量」：内存 12GB / 16GB；存储 256GB / 512GB / 1TB；发布会价目列 12GB+256GB / 16GB+256GB / 16GB+512GB / 16GB+1TB 四档。",
                     "must": ["内存：12GB / 16GB", "存储：256GB / 512GB / 1TB"]},
        },
        "price": {"value": "¥2,499（12GB+256GB，起售）",
                  "srcs": [ITK70, CDK70],
                  "ev": "IT之家 2023-11-30 发布会汇总：Redmi K70 12GB+256GB 2499 元、16GB+256GB 2699 元、16GB+512GB 2999 元、16GB+1TB 3399 元；中国日报网 2023-11-30：K70 定价 2499 元起。",
                  "checks": {ITK70: ["2499", "2699", "2999", "3399"], CDK70: ["2499"]}},
        "priceText": "媒体口径首发价：12GB+256GB 2499 元起（官网规格页不列价格）",
        "priceSourceName": "IT之家 / 中国日报网发布会报道（媒体口径，两家一致）",
        "date_value": "2023 年 11 月 29 日发布、12 月 1 日首销（媒体口径）",
        "date_url": CDK70,
        "date_ev": "官网参数页不列发布/开售日期；中国日报网 2023-11-30 报道：Redmi K70 Pro、K70 将于 12 月 1 日全平台首销（媒体口径）。",
        "exempt_reason": "小米官网参数页只列规格、不列发布/开售日期；2023-11-29 发布、12 月 1 日首销仅有发布会/媒体口径与第三方参数站记录，官网侧无原文可引，按可豁免字段登记并在展示处标注媒体口径。",
    },
    "redmi-k60-pro": {
        "slug": "mi-k60pro",
        "url": "https://www.mi.com/redmi-k60-pro/specs",
        "display": "6.67 英寸 2K OLED 直屏 · 3200×1440 · 最高 120Hz",
        "camera": "后置 50MP 主摄（索尼 IMX800，1/1.49″，f/1.88，OIS）+ 8MP 超广角（118°）+ 2MP 微距；前置 16MP",
        "battery": "5000mAh（典型值）",
        "charging": "120W 有线快充 / 30W 无线秒充",
        "weight": "205g（标准版）/ 201g（K60 冠军版）",
        "chip": "第二代骁龙 8 移动平台",
        "storage": "8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB / 16GB+512GB",
        "storageOptions": ["8GB+128GB", "8GB+256GB", "12GB+256GB", "12GB+512GB", "16GB+512GB"],
        "fields": {
            "屏幕": {"value": "6.67 英寸 2K OLED 直屏，3200×1440，最高 120Hz，触控采样率最高 480Hz，峰值亮度 1400nit，1920Hz 高频 PWM 调光",
                     "ev": "官网参数页「屏幕显示」：尺寸 6.67 英寸；分辨率 3200*1440；显示帧率最高 120Hz；触控采样率最高 480Hz；峰值亮度 1400nit；1920Hz 高频 PWM 调光。",
                     "must": ["尺寸：6.67 英寸", "分辨率：3200*1440", "显示帧率：最高 120Hz", "触控采样率：最高 480Hz", "峰值亮度：1400nit", "1920Hz 高频 PWM 调光"]},
            "处理器": {"value": "第二代骁龙 8 移动平台",
                     "ev": "官网参数页「移动平台」：第二代骁龙 8；工艺制程：台积电 4nm；CPU 八核处理器，最高主频 3.19GHz。",
                     "must": ["第二代骁龙 8", "台积电 4nm", "最高主频 3.19GHz"]},
            "影像": {"value": "后置 5000 万像素主摄（索尼 IMX800，1/1.49″，f/1.88，OIS 光学防抖）+ 800 万像素超广角镜头（118° FOV）+ 200 万像素微距镜头；前置 1600 万像素",
                    "ev": "官网参数页「影像系统」：索尼主摄 54MP/50MP（total/effective）传感器、OIS 光学防抖、1/1.49″ 感光元件、f/1.88 光圈；800 万像素超广角镜头 118° FOV；200 万像素微距镜头；前置 1600 万像素高清人像相机。",
                    "must": ["索尼主摄：54MP/50MP（total/effective）传感器｜OIS 光学防抖｜1/1.49″感光元件", "f/1.88 光圈", "800万像素 超广角镜头：118° FOV", "200万像素 微距镜头", "前置 1600万 像素高清人像相机"]},
            "电池": {"value": "5000mAh（典型值）",
                    "ev": "官网参数页「续航充电」：5000mAh（typ），内置锂离子聚合物电池，不可拆卸。",
                    "must": ["5000mAh（typ）"]},
            "充电": {"value": "120W 有线快充 / 30W 无线秒充",
                    "ev": "官网参数页「续航充电」：120W 有线快充；标配 120W 充电器；30W 无线秒充。",
                    "must": ["120W 有线快充", "标配 120W 充电器", "30W 无线秒充"]},
            "重量": {"value": "205g（标准版）/ 201g（K60 冠军版）",
                    "ev": "官网参数页「外观与尺寸」：重量 205g；K60 冠军版厚度 8.87mm，重量 201g。",
                    "must": ["重量：205g*", "K60 冠军版厚度为 8.87mm，重量为 201g"]},
            "容量组合": {"value": "8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB / 16GB+512GB",
                     "ev": "官网参数页「内存容量」：内存 8GB / 12GB / 16GB；存储 128GB / 256GB / 512GB；发布会价目列 8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB / 16GB+512GB 五档。",
                     "must": ["内存：8GB / 12GB / 16GB", "存储：128GB / 256GB / 512GB"]},
        },
        "price": {"value": "¥3,299（8GB+128GB，起售）",
                  "srcs": [CNMOK60, ZOLK60],
                  "ev": "手机中国 2022-12-27 发布会价格汇总：Redmi K60 Pro 8GB+128GB 3299 元、8GB+256GB 3599 元、12GB+256GB 3899 元、12GB+512GB 4299 元、16GB+512GB 4599 元；中关村在线同日稿同价目表。",
                  "checks": {CNMOK60: ["3299", "3599", "3899", "4299", "4599"], ZOLK60: ["3299", "3599", "3899", "4299", "4599"]}},
        "priceText": "媒体口径首发价：8GB+128GB 3299 元起（官网规格页不列价格）",
        "priceSourceName": "手机中国 / 中关村在线发布会报道（媒体口径，两家一致）",
        "date_value": "2022 年 12 月 27 日发布、12 月 31 日开售（媒体口径）",
        "date_url": "https://detail.zol.com.cn/1433/1432138/param.shtml",
        "date_ev": "官网参数页不列发布/开售日期；中关村在线参数页上市日期：2022年12月31日（第三方参数站，仅作媒体口径展示）。",
        "exempt_reason": "小米官网参数页只列规格、不列发布/开售日期；2022-12-27 发布、12 月 31 日开售仅有发布会/媒体口径与第三方参数站记录，官网侧无原文可引，按可豁免字段登记并在展示处标注媒体口径。",
    },
}


def fetch_text(u: str) -> str:
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"})
    r = urllib.request.urlopen(req, timeout=30)
    b = r.read()
    if b[:2] == b"\x1f\x8b":
        b = gzip.decompress(b)
    for enc in ("utf-8", "gbk"):
        try:
            return b.decode(enc)
        except Exception:
            pass
    return b.decode("utf-8", "ignore")


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def main() -> int:
    # 1) 校验官方参数页渲染快照包含全部关键片段
    snap = {}
    for cid, c in CASES.items():
        f = TMP / (c["slug"] + ".txt")
        if not f.exists():
            print("[中止] 缺少渲染快照", f)
            return 1
        t = f.read_text(encoding="utf-8")
        snap[cid] = re.sub(r"\s+", " ", t)
        for fname, spec in c["fields"].items():
            for frag in spec["must"]:
                if frag not in snap[cid]:
                    print(f"[中止] {cid} {fname} 快照片段未命中：{frag}")
                    return 1
        print(f"[核对] {cid} 官网参数页快照 7 项片段全部命中")

    # 2) 校验媒体价格页仍含所引价位
    ptext = {}
    for cid, c in CASES.items():
        for u, nums in c["price"]["checks"].items():
            if u not in ptext:
                ptext[u] = norm(fetch_text(u))
            for n in nums:
                if n not in ptext[u]:
                    print(f"[中止] {u} 未含价位 {n}")
                    return 1
            print(f"[核对] {u} 价位命中：{','.join(nums)}")

    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p.get("id"): i for i, p in enumerate(data)}
    for cid, c in CASES.items():
        if cid not in idx:
            print("[中止] 找不到记录", cid)
            return 1
        p = data[idx[cid]]
        for k in ("display", "camera", "battery", "charging", "weight", "chip", "storage"):
            p[k] = c[k]
        p["storageOptions"] = list(c["storageOptions"])

        fa = p.get("fieldAudit") or []
        by = {f.get("field"): f for f in fa}
        for fname, spec in c["fields"].items():
            row = by.get(fname)
            if row is None:
                row = {"field": fname}
                fa.append(row)
                by[fname] = row
            row.clear()
            row.update({
                "field": fname,
                "value": spec["value"], "valueAtAudit": spec["value"],
                "status": VERIFIED, "sourceUrl": c["url"],
                "evidenceText": spec["ev"], "note": "已核（小米官网参数页原文）",
            })
        # 日期：官网不列，登记豁免
        drow = by.get("正式发布/开售日期")
        if drow is None:
            drow = {"field": "正式发布/开售日期"}
            fa.append(drow)
            by["正式发布/开售日期"] = drow
        drow.clear()
        drow.update({
            "field": "正式发布/开售日期",
            "value": c["date_value"], "valueAtAudit": c["date_value"],
            "status": UNVERIFIED, "sourceUrl": c["date_url"],
            "evidenceText": c["date_ev"],
            "note": "官网参数页无日期，按豁免处理；展示标注媒体口径",
        })
        # 价格：媒体口径（≥2 家一致）
        prow = by.get("官方首发起售价")
        if prow is None:
            prow = {"field": "官方首发起售价"}
            fa.append(prow)
            by["官方首发起售价"] = prow
        pr = c["price"]
        prow.clear()
        prow.update({
            "field": "官方首发起售价",
            "value": pr["value"], "valueAtAudit": pr["value"],
            "status": PRESS, "sourceUrls": list(pr["srcs"]),
            "evidenceText": pr["ev"], "note": "媒体口径首发价（两家来源一致）",
        })
        p["fieldAudit"] = fa

        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期",
            "reason": c["exempt_reason"],
            "decidedAt": TODAY,
            "decidedBy": "审计",
        }]
        p["priceCN"] = int(re.sub(r"[^\d]", "", pr["value"].split("（")[0]))
        p["priceType"] = "press_reported_launch"
        p["priceText"] = c["priceText"]
        p["priceSource"] = pr["srcs"][0]
        p["priceSourceName"] = c["priceSourceName"]
        p["priceAuditStatus"] = "verified"
        p["launchDateDisplay"] = c["date_value"]
        p["launchMonth"] = c["date_value"][:7].replace(" ", "")[:7]
        # launchMonth 应形如 2022-12
        mm = re.match(r"(\d{4}) 年 (\d{1,2}) 月", c["date_value"])
        p["launchMonth"] = f"{mm.group(1)}-{int(mm.group(2)):02d}"
        p["source"] = c["url"]
        p["sourceName"] = "小米官网参数页"

        verified_n = sum(1 for f in fa if f.get("status") == VERIFIED)
        press_n = sum(1 for f in fa if f.get("status") == PRESS)
        exempt_n = len(p["fieldExemptions"])
        if not (verified_n == 7 and exempt_n == 1 and press_n == 1):
            print(f"[中止] {cid} 计数不符 verified={verified_n} exempt={exempt_n} press={press_n}")
            return 1
        p["auditStatus"] = "verified_press_price"
        p["verified"] = True
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["parameterAuditStatus"] = "verified"

        notes = [n for n in (p.get("auditNotes") or []) if not str(n).startswith(f"{TODAY} 官网逐项核")]
        notes.append(
            f"{TODAY} 官网逐项核：屏幕/处理器/影像/电池/充电/重量/容量组合按小米官网参数页 {c['url']} 逐字核对并改为 "
            "verified_official_page_reviewed；发布/开售日期官网不列，按豁免登记并标注媒体口径；"
            f"首发价按发布会两家媒体一致口径记 cross_checked_press_reports（{pr['srcs'][0]} + {pr['srcs'][1]}）。"
            "九字段=7 已核 + 1 豁免 + 1 媒体价，auditStatus=verified_press_price，开放排名/推荐。"
        )
        p["auditNotes"] = notes
        print(f"[过审] {cid:16s} {p['name']:12s} ¥{p['priceCN']} 已核{verified_n}/9 处理器={by['处理器']['status']}")

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次终审 {len(CASES)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
