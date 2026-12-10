#!/usr/bin/env python3
"""iPhone 17e / 13 Pro / 13 Pro Max：九字段全官方，走 verified 档。

本轮验证了 apple.com.cn 的**2021 年 9 月归档也在**（/newsroom/archive/2021/09/ 返回 200），
所以 13 系这种四年前的老机型也能拿到官方新闻稿原文，不必退回媒体价档。

来源：
  17e          support 126470 / newsroom 2026/03/apple-introduces-iphone-17e
  13 Pro       support 111871 / newsroom 2021/09/apple-unveils-iphone-13-pro-and-iphone-13-pro-max-more-pro-than-ever-before
  13 Pro Max   support 111870 / 同上一篇

注意 17e 的规格页前置摄像头段落只写「原深感摄像头 ƒ/1.9 光圈」，没有写像素数，
所以字段里不补 1200 万（与 OPPO 那批一个原则：官方页没写的数字不补）。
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

NEWS_17E = "https://www.apple.com.cn/newsroom/2026/03/apple-introduces-iphone-17e/"
NEWS_13 = ("https://www.apple.com.cn/newsroom/2021/09/"
           "apple-unveils-iphone-13-pro-and-iphone-13-pro-max-more-pro-than-ever-before")

CASES = [
    dict(
        id="apple-17e", name="iPhone 17e", spec="126470",
        price=4499, entry="256GB", combos=["256GB", "512GB"],
        display="6.1 英寸 OLED · 2532×1170",
        displayTokens=["6.1 英寸 (对角线) OLED 全面屏", "2532 x 1170 像素分辨率"],
        chip="A19", chipToken="A19 芯片",
        camera="4800 万像素融合式主摄（支持 2 倍光学品质长焦）；原深感前置摄像头",
        cameraTokens=["4800 万像素融合式摄像头系统", "同时支持 1200 万像素 2 倍长焦功能",
                      "原深感摄像头"],
        battery="官方未公布 mAh；视频播放最长 26 小时", batteryToken="最长可达 26 小时",
        weight="170 克", weightToken="重量：170 克 (6.00 盎司)",
        news=NEWS_17E, priceToken="起售价为RMB4499",
        capToken="256GB和512GB", dateToken="3月11日（星期三）起正式发售",
        dateValue="2026年3月4日订购、3月11日发售", launchDate="2026年03月11日", month="2026-03",
        dateEv="Apple 中国官网新闻稿：自 3 月 4 日（星期三）晚 10 点 15 分起可订购，3 月 11 日（星期三）起正式发售。",
    ),
    dict(
        id="apple-13-pro", name="iPhone 13 Pro", spec="111871",
        price=7999, entry="128GB", combos=["128GB", "256GB", "512GB", "1TB"],
        display="6.1 英寸 OLED · 2532×1170",
        displayTokens=["6.1 英寸 (对角线) OLED 全面屏", "2532 x 1170 像素分辨率"],
        chip="A15 仿生", chipToken="A15 仿生芯片",
        camera="Pro 级 1200 万像素三摄（长焦 / 广角 / 超广角）；前置 1200 万像素",
        cameraTokens=["Pro 级 1200 万像素摄像头系统 (长焦、广角及超广角)", "1200 万像素摄像头"],
        battery="官方未公布 mAh；视频播放最长 22 小时", batteryToken="最长可达 22 小时",
        weight="203 克", weightToken="重量：203 克 (7.16 盎司)",
        news=NEWS_13, priceToken="iPhone13Pro起售价为RMB7999",
        capToken="128GB", dateToken="9月24日（星期五）开始发售",
        dateValue="2021年9月24日开售", launchDate="2021年09月24日", month="2021-09",
        dateEv="Apple 中国官网新闻稿：两款机型将于 9 月 24 日（星期五）开始发售。",
    ),
    dict(
        id="apple-13p", name="iPhone 13 Pro Max", spec="111870",
        price=8999, entry="128GB", combos=["128GB", "256GB", "512GB", "1TB"],
        display="6.7 英寸 OLED · 2778×1284",
        displayTokens=["6.7 英寸 (对角线) OLED 全面屏", "2778 x 1284 像素分辨率"],
        chip="A15 仿生", chipToken="A15 仿生芯片",
        camera="Pro 级 1200 万像素三摄（长焦 / 广角 / 超广角）；前置 1200 万像素",
        cameraTokens=["Pro 级 1200 万像素摄像头系统 (长焦、广角及超广角)", "1200 万像素摄像头"],
        battery="官方未公布 mAh；视频播放最长 28 小时", batteryToken="最长可达 28 小时",
        weight="238 克", weightToken="重量：238 克 (8.39 盎司)",
        news=NEWS_13, priceToken="iPhone13ProMax起售价为RMB8999",
        capToken="128GB", dateToken="9月24日（星期五）开始发售",
        dateValue="2021年9月24日开售", launchDate="2021年09月24日", month="2021-09",
        dateEv="Apple 中国官网新闻稿：两款机型将于 9 月 24 日（星期五）开始发售。",
    ),
]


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
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}
    TMP.mkdir(parents=True, exist_ok=True)
    news_cache = {u: fetch_text(u) for u in (NEWS_17E, NEWS_13)}

    for c in CASES:
        p = idx.get(c["id"])
        if not p or p.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
            return 1

        url = f"https://support.apple.com/zh-cn/{c['spec']}"
        out = TMP / f"sp-{c['spec']}.txt"
        r = subprocess.run(["node", str(DUMP), url, str(out), "6000"], cwd=str(ROOT),
                           capture_output=True, text=True, encoding="utf-8", timeout=240)
        if r.returncode != 0 or not out.exists():
            print(f"[中止] {c['name']} 官方规格页渲染失败")
            return 1

        t = norm(out.read_text(encoding="utf-8"))
        for tok in c["displayTokens"] + c["cameraTokens"] + [
                c["chipToken"], c["weightToken"], c["batteryToken"],
                "MagSafe 无线充电 (功率最高可达 15 瓦)", "充至 50%"]:
            if tok not in t:
                print(f"[中止] {c['name']} 规格页未见「{tok}」")
                return 1
        for combo in c["combos"]:
            if combo not in t:
                print(f"[中止] {c['name']} 规格页缺容量「{combo}」")
                return 1

        news = news_cache[c["news"]]
        for tok, what in ((c["priceToken"], "起售价"), (c["capToken"], "容量"),
                          (c["dateToken"], "发售日")):
            if tok not in news:
                print(f"[中止] {c['name']} 新闻稿未见{what}原文「{tok}」")
                return 1

        old = p.get("priceCN")
        print(f"[自检] {c['id']} | {c['name']} | ¥{old} → ¥{c['price']}（{c['entry']}） | "
              f"{c['display']} | {c['chip']} | {c['weight']} | {c['battery']}")

        p.update({
            "display": c["display"], "chip": c["chip"], "camera": c["camera"],
            "battery": c["battery"],
            "charging": "MagSafe 无线最高 15W；约 30 分钟最多充至 50%（需 20W 以上）",
            "weight": c["weight"],
            "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
            "quoteTargetStorage": c["entry"],
            "priceCN": c["price"], "priceType": "official_launch_msrp",
            "priceText": f"官方起售价（{c['entry']}），非当前售价",
            "source": url, "sourceName": "Apple 官方技术规格页（support.apple.com）",
            "priceSource": c["news"], "priceSourceName": "Apple 中国官网新闻稿（原文给出起售价）",
            "announcementSource": c["news"],
            "specSource": url, "specSourceName": "Apple 官方技术规格页",
            "auditStatus": "verified",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "launchMonth": c["month"], "launchDateDisplay": c["launchDate"],
            "dataNote": "九字段全部取自 Apple 官方来源：硬件来自 support.apple.com 技术规格页，"
                        "价格与发售日来自 apple.com.cn 新闻稿原文",
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": c["display"], "valueAtAudit": c["display"], "status": VERIFIED,
             "sourceUrl": url,
             "evidenceText": f"技术规格页「显示屏」：{c['displayTokens'][0]}；{c['displayTokens'][1]}。",
             "note": "已核"},
            {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"技术规格页「芯片」：{c['chipToken']}。", "note": "已核"},
            {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "技术规格页「摄像头」：" + "；".join(c["cameraTokens"]) + "。",
             "note": "已核"},
            {"field": "电池", "value": c["battery"], "valueAtAudit": c["battery"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"技术规格页「电源和电池」：视频播放最长可达{c['batteryToken'].replace('最长可达', '')}。",
             "note": "苹果不公布 mAh，按视频播放时长记"},
            {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": VERIFIED,
             "sourceUrl": url,
             "evidenceText": "技术规格页：MagSafe 无线充电功率最高可达 15 瓦；约 30 分钟最多可充至 50% 电量。",
             "note": "已核"},
            {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"技术规格页「尺寸和重量」：{c['weightToken']}。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "技术规格页「容量」：" + "、".join(c["combos"]) + "。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": c["dateValue"], "valueAtAudit": c["dateValue"],
             "status": VERIFIED, "sourceUrl": c["news"], "evidenceText": c["dateEv"],
             "note": "官方新闻稿给到日"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
             "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）", "status": VERIFIED, "sourceUrl": c["news"],
             "evidenceText": f"Apple 中国官网新闻稿原文：{c['priceToken'].replace('起售价为', ' 起售价为 ')}。",
             "note": "官方新闻稿原文给出起售价"},
        ]
        p["fieldExemptions"] = []
        p["auditNotes"] = [
            f"{TODAY} 九字段全部官方：硬件取 support.apple.com/zh-cn/{c['spec']} 技术规格页",
            f"{TODAY} 价格取 apple.com.cn 新闻稿原文，{c['entry']} = {c['price']}",
        ]
        if c["id"] == "apple-17e":
            p["auditNotes"].append(
                f"{TODAY} 规格页前置摄像头只写「原深感摄像头 ƒ/1.9 光圈」，未写像素数，字段不补 1200 万"
            )
        if c["id"].startswith("apple-13"):
            p["auditNotes"].append(
                f"{TODAY} 2021 年机型：apple.com.cn/newsroom/archive/2021/09/ 归档仍在，故可直接取官方稿"
            )
        print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
