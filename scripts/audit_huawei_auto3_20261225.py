#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""华为 3 台自动发现机型终审（2026-12-25 第二批）：
HUAWEI Mate 90 Pro Max 典藏版 / HUAWEI Mate X8 典藏版 / HUAWEI Mate 80 Pro Max 风驰版。

取证口径（全部厂商自有域名）：
- Mate 90 Pro Max 典藏版：
    规格页 https://consumer.huawei.com/cn/phones/mate90-pro-max/specs/（含典藏版独立段）
    购买指引 https://consumer.huawei.com/cn/support/content/zh-cn16119533/（首发价格表）
- Mate X8 典藏版：
    规格页 https://consumer.huawei.com/cn/phones/mate-x8/specs/（含典藏版独立段）
    购买指引 https://consumer.huawei.com/cn/support/content/zh-cn16126004/（首发价格/开售时间表）
- Mate 80 Pro Max 风驰版：
    规格页 https://consumer.huawei.com/cn/phones/mate80-pro-max-fengchiban/specs/
    发布会页 https://consumer.huawei.com/cn/press/events/2026/huawei-all-scenario-new-product-spring-launch-event/
    （releaseDate 2026.03.23 + 产品卡 price=9499）

运行：python scripts/audit_huawei_auto3_20261225.py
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
DETAIL = ROOT / "data" / "detail"
TODAY = "2026-12-25"
VERIFIED = "verified_official_page_reviewed"

M90_SPEC = "https://consumer.huawei.com/cn/phones/mate90-pro-max/specs/"
M90_BUY = "https://consumer.huawei.com/cn/support/content/zh-cn16119533/"
X8_SPEC = "https://consumer.huawei.com/cn/phones/mate-x8/specs/"
X8_BUY = "https://consumer.huawei.com/cn/support/content/zh-cn16126004/"
FC_SPEC = "https://consumer.huawei.com/cn/phones/mate80-pro-max-fengchiban/specs/"
FC_EVENT = "https://consumer.huawei.com/cn/press/events/2026/huawei-all-scenario-new-product-spring-launch-event/"

