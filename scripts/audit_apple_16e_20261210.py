#!/usr/bin/env python3
"""iPhone 16e：全官方档。

此前这台缺的就是官方规格页 id —— 实测是 support.apple.com/zh-cn/122208。
价格与日期在 2025/02 新闻稿原文：「起售价为 RMB 4499」、128GB 起步、2 月 21 日预购、2 月 28 日发售。

注意：16e 没有 MagSafe，充电只写 Qi 无线，别照抄 Air/17 的 MagSafe 口径。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TMP = ROOT / "_jst" / "tmp"
TODAY = "2026-12-10"
VERIFIED = "verified_official_page_reviewed"

SPEC = "https://support.apple.com/zh-cn/122208"
NEWS = "https://www.apple.com.cn/newsroom/2025/02/apple-debuts-iphone-16e/"

CASE = dict(
    id="apple-16e", name="iPhone 16e",
    price=4499, entry="128GB",
    combos=["128GB", "256GB", "512GB"],
    display="6.1 英寸 OLED · 2532×1170",
    displayTokens=["6.1 英寸 (对角线) OLED 全面屏", "2532 x 1170 像素分辨率，460 ppi"],
    chip="A18", chipToken="A18 芯片",
    camera="4800 万像素融合式主摄（支持 2 倍光学品质长焦）；前置 1200 万像素",
    cameraTokens=["4800 万像素融合式主摄：26 毫米焦距", "同时支持 1200 万像素 2 倍长焦功能",
                  "1200 万像素摄像头"],
    battery="官方未公布 mAh；视频播放最长 26 小时", batteryToken="最长可达 26 小时",
    charging="30 分钟最多充至 50%（需 20W 以上）；Qi 无线充电（无 MagSafe）",
    chargeToken="30 分钟最多可充至 50% 电量",
    chargeToken2="无线充电 (适配各类 Qi 充电器",
    weight="167 克", weightToken="167 克 (5.88 盎司)",
)


def norm(t: str) -> str:
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s*×\s*", "×", t)
    return t


def fetch_text(url: str) -> str:
    raw = urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}),
        timeout=30,
    ).read().decode("utf-8", "ignore")
    return re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", raw))).replace(",", "")


def main() -> int:
    c = CASE
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}
    p = idx.get(c["id"])
    if not p or p.get("name") != c["name"]:
        print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
        return 1

    TMP.mkdir(parents=True, exist_ok=True)
    out = TMP / "16e-spec.txt"
    r = subprocess.run(["node", str(DUMP), SPEC, str(out), "6000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists():
        print(f"[中止] {c['name']} 官方规格页渲染失败")
        return 1

    t = norm(out.read_text(encoding="utf-8"))
    for tok in c["displayTokens"] + c["cameraTokens"] + [
            c["chipToken"], c["weightToken"], c["batteryToken"],
            c["chargeToken"], c["chargeToken2"], "256GB", "512GB"]:
        if tok not in t:
            print(f"[中止] {c['name']} 规格页未见「{tok}」")
            return 1

    news = fetch_text(NEWS)
    if "起售价为RMB4499" not in news:
        print("[中止] 新闻稿未见「起售价为 RMB 4499」")
        return 1
    if "可选存储容量为128GB、256GB和512GB" not in news:
        print("[中止] 新闻稿未见容量组合原文")
        return 1
    if "2月28日（星期五）起正式发售" not in news:
        print("[中止] 新闻稿未见发售日原文")
        return 1

    old = p.get("priceCN")
    print(f"[自检] {c['id']} | {c['name']} | ¥{old} → ¥{c['price']}（{c['entry']}） | "
          f"{c['display']} | {c['chip']} | {c['weight']} | {c['battery']}")

    p.update({
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
        "quoteTargetStorage": c["entry"],
        "priceCN": c["price"], "priceType": "official_launch_msrp",
        "priceText": "官方起售价（256GB），非当前售价",
        "source": SPEC, "sourceName": "Apple 官方技术规格页（support.apple.com）",
        "priceSource": NEWS, "priceSourceName": "Apple 中国官网新闻稿（原文给出起售价）",
        "announcementSource": NEWS,
        "specSource": SPEC, "specSourceName": "Apple 官方技术规格页",
        "auditStatus": "verified",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        "launchMonth": "2025-02", "launchDateDisplay": "2025年02月28日",
        "dataNote": "九字段全部取自 Apple 官方来源：硬件来自 support.apple.com 技术规格页，"
                    "价格与国行开售日期来自 apple.com.cn 新闻稿原文",
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": c["display"], "valueAtAudit": c["display"], "status": VERIFIED,
         "sourceUrl": SPEC,
         "evidenceText": "技术规格页「显示屏」：6.1 英寸 (对角线) OLED 全面屏；2532 x 1170 像素分辨率，460 ppi。",
         "note": "已核"},
        {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": "技术规格页「芯片」：A18 芯片。", "note": "已核"},
        {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
         "sourceUrl": SPEC,
         "evidenceText": "技术规格页「摄像头」：4800 万像素融合式主摄 26 毫米 ƒ/1.6；"
                         "同时支持 1200 万像素 2 倍长焦功能；原深感 1200 万像素前置摄像头。",
         "note": "单摄机型，长焦为裁切实现，按官网原文记"},
        {"field": "电池", "value": c["battery"], "valueAtAudit": c["battery"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": "技术规格页「电源和电池」：视频播放最长可达 26 小时；流媒体视频播放最长可达 21 小时。",
         "note": "苹果不公布 mAh，按视频播放时长记"},
        {"field": "充电", "value": c["charging"], "valueAtAudit": c["charging"], "status": VERIFIED,
         "sourceUrl": SPEC,
         "evidenceText": "技术规格页：可快速充电 30 分钟最多可充至 50% 电量，需使用 20 瓦或更大功率电源适配器；"
                         "无线充电适配各类 Qi 充电器。",
         "note": "已核"},
        {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": "技术规格页「尺寸和重量」：重量 167 克 (5.88 盎司)。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": "技术规格页「容量」：128GB、256GB、512GB。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": "2025年2月21日预购、2月28日发售",
         "valueAtAudit": "2025年2月21日预购、2月28日发售", "status": VERIFIED, "sourceUrl": NEWS,
         "evidenceText": "Apple 中国官网新闻稿：iPhone 16e 从 2 月 21 日（星期五）起接受预购，"
                         "2 月 28 日（星期五）起正式发售。",
         "note": "官方新闻稿给到日"},
        {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
         "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）", "status": VERIFIED, "sourceUrl": NEWS,
         "evidenceText": "Apple 中国官网新闻稿：可选存储容量为 128GB、256GB 和 512GB，"
                         "起售价为 RMB 4499 或每月 RMB 187。",
         "note": "官方新闻稿原文给出起售价"},
    ]
    p["fieldExemptions"] = []
    p["auditNotes"] = [
        f"{TODAY} 九字段全部官方：硬件取 support.apple.com/zh-cn/122208 技术规格页",
        f"{TODAY} 价格取 apple.com.cn 新闻稿原文「起售价为 RMB 4499」，起步 128GB",
        f"{TODAY} 开售日取同篇新闻稿「2 月 28 日起正式发售」",
        f"{TODAY} 苹果不公布 mAh 与有线瓦数，电池按视频播放时长、充电按 MagSafe 瓦数记录，与 iPhone 17 同口径",
        f"{TODAY} 补齐此前缺失的官方规格页 id：support.apple.com/zh-cn/122208",
    ]
    print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
