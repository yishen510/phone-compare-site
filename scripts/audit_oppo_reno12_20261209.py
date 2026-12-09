#!/usr/bin/env python3
"""OPPO Reno 12 / Reno 12 Pro：官网参数页（渲染后读取）+ 两家媒体一致的发布价。

两台机共用一份外观/屏幕/影像/电池规格（官方发布会口径：「这一代 Reno 系列采用统一的
外观、屏幕、前置/超广角/长焦、电池/充电规格」），所以合并在一个脚本里跑，避免两次渲染。

价格档位：OPPO 官网参数页已下架价格（页面写「已售罄」），只能走媒体价档。
    太平洋科技发布会稿 + 闽南网（Reno 12）/ 腾讯新闻（Reno 12 Pro）两家均给出完整档位表。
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
PCONLINE = "https://mobile.pconline.com.cn/1747/17470669.html"

CASES = [
    dict(
        id="oppo-reno-12", name="OPPO Reno 12", slug="reno12",
        price=2699, entry="12GB+256GB",
        prices={"12GB+256GB": 2699, "12GB+512GB": 2999, "16GB+256GB": 2999, "16GB+512GB": 3199},
        weight="179克", weightToken="约 179 克",
        chip="天玑8250 星速版", chipToken="天玑8250 星速版，8 核心，最高主频 3.1GHz",
        camera="5000 万像素广角主摄 + 5000 万像素人像长焦 + 112° 超广角；前置 5000 万像素",
        cameraTokens=["5000 万广角主摄镜头", "5000 万单反级人像镜头", "112 度超广角镜头", "5000 万超感光猫眼镜头"],
        display="6.70 英寸 2412×1080", displayTokens=["6.70 英寸（对角线）", "2412×1080 像素"],
        media=[PCONLINE, "https://www.mnw.cn/news/digi/2921043.html"],
        mediaName="太平洋科技 / 闽南网（口径一致）",
    ),
    dict(
        id="oppo-reno-12-pro", name="OPPO Reno 12 Pro", slug="reno12-pro",
        price=3399, entry="12GB+256GB",
        prices={"12GB+256GB": 3399, "16GB+256GB": 3699, "16GB+512GB": 3999},
        weight="184克（银幻紫）/183克（香槟金，乌木黑）",
        weightToken="约 184 克 （银幻紫）",
        chip="天玑9200+ 星速版", chipToken="天玑9200+ 星速版，8 核心，最高主频 3.35GHz",
        camera="5000 万像素广角主摄 + 5000 万像素人像长焦 + 112° 超广角；前置 5000 万像素",
        cameraTokens=["5000 万单反级广角主摄", "5000 万单反级人像镜头", "112 度超广角镜头", "5000 万超感光猫眼镜头"],
        display="6.70 英寸 2412×1080", displayTokens=["6.70 英寸（对角线）", "2412×1080 像素"],
        media=[PCONLINE, "https://view.inews.qq.com/k/20240523A08E3200"],
        mediaName="太平洋科技 / 腾讯新闻（口径一致）",
    ),
]


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t)


def fetch_text(url: str) -> str:
    raw = urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30
    ).read().decode("utf-8", "ignore")
    # 千分位归一：「2,699 元」与「2699 元」等价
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
        url = f"https://www.oppo.com/cn/smartphones/series-reno/{c['slug']}/specs/"
        r = subprocess.run(["node", str(DUMP), url, str(out), "9000"],
                           cwd=str(ROOT), capture_output=True, text=True,
                           encoding="utf-8", timeout=240)
        if r.returncode != 0 or not out.exists():
            print(f"[中止] {c['name']} 官网参数页渲染失败")
            return 1
        t = norm(out.read_text(encoding="utf-8"))

        # —— 官网七项，逐条 token 校验（不靠模糊正则，宁可报错也不猜） ——
        for tok in c["displayTokens"] + c["cameraTokens"] + [c["chipToken"], c["weightToken"],
                                                             "典型容量：5000 mAh", "80 W 超级闪充"]:
            if tok not in t:
                print(f"[中止] {c['name']} 官网页未见「{tok}」")
                return 1
        for combo in c["prices"]:
            if combo not in t:
                print(f"[中止] {c['name']} 官网页存储档位缺「{combo}」")
                return 1

        combos = sorted(c["prices"], key=lambda x: (int(re.match(r"\d+", x).group(0)),
                                                    int(re.search(r"\+(\d+)", x).group(1))))
        if combos[0] != c["entry"] or c["prices"][c["entry"]] != c["price"]:
            print(f"[中止] {c['name']} 起售档位/价格与档位表不一致")
            return 1

        # —— 两家媒体的完整档位表必须逐档对上 ——
        for u in c["media"]:
            body = fetch_text(u)
            for combo, val in c["prices"].items():
                if str(val) not in body:
                    print(f"[中止] {c['name']} 媒体源未见 {val}（{combo}）：{u[:48]}")
                    return 1

        display = c["display"]
        print(f"[自检] {c['id']} | {c['name']} | ¥{c['price']}（{c['entry']}） | {display} | "
              f"{c['chip']} | {c['weight']} | {c['camera'][:36]}")

        p.update({
            "display": display, "chip": c["chip"], "camera": c["camera"],
            "battery": "5000mAh（典型值）", "charging": "80W 有线快充", "weight": c["weight"],
            "storage": " / ".join(combos), "storageOptions": combos, "quoteTargetStorage": c["entry"],
            "priceCN": c["price"], "priceType": "press_reported_launch",
            "priceText": f"媒体口径首发价（{c['entry']}），非当前售价；OPPO 官网参数页已下架价格，发布会报道两家一致",
            "source": url, "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
            "priceSource": c["media"][0], "priceSourceName": c["mediaName"],
            "announcementSource": c["media"][1],
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "launchMonth": "2024-05", "launchDateDisplay": "2024年05月31日",
            "dataNote": "七项硬件取自 OPPO 官网参数页（渲染后读取）；首发价取自两家媒体一致的档位表，"
                        "官网参数页已无价格，故按媒体价档标注，未采信单方报价",
        })

        date_value = "2024年5月23日发布、5月31日开售"
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"参数页「显示」：{c['displayTokens'][0]}；{c['displayTokens'][1]}。",
             "note": "已核"},
            {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"参数页「移动平台」：{c['chipToken']}。", "note": "已核"},
            {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
             "sourceUrl": url,
             "evidenceText": "参数页「摄像头」后置：" + "；".join(c["cameraTokens"][:3]) +
                             "。前置：" + c["cameraTokens"][3] + "。",
             "note": "超广角官方只标 112°，未标像素，故不写像素数"},
            {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "参数页「电池容量」：典型容量 5000 mAh（额定 4880 mAh）。",
             "note": "已核"},
            {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "参数页「快速充电」：80 W 超级闪充。", "note": "已核"},
            {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": f"参数页「尺寸与重量」：{c['weight']}。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": "参数页「存储」：" + "、".join(combos) + "。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": date_value, "valueAtAudit": date_value,
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": c["media"][0],
             "evidenceText": "媒体写明 5 月 23 日发布、5 月 31 日开售；OPPO 参数页不列日期，未取到官方到日口径，按豁免处理。",
             "note": "官方参数页无日期"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
             "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
             "status": "cross_checked_press_reports", "sourceUrls": c["media"],
             "evidenceText": f"{c['name']} 档位表 " + " / ".join(f"{k} {v}" for k, v in
                                                                sorted(c["prices"].items(), key=lambda kv: kv[1]))
                             + "，太平洋科技与" + ("腾讯新闻" if "腾讯" in c["mediaName"] else "闽南网") + "两家逐档一致。",
             "note": "媒体价（两家逐档一致）"},
        ]
        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期",
            "reason": "OPPO 官网参数页不列上市与开售日期，发布会报道只到日、未提供官方到日口径，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计",
        }]
        p["auditNotes"] = [
            f"{TODAY} OPPO 参数页渲染后逐条 token 校验（屏幕/处理器/影像/电池/充电/重量/容量七项官方核对）",
            f"{TODAY} 价格走媒体价档：太平洋科技 + {'腾讯新闻' if '腾讯' in c['mediaName'] else '闽南网'} 两家逐档一致，"
            f"{c['entry']} = {c['price']}",
            f"{TODAY} 影像超广角官方页只标 112°、未标像素数，本站不补写 800 万，避免把参数站口径当官方口径",
        ]
        print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
