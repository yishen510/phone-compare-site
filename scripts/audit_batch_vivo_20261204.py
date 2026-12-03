#!/usr/bin/env python3
"""字段核验第七批：iQOO Neo11（补 ¥3,000–3,999）。

来源：vivo 官方参数页九字段复核。
顺带纠正价格：库里 3099 是第三方报价，官方 12GB+256GB 建议零售价为 3599 元。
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
TODAY = "2026-12-04"
VERIFIED = "verified_official_page_reviewed"
URL = "https://www.vivo.com.cn/vivo/param/iqooneo11"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}


def plain_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


PATCH = {
    "display": "6.82 英寸 AMOLED · 3168×1440 · 最高 144Hz",
    "chip": "骁龙 8 至尊版移动平台",
    "camera": "5000 万像素超防抖 LYT700V 索尼大底主摄 + 800 万像素超广角；前置 1600 万像素",
    "battery": "7500mAh（典型，单电芯）",
    "charging": "100W 闪充（官方页未列无线充电）",
    "weight": "210g（疾影黑）/ 215g（驰光白、像素方橙）/ 216g（面对疾风）",
    "storage": "12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
    "launchMonth": "2025-10",
    "launchDateDisplay": "2025年10月",
    "source": URL,
    "sourceName": "vivo 官方 iQOO Neo11 规格参数页",
    "priceCN": 3599,
    "priceType": "official_launch_msrp",
    "priceText": "官方建议零售价（12GB+256GB），非当前售价",
    "priceSource": URL,
    "priceSourceName": "vivo 官网规格参数页「建议零售价」",
}

FIELDS = {
    "屏幕": ("6.82 英寸 AMOLED · 3168×1440 · 最高 144Hz",
             "参数页「屏幕显示」：尺寸 6.82英寸；分辨率 3168x1440；屏幕材质 AMOLED；刷新率 最高支持144Hz。",
             ["6.82英寸", "3168x1440", "屏幕材质 AMOLED", "最高支持144Hz"]),
    "处理器": ("骁龙 8 至尊版移动平台", "参数页「处理器」：CPU型号 骁龙8至尊版移动平台。",
               ["CPU型号 骁龙8至尊版移动平台"]),
    "影像": ("5000 万像素超防抖 LYT700V 索尼大底主摄 + 800 万像素超广角；前置 1600 万像素",
             "参数页「拍摄功能」：后置为 5000 万像素超防抖 LYT700V 索尼大底主摄 + 800 万像素超广角；前置 1600 万像素。",
             ["LYT700V", "800万像素 超广角", "前置摄像头像素 1600万像素"]),
    "电池": ("7500mAh（典型，单电芯）",
             "参数页「电池信息」：典型容量 7500mAh（3.75V）。",
             ["典型容量：7500mAh"]),
    "充电": ("100W 闪充（官方页未列无线充电）",
             "参数页「充电规格」：100W 闪充；同页未列出无线充电规格。",
             ["100W闪充"]),
    "重量": ("210g（疾影黑）/ 215g（驰光白、像素方橙）/ 216g（面对疾风）",
             "参数页「物理规格」：重量 疾影黑 210g、驰光白/像素方橙 215g、面对疾风 216g。",
             ["疾影黑：210g", "面对疾风：216g"]),
    "容量组合": ("12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                 "参数页「建议零售价」按容量列出五种组合。",
                 ["12GB+256GB：3599.00元", "16GB+1TB：5599.00元"]),
    "正式发布/开售日期": ("2025年10月", "参数页「上市时间」：2025年10月。", ["上市时间 2025年10月"]),
    "官方首发起售价": ("¥3,599（12GB+256GB）",
                       "参数页「建议零售价」：12GB+256GB 3599.00元（原库 3099 为第三方报价，已纠正）。",
                       ["12GB+256GB：3599.00元"]),
}


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    it = next((p for p in phones if p["id"] == "iqoo-neo11"), None)
    if not it:
        print("[跳过] 库里没有 iqoo-neo11")
        return 1

    try:
        text = plain_text(URL)
    except Exception as exc:  # noqa: BLE001
        print(f"[中止] 抓取失败：{exc}")
        return 1
    for field, (_v, _e, tokens) in FIELDS.items():
        missing = [t for t in tokens if t not in text]
        if missing:
            print(f"[中止] {field}：页面里找不到 {missing}")
            return 1
    print("[核对] iqoo-neo11 九字段证据均命中官方页面原文")

    old_price = it.get("priceCN")
    it.update(PATCH)
    it["fieldAudit"] = [
        {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": e, "note": "已核"}
        for f, (v, e, _t) in FIELDS.items()
    ]
    it["fieldExemptions"] = []
    it["auditStatus"] = "verified"
    it["eligibleForRanking"] = True
    it["eligibleForRecommendation"] = True
    it["verified"] = True
    it["parameterAuditStatus"] = "verified"
    it["priceAuditStatus"] = "verified"
    it["auditNotes"] = [
        f"{TODAY} 九字段逐项对照 vivo 官方参数页复核，来源与原文证据写入 fieldAudit",
        f"{TODAY} 价格由第三方参考价改为官方建议零售价：{old_price} → {it.get('priceCN')}",
        f"{TODAY} 官方页未列无线充电，充电字段按「有线功率 + 官方页未列无线」如实记录",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] iqoo-neo11 {it['name']} ¥{old_price} → ¥{it.get('priceCN')}，auditStatus=verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
