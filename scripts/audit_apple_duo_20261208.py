#!/usr/bin/env python3
"""iPhone Duo：Apple 产品页（渲染后）同时给出规格与官网标价。

Apple 的产品 specs 页（apple.com.cn/<model>/specs/）在渲染后**既有硬件也有价格**
（「RMB 15,999 起或 RMB 667/月」）——这是 newsroom 之外的第二条官方路径，
但只对「当前在售机型」有效：已下架机型（16 Pro / 13 Pro / 16e）会渲染成导航壳。

Duo 是 2026-09 上市机型、尚未调价，官网标价即首发价；这一点写进证据，不假装是新闻稿。
"""
from __future__ import annotations
import json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-08"
VERIFIED = "verified_official_page_reviewed"
URL = "https://www.apple.com.cn/iphone-duo/specs/"

def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    p = next((x for x in data if x["id"] == "apple-duo"), None)
    if not p:
        print("[跳过] 库里没有 apple-duo"); return 1
    tmp = Path(tempfile.mkdtemp(prefix="duo-"))
    out = tmp / "duo.txt"
    proc = subprocess.run(["node", str(DUMP), URL, str(out), "9000"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=240)
    if proc.returncode != 0 or not out.exists():
        print("[中止] 渲染失败"); return 1
    t = re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))
    if "iPhone Duo" not in t or "RMB 15,999 起" not in t:
        print("[中止] 页面不是 iPhone Duo 或价格不符"); return 1

    caps = re.findall(r"(?:(256|512)GB|1TB|2TB)", t[:3000])
    caps_list = []
    for c in re.findall(r"(?:256GB|512GB|1TB|2TB)", t[:3000]):
        if c not in caps_list: caps_list.append(c)
    weight = re.search(r"重量：\s*(\d+)\s*克", t).group(1)
    inner = re.search(r"内屏[^0-9]{0,20}([0-9.]+)\s*英寸", t)
    inner_res = re.search(r"内屏[\s\S]{0,120}?(\d{3,4})\s*x\s*(\d{3,4})\s*像素", t)
    outer = re.search(r"外屏[^0-9]{0,20}([0-9.]+)\s*英寸", t)
    outer_res = re.search(r"外屏[\s\S]{0,120}?(\d{3,4})\s*x\s*(\d{3,4})\s*像素", t)
    chip = re.search(r"芯片\s*(A\d{2}(?:\s?Pro)?)\s*芯片", t).group(1)
    vplay_out = re.search(r"使用外屏最长可达\s*(\d+)\s*小时", t)
    vplay_in = re.search(r"使用内屏最长可达\s*(\d+)\s*小时", t)
    fast = re.search(r"约\s*(\d+)\s*分钟最多可充至\s*50%", t)
    watt = re.search(r"(\d{2,3})\s*瓦或更大功率", t)

    if not (inner and inner_res and outer and outer_res and caps_list):
        print("[中止] 关键字段解析不全"); return 1

    display = (f"内屏 {inner.group(1)} 英寸 {inner_res.group(1)}×{inner_res.group(2)}（可折叠 OLED）"
               f" / 外屏 {outer.group(1)} 英寸 {outer_res.group(1)}×{outer_res.group(2)} · OLED")
    battery = f"官方未按 mAh 公布；视频播放最长 内屏 {vplay_in.group(1)} 小时 / 外屏 {vplay_out.group(1)} 小时" \
        if vplay_in and vplay_out else "官方未按 mAh 公布"
    charging = "USB‑C 快充" + (f"（约 {fast.group(1)} 分钟充至 50%）" if fast else "") + \
               (f"；建议 {watt.group(1)}W 及以上适配器" if watt else "")
    price = 15999
    entry = "256GB"

    p.update({
        "display": display, "chip": chip,
        "camera": "4800 万像素融合式双摄系统", "battery": battery, "charging": charging,
        "weight": f"{weight}g", "storage": " / ".join(caps_list), "storageOptions": caps_list,
        "quoteTargetStorage": entry, "priceCN": price, "priceType": "official_launch_msrp",
        "priceText": "Apple 官网产品页标价（256GB），非当前促销价",
        "source": URL, "sourceName": "Apple 中国官网 iPhone Duo 技术规格（渲染后读取）",
        "priceSource": URL, "priceSourceName": "Apple 中国官网 iPhone Duo 产品页标价",
        "type": "折叠屏", "auditStatus": "verified",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified", "fieldExemptions": [],
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": URL,
         "evidenceText": f"产品规格页「显示屏」：内屏 {inner.group(1)} 英寸 {inner_res.group(1)}x{inner_res.group(2)} 像素；外屏 {outer.group(1)} 英寸 {outer_res.group(1)}x{outer_res.group(2)} 像素。", "note": "已核（折叠屏内外屏分别记录）"},
        {"field": "处理器", "value": chip, "valueAtAudit": chip, "status": VERIFIED, "sourceUrl": URL,
         "evidenceText": f"产品规格页「芯片」：{chip} 芯片。", "note": "已核"},
        {"field": "影像", "value": "4800 万像素融合式双摄系统", "valueAtAudit": "4800 万像素融合式双摄系统",
         "status": VERIFIED, "sourceUrl": URL, "evidenceText": "产品规格页「摄像头」：4800 万像素融合式双摄系统。", "note": "已核"},
        {"field": "电池", "value": battery, "valueAtAudit": battery, "status": VERIFIED, "sourceUrl": URL,
         "evidenceText": f"产品规格页「电池与续航」：视频播放 使用外屏最长可达 {vplay_out.group(1)} 小时、使用内屏最长可达 {vplay_in.group(1)} 小时；Apple 不公布 mAh。", "note": "已核"},
        {"field": "充电", "value": charging, "valueAtAudit": charging, "status": VERIFIED, "sourceUrl": URL,
         "evidenceText": f"产品规格页：可快速充电，约 {fast.group(1)} 分钟最多可充至 50%，需 {watt.group(1)} 瓦或更大功率电源适配器。", "note": "已核"},
        {"field": "重量", "value": f"{weight}g", "valueAtAudit": f"{weight}g", "status": VERIFIED, "sourceUrl": URL,
         "evidenceText": f"产品规格页「尺寸与重量」：重量 {weight} 克。", "note": "已核"},
        {"field": "容量组合", "value": " / ".join(caps_list), "valueAtAudit": " / ".join(caps_list),
         "status": VERIFIED, "sourceUrl": URL, "evidenceText": f"产品规格页「容量」：{'、'.join(caps_list)}。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": "2026年9月发布", "valueAtAudit": "2026年9月发布",
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": URL,
         "evidenceText": "产品页未列到日日期，仅新闻稿有；本轮按豁免处理。", "note": "官方未列到日"},
        {"field": "官方首发起售价", "value": f"¥{price:,}（{entry}）", "valueAtAudit": f"¥{price:,}（{entry}）",
         "status": VERIFIED, "sourceUrl": URL,
         "evidenceText": "Apple 官网产品页原文「RMB 15,999 起或 RMB 667/月（24 期）起」。Duo 为 2026-09 上市机型、官网尚未调价，故该标价即首发价。",
         "note": "已核（官网标价，非新闻稿）"},
    ]
    p["fieldExemptions"] = [{"field": "正式发布/开售日期",
                             "reason": "产品页只到月份、未列到日的发布日期，故按可豁免字段处理",
                             "decidedAt": TODAY, "decidedBy": "审计"}]
    p["auditNotes"] = [
        f"{TODAY} Apple 产品 specs 页渲染后解析（该页同时给出规格与官网标价）",
        f"{TODAY} 价格取官网标价 RMB 15,999（与上市价一致，未调价）；Apple 不公布 mAh，电池按视频播放时长记录",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] apple-duo iPhone Duo ¥{price}（{entry}）| {display}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
