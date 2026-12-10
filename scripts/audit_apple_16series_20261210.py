#!/usr/bin/env python3
"""iPhone 16 Plus / 16 Pro / 16 Pro Max：九字段全官方，走 verified 档。

顺手修一处数据错误：`apple-z21052104329`（iPhone 16 Plus）库里价格记成 9999，
那是 16 Pro Max 的价；16 Plus 首发是 RMB 6999。两个数字都是苹果新闻稿原文，不存在歧义。

来源分工：
  硬件 → support.apple.com/zh-cn/<id>（16 Plus 121030 / 16 Pro 121031 / 16 Pro Max 121032）
  价格 → apple.com.cn/newsroom 2024/09 两篇（16 与 16 Plus 一篇，16 Pro 与 Pro Max 一篇）
  日期 → 同上，9 月 13 日预购、9 月 20 日发售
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

NEWS_16 = "https://www.apple.com.cn/newsroom/2024/09/apple-introduces-iphone-16-iphone-16-plus/"
NEWS_PRO = "https://www.apple.com.cn/newsroom/2024/09/apple-debuts-iphone-16-pro-iphone-16-pro-max"

CASES = [
    dict(
        id="apple-z21052104329", name="iPhone 16 Plus", spec="121030",
        price=6999, entry="128GB", combos=["128GB", "256GB", "512GB"],
        display="6.7 英寸 OLED · 2796×1290",
        displayTokens=["6.7 英寸 (对角线) OLED 全面屏", "2796 x 1290 像素分辨率"],
        chip="A18", chipToken="A18 芯片",
        camera="4800 万像素融合式主摄 + 1200 万像素超广角；前置 1200 万像素",
        cameraTokens=["4800 万像素融合式主摄：26 毫米", "1200 万像素超广角",
                      "1200 万像素摄像头"],
        battery="官方未公布 mAh；视频播放最长 27 小时", batteryToken="最长可达 27 小时",
        weight="199 克", weightToken="重量：199 克 (7.03 盎司)",
        news=NEWS_16, newsToken="iPhone16Plus的起售价为RMB6999",
        capacityToken="128GB、256GB、512GB",
    ),
    dict(
        id="apple-16p", name="iPhone 16 Pro", spec="121031",
        price=7999, entry="128GB", combos=["128GB", "256GB", "512GB", "1TB"],
        display="6.3 英寸 OLED · 2622×1206",
        displayTokens=["6.3 英寸 (对角线) OLED 全面屏", "2622 x 1206 像素分辨率，460 ppi"],
        chip="A18 Pro", chipToken="A18 Pro 芯片",
        camera="4800 万像素融合式主摄 + 4800 万像素超广角 + 1200 万像素 5 倍长焦；前置 1200 万像素",
        cameraTokens=["4800 万像素融合式：24 毫米", "4800 万像素超广角：13 毫米",
                      "1200 万像素 5 倍长焦：120 毫米", "1200 万像素摄像头"],
        battery="官方未公布 mAh；视频播放最长 27 小时", batteryToken="最长可达 27 小时",
        weight="199 克", weightToken="重量： 199 克 (7.03 盎司)",
        news=NEWS_PRO, newsToken="iPhone16Pro的起售价为RMB7999",
        capacityToken="128GB、256GB、512GB、1TB",
    ),
    dict(
        id="apple-16pm", name="iPhone 16 Pro Max", spec="121032",
        price=9999, entry="256GB", combos=["256GB", "512GB", "1TB"],
        display="6.9 英寸 OLED · 2868×1320",
        displayTokens=["6.9 英寸 (对角线) OLED 全面屏", "2868 x 1320 像素分辨率，460 ppi"],
        chip="A18 Pro", chipToken="A18 Pro 芯片",
        camera="4800 万像素融合式主摄 + 4800 万像素超广角 + 1200 万像素 5 倍长焦；前置 1200 万像素",
        cameraTokens=["4800 万像素融合式：24 毫米", "4800 万像素超广角：13 毫米",
                      "1200 万像素 5 倍长焦：120 毫米", "1200 万像素摄像头"],
        battery="官方未公布 mAh；视频播放最长 33 小时", batteryToken="最长可达 33 小时",
        weight="227 克", weightToken="重量： 227 克(7.99 盎司)",
        news=NEWS_PRO, newsToken="iPhone16ProMax的起售价为RMB9999",
        capacityToken="256GB、512GB、1TB",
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
    news_cache = {NEWS_16: fetch_text(NEWS_16), NEWS_PRO: fetch_text(NEWS_PRO)}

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
                "MagSafe 无线充电 (功率最高可达 15 瓦)", "充至 50% 电量"]:
            if tok not in t:
                print(f"[中止] {c['name']} 规格页未见「{tok}」")
                return 1
        for combo in c["combos"]:
            if combo not in t:
                print(f"[中止] {c['name']} 规格页缺容量「{combo}」")
                return 1

        news = news_cache[c["news"]]
        if c["newsToken"] not in news:
            print(f"[中止] {c['name']} 新闻稿未见「{c['newsToken']}」")
            return 1
        if c["capacityToken"] not in news:
            print(f"[中止] {c['name']} 新闻稿未见容量组合「{c['capacityToken']}」")
            return 1
        if "9月20日（周五）起正式发售" not in news:
            print(f"[中止] {c['name']} 新闻稿未见发售日原文")
            return 1

        old = p.get("priceCN")
        flag = "  ⚠ 价格修正" if old != c["price"] else ""
        print(f"[自检] {c['id']} | {c['name']} | ¥{old} → ¥{c['price']}（{c['entry']}） | "
              f"{c['display']} | {c['chip']} | {c['weight']} | {c['battery']}{flag}")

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
            "launchMonth": "2024-09", "launchDateDisplay": "2024年09月20日",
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
             "sourceUrl": url, "evidenceText": f"技术规格页「电源和电池」：视频播放{c['batteryToken'].replace('最长可达', '最长可达 ')}。",
             "note": "苹果不公布 mAh，按视频播放时长记"},
            {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": VERIFIED,
             "sourceUrl": url,
             "evidenceText": "技术规格页：MagSafe 无线充电功率最高可达 15 瓦；约 30 分钟最多可充至 50% 电量，"
                             "需使用 20 瓦或更大功率电源适配器。",
             "note": "已核"},
            {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"技术规格页「尺寸和重量」：{c['weightToken']}。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "技术规格页「容量」：" + "、".join(c["combos"]) + "。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": "2024年9月13日预购、9月20日发售",
             "valueAtAudit": "2024年9月13日预购、9月20日发售", "status": VERIFIED, "sourceUrl": c["news"],
             "evidenceText": "Apple 中国官网新闻稿原文：9 月 13 日（周五）起接受预购，9 月 20 日（周五）起正式发售。",
             "note": "官方新闻稿给到日"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
             "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）", "status": VERIFIED, "sourceUrl": c["news"],
             "evidenceText": f"Apple 中国官网新闻稿原文：{c['newsToken'].replace('的起售价为', ' 的起售价为 ')}。",
             "note": "官方新闻稿原文给出起售价"},
        ]
        p["fieldExemptions"] = []
        p["auditNotes"] = [
            f"{TODAY} 九字段全部官方：硬件取 support.apple.com/zh-cn/{c['spec']} 技术规格页",
            f"{TODAY} 价格取 apple.com.cn 2024/09 新闻稿原文，{c['entry']} = {c['price']}",
            f"{TODAY} 发售日取同篇新闻稿「9 月 13 日预购、9 月 20 日发售」",
        ]
        if old != c["price"]:
            p["auditNotes"].append(
                f"{TODAY} 价格修正：原值 ¥{old} 有误，已按官方新闻稿改为 ¥{c['price']}"
            )
        print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
