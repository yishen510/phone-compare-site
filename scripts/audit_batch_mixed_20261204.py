#!/usr/bin/env python3
"""字段核验第八批：vivo S50 / iQOO Z10 Turbo+ / iPhone 15 Pro Max。

三台的官方页都是服务端直出，用 urllib 取文即可（不需要浏览器渲染）。
顺带纠正两处第三方报价：
  - vivo S50：3199 → 2999（官方 12GB+256GB 建议零售价）
  - iQOO Z10 Turbo+：3049 → 3199（官方 12GB+256GB 建议零售价）

苹果这台按 iPhone 15 / 15 Pro 的既有口径：mAh 官方不公布，电池字段写"视频播放最长 29 小时"；
充电写 MagSafe/Qi2 功率与"约 30 分钟充至 50%"，均为官方技术规格原文。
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

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

V_S50 = "https://www.vivo.com.cn/vivo/param/s50"
V_Z10P = "https://www.vivo.com.cn/vivo/param/iqooz10turboplus"
A_SPEC = "https://support.apple.com/zh-cn/111828"
A_NEWS = "https://www.apple.com.cn/newsroom/2023/09/apple-unveils-iphone-15-pro-and-iphone-15-pro-max/"

BATCH: dict[str, dict] = {
    "vivo-s50": {
        "name": "vivo S50",
        "patch": {
            "display": "6.59 英寸 AMOLED · 2750×1260 · 最高 120Hz",
            "chip": "高通第三代骁龙 8s",
            "camera": "5000 万像素索尼超防抖大底主摄 + 5000 万像素索尼大底潜望长焦 + 110° 超视野低畸变超广角；前置 5000 万像素",
            "battery": "6500mAh（典型，单电芯）",
            "charging": "90W 有线闪充（官方页未列无线充电）",
            "weight": "约 197g（告白）/ 约 196g（深空黑、灵感紫、悠悠蓝）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB",
            "launchMonth": "2025-12",
            "launchDateDisplay": "2025年12月",
            "source": V_S50,
            "sourceName": "vivo 官方 S50 规格参数页",
            "priceCN": 2999,
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": V_S50,
            "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": ("6.59 英寸 AMOLED · 2750×1260 · 最高 120Hz",
                     "参数页「屏幕显示」：尺寸 6.59英寸；分辨率 2750 × 1260；屏幕材质 AMOLED；刷新率 最高支持120Hz。",
                     V_S50, ["6.59英寸", "2750 × 1260", "屏幕材质 AMOLED", "最高支持120Hz"]),
            "处理器": ("高通第三代骁龙 8s",
                       "参数页「处理器」：CPU型号 高通第三代骁龙 8s 移动平台。",
                       V_S50, ["CPU型号 高通第三代骁龙 8s 移动平台"]),
            "影像": ("5000 万像素索尼超防抖大底主摄 + 5000 万像素索尼大底潜望长焦 + 110° 超视野低畸变超广角；前置 5000 万像素",
                     "参数页「拍摄功能」：后置三摄为 5000 万索尼超防抖大底主摄、5000 万索尼大底潜望长焦、110° 超视野低畸变超广角；前置 5000 万像素。",
                     V_S50, ["5000 万索尼超防抖大底主摄", "5000 万索尼大底潜望长焦", "前置摄像头像素 5000万像素"]),
            "电池": ("6500mAh（典型，单电芯）",
                     "参数页「电池信息」：典型容量 6500mAh（3.80V）。",
                     V_S50, ["典型容量：6500mAh"]),
            "充电": ("90W 有线闪充（官方页未列无线充电）",
                     "参数页「充电规格」：90W 有线闪充；同页未列出无线充电规格。",
                     V_S50, ["90W有线闪充"]),
            "重量": ("约 197g（告白）/ 约 196g（深空黑、灵感紫、悠悠蓝）",
                     "参数页「物理规格」：告白约 197g；深空黑、灵感紫、悠悠蓝约 196g。",
                     V_S50, ["告白:约197g", "深空黑、灵感紫、悠悠蓝:约196g"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB",
                         "参数页「建议零售价」按容量列出四种组合。",
                         V_S50, ["12GB+256GB）：2999.00元", "16GB+512GB）：3599.00元"]),
            "正式发布/开售日期": ("2025年12月", "参数页「上市时间」：2025年12月。", V_S50, ["上市时间 2025年12月"]),
            "官方首发起售价": ("¥2,999（12GB+256GB）",
                               "参数页「建议零售价」：vivo S50（12GB+256GB）2999.00元（原库 3199 为第三方报价，已纠正）。",
                               V_S50, ["（12GB+256GB）：2999.00元"]),
        },
    },
    "iqoo-z10-turbo": {
        "name": "iQOO Z10 Turbo+",
        "patch": {
            "display": "6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
            "chip": "天玑 9400+",
            "camera": "5000 万像素索尼主摄（OIS）+ 800 万像素超广角；前置 1600 万像素",
            "battery": "8000mAh（典型，单电芯）",
            "charging": "90W 闪充（官方页未列无线充电）",
            "weight": "212g",
            "storage": "12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB",
            "launchMonth": "2025-08",
            "launchDateDisplay": "2025年8月",
            "source": V_Z10P,
            "sourceName": "vivo 官方 iQOO Z10 Turbo+ 规格参数页",
            "priceCN": 3199,
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": V_Z10P,
            "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": ("6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
                     "参数页「屏幕显示」：尺寸 6.78英寸；分辨率 2800x1260；屏幕材质 AMOLED；刷新率 最高支持144Hz。",
                     V_Z10P, ["6.78英寸", "2800x1260", "屏幕材质 AMOLED", "最高支持144Hz"]),
            "处理器": ("天玑 9400+", "参数页「处理器」：CPU型号 天玑 9400+。", V_Z10P, ["CPU型号 天玑 9400+"]),
            "影像": ("5000 万像素索尼主摄（OIS）+ 800 万像素超广角；前置 1600 万像素",
                     "参数页「拍摄功能」：后置为 5000 万像素索尼主摄（OIS）+ 800 万超广角；前置 1600 万像素。",
                     V_Z10P, ["5000 万像素索尼主摄（OIS）", "800 万超广角", "前置摄像头像素 1600万像素"]),
            "电池": ("8000mAh（典型，单电芯）",
                     "参数页「电池信息」：典型容量 8000mAh(3.79V)。",
                     V_Z10P, ["典型容量：8000mAh"]),
            "充电": ("90W 闪充（官方页未列无线充电）",
                     "参数页「充电规格」：90W 闪充；同页未列出无线充电规格。",
                     V_Z10P, ["90W 闪充"]),
            "重量": ("212g", "参数页「物理规格」：重量 212g。", V_Z10P, ["重量 212g"]),
            "容量组合": ("12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB",
                         "参数页「建议零售价」按容量列出四种组合。",
                         V_Z10P, ["12GB+256GB：3199.00元", "16GB+512GB：4099.00元"]),
            "正式发布/开售日期": ("2025年8月", "参数页「上市时间」：2025年8月。", V_Z10P, ["上市时间 2025年8月"]),
            "官方首发起售价": ("¥3,199（12GB+256GB）",
                               "参数页「建议零售价」：12GB+256GB 3199.00元（原库 3049 为第三方报价，已纠正）。",
                               V_Z10P, ["12GB+256GB：3199.00元"]),
        },
    },
    "apple-15pm": {
        "name": "iPhone 15 Pro Max",
        "patch": {
            "display": "6.7 英寸 OLED · 2796×1290 · ProMotion 最高 120Hz",
            "chip": "A17 Pro",
            "camera": "4800 万像素主摄 + 1200 万像素超广角 + 1200 万像素 5 倍长焦；前置 1200 万像素原深感",
            "battery": "官方未公布 mAh；视频播放最长 29 小时",
            "charging": "MagSafe 无线最高 15W / Qi2 最高 15W；约 30 分钟充至 50%",
            "weight": "221 克",
            "storage": "256GB / 512GB / 1TB",
            "launchMonth": "2023-09",
            "launchDateDisplay": "2023年9月22日起发售（9月15日预购）",
            "source": A_SPEC,
            "sourceName": "Apple 官方技术规格页",
            "priceCN": 9999,
            "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（256GB），非当前售价",
            "priceSource": A_NEWS,
            "priceSourceName": "Apple 中国新闻稿",
        },
        "fields": {
            "屏幕": ("6.7 英寸 OLED · 2796×1290 · ProMotion 最高 120Hz",
                     "技术规格页「显示屏」：超视网膜 XDR 显示屏 6.7 英寸 OLED 全面屏；2796 x 1290 像素分辨率；ProMotion 自适应刷新率最高 120Hz。",
                     A_SPEC, ["6.7 英寸 (对角线) OLED 全面屏", "2796 x 1290 像素分辨率", " ProMotion 自适应刷新率技术，最高可达 120Hz"]),
            "处理器": ("A17 Pro", "技术规格页「芯片」：A17 Pro 芯片。", A_SPEC, ["A17 Pro 芯片"]),
            "影像": ("4800 万像素主摄 + 1200 万像素超广角 + 1200 万像素 5 倍长焦；前置 1200 万像素原深感",
                     "技术规格页「摄像头」：4800 万像素主摄、1200 万像素超广角、1200 万像素 5 倍长焦；5 倍光学变焦。",
                     A_SPEC, ["4800 万像素主摄", "1200 万像素 5 倍长焦", "5 倍光学变焦"]),
            "电池": ("官方未公布 mAh；视频播放最长 29 小时",
                     "技术规格页「电池与电源」：视频播放最长可达 29 小时，音频播放最长可达 95 小时。",
                     A_SPEC, ["最长可达 29 小时", "内置锂离子充电电池"]),
            "充电": ("MagSafe 无线最高 15W / Qi2 最高 15W；约 30 分钟充至 50%",
                     "技术规格页「电池与电源」：MagSafe 无线充电功率最高 15 瓦；Qi2 最高 15 瓦；可快速充电约 30 分钟最多充至 50%。",
                     A_SPEC, ["MagSafe 无线充电 (功率最高可达 15 瓦)", "约 30 分钟最多可充至 50%"]),
            "重量": ("221 克", "技术规格页「尺寸和重量」：重量 221 克。", A_SPEC, ["重量： 221 克"]),
            "容量组合": ("256GB / 512GB / 1TB", "技术规格页「容量」：256GB、512GB、1TB。", A_SPEC, ["256GB 512GB 1TB"]),
            "正式发布/开售日期": ("2023年9月22日起发售（9月15日预购）",
                                 "新闻稿：预购将于 9 月 15 日（周五）开启，9 月 22 日（周五）起正式发售。",
                                 A_NEWS, ["预购将于 9 月 15 日（周五）开启", "9 月 22 日（周五）起正式发售"]),
            "官方首发起售价": ("¥9,999（256GB）",
                               "新闻稿：iPhone 15 Pro Max 的起售价为 RMB 9,999，提供 256GB、512GB 和 1TB 存储容量。",
                               A_NEWS, ["iPhone 15 Pro Max 的起售价为 RMB 9,999"]),
        },
    },
}


def plain_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    urls = sorted({u for cfg in BATCH.values() for (_v, _e, u, _t) in cfg["fields"].values()})
    texts: dict[str, str] = {}
    for url in urls:
        try:
            texts[url] = plain_text(url)
        except Exception as exc:  # noqa: BLE001
            print(f"[中止] 抓取失败 {url}: {exc}")
            return 1
        print(f"[抓取] {url} → {len(texts[url])} 字符")

    for pid, cfg in BATCH.items():
        for field, (_v, _e, url, tokens) in cfg["fields"].items():
            missing = [t for t in tokens if t not in texts[url]]
            if missing:
                print(f"[中止] {pid} / {field}：页面里找不到 {missing}")
                return 1
        print(f"[核对] {pid} 九字段证据均命中官方页面原文")

    for pid, cfg in BATCH.items():
        p = index.get(pid)
        if not p:
            print(f"[跳过] 库里没有 {pid}")
            continue
        old_price = p.get("priceCN")
        p.update(cfg["patch"])
        p["fieldAudit"] = [
            {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
             "sourceUrl": u, "evidenceText": e, "note": "已核"}
            for f, (v, e, u, _t) in cfg["fields"].items()
        ]
        p["fieldExemptions"] = []
        p["auditStatus"] = "verified"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "verified"
        p["auditNotes"] = [
            f"{TODAY} 九字段逐项对照厂商官方页面复核，来源与原文证据写入 fieldAudit",
            f"{TODAY} 价格按官方口径纠正：{old_price} → {p.get('priceCN')}（原为第三方报价）",
        ]
        print(f"[写入] {pid} {p['name']} ¥{old_price} → ¥{p.get('priceCN')}，auditStatus=verified")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
