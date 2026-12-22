#!/usr/bin/env python3
"""HUAWEI 畅享 100：官网规格页（硬件）+ 产品页（麒麟8000S 与 ¥1399 起）+ 日期豁免（2026-12-22）。

官网规格页不列处理器（华为一贯口径），处理器取同厂商官网产品页原文「麒麟8000S 芯片」；
价格取官网产品页「¥ 1399 * 起」（官方页有效价，与同系列畅享 100 Pro 同源处理）。
运存厂商未公布，容量组合按官网「机身内存 128 GB / 256 GB」记。

用法：python scripts/audit_huawei_changxiang100_20261222.py
"""
from __future__ import annotations

import gzip
import json
import re
import ssl
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-22"
VERIFIED = "verified_official_page_reviewed"
SPEC_URL = "https://consumer.huawei.com/cn/phones/changxiang-100/specs/"
PROD_URL = "https://consumer.huawei.com/cn/phones/changxiang-100/"

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9",
}
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def text(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        b = r.read()
        if r.headers.get("Content-Encoding") == "gzip" or b[:2] == b"\x1f\x8b":
            b = gzip.decompress(b)
    h = b.decode("utf-8", "ignore")
    h = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", h)
    h = re.sub(r"<[^>]+>", "\n", h)
    return unescape(h)


def nows(s: str) -> str:
    return re.sub(r"\s+", "", s)


CASE = dict(
    id="huawei-changxiang-100", name="HUAWEI 畅享 100",
    display="6.56 英寸 LCD · 1612×720 · 90Hz",
    chip="麒麟8000S", camera="后置 1300 万像素（F1.8）；前置 800 万像素（F2.0）",
    battery="6100mAh（典型值）/ 6000mAh（额定值）", charging="40W 有线超级快充",
    weight="约 204 克（含电池）", os="HarmonyOS 7.0",
    combos=["128GB", "256GB"],
    price=1399,
    tokens=["6.56 英寸", "LCD，最高支持 90 Hz 刷新率，180 Hz 触控采样率", "HD+ 1612 × 720 像素",
            "1300 万像素摄像头（F1.8 光圈）", "800 万像素（F2.0 光圈）",
            "6100 mAh（典型值）", "*电池额定容量为 6000 mAh",
            "支持最大超级快充 40 W Turbo（10V/4A）", "约 204 g（含电池）",
            "HarmonyOS 7.0", "128 GB / 256 GB"],
)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: i for i, p in enumerate(data)}
    if CASE["id"] not in idx:
        print("[中止] 库内不存在", CASE["id"])
        return 1
    old = data[idx[CASE["id"]]]
    if old.get("name") != CASE["name"]:
        print("[中止] 名称不符", old.get("name"))
        return 1

    st = text(SPEC_URL)
    sn = nows(st)
    for tok in CASE["tokens"]:
        if nows(tok) not in sn:
            print("[中止] 规格页缺少 token：", tok)
            return 1
    pt = text(PROD_URL)
    pn = nows(pt)
    for tok in ["麒麟8000S芯片", "搭载麒麟8000S自研芯片", "¥1399", "起"]:
        if nows(tok) not in pn:
            print("[中止] 产品页缺少 token：", tok)
            return 1

    c = CASE
    p = dict(old)
    p.update({
        "id": c["id"], "brand": "Huawei", "name": c["name"],
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": " / ".join(c["combos"]) + "（厂商未公布运存）",
        "storageOptions": c["combos"], "os": c["os"],
        "priceCN": c["price"], "priceType": "official_launch_msrp",
        "priceText": "官方起售价 ¥1399（官网产品页「¥ 1399 * 起」；运存未公布）",
        "source": SPEC_URL, "sourceName": "华为官网 畅享 100 规格页",
        "priceSource": PROD_URL, "priceSourceName": "华为官网产品页（¥ 1399 起）",
        "announcementSource": PROD_URL,
        "verified": True, "auditStatus": "verified",
        "launchMonth": old.get("launchMonth") or "2026-10",
        "launchDateDisplay": "2026 年 10 月发布（媒体口径）",
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        "specSource": SPEC_URL, "specSourceName": "华为官网规格页（处理器取官网产品页）",
        "specFieldCount": len(c["tokens"]), "specCollectedAt": TODAY,
        "dataNote": "硬件与容量取自华为官网规格页；规格页不列处理器，处理器取同厂商官网产品页原文「麒麟8000S 芯片」；"
                    "价格取官网产品页「¥ 1399 * 起」；官网规格页不列发布/开售日期，按豁免登记并标注媒体口径。",
        "quoteTargetStorage": "以在售版本为准",
        "quoteTargetStorageReason": "华为官网未公布运存，报价检索按官网在售机身存储版本（128GB/256GB）匹配，不臆造 RAM 组合。",
        "specs": [{"group": "官网参数（摘要）", "items": [
            ["屏幕", c["display"]], ["处理器", "麒麟8000S（官网产品页）"], ["后置摄像头", "1300 万像素（F1.8）"],
            ["前置摄像头", "800 万像素（F2.0）"], ["电池", c["battery"]], ["充电", c["charging"]],
            ["重量", c["weight"]], ["机身存储", "128GB / 256GB（运存未公布）"], ["操作系统", c["os"]],
        ]}],
        "fieldExemptions": [{
            "field": "正式发布/开售日期",
            "reason": "华为官网规格页与产品页不列发布/开售日期；日期仅有媒体口径，官网侧无原文可引，按可豁免字段登记并在展示处标注媒体口径。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
        "auditNotes": [
            f"{TODAY} 硬件七项+容量逐条对照华为官网规格页 {SPEC_URL}（token 校验通过）",
            f"{TODAY} 规格页不列处理器，处理器取同厂商官网产品页 {PROD_URL} 原文「麒麟8000S 芯片」",
            f"{TODAY} 价格取官网产品页「¥ 1399 * 起」；运存未公布，capacity 仅记录机身存储 128GB/256GB",
            f"{TODAY} 官网不列日期，按豁免登记，展示标注「媒体口径」（2026 年 10 月发布）",
        ],
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": c["display"], "valueAtAudit": c["display"], "status": VERIFIED,
         "sourceUrl": SPEC_URL, "evidenceText": "规格页「屏幕」：尺寸 6.56 英寸；类型 LCD，最高支持 90 Hz 刷新率；分辨率 HD+ 1612 × 720 像素。", "note": "已核"},
        {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
         "sourceUrl": PROD_URL, "evidenceText": "规格页无「处理器」条目（华为官网规格页不列）；同厂商官网产品页原文「麒麟8000S 芯片」「搭载麒麟8000S 自研芯片」。", "note": "规格页无处理器条目，改取官网产品页"},
        {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
         "sourceUrl": SPEC_URL, "evidenceText": "规格页「后置摄像头」：1300 万像素摄像头（F1.8 光圈）；「前置摄像头」：800 万像素（F2.0 光圈）。", "note": "已核"},
        {"field": "电池", "value": c["battery"], "valueAtAudit": c["battery"], "status": VERIFIED,
         "sourceUrl": SPEC_URL, "evidenceText": "规格页「电池」：6100 mAh（典型值）；*电池额定容量为 6000 mAh。", "note": "已核"},
        {"field": "充电", "value": c["charging"], "valueAtAudit": c["charging"], "status": VERIFIED,
         "sourceUrl": SPEC_URL, "evidenceText": "规格页「充电」：有线充电 支持最大超级快充 40 W Turbo（10V/4A）。", "note": "已核"},
        {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
         "sourceUrl": SPEC_URL, "evidenceText": "规格页「尺寸与重量」：重量 约 204 g（含电池）。", "note": "已核"},
        {"field": "容量组合", "value": " / ".join(c["combos"]), "valueAtAudit": " / ".join(c["combos"]),
         "status": VERIFIED, "sourceUrl": SPEC_URL,
         "evidenceText": "规格页「存储」：机身内存 128 GB / 256 GB（运存未公布，按官网机身存储记录）。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": "2026 年 10 月发布", "valueAtAudit": "2026 年 10 月发布",
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": PROD_URL,
         "evidenceText": "华为官网规格页/产品页不列发布与开售日期；库内上市月为 2026-10（媒体口径），无官网日期原文。",
         "note": "官网无日期，按豁免处理；展示标注媒体口径"},
        {"field": "官方首发起售价", "value": "¥1,399 起", "valueAtAudit": "¥1,399 起",
         "status": VERIFIED, "sourceUrl": PROD_URL,
         "evidenceText": "华为官网产品页原文「¥ 1399 * 起」（运存未公布，官网按版本显示起售价）。", "note": "已核"},
    ]
    data[idx[c["id"]]] = p
    text_out = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text_out, encoding="utf-8", newline="")
    print(f"[更新] {p['id']} {p['name']} ¥{p['priceCN']}（官网页 ¥1399 起）")
    print(f"[完成] 写入 {len(data)} 条")
    return 0


if __name__ == "__main__":
    sys.exit(main())
