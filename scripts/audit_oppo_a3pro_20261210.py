#!/usr/bin/env python3
"""OPPO A3 Pro：官网参数页（渲染）+ 经济网 / 腾讯新闻逐档一致（标准媒体价档）。

A3 Pro 是 2024-04 机型，和 K12 一样有正规发布会报道，**不需要用放宽档**。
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
URL = "https://www.oppo.com/cn/smartphones/series-a/a3-pro/specs/"

CEWEEKLY = "https://www.ceweekly.cn/life/2024/0415/441553.html"
QQ = "https://news.qq.com/rain/a/20240415A034W100"

CASE = dict(
    id="oppo-a3-pro", name="OPPO A3 Pro",
    price=1999, entry="8GB+256GB",
    combos=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
    display="6.70 英寸 2412×1080",
    displayTokens=["6.70 英寸（对角线）", "2412×1080 像素"],
    chip="天玑7050", chipToken="天玑7050，8 核心，最高主频 2.6GHz",
    camera="6400 万像素主摄 + 200 万像素人像；前置 800 万像素",
    cameraTokens=["6400 万像素主摄像头：ƒ/1.7", "200 万像素人像摄像头：ƒ/2.4",
                  "800 万像素摄像头：ƒ/2.0"],
    battery="5000mAh（典型值）", batteryToken="典型容量：5000 mAh",
    weight="182克（天青）/177克（云锦粉，远山蓝）", weightToken="182 克（天青）",
    dateValue="2024年4月12日发布、4月19日开售",
)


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
    c = CASE
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}
    p = idx.get(c["id"])
    if not p or p.get("name") != c["name"]:
        print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
        return 1

    TMP.mkdir(parents=True, exist_ok=True)
    out = TMP / "a3pro.txt"
    r = subprocess.run(["node", str(DUMP), URL, str(out), "9000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists():
        print(f"[中止] {c['name']} 官网参数页渲染失败")
        return 1

    t = norm(out.read_text(encoding="utf-8"))
    tc = re.sub(r"\s*\+\s*", "+", t)

    for tok in c["displayTokens"] + c["cameraTokens"] + [
            c["chipToken"], c["weightToken"], c["batteryToken"], "67 W 超级闪充"]:
        if tok not in t:
            print(f"[中止] {c['name']} 官网页未见「{tok}」")
            return 1

    block = re.search(r"机身存储容量(.{0,200})", tc)
    listed = re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", block.group(1)) if block else []
    if sorted(set(listed)) != sorted(c["combos"]):
        print(f"[中止] {c['name']} 存储档位与官网页不一致：页面 {sorted(set(listed))} vs 脚本 {sorted(c['combos'])}")
        return 1

    tokens = ["1999", "2199", "2499"]
    for u in (CEWEEKLY, QQ):
        body = fetch_text(u)
        miss = [x for x in tokens if x not in body]
        if miss:
            print(f"[中止] {c['name']} 媒体源缺 {miss}：{u[:52]}")
            return 1

    old = p.get("priceCN")
    print(f"[自检] {c['id']} | {c['name']} | ¥{old} → ¥{c['price']}（{c['entry']}） | "
          f"{c['display']} | {c['chip']} | {c['weight']} | {c['battery']}")

    p.update({
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": "67W 有线快充", "weight": c["weight"],
        "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
        "quoteTargetStorage": c["entry"],
        "priceCN": c["price"], "priceType": "press_reported_launch",
        "priceText": f"媒体口径首发价（{c['entry']}），非当前售价；官网参数页不列价格",
        "source": URL, "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
        "priceSource": CEWEEKLY, "priceSourceName": "经济网 / 腾讯新闻（逐档一致）",
        "announcementSource": QQ,
        "auditStatus": "verified_press_price",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        "launchDateDisplay": "2024年04月19日",
        "dataNote": "七项硬件取自 OPPO 官网参数页（渲染后逐条 token 校验）；官网参数页不列价格，"
                    "首发价按经济网与腾讯新闻逐档一致的价格表标注",
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": c["display"], "valueAtAudit": c["display"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": f"参数页「显示」：{c['displayTokens'][0]}；{c['displayTokens'][1]}。",
         "note": "已核"},
        {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": f"参数页「移动平台」：{c['chipToken']}。", "note": "已核"},
        {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": "参数页「摄像头」：" + "；".join(c["cameraTokens"]) + "。", "note": "已核"},
        {"field": "电池", "value": c["battery"], "valueAtAudit": c["battery"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": f"参数页「电池容量」：{c['batteryToken']}。", "note": "已核"},
        {"field": "充电", "value": "67W 有线快充", "valueAtAudit": "67W 有线快充", "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": "参数页「快速充电」：67 W 超级闪充。", "note": "已核"},
        {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": f"参数页「尺寸与重量」：{c['weightToken']}。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": "参数页「存储」：" + "、".join(c["combos"]) + "。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": c["dateValue"], "valueAtAudit": c["dateValue"],
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": QQ,
         "evidenceText": "腾讯新闻写明 4 月 12 日预售、4 月 19 日 10:00 全面开售；OPPO 参数页不列日期，按豁免处理。",
         "note": "官方参数页无日期"},
        {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
         "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
         "status": "cross_checked_press_reports", "sourceUrls": [CEWEEKLY, QQ],
         "evidenceText": "OPPO A3 Pro 8+256GB 1999 / 12+256GB 2199 / 12+512GB 2499，"
                         "经济网与腾讯新闻逐档一致。",
         "note": "媒体价（两家逐档一致）"},
    ]
    p["fieldExemptions"] = [{
        "field": "正式发布/开售日期",
        "reason": "OPPO 官网参数页不列上市与开售日期，媒体只报道到日、未提供官方到日口径，故按可豁免字段处理",
        "decidedAt": TODAY, "decidedBy": "审计",
    }]
    p["auditNotes"] = [
        f"{TODAY} OPPO 参数页渲染后逐条 token 校验（屏幕/处理器/影像/电池/充电/重量/容量七项官方核对）",
        f"{TODAY} 价格走媒体价档：经济网 + 腾讯新闻逐档一致，8GB+256GB = 1999",
        f"{TODAY} 本条未使用放宽档：2024 年机型有完整两家媒体档位表",
    ]
    print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
