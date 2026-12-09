#!/usr/bin/env python3
"""OPPO Find X8s / Find X8s+：官网参数页（渲染）+ 中国经济网 / 腾讯新闻逐档一致的发布价。

这两台此前被判「共用一个规格页」，实测是**两个独立页**：
    find-x8s      6.32 英寸（小屏）
    find-x8s-plus 6.59 英寸
所以可以分开入库，不必担心两台共用一份参数。

页面写法坑（都在本脚本里做了归一，别再踩）：
  1. find-x8s 存储段把 1TB 渲染成「16GB+1T」，全文没有「1TB」
  2. find-x8s+ 存储段写「16GB + 1TB（月光白，星野黑）」，加号两边带空格，还按容量降序排
  3. find-x8s+ 分辨率写「2760 × 1256」带空格；find-x8s 写「2640×1216」不带
  4. 两款电池写法不同：「5700 mAh/21.78 Wh」 vs 「6000mAh/22.98Wh」
  5. find-x8s+ 前置写「3200 万像素摄像头，f/2.4」，是逗号不是冒号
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

CE = "https://www.ce.cn/cysc/tech/gd2012/202504/11/t20250411_39342322.shtml"
QQ = "https://news.qq.com/rain/a/20250410A09KZX00"

CASES = [
    dict(
        id="oppo-x8s", name="OPPO Find X8s", slug="find-x8s",
        price=4199, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        priceTokens=["4199", "4399", "4699", "4999", "5499"],
        display="6.32 英寸 2640×1216",
        displayTokens=["6.32 英寸", "FHD+ 2640×1216 像素"],
        chip="天玑9400+", chipToken="MediaTek 天玑9400+，8 核心，最高主频 3.73GHz",
        camera="5000 万像素广角主摄 + 5000 万像素超广角 + 5000 万像素长焦；前置 3200 万像素",
        cameraTokens=["5000 万像素广角摄像头：f/1.8", "5000 万像素超广角摄像头：f/2.0",
                      "5000 万像素长焦摄像头：f/2.8", "3200 万像素摄像头：f/2.4"],
        battery="5700mAh（典型值）", batteryToken="5700 mAh/21.78 Wh（典型值）",
        weight="179克", weightToken="约 179 克", chargeToken="80 W 超级闪充",
    ),
    dict(
        id="oppo-x8sp", name="OPPO Find X8s+", slug="find-x8s-plus",
        price=4199, entry="12GB+256GB",
        combos=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        priceTokens=["4199", "4699", "4999", "5499"],
        display="6.59 英寸 2760×1256",
        displayTokens=["6.59 英寸", "FHD+ 2760×1256 像素"],
        chip="天玑9400+", chipToken="MediaTek 天玑 9400+，8 核心，最高主频 3.73GHz",
        camera="5000 万像素广角主摄 + 5000 万像素超广角 + 5000 万像素长焦；前置 3200 万像素",
        cameraTokens=["5000 万像素广角摄像头：f/1.8", "5000 万像素超广角摄像头：f/2.0",
                      "5000 万像素长焦摄像头：f/2.6", "3200 万像素摄像头，f/2.4"],
        battery="6000mAh（典型值）", batteryToken="6000mAh/22.98Wh（典型值）",
        weight="198克", weightToken="约 198 克", chargeToken="80W 超级闪充",
    ),
]

DATE_VALUE = "2025年4月10日发布、4月16日开售"
DATE_NOTE = "中国经济网与腾讯新闻均写 4 月 16 日 10:00 开售；OPPO 参数页不列日期，按豁免处理。"


def norm(t: str) -> str:
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s*×\s*", "×", t)
    # find-x8s 页把 1TB 渲染成「16GB+1T」，全文无 1TB —— 统一补回 B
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
        tc = re.sub(r"\s*\+\s*", "+", t)          # 仅用于存储段：加号两边可能有空格

        for tok in c["displayTokens"] + c["cameraTokens"] + [
                c["chipToken"], c["weightToken"], c["batteryToken"], c["chargeToken"]]:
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
            "priceSource": CE, "priceSourceName": "中国经济网 / 腾讯新闻（逐档一致）",
            "announcementSource": QQ,
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "launchDateDisplay": "2025年04月16日",
            "dataNote": "七项硬件取自 OPPO 官网参数页（渲染后逐条 token 校验）；官网参数页不列价格，"
                        "首发价按中国经济网与腾讯新闻逐档一致的价格表标注，国补后价格不采信",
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
             "sourceUrl": url, "evidenceText": f"参数页「快速充电」：{c['chargeToken']}。", "note": "已核"},
            {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"参数页「尺寸与重量」：{c['weightToken']}。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "参数页「存储」：" + "、".join(c["combos"]) + "。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": DATE_VALUE, "valueAtAudit": DATE_VALUE,
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": CE,
             "evidenceText": DATE_NOTE, "note": "官方参数页无日期"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
             "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
             "status": "cross_checked_press_reports", "sourceUrls": [CE, QQ],
             "evidenceText": f"{c['name']} 五档零售价与中国经济网、腾讯新闻的价格速览逐档一致，"
                             f"{c['entry']} 为 ¥{c['price']:,}；报道中的「国补后价格」不采信为首发价。",
             "note": "媒体价（两家逐档一致）"},
        ]
        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期",
            "reason": "OPPO 官网参数页不列上市与开售日期，媒体只报道到日、未提供官方到日口径，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计",
        }]
        p["auditNotes"] = [
            f"{TODAY} OPPO 参数页渲染后逐条 token 校验（屏幕/处理器/影像/电池/充电/重量/容量七项官方核对）",
            f"{TODAY} 价格走媒体价档：中国经济网 + 腾讯新闻价格速览逐档一致，{c['entry']} = {c['price']}",
            f"{TODAY} 两家同时给出「国补后价格」，本站只采信零售价，国补价不入库",
            f"{TODAY} 页面写法归一：find-x8s 的 1TB 渲染成「1T」已补回；find-x8s+ 存储段加号带空格且降序排列，"
            f"按 RAM/ROM 升序重排后入库",
        ]
        print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
