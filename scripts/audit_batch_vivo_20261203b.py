#!/usr/bin/env python3
"""字段核验第三批：补 ¥3,000 以下档（iQOO Neo9 Pro / iQOO Z10 Turbo Pro / vivo S30）。

该档原本 4 台全是华为畅享，品牌与用途都偏单一。这三台同档机型的
价格此前挂在中关村在线（third_party_reference），不算官方价；
vivo 官方参数页同时给出九项字段与建议零售价，可按同一套规则复核。

注意两处价格纠正（以官方页为准，原库为第三方报价）：
  - iQOO Z10 Turbo Pro：2299 → 1999（12GB+256GB 官方建议零售价）
  - vivo S30：2999 → 2699（12GB+256GB 官方建议零售价），上市月份 2025-06 → 2025-05

防呆：写库前抓页面并断言证据原文存在，缺一条即中止。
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
TODAY = "2026-12-03"
VERIFIED = "verified_official_page_reviewed"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}


def plain_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


BATCH: dict[str, dict] = {
    "iqoo-z16111610857": {
        "name": "iQOO Neo9 Pro",
        "url": "https://www.vivo.com.cn/vivo/param/iqooneo9pro",
        "patch": {
            "display": "6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
            "chip": "天玑 9300",
            "camera": "5000 万像素索尼定制 VCS IMX920 主摄 + 5000 万像素超广角；前置 1600 万像素",
            "battery": "5160mAh（典型，双电芯等效）",
            "charging": "120W 超快闪充（官方页未列无线充电）",
            "weight": "196g（格斗黑、航海蓝）/ 190g（红白魂）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2023-12",
            "launchDateDisplay": "2023年12月",
            "source": "https://www.vivo.com.cn/vivo/param/iqooneo9pro",
            "sourceName": "vivo 官方 iQOO Neo9 Pro 规格参数页",
            "priceCN": 2999,
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": "https://www.vivo.com.cn/vivo/param/iqooneo9pro",
            "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": ("6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
                     "参数页「屏幕显示」：尺寸 6.78英寸；分辨率 2800 × 1260；屏幕材质 AMOLED；刷新率 最高支持144Hz。",
                     ["6.78英寸", "2800 × 1260", "屏幕材质 AMOLED", "最高支持144Hz"]),
            "处理器": ("天玑 9300", "参数页「处理器」：CPU型号 天玑 9300。", ["CPU型号 天玑 9300"]),
            "影像": ("5000 万像素索尼定制 VCS IMX920 主摄 + 5000 万像素超广角；前置 1600 万像素",
                     "参数页「拍摄功能」：后置为 5000 万像素索尼定制 VCS IMX920 主摄 + 5000 万像素超广角；前置 1600 万像素。",
                     ["IMX920", "5000 万旗舰级 超广角镜头", "前置摄像头像素 1600万像素"]),
            "电池": ("5160mAh（典型，双电芯等效）",
                     "参数页「电池信息」：典型容量 2580mAh(7.82V)，等效于 5160mAh(3.91V)。",
                     ["等效于5160mAh"]),
            "充电": ("120W 超快闪充（官方页未列无线充电）",
                     "参数页「充电规格」：120W 超快闪充；同页未列出无线充电规格。",
                     ["120W超快闪充"]),
            "重量": ("196g（格斗黑、航海蓝）/ 190g（红白魂）",
                     "参数页「物理规格」：重量 格斗黑/航海蓝 196g，红白魂 190g。",
                     ["格斗黑/航海蓝：196g", "红白魂：190g"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                         "参数页「建议零售价」按容量列出四种组合，起步为 12GB+256GB。",
                         ["12GB+256GB：2999.00元", "16GB+1TB：3999.00元"]),
            "正式发布/开售日期": ("2023年12月", "参数页「上市时间」：2023年12月。", ["上市时间 2023年12月"]),
            "官方首发起售价": ("¥2,999（12GB+256GB）",
                               "参数页「建议零售价」：12GB+256GB 2999.00元。",
                               ["12GB+256GB：2999.00元"]),
        },
    },
    "iqoo-z10-turbo-pro": {
        "name": "iQOO Z10 Turbo Pro",
        "url": "https://www.vivo.com.cn/vivo/param/iqooz10turbopro",
        "patch": {
            "display": "6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
            "chip": "第四代骁龙 8s",
            "camera": "5000 万像素索尼光喻 LYT-600 主摄 + 800 万像素超广角；前置 1600 万像素",
            "battery": "7000mAh（典型，双电芯等效）",
            "charging": "120W 超快闪充（官方页未列无线充电）",
            "weight": "206g",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB",
            "launchMonth": "2025-04",
            "launchDateDisplay": "2025年4月",
            "source": "https://www.vivo.com.cn/vivo/param/iqooz10turbopro",
            "sourceName": "vivo 官方 iQOO Z10 Turbo Pro 规格参数页",
            "priceCN": 1999,
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": "https://www.vivo.com.cn/vivo/param/iqooz10turbopro",
            "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": ("6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
                     "参数页「屏幕显示」：尺寸 6.78英寸；分辨率 2800x1260；屏幕材质 AMOLED；刷新率 最高支持144Hz。",
                     ["6.78英寸", "2800x1260", "屏幕材质 AMOLED", "最高支持144Hz"]),
            "处理器": ("第四代骁龙 8s", "参数页「处理器」：CPU型号 第四代骁龙 8s。", ["CPU型号 第四代骁龙 8s"]),
            "影像": ("5000 万像素索尼光喻 LYT-600 主摄 + 800 万像素超广角；前置 1600 万像素",
                     "参数页「拍摄功能」：后置为 5000 万像素光喻 LYT-600 主摄 + 800 万像素超广角；前置 1600 万像素。",
                     ["光喻 LYT-600", "800 万像素超广角", "前置摄像头像素 1600 万像素"]),
            "电池": ("7000mAh（典型，双电芯等效）",
                     "参数页「电池信息」：典型容量 3500mAh（7.7V），等效于 7000mAh（3.85V）。",
                     ["等效于7000mAh"]),
            "充电": ("120W 超快闪充（官方页未列无线充电）",
                     "参数页「充电规格」：120W 超快闪充；同页未列出无线充电规格。",
                     ["120W超快闪充"]),
            "重量": ("206g", "参数页「物理规格」：重量 206g。", ["重量 206g"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB",
                         "参数页「建议零售价」按容量列出四种组合。",
                         ["12GB+256GB：1999.00元", "16GB+512GB：2599.00元"]),
            "正式发布/开售日期": ("2025年4月", "参数页「上市时间」：2025年4月。", ["上市时间 2025年4月"]),
            "官方首发起售价": ("¥1,999（12GB+256GB）",
                               "参数页「建议零售价」：12GB+256GB 1999.00元（原库 2299 为第三方报价，已纠正）。",
                               ["12GB+256GB：1999.00元"]),
        },
    },
    "vivo-s30": {
        "name": "vivo S30",
        "url": "https://www.vivo.com.cn/vivo/param/s30",
        "patch": {
            "display": "6.67 英寸 AMOLED · 2800×1260 · 最高 120Hz",
            "chip": "高通第四代骁龙 7",
            "camera": "5000 万像素索尼超防抖大底主摄 + 5000 万像素索尼超级潜望长焦 + 106° 超视野低畸变广角；前置 5000 万像素",
            "battery": "6500mAh（典型，单电芯）",
            "charging": "90W 有线闪充（官方页未列无线充电）",
            "weight": "约 192g",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB",
            "launchMonth": "2025-05",
            "launchDateDisplay": "2025年5月",
            "source": "https://www.vivo.com.cn/vivo/param/s30",
            "sourceName": "vivo 官方 S30 规格参数页",
            "priceCN": 2699,
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": "https://www.vivo.com.cn/vivo/param/s30",
            "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": ("6.67 英寸 AMOLED · 2800×1260 · 最高 120Hz",
                     "参数页「屏幕显示」：尺寸 6.67英寸；分辨率 2800 × 1260；屏幕材质 AMOLED；刷新率 最高支持120Hz。",
                     ["6.67英寸", "2800 × 1260", "屏幕材质 AMOLED", "最高支持120Hz"]),
            "处理器": ("高通第四代骁龙 7",
                       "参数页「处理器」：CPU型号 高通第四代骁龙 7 移动平台。",
                       ["CPU型号 高通第四代骁龙 7 移动平台"]),
            "影像": ("5000 万像素索尼超防抖大底主摄 + 5000 万像素索尼超级潜望长焦 + 106° 超视野低畸变广角；前置 5000 万像素",
                     "参数页「拍摄功能」：后置三摄为 5000 万索尼超防抖大底主摄、5000 万索尼超级潜望长焦、106° 超视野低畸变广角；前置 5000 万像素。",
                     ["5000 万索尼超防抖大底主摄", "5000 万索尼超级潜望长焦", "前置摄像头像素 5000万像素"]),
            "电池": ("6500mAh（典型，单电芯）",
                     "参数页「电池信息」：典型容量 6500mAh（3.83V）。",
                     ["典型容量：6500mAh"]),
            "充电": ("90W 有线闪充（官方页未列无线充电）",
                     "参数页「充电规格」：90W 有线闪充；同页未列出无线充电规格。",
                     ["90W有线闪充"]),
            "重量": ("约 192g", "参数页「物理规格」：重量 约192g。", ["重量 约192g"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB",
                         "参数页「建议零售价」按容量列出三种组合。",
                         ["12GB+256GB）：2699.00元", "16GB+512GB）：3299.00元"]),
            "正式发布/开售日期": ("2025年5月", "参数页「上市时间」：2025年5月。", ["上市时间 2025年5月"]),
            "官方首发起售价": ("¥2,699（12GB+256GB）",
                               "参数页「建议零售价」：vivo S30（12GB+256GB）2699.00元（原库 2999 为第三方报价，已纠正）。",
                               ["（12GB+256GB）：2699.00元"]),
        },
    },
}


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    pages: dict[str, str] = {}
    for pid, cfg in BATCH.items():
        try:
            pages[cfg["url"]] = plain_text(cfg["url"])
        except Exception as exc:  # noqa: BLE001
            print(f"[中止] {pid} 抓取失败：{cfg['url']} → {exc}")
            return 1
    for pid, cfg in BATCH.items():
        text = pages[cfg["url"]]
        for field, (_v, _e, tokens) in cfg["fields"].items():
            missing = [t for t in tokens if t not in text]
            if missing:
                print(f"[中止] {pid} / {field}：页面里找不到 {missing}")
                return 1
        print(f"[核对] {pid} 九字段证据均命中官方页面原文")

    changed = []
    for pid, cfg in BATCH.items():
        p = index.get(pid)
        if not p:
            print(f"[跳过] 库里没有 {pid}")
            continue
        old_price = p.get("priceCN")
        p.update(cfg["patch"])
        p["fieldAudit"] = [
            {
                "field": field,
                "value": value,
                "valueAtAudit": value,
                "status": VERIFIED,
                "sourceUrl": cfg["url"],
                "evidenceText": evidence,
                "note": "已核",
            }
            for field, (value, evidence, _t) in cfg["fields"].items()
        ]
        p["fieldExemptions"] = []
        p["auditStatus"] = "verified"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "verified"
        p["auditNotes"] = [
            f"{TODAY} 九字段逐项对照 vivo 官方参数页复核，来源与原文证据写入 fieldAudit",
            f"{TODAY} 价格由第三方参考价改为官方建议零售价：{old_price} → {p.get('priceCN')}",
            f"{TODAY} 官方页未列无线充电的机型，充电字段按「有线功率 + 官方页未列无线」如实记录",
        ]
        changed.append((pid, p["name"], old_price, p.get("priceCN")))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for pid, name, old, new in changed:
        print(f"[写入] {pid} {name} ¥{old} → ¥{new}，auditStatus=verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
