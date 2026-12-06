#!/usr/bin/env python3
"""字段核验（媒体价档）：HUAWEI Pura 90 / Pura 90 Pro。

华为规格页有「处理器（CPU 型号）」与「运行内存」，与 Pura 80 系列同一形态，硬件可全官方核验；
但官网不公布售价 → 价格走媒体价档，取 IT之家 与 腾讯新闻 一致的发布会报价。

顺带纠正：库里 Pura 90 Pro 记 5199 元，那是 **Pura 90 12GB+512GB** 的价；
Pura 90 Pro 起售价为 5499 元（12GB+256GB）。

容量组合同样以媒体逐档列出的 SKU 为准（官网只分别列 RAM 12/16 与 ROM 256/512/1TB，
不做组合枚举，直接取交叉会凭空造出不存在的档位）。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-06"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

ITHOME = "https://www.ithome.com/0/941/320.htm"
QQ = "https://news.qq.com/rain/a/20260420A06P2A00"

BATCH = {
    "hua-pura90": {
        "name": "HUAWEI Pura 90",
        "spec": "https://consumer.huawei.com/cn/phones/pura90/specs/",
        "patch": {
            "display": "6.8 英寸 OLED · FHD+ 2856×1320 · 1–120Hz LTPO",
            "chip": "麒麟9010S",
            "camera": "5000 万像素超聚光主摄（F1.8，OIS）+ 1250 万像素超广角（F2.2）+ 5000 万像素超聚光潜望长焦（F2.2，OIS）+ 红枫原色摄像头；前置 5000 万像素超聚光人像 + 红枫原色",
            "battery": "6500mAh（典型值）",
            "charging": "100W 有线超级快充 / 50W 无线超级快充",
            "weight": "约 210g（含电池）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB",
            "os": "HarmonyOS 6.1",
            "type": "影像旗舰",
            "selling": "6.8 英寸直屏 + 6500mAh + 超聚光潜望长焦",
            "launchMonth": "2026-04",
            "launchDateDisplay": "2026年4月20日发布，5月9日10:08开售（媒体口径，官网未列日期）",
            "priceCN": 4699,
            "priceType": "press_reported_launch",
            "priceText": "媒体口径首发价（12GB+256GB），非当前售价；华为官网规格页不列价格",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+512GB"],
        },
        "fields": {
            "屏幕": ("6.8 英寸 OLED · FHD+ 2856×1320 · 1–120Hz LTPO",
                     "规格页「屏幕」：尺寸 6.8 英寸；类型 OLED，支持 1-120 Hz LTPO 自适应刷新率、300 Hz 触控采样率；分辨率 FHD+ 2856 × 1320 像素；昆仑玻璃。",
                     "spec", ["尺寸 6.8 英寸", "FHD+ 2856 × 1320 像素", "支持 1-120 Hz LTPO 自适应刷新率"]),
            "处理器": ("麒麟9010S",
                       "规格页「处理器」：CPU 型号 麒麟9010S。",
                       "spec", ["CPU 型号 麒麟9010S"]),
            "影像": ("5000 万像素超聚光主摄（F1.8，OIS）+ 1250 万像素超广角（F2.2）+ 5000 万像素超聚光潜望长焦（F2.2，OIS）+ 红枫原色摄像头；前置 5000 万像素超聚光人像 + 红枫原色",
                     "规格页「后置摄像头」：5000 万像素超聚光摄像头（F1.8 光圈，OIS 光学防抖）、1250 万像素超广角摄像头（F2.2 光圈）、5000 万像素超聚光潜望长焦摄像头（F2.2 光圈，OIS 光学防抖）、红枫原色摄像头；前置 5000 万像素超聚光人像摄像头（F2.0 光圈，自动对焦）+ 红枫原色摄像头。",
                     "spec", ["5000 万像素超聚光摄像头（F1.8 光圈，OIS 光学防抖）",
                              "1250 万像素超广角摄像头（F2.2 光圈）",
                              "5000 万像素超聚光潜望长焦摄像头（F2.2 光圈，OIS 光学防抖）",
                              "5000 万像素超聚光人像摄像头（F2.0 光圈，自动对焦）"]),
            "电池": ("6500mAh（典型值）",
                     "规格页「电池」：6500 mAh（典型值），额定容量 6370 mAh，内置不可拆卸。",
                     "spec", ["6500 mAh（典型值）", "电池额定容量为 6370 mAh"]),
            "充电": ("100W 有线超级快充 / 50W 无线超级快充",
                     "规格页「充电」：有线充电手机支持最大超级快充 100 W（20V/5A），支持 5 W 有线反向充电；无线充电支持 50 W 华为无线超级快充。",
                     "spec", ["最大超级快充 100 W（20V/5A）", "支持 50 W 华为无线超级快充"]),
            "重量": ("约 210g（含电池）", "规格页「尺寸与重量」：重量 约 210 g（含电池）。", "spec", ["约 210 g（含电池）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB",
                         "规格页「存储」：运行内存 12 GB / 16 GB RAM，机身内存 256 GB / 512 GB ROM；媒体逐档列出实际在售组合为 12GB+256GB、12GB+512GB、16GB+512GB（官网不枚举组合，故组合以媒体清单为准，硬件取值来自规格页）。",
                         "spec", ["运行内存 12 GB / 16 GB RAM", "机身内存 256 GB / 512 GB ROM"]),
            "官方首发起售价": ("¥4,699（12GB+256GB，媒体口径）",
                               "IT之家：Pura 90 提供 12GB+256GB、12GB+512GB、16GB+512GB 三个版本，售价分别为 4699 元、5199 元、5699 元；腾讯新闻同口径「华为Pura 90 12GB+256GB——4699元」。",
                               "press", ["售价分别为 4699 元、5199 元、5699 元"]),
        },
        "pressName": "IT之家 / 腾讯新闻发布会汇总（口径一致）",
        "notes": ["Pura 90 于 5 月 9 日 10:08 开售（媒体口径），官网未列日期"],
    },
    "hua-pura90p": {
        "name": "HUAWEI Pura 90 Pro",
        "spec": "https://consumer.huawei.com/cn/phones/pura90-pro/specs/",
        "patch": {
            "display": "6.6 英寸 OLED · FHD+ 2760×1256 · 1–120Hz LTPO",
            "chip": "麒麟9030S",
            "camera": "5000 万像素超聚光主摄（F1.4–F4.0，OIS）+ 1250 万像素超广角（F2.2）+ 5000 万像素超聚光微距长焦（F2.1，OIS）+ 第二代红枫原色；前置 1300 万像素超广角",
            "battery": "6000mAh（典型值）",
            "charging": "66W 有线超级快充 / 50W 无线超级快充",
            "weight": "约 213.5g（含电池）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "os": "HarmonyOS 6.1",
            "type": "影像旗舰",
            "selling": "6.6 英寸小直屏 + 超聚光微距长焦",
            "launchMonth": "2026-04",
            "launchDateDisplay": "2026年4月20日发布，4月29日10:08开售（媒体口径，官网未列日期）",
            "priceCN": 5499,
            "priceType": "press_reported_launch",
            "priceText": "媒体口径首发价（12GB+256GB），非当前售价；华为官网规格页不列价格",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        },
        "fields": {
            "屏幕": ("6.6 英寸 OLED · FHD+ 2760×1256 · 1–120Hz LTPO",
                     "规格页「屏幕」：尺寸 6.6 英寸；类型 OLED，支持 1-120 Hz LTPO 自适应刷新率、300 Hz 触控采样率；分辨率 FHD+ 2760 × 1256 像素；第二代昆仑玻璃。",
                     "spec", ["尺寸 6.6 英寸", "FHD+ 2760 × 1256 像素", "第二代昆仑玻璃"]),
            "处理器": ("麒麟9030S", "规格页「处理器」：CPU 型号 麒麟9030S。", "spec", ["CPU 型号 麒麟9030S"]),
            "影像": ("5000 万像素超聚光主摄（F1.4–F4.0，OIS）+ 1250 万像素超广角（F2.2）+ 5000 万像素超聚光微距长焦（F2.1，OIS）+ 第二代红枫原色；前置 1300 万像素超广角",
                     "规格页「后置摄像头」：5000 万像素超聚光摄像头（F1.4-F4.0 光圈，OIS 光学防抖）、1250 万像素超广角摄像头（F2.2 光圈）、5000 万像素超聚光微距长焦摄像头（F2.1 光圈，OIS 光学防抖）、第二代红枫原色摄像头；前置 1300 万像素超广角摄像头（F2.0 光圈，自动对焦）。",
                     "spec", ["5000 万像素超聚光摄像头（F1.4-F4.0 光圈，OIS 光学防抖）",
                              "5000 万像素超聚光微距长焦摄像头（F2.1 光圈，OIS 光学防抖）",
                              "1300 万像素超广角摄像头（F2.0 光圈，自动对焦）"]),
            "电池": ("6000mAh（典型值）",
                     "规格页「电池」：6000 mAh（典型值），额定容量 5850 mAh，内置不可拆卸。",
                     "spec", ["6000 mAh（典型值）", "电池额定容量为 5850 mAh"]),
            "充电": ("66W 有线超级快充 / 50W 无线超级快充",
                     "规格页「充电」：有线充电手机支持最大超级快充 66 W（11V/6A），支持 5 W 有线反向充电；无线充电支持 50 W 华为无线超级快充。",
                     "spec", ["最大超级快充 66 W（11V/6A）", "支持 50 W 华为无线超级快充"]),
            "重量": ("约 213.5g（含电池）", "规格页「尺寸与重量」：重量 约 213.5 g（含电池）。", "spec", ["约 213.5 g（含电池）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：运行内存 12 GB / 16 GB RAM，机身内存 256 GB / 512 GB / 1 TB ROM；媒体逐档列出实际在售组合为 12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB（官网不枚举组合，故组合以媒体清单为准，硬件取值来自规格页）。",
                         "spec", ["运行内存 12 GB / 16 GB RAM", "机身内存 256 GB / 512 GB / 1 TB ROM"]),
            "官方首发起售价": ("¥5,499（12GB+256GB，媒体口径）",
                               "IT之家：Pura 90 Pro 提供 12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB 四个版本，售价分别为 5499 元、5999 元、6499 元、7499 元；腾讯新闻同口径「华为Pura 90 Pro 12GB+256GB——5499元」。",
                               "press", ["售价分别为 5499 元、5999 元、6499 元、7499 元"]),
        },
        "pressName": "IT之家 / 腾讯新闻发布会汇总（口径一致）",
        "notes": [
            "库里此前记 5199 元，那是 Pura 90 12GB+512GB 的价；Pura 90 Pro 起售价为 5499 元（12GB+256GB），本次纠正",
        ],
    },
    "hua-pura90pm": {
        "name": "HUAWEI Pura 90 Pro Max",
        "spec": "https://consumer.huawei.com/cn/phones/pura90-pro-max/specs/",
        "patch": {
            "display": "6.9 英寸 OLED · FHD+ 2880×1308 · 1–120Hz LTPO",
            "chip": "麒麟9030S",
            "camera": "5000 万像素超高动态主摄（F1.4–F4.0，OIS）+ 4000 万像素超广角（F2.2）+ 2 亿像素超大底长焦（F2.6，OIS，长焦微距）+ 第二代红枫原色；前置 1300 万像素超广角",
            "battery": "6000mAh（典型值）",
            "charging": "100W 有线超级快充 / 80W 无线超级快充",
            "weight": "约 230.5g（含电池）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "os": "HarmonyOS 6.1",
            "type": "影像旗舰",
            "selling": "6.9 英寸大屏 + 2 亿超大底长焦 + 80W 无线快充",
            "launchMonth": "2026-04",
            "launchDateDisplay": "2026年4月20日发布，4月29日10:08开售（媒体口径，官网未列日期）",
            "priceCN": 6499,
            "priceType": "press_reported_launch",
            "priceText": "媒体口径首发价（12GB+256GB），非当前售价；华为官网规格页不列价格",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        },
        "fields": {
            "屏幕": ("6.9 英寸 OLED · FHD+ 2880×1308 · 1–120Hz LTPO",
                     "规格页「屏幕」：尺寸 6.9 英寸；类型 OLED，支持 1-120 Hz LTPO 自适应刷新率、300 Hz 触控采样率；分辨率 FHD+，2880 × 1308 像素；抗反光耐刮昆仑玻璃。",
                     "spec", ["尺寸 6.9 英寸", "2880 × 1308像素", "支持 1-120 Hz LTPO 自适应刷新率"]),
            "处理器": ("麒麟9030S", "规格页「处理器」：CPU 型号 麒麟9030S。", "spec", ["CPU 型号 麒麟9030S"]),
            "影像": ("5000 万像素超高动态主摄（F1.4–F4.0，OIS）+ 4000 万像素超广角（F2.2）+ 2 亿像素超大底长焦（F2.6，OIS，长焦微距）+ 第二代红枫原色；前置 1300 万像素超广角",
                     "规格页「后置摄像头」：5000 万像素超高动态摄像头（F1.4-F4.0 光圈，OIS 光学防抖）、4000 万像素超广角摄像头（F2.2 光圈）、超大底 2 亿长焦摄像头（F2.6 光圈，OIS 光学防抖，长焦微距）、第二代红枫原色摄像头；前置 1300 万像素超广角摄像头（F2.0 光圈，自动对焦）。",
                     "spec", ["5000 万像素超高动态摄像头（F1.4-F4.0 光圈，OIS 光学防抖）",
                              "4000 万像素超广角摄像头（F2.2 光圈）",
                              "超大底 2 亿长焦摄像头（F2.6 光圈，OIS 光学防抖，长焦微距）"]),
            "电池": ("6000mAh（典型值）",
                     "规格页「电池」：6000 mAh（典型值），额定容量 5850 mAh，内置不可拆卸。",
                     "spec", ["6000 mAh（典型值）", "电池额定容量为 5850 mAh"]),
            "充电": ("100W 有线超级快充 / 80W 无线超级快充",
                     "规格页「充电」：有线充电手机支持最大超级快充 100 W（20V/5A），支持 18 W 有线反向充电；无线充电支持 80 W 华为无线超级快充。",
                     "spec", ["最大超级快充 100 W（20V/5A）", "支持 80 W 华为无线超级快充"]),
            "重量": ("约 230.5g（含电池）", "规格页「尺寸与重量」：重量 约 230.5 g（含电池）。", "spec", ["约 230.5 g（含电池）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：运行内存 12 GB / 16 GB RAM，机身内存 256 GB / 512 GB / 1 TB ROM；媒体逐档列出实际在售组合为 12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB（官网不枚举组合，故组合以媒体清单为准，硬件取值来自规格页）。",
                         "spec", ["运行内存 12 GB / 16 GB RAM", "机身内存 256 GB / 512 GB / 1 TB ROM"]),
            "官方首发起售价": ("¥6,499（12GB+256GB，媒体口径）",
                               "IT之家：Pura 90 Pro Max 亦是四个版本，售价分别为 6499 元、6999 元、7499 元、8499 元；腾讯新闻同口径列出 Pura 90 Pro Max 12GB+256GB——6499元。",
                               "press", ["Pura 90 Pro Max 亦是四个版本，售价分别为 6499 元、6999 元、7499 元、8499 元"]),
        },
        "pressName": "IT之家 / 腾讯新闻发布会汇总（口径一致）",
        "notes": ["Pura 90 Pro Max 于 4 月 29 日 10:08 开售（媒体口径），官网未列日期"],
    },
}

EXEMPT = {
    "field": "正式发布/开售日期",
    "reason": "华为官网规格页只列参数、不列上市与开售日期，可引用的日期只存在于媒体报道；厂商侧无官方日期，按可豁免字段处理。",
    "decidedAt": TODAY,
    "decidedBy": "审计",
}


def http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=45) as r:
        blob = r.read()
        ctype = (r.headers.get("Content-Type") or "").lower()
    m = re.search(r"charset=([\w-]+)", ctype)
    if not m:
        m = re.search(rb'charset=["\']?([\w-]+)', blob[:4096])
    det = m.group(1).decode() if (m and isinstance(m.group(1), bytes)) else (m.group(1) if m else None)
    text = ""
    for enc in ([det] if det else []) + ["utf-8", "gb18030"]:
        try:
            cand = blob.decode(enc)
        except Exception:  # noqa: BLE001
            continue
        if "\ufffd" not in cand[:5000]:
            text = cand
            break
    if not text:
        text = blob.decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", text)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    missing = [pid for pid in BATCH if pid not in index]
    if missing:
        print(f"[中止] 库里缺这些 id：{missing}")
        return 1

    cache: dict[str, str] = {}
    def page(url: str) -> str:
        if url not in cache:
            cache[url] = http_text(url)
            print(f"[抓取] {url} → {len(cache[url])} 字符")
        return cache[url]

    hits_by_id: dict[str, list[str]] = {}
    for pid, cfg in BATCH.items():
        st = page(cfg["spec"])
        for field, (_v, _e, kind, toks) in cfg["fields"].items():
            if kind != "spec":
                continue
            miss = [t for t in toks if t not in st]
            if miss:
                print(f"[中止] {pid} / {field}：规格页找不到 {miss}")
                return 1
        hits = []
        short_name = cfg["name"].replace("HUAWEI ", "")
        for url in (ITHOME, QQ):
            txt = page(url)
            if url == ITHOME:
                token = cfg["fields"]["官方首发起售价"][3][0]
                if token not in txt:
                    print(f"[中止] {pid} IT之家未命中 SKU 价格串「{token}」")
                    return 1
            else:
                # 腾讯那篇逐条写「12GB+256GB——4699元」，要求型号与价格同时出现
                if not (short_name in txt and f"{cfg['patch']['priceCN']}元" in txt):
                    print(f"[中止] {pid} 腾讯来源未同时命中型号「{short_name}」与价格 {cfg['patch']['priceCN']}元")
                    return 1
            hits.append(url)
        if len(hits) < 2:
            print(f"[中止] {pid} 媒体来源不足 2 家")
            return 1
        hits_by_id[pid] = hits
        print(f"[核对] {pid} 七项硬件 + 容量取值命中华为规格页；{len(hits)} 家媒体口径一致 ¥{cfg['patch']['priceCN']}")

    for pid, cfg in BATCH.items():
        p = index[pid]
        old = p.get("priceCN")
        p.update(cfg["patch"])
        p["source"] = cfg["spec"]
        p["sourceName"] = "华为中国官网 Pura 规格参数页"
        p["priceSource"] = hits_by_id[pid][0]
        p["priceSourceName"] = cfg["pressName"]
        p["auditStatus"] = "verified_press_price"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "press_reported"
        p["fieldExemptions"] = [dict(EXEMPT)]

        audit = [
            {"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
             "sourceUrl": cfg["spec"], "evidenceText": evidence, "note": "已核"}
            for field, (value, evidence, kind, _t) in cfg["fields"].items() if kind == "spec"
        ]
        audit.append({
            "field": "正式发布/开售日期",
            "value": f"官方未列（媒体口径：{cfg['patch']['launchDateDisplay'].split('（')[0]}）",
            "valueAtAudit": "官方未列",
            "status": "unverified_missing_or_insufficient_official_evidence",
            "sourceUrl": cfg["spec"],
            "evidenceText": "华为官网规格页不含上市/开售日期字段。",
            "note": "官方未公布，按可豁免字段处理",
        })
        pv, pe, _k, _t = cfg["fields"]["官方首发起售价"]
        audit.append({
            "field": "官方首发起售价",
            "value": pv, "valueAtAudit": pv,
            "status": PRESS,
            "sourceUrl": hits_by_id[pid][0],
            "sourceUrls": list(hits_by_id[pid]),
            "evidenceText": pe,
            "note": "华为官网不公布售价；两家媒体口径一致，界面标注「媒体价」",
        })
        p["fieldAudit"] = audit
        p["auditNotes"] = [
            f"{TODAY} 七项硬件 + 容量取值逐项对照华为官网规格页复核",
            f"{TODAY} 华为官网不公布售价，价格取 {cfg['pressName']} 的 ¥{cfg['patch']['priceCN']}（12GB+256GB），界面标注「媒体价」",
            f"{TODAY} 上市日期官网不列，登记豁免；媒体日期只写在展示字段",
        ] + [f"{TODAY} {n}" for n in cfg["notes"]]
        print(f"[写入] {pid} {p['name']} ¥{old} → ¥{p['priceCN']}，auditStatus=verified_press_price")

    expected = {"hua-pura90": 4699, "hua-pura90p": 5499, "hua-pura90pm": 6499}
    for pid, want in expected.items():
        if index[pid].get("priceCN") != want:
            print(f"[中止] 写入后价格校验失败：{pid} 期望 {want}")
            return 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成] Pura 90 / Pura 90 Pro 已按媒体价档入库")
    return 0


if __name__ == "__main__":
    sys.exit(main())
