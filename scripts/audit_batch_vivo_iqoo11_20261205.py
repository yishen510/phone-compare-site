#!/usr/bin/env python3
"""字段核验：iQOO 11 / iQOO 10（补 ¥3,000–3,999 档，九字段全官方）。

vivo/iQOO 的 `param` 页是国内少见的「结构化官方参数表」，而且**直接带建议零售价**：
「建议零售价 全网通（V2243A）：iQOO 11（8GB+128GB）：3799.00元 …」。
所以这两台不需要媒体价档，九字段全走官方页。

两台都是 2022 年机型，早于国补政策，售价即首发价，不存在「国补后价」混淆。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-05"
VERIFIED = "verified_official_page_reviewed"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

BATCH = {
    "iqoo-z14361435912": {
        "name": "iQOO 11",
        "url": "https://www.vivo.com.cn/vivo/param/iqoo11",
        "titleToken": "iQOO 11 - vivo智能手机官方网站",
        "patch": {
            "display": "6.78 英寸 AMOLED · 3200×1440 · 最高 144Hz",
            "chip": "第二代骁龙8移动平台",
            "camera": "5000万像素 GN5 超感光主摄 + 1300万像素人像镜头 + 800万像素超广角；前置 1600万像素",
            "battery": "5000mAh（典型值，双电芯等效）",
            "charging": "120W 超快闪充",
            "weight": "208g（赛道版）/ 205g（传奇版、曼岛特别版）",
            "storage": "8GB+128GB / 8GB+256GB / 12GB+256GB / 16GB+256GB / 16GB+512GB",
            "os": "OriginOS 3（基于 Android 13）",
            "type": "游戏性能",
            "selling": "骁龙 8 Gen2 + 2K 144Hz 屏 + 120W 快充",
            "launchMonth": "2022-12",
            "launchDateDisplay": "2022年12月（官方规格页仅列月份）",
            "priceCN": 3799,
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（8GB+128GB），非当前售价",
            "quoteTargetStorage": "8GB+128GB",
        },
        "fields": {
            "屏幕": ("6.78 英寸 AMOLED · 3200×1440 · 最高 144Hz",
                     "参数页「屏幕显示」：尺寸 6.78英寸；分辨率 3200 × 1440；屏幕材质 AMOLED；刷新率 最高144Hz。",
                     ["6.78英寸", "3200 × 1440", "屏幕材质 AMOLED", "最高144Hz"]),
            "处理器": ("第二代骁龙8移动平台",
                       "参数页「处理器」：CPU型号 第二代骁龙8移动平台，八核，4nm，GPU Adreno 740。",
                       ["CPU型号 第二代骁龙8移动平台", "Adreno 740"]),
            "影像": ("5000万像素 GN5 超感光主摄 + 1300万像素人像镜头 + 800万像素超广角；前置 1600万像素",
                     "参数页「拍摄功能」：后置 5000万像素GN5 超感光主摄+1300万像素人像镜头+800万像素超广角镜头；前置 1600万像素。",
                     ["5000万像素GN5 超感光主摄+1300万像素人像镜头+800万像素超广角镜头", "前置摄像头像素 1600万像素"]),
            "电池": ("5000mAh（典型值，双电芯等效）",
                     "参数页「电池信息」：双电芯串联，典型容量 2500mAh(7.78V)，等效于5000mAh(3.89V)；额定等效 4880mAh。",
                     ["等效于5000mAh(3.89V)"]),
            "充电": ("120W 超快闪充", "参数页「充电规格」：120W 超快闪充。", ["充电规格 120W 超快闪充"]),
            "重量": ("208g（赛道版）/ 205g（传奇版、曼岛特别版）",
                     "参数页「物理规格」：重量 赛道版：208g 传奇版/曼岛特别版：205g。",
                     ["赛道版：208g 传奇版/曼岛特别版：205g"]),
            "容量组合": ("8GB+128GB / 8GB+256GB / 12GB+256GB / 16GB+256GB / 16GB+512GB",
                         "参数页「建议零售价」按容量列出 8GB+128GB、8GB+256GB、12GB+256GB、16GB+256GB、16GB+512GB 五种组合。",
                         ["iQOO 11（8GB+128GB）：3799.00元", "iQOO 11（8GB+256GB）：4099.00元",
                          "iQOO 11（12GB+256GB）：4399.00元", "iQOO 11（16GB+256GB）：4699.00元",
                          "iQOO 11（16GB+512GB）：4999.00元"]),
            "正式发布/开售日期": ("2022年12月",
                                 "参数页「上市时间」：2022年12月（官方只给到月份）。",
                                 ["上市时间 2022年12月"]),
            "官方首发起售价": ("¥3,799（8GB+128GB）",
                               "参数页「建议零售价」：iQOO 11（8GB+128GB）：3799.00元。",
                               ["iQOO 11（8GB+128GB）：3799.00元"]),
        },
    },
    "iqoo-z14131412273": {
        "name": "iQOO 10",
        "url": "https://www.vivo.com.cn/vivo/param/iqoo10",
        "titleToken": "iQOO 10 - vivo智能手机官方网站",
        "patch": {
            "display": "6.78 英寸 AMOLED · 2400×1080 · 最高 120Hz",
            "chip": "第一代骁龙 8+",
            "camera": "5000万像素 GN5 超感光主摄 + 1300万像素超广角微距 + 1200万像素 IMX663 专业人像；前置 1600万像素",
            "battery": "4700mAh（典型值，双电芯等效）",
            "charging": "120W 超快闪充",
            "weight": "206g（赛道版）/ 207g（传奇版、燃擎）/ 204g（曼岛特别版、赛道特别版）",
            "storage": "8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB / 16GB+256GB",
            "os": "OriginOS Ocean（基于 Android 12）",
            "type": "游戏性能",
            "selling": "骁龙 8+ + 120W 快充 + 自研 V1+ 芯片",
            "launchMonth": "2022-07",
            "launchDateDisplay": "2022年7月（官方规格页仅列月份）",
            "priceCN": 3699,
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（8GB+128GB），非当前售价",
            "quoteTargetStorage": "8GB+128GB",
        },
        "fields": {
            "屏幕": ("6.78 英寸 AMOLED · 2400×1080 · 最高 120Hz",
                     "参数页「屏幕显示」：尺寸 6.78英寸；分辨率 2400×1080；屏幕材质 AMOLED；刷新率 最高120Hz。",
                     ["6.78英寸", "2400×1080", "屏幕材质 AMOLED", "最高120Hz"]),
            "处理器": ("第一代骁龙 8+",
                       "参数页「处理器」：CPU型号 第一代骁龙 8+，八核，4nm，GPU Adreno730。",
                       ["CPU型号 第一代骁龙 8+", "Adreno730"]),
            "影像": ("5000万像素 GN5 超感光主摄 + 1300万像素超广角微距 + 1200万像素 IMX663 专业人像；前置 1600万像素",
                     "参数页「拍摄功能」：后置 5000万像素GN5 超感光主摄 + 1300万像素超广角微距镜头 + 1200万像素 IMX663 专业人像镜头；前置 1600万像素。",
                     ["5000万像素GN5 超感光主摄 + 1300万像素超广角微距镜头 + 1200万像素 IMX663 专业人像镜头",
                      "前置摄像头像素 1600万像素"]),
            "电池": ("4700mAh（典型值，双电芯等效）",
                     "参数页「电池信息」：双电芯，典型容量 2350mAh（7.74V），等效于4700mAh（3.87V）；额定等效 4550mAh。",
                     ["等效于4700mAh（3.87V）"]),
            "充电": ("120W 超快闪充", "参数页「充电规格」：120W 超快闪充。", ["充电规格 120W 超快闪充"]),
            "重量": ("206g（赛道版）/ 207g（传奇版、燃擎）/ 204g（曼岛特别版、赛道特别版）",
                     "参数页「物理规格」：重量 赛道版：206g 传奇版、燃擎：207g 曼岛特别版、赛道特别版：204g。",
                     ["赛道版：206g 传奇版、燃擎：207g 曼岛特别版、赛道特别版：204g"]),
            "容量组合": ("8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB / 16GB+256GB",
                         "参数页「建议零售价」按容量列出 8GB+128GB、8GB+256GB、12GB+256GB、12GB+512GB、16GB+256GB 五种组合。",
                         ["iQOO 10（8GB+128GB）：3699.00元", "iQOO 10（8GB+256GB）：3999.00元",
                          "iQOO 10（12GB+256GB）：4299.00元", "iQOO 10（12GB+512GB）：4699.00元",
                          "iQOO 10（16GB+256GB）：4699.00元"]),
            "正式发布/开售日期": ("2022年7月",
                                 "参数页「上市时间」：2022年7月（官方只给到月份）。",
                                 ["上市时间 2022年7月"]),
            "官方首发起售价": ("¥3,699（8GB+128GB）",
                               "参数页「建议零售价」：iQOO 10（8GB+128GB）：3699.00元。",
                               ["iQOO 10（8GB+128GB）：3699.00元"]),
        },
    },
}


def text_of(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", body)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    missing = [pid for pid in BATCH if pid not in index]
    if missing:
        print(f"[中止] 库里缺这些 id：{missing}")
        return 1

    texts: dict[str, str] = {}
    for pid, cfg in BATCH.items():
        t = text_of(cfg["url"])
        texts[pid] = t
        print(f"[抓取] {cfg['url']} → {len(t)} 字符")
        # 防串号：标题必须是这一台，参数页之间结构一样，抓错页会静默通过
        if cfg["titleToken"] not in t:
            print(f"[中止] {pid} 页面标题不是 {cfg['name']}，疑似抓错页")
            return 1
        for field, (_v, _e, tokens) in cfg["fields"].items():
            miss = [x for x in tokens if x not in t]
            if miss:
                print(f"[中止] {pid} / {field}：参数页找不到 {miss}")
                return 1
        print(f"[核对] {pid} 九字段证据均命中 vivo 官方参数页原文")

    for pid, cfg in BATCH.items():
        p = index[pid]
        old = p.get("priceCN")
        p.update(cfg["patch"])
        p["source"] = cfg["url"]
        p["sourceName"] = "vivo/iQOO 中国官网参数页（含建议零售价）"
        p["priceSource"] = cfg["url"]
        p["priceSourceName"] = "vivo/iQOO 中国官网参数页「建议零售价」"
        p["storageOptions"] = [s.strip() for s in cfg["patch"]["storage"].split("/")]
        p["auditStatus"] = "verified"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "verified"
        p["fieldAudit"] = [
            {"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
             "sourceUrl": cfg["url"], "evidenceText": evidence, "note": "已核"}
            for field, (value, evidence, _t) in cfg["fields"].items()
        ]
        p["fieldExemptions"] = []
        p["auditNotes"] = [
            f"{TODAY} 九字段逐项对照 vivo/iQOO 官网参数页复核（该页自带「建议零售价」与「上市时间」）",
            f"{TODAY} 价格取参数页「建议零售价」的最低容量档 {cfg['patch']['quoteTargetStorage']}，非当前售价",
            f"{TODAY} 该机 2022 年发布，早于国补政策，官方建议零售价即首发价",
        ]
        print(f"[写入] {pid} {p['name']} ¥{old} → ¥{p['priceCN']}，auditStatus=verified")

    expected = {"iqoo-z14361435912": 3799, "iqoo-z14131412273": 3699}
    for pid, want in expected.items():
        if index[pid].get("priceCN") != want:
            print(f"[中止] 写入后价格校验失败：{pid} 期望 {want}，实际 {index[pid].get('priceCN')}")
            return 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成] iQOO 11 / iQOO 10 已按九字段全官方口径入库")
    return 0


if __name__ == "__main__":
    sys.exit(main())
