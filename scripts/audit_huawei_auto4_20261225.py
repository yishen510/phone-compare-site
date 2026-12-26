#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""华为 2 台 nova 16 Pro 待审机型终审（2026-12-25 第三批）：
1) HUAWEI nova 16 Pro（auto-huawei-2167429）→ verified
2) HUAWEI nova 16 Pro 泡泡玛特 Hirono 小野联名款（auto-huawei-2179281）→ verified_press_price

来源：
- 官网规格页 https://consumer.huawei.com/cn/phones/nova16-pro/specs/
  （屏幕/处理器/影像/电池/充电/重量/玻璃/ROM；官网规格页不列 RAM）
- 官网发布会页 https://consumer.huawei.com/cn/press/events/2026/nova-16-series-and-all-scenario-new-product-launch-event/
  （releaseDate=2026.06.01；产品卡 HUAWEI nova 16 Pro price=3899）
- 华为商城商品页 https://www.vmall.com/product/comdetail/index.html?prdId=10086941643085
  （基地版：切「晴空蓝」版本列表 12GB+256/512GB/1TB；联名款：幻彩贝母 12GB+256GB 限定礼盒）
  商城页面为 JS 渲染，快照由 _jst/dump_many.js / dump_variant.js 落盘后读取：
    _huawei_probe/specs/vmall_nova16pro_blue.txt
    _huawei_probe/specs/vmall_nova16pro_collab.txt
- 联名款价格/开售（官网不列，两家媒体一致）：
    IT之家 https://www.ithome.com/1/009/162.htm （2026-10-01 12:08 开售，12GB+256GB 昆仑玻璃版 3899 元）
    中关村在线 https://m.zol.com.cn/article/12551811.html （联名礼盒 12GB+256GB 3899 元，12:08 开售）

运行：python scripts/audit_huawei_auto4_20261225.py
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
DETAIL = ROOT / "data" / "detail"
PROBE_SPECS = ROOT / "_huawei_probe" / "specs"
TODAY = "2026-12-25"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"

SPEC_URL = "https://consumer.huawei.com/cn/phones/nova16-pro/specs/"
EVENT_URL = "https://consumer.huawei.com/cn/press/events/2026/nova-16-series-and-all-scenario-new-product-launch-event/"
VMALL_URL = "https://www.vmall.com/product/comdetail/index.html?prdId=10086941643085"
BLUE_SNAP = PROBE_SPECS / "vmall_nova16pro_blue.txt"
COLLAB_SNAP = PROBE_SPECS / "vmall_nova16pro_collab.txt"

ITHOME_URL = "https://www.ithome.com/1/009/162.htm"
ZOL_URL = "https://m.zol.com.cn/article/12551811.html"


def fetch(u: str) -> str:
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        if raw[:2] == b"\x1f\x8b" or r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    return raw.decode("utf-8", "ignore")


def page_text(s: str) -> str:
    s = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", s)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s).strip()


def event_text(u: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(fetch(u))).strip()


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def snip(text: str, anchor: str, n: int, label: str) -> str:
    i = text.find(anchor)
    if i < 0:
        raise SystemExit(f"[中止] {label} 找不到锚点：{anchor}")
    return text[i:i + n]


def check(text: str, frags: list[str], label: str) -> None:
    for f in frags:
        if f not in text:
            raise SystemExit(f"[中止] {label} 原文片段未命中：{f}")


