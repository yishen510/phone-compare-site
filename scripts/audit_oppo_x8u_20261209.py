#!/usr/bin/env python3
"""OPPO Find X8 Ultra：官网参数页（渲染）+ 中证网 / 中国经济网两家一致的发布价。

注意两处容易取错的地方：
  1. 电池是双电芯，页面写「2×3050 mAh…等效 6100 mAh」，直接抓第一个 mAh 会拿成 3050
  2. 官方页只列 12GB+256GB / 16GB+512GB 两档；16GB+1TB 是卫星通信版（7999），不属本条目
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

CS = "https://www.cs.com.cn/cj2020/202504/t20250411_6484934.html"
CE = "https://www.ce.cn/cysc/tech/gd2012/202504/11/t20250411_39342322.shtml"

CASE = dict(
    id="oppo-x8u", name="OPPO Find X8 Ultra", slug="find-x8-ultra",
    price=6499, entry="12GB+256GB",
    combos=["12GB+256GB", "16GB+512GB"],
    display="6.82 英寸 3168×1440",
    displayTokens=["6.82 英寸", "QHD+ 3168×1440 像素"],
    chip="高通骁龙®8至尊版移动平台",
    chipToken="高通骁龙®8至尊版移动平台，8 核心，最高主频 4.32GHz",
    camera="5000 万像素广角主摄 + 5000 万像素超广角 + 5000 万像素长焦 + 5000 万像素超长焦 "
           "+ 200 万像素丹霞原彩镜头；前置 3200 万像素",
    cameraTokens=["5000 万像素广角摄像头：f/1.8", "5000 万像素超广角摄像头：f/2.0",
                  "5000 万像素长焦摄像头：f/2.1", "5000 万像素超长焦摄像头：f/3.1",
                  "200 万像素丹霞原彩镜头：f/2.5", "3200 万像素摄像头：f/2.4"],
    battery="6100mAh（典型值，双电芯等效）",
    batteryToken="2×3050 mAh/23.38 Wh（典型值），等效 6100 mAh 电池能量",
    weight="226克", weightToken="约 226 克",
    dateValue="2025年4月10日发布、4月16日开售",
    launchDateDisplay="2025年04月16日",
    sources=[(CS, ["6499", "6999"]), (CE, ["6499", "6999"])],
    priceClaim="12GB+256GB 6499 / 16GB+512GB 6999（16GB+1TB 为卫星通信版 7999，不属本条目）",
    priceNote="中证网、中国经济网逐档一致，卫星通信版单列不计入本条目价格",
)


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t)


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
    out = TMP / f"{c['slug']}.txt"
    url = f"https://www.oppo.com/cn/smartphones/series-find-x/{c['slug']}/specs/"
    r = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists():
        print(f"[中止] {c['name']} 官网参数页渲染失败")
        return 1
    t = norm(out.read_text(encoding="utf-8"))

    for tok in c["displayTokens"] + c["cameraTokens"] + [
            c["chipToken"], c["weightToken"], c["batteryToken"], "100 W 超级闪充"]:
        if tok not in t:
            print(f"[中止] {c['name']} 官网页未见「{tok}」")
            return 1
    block = re.search(r"机身存储容量\s*(.{0,120})", t)
    listed = re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", block.group(1)) if block else []
    if sorted(set(listed)) != sorted(c["combos"]):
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
        "battery": c["battery"], "charging": "100W 有线快充", "weight": c["weight"],
        "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
        "quoteTargetStorage": c["entry"],
        "priceCN": c["price"], "priceType": "press_reported_launch",
        "priceText": f"媒体口径首发价（{c['entry']}），非当前售价；OPPO 官网参数页不列价格",
        "source": url, "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
        "priceSource": CS, "priceSourceName": "中证网 / 中国经济网（逐档一致）",
        "announcementSource": CE,
        "auditStatus": "verified_press_price",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        "launchDateDisplay": c["launchDateDisplay"],
        "dataNote": "七项硬件取自 OPPO 官网参数页（渲染后逐条 token 校验）；官网参数页不列价格，"
                    "首发价按中证网与中国经济网一致的档位表标注",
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
         "sourceUrl": url, "evidenceText": f"参数页「电池容量」：{c['batteryToken']}（双电芯串联）。",
         "note": "双电芯，取等效容量"},
        {"field": "充电", "value": "100W 有线快充", "valueAtAudit": "100W 有线快充", "status": VERIFIED,
         "sourceUrl": url, "evidenceText": "参数页「快速充电」：100 W 超级闪充。", "note": "已核"},
        {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
         "sourceUrl": url, "evidenceText": f"参数页「尺寸与重量」：{c['weightToken']}。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
         "sourceUrl": url, "evidenceText": "参数页「存储」：12GB+256GB、16GB+512GB。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": c["dateValue"], "valueAtAudit": c["dateValue"],
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": CS,
         "evidenceText": "中证网写明 4 月 10 日发布、4 月 16 日开售；OPPO 参数页不列日期，按豁免处理。",
         "note": "官方参数页无日期"},
        {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
         "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
         "status": "cross_checked_press_reports", "sourceUrls": [u for u, _ in c["sources"]],
         "evidenceText": f"{c['name']} {c['priceClaim']}；中证网与中国经济网逐档一致。",
         "note": "媒体价（两家逐档一致）"},
    ]
    p["fieldExemptions"] = [{
        "field": "正式发布/开售日期",
        "reason": "OPPO 官网参数页不列上市与开售日期，媒体只报道到日、未提供官方到日口径，故按可豁免字段处理",
        "decidedAt": TODAY, "decidedBy": "审计",
    }]
    p["auditNotes"] = [
        f"{TODAY} OPPO 参数页渲染后逐条 token 校验（屏幕/处理器/影像/电池/充电/重量/容量七项官方核对）",
        f"{TODAY} 价格走媒体价档：{c['priceNote']}",
        f"{TODAY} 电池为双电芯，页面「2×3050 mAh 等效 6100 mAh」，取等效 6100，不取 3050",
        f"{TODAY} 口径修正：原 priceType 标 official_launch_msrp 但官网参数页无可读价格，改判 press_reported_launch",
    ]
    print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