CASES = [
    {
        "id": "auto-huawei-2179099",
        "name": "HUAWEI Mate 90 Pro Max 典藏版",
        "type": "全能旗舰",
        "selling": "Mate 90 Pro Max 典藏版（麒麟9050 Pro + 16GB RAM + 玄武昆仑玻璃 + 2 亿像素长焦）",
        "bestFor": ["拍照视频", "日常全能"],
        "glass": "玄武昆仑玻璃",
        "specsUrl": M90_SPEC,
        "extraUrl": M90_BUY,
        "extraKind": "support",
        "display": "6.9 英寸双层 OLED · 2848 × 1320 · 1-120Hz LTPO",
        "chip": "麒麟9050 Pro",
        "camera": "后置 5000 万像素超高动态（F1.4-F4.0，OIS，RYYB）+ 4000 万像素超广角（F2.2，RYYB）+ 超大底 2 亿像素长焦（F2.6，OIS，RYYB）+ 第三代红枫原色摄像头；前置 1300 万像素超广角（F2.0，AF）+ 3D 深感摄像头",
        "battery": "6800mAh（典型值）/ 6615mAh（额定容量）",
        "charging": "100W 有线超级快充 / 50W 无线超级快充",
        "weight": "约 235g（典藏版，含电池）",
        "storage": "16GB+512GB / 16GB+1TB",
        "storageOptions": ["16GB+512GB", "16GB+1TB"],
        "os": "HarmonyOS 7.0",
        "dimensions": "164.5 × 78.7 × 8.15 mm",
        "price": 10999,
        "priceValue": "¥10,999（16GB+512GB）",
        "priceAtAudit": "¥10,999",
        "priceSourceName": "华为官方支持·Mate 90 系列购买指引（首发价格表）",
        "launchMonth": "2026-10",
        "dateDisplay": "2026年10月1日 12:08 开售（官网购买指引）",
        "dateAtAudit": "2026年10月1日12:08",
        "extraLabel": "购买指引",
        "fields": {
            "屏幕": {
                "anchor": "HUAWEI Mate 90 Pro Max 典藏版 尺寸 6.9 英寸", "len": 280,
                "must": ["尺寸 6.9 英寸", "10.7 亿色，BT.2020 超广色域", "双层 OLED，支持 1-120 Hz LTPO 自适应刷新率，1440 Hz 高频 PWM 调光，300 Hz 触控采样率", "FHD+ 2848 × 1320 像素", "玻璃类型 玄武昆仑玻璃"],
            },
            "处理器": {
                "anchor": "HUAWEI Mate 90 Pro Max 典藏版 麒麟9050 Pro", "len": 60,
                "must": ["HUAWEI Mate 90 Pro Max 典藏版 麒麟9050 Pro", "HarmonyOS 7.0"],
            },
            "影像": {
                "parts": [
                    {"anchor": "后置摄像头 后置摄像头 5000 万像素超高动态摄像头", "len": 240,
                     "must": ["5000 万像素超高动态摄像头（F1.4-F4.0 光圈，OIS 光学防抖，RYYB 传感器）",
                              "4000 万像素超广角摄像头（F2.2 光圈，RYYB 传感器）",
                              "超大底 2 亿长焦摄像头（F2.6 光圈，OIS 光学防抖，长焦微距，RYYB 传感器）", "第三代红枫原色摄像头"]},
                    {"anchor": "前置摄像头 前置摄像头 1300 万像素超广角摄像头", "len": 100,
                     "must": ["1300 万像素超广角摄像头（F2.0 光圈，自动对焦）", "3D 深感摄像头"]},
                ],
            },
            "电池": {
                "anchor": "电池 6800 mAh（典型值）", "len": 70,
                "must": ["6800 mAh（典型值）", "电池额定容量为 6615 mAh"],
            },
            "充电": {
                "parts": [
                    {"anchor": "充电 有线充电 手机支持最大超级快充 100 W（20V/5A）", "len": 250,
                     "must": ["有线充电 手机支持最大超级快充 100 W（20V/5A）"]},
                    {"anchor": "无线充电 支持 50 W 华为无线超级快充", "len": 60,
                     "must": ["无线充电 支持 50 W 华为无线超级快充"]},
                ],
            },
            "重量": {
                "anchor": "HUAWEI Mate 90 Pro Max 典藏版：约 235 g", "len": 55,
                "must": ["HUAWEI Mate 90 Pro Max 典藏版：约 235 g"],
            },
        },
        "combo": {
            "source": "spec",
            "anchor": "HUAWEI Mate 90 Pro Max 典藏版 运行内存（RAM） 16 GB RAM", "len": 100,
            "must": ["HUAWEI Mate 90 Pro Max 典藏版 运行内存（RAM） 16 GB RAM", "机身内存（ROM） 512 GB / 1 TB ROM"],
            "note": "已核（官网规格页典藏版独立存储段：16GB RAM + 512GB/1TB ROM）",
        },
        "date": {
            "anchor": "正式开售时间 首发价格（元）", "len": 220,
            "must": ["正式开售时间 首发价格（元）", "2026年10月1日12：08"],
        },
        "priceEv": {
            "anchor": "HUAWEI Mate 90 Pro Max 典藏版 HUAWEI Mate 90 Pro Max 典藏版 全网通版 16GB+512GB", "len": 260,
            "must": ["HUAWEI Mate 90 Pro Max 典藏版", "16GB+512GB", "10999元", "16GB+1TB", "12999元"],
        },
        "notes": [
            f"{TODAY} 自动发现转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合七项对照华为官网 Mate 90 Pro Max 规格页「典藏版」独立段（玄武昆仑玻璃、麒麟9050 Pro、16GB RAM、235g 均按典藏版段原文）",
            f"{TODAY} 日期与价格取华为官方支持页《Mate 90 系列购买指引》首发价格表：典藏版 16GB+512GB 10999 元、16GB+1TB 12999 元，正式开售 2026年10月1日12:08",
        ],
    },
    {
        "id": "auto-huawei-2183596",
        "name": "HUAWEI Mate X8 典藏版",
        "type": "折叠屏旗舰",
        "selling": "Mate X8 典藏版（麒麟9050 Pro + 16GB RAM + 玄武昆仑外屏 + 1/1.28\" 主摄）",
        "bestFor": ["大屏办公", "拍照视频", "日常全能"],
        "glass": "外屏玄武昆仑玻璃 / 内屏可折叠柔性屏 UTG",
        "specsUrl": X8_SPEC,
        "extraUrl": X8_BUY,
        "extraKind": "support",
        "display": "内屏 8.2 英寸 2424×2340 / 外屏 6.54 英寸 2444×1132 · 双 1-120Hz LTPO",
        "chip": "麒麟9050 Pro",
        "camera": "后置 5000 万像素超高动态（F1.49-F4.0 连续可变光圈，OIS，RYYB，1/1.28\"）+ 4000 万像素超广角（F2.2，RYYB）+ 5000 万像素潜望长焦（F2.2，OIS，RYYB）+ 第三代红枫原色摄像头；前置 800 万像素超广角（F2.4，内外屏）",
        "battery": "6200mAh（典型值）/ 6025mAh（额定容量）",
        "charging": "66W 有线超级快充 / 50W 无线超级快充",
        "weight": "约 239g（典藏版，含电池）",
        "storage": "16GB+512GB / 16GB+1TB / 16GB+2TB",
        "storageOptions": ["16GB+512GB", "16GB+1TB", "16GB+2TB"],
        "os": "HarmonyOS 7.0",
        "dimensions": "折叠态 156.9 × 77.3 × 8.95 mm；展开态 156.9 × 152 × 4.2 mm",
        "price": 15999,
        "priceValue": "¥15,999（16GB+512GB）",
        "priceAtAudit": "¥15,999",
        "priceSourceName": "华为官方支持·Mate X8 购买指引（首发价格表）",
        "launchMonth": "2026-11",
        "dateDisplay": "2026年11月24日发布，12月4日10:08开售（官网购买指引）",
        "dateAtAudit": "2026/11/24 14:30 / 2026/12/04 10:08",
        "extraLabel": "购买指引",
        "fields": {
            "屏幕": {
                "anchor": "HUAWEI Mate X8 典藏版 屏幕尺寸 内屏：8.2 英寸", "len": 470,
                "must": ["屏幕尺寸 内屏：8.2 英寸 外屏：6.54 英寸", "10.7 亿色，P3 广色域",
                         "内屏：可折叠柔性 OLED，支持 1-120 Hz LTPO 自适应刷新率，1440 Hz 高频 PWM 调光，最高 240 Hz 触控采样率",
                         "外屏：3D 四曲 双层 OLED，支持 1-120 Hz LTPO 自适应刷新率，1440 Hz 高频 PWM 调光，最高 300 Hz 触控采样率",
                         "内屏：2424 × 2340 像素 外屏：2444 × 1132 像素", "外屏：玄武昆仑玻璃"],
            },
            "处理器": {
                "anchor": "处理器 麒麟9050 Pro 操作系统 HarmonyOS 7.0", "len": 50,
                "must": ["处理器 麒麟9050 Pro 操作系统 HarmonyOS 7.0"],
            },
            "影像": {
                "parts": [
                    {"anchor": "HUAWEI Mate X8 典藏版 后置摄像头 5000 万像素超高动态范围摄像头", "len": 300,
                     "must": ["5000 万像素超高动态范围摄像头（F1.49-F4.0 连续可变光圈，OIS 光学防抖，RYYB 传感器，1/1.28\"）",
                              "4000 万像素超广角摄像头（F2.2 光圈，RYYB 传感器）",
                              "5000 万像素超大光圈潜望式长焦摄像头（F2.2 光圈，RYYB，OIS 光学防抖）", "第三代红枫原色摄像头"]},
                    {"anchor": "外屏：800 万像素超广角摄像头", "len": 85,
                     "must": ["外屏：800 万像素超广角摄像头（F2.4 光圈）", "内屏：800 万像素超广角摄像头（F2.4 光圈）"]},
                ],
            },
            "电池": {
                "anchor": "电池 6200 mAh（典型值）", "len": 70,
                "must": ["6200 mAh（典型值）", "电池额定容量为 6025 mAh"],
            },
            "充电": {
                "parts": [
                    {"anchor": "充电 无线充电 最大支持 50 W 华为无线超级快充", "len": 60,
                     "must": ["无线充电 最大支持 50 W 华为无线超级快充"]},
                    {"anchor": "有线充电 支持最大超级快充 66 W（11V/6A）", "len": 90,
                     "must": ["有线充电 支持最大超级快充 66 W（11V/6A）"]},
                ],
            },
            "重量": {
                "anchor": "重量 约 239 克（含电池）", "len": 45,
                "must": ["重量 约 239 克（含电池）"],
            },
        },
        "combo": {
            "source": "spec",
            "anchor": "存储 HUAWEI Mate X8 典藏版 16 GB RAM + 512 GB / 1 TB / 2 TB ROM", "len": 90,
            "must": ["存储 HUAWEI Mate X8 典藏版 16 GB RAM + 512 GB / 1 TB / 2 TB ROM"],
            "note": "已核（官网规格页典藏版独立存储段：16GB RAM + 512GB/1TB/2TB ROM）",
        },
        "date": {
            "anchor": "HUAWEI Mate X8 典藏版 HUAWEI Mate X8 典藏版 全网通版 16GB+512GB", "len": 260,
            "must": ["2026/11/24 14:30", "2026/12/04 10:08"],
        },
        "priceEv": {
            "anchor": "HUAWEI Mate X8 典藏版 HUAWEI Mate X8 典藏版 全网通版 16GB+512GB", "len": 260,
            "must": ["16GB+512GB", "15999", "16GB+1TB"],
        },
        "notes": [
            f"{TODAY} 自动发现转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合七项对照华为官网 Mate X8 规格页「典藏版」独立段（玄武昆仑外屏、1/1.28\" 主摄、麒麟9050 Pro、16GB RAM、239g 均按典藏版段原文）",
            f"{TODAY} 日期与价格取华为官方支持页《Mate X8 购买指引》首发价格表：典藏版 16GB+512GB 15999 元、16GB+1TB 16999 元、16GB+2TB 20999 元；16GB+512GB/1TB 于 2026年12月4日10:08 开售，16GB+2TB 于 12月20日10:08 开售",
        ],
    },
    {
        "id": "auto-huawei-2161458",
        "name": "HUAWEI Mate 80 Pro Max 风驰版",
        "type": "顶级全能旗舰",
        "selling": "Mate 80 Pro Max 风驰版（麒麟9030 Pro + 16GB RAM + 100W/80W + 6000mAh）",
        "bestFor": ["拍照视频", "大屏办公", "日常全能"],
        "glass": "第二代昆仑玻璃",
        "specsUrl": FC_SPEC,
        "extraUrl": FC_EVENT,
        "extraKind": "event",
        "display": "6.9 英寸双层 OLED · 2848 × 1320 · 1-120Hz LTPO",
        "chip": "麒麟9030 Pro",
        "camera": "后置 5000 万像素超高动态（F1.4-F4.0，OIS，RYYB）+ 4000 万像素超广角（F2.2，RYYB）+ 5000 万像素超聚光微距长焦（F2.1，OIS，RYYB）；前置 1300 万像素超广角（F2.0，AF）+ 3D 深感摄像头",
        "battery": "6000mAh（典型值）/ 5870mAh（额定容量）",
        "charging": "100W 有线超级快充 / 80W 无线超级快充",
        "weight": "约 239g（含电池）",
        "storage": "16GB+512GB / 16GB+1TB",
        "storageOptions": ["16GB+512GB", "16GB+1TB"],
        "os": "HarmonyOS 6.0",
        "dimensions": "164.4 × 79 × 8.25 mm",
        "price": 9499,
        "priceValue": "¥9,499（16GB+512GB）",
        "priceAtAudit": "¥9,499",
        "priceSourceName": "华为官网春季发布会页面（产品卡标价）",
        "launchMonth": "2026-03",
        "dateDisplay": "2026年3月23日（官网发布会页 releaseDate）",
        "dateAtAudit": "2026.03.23",
        "extraLabel": "发布会页",
        "fields": {
            "屏幕": {
                "anchor": "屏幕 屏幕尺寸 6.9 英寸", "len": 280,
                "must": ["屏幕尺寸 6.9 英寸", "10.7 亿色，P3 广色域",
                         "双层 OLED，支持 1-120 Hz LTPO 自适应刷新率，1440 Hz 高频 PWM 调光，300 Hz 触控采样率",
                         "FHD+ 2848 × 1320 像素", "玻璃类型 第二代昆仑玻璃"],
            },
            "处理器": {
                "anchor": "处理器 麒麟9030 Pro 操作系统 HarmonyOS 6.0", "len": 55,
                "must": ["处理器 麒麟9030 Pro", "HarmonyOS 6.0"],
            },
            "影像": {
                "parts": [
                    {"anchor": "后置摄像头 后置摄像头 5000 万像素超高动态摄像头", "len": 230,
                     "must": ["5000 万像素超高动态摄像头（F1.4-F4.0 光圈，OIS 光学防抖，RYYB 传感器）",
                              "4000 万像素超广角摄像头（F2.2 光圈，RYYB 传感器）",
                              "5000 万像素超聚光微距长焦摄像头（F2.1 光圈，OIS 光学防抖，RYYB 传感器）"]},
                    {"anchor": "前置摄像头 前置摄像头 1300 万像素超广角摄像头", "len": 100,
                     "must": ["1300 万像素超广角摄像头（F2.0 光圈，自动对焦）", "3D 深感摄像头"]},
                ],
            },
            "电池": {
                "anchor": "电池 6000 mAh（典型值）", "len": 70,
                "must": ["6000 mAh（典型值）", "电池额定容量为 5870 mAh"],
            },
            "充电": {
                "parts": [
                    {"anchor": "充电 有线充电 手机支持最大超级快充 100 W (20V/5A)", "len": 240,
                     "must": ["有线充电 手机支持最大超级快充 100 W (20V/5A)"]},
                    {"anchor": "无线充电 支持 80 W 华为无线超级快充", "len": 50,
                     "must": ["无线充电 支持 80 W 华为无线超级快充"]},
                ],
            },
            "重量": {
                "anchor": "重量 约 239 g（含电池）", "len": 45,
                "must": ["重量 约 239 g（含电池）"],
            },
        },
        "combo": {
            "source": "spec",
            "anchor": "存储 运行内存（RAM） 16 GB RAM", "len": 165,
            "must": ["运行内存（RAM） 16 GB RAM", "机身内存（ROM） 512 GB / 1 TB ROM"],
            "note": "已核（官网规格页存储段同时列出 RAM 16GB 与 ROM 512GB/1TB）",
        },
        "date": {
            "anchor": '"releaseDate":"2026.03.23"', "len": 40,
            "must": ['"releaseDate":"2026.03.23"'],
        },
        "priceEv": {
            "anchor": '"marketingName":"HUAWEI Mate 80 Pro Max 风驰版"', "len": 130,
            "must": ['"marketingName":"HUAWEI Mate 80 Pro Max 风驰版"', '"price":"9499"'],
        },
        "notes": [
            f"{TODAY} 自动发现转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合七项对照华为官网 Mate 80 Pro Max 风驰版独立规格页（麒麟9030 Pro、三摄 50MP 主摄+40MP 超广角+50MP 微距长焦、6000mAh、16GB+512GB/1TB）",
            f"{TODAY} 日期与价格取华为官网 2026 春季全场景新品发布会页：releaseDate=2026.03.23，产品卡 HUAWEI Mate 80 Pro Max 风驰版 price=9499（16GB+512GB）",
        ],
    },
]


