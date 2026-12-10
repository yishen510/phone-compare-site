#!/usr/bin/env python3
"""iPhone Air：全官方档（九字段全部来自 apple.com.cn / support.apple.com）。

与之前 OPPO 那批不同，iPhone 的价格在**苹果中国官网新闻稿里就有原文**：
  2025/09 稿：「iPhone Air 起售价为 RMB 7,999 或每月 RMB 333」，起步 256GB
  2025/10 稿：「iPhone Air 将于 10 月 22 日起在中国大陆发售」
所以这台不需要媒体价档，也不需要放宽档，直接走 verified（九字段全官方）。

苹果不公布 mAh，电池字段按「视频播放最长 XX 小时」记，与 iPhone 17 等已过审机型保持同口径。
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

SPEC = "https://support.apple.com/zh-cn/125092"
NEWS_SEP = "https://www.apple.com.cn/newsroom/2025/09/introducing-iphone-air-a-powerful-new-iphone/"
NEWS_OCT = "https://www.apple.com.cn/newsroom/2025/10/iphone-air-will-be-available-in-china-beginning-october-22/"

CASE = dict(
    id="apple-air", name="iPhone Air",
    price=7999, entry="256GB",
    combos=["256GB", "512GB", "1TB"],
    display="6.5 英寸 OLED · 2736×1260 · ProMotion 最高 120Hz",
    displayTokens=["6.5 英寸 (对角线) OLED 全面屏", "2736 x 1260 像素分辨率，460 ppi",
                   "ProMotion 自适应刷新率技术，最高可达 120Hz"],
    chip="A19 Pro", chipToken="A19 Pro 芯片",
    camera="4800 万像素融合式主摄（支持 2 倍光学品质长焦）；前置 1800 万像素 Center Stage",
    cameraTokens=["4800 万像素融合式摄像头系统", "4800 万像素融合式主摄：26 毫米焦距",
                  "同时支持 1200 万像素光学品质的 2 倍长焦功能",
                  "1800 万像素 Center Stage 摄像头"],
    battery="官方未公布 mAh；视频播放最长 27 小时", batteryToken="视频播放: 最长可达 27 小时",
    charging="MagSafe 无线最高 15W；30 分钟最多充至 50%（需 20W 以上）",
    chargeToken="MagSafe 无线充电 (功率最高可达 15 瓦)",
    chargeToken2="可快速充电：30 分钟最多可充至 50% 电量",
    weight="165 克", weightToken="重量：165 克",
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
    out = TMP / "air-spec.txt"
    r = subprocess.run(["node", str(DUMP), SPEC, str(out), "6000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists():
        print(f"[中止] {c['name']} 官方规格页渲染失败")
        return 1

    t = norm(out.read_text(encoding="utf-8"))
    for tok in c["displayTokens"] + c["cameraTokens"] + [
            c["chipToken"], c["weightToken"], c["batteryToken"],
            c["chargeToken"], c["chargeToken2"], "512GB", "1TB"]:
        if tok not in t:
            print(f"[中止] {c['name']} 规格页未见「{tok}」")
            return 1

    sep, oct_ = fetch_text(NEWS_SEP), fetch_text(NEWS_OCT)
    if "iPhoneAir起售价为RMB7999" not in sep:
        print("[中止] 09 稿未见「iPhone Air 起售价为 RMB 7999」")
        return 1
    if "起步存储容量为256GB" not in sep:
        print("[中止] 09 稿未见「起步存储容量为 256GB」")
        return 1
    if "将于10月22日起在中国大陆发售" not in oct_:
        print("[中止] 10 稿未见「10 月 22 日起在中国大陆发售」")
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
        "priceSource": NEWS_SEP, "priceSourceName": "Apple 中国官网新闻稿（原文给出起售价）",
        "announcementSource": NEWS_OCT,
        "specSource": SPEC, "specSourceName": "Apple 官方技术规格页",
        "auditStatus": "verified",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        "launchMonth": "2025-10", "launchDateDisplay": "2025年10月22日",
        "dataNote": "九字段全部取自 Apple 官方来源：硬件来自 support.apple.com 技术规格页，"
                    "价格与国行开售日期来自 apple.com.cn 新闻稿原文",
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": c["display"], "valueAtAudit": c["display"], "status": VERIFIED,
         "sourceUrl": SPEC,
         "evidenceText": "技术规格页「显示屏」：6.5 英寸 (对角线) OLED 全面屏；2736 x 1260 像素分辨率，460 ppi；"
                         "ProMotion 自适应刷新率技术，最高可达 120Hz。",
         "note": "已核"},
        {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": "技术规格页「芯片」：A19 Pro 芯片。", "note": "已核"},
        {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
         "sourceUrl": SPEC,
         "evidenceText": "技术规格页「摄像头」：4800 万像素融合式摄像头系统；4800 万像素融合式主摄 26 毫米 ƒ/1.6；"
                         "同时支持 1200 万像素光学品质的 2 倍长焦功能；1800 万像素 Center Stage 前置摄像头。",
         "note": "单摄机型，长焦为裁切实现，按官网原文记"},
        {"field": "电池", "value": c["battery"], "valueAtAudit": c["battery"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": "技术规格页「电源和电池」：视频播放最长可达 27 小时；流媒体视频播放最长可达 22 小时。",
         "note": "苹果不公布 mAh，按视频播放时长记"},
        {"field": "充电", "value": c["charging"], "valueAtAudit": c["charging"], "status": VERIFIED,
         "sourceUrl": SPEC,
         "evidenceText": "技术规格页：MagSafe 无线充电功率最高可达 15 瓦；可快速充电 30 分钟最多可充至 50% 电量，"
                         "需使用 20 瓦或更大功率电源适配器。",
         "note": "已核"},
        {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": "技术规格页「尺寸和重量」：重量 165 克。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": "技术规格页「容量」：256GB、512GB、1TB。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": "2025年10月22日 中国大陆发售",
         "valueAtAudit": "2025年10月22日 中国大陆发售", "status": VERIFIED, "sourceUrl": NEWS_OCT,
         "evidenceText": "Apple 中国官网新闻稿《iPhone Air 将于 10 月 22 日起在中国大陆发售》："
                         "iPhone Air 将于 10 月 22 日起在中国大陆发售。",
         "note": "官方新闻稿给到日"},
        {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
         "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）", "status": VERIFIED, "sourceUrl": NEWS_SEP,
         "evidenceText": "Apple 中国官网新闻稿：起步存储容量为 256GB，并提供 512GB 和 1TB 配置；"
                         "iPhone Air 起售价为 RMB 7,999 或每月 RMB 333。",
         "note": "官方新闻稿原文给出起售价"},
    ]
    p["fieldExemptions"] = []
    p["auditNotes"] = [
        f"{TODAY} 九字段全部官方：硬件取 support.apple.com/zh-cn/125092 技术规格页",
        f"{TODAY} 价格取 apple.com.cn 新闻稿原文「iPhone Air 起售价为 RMB 7,999」，起步 256GB",
        f"{TODAY} 国行开售日取 2025/10 新闻稿「10 月 22 日起在中国大陆发售」",
        f"{TODAY} 苹果不公布 mAh 与有线瓦数，电池按视频播放时长、充电按 MagSafe 瓦数记录，与 iPhone 17 同口径",
        f"{TODAY} 原 priceCN 7999 虽已对，但 source 指向的新闻稿已换，且硬件字段曾为占位文案，本轮重核",
    ]
    print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
