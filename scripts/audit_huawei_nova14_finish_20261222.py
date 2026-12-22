# -*- coding: utf-8 -*-
"""华为 nova 14 / nova 14 Pro：按华为中国大陆官网规格页补齐剩余 5 项（屏幕/影像/电池/充电/重量）并终审（2026-12-22）。

来源：
  - https://consumer.huawei.com/cn/phones/nova14/specs/
  - https://consumer.huawei.com/cn/phones/nova14-pro/specs/

同时：
  - 日期改登记豁免（官网规格页不列发布/开售日期，展示仍为媒体口径）
  - 价格已为媒体口径（≥2 家一致），处理器已按官网港版规格页原文核验
  - 九字段凑齐：7 项官网已核 + 1 项日期豁免 + 1 项媒体价 → auditStatus=verified_press_price
"""
from __future__ import annotations

import gzip
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-22"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"

CASES = {
    "hua-nova14": {
        "url": "https://consumer.huawei.com/cn/phones/nova14/specs/",
        "display": "6.7 英寸 OLED · 支持 120Hz 刷新率 · FHD+ 2412×1084",
        "camera": "后置 5000 万像素 RYYB 超感知镜头（F1.9）+ 1200 万像素 RYYB 长焦人像防抖（F2.4，OIS）+ 800 万像素超广角微距（F2.2）；前置 5000 万像素超清人像（F2.4）",
        "battery": "5500mAh（典型值）/ 5400mAh（额定容量）",
        "charging": "最大 100W 有线超级快充（20V/5A）",
        "weight": "约 192g（含电池）",
        "fields": {
            "屏幕": {
                "value": "6.7 英寸 OLED，支持 120 Hz 刷新率，2160 Hz 高频 PWM 调光，300 Hz 触控采样率；分辨率 FHD+ 2412 × 1084 像素；10.7 亿色，P3 广色域",
                "ev": "官网规格页「屏幕」：尺寸 6.7 英寸；色彩 10.7 亿色，P3 广色域；类型 OLED，支持 120 Hz 刷新率，2160 Hz 高频 PWM 调光，300 Hz 触控采样率；分辨率 FHD+ 2412 × 1084 像素。",
                "must": ["尺寸 6.7 英寸", "10.7 亿色，P3 广色域", "类型 OLED，支持 120 Hz 刷新率，2160 Hz 高频 PWM 调光，300 Hz 触控采样率", "分辨率 FHD+ 2412 × 1084 像素"],
            },
            "影像": {
                "value": "后置 5000 万像素 RYYB 超感知镜头（F1.9 光圈）+ 1200 万像素 RYYB 长焦人像防抖镜头（F2.4 光圈，OIS 光学防抖）+ 800 万像素超广角微距镜头（F2.2 光圈）；前置 5000 万像素超清人像镜头（F2.4 光圈）；支持 3 倍光学变焦、30 倍数字变焦",
                "ev": "官网规格页「后置摄像头」：5000 万像素 RYYB 超感知镜头（F1.9 光圈）、1200 万像素 RYYB 长焦人像防抖镜头（F2.4 光圈，OIS 光学防抖）、800 万像素超广角微距镜头（F2.2 光圈）；「前置摄像头」：5000 万像素超清人像镜头（F2.4 光圈）；后置摄像头变焦模式：支持 3 倍光学变焦、30 倍数字变焦。",
                "must": ["5000 万像素 RYYB 超感知镜头（F1.9 光圈）", "1200 万像素 RYYB 长焦人像防抖镜头（F2.4 光圈，OIS 光学防抖）", "800 万像素超广角微距镜头（F2.2 光圈）", "5000 万像素超清人像镜头（F2.4 光圈）", "支持 3 倍光学变焦"],
            },
            "电池": {
                "value": "5500mAh（典型值）/ 5400mAh（额定容量）",
                "ev": "官网规格页「电池」：5500 mAh（典型值）；*电池额定容量为 5400 mAh。**电池内置不可拆卸。",
                "must": ["5500 mAh（典型值）", "电池额定容量为 5400 mAh"],
            },
            "充电": {
                "value": "最大 100W 有线超级快充（20V/5A）",
                "ev": "官网规格页「充电」：有线充电：手机支持最大超级快充 100 W（20V/5A），兼容 11V/6A 或 10V/4A 或 10V/2.25A 或 4.5V/5A 或 5V/4.5A 超级快充，兼容 9V/2A 快充。",
                "must": ["有线充电：手机支持最大超级快充 100 W（20V/5A）", "兼容 9V/2A 快充"],
            },
            "重量": {
                "value": "约 192g（含电池）",
                "ev": "官网规格页「尺寸与重量」：重量 约 192 克（含电池）。",
                "must": ["重量 约 192 克（含电池）"],
            },
        },
        "date_value": "2025 年 5 月 19 日发布、5 月 30 日开售（媒体口径）",
        "date_ev": "华为中国大陆官网规格页不列发布/开售日期；中关村在线参数页上市日期：2025年05月30日（第三方参数站，仅作媒体口径展示）。",
        "exempt_reason": "华为中国大陆官网规格页只列产品规格、不列发布/开售日期；该机 2025-05-19 发布、5 月 30 日开售仅有发布会/媒体口径与第三方参数站记录，官网侧无原文可引，按可豁免字段登记并在展示处标注媒体口径。",
    },
    "hua-nova14p": {
        "url": "https://consumer.huawei.com/cn/phones/nova14-pro/specs/",
        "display": "6.78 英寸 OLED · 1-120Hz LTPO 自适应刷新率 · FHD+ 2776×1224",
        "camera": "后置 5000 万像素 RYYB 可变光圈防抖（F1.4-F4.0，OIS）+ 1200 万像素 RYYB 长焦人像防抖（F2.4，OIS）+ 800 万像素超广角微距（F2.2）+ 150 万多光谱红枫原色镜头；前置 5000 万像素超清人像追焦（F2.0）+ 800 万像素 5 倍变焦人像特写（F2.2）",
        "battery": "5500mAh（典型值）/ 5400mAh（额定容量）",
        "charging": "最大 100W 有线超级快充（20V/5A）",
        "weight": "普通版约 207g / 昆仑版约 204g（含电池）",
        "fields": {
            "屏幕": {
                "value": "6.78 英寸 OLED，支持 1-120 Hz LTPO 自适应刷新率，2160 Hz 高频 PWM 调光，300 Hz 触控采样率；分辨率 FHD+ 2776 × 1224 像素；10.7 亿色，P3 广色域",
                "ev": "官网规格页「屏幕」：尺寸 6.78 英寸；色彩 10.7 亿色，P3 广色域；类型 OLED，支持 1-120 Hz LTPO 自适应刷新率，2160 Hz 高频 PWM 调光，300 Hz 触控采样率；分辨率 FHD+ 2776 × 1224 像素。",
                "must": ["尺寸 6.78 英寸", "10.7 亿色，P3 广色域", "类型 OLED，支持 1-120 Hz LTPO 自适应刷新率，2160 Hz 高频 PWM 调光，300 Hz 触控采样率", "分辨率 FHD+ 2776 × 1224 像素"],
            },
            "影像": {
                "value": "后置 5000 万像素 RYYB 可变光圈防抖镜头（F1.4-F4.0 光圈，OIS 光学防抖）+ 1200 万像素 RYYB 长焦人像防抖镜头（F2.4 光圈，OIS 光学防抖）+ 800 万像素超广角微距镜头（F2.2 光圈）+ 150 万多光谱通道红枫原色镜头；前置 5000 万像素超清人像追焦镜头（F2.0 光圈）+ 800 万像素 5 倍变焦人像特写镜头（F2.2 光圈）；后置支持 3 倍光学变焦、30 倍数字变焦",
                "ev": "官网规格页「后置摄像头」：5000 万像素 RYYB 可变光圈防抖镜头（F1.4-F4.0 光圈，OIS 光学防抖，RYYB 传感器）、1200 万像素 RYYB 长焦人像防抖镜头（F2.4 光圈，OIS 光学防抖，RYYB 传感器）、800 万像素超广角微距镜头（F2.2 光圈）、150 万多光谱通道红枫原色镜头；「前置摄像头」：5000 万像素超清人像追焦镜头（F2.0 光圈）、800 万像素 5 倍变焦人像特写镜头（F2.2 光圈）；后置摄像头变焦模式：支持 3 倍光学变焦、30 倍数字变焦。",
                "must": ["5000 万像素 RYYB 可变光圈防抖镜头（F1.4-F4.0 光圈，OIS 光学防抖，RYYB 传感器）", "1200 万像素 RYYB 长焦人像防抖镜头（F2.4 光圈，OIS 光学防抖，RYYB 传感器）", "800 万像素超广角微距镜头（F2.2 光圈）", "150 万多光谱通道红枫原色镜头", "5000 万像素超清人像追焦镜头（F2.0 光圈）", "800 万像素 5 倍变焦人像特写镜头（F2.2 光圈）", "支持 3 倍光学变焦"],
            },
            "电池": {
                "value": "5500mAh（典型值）/ 5400mAh（额定容量）",
                "ev": "官网规格页「电池」：5500 mAh（典型值）；*电池额定容量为 5400 mAh。**电池内置不可拆卸。",
                "must": ["5500 mAh（典型值）", "电池额定容量为 5400 mAh"],
            },
            "充电": {
                "value": "最大 100W 有线超级快充（20V/5A）",
                "ev": "官网规格页「充电」：有线充电：手机支持最大超级快充 100 W（20V/5A），兼容 11V/6A 或 10V/4A 或 10V/2.25A 或 4.5V/5A 或 5V/4.5A 超级快充，兼容 9V/2A 快充。",
                "must": ["有线充电：手机支持最大超级快充 100 W（20V/5A）", "兼容 9V/2A 快充"],
            },
            "重量": {
                "value": "普通版约 207g（含电池）/ 昆仑版约 204g（含电池）",
                "ev": "官网规格页「尺寸与重量」：重量 普通版：约 207 克（含电池）；昆仑版：约 204 克（含电池）。",
                "must": ["普通版：约 207 克（含电池）", "昆仑版：约 204 克（含电池）"],
            },
        },
        "date_value": "2025 年 5 月 19 日发布、5 月 23 日开售（媒体口径）",
        "date_ev": "华为中国大陆官网规格页不列发布/开售日期；中关村在线参数页上市日期：2025年05月23日（第三方参数站，仅作媒体口径展示）。",
        "exempt_reason": "华为中国大陆官网规格页只列产品规格、不列发布/开售日期；该机 2025-05-19 发布、5 月 23 日开售仅有发布会/媒体口径与第三方参数站记录，官网侧无原文可引，按可豁免字段登记并在展示处标注媒体口径。",
    },
}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    r = urllib.request.urlopen(req, timeout=30)
    raw = r.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return raw.decode("utf-8", "ignore")


