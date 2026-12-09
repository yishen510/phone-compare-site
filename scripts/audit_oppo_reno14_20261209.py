#!/usr/bin/env python3
"""OPPO Reno14 / Reno14 Pro：官网参数页（渲染）+ 腾讯新闻 / 网易逐档一致的发布价。

这两台库里原来挂的是中关村在线的**在售价**（Reno14 2598、Reno14 Pro 3699），
不是首发价本身：Reno14 Pro 的 3699 其实是 ZOL 的 16+512 档在售价，
而首发 16+512 是 3999。本轮按两家媒体的零售价表改判 press_reported_launch。

国补价（2379.15 / 2999 等）一律不入库 —— 那是补贴后价，不是厂商首发价。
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

QQ = "https://news.qq.com/rain/a/20250515A077AE00"
NETEASE = "https://www.163.com/dy/article/JVKOIPF30511CQ7I.html"

CASES = [
    dict(
        id="oppo-reno14", name="OPPO Reno14", slug="reno14",
        price=2799, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        priceTokens=["2799", "2999", "3099", "3299", "3799"],
        display="6.59 英寸 2760×1256",
        displayTokens=["6.59 英寸", "FHD+ 2760×1256 像素"],
        chip="天玑8350", chipToken="MediaTek 天玑8350，8 核心，最高主频 3.35GHz",
        camera="5000 万像素广角主摄 + 800 万像素超广角 + 5000 万像素长焦；前置 5000 万像素",
        cameraTokens=["5000 万像素广角摄像头：f/1.8", "800 万像素超广角摄像头：f/2.2",
                      "5000 万像素长焦摄像头：f/2.8", "5000 万像素摄像头：f/2.0"],
        battery="6000mAh（典型值）", batteryToken="6000 mAh/23.52 Wh（典型值）",
        weight="187克", weightToken="约 187 克",
    ),
    dict(
        id="oppo-reno14p", name="OPPO Reno14 Pro", slug="reno14-pro",
        price=3499, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        priceTokens=["3499", "3799", "3999", "4499"],
        display="6.83 英寸 2800×1272",
        displayTokens=["6.83 英寸", "FHD+ 2800×1272 像素"],
        chip="天玑8450", chipToken="MediaTek 天玑8450，8 核心，最高主频 3.25GHz",
        camera="5000 万像素广角主摄 + 5000 万像素超广角 + 5000 万像素长焦；前置 5000 万像素",
        cameraTokens=["5000 万像素广角摄像头：f/1.8", "5000 万像素超广角摄像头：f/2.0",
                      "5000 万像素长焦摄像头：f/2.8", "5000 万像素摄像头：f/2.0"],
        battery="6200mAh（典型值）", batteryToken="6200 mAh/24.31 Wh（典型值）",
        weight="201克", weightToken="约 201 克",
    ),
]

DATE_VALUE = "2025年5月15日发布、5月23日开售"
DATE_NOTE = "腾讯新闻与网易均写 5 月 23 日开售；OPPO 参数页不列日期，按豁免处理。"


def norm(t: str) -> str:
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s*×\s*", "×", t)
    t = re.sub(r"(\d{1,4}GB\+\d{1,4})T(?!B)", r"\1TB", t)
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
    bodies = {u: fetch_text(u) for u in (QQ, NETEASE)}

    for c in CASES:
        p = idx.get(c["id"])
        if not p or p.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
            return 1

        out = TMP / f"{c['slug']}.txt"
        url = f"https://www.oppo.com/cn/smartphones/series-reno/{c['slug']}/specs/"
        r = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                           capture_output=True, text=True, encoding="utf-8", timeout=240)
        if r.returncode != 0 or not out.exists():
            print(f"[中止] {c['name']} 官网参数页渲染失败")
            return 1

        t = norm(out.read_text(encoding="utf-8"))
        tc = re.sub(r"\s*\+\s*", "+", t)

        for tok in c["displayTokens"] + c["cameraTokens"] + [
                c["chipToken"], c["weightToken"], c["batteryToken"], "80 W 超级闪充"]:
            if tok not in t:
                print(f"[中止] {c['name']} 官网页未见「{tok}」")
                return 1

        block = re.search(r"机身存储容量(.{0,200})", tc)
        listed = re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", block.group(1)) if block else []
        if sorted(set(listed)) != sorted(c["combos"]):
            print(f"[中止] {c['name']} 存储档位与官网页不一致：页面 {sorted(set(listed))} vs 脚本 {sorted(c['combos'])}")
            return 1

        for u, body in bodies.items():
            miss = [x for x in c["priceTokens"] if x not in body]
            if miss:
                print(f"[中止] {c['name']} 媒体源缺 {miss}：{u[:52]}")
                return 1

        old = p.get("priceCN")
        print(f"[自检] {c['id']} | {c['name']} | ¥{old} → ¥{c['price']}（{c['entry']}） | "
              f"{c['display']} | {c['chip']} | {c['weight']} | {c['battery']}")

        p.update({
            "display": c["display"], "chip": c["chip"], "camera": c["camera"],
            "battery": c["battery"], "charging": "80W 有线快充", "weight": c["weight"],
            "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
            "quoteTargetStorage": c["entry"],
            "priceCN": c["price"], "priceType": "press_reported_launch",
            "priceText": f"媒体口径首发价（{c['entry']}），非当前售价；官网参数页不列价格，国补后价不入库",
            "source": url, "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
            "priceSource": QQ, "priceSourceName": "腾讯新闻 / 网易（逐档一致）",
            "announcementSource": NETEASE,
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "launchDateDisplay": "2025年05月23日",
            "dataNote": "七项硬件取自 OPPO 官网参数页（渲染后逐条 token 校验）；官网参数页不列价格，"
                        "首发价按腾讯新闻与网易逐档一致的零售价表标注，国补后价格不采信",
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
            {"field": "正式发布/开售日期", "value": DATE_VALUE, "valueAtAudit": DATE_VALUE,
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": QQ,
             "evidenceText": DATE_NOTE, "note": "官方参数页无日期"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
             "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
             "status": "cross_checked_press_reports", "sourceUrls": [QQ, NETEASE],
             "evidenceText": f"{c['name']} 零售价表与腾讯新闻、网易逐档一致，{c['entry']} 为 ¥{c['price']:,}；"
                             f"两家同时给出的「国补后价格」不采信为首发价。",
             "note": "媒体价（两家逐档一致）"},
        ]
        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期",
            "reason": "OPPO 官网参数页不列上市与开售日期，媒体只报道到日、未提供官方到日口径，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计",
        }]
        p["auditNotes"] = [
            f"{TODAY} OPPO 参数页渲染后逐条 token 校验（屏幕/处理器/影像/电池/充电/重量/容量七项官方核对）",
            f"{TODAY} 价格走媒体价档：腾讯新闻 + 网易零售价表逐档一致，{c['entry']} = {c['price']}",
            f"{TODAY} 原价 ¥{old} 为第三方在售价（非首发价），本轮改判 press_reported_launch 并换成首发零售价",
            f"{TODAY} 两家同时给出国补后价格（如 2379.15 / 2999），本站只采信零售价，国补价不入库",
        ]
        print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