# 硬件 7 字段（2 条记录共用官网规格页；联名款为同型号限定礼盒）
HW = {
    "屏幕": {
        "anchor": "尺寸 6.84 英寸", "len": 240,
        "display": "6.84 英寸 OLED · 2856 × 1320 · 1-120Hz LTPO",
        "must": ["6.84 英寸", "10.7 亿色，P3 广色域",
                 "OLED，支持 1-120 Hz LTPO 自适应刷新率，2160 Hz 高频 PWM 调光，300 Hz 触控采样率",
                 "FHD+ 2856 × 1320 像素", "玻璃类型 昆仑玻璃"],
    },
    "处理器": {
        "anchor": "处理器 CPU 麒麟9010S", "len": 60,
        "display": "麒麟9010S",
        "must": ["麒麟9010S", "HarmonyOS 6.1"],
    },
    "影像": {
        "parts": [
            {"anchor": "后置摄像头配置 2 亿像素 RYYB 超高清大底防抖镜头", "len": 250,
             "must": ["2 亿像素 RYYB 超高清大底防抖镜头（F1.8 光圈，OIS 光学防抖）",
                      "5000 万像素 RYYB 潜望长焦镜头（F2.6 光圈，OIS 光学防抖）",
                      "5000 万像素超广角微距镜头（F2.2 光圈）", "红枫原色镜头"]},
            {"anchor": "前置摄像头像素 5000 万像素超清人像镜头", "len": 80,
             "must": ["5000 万像素超清人像镜头（F2.4 光圈）", "红枫原色镜头"]},
        ],
        "display": "后置 2 亿像素 RYYB 超高清大底防抖（F1.8，OIS）+ 5000 万像素 RYYB 潜望长焦（F2.6，OIS）+ 5000 万像素超广角微距（F2.2）+ 红枫原色镜头；前置 5000 万像素超清人像（F2.4）+ 红枫原色镜头",
    },
    "电池": {
        "anchor": "电池 典型容量：7000 mAh", "len": 70,
        "display": "7000mAh（典型容量）/ 6800mAh（额定容量）",
        "must": ["典型容量：7000 mAh", "额定容量：6800 mAh"],
    },
    "充电": {
        "parts": [
            {"anchor": "充电 有线充电 支持最大超级快充 100 W（20V/5A）", "len": 250,
             "must": ["有线充电 支持最大超级快充 100 W（20V/5A）"]},
            {"anchor": "无线充电 不支持", "len": 45,
             "must": ["无线充电 不支持", "**不支持无线充电规格"]},
        ],
        "display": "100W 有线超级快充（官网标注不支持无线充电）",
    },
    "重量": {
        "anchor": "重量 约 218 g（含电池）", "len": 45,
        "display": "约 218g（含电池）",
        "must": ["重量 约 218 g（含电池）"],
    },
}

SPEC_GLASS = "昆仑玻璃"
DIMENSIONS = "163 × 78 × 7.1 mm"
OS = "HarmonyOS 6.1"
CAMERA = HW["影像"]["display"]


