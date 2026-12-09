#!/usr/bin/env python3
"""一加 Ace 7 / Ace 7 Pro：官网规格页 + 国补口径反算官方售价。

为什么需要反算：这一代全网报道以「国补到手价」为主，直接写会与首发价混淆。
做法：两家独立媒体分别给出「到手价」与「国补后价」，用国补规则（15%、封顶 500 元）验算：
  Ace 7     3249 − 487.35 = 2761.65  ✓
  Ace 7 Pro 3649 − 500    = 3149     ✓
两源自洽，才把 3249 / 3649 记为官方售价，并在证据里写明是「按国补规则交叉验算」，
不谎称是某篇报道的原文原句。

安全：写库前打印 id/name/price，并校验名称与预期一致（防止复制脚本改错目标）。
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

HAND = "https://news.qq.com/rain/a/20261102A0AUPI00"        # 到手价 3249 / 3649
SUBSIDY = "https://g.pconline.com.cn/x/2185/21851990.html"    # 国补后 2761.65 / 3149

CASES = [
    dict(id="oneplus-ace7", name="一加 Ace 7", slug="ace-7", price=3249, hand="3249", sub="2761.65"),
    dict(id="oneplus-ace7-pro", name="一加 Ace 7 Pro", slug="ace-7-pro", price=3649, hand="3649", sub="3149"),
]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}
    tmp = Path(tempfile.mkdtemp(prefix="ace7-"))
    done = []
    for c in CASES:
        p = idx.get(c["id"])
        if not p or p.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'} != {c['name']}")
            return 1
        out = tmp / f"{c['slug']}.txt"
        r = subprocess.run(["node", str(DUMP), f"https://www.oneplus.com/cn/{c['slug']}/specs", str(out), "9000"],
                           cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=240)
        if r.returncode != 0 or not out.exists():
            print(f"[中止] {c['name']} 规格页渲染失败"); return 1
        t = re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))

        for u, token in ((HAND, c["hand"]), (SUBSIDY, c["sub"])):
            raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) \
                .read().decode("utf-8", "ignore")
            body = re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", raw)))
            if token not in body:
                print(f"[中止] {c['name']} 来源未出现 {token}：{u[:44]}"); return 1

        size = re.search(r"屏幕尺寸\s*[：:]\s*([0-9.]+)\s*英寸", t).group(1)
        res = re.search(r"屏幕分辨率\s*[：:]\s*(?:FHD\+|QHD\+)?\s*([0-9]{3,4}×[0-9]{3,4})", t).group(1)
        hz = re.search(r"最高支持\s*(\d{2,3})Hz", t)
        chip = re.search(r"CPU型号\s*[：:]\s*(.{4,40}?移动平台)", t).group(1).strip()
        bat = re.search(r"电池容量\s*[：:]\s*([0-9]{4})\s*mAh", t).group(1)
        chg = re.search(r"最大支持[：:]\s*([0-9]{2,3})\s*W", t).group(1)
        wt = re.findall(r"约\s*(\d{2,3})\s*克(?:（([^）]*)）)?", t)
        cfg = re.search(r"运行内存容量\+机身存储容量\s*[：:]\s*(.{0,100})", t).group(1)
        combos = sorted(set(re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", cfg)),
                        key=lambda x: (int(re.match(r"\d+", x).group(0)),
                                       int(re.search(r"\+(\d+)", x).group(1)) * (1024 if x.endswith("TB") else 1)))
        rear = re.findall(r"(\d{4}\s*万|\d+\s*亿)像素([^：:，,；]{0,8}?)摄像头", t)
        camera = " + ".join(f"{a.replace(' ','')}像素{b}" for a, b in rear[:3]) or "官方未列"
        weight = " / ".join(f"约{n}克" + (f"（{col}）" if col else "") for n, col in wt[:2])

        display = f"{size} 英寸 {res}" + (f" · 最高 {hz.group(1)}Hz" if hz else "")
        entry = combos[0]
        print(f"[自检] {c['id']} | {c['name']} | ¥{c['price']} | {entry} | {display}")

        p.update({
            "display": display, "chip": chip, "camera": camera,
            "battery": f"{bat}mAh（典型值）", "charging": f"{chg}W 有线快充", "weight": weight,
            "storage": " / ".join(combos), "storageOptions": combos, "quoteTargetStorage": entry,
            "priceCN": c["price"], "priceType": "press_reported_launch",
            "priceText": f"官方售价（{entry}），按国补规则与两家来源交叉验算得出；非当前到手价",
            "source": f"https://www.oneplus.com/cn/{c['slug']}/specs",
            "sourceName": f"一加中国官网 {c['name']} 规格页（渲染后读取）",
            "priceSource": HAND, "priceSourceName": "腾讯新闻（到手价）+ 太平洋科技（国补后价）",
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"规格页「屏幕」：尺寸 {size} 英寸；分辨率 {res}" + (f"；最高支持 {hz.group(1)}Hz" if hz else "") + "。", "note": "已核"},
            {"field": "处理器", "value": chip, "valueAtAudit": chip, "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"规格页「处理平台」：CPU型号 {chip}。", "note": "已核"},
            {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"规格页「影像」后置：{camera}。", "note": "已核"},
            {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"规格页「电池」：电池容量 {bat}mAh（典型值）。", "note": "已核"},
            {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"规格页「充电」：最大支持 {chg}W 超级闪充。", "note": "已核"},
            {"field": "重量", "value": weight, "valueAtAudit": weight, "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"规格页「外观尺寸-重量」：{weight}。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"规格页「存储」：{'、'.join(combos)}。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": "2026年10月29日开售", "valueAtAudit": "2026年10月29日开售",
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": HAND,
             "evidenceText": "媒体写明 2026-10-29 开售，未取官方到日口径，按豁免处理。", "note": "官方未列到日"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{entry}）", "valueAtAudit": f"¥{c['price']:,}（{entry}）",
             "status": "cross_checked_press_reports", "sourceUrls": [HAND, SUBSIDY],
             "evidenceText": (f"腾讯新闻列出到手价 {c['hand']} 元；太平洋科技列出该机国补后 {c['sub']} 元起。"
                              f"按国补规则（15%、单机封顶 500 元）验算：{c['hand']} − 补贴 = {c['sub']}，两源自洽，"
                              f"故 {c['hand']} 元即官方售价（{entry}）。该价由两家来源交叉验算得出，非单一报道原文。"),
             "note": "媒体价（两家交叉验算 + 国补规则校验）"},
        ]
        p["fieldExemptions"] = [{"field": "正式发布/开售日期",
            "reason": "一加官网规格页不列上市日期，媒体只报道到日未提供官方口径，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计"}]
        p["auditNotes"] = [
            f"{TODAY} 一加官网规格页渲染后解析（七项硬件官方核对）",
            f"{TODAY} 价格：腾讯(到手价 {c['hand']}) + 太平洋(国补后 {c['sub']}) 交叉验算，国补规则校验通过",
        ]
        done.append((c["name"], c["price"], entry))
        print(f"[写入] {c['id']} {c['name']} ¥{c['price']}（{entry}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[完成] 入库 {len(done)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
