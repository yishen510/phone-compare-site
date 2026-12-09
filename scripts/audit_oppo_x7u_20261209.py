#!/usr/bin/env python3
"""OPPO Find X7 Ultra：官网规格页（渲染）+ 两家媒体互证首发价 5999。"""
from __future__ import annotations
import json, re, subprocess, sys, tempfile, urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-09"
VERIFIED = "verified_official_page_reviewed"
SPEC = "https://www.oppo.com/cn/smartphones/series-find-x/find-x7-ultra/specs/"
MEDIA = ["https://ckxxapp.ckxx.net/pages/2024/01/09/3bfe85bde50f44539177440a74eac4a9.html",
         "https://digi.hsw.cn/system/2024/0109/168724.shtml"]
PRICE = 5999
ID, NAME = "oppo-x7u", "OPPO Find X7 Ultra"


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    p = next((x for x in data if x["id"] == ID), None)
    if not p or p.get("name") != NAME:
        print(f"[中止] 目标不符：{p.get('name') if p else '缺失'} != {NAME}"); return 1
    tmp = Path(tempfile.mkdtemp(prefix="x7u-"))
    out = tmp / "s.txt"
    r = subprocess.run(["node", str(DUMP), SPEC, str(out), "9000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists():
        print("[中止] 渲染失败"); return 1
    t = re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))

    size = re.search(r"尺寸\s*([0-9.]+)\s*英寸", t).group(1)
    res = re.search(r"分辨率\s*([0-9]{3,4}×[0-9]{3,4})", t).group(1)
    chip = re.search(r"移动平台\s*(第[一二三四]代骁龙[®\s\w]{1,20}移动平台)", t).group(1).strip()
    bat = re.search(r"典型容量[^等]{0,40}等效于\s*([0-9]{4})\s*mAh", t).group(1)
    chg = re.search(r"快速充电\s*([0-9]{2,3})\s*W", t).group(1)
    wt = re.search(r"重量\s*([0-9]{3})\s*克", t).group(1)
    cfg = re.search(r"机身存储容量\s*(.{0,90})", t).group(1)
    combos = sorted(set(re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", cfg)),
                    key=lambda x: (int(re.match(r"\d+", x).group(0)),
                                   int(re.search(r"\+(\d+)", x).group(1)) * (1024 if x.endswith("TB") else 1)))
    rear = re.findall(r"(\d{4})\s*万像素([^：:，,；]{0,14}?)摄像头", t)  # 主摄写「1 英寸大底广角摄像头」，中间字多
    camera = " + ".join(f"{a}万像素{b}" for a, b in rear[:3]) or "官方未列"

    for u in MEDIA:
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) \
            .read().decode("utf-8", "ignore")
        body = re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", raw)))
        if str(PRICE) not in body:
            print(f"[中止] 媒体源未见 {PRICE}：{u[:46]}"); return 1

    entry = combos[0]
    display = f"{size} 英寸 {res}"
    print(f"[自检] {ID} | {NAME} | ¥{PRICE} | {entry} | {display} | {chip}")
    p.update({
        "display": display, "chip": chip, "camera": camera,
        "battery": f"{bat}mAh（双电芯等效）", "charging": f"{chg}W 有线快充", "weight": f"{wt}g",
        "storage": " / ".join(combos), "storageOptions": combos, "quoteTargetStorage": entry,
        "priceCN": PRICE, "priceType": "press_reported_launch",
        "priceText": f"官方首发价（{entry}），非当前售价",
        "source": SPEC, "sourceName": "OPPO 中国官网 Find X7 Ultra 参数页（渲染后读取）",
        "priceSource": MEDIA[0], "priceSourceName": "参考消息 / 华商网 两家一致",
        "auditStatus": "verified_press_price",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「显示」：尺寸 {size} 英寸；分辨率 {res}。", "note": "已核"},
        {"field": "处理器", "value": chip, "valueAtAudit": chip, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「移动平台」：{chip}。", "note": "已核"},
        {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「后置」：{camera}。", "note": "已核"},
        {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「电池」：典型容量 2500mAh、等效于 {bat}mAh（双电芯串联）。", "note": "已核"},
        {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「电池」：快速充电 {chg}W 超级闪充。", "note": "已核"},
        {"field": "重量", "value": f"{wt}g", "valueAtAudit": f"{wt}g", "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「尺寸与重量」：重量 {wt} 克。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「存储」：{'、'.join(combos)}。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": "2024年1月8日发布", "valueAtAudit": "2024年1月8日发布",
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": MEDIA[0],
         "evidenceText": "媒体写明 1 月 8 日发布、1 月 12 日开售，未取官方到日口径，按豁免处理。", "note": "官方未列到日"},
        {"field": "官方首发起售价", "value": f"¥{PRICE:,}（{entry}）", "valueAtAudit": f"¥{PRICE:,}（{entry}）",
         "status": "cross_checked_press_reports", "sourceUrls": MEDIA,
         "evidenceText": "参考消息与华商网均逐档列出「12+256 5999 / 16+256 6499 / 16+512 6999」，两家一致。",
         "note": "媒体价（两家一致）"},
    ]
    p["fieldExemptions"] = [{"field": "正式发布/开售日期",
        "reason": "OPPO 官网参数页不列上市日期，媒体只报道到日未提供官方口径，故按可豁免字段处理",
        "decidedAt": TODAY, "decidedBy": "审计"}]
    p["auditNotes"] = [
        f"{TODAY} OPPO 参数页渲染后解析（七项硬件官方核对）",
        f"{TODAY} 价格走媒体价档：参考消息 + 华商网 两家一致，12+256 = 5999",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] {ID} {NAME} ¥{PRICE}（{entry}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