def build_hw_audit(s_text: str, note_suffix: str = "") -> list[dict]:
    out = []
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量"]:
        spec = HW[fname]
        if "parts" in spec:
            parts = []
            for p in spec["parts"]:
                check(s_text, p["must"], f"规格 {fname}")
                parts.append(snip(s_text, p["anchor"], p["len"], f"规格 {fname}"))
            ev = "……".join(parts)
        else:
            check(s_text, spec["must"], f"规格 {fname}")
            ev = snip(s_text, spec["anchor"], spec["len"], f"规格 {fname}")
        out.append({
            "field": fname, "value": spec["display"], "valueAtAudit": spec["display"],
            "status": VERIFIED, "sourceUrl": SPEC_URL, "evidenceText": ev,
            "note": "已核" + note_suffix,
        })
    return out


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {r.get("id"): i for i, r in enumerate(data)}
    for rid in ("auto-huawei-2167429", "auto-huawei-2179281"):
        if rid not in idx:
            raise SystemExit(f"[中止] 库里找不到 {rid}")
    s_text = page_text(fetch(SPEC_URL))
    e_text = event_text(EVENT_URL)
    blue = norm(BLUE_SNAP.read_text(encoding="utf-8", errors="ignore"))
    collab = norm(COLLAB_SNAP.read_text(encoding="utf-8", errors="ignore"))

    # ---------- 1) HUAWEI nova 16 Pro（全官方终审）
    check(blue, ["版本 12GB+256GB 12GB+512GB 12GB+1TB"], "nova16 Pro 商城版本")
    base_combo_ev = snip(blue, "版本 12GB+256GB 12GB+512GB 12GB+1TB", 75, "nova16 Pro 容量组合")
    check(e_text, ['"releaseDate":"2026.06.01"'], "nova16 Pro 日期")
    base_date_ev = snip(e_text, '"releaseDate":"2026.06.01"', 40, "nova16 Pro 日期")
    check(e_text, ['"marketingName":"HUAWEI nova 16 Pro"', '"price":"3899"'], "nova16 Pro 价格")
    base_price_ev = snip(e_text, '"marketingName":"HUAWEI nova 16 Pro"', 130, "nova16 Pro 价格")

    fa_base = build_hw_audit(s_text)
    fa_base.append({
        "field": "容量组合",
        "value": "12GB+256GB / 12GB+512GB / 12GB+1TB",
        "valueAtAudit": "12GB+256GB / 12GB+512GB / 12GB+1TB",
        "status": VERIFIED, "sourceUrl": VMALL_URL,
        "evidenceText": base_combo_ev + " ｜官网规格页「存储」只列机身内存 ROM，RAM 取自华为商城同型商品页「版本」列表（切晴空蓝）",
        "note": "已核（RAM 来自厂商商城页版本列表，ROM 档与官网规格页一致）",
    })
    fa_base.append({
        "field": "正式发布/开售日期", "value": "2026年6月1日（官网发布会页 releaseDate）",
        "valueAtAudit": "2026.06.01", "status": VERIFIED, "sourceUrl": EVENT_URL,
        "evidenceText": base_date_ev, "note": "已核（官网发布会页 releaseDate）",
    })
    fa_base.append({
        "field": "官方首发起售价", "value": "¥3,899（12GB+256GB）", "valueAtAudit": "¥3,899",
        "status": VERIFIED, "sourceUrl": EVENT_URL,
        "evidenceText": base_price_ev + " ｜官网产品卡标价，按最小容量组合 12GB+256GB 记档",
        "note": "已核（价格来自厂商官网发布会页；档位按最小容量组合口径）",
    })
    specs_base = [
        {"group": "基本参数", "items": [
            ["产品名称", "HUAWEI nova 16 Pro"], ["操作系统", OS],
            ["首发参考价", "¥3,899（12GB+256GB）"], ["发布/开售", "2026年6月1日（官网发布会页 releaseDate）"],
        ]},
        {"group": "屏幕", "items": [["屏幕", HW["屏幕"]["display"]], ["屏幕玻璃", SPEC_GLASS]]},
        {"group": "性能与存储", "items": [["处理器", HW["处理器"]["display"]], ["容量组合", "12GB+256GB / 12GB+512GB / 12GB+1TB"]]},
        {"group": "影像", "items": [
            ["后置摄像头", CAMERA.split("；")[0].replace("后置 ", "")],
            ["前置摄像头", CAMERA.split("；")[1].replace("前置 ", "")],
        ]},
        {"group": "电池与充电", "items": [["电池", HW["电池"]["display"]], ["充电", HW["充电"]["display"]]]},
        {"group": "尺寸与重量", "items": [["机身尺寸", DIMENSIONS], ["重量", HW["重量"]["display"]]]},
    ]
    rec = data[idx["auto-huawei-2167429"]]
    rec.update({
        "type": "中高端全能",
        "display": HW["屏幕"]["display"], "chip": HW["处理器"]["display"], "camera": CAMERA,
        "battery": HW["电池"]["display"], "charging": HW["充电"]["display"], "weight": HW["重量"]["display"],
        "storage": "12GB+256GB / 12GB+512GB / 12GB+1TB",
        "os": OS,
        "storageOptions": ["12GB+256GB", "12GB+512GB", "12GB+1TB"],
        "priceCN": 3899,
        "priceText": "官方首发起售价（12GB+256GB），非当前售价",
        "selling": "nova 16 Pro（麒麟9010S + 2 亿像素主摄 + 7000mAh）",
        "bestFor": ["拍照视频", "日常全能"],
        "source": SPEC_URL,
        "sourceName": "华为中国官网规格页 + 华为商城商品页（容量组合）",
        "verified": True,
        "launchMonth": "2026-06",
        "launchDateDisplay": "2026年6月1日（官网发布会页 releaseDate）",
        "priceType": "official_launch_msrp",
        "dataNote": "九字段均来自厂商自有域名：屏幕/处理器/影像/电池/充电/重量/日期/价格取自 consumer.huawei.com 规格页与发布会页；容量组合取自 vmall.com 同型商品页「版本」列表（官网规格页只列 ROM 不列 RAM）。",
        "announcementSource": EVENT_URL, "priceSource": EVENT_URL,
        "priceSourceName": "华为官网 nova 16 系列发布会页面（产品卡标价）",
        "quoteTargetStorage": "12GB+256GB",
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": SPEC_URL, "specSourceName": "华为官网规格页（字段审计证据整理）",
        "specFieldCount": sum(len(g["items"]) for g in specs_base), "specCollectedAt": TODAY,
        "specs": specs_base, "fieldAudit": fa_base, "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })
    old = list(rec.get("auditNotes") or [])
    auto_note = next((n for n in old if "自动监测发现" in n), None)
    rec["auditNotes"] = ([auto_note] if auto_note else []) + [
        f"{TODAY} 自动发现转人工终审：屏幕/处理器/影像/电池/充电/重量六项对照华为官网 nova 16 Pro 规格页原文",
        f"{TODAY} 官网规格页「存储」只列机身内存 ROM（256GB/512GB/1TB），RAM 取自华为商城同型商品页版本列表（12GB+256GB/512GB/1TB）",
        f"{TODAY} 日期取官网 nova 16 系列发布会页 releaseDate=2026.06.01；价格取同页产品卡 price=3899（12GB+256GB 起）；2026-10 华为上调在售指导价后商城现价 4299，本站记录的是首发价 3899",
        f"{TODAY} 九字段全部按官方原文核验（verified_official_page_reviewed），整机终审通过：auditStatus=verified，开放排名与推荐资格。",
    ]
    (DETAIL / "auto-huawei-2167429.json").write_text(
        json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print("[OK] auto-huawei-2167429 HUAWEI nova 16 Pro：9 字段 verified，¥3,899（12GB+256GB）")

    # ---------- 2) 联名款（硬件官方 + 日期豁免 + 价格媒体口径）
    check(collab, ["版本 12GB+256GB", "已选：幻彩贝母 泡泡玛特Hirono小野联名款·12GB+256GB"], "联名款商城版本")
    collab_combo_ev = snip(collab, "已选：幻彩贝母 泡泡玛特Hirono小野联名款·12GB+256GB", 60, "联名款容量组合")
    vmall_title_ev = snip(collab, "首页 > nova 16 Pro 12GB+256GB 幻彩贝母 泡泡玛特Hirono小野联名款", 80, "联名款商城标题")
    fa_collab = build_hw_audit(s_text, note_suffix="（联名款与 nova 16 Pro 同型号 CRS-AL00，适用官网规格页）")
    fa_collab.append({
        "field": "容量组合", "value": "12GB+256GB（联名礼盒）",
        "valueAtAudit": "12GB+256GB（联名礼盒）", "status": VERIFIED, "sourceUrl": VMALL_URL,
        "evidenceText": vmall_title_ev + " ｜" + collab_combo_ev + " ｜华为商城联名款商品页仅 12GB+256GB 一个版本",
        "note": "已核（联名礼盒仅 12GB+256GB；商城商品页「版本」列表）",
    })
    fa_collab.append({
        "field": "正式发布/开售日期",
        "value": "官方未列（媒体口径：2026年10月1日12:08限量开售）",
        "valueAtAudit": "官方未列", "status": UNVERIFIED, "sourceUrl": SPEC_URL,
        "evidenceText": "华为官网规格页不含上市/开售日期字段；联名款为限定礼盒，官网无单独发布会页/购买指引页。",
        "note": "官方未公布，按可豁免字段处理（展示处标媒体口径）",
    })
    fa_collab.append({
        "field": "官方首发起售价", "value": "¥3,899（12GB+256GB 联名礼盒，媒体口径）",
        "valueAtAudit": "¥3,899（12GB+256GB 联名礼盒，媒体口径）",
        "status": "cross_checked_press_reports", "sourceUrl": ITHOME_URL, "sourceUrls": [ITHOME_URL, ZOL_URL],
        "evidenceText": "IT之家：华为 nova16 Pro 与 FIT 5 泡泡玛特 Hirono 小野联名款已于今日 12:08 正式开售……12GB+256GB 昆仑玻璃版本售价 3899 元；中关村在线：华为 nova 16 Pro 小野联名礼盒(12GB+256GB)售价 3899 元，今日 12:08 开售。",
        "note": "官网规格页不列售价；两家媒体口径一致（12GB+256GB 联名礼盒 3899 元），界面标注「媒体价」",
    })
    specs_collab = [
        {"group": "基本参数", "items": [
            ["产品名称", "HUAWEI nova 16 Pro 泡泡玛特 Hirono 小野联名款"],
            ["操作系统", OS],
            ["首发参考价（媒体口径）", "¥3,899（12GB+256GB 联名礼盒）"],
            ["发布/开售（媒体口径）", "2026年10月1日 12:08 限量开售"],
        ]},
        {"group": "屏幕", "items": [["屏幕", HW["屏幕"]["display"]], ["屏幕玻璃", SPEC_GLASS]]},
        {"group": "性能与存储", "items": [["处理器", HW["处理器"]["display"]], ["容量组合", "12GB+256GB（联名礼盒）"]]},
        {"group": "影像", "items": [
            ["后置摄像头", CAMERA.split("；")[0].replace("后置 ", "")],
            ["前置摄像头", CAMERA.split("；")[1].replace("前置 ", "")],
        ]},
        {"group": "电池与充电", "items": [["电池", HW["电池"]["display"]], ["充电", HW["充电"]["display"]]]},
        {"group": "尺寸与重量", "items": [["机身尺寸", DIMENSIONS], ["重量", HW["重量"]["display"]]]},
        {"group": "联名礼盒", "items": [["礼盒内容", "幻彩贝母 12GB+256GB 手机 ×1；联名手机壳、mini 手机包、手机挂件（限定礼盒）"]]},
    ]
    rec2 = data[idx["auto-huawei-2179281"]]
    rec2.update({
        "type": "中高端全能",
        "display": HW["屏幕"]["display"], "chip": HW["处理器"]["display"], "camera": CAMERA,
        "battery": HW["电池"]["display"], "charging": HW["充电"]["display"], "weight": HW["重量"]["display"],
        "storage": "12GB+256GB",
        "os": OS,
        "storageOptions": ["12GB+256GB"],
        "priceCN": 3899,
        "priceText": "媒体口径首发价（12GB+256GB 联名礼盒），非当前售价；华为官网规格页不列价格",
        "selling": "nova 16 Pro x POP MART Hirono 小野联名礼盒（幻彩贝母 12GB+256GB，麒麟9010S + 2 亿像素主摄）",
        "bestFor": ["拍照视频", "日常全能"],
        "source": SPEC_URL,
        "sourceName": "华为中国官网规格页 + 华为商城联名款商品页（容量组合）",
        "verified": True,
        "launchMonth": "2026-10",
        "launchDateDisplay": "2026年10月1日 12:08 限量开售（媒体口径，官网未列日期）",
        "priceType": "press_reported_launch",
        "dataNote": "联名款为 nova 16 Pro 幻彩贝母 12GB+256GB 限定礼盒（华为商城商品页，型号 CRS-AL00）；硬件参数取自官网规格页；官网不列联名款单独开售日与售价，日期按豁免登记、价格取 IT之家/中关村在线两家一致报道（媒体口径）。",
        "announcementSource": VMALL_URL, "priceSource": ITHOME_URL,
        "priceSourceName": "IT之家 / 中关村在线（口径一致：12GB+256GB 联名礼盒 3899 元）",
        "quoteTargetStorage": "12GB+256GB",
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported", "parameterAuditStatus": "verified",
        "specSource": SPEC_URL, "specSourceName": "华为官网规格页（同型号硬件）+ 华为商城联名款商品页（版本）",
        "specFieldCount": sum(len(g["items"]) for g in specs_collab), "specCollectedAt": TODAY,
        "specs": specs_collab, "fieldAudit": fa_collab,
        "fieldExemptions": [{
            "field": "正式发布/开售日期",
            "reason": "联名款为限定礼盒，华为官网规格页/发布会页/购买指引均无其单独发布与开售日期；可引用的开售时间仅见媒体报道（2026-10-01 12:08 限量开售），按可豁免字段登记并在展示处标注媒体口径。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })
    old2 = list(rec2.get("auditNotes") or [])
    auto_note2 = next((n for n in old2 if "自动监测发现" in n), None)
    rec2["auditNotes"] = ([auto_note2] if auto_note2 else []) + [
        f"{TODAY} 自动发现转人工终审：联名款为 nova 16 Pro 幻彩贝母 12GB+256GB 限定礼盒（华为商城商品页型号 CRS-AL00），硬件 6 项按华为官网 nova 16 Pro 规格页原文核验",
        f"{TODAY} 容量组合取华为商城联名款商品页：仅 12GB+256GB 一个版本（礼盒含联名手机壳/mini 手机包/手机挂件）",
        f"{TODAY} 官网不列联名款单独开售日，日期登记豁免；媒体口径 2026-10-01 12:08 限量开售",
        f"{TODAY} 价格取 IT之家 / 中关村在线两家一致报道 ¥3899（12GB+256GB 联名礼盒），界面标注「媒体价」；档位 verified_press_price",
    ]
    (DETAIL / "auto-huawei-2179281.json").write_text(
        json.dumps({"specs": rec2["specs"], "fieldAudit": rec2["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print("[OK] auto-huawei-2179281 联名款：verified_press_price，¥3,899（12GB+256GB 礼盒，媒体口径）")

    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
