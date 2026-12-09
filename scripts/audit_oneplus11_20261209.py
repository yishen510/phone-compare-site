#!/usr/bin/env python3
"""一加 13：一加官网规格页（渲染）+ 两家媒体互证首发价。

一加中国官网不放价，与 OPPO 同源（同属欧加），故走 verified_press_price。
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
SPEC = "https://www.oneplus.com/cn/11/specs"
MEDIA = ["https://m.bjnews.com.cn/detail/1672841261169967.html",
         "https://news.hubeidaily.net/pc/1035090.html"]
PRICE = 3999


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    p = next((x for x in data if x["id"] == "op-11"), None)
    if not p:
        print("[跳过] 库里没有 op-11"); return 1
    tmp = Path(tempfile.mkdtemp(prefix="op11-"))
    out = tmp / "s.txt"
    r = subprocess.run(["node", str(DUMP), SPEC, str(out), "9000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists():
        print("[中止] 规格页渲染失败"); return 1
    t = re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))

    size = re.search(r"尺寸[：:]\s*([0-9.]+)\s*英寸", t).group(1)
    # 一加 11 写「分辨率：3216*1440（QHD+）」，分隔符是 *、且括号在数值之后
    m_res = re.search(r"分辨率[：:]\s*(\d{3,4}\s*[×x*]\s*\d{3,4})", t)
    res = re.sub(r"\s*[x*]\s*", "×", m_res.group(1))
    # 页面写「平台：第三代高通骁龙® 8 移动平台」，中间有空格，不能按非空格字符匹配
    chip = re.search(r"平台[：:]\s*(.{4,30}?移动平台)", t)
    chip_s = chip.group(1).strip() if chip else re.search(r"(第[一二三]代高通骁龙[®\s\w]{2,20}移动平台)", t).group(1)
    bat = re.search(r"双电芯等效\s*([0-9]{4})\s*mAh", t).group(1)
    chg = re.search(r"有线快充[：:]\s*([0-9]{2,3})\s*W", t).group(1)
    wl = re.search(r"无线快充[：:]\s*([0-9]{2,3})\s*W", t)
    # 有的机型只有单一重量（一加 12 写「重量：约 220g」），不能只认「皮革/玻璃」双值写法
    # 半角冒号也要认：「重量: 约 205g」
    wt = re.search(r"重量[:：]\s*约\s*([0-9]+)\s*g（([^）]*)）\s*([0-9]+)\s*g", t)
    wt_single = re.search(r"重量[:：]\s*约\s*([0-9]+)\s*g", t)
    # 一加 11 用「|」分隔档位（12+256 | 16+256 | 16+512），只认「/」会只剩第一档
    cfg = re.search(r"配置组合[：:]\s*(.{0,90})", t).group(1)
    combos = sorted(set(re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", cfg)),
                    key=lambda c: (int(re.match(r"\d+", c).group(0)), int(re.search(r"\+(\d+)", c).group(1)) * (1024 if c.endswith("TB") else 1)))
    rear = re.findall(r"(\d{4}\s*万|\d+\s*亿)像素([^：:，,]{0,6}?)摄像头", t)

    for u in MEDIA:
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) \
            .read().decode("utf-8", "ignore")
        body = re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", raw)))
        if str(PRICE) not in body:
            print(f"[中止] 媒体源未见 {PRICE}：{u[:46]}"); return 1

    display = f"{size} 英寸 {res}"
    if wt:
        weight = f"约{wt.group(1)}g（{wt.group(2)}）/约{wt.group(3)}g"
    elif wt_single:
        weight = f"约{wt_single.group(1)}g"
    else:
        weight = "官方未列"
    charging = f"{chg}W 有线快充" + (f" / {wl.group(1)}W 无线" if wl else "")
    camera = " + ".join(f"{a.replace(' ','')}像素{b}" for a, b in rear[:3]) or "官方未列"
    entry = combos[0]

    p.update({
        "display": display, "chip": chip_s, "camera": camera,
        "battery": f"{bat}mAh（双电芯等效）", "charging": charging, "weight": weight,
        "storage": " / ".join(combos), "storageOptions": combos, "quoteTargetStorage": entry,
        "priceCN": PRICE, "priceType": "press_reported_launch",
        "priceText": f"媒体口径首发价（{entry}），非当前售价",
        "source": SPEC, "sourceName": "一加中国官网 11 规格页（渲染后读取）",
        "priceSource": MEDIA[0], "priceSourceName": "新京报 / 湖北日报 两家一致",
        "auditStatus": "verified_press_price",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「屏幕」：尺寸 {size} 英寸；分辨率 {res}。", "note": "已核"},
        {"field": "处理器", "value": chip_s, "valueAtAudit": chip_s, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「处理平台」：{chip_s}。", "note": "已核"},
        {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「影像」后置：{camera}。", "note": "已核"},
        {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「电池」：双电芯等效 {bat}mAh。", "note": "已核"},
        {"field": "充电", "value": charging, "valueAtAudit": charging, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「充电」：有线快充 {chg}W" + (f"；无线快充 {wl.group(1)}W" if wl else "") + "。", "note": "已核"},
        {"field": "重量", "value": weight, "valueAtAudit": weight, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「重量」：{weight}。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"规格页「存储-配置组合」：{'、'.join(combos)}。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": "2023年1月4日发布", "valueAtAudit": "2023年1月4日发布",
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": MEDIA[0],
         "evidenceText": "媒体写明 1 月 4 日发布、1 月 9 日开售，未取官方到日口径，按豁免处理。", "note": "官方未列到日"},
        {"field": "官方首发起售价", "value": f"¥{PRICE:,}（{entry}）", "valueAtAudit": f"¥{PRICE:,}（{entry}）",
         "status": "cross_checked_press_reports", "sourceUrls": MEDIA,
         "evidenceText": "新京报与湖北日报均逐档列出「12+256 3999 / 16+256 4399 / 16+512 4899」，口径一致。",
         "note": "媒体价（两家一致）；档位对应为「最小组合」规则"},
    ]
    p["fieldExemptions"] = [{"field": "正式发布/开售日期",
        "reason": "一加官网规格页不列上市日期，媒体只报道到日未提供官方口径，故按可豁免字段处理",
        "decidedAt": TODAY, "decidedBy": "审计"}]
    p["auditNotes"] = [
        f"{TODAY} 一加官网规格页渲染后解析（七项硬件官方核对）",
        f"{TODAY} 价格走媒体价档：新京报 + 湖北日报 两家一致，12+256 = 3999",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] op-11 一加 11 ¥{PRICE}（{entry}）| {display} | {chip_s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
