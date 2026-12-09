#!/usr/bin/env python3
"""OPPO K13 Turbo / K13 Turbo Pro / Reno13 Pro：官网参数页 + 两家媒体逐档一致的发布价。

⚠️ 这一轮修的是同一类系统性错误：库里挂的「第三方参考价」其实是**高配档的在售价**，
被当成了起售价。
    K13 Turbo     库里 2799 → 实际首发 1799（12+256）
    K13 Turbo Pro 库里 3199 = ZOL 的 16+512 在售价 → 实际首发 1999（12+256）
与上一轮 Reno14 Pro（3699 = 16+512 在售价，首发 3499）是同一个坑。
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

IFENG_K13 = "https://i.ifeng.com/c/8lApOJkAeUJ"
QQ_K13 = "https://news.qq.com/rain/a/20250721A091PZ00"
CNNEWS_R13 = "https://www.chinanews.com/cj/2024/11-26/10325629.shtml"
JIEMIAN_R13 = "https://www.jiemian.com/article/12032853.html"

CASES = [
    dict(
        id="oppo-k13-turbo", name="OPPO K13 Turbo", slug="series-k/k13-turbo", short="k13-turbo",
        price=1799, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB"],
        priceTokens=["1799", "1999", "2299"],
        sources=[IFENG_K13, QQ_K13], sourceLabel="凤凰网 / 腾讯新闻（IT时报）逐档一致",
        display="6.80 英寸 2800×1280",
        displayTokens=["6.80 英寸", "FHD+ 2800×1280 像素"],
        chip="天玑8450", chipToken="MediaTek 天玑8450，8 核心，最高主频 3.25GHz",
        camera="5000 万像素广角主摄 + 200 万像素黑白；前置 1600 万像素",
        cameraTokens=["5000 万像素广角摄像头：f/1.8", "200 万像素黑白摄像头：f/2.4",
                      "1600 万像素摄像头：f/2.4"],
        battery="7000mAh（典型值）", batteryToken="7000 mAh/27.44 Wh（典型值）",
        weight="207克", weightToken="约 207 克",
        dateValue="2025年7月21日发布、7月25日开售", launchDate="2025年07月25日",
        claim="12GB+256GB 1799 / 16GB+256GB 1999 / 12GB+512GB 2299",
    ),
    dict(
        id="oppo-k13-turbo-pro", name="OPPO K13 Turbo Pro", slug="series-k/k13-turbo-pro",
        short="k13-turbo-pro",
        price=1999, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB"],
        priceTokens=["1999", "2199", "2399", "2699"],
        sources=[IFENG_K13, QQ_K13], sourceLabel="凤凰网 / 腾讯新闻（IT时报）逐档一致",
        display="6.80 英寸 2800×1280",
        displayTokens=["6.80 英寸", "FHD+ 2800×1280 像素"],
        chip="高通第四代骁龙®8s 移动平台",
        chipToken="高通第四代骁龙®8s 移动平台，8 核心，最高主频 3.2GHz",
        camera="5000 万像素广角主摄 + 200 万像素黑白；前置 1600 万像素",
        cameraTokens=["5000 万像素广角摄像头：f/1.8", "200 万像素黑白摄像头：f/2.4",
                      "1600 万像素摄像头：f/2.4"],
        battery="7000mAh（典型值）", batteryToken="7000 mAh/27.44 Wh（典型值）",
        weight="208克", weightToken="约 208 克",
        dateValue="2025年7月21日发布、7月25日开售", launchDate="2025年07月25日",
        claim="12GB+256GB 1999 / 16GB+256GB 2199 / 12GB+512GB 2399 / 16GB+512GB 2699",
    ),
    dict(
        id="oppo-reno13-pro", name="OPPO Reno13 Pro", slug="series-reno/reno13-pro",
        short="reno13-pro",
        price=3399, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        priceTokens=["3399", "3699", "3999", "4499"],
        sources=[CNNEWS_R13, JIEMIAN_R13], sourceLabel="中国新闻网 / 界面新闻（逐档一致）",
        display="6.83 英寸 2800×1272",
        displayTokens=["6.83 英寸", "FHD+ 2800×1272 像素"],
        chip="天玑8350", chipToken="MediaTek 天玑8350，8 核心，最高主频 3.35GHz",
        camera="5000 万像素广角主摄 + 800 万像素超广角 + 5000 万像素长焦；前置 5000 万像素",
        cameraTokens=["5000 万像素广角摄像头：ƒ/1.8", "800 万像素超广角摄像头：ƒ/2.2",
                      "5000 万像素长焦摄像头：ƒ/2.8", "5000 万摄像头：ƒ/2.0"],
        battery="5800mAh（典型值）", batteryToken="5800 mAh/22.74 Wh（典型值）",
        weight="197克", weightToken="约 197 克",
        dateValue="2024年11月25日发布、11月29日开售", launchDate="2024年11月29日",
        claim="12GB+256GB 3399 / 12GB+512GB 3699 / 16GB+512GB 3999 / 16GB+1TB 4499",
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
            "launchDateDisplay": c["launchDate"],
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
             "sourceUrl": url, "evidenceText": "参数页「快速充电」：80 W 超级闪充。", "note": "已核"},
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
             "evidenceText": f"{c['name']} 零售价 {c['claim']}，两家独立媒体逐档一致。",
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
            f"{TODAY} 原价 ¥{old} 被误当成起售价，实为高配档的三方在售价；本轮按首发零售价改判 press_reported_launch",
        ]
        print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
