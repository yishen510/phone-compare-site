#!/usr/bin/env python3
"""字段核验第二批：继续补 ¥3,000–3,999 档（vivo X100 / iQOO 12）。

第一轮补完该档只有 3 台，仍是最薄的一档。这一轮再补两台同档机型，
来源同样只用厂商自己的参数页（vivo 官网），逐字段写入证据。

为什么选这两台：同档里价格来源落在厂商域名的候选有 9 台，但多数官方页
要么是纯 JS 渲染（一加/小米商城），要么缺上市日期与价格（OPPO 规格页），
vivo 参数页是少数把九项字段（含建议零售价、上市时间）放在同一页的。
小米 14 的 mi.com/specs 实测抓不到正文，故不纳入。

防呆同上一批：写库前先抓页面，断言每条证据引用的原文片段存在，缺一条即整体中止。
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
    "vivo-x100": {
        "name": "vivo X100",
        "url": "https://www.vivo.com.cn/vivo/param/x100",
        "patch": {
            "display": "6.78 英寸 AMOLED · 2800×1260 · 最高 120Hz",
            "chip": "天玑 9300",
            "camera": "5000 万像素超感光 VCS 仿生主摄 + 6400 万像素蔡司超级长焦 + 5000 万像素超视野超广角；前置 3200 万像素",
            "battery": "5000mAh（典型，双电芯等效）",
            "charging": "120W 闪充（官方页未列无线充电）",
            "weight": "约 206g（辰夜黑、星迹蓝、白月光）/ 约 202g（落日橙）",
            "storage": "12GB+256GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2023-11",
            "launchDateDisplay": "2023年11月",
            "source": "https://www.vivo.com.cn/vivo/param/x100",
            "sourceName": "vivo 官方 X100 规格参数页",
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": "https://www.vivo.com.cn/vivo/param/x100",
            "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": (
                "6.78 英寸 AMOLED · 2800×1260 · 最高 120Hz",
                "参数页「屏幕显示」：尺寸 6.78英寸；分辨率 2800 × 1260；屏幕材质 AMOLED；刷新率 最高支持120Hz。",
                ["6.78英寸", "2800 × 1260", "屏幕材质 AMOLED", "最高支持120Hz"],
            ),
            "处理器": (
                "天玑 9300",
                "参数页「处理器」：CPU型号 天玑 9300。",
                ["CPU型号 天玑 9300"],
            ),
            "影像": (
                "5000 万像素超感光 VCS 仿生主摄 + 6400 万像素蔡司超级长焦 + 5000 万像素超视野超广角；前置 3200 万像素",
                "参数页「拍摄功能」：后置三摄为 5000 万像素超感光VCS仿生主摄、6400 万像素蔡司超级长焦、5000 万像素超视野超广角；前置 3200 万像素。",
                ["5000万像素超感光VCS仿生主摄", "6400万像素蔡司超级长焦", "前置摄像头像素 3200万像素"],
            ),
            "电池": (
                "5000mAh（典型，双电芯等效）",
                "参数页「电池信息」：典型容量 2500mAh(7.82V)，等效于 5000mAh(3.91V)。",
                ["等效于5000mAh"],
            ),
            "充电": (
                "120W 闪充（官方页未列无线充电）",
                "参数页「充电规格」：120W 闪充；同页未列出无线充电规格。",
                ["120W闪充"],
            ),
            "重量": (
                "约 206g（辰夜黑、星迹蓝、白月光）/ 约 202g（落日橙）",
                "参数页「物理规格」：重量 辰夜黑、星迹蓝、白月光约 206g，落日橙约 202g。",
                ["约206g", "约202g"],
            ),
            "容量组合": (
                "12GB+256GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                "参数页「建议零售价」按容量列出 12GB+256GB、16GB+256GB、16GB+512GB、16GB+1TB 四种组合。",
                ["16GB+256GB）：4299.00元", "16GB+1TB）：4999.00元"],
            ),
            "正式发布/开售日期": (
                "2023年11月",
                "参数页「上市时间」：2023年11月。",
                ["上市时间 2023年11月"],
            ),
            "官方首发起售价": (
                "¥3,999（12GB+256GB）",
                "参数页「建议零售价」：vivo X100（12GB+256GB）3999.00元。",
                ["（12GB+256GB）：3999.00元"],
            ),
        },
    },
    "iqoo-12": {
        "name": "iQOO 12",
        "url": "https://www.vivo.com.cn/vivo/param/iqoo12",
        "patch": {
            "display": "6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
            "chip": "第三代骁龙 8 移动平台",
            "camera": "5000 万像素 1/1.3 英寸追光主摄 + 6400 万像素潜望式长焦 + 5000 万像素超广角；前置 1600 万像素",
            "battery": "5000mAh（典型，双电芯等效）",
            "charging": "120W 超快闪充（官方页未列无线充电）",
            "weight": "203.7g（赛道版、传奇版）/ 198.5g（燃途）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2023-11",
            "launchDateDisplay": "2023年11月",
            "source": "https://www.vivo.com.cn/vivo/param/iqoo12",
            "sourceName": "vivo 官方 iQOO 12 规格参数页",
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB / 12GB+512GB 同为 3999 元），非当前售价",
            "priceSource": "https://www.vivo.com.cn/vivo/param/iqoo12",
            "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": (
                "6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
                "参数页「屏幕显示」：尺寸 6.78英寸；分辨率 2800 × 1260；屏幕材质 AMOLED；刷新率 最高支持144Hz。",
                ["6.78英寸", "2800 × 1260", "屏幕材质 AMOLED", "最高支持144Hz"],
            ),
            "处理器": (
                "第三代骁龙 8 移动平台",
                "参数页「处理器」：CPU型号 第三代骁龙8移动平台。",
                ["CPU型号 第三代骁龙8移动平台"],
            ),
            "影像": (
                "5000 万像素 1/1.3 英寸追光主摄 + 6400 万像素潜望式长焦 + 5000 万像素超广角；前置 1600 万像素",
                "参数页「拍摄功能」：后置三摄为 5000 万像素 1/1.3 英寸追光主摄、6400 万像素潜望式长焦、5000 万像素超广角；前置 1600 万像素。",
                ["1/1.3英寸 追光主摄", "6400万像素 潜望式长焦", "前置摄像头像素 1600万像素"],
            ),
            "电池": (
                "5000mAh（典型，双电芯等效）",
                "参数页「电池信息」：典型容量 2500mAh(7.82V)，等效于 5000mAh(3.91V)。",
                ["等效于5000mAh"],
            ),
            "充电": (
                "120W 超快闪充（官方页未列无线充电）",
                "参数页「充电规格」：120W 超快闪充；同页未列出无线充电规格。",
                ["120W 超快闪充"],
            ),
            "重量": (
                "203.7g（赛道版、传奇版）/ 198.5g（燃途）",
                "参数页「物理规格」：重量 赛道版/传奇版 203.7g，燃途 198.5g。",
                ["203.7g", "198.5g"],
            ),
            "容量组合": (
                "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                "参数页「建议零售价」按容量列出 12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB 四种组合。",
                ["12GB+512GB：3999.00元", "16GB+1TB：4699.00元"],
            ),
            "正式发布/开售日期": (
                "2023年11月",
                "参数页「上市时间」：2023年11月。",
                ["上市时间 2023年11月"],
            ),
            "官方首发起售价": (
                "¥3,999（12GB+256GB / 12GB+512GB）",
                "参数页「建议零售价」：12GB+256GB 与 12GB+512GB 均为 3999.00元。",
                ["12GB+256GB：3999.00元", "12GB+512GB：3999.00元"],
            ),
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
            f"{TODAY} 建议零售价与容量组合取自官方页同栏；价格口径为官方建议零售价，非当前成交价",
            f"{TODAY} 官方页未列无线充电的机型，充电字段按「有线功率 + 官方页未列无线」如实记录",
        ]
        changed.append((pid, p["name"], p.get("priceCN")))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for pid, name, price in changed:
        print(f"[写入] {pid} {name} ¥{price} → auditStatus=verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
