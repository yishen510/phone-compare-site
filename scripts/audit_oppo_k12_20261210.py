#!/usr/bin/env python3
"""OPPO K12：官网参数页（渲染）+ 两家媒体逐档一致的发布价（标准媒体价档，未用放宽档）。

这台证明了 OPPO 尾部不是「一概做不了」：
  2024 年的 K12 有 TechWeb / 界面新闻 两家完整档位表（8+256 1799 / 12+256 1999 / 12+512 2499），
  2026 年的 A6s Pro / A7 Pro 则只有活动价（ZOL 明写「原价 1999，活动 1799」），两者性质完全不同。

取数注意：
  电池写「典型容量：2750 mAh（双电芯串联设计，等效于5500 mAh）」，必须取等效 5500，不能取 2750。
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
URL = "https://www.oppo.com/cn/smartphones/series-k/k12/specs/"

TECHWEB = "https://www.techweb.com.cn/it/2024-04-24/2943966.shtml"
JIEMIAN = "https://www.jiemian.com/article/11104512.html"

CASE = dict(
    id="oppo-k12", name="OPPO K12",
    price=1799, entry="8GB+256GB",
    combos=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
    display="6.70 英寸 2412×1080",
    displayTokens=["6.70 英寸（对角线）", "2412×1080 像素"],
    chip="第三代骁龙®7 移动平台",
    chipToken="第三代骁龙®7 移动平台，8 核心，最高主频 2.63GHz",
    camera="5000 万像素主摄 + 800 万像素超广角；前置 1600 万像素",
    cameraTokens=["5000 万像素主摄像头：ƒ/1.8", "800 万像素超广角摄像头：ƒ/2.2",
                  "1600 万像素摄像头：ƒ/2.4"],
    battery="5500mAh（典型值，双电芯等效）",
    batteryToken="典型容量：2750 mAh （双电芯串联设计，等效于5500 mAh）",
    weight="186克", weightToken="186 克",
    dateValue="2024年4月24日发布、4月29日开售",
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
    out = TMP / "k12.txt"
    r = subprocess.run(["node", str(DUMP), URL, str(out), "9000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists():
        print(f"[中止] {c['name']} 官网参数页渲染失败")
        return 1

    t = norm(out.read_text(encoding="utf-8"))
    tc = re.sub(r"\s*\+\s*", "+", t)

    for tok in c["displayTokens"] + c["cameraTokens"] + [
            c["chipToken"], c["weightToken"], c["batteryToken"], "100 W 超级闪充"]:
        if tok not in t:
            print(f"[中止] {c['name']} 官网页未见「{tok}」")
            return 1

    block = re.search(r"机身存储容量(.{0,200})", tc)
    listed = re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", block.group(1)) if block else []
    if sorted(set(listed)) != sorted(c["combos"]):
        print(f"[中止] {c['name']} 存储档位与官网页不一致：页面 {sorted(set(listed))} vs 脚本 {sorted(c['combos'])}")
        return 1

    tokens = ["1799", "1999", "2499"]
    for u in (TECHWEB, JIEMIAN):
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
        "battery": c["battery"], "charging": "100W 有线快充", "weight": c["weight"],
        "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
        "quoteTargetStorage": c["entry"],
        "priceCN": c["price"], "priceType": "press_reported_launch",
        "priceText": f"媒体口径首发价（{c['entry']}），非当前售价；官网参数页不列价格",
        "source": URL, "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
        "priceSource": TECHWEB, "priceSourceName": "TechWeb / 界面新闻（逐档一致）",
        "announcementSource": JIEMIAN,
        "auditStatus": "verified_press_price",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        "launchDateDisplay": "2024年04月29日",
        "dataNote": "七项硬件取自 OPPO 官网参数页（渲染后逐条 token 校验）；官网参数页不列价格，"
                    "首发价按 TechWeb 与界面新闻逐档一致的价格表标注",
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
         "sourceUrl": URL, "evidenceText": f"参数页「电池容量」：{c['batteryToken']}（双电芯串联，取等效值）。",
         "note": "双电芯，取等效容量"},
        {"field": "充电", "value": "100W 有线快充", "valueAtAudit": "100W 有线快充", "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": "参数页「快速充电」：100 W 超级闪充。", "note": "已核"},
        {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": f"参数页「尺寸与重量」：{c['weightToken']}。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": "参数页「存储」：" + "、".join(c["combos"]) + "。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": c["dateValue"], "valueAtAudit": c["dateValue"],
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": TECHWEB,
         "evidenceText": "TechWeb 写明 4 月 24 日开启预售、4 月 29 日 10:00 开售；OPPO 参数页不列日期，按豁免处理。",
         "note": "官方参数页无日期"},
        {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
         "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
         "status": "cross_checked_press_reports", "sourceUrls": [TECHWEB, JIEMIAN],
         "evidenceText": "OPPO K12 8GB+256GB 1799 / 12GB+256GB 1999 / 12GB+512GB 2499，"
                         "TechWeb 与界面新闻逐档一致；同稿写明 4 月 29 日 10:00 开售。",
         "note": "媒体价（两家逐档一致）"},
    ]
    p["fieldExemptions"] = [{
        "field": "正式发布/开售日期",
        "reason": "OPPO 官网参数页不列上市与开售日期，媒体只报道到日、未提供官方到日口径，故按可豁免字段处理",
        "decidedAt": TODAY, "decidedBy": "审计",
    }]
    p["auditNotes"] = [
        f"{TODAY} OPPO 参数页渲染后逐条 token 校验（屏幕/处理器/影像/电池/充电/重量/容量七项官方核对）",
        f"{TODAY} 价格走媒体价档：TechWeb + 界面新闻逐档一致，8GB+256GB = 1799",
        f"{TODAY} 电池为双电芯，页面写「典型容量 2750 mAh（等效于 5500 mAh）」，取等效 5500",
        f"{TODAY} 本条未使用放宽档：2024 年的 K12 有完整两家媒体档位表，证据强度与 2026 年 A 系不同",
    ]
    print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
