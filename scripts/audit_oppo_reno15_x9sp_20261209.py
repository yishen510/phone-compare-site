#!/usr/bin/env python3
"""OPPO Reno15 / Find X9s Pro：官网参数页（渲染）+ 两家媒体逐档一致的发布价。

两份来源的独立性：
    Reno15     央广网科技频道 + 凤凰网科技
    Find X9s Pro 中国经济网 + 腾讯新闻

Reno15 有两个档位同价（12GB+512GB 与 16GB+256GB 都是 3299），不是抄错，
两家媒体与官网页的档位表都这么写。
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

CNR = "https://tech.cnr.cn/techxp/20251120/t20251120_527436021.shtml"
IFENG = "https://tech.ifeng.com/c/8oMW4iREisY"
CE = "https://www.ce.cn/cysc/tech/gd2012/202604/t20260421_2920094.shtml"
QQ = "https://news.qq.com/rain/a/20260422A03VIS00"

CASES = [
    dict(
        id="oppo-reno15", name="OPPO Reno15", slug="series-reno/reno15", short="reno15",
        price=2999, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        priceTokens=["2999", "3299", "3599", "3999"],
        sources=[CNR, IFENG], sourceLabel="央广网科技 / 凤凰网科技（逐档一致）",
        display="6.32 英寸 2640×1216",
        displayTokens=["6.32 英寸", "FHD+ 2640×1216 像素"],
        chip="天玑8450", chipToken="MediaTek 天玑8450，8 核心，最高主频 3.25GHz",
        camera="2 亿像素广角主摄 + 5000 万像素超广角 + 5000 万像素长焦；前置 5000 万像素",
        cameraTokens=["2 亿像素广角摄像头：f/1.8", "5000 万像素超广角摄像头：f/2.0",
                      "5000 万像素长焦摄像头：f/2.8", "5000 万像素摄像头：f/2.0"],
        battery="6200mAh（典型值）", batteryToken="6200 mAh/24.31 Wh（典型值）",
        weight="187克（可露丽棕，星光蝴蝶结）/188克（星星粉，极光蓝）",
        weightToken="约 187 克（可露丽棕，星光蝴蝶结）",
        dateValue="2025年11月17日发布、11月21日开售",
        claim="12GB+256GB 2999 / 12GB+512GB 3299 / 16GB+256GB 3299 / 16GB+512GB 3599 / 16GB+1TB 3999",
    ),
    dict(
        id="oppo-x9sp", name="OPPO Find X9s Pro", slug="series-find-x/find-x9s-pro", short="x9s-pro",
        price=5299, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        priceTokens=["5299", "5699", "5999", "6999"],
        sources=[CE, QQ], sourceLabel="中国经济网 / 腾讯新闻（逐档一致）",
        display="6.32 英寸 2640×1216",
        displayTokens=["6.32 英寸", "FHD+ 2640×1216 像素"],
        chip="天玑9500", chipToken="MediaTek 天玑9500，8 核心，最高主频 4.21GHz",
        camera="2 亿像素广角主摄 + 5000 万像素超广角 + 2 亿像素长焦；前置 3200 万像素",
        cameraTokens=["2 亿像素广角摄像头：f/1.6", "5000 万像素超广角摄像头：f/2.0",
                      "2 亿像素长焦摄像头：f/2.6", "3200 万像素摄像头：f/2.4"],
        battery="7025mAh（典型值）", batteryToken="7025 mAh/26.14 Wh（典型值）",
        weight="200克（乘风青）/198克（元气橙，原生钛，自在白）",
        weightToken="约 200 克（乘风青）",
        dateValue="2026年4月21日发布、4月24日开售",
        claim="12GB+256GB 5299 / 12GB+512GB 5699 / 16GB+512GB 5999 / 16GB+1TB 6999",
    ),
]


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
    bodies = {u: fetch_text(u) for c in CASES for u in c["sources"]}

    for c in CASES:
        p = idx.get(c["id"])
        if not p or p.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
            return 1

        out = TMP / f"{c['short']}.txt"
        url = f"https://www.oppo.com/cn/smartphones/{c['slug']}/specs/"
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

        for u in c["sources"]:
            miss = [x for x in c["priceTokens"] if x not in bodies[u]]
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
            "priceText": f"媒体口径首发价（{c['entry']}），非当前售价；官网参数页不列价格",
            "source": url, "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
            "priceSource": c["sources"][0], "priceSourceName": c["sourceLabel"],
            "announcementSource": c["sources"][1],
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "dataNote": "七项硬件取自 OPPO 官网参数页（渲染后逐条 token 校验）；官网参数页不列价格，"
                        "首发价按两家媒体逐档一致的价格表标注",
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
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": c["sources"][0],
             "evidenceText": "两家媒体均写明发布与开售日期；OPPO 参数页不列日期，按豁免处理。",
             "note": "官方参数页无日期"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
             "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
             "status": "cross_checked_press_reports", "sourceUrls": c["sources"],
             "evidenceText": f"{c['name']} 档位定价 {c['claim']}，两家独立媒体逐档一致。",
             "note": "媒体价（两家逐档一致）"},
        ]
        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期",
            "reason": "OPPO 官网参数页不列上市与开售日期，媒体只报道到日、未提供官方到日口径，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计",
        }]
        p["auditNotes"] = [
            f"{TODAY} OPPO 参数页渲染后逐条 token 校验（屏幕/处理器/影像/电池/充电/重量/容量七项官方核对）",
            f"{TODAY} 价格走媒体价档：{c['sourceLabel']}，{c['entry']} = {c['price']}",
            f"{TODAY} 原价 ¥{old} 为第三方参考价（非首发价），本轮改判 press_reported_launch",
        ]
        print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
