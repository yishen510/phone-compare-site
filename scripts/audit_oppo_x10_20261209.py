#!/usr/bin/env python3
"""OPPO Find X10 / Find X10 Pro Max：官网参数页（渲染）+ 中国经济网 / 腾讯新闻两家一致的起售价。

两台机 2026-09 发布，官网参数页仍不列价格；两家媒体都只给「起售价」，不给逐档表，
所以只核 12GB+256GB 起售价，其余档位不标价（不拿范围值反推单档）。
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
TODAY = "2026-12-09"
VERIFIED = "verified_official_page_reviewed"

CE = "https://www.ce.cn/cysc/tech/gd2012/202609/t20260924_3234942.shtml"
QQ = "https://news.qq.com/rain/a/20260923A08IXU00"

CASES = [
    dict(
        id="oppo-x10", name="OPPO Find X10", slug="find-x10",
        price=5499, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        display="6.59 英寸 2768×1272",
        displayTokens=["6.59 英寸", "FHD+ 2768×1272 像素"],
        chip="MediaTek 天玑 9600M", chipToken="MediaTek 天玑 9600M，8 核心，最高主频 4.21GHz",
        camera="2 亿像素广角主摄 + 5000 万像素超广角 + 2 亿像素长焦；前置 5000 万像素",
        cameraTokens=["2 亿像素广角摄像头：f/1.6", "5000 万像素超广角摄像头：f/2.0",
                      "2 亿像素长焦摄像头：f/2.6", "5000 万像素摄像头：f/2.0"],
        battery="8000mAh（典型值）", batteryToken="8000 mAh/30 Wh（典型值）",
        weight="216克", weightToken="约 216 克",
        priceToken="5499元起",
        dateValue="2026年9月22日发布、9月24日开售",
    ),
    dict(
        id="oppo-find-x10-promax", name="OPPO Find X10 Pro Max", slug="find-x10-pro-max",
        price=6799, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        display="6.78 英寸 2772×1272",
        displayTokens=["6.78 英寸", "FHD+ 2772×1272 像素"],
        chip="MediaTek 天玑 9600 Pro", chipToken="MediaTek 天玑 9600 Pro，8 核心，最高主频 4.55GHz",
        camera="2 亿像素广角主摄 + 2 亿像素超广角 + 2 亿像素长焦；前置 5000 万像素",
        cameraTokens=["2 亿像素广角摄像头：f/1.5", "2 亿像素超广角摄像头：f/2.2",
                      "2 亿像素长焦摄像头：f/2.1", "5000 万像素摄像头：f/2.0"],
        battery="8000mAh（典型值）", batteryToken="8000 mAh/29.76 Wh（典型值）",
        weight="235克（暖橙，浅钛）/233克（月白）",
        weightToken="约 235 克（暖橙，浅钛）",
        priceToken="6799元起",
        dateValue="2026年9月22日发布、9月24日开售",
    ),
]


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t)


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
    # 媒体源只抓一次（两案同一篇稿）
    bodies = {u: fetch_text(u) for u in (CE, QQ)}

    for c in CASES:
        p = idx.get(c["id"])
        if not p or p.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
            return 1

        out = TMP / f"{c['slug']}.txt"
        url = f"https://www.oppo.com/cn/smartphones/series-find-x/{c['slug']}/specs/"
        r = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                           capture_output=True, text=True, encoding="utf-8", timeout=240)
        if r.returncode != 0 or not out.exists():
            print(f"[中止] {c['name']} 官网参数页渲染失败")
            return 1
        t = norm(out.read_text(encoding="utf-8"))

        for tok in c["displayTokens"] + c["cameraTokens"] + [
                c["chipToken"], c["weightToken"], c["batteryToken"], "80 W 超级闪充"]:
            if tok not in t:
                print(f"[中止] {c['name']} 官网页未见「{tok}」")
                return 1
        block = re.search(r"机身存储容量\s*(.{0,120})", t)
        listed = re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", block.group(1)) if block else []
        if sorted(set(listed)) != sorted(c["combos"]):
            print(f"[中止] {c['name']} 存储档位与官网页不一致：页面 {sorted(set(listed))} vs 脚本 {sorted(c['combos'])}")
            return 1

        for u, body in bodies.items():
            if c["priceToken"] not in body:
                print(f"[中止] {c['name']} 媒体源未见「{c['priceToken']}」：{u[:52]}")
                return 1

        print(f"[自检] {c['id']} | {c['name']} | ¥{c['price']}（{c['entry']}） | {c['display']} | "
              f"{c['chip']} | {c['weight']} | {c['battery']}")

        p.update({
            "display": c["display"], "chip": c["chip"], "camera": c["camera"],
            "battery": c["battery"], "charging": "80W 有线快充", "weight": c["weight"],
            "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
            "quoteTargetStorage": c["entry"],
            "priceCN": c["price"], "priceType": "press_reported_launch",
            "priceText": f"媒体口径首发价（{c['entry']}），非当前售价；OPPO 官网参数页不列价格",
            "source": url, "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
            "priceSource": CE, "priceSourceName": "中国经济网 / 腾讯新闻（起售价一致）",
            "announcementSource": QQ,
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "launchDateDisplay": "2026年09月24日",
            "dataNote": "七项硬件取自 OPPO 官网参数页（渲染后逐条 token 校验）；官网参数页不列价格，"
                        "首发价按中国经济网与腾讯新闻一致的起售价标注，媒体给的区间值不反推单档价",
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": c["display"], "valueAtAudit": c["display"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"参数页「显示」：{c['displayTokens'][0]}；{c['displayTokens'][1]}。",
             "note": "已核"},
            {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"参数页「移动平台」：{c['chipToken']}。", "note": "已核"},
            {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "参数页「摄像头」：" + "；".join(c["cameraTokens"]) + "。",
             "note": "已核"},
            {"field": "电池", "value": c["battery"], "valueAtAudit": c["battery"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"参数页「电池容量」：{c['batteryToken']}。", "note": "已核"},
            {"field": "充电", "value": "80W 有线快充", "valueAtAudit": "80W 有线快充", "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "参数页「快速充电」：最大支持 80 W 超级闪充。", "note": "已核"},
            {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"参数页「尺寸与重量」：{c['weightToken']}。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "参数页「存储」：" + "、".join(c["combos"]) + "。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": c["dateValue"], "valueAtAudit": c["dateValue"],
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": CE,
             "evidenceText": "中国经济网写明 9 月 24 日 10:00 开售；OPPO 参数页不列日期，按豁免处理。",
             "note": "官方参数页无日期"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
             "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
             "status": "cross_checked_press_reports", "sourceUrls": [CE, QQ],
             "evidenceText": f"{c['name']} 12GB+256GB 起售价 ¥{c['price']:,}；中国经济网与腾讯新闻一致。",
             "note": "媒体价（两家一致，仅起售价）"},
        ]
        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期",
            "reason": "OPPO 官网参数页不列上市与开售日期，媒体只报道到日、未提供官方到日口径，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计",
        }]
        p["auditNotes"] = [
            f"{TODAY} OPPO 参数页渲染后逐条 token 校验（屏幕/处理器/影像/电池/充电/重量/容量七项官方核对）",
            f"{TODAY} 价格走媒体价档：中国经济网 + 腾讯新闻均写「{c['priceToken']}」，两家一致",
            f"{TODAY} 媒体只给起售价与区间（标准版 5499-7499 / Pro Max 6799-8999），区间值不反推单档价，其余档位不标",
            f"{TODAY} 口径修正：原 priceType 标 official_launch_msrp 但官网参数页无可读价格，改判 press_reported_launch",
        ]
        print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