def fetch(u: str) -> str:
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        if raw[:2] == b"\x1f\x8b" or r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    return raw.decode("utf-8", "ignore")


def page_text(s: str) -> str:
    s = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", s)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s).strip()


def event_text(u: str) -> str:
    """发布会页是 HTML 内嵌 JSON，先 unescape 再压缩空白以保留引号原文。"""
    return re.sub(r"\s+", " ", html.unescape(fetch(u))).strip()


def snip(text: str, anchor: str, n: int, label: str) -> str:
    i = text.find(anchor)
    if i < 0:
        raise SystemExit(f"[中止] {label} 找不到锚点：{anchor}")
    return text[i:i + n]


def check_frags(text: str, frags: list[str], label: str) -> None:
    for f in frags:
        if f not in text:
            raise SystemExit(f"[中止] {label} 原文片段未命中：{f}")


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {r.get("id"): i for i, r in enumerate(data)}
    for c in CASES:
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        s_text = page_text(fetch(c["specsUrl"]))
        extra_raw = fetch(c["extraUrl"])
        e_text = page_text(extra_raw) if c["extraKind"] == "support" else event_text(c["extraUrl"])

        field_audit = []
        for fname, spec in c["fields"].items():
            if "parts" in spec:
                parts = []
                for p in spec["parts"]:
                    check_frags(s_text, p["must"], f"{c['id']} {fname}")
                    parts.append(snip(s_text, p["anchor"], p["len"], f"{c['id']} {fname}"))
                ev = "……".join(parts)
            else:
                check_frags(s_text, spec["must"], f"{c['id']} {fname}")
                ev = snip(s_text, spec["anchor"], spec["len"], f"{c['id']} {fname}")
            value = c[{"屏幕": "display", "处理器": "chip", "影像": "camera",
                       "电池": "battery", "充电": "charging", "重量": "weight"}[fname]]
            field_audit.append({
                "field": fname, "value": value, "valueAtAudit": value,
                "status": VERIFIED, "sourceUrl": c["specsUrl"],
                "evidenceText": ev, "note": "已核",
            })

        combo = c["combo"]
        combo_src = s_text if combo["source"] == "spec" else e_text
        combo_url = c["specsUrl"] if combo["source"] == "spec" else c["extraUrl"]
        check_frags(combo_src, combo["must"], f"{c['id']} 容量组合")
        field_audit.append({
            "field": "容量组合", "value": c["storage"], "valueAtAudit": c["storage"],
            "status": VERIFIED, "sourceUrl": combo_url,
            "evidenceText": snip(combo_src, combo["anchor"], combo["len"], f"{c['id']} 容量组合"),
            "note": combo["note"],
        })

        check_frags(e_text, c["date"]["must"], f"{c['id']} 日期")
        field_audit.append({
            "field": "正式发布/开售日期", "value": c["dateDisplay"], "valueAtAudit": c["dateAtAudit"],
            "status": VERIFIED, "sourceUrl": c["extraUrl"],
            "evidenceText": snip(e_text, c["date"]["anchor"], c["date"]["len"], f"{c['id']} 日期"),
            "note": f"已核（华为官方{c['extraLabel']}）",
        })

        check_frags(e_text, c["priceEv"]["must"], f"{c['id']} 价格")
        price_ev = snip(e_text, c["priceEv"]["anchor"], c["priceEv"]["len"], f"{c['id']} 价格")
        field_audit.append({
            "field": "官方首发起售价", "value": c["priceValue"], "valueAtAudit": c["priceAtAudit"],
            "status": VERIFIED, "sourceUrl": c["extraUrl"],
            "evidenceText": price_ev + f" ｜来源：华为官方{c['extraLabel']}原文",
            "note": "已核（价格来自厂商官方页面；档位取最小容量组合 16GB+512GB）",
        })

        specs = [
            {"group": "基本参数", "items": [
                ["产品名称", c["name"]],
                ["操作系统", c["os"]],
                ["首发参考价", c["priceValue"]],
                ["发布/开售", c["dateDisplay"]],
            ]},
            {"group": "屏幕", "items": [
                ["屏幕", c["display"]],
                ["屏幕玻璃", c["glass"]],
            ]},
            {"group": "性能与存储", "items": [
                ["处理器", c["chip"]],
                ["容量组合", c["storage"]],
            ]},
            {"group": "影像", "items": [
                ["后置摄像头", c["camera"].split("；")[0].replace("后置 ", "")],
                ["前置摄像头", c["camera"].split("；")[-1].replace("前置 ", "") if "；" in c["camera"] else "见官网规格页"],
            ]},
            {"group": "电池与充电", "items": [
                ["电池", c["battery"]],
                ["充电", c["charging"]],
            ]},
            {"group": "尺寸与重量", "items": [
                ["机身尺寸", c["dimensions"]],
                ["重量", c["weight"]],
            ]},
        ]
        spec_count = sum(len(g["items"]) for g in specs)

        rec = data[idx[c["id"]]]
        rec.update({
            "type": c["type"],
            "display": c["display"],
            "chip": c["chip"],
            "camera": c["camera"],
            "battery": c["battery"],
            "charging": c["charging"],
            "weight": c["weight"],
            "storage": c["storage"],
            "os": c["os"],
            "storageOptions": list(c["storageOptions"]),
            "priceCN": c["price"],
            "priceText": "官方首发起售价（16GB+512GB），非当前售价",
            "selling": c["selling"],
            "bestFor": list(c["bestFor"]),
            "source": c["specsUrl"],
            "sourceName": "华为中国官网规格页 + 官方购买指引/发布会页",
            "verified": True,
            "launchMonth": c["launchMonth"],
            "launchDateDisplay": c["dateDisplay"],
            "priceType": "official_launch_msrp",
            "dataNote": (
                "九字段均来自厂商自有域名：屏幕/处理器/影像/电池/充电/重量/容量组合取自 consumer.huawei.com "
                "机型规格页（变体独立段/独立页原文）；日期与价格取自 consumer.huawei.com 官方购买指引或发布会页。"
            ),
            "announcementSource": c["extraUrl"],
            "priceSource": c["extraUrl"],
            "priceSourceName": c["priceSourceName"],
            "quoteTargetStorage": "16GB+512GB",
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": "verified",
            "priceAuditStatus": "verified",
            "parameterAuditStatus": "verified",
            "specSource": c["specsUrl"],
            "specSourceName": "华为官网规格页（字段审计证据整理）",
            "specFieldCount": spec_count,
            "specCollectedAt": TODAY,
            "specs": specs,
            "fieldAudit": field_audit,
            "fieldExemptions": [],
            "eligibleForRanking": True,
            "eligibleForRecommendation": True,
        })
        old_notes = list(rec.get("auditNotes") or [])
        auto_note = next((n for n in old_notes if "自动监测发现" in n), None)
        rec["auditNotes"] = ([auto_note] if auto_note else []) + c["notes"] + [
            f"{TODAY} 九字段全部按官方原文核验（verified_official_page_reviewed），整机终审通过：auditStatus=verified，开放排名与推荐资格。",
        ]

        detail_path = DETAIL / f"{c['id']}.json"
        detail_path.write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] {c['id']} {c['name']}：9 字段 verified，价格 {c['priceValue']}，容量组合 {c['storage']}")

    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