def page_text(raw: str) -> str:
    raw = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", raw)
    txt = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return re.sub(r"\s+", " ", txt)


def main() -> int:
    texts = {}
    for cid, c in CASES.items():
        t = page_text(fetch(c["url"]))
        texts[cid] = t
        for fname, spec in c["fields"].items():
            for frag in spec["must"]:
                if frag not in t:
                    print(f"[中止] {cid} {fname} 原文片段未命中：{frag}")
                    return 1
        print(f"[核对] {c['url']} 原文片段全部命中（5 项）")

    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p.get("id"): i for i, p in enumerate(data)}
    for cid, c in CASES.items():
        if cid not in idx:
            print("[中止] 找不到记录", cid)
            return 1
        p = data[idx[cid]]
        url = c["url"]
        # 顶层展示字段同步
        p["display"] = c["display"]
        p["camera"] = c["camera"]
        p["battery"] = c["battery"]
        p["charging"] = c["charging"]
        p["weight"] = c["weight"]

        fa = p.get("fieldAudit") or []
        by = {f.get("field"): f for f in fa}
        for fname, spec in c["fields"].items():
            row = by.get(fname)
            if row is None:
                row = {"field": fname}
                fa.append(row)
                by[fname] = row
            row.update({
                "value": spec["value"], "valueAtAudit": spec["value"],
                "status": VERIFIED, "sourceUrl": url,
                "evidenceText": spec["ev"], "note": "已核（华为官网规格页原文）",
            })
        # 日期：官网不列，登记豁免
        drow = by.get("正式发布/开售日期")
        if drow is None:
            drow = {"field": "正式发布/开售日期"}
            fa.append(drow)
        drow.update({
            "value": c["date_value"], "valueAtAudit": c["date_value"],
            "status": UNVERIFIED,
            "sourceUrl": "https://detail.zol.com.cn/2128/2128361/param.shtml" if cid == "hua-nova14" else "https://detail.zol.com.cn/2128/2128363/param.shtml",
            "evidenceText": c["date_ev"],
            "note": "官网规格页无日期，按豁免处理；展示标注媒体口径",
        })
        # 价格 note 去掉过时的「处理器官方未披露，整机仍待审」
        prow = by.get("官方首发起售价")
        if prow:
            prow["note"] = "媒体口径首发价（≥2 家一致）；官网规格页不列价格"

        p["fieldAudit"] = fa
        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期",
            "reason": c["exempt_reason"],
            "decidedAt": TODAY,
            "decidedBy": "审计",
        }]

        # 准入状态：7 项已核 + 1 项豁免 + 1 项媒体价
        verified_n = sum(1 for f in fa if f.get("status") == VERIFIED)
        exempt_n = len(p["fieldExemptions"])
        press_n = sum(1 for f in fa if f.get("status") == "cross_checked_press_reports")
        if not (verified_n == 7 and exempt_n == 1 and press_n == 1):
            print(f"[中止] {cid} 字段计数不符：verified={verified_n} exempt={exempt_n} press={press_n}")
            return 1
        p["auditStatus"] = "verified_press_price"
        p["verified"] = True
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["parameterAuditStatus"] = "verified"

        notes = list(p.get("auditNotes") or [])
        marker = f"{TODAY} 终审通过"
        notes = [n for n in notes if not str(n).startswith(marker)]
        notes.append(
            f"{marker}：屏幕/影像/电池/充电/重量按华为官网规格页 {url} 逐项补齐并核原文；"
            "处理器按官网港版规格页原文已核；容量组合已核；发布/开售日期官网不列，按豁免登记并标注媒体口径；"
            "首发价走媒体口径（≥2 家一致）。九字段=7 已核 + 1 豁免 + 1 媒体价，auditStatus=verified_press_price，开放排名/推荐资格。"
        )
        p["auditNotes"] = notes
        print(f"[过审] {cid:14s} {p.get('name'):14s} 7 已核 + 1 豁免 + 1 媒体价 → verified_press_price")

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次终审 {len(CASES)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
