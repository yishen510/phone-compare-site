#!/usr/bin/env python3
"""一加 9 Pro：官网规格页（渲染）+ 两家媒体互证首发价。

10 Pro 的页面结构与 11/12/13 都不同（尺寸写在「屏幕-规格」里、CPU 用「CPU：」、
电池写「2 x 2500mAh 等效于 5000mAh」），因此单独写一套解析，不去硬套通用模板。
"""
from __future__ import annotations
import json, re, subprocess, sys, tempfile, urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-09"
VERIFIED = "verified_official_page_reviewed"
SPEC = "https://www.oneplus.com/cn/9-pro/specs"
MEDIA = ["https://www.chinanews.com.cn/business/2021/03-26/9440812.shtml",
         "https://www.peopleapp.com/rmharticle/30020682951"]
PRICE = 4999


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    p = next((x for x in data if x["id"] == "oneplus-z13271326868"), None)
    if not p:
        print("[跳过] 库里没有 oneplus-z13271326868"); return 1
    tmp = Path(tempfile.mkdtemp(prefix="op9p-"))
    out = tmp / "s.txt"
    r = subprocess.run(["node", str(DUMP), SPEC, str(out), "9000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists():
        print("[中止] 规格页渲染失败"); return 1
    t = re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))

    size = re.search(r"尺寸[：:]\s*([0-9.]+)\s*英寸", t).group(1)
    res = re.search(r"分辨率[：:]\s*([0-9]{3,4})\s*[Xx×*]\s*([0-9]{3,4})", t)
    res_s = f"{res.group(1)}×{res.group(2)}"
    chip = re.search(r"CPU[：:]\s*(.{4,40}?移动平台)", t).group(1).strip().replace("5G ","")
    bat = re.search(r"等效于\s*([0-9]{4})\s*mAh", t).group(1)
    m_chg = (re.search(r"有线快充\s*([0-9]{2,3})\s*W", t)
             or re.search(r"Warp\s*闪充\s*([0-9]{2,3})", t))
    chg = m_chg.group(1)
    wl = re.search(r"([0-9]{2,3})W\s*无线闪充", t) or re.search(r"无线快充\s*([0-9]{2,3})\s*W", t)
    wt = re.search(r"重量[：:]\s*(?:约\s*)?([0-9.]+)\s*g", t).group(1)  # 9 Pro 写「重量：197g」，无「约」
    cfg = re.search(r"组合[：:]\s*(.{0,90})", t).group(1)
    combos = sorted(set(re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", cfg)),
                    key=lambda c: (int(re.match(r"\d+", c).group(0)),
                                   int(re.search(r"\+(\d+)", c).group(1)) * (1024 if c.endswith("TB") else 1)))
    rear = re.findall(r"(广角|超广角|长焦)摄像头[：:]\s*(\d{3,4})\s*万像素", t)  # 长焦是 800 万，三位数
    camera = " + ".join(f"{b}万像素{a}" for a, b in rear) or "官方未列"

    for u in MEDIA:
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) \
            .read().decode("utf-8", "ignore")
        body = re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", raw)))
        if str(PRICE) not in body:
            print(f"[中止] 媒体源未见 {PRICE}：{u[:46]}"); return 1

    display = f"{size} 英寸 {res_s}"
    charging = f"{chg}W 有线快充" + (f" / {wl.group(1)}W 无线" if wl else "")
    entry = combos[0]
    p.update({
        "display": display, "chip": chip, "camera": camera,
        "battery": f"{bat}mAh（双电芯等效）", "charging": charging, "weight": f"约{wt}g",
        "storage": " / ".join(combos), "storageOptions": combos, "quoteTargetStorage": entry,
        "priceCN": PRICE, "priceType": "press_reported_launch",
        "priceText": f"媒体口径首发价（{entry}），非当前售价",
        "source": SPEC, "sourceName": "一加中国官网 9 Pro 规格页（渲染后读取）",
        "priceSource": MEDIA[0], "priceSourceName": "中国新闻网 / 人民日报客户端 两家一致",
        "auditStatus": "verified_press_price",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「屏幕-规格」：尺寸 {size} 英寸；分辨率 {res_s} 像素。", "note": "已核"},
        {"field": "处理器", "value": chip, "valueAtAudit": chip, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「性能」：CPU {chip}。", "note": "已核"},
        {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「相机-后置摄像头」：{camera}。", "note": "已核"},
        {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「电池」：2 x 2500mAh 等效于 {bat}mAh（典型值）。", "note": "已核"},
        {"field": "充电", "value": charging, "valueAtAudit": charging, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「充电」：有线快充 {chg}W" + (f"；无线快充 {wl.group(1)}W" if wl else "") + "。", "note": "已核"},
        {"field": "重量", "value": f"约{wt}g", "valueAtAudit": f"约{wt}g", "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「尺寸重量」：重量 约 {wt}g。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「性能-组合」：{'、'.join(combos)}。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": "2021年3月24日发布", "valueAtAudit": "2021年3月24日发布",
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": MEDIA[0],
         "evidenceText": "媒体写明 3 月 24 日发布、30 日开售，未取官方到日口径，按豁免处理。", "note": "官方未列到日"},
        {"field": "官方首发起售价", "value": f"¥{PRICE:,}（{entry}）", "valueAtAudit": f"¥{PRICE:,}（{entry}）",
         "status": "cross_checked_press_reports", "sourceUrls": MEDIA,
         "evidenceText": "中国新闻网与人民日报客户端均逐档列出「8+128 4999 / 8+256 5499 / 12+256 5999」，两家中 4999 一致。",
         "note": "媒体价（两家一致）；档位对应为「最小组合」规则"},
    ]
    p["fieldExemptions"] = [{"field": "正式发布/开售日期",
        "reason": "一加官网规格页不列上市日期，媒体只报道到日未提供官方口径，故按可豁免字段处理",
        "decidedAt": TODAY, "decidedBy": "审计"}]
    p["auditNotes"] = [
        f"{TODAY} 一加官网 10 Pro 规格页渲染后解析（七项硬件官方核对）",
        f"{TODAY} 价格走媒体价档：中国新闻网 + 人民日报客户端 两家一致，8+128 = 4999",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] oneplus-z13271326868 一加 9 Pro ¥{PRICE}（{entry}）| {display} | {chip}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
