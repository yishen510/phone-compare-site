#!/usr/bin/env python3
"""字段核验：vivo 官方参数页补齐两档价位（iQOO 13 / vivo X300）。

背景：¥3,000–3,999 与 ¥4,000–4,999 两档缺的不是价格，而是"官方页面逐字段复核"。
库里这两台早有官方价，审计记录却停在 cross_checked_secondary_source（第三方交叉核对），
按准入规则不算通过。这里用厂商自己的参数页逐项复核九字段并写入证据。

防呆：写库前先抓一次页面，断言每条证据引用的原文片段确实出现在页面里；
页面改版或取不到就整体中止，宁可不过审也不写没核对过的内容。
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
TODAY = "2026-12-02"
VERIFIED = "verified_official_page_reviewed"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}


def plain_text(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


BATCH: dict[str, dict] = {
    "iqoo-13": {
        "name": "iQOO 13",
        "url": "https://www.vivo.com.cn/vivo/param/iqoo13",
        "patch": {
            "display": "6.82 英寸 AMOLED · 3168×1440 · 最高 144Hz",
            "chip": "骁龙 8 至尊版移动平台",
            "camera": "5000 万像素超感光 VCS 仿生旗舰主摄 + 5000 万像素长焦 + 5000 万像素超广角；前置 3200 万像素",
            "battery": "6150mAh（典型，双电芯等效）",
            "charging": "120W 有线快充（官方页未列无线充电）",
            "weight": "207g（赛道版）/ 213g（传奇版、纳多灰、曼岛）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2024-10",
            "launchDateDisplay": "2024年10月",
            "source": "https://www.vivo.com.cn/vivo/param/iqoo13",
            "sourceName": "vivo 官方 iQOO 13 规格参数页",
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": "https://www.vivo.com.cn/vivo/param/iqoo13",
            "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": (
                "6.82 英寸 AMOLED · 3168×1440 · 最高 144Hz",
                "参数页「屏幕显示」：尺寸 6.82英寸；分辨率 3168 x 1440；屏幕材质 AMOLED；刷新率 最高支持144Hz。",
                ["6.82英寸", "3168 x 1440", "屏幕材质 AMOLED", "最高支持144Hz"],
            ),
            "处理器": (
                "骁龙 8 至尊版移动平台",
                "参数页「处理器」：CPU型号 骁龙8至尊版移动平台。",
                ["CPU型号 骁龙8至尊版移动平台"],
            ),
            "影像": (
                "5000 万像素超感光 VCS 仿生旗舰主摄 + 5000 万像素长焦 + 5000 万像素超广角；前置 3200 万像素",
                "参数页「拍摄功能」：后置三摄为 5000 万像素超感光VCS仿生旗舰主摄 + 5000 万像素长焦 + 5000 万像素超广角；前置 3200 万像素。",
                ["超感光VCS仿生旗舰主摄", "5000万像素 长焦镜头", "前置摄像头像素 3200万像素"],
            ),
            "电池": (
                "6150mAh（典型，双电芯等效）",
                "参数页「电池信息」：典型容量 3075mAh(7.68V)，等效于 6150mAh(3.84V)。",
                ["等效于6150mAh"],
            ),
            "充电": (
                "120W 有线快充（官方页未列无线充电）",
                "参数页「充电规格」：120W 超快闪充；同页未列出无线充电规格。",
                ["120W超快闪充"],
            ),
            "重量": (
                "207g（赛道版）/ 213g（传奇版、纳多灰、曼岛）",
                "参数页「物理规格」：重量 赛道版 207g，传奇版、纳多灰、曼岛 213g。",
                ["赛道版：207g", "曼岛：213g"],
            ),
            "容量组合": (
                "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                "参数页「建议零售价」按容量列出 12GB+256GB、12GB+512GB、16GB+256GB、16GB+512GB、16GB+1TB 五种组合。",
                ["12GB+256GB：3999.00元", "16GB+1TB：5199.00元"],
            ),
            "正式发布/开售日期": (
                "2024年10月",
                "参数页「上市时间」：2024年10月。",
                ["上市时间 2024年10月"],
            ),
            "官方首发起售价": (
                "¥3,999（12GB+256GB）",
                "参数页「建议零售价」：12GB+256GB：3999.00元。",
                ["12GB+256GB：3999.00元"],
            ),
        },
    },
    "iqoo-neo10p": {
        "name": "iQOO Neo10 Pro",
        "url": "https://www.vivo.com.cn/vivo/param/iqooneo10pro",
        "patch": {
            "display": "6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
            "chip": "天玑 9400",
            "camera": "5000 万像素 IMX921 索尼大底主摄 + 5000 万像素旗舰级超广角；前置 1600 万像素",
            "battery": "6100mAh（典型，双电芯等效）",
            "charging": "120W 有线快充（官方页未列无线充电）",
            "weight": "199g（疾影黑）/ 206g（驰光白、拉力橙）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2024-11",
            "launchDateDisplay": "2024年11月",
            "source": "https://www.vivo.com.cn/vivo/param/iqooneo10pro",
            "sourceName": "vivo 官方 iQOO Neo10 Pro 规格参数页",
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": "https://www.vivo.com.cn/vivo/param/iqooneo10pro",
            "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": (
                "6.78 英寸 AMOLED · 2800×1260 · 最高 144Hz",
                "参数页「屏幕显示」：尺寸 6.78英寸；分辨率 2800x1260；屏幕材质 AMOLED；刷新率 最高支持144Hz。",
                ["6.78英寸", "2800x1260", "屏幕材质 AMOLED", "最高支持144Hz"],
            ),
            "处理器": (
                "天玑 9400",
                "参数页「处理器」：CPU型号 天玑 9400。",
                ["CPU型号 天玑 9400"],
            ),
            "影像": (
                "5000 万像素 IMX921 索尼大底主摄 + 5000 万像素旗舰级超广角；前置 1600 万像素",
                "参数页「拍摄功能」：后置为 5000 万像素 IMX921 索尼大底主摄 + 5000 万像素旗舰级超广角；前置 1600 万像素。",
                ["IMX921 索尼大底主摄", "5000万像素旗舰级超广角镜头", "前置摄像头像素 1600万像素"],
            ),
            "电池": (
                "6100mAh（典型，双电芯等效）",
                "参数页「电池信息」：典型容量 3050mAh(7.68V)，等效于 6100mAh(3.84V)。",
                ["等效于6100mAh"],
            ),
            "充电": (
                "120W 有线快充（官方页未列无线充电）",
                "参数页「充电规格」：120W 超快闪充；同页未列出无线充电规格。",
                ["120W超快闪充"],
            ),
            "重量": (
                "199g（疾影黑）/ 206g（驰光白、拉力橙）",
                "参数页「物理规格」：重量 疾影黑 199g，驰光白、拉力橙 206g。",
                ["疾影黑：199g", "驰光白、拉力橙：206g"],
            ),
            "容量组合": (
                "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                "参数页「建议零售价」按容量列出五种组合，与 RAM/ROM 规格一致。",
                ["12GB+256GB：3199.00元", "16GB+1TB：4299.00元"],
            ),
            "正式发布/开售日期": (
                "2024年11月",
                "参数页「上市时间」：2024年11月。",
                ["上市时间 2024年11月"],
            ),
            "官方首发起售价": (
                "¥3,199（12GB+256GB）",
                "参数页「建议零售价」：12GB+256GB：3199.00元。",
                ["12GB+256GB：3199.00元"],
            ),
        },
    },
    "vivo-x300": {
        "name": "vivo X300",
        "url": "https://www.vivo.com.cn/vivo/param/x300",
        "price_url": "https://www.vivo.com.cn/brand/news/detail?id=1336",
        "patch": {
            "display": "6.31 英寸 AMOLED · 2640×1216 · 1–120Hz",
            "chip": "天玑 9500",
            "camera": "2 亿像素蔡司超级主摄 + 5000 万像素蔡司 APO 超级长焦 + 5000 万像素蔡司超视野超广角；前置 5000 万像素",
            "battery": "6040mAh（典型）",
            "charging": "90W 有线 / 40W 无线",
            "weight": "190g",
            "storage": "12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2025-10",
            "launchDateDisplay": "2025年10月（官方新闻稿：10月17日开售）",
            "source": "https://www.vivo.com.cn/vivo/param/x300",
            "sourceName": "vivo 官方 X300 规格参数页",
            "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（12GB+256GB），非当前售价",
            "priceSource": "https://www.vivo.com.cn/brand/news/detail?id=1336",
            "priceSourceName": "vivo 官方新闻稿（2025-10-13 发布会）",
        },
        "fields": {
            "屏幕": (
                "6.31 英寸 AMOLED · 2640×1216 · 1–120Hz",
                "参数页「屏幕显示」：尺寸 6.31英寸；分辨率 2640 x 1216；屏幕材质 AMOLED；刷新率 1-120Hz。",
                ["6.31英寸", "2640 x 1216", "屏幕材质 AMOLED", "1-120Hz"],
            ),
            "处理器": (
                "天玑 9500",
                "参数页「处理器」：CPU型号 天玑 9500。",
                ["CPU型号 天玑 9500"],
            ),
            "影像": (
                "2 亿像素蔡司超级主摄 + 5000 万像素蔡司 APO 超级长焦 + 5000 万像素蔡司超视野超广角；前置 5000 万像素",
                "参数页「拍摄功能」：后置为 2 亿像素蔡司超级主摄、5000 万像素蔡司 APO 超级长焦、5000 万像素蔡司超视野超广角；前置 5000 万像素。",
                ["2亿像素蔡司超级主摄", "蔡司APO超级长焦", "前置摄像头像素 5000万像素"],
            ),
            "电池": (
                "6040mAh（典型）",
                "参数页「电池信息」：典型容量 6040mAh(3.77V)。",
                ["典型容量：6040mAh"],
            ),
            "充电": (
                "90W 有线 / 40W 无线",
                "参数页「充电规格」：90W 有线闪充 & 40W 无线闪充。",
                ["90W有线闪充&40W无线闪充"],
            ),
            "重量": (
                "190g",
                "参数页「物理规格」：重量 190g。",
                ["重量 190g"],
            ),
            "容量组合": (
                "12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                "参数页「建议零售价」按容量列出 12GB+256GB、16GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB 五种组合。",
                ["12GB+256GB", "16GB+512GB", "16GB+1TB"],
            ),
            "正式发布/开售日期": (
                "2025年10月",
                "参数页「上市时间」：2025年10月；官方新闻稿写明 10 月 17 日正式发售。",
                ["上市时间 2025年10月"],
            ),
            "官方首发起售价": (
                "¥4,399（12GB+256GB）",
                "官方新闻稿《巨出片 出巨片，vivo X300 系列发布，售价 4399 元起》：vivo X300 起售价 4399 元。",
                ["起售价4399元"],
            ),
        },
    },
}


def main() -> int:
    if not DB.exists():
        print("找不到 data/phones.json")
        return 1
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    # 先把两页抓下来并核对证据片段，任何一条对不上就中止
    pages: dict[str, str] = {}
    for pid, cfg in BATCH.items():
        for label, url in (("规格页", cfg["url"]), ("价格页", cfg.get("price_url"))):
            if url and url not in pages:
                try:
                    pages[url] = plain_text(url)
                except Exception as exc:  # noqa: BLE001
                    print(f"[中止] {pid} {label}抓取失败：{url} → {exc}")
                    return 1
    for pid, cfg in BATCH.items():
        for field, (_, evidence, tokens) in cfg["fields"].items():
            url = cfg["price_url"] if field == "官方首发起售价" and cfg.get("price_url") else cfg["url"]
            text = pages[url]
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
        audit = []
        for field, (value, evidence, _tokens) in cfg["fields"].items():
            url = cfg["price_url"] if field == "官方首发起售价" and cfg.get("price_url") else cfg["url"]
            audit.append({
                "field": field,
                "value": value,
                "valueAtAudit": value,
                "status": VERIFIED,
                "sourceUrl": url,
                "evidenceText": evidence,
                "note": "已核",
            })
        p["fieldAudit"] = audit
        p["fieldExemptions"] = []
        p["auditStatus"] = "verified"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "verified"
        p["auditNotes"] = [
            f"{TODAY} 九字段逐项对照 vivo 官方参数页复核，来源与原文证据写入 fieldAudit",
            f"{TODAY} 首发价与容量组合取自官方页「建议零售价」栏；X300 采用官方新闻稿口径的 4399 元起",
            f"{TODAY} 官方页未列无线充电的机型，充电字段按「有线功率 + 官方页未列无线」如实记录",
        ]
        changed.append((pid, p["name"], p.get("priceCN")))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for pid, name, price in changed:
        print(f"[写入] {pid} {name} ¥{price} → auditStatus=verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
