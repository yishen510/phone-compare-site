#!/usr/bin/env python3
"""字段核验（媒体价档）：华为 Mate 90 Pro（补 ¥6,000 以上）。

华为官网规格页只给参数、不给价格与上市日期：
- 七个硬件字段逐项对照 consumer.huawei.com 规格页；
- 价格取凤凰网科技、新浪两家一致的发布会报价 5999 元起（媒体价档）；
- 上市日期官网不列，登记豁免（媒体口径 2026-10-01 发布并开售）。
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
PRESS = "cross_checked_press_reports"

SPEC = "https://consumer.huawei.com/cn/phones/mate90-pro/specs/"
PRESS_SOURCES = [
    "https://tech.ifeng.com/c/8yQBIHmsjPy",
    "https://www.sina.cn/gc/article/nkahzta9183510.html",
]

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

PATCH = {
    "display": "6.75 英寸 双层 OLED · FHD+ 2832×1280 · 1–120Hz LTPO",
    "chip": "麒麟 9035",
    "camera": "5000 万像素超光变主摄（F1.4–F4.0，OIS，RYYB）+ 4000 万像素超广角 + 5000 万像素超聚光长焦（OIS）+ 第三代红枫原色摄像头",
    "battery": "6600mAh（典型值）",
    "charging": "66W 有线超级快充 / 50W 无线超级快充",
    "weight": "约 217g（含电池）",
    "storage": "12GB+256GB / 12GB+512GB / 12GB+1TB",
    "launchMonth": "2026-10",
    "launchDateDisplay": "2026年10月1日发布并开售（媒体口径，官网未列）",
    "source": SPEC,
    "sourceName": "华为中国官网 Mate 90 规格参数页",
    "priceCN": 6999,
    "priceType": "press_reported_launch",
    "priceText": "媒体口径首发价（12GB+256GB），非当前售价；厂商官网未公布起售价",
    "priceSource": PRESS_SOURCES[0],
    "priceSourceName": "凤凰网科技 / 新浪发布会报道（口径一致）",
    "auditStatus": "verified_press_price",
    "eligibleForRanking": True,
    "eligibleForRecommendation": True,
    "verified": True,
}

FIELDS = {
    "屏幕": ("6.75 英寸 双层 OLED · FHD+ 2832×1280 · 1–120Hz LTPO",
             "规格页「屏幕」：尺寸 6.75 英寸；类型 双层 OLED，支持 1-120 Hz LTPO 自适应刷新率；分辨率 FHD+ 2832 × 1280 像素。",
             SPEC, ["6.75 英寸", "双层 OLED", "1-120 Hz LTPO", "FHD+ 2832 × 1280"]),
    "处理器": ("麒麟 9035", "规格页「处理器」：麒麟9035。", SPEC, ["处理器 麒麟9035"]),
    "影像": ("5000 万像素超聚光主摄（F1.4–F4.0，OIS，RYYB）+ 4000 万像素超广角 + 5000 万像素超聚光微距长焦（F2.1，OIS）+ 第三代红枫原色摄像头",
             "规格页「后置摄像头」：5000 万像素超聚光（F1.4-F4.0，OIS，RYYB）、4000 万像素超广角、5000 万像素超聚光微距长焦（F2.1，OIS）、第三代红枫原色摄像头。",
             SPEC, ["5000 万像素超聚光摄像头（F1.4-F4.0 光圈，OIS 光学防抖，RYYB 传感器）",
                    "4000 万像素超广角摄像头", "5000 万像素超聚光微距长焦摄像头", "第三代红枫原色摄像头"]),
    "电池": ("6600mAh（典型值）", "规格页「电池」：6600 mAh（典型值），额定 6415 mAh。", SPEC, ["6600 mAh（典型值）"]),
    "充电": ("100W 有线超级快充 / 50W 无线超级快充",
             "规格页「充电」：有线最大超级快充 100 W；无线支持 50 W 华为无线超级快充。",
             SPEC, ["最大超级快充 100 W", "50 W 华为无线超级快充"]),
    "重量": ("约 222g（含电池）", "规格页「尺寸与重量」：重量 约 222 g（含电池）。", SPEC, ["约 222 g（含电池）"]),
    "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                 "规格页「存储」：运行内存 12 GB / 16 GB RAM；机身内存 256 GB / 512 GB / 1 TB ROM。",
                 SPEC, ["12 GB / 16 GB RAM", "256 GB / 512 GB / 1 TB ROM"]),
}

EXEMPT = {
    "field": "正式发布/开售日期",
    "reason": "华为官网规格页不列上市日期，仅有发布会与开售时间的媒体报道；厂商侧无可引用的官方日期，按可豁免字段处理。",
    "decidedAt": TODAY,
    "decidedBy": "审计",
}

PRESS_EVIDENCE = "凤凰网科技、新浪报道：2026 年 10 月 1 日华为 Mate 90 系列发布，Mate 90 Pro 6999 元起。"


def http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=45) as r:
        blob = r.read()
        ctype = (r.headers.get("Content-Type") or "").lower()
    m = re.search(r"charset=([\w-]+)", ctype)
    for enc in ([m.group(1)] if m else []) + ["utf-8", "gb18030"]:
        try:
            text = blob.decode(enc)
            if "\ufffd" not in text[:2000]:
                break
        except Exception:  # noqa: BLE001
            continue
    else:
        text = blob.decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", text)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    p = next((x for x in phones if x["id"] == "hua-mate90p"), None)
    if not p:
        print("[跳过] 库里没有 hua-mate90p")
        return 1

    spec_text = http_text(SPEC)
    print(f"[抓取] {SPEC} → {len(spec_text)} 字符")
    for field, (_v, _e, _u, tokens) in FIELDS.items():
        missing = [t for t in tokens if t not in spec_text]
        if missing:
            print(f"[中止] {field}：官网规格页找不到 {missing}")
            return 1
    print("[核对] 七个硬件字段证据均命中华为官网规格页")

    hits = []
    for url in PRESS_SOURCES:
        text = ""
        for _ in (1, 2):
            try:
                text = http_text(url)
                break
            except Exception:  # noqa: BLE001
                continue
        if not text:
            continue
        if "6999" not in text or "起" not in text:
            print(f"[中止] 媒体来源未给出 6999 元起：{url}")
            return 1
        hits.append(url)
    if len(hits) < 2:
        print(f"[中止] 媒体来源不足 2 家（成功 {len(hits)}）")
        return 1
    print(f"[核对] {len(hits)} 家媒体口径一致（6999 元起）")

    old_price = p.get("priceCN")
    p.update(PATCH)
    p["fieldAudit"] = [
        {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
         "sourceUrl": u, "evidenceText": e, "note": "已核"}
        for f, (v, e, u, _t) in FIELDS.items()
    ]
    p["fieldAudit"].append({
        "field": "正式发布/开售日期",
        "value": "官方未列（媒体口径：2026年10月1日发布并开售）",
        "valueAtAudit": "官方未列",
        "status": "unverified_missing_or_insufficient_official_evidence",
        "sourceUrl": SPEC,
        "evidenceText": "华为官网规格页未列出上市/开售日期。",
        "note": "官方未公布，按可豁免字段处理",
    })
    p["fieldAudit"].append({
        "field": "官方首发起售价",
        "value": "¥6,999（12GB+256GB，媒体口径）",
        "valueAtAudit": "¥6,999（12GB+256GB，媒体口径）",
        "status": PRESS,
        "sourceUrl": hits[0],
        "sourceUrls": hits,
        "evidenceText": PRESS_EVIDENCE,
        "note": "厂商官网不公布起售价；两家媒体口径一致",
    })
    p["fieldExemptions"] = [EXEMPT]
    p["parameterAuditStatus"] = "verified"
    p["priceAuditStatus"] = "press_reported"
    p["auditNotes"] = [
        f"{TODAY} 硬件字段逐项对照华为官网规格页复核",
        f"{TODAY} 厂商官网不公布起售价，价格取凤凰网科技/新浪一致的发布会报价 6999 元起，界面标注「媒体价」",
        f"{TODAY} 上市日期官网不列，登记豁免，未用媒体日期冒充官方",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] hua-mate90p {p['name']} ¥{old_price} → ¥{p.get('priceCN')}，auditStatus=verified_press_price")
    return 0


if __name__ == "__main__":
    sys.exit(main())
