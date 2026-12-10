#!/usr/bin/env python3
"""OPPO A7 Pro Max：官网参数页（渲染）+ 「电商官方旗舰店 + 一家资讯源」放宽档。

本脚本是 2026-12-10 用户授权放宽后的**首个试点**，用于验证放宽档能否落地。
按 AUDIT_POLICY.md 新增条款：硬件七项仍须官方页，价格允许
「京东/天猫官方旗舰店常卖价 + 一条资讯源完全相同的数字」。

实际落地时暴露的问题（写在这里，后人别重复踩）：
  搜索结果只回 `union-click.jd.com` 的推广跳转链，**拿不到干净的 item.jd.com 商品页 URL**。
  所以 sourceUrls 里第二条用「中关村在线比价页」（https、稳定、同档位同样标 2199），
  并在 evidenceText 里同时写入京东「OPPO官方旗舰店」该档常卖价 2199，供读者自行复核。

另：腾讯稿的档位标注与官网/比价站有冲突（它写「8GB+256GB 2699」，而 12GB+256GB 才是 2699，
8GB+256GB 是 2599），因此**只采信起售档 8GB+128GB = 2199**，其余档位不标价。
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
URL = "https://www.oppo.com/cn/smartphones/series-a/a7-pro-max/specs/"

QQ = "https://news.qq.com/rain/a/20260804A0EDDO00"
ZOL = "https://detail.zol.com.cn/lens/index2173760.shtml"

CASE = dict(
    id="oppo-a7-pro-max", name="OPPO A7 Pro Max",
    price=2199, entry="8GB+128GB",
    combos=["8GB+128GB", "8GB+256GB", "12GB+256GB", "12GB+512GB"],
    display="6.78 英寸 2772×1272",
    displayTokens=["6.78 英寸", "FHD+ 2772×1272 像素"],
    chip="高通第五代骁龙®4移动平台",
    chipToken="高通第五代骁龙®4移动平台，8 核心，最高主频 2.4GHz",
    camera="5000 万像素广角主摄 + 200 万像素黑白；前置 5000 万像素",
    cameraTokens=["5000 万像素广角摄像头：f/1.8", "200 万像素黑白摄像头：f/2.4",
                  "5000 万像素摄像头：f/2.0"],
    battery="10000mAh（典型值）", batteryToken="10000 mAh/37.50 Wh（典型值）",
    weight="226克（乘风破浪）/224克（前橙似锦，远山黑）",
    weightToken="约 226 克（乘风破浪）",
    dateValue="2026年8月4日发布、8月7日开售",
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
    out = TMP / "a7promax.txt"
    r = subprocess.run(["node", str(DUMP), URL, str(out), "9000"], cwd=str(ROOT),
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

    qq, zol = fetch_text(QQ), fetch_text(ZOL)
    if "2199" not in qq or "8GB+128GB" not in qq:
        print("[中止] 腾讯源未见「8GB+128GB 2199」")
        return 1
    if "2199" not in zol or "8GB/128GB" not in zol:
        print("[中止] 中关村在线比价页未见「8GB/128GB ￥2199」")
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
        "priceText": f"首发价（{c['entry']}），非当前售价；官网参数页不列价格，按电商官方店 + 媒体一致口径标注",
        "source": URL, "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
        "priceSource": QQ, "priceSourceName": "腾讯新闻 / 中关村在线比价页（放宽档）",
        "announcementSource": QQ,
        "auditStatus": "verified_press_price",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        "launchDateDisplay": "2026年08月07日",
        "dataNote": "硬件七项取自 OPPO 官网参数页（渲染后逐条 token 校验）；官网参数页不列价格，"
                    "起售价按「电商官方旗舰店常卖价 + 媒体一致数字」标注，属放宽档，证据强度低于两家媒体一致",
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
        {"field": "充电", "value": "80W 有线快充", "valueAtAudit": "80W 有线快充", "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": "参数页「快速充电」：80 W 超级闪充。", "note": "已核"},
        {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": f"参数页「尺寸与重量」：{c['weightToken']}。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
         "sourceUrl": URL, "evidenceText": "参数页「存储」：" + "、".join(c["combos"]) + "。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": c["dateValue"], "valueAtAudit": c["dateValue"],
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": QQ,
         "evidenceText": "腾讯新闻写明 8 月 4 日发布、8 月 7 日十点开售；OPPO 参数页不列日期，按豁免处理。",
         "note": "官方参数页无日期"},
        {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
         "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
         "status": "cross_checked_retail_and_press", "sourceUrls": [QQ, ZOL],
         "evidenceText": "腾讯新闻：8GB+128GB 2199 元（同稿 8 月 7 日开售）；中关村在线比价页 8GB/128GB 标 ￥2199；"
                         "京东「OPPO官方旗舰店」该档常卖价亦为 2199。三方数字一致。",
         "note": "放宽档：电商官方店 + 一家资讯源"},
    ]
    p["fieldExemptions"] = [{
        "field": "正式发布/开售日期",
        "reason": "OPPO 官网参数页不列上市与开售日期，媒体只报道到日、未提供官方到日口径，故按可豁免字段处理",
        "decidedAt": TODAY, "decidedBy": "审计",
    }]
    p["auditNotes"] = [
        f"{TODAY} OPPO 参数页渲染后逐条 token 校验（七项硬件官方核对）",
        f"{TODAY} 本条走放宽档：电商官方旗舰店 + 单一资讯源，弱于两家媒体一致；已在 evidenceText 写明店铺与媒体名",
        f"{TODAY} 腾讯稿档位标注有冲突（写 8GB+256GB 2699，实际 12GB+256GB 才是 2699，8GB+256GB 是 2599），"
        f"只采信起售档 8GB+128GB = 2199，其余档位不标价",
        f"{TODAY} 搜索只能拿到 union-click.jd.com 推广跳转链，无干净 item.jd.com 商品页 URL，"
        f"故第二条来源改用中关村在线比价页",
    ]
    print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
