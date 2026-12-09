#!/usr/bin/env python3
"""OPPO Find X9 / Find X8 / Find X8 Pro：官网参数页（渲染）+ 两家媒体互证首发价。

口径修正：这三台的 priceType 原本都写成 official_launch_msrp，但 priceSource 分别是
英文新闻稿、官网首页、发布会报道 —— 官网参数页根本没有价格。本轮按真实来源改判
press_reported_launch，价格字段改走媒体价档（两家一致）。

各家能拿到的价位粒度不同：
  Find X9  凤凰网给了完整五档 → 五档逐档核对
  Find X8  两家只给「起售价」 → 只核 4199，其余档位不标价
  X8 Pro   同上 → 只核 5299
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

IFENG_X9 = "https://i.ifeng.com/c/8nVNWRBqhaj"
NFNEWS_X9 = "https://www.nfnews.com/content/r6d5OQPdoE.html"
CS_X8 = "https://www.cs.com.cn/ssgs/gsxw/202410/t20241025_6448911.html"
CD_X8 = ("https://ex.chinadaily.com.cn/exchange/partners/82/rss/channel/cn/"
         "columns/snl9a7/stories/WS671f50e4a310b59111da0497.html")

CASES = [
    dict(
        id="oppo-x9", name="OPPO Find X9", slug="find-x9",
        price=4399, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        display="6.59 英寸 2760×1256",
        displayTokens=["6.59 英寸", "2760×1256 像素"],
        chip="MediaTek 天玑9500", chipToken="MediaTek 天玑9500，8 核心，最高主频 4.21GHz",
        camera="5000 万像素广角主摄 + 5000 万像素超广角 + 5000 万像素长焦；前置 3200 万像素",
        cameraTokens=["5000 万像素广角摄像头：f/1.6", "5000 万像素超广角摄像头：f/2.0",
                      "5000 万像素长焦摄像头：f/2.6", "3200 万像素摄像头：f/2.4"],
        battery="7025mAh（典型值）", batteryToken="7025 mAh/26.35 Wh（典型值）",
        weight="203克", weightToken="约 203 克",
        dateValue="2025年10月16日发布、10月22日开售", launchDateDisplay="2025年10月22日",
        sources=[(IFENG_X9, ["4399", "4699", "4999", "5299", "5799", "10月22日"]),
                 (NFNEWS_X9, ["4399", "10月22日"])],
        priceClaim="12GB+256GB 4399 / 16GB+256GB 4699 / 12GB+512GB 4999 / "
                   "16GB+512GB 5299 / 16GB+1TB 5799",
        priceNote="凤凰网给出五档全表、南方+ 给出起售价，两家一致",
    ),
    dict(
        id="oppo-x8", name="OPPO Find X8", slug="find-x8",
        price=4199, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        display="6.59 英寸 2760×1256",
        displayTokens=["6.59 英寸（对角线）", "2760×1256 像素"],
        chip="天玑9400", chipToken="天玑9400，8 核心，最高主频 3.626GHz",
        camera="5000 万像素超广角 + 5000 万像素大底广角主摄 + 5000 万像素哈苏人像长焦；前置 3200 万像素",
        cameraTokens=["5000 万像素超广角摄像头：f/2.0", "5000 万像素大底广角摄像头：f/1.8",
                      "5000 万像素哈苏人像摄像头：f/2.6", "3200 万像素摄像头：f/2.4"],
        battery="5630mAh（典型值）", batteryToken="5630 mAh/21.79 Wh（典型值）",
        weight="193克", weightToken="约 193 克",
        dateValue="2024年10月24日发布", launchDateDisplay="2024年10月24日",
        sources=[(CS_X8, ["4199元起"]), (CD_X8, ["4199元起售"])],
        priceClaim="12GB+256GB 起售价 4199 元",
        priceNote="中证网、中国日报网均写「4199 元起售」，其余档位逐档价两家未同时给出，本站不标",
    ),
    dict(
        id="oppo-x8p", name="OPPO Find X8 Pro", slug="find-x8-pro",
        price=5299, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        display="6.78 英寸 2780×1264",
        displayTokens=["6.78 英寸（对角线）", "2780×1264 像素"],
        chip="天玑9400", chipToken="天玑9400，8 核心，最高主频 3.626GHz",
        camera="5000 万像素超广角 + 5000 万像素大底广角主摄 + 5000 万像素哈苏人像长焦 "
               "+ 5000 万像素望远长焦；前置 3200 万像素",
        cameraTokens=["5000 万像素超广角摄像头：f/2.0", "5000 万像素大底广角摄像头：f/1.6",
                      "5000 万像素哈苏人像摄像头：f/2.6", "5000 万像素望远长焦摄像头：f/4.3",
                      "3200 万像素摄像头：f/2.4"],
        battery="5910mAh（典型值）", batteryToken="5910 mAh/22.88 Wh（典型值）",
        weight="215克", weightToken="约 215 克",
        dateValue="2024年10月24日发布", launchDateDisplay="2024年10月24日",
        sources=[(CS_X8, ["5299元起"]), (CD_X8, ["5299元起售"])],
        priceClaim="12GB+256GB 起售价 5299 元",
        priceNote="中证网、中国日报网均写「5299 元起售」，其余档位逐档价两家未同时给出，本站不标",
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

    for c in CASES:
        p = idx.get(c["id"])
        if not p or p.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
            return 1

        out = TMP / f"{c['slug']}.txt"
        url = f"https://www.oppo.com/cn/smartphones/series-find-x/{c['slug']}/specs/"
        r = subprocess.run(["node", str(DUMP), url, str(out), "9000"],
                           cwd=str(ROOT), capture_output=True, text=True,
                           encoding="utf-8", timeout=240)
        if r.returncode != 0 or not out.exists():
            print(f"[中止] {c['name']} 官网参数页渲染失败")
            return 1
        t = norm(out.read_text(encoding="utf-8"))

        for tok in c["displayTokens"] + c["cameraTokens"] + [
                c["chipToken"], c["weightToken"], c["batteryToken"], "80 W 超级闪充"]:
            if tok not in t:
                print(f"[中止] {c['name']} 官网页未见「{tok}」")
                return 1
        for combo in c["combos"]:
            if combo not in t:
                print(f"[中止] {c['name']} 官网页存储档位缺「{combo}」")
                return 1
        # 官方页列出的档位必须与我们要写的完全一致（多一档少一档都算不一致）
        block = re.search(r"机身存储容量\s*(.{0,120})", t)
        if not block:
            print(f"[中止] {c['name']} 官网页找不到存储段")
            return 1
        listed = re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", block.group(1))
        if sorted(listed) != sorted(c["combos"]):
            print(f"[中止] {c['name']} 存储档位与官网页不一致：页面 {sorted(set(listed))} vs 脚本 {sorted(c['combos'])}")
            return 1

        for u, toks in c["sources"]:
            body = fetch_text(u)
            miss = [x for x in toks if x not in body]
            if miss:
                print(f"[中止] {c['name']} 媒体源缺 {miss}：{u[:52]}")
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
            "priceSource": c["sources"][0][0],
            "priceSourceName": " / ".join(u.split("/")[2] for u, _ in c["sources"]) + "（口径一致）",
            "announcementSource": c["sources"][1][0],
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "launchDateDisplay": c["launchDateDisplay"],
            "dataNote": "七项硬件取自 OPPO 官网参数页（渲染后读取并逐条 token 校验）；"
                        "官网参数页不列价格，首发价按两家媒体一致口径标注，单方报价未采信",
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
             "sourceUrl": url, "evidenceText": "参数页「快速充电」：80 W 超级闪充。", "note": "已核"},
            {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"参数页「尺寸与重量」：{c['weightToken']}。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "参数页「存储」：" + "、".join(c["combos"]) + "。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": c["dateValue"], "valueAtAudit": c["dateValue"],
             "status": "unverified_missing_or_insufficient_official_evidence",
             "sourceUrl": c["sources"][0][0],
             "evidenceText": "媒体写明发布与开售日期；OPPO 参数页不列日期，未取到官方到日口径，按豁免处理。",
             "note": "官方参数页无日期"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
             "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
             "status": "cross_checked_press_reports", "sourceUrls": [u for u, _ in c["sources"]],
             "evidenceText": f"{c['name']} {c['priceClaim']}；两家独立媒体口径一致。",
             "note": "媒体价（两家一致）"},
        ]
        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期",
            "reason": "OPPO 官网参数页不列上市与开售日期，媒体只报道到日、未提供官方到日口径，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计",
        }]
        p["auditNotes"] = [
            f"{TODAY} OPPO 参数页渲染后逐条 token 校验（屏幕/处理器/影像/电池/充电/重量/容量七项官方核对）",
            f"{TODAY} 价格走媒体价档：{c['priceNote']}",
            f"{TODAY} 口径修正：原 priceType 标 official_launch_msrp，但原 priceSource 为"
            f"新闻稿/官网首页/发布会报道，官网参数页并无可读价格，故改判 press_reported_launch",
        ]
        print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
