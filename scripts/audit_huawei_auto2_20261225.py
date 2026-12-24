#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""华为 2 台自动发现机型终审（2026-12-25）：nova 16 Ultra、Pura 90 Plus。

来源（全部厂商自有域名）：
- 规格页：
    https://consumer.huawei.com/cn/phones/nova16-ultra/specs/
    https://consumer.huawei.com/cn/phones/pura90-plus/specs/
- 发布会页（releaseDate + 产品卡 price）：
    https://consumer.huawei.com/cn/press/events/2026/nova-16-series-and-all-scenario-new-product-launch-event/
    https://consumer.huawei.com/cn/press/events/2026/huawei-double-eleven-renewal-season-and-all-scenario-new-product-launch-event/
- 华为商城（容量组合：官网规格页只列 ROM、不列 RAM）：
    https://www.vmall.com/product/comdetail/index.html?prdId=10086524794571
    https://www.vmall.com/product/comdetail/index.html?prdId=10086663062178
  商城页面为 JS 渲染，使用 _jst/dump_many.js 渲染落盘的文本快照（只取「版本」列表，
  商城当前活动价不采信为「首发价」）。

运行：python scripts/audit_huawei_auto2_20261225.py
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
VM_DIR = ROOT / "_jst" / "tmp" / "hw_auto" / "vm"
TODAY = "2026-12-25"
VERIFIED = "verified_official_page_reviewed"

NOVA_EVENT = "https://consumer.huawei.com/cn/press/events/2026/nova-16-series-and-all-scenario-new-product-launch-event/"
PURA_EVENT = "https://consumer.huawei.com/cn/press/events/2026/huawei-double-eleven-renewal-season-and-all-scenario-new-product-launch-event/"

CASES = [
    {
        "id": "auto-huawei-2167870",
        "name": "HUAWEI nova 16 Ultra",
        "type": "中高端全能",
        "selling": "nova 16 Ultra（麒麟9010S + 2 亿像素主摄 + 7000mAh）",
        "bestFor": ["拍照视频", "日常全能"],
        "specsUrl": "https://consumer.huawei.com/cn/phones/nova16-ultra/specs/",
        "eventUrl": NOVA_EVENT,
        "vmallUrl": "https://www.vmall.com/product/comdetail/index.html?prdId=10086524794571",
        "vmallSnapshot": VM_DIR / "vm_n16u.txt",
        "display": "6.84 英寸 OLED · 2856 × 1320 · 1-120Hz LTPO",
        "chip": "麒麟9010S",
        "camera": "后置 2 亿像素 RYYB 超高清大底防抖（F1.8，OIS）+ 5000 万像素 RYYB 大光圈潜望长焦（F2.2，OIS）+ 5000 万像素 RYYB 超广角微距（F2.2）+ 红枫原色镜头；前置 5000 万像素超聚光人像（F2.0）",
        "battery": "7000mAh（典型容量）/ 6800mAh（额定容量）",
        "charging": "100W 有线超级快充 / 50W 无线超级快充",
        "weight": "约 220g（含电池）",
        "storage": "12GB+256GB / 12GB+512GB / 12GB+1TB",
        "storageOptions": ["12GB+256GB", "12GB+512GB", "12GB+1TB"],
        "os": "HarmonyOS 6.1",
        "dimensions": "163 × 78 × 7.1 mm",
        "price": 4699,
        "priceValue": "¥4,699（12GB+256GB）",
        "priceAtAudit": "¥4,699",
        "launchMonth": "2026-06",
        "dateDisplay": "2026年6月1日（官网发布会页 releaseDate）",
        "dateValue": "2026.06.01",
        "anchorPrefix": "HUAWEI nova 16 Ultra",
        "fields": {
            "屏幕": {
                "anchor": "尺寸 6.84 英寸", "len": 250,
                "must": ["6.84 英寸", "10.7 亿色，P3 广色域", "OLED，支持 1-120 Hz LTPO 自适应刷新率，2160 Hz 高频 PWM 调光，300 Hz 触控采样率", "FHD+ 2856 × 1320 像素"],
            },
            "处理器": {
                "anchor": "处理器 CPU 麒麟9010S", "len": 60,
                "must": ["麒麟9010S"],
            },
            "影像": {
                "parts": [
                    {"anchor": "后置摄像头配置 2 亿像素 RYYB 超高清大底防抖镜头", "len": 240,
                     "must": ["2 亿像素 RYYB 超高清大底防抖镜头（F1.8 光圈，OIS 光学防抖）",
                              "5000 万像素 RYYB 大光圈潜望长焦镜头（F2.2 光圈，OIS 光学防抖）",
                              "5000 万像素 RYYB 超广角微距镜头（F2.2 光圈）", "红枫原色镜头"]},
                    {"anchor": "前置摄像头像素 5000 万像素超聚光人像镜头", "len": 70,
                     "must": ["5000 万像素超聚光人像镜头（F2.0 光圈）"]},
                ],
            },
            "电池": {
                "anchor": "典型容量：7000 mAh", "len": 70,
                "must": ["典型容量：7000 mAh", "额定容量：6800 mAh"],
            },
            "充电": {
                "anchor": "充电 有线充电 支持最大超级快充 100 W（20V/5A）", "len": 250,
                "must": ["支持最大超级快充 100 W（20V/5A）", "支持 50 W 华为无线超级快充"],
            },
            "重量": {
                "anchor": "重量 约 220 g（含电池）", "len": 50,
                "must": ["约 220 g（含电池）"],
            },
        },
        "vmallMust": ["版本 12GB+256GB 12GB+512GB 12GB+1TB"],
        "priceMust": ['"productTitle":"HUAWEI nova 16 Ultra"', '"price":"4699"'],
        "notes": [
            f"{TODAY} 自动发现转人工终审：屏幕/处理器/影像/电池/充电/重量六项对照华为官网 nova 16 Ultra 规格页；容量组合取华为商城同型商品页「版本」列表（官网规格页只列 ROM 不列 RAM）；价格取官网发布会页产品卡 price=4699（12GB+256GB 起）",
            f"{TODAY} 华为商城当前显示 ¥5199 为活动/现售价，与首发 ¥4699 不同，价格未采信商城口径",
        ],
    },
    {
        "id": "auto-huawei-2181465",
        "name": "HUAWEI Pura 90 Plus",
        "type": "影像旗舰",
        "selling": "Pura 90 Plus（麒麟9025 + 一英寸超大底主摄 + 5700mAh）",
        "bestFor": ["拍照视频", "日常全能", "续航"],
        "specsUrl": "https://consumer.huawei.com/cn/phones/pura90-plus/specs/",
        "eventUrl": PURA_EVENT,
        "vmallUrl": "https://www.vmall.com/product/comdetail/index.html?prdId=10086663062178",
        "vmallSnapshot": VM_DIR / "vm_pura90plus.txt",
        "display": "6.78 英寸 OLED · 2848 × 1276 · 1-120Hz LTPO",
        "chip": "麒麟9025",
        "camera": "后置 5000 万像素一英寸超大底（F1.6-F4.0，OIS）+ 4800 万像素超聚光微距长焦（F2.1，OIS）+ 4000 万像素超广角（F2.2）+ 150 万多光谱红枫原色镜头；前置 1300 万像素超广角（F2.0，自动对焦）",
        "battery": "5700mAh（典型值）/ 5580mAh（额定容量）",
        "charging": "100W 有线超级快充 / 80W 无线超级快充",
        "weight": "约 220g（含电池）",
        "storage": "12GB+256GB / 12GB+512GB / 12GB+1TB",
        "storageOptions": ["12GB+256GB", "12GB+512GB", "12GB+1TB"],
        "os": "HarmonyOS 7.0",
        "dimensions": "163 × 76.1 × 8.3 mm",
        "price": 5499,
        "priceValue": "¥5,499（12GB+256GB）",
        "priceAtAudit": "¥5,499",
        "launchMonth": "2026-10",
        "dateDisplay": "2026年10月28日（官网发布会页 releaseDate）",
        "dateValue": "2026.10.28",
        "anchorPrefix": "HUAWEI Pura 90 Plus",
        "fields": {
            "屏幕": {
                "anchor": "尺寸 6.8 英寸", "len": 280,
                "must": ["6.8 英寸", "6.78 英寸", "10.7 亿色，P3 广色域", "OLED, 支持 1-120 Hz LTPO 自适应刷新率，1440 Hz 高频 PWM 调光，300 Hz 触控采样率", "FHD+ 2848 × 1276 像素", "第二代昆仑玻璃"],
            },
            "处理器": {
                "anchor": "CPU 型号 麒麟9025", "len": 50,
                "must": ["麒麟9025"],
            },
            "影像": {
                "parts": [
                    {"anchor": "后置摄像头 5000 万像素一英寸超大底摄像头", "len": 260,
                     "must": ["5000 万像素一英寸超大底摄像头（F1.6-F4.0 光圈，OIS 光学防抖）",
                              "4800 万像素超聚光微距长焦摄像头（F2.1 光圈，OIS 光学防抖）",
                              "4000 万像素超广角摄像头（F2.2 光圈）", "150 万多光谱通道红枫原色摄像头"]},
                    {"anchor": "前置摄像头 1300 万像素超广角摄像头", "len": 70,
                     "must": ["1300 万像素超广角摄像头（F2.0 光圈，自动对焦）"]},
                ],
            },
            "电池": {
                "anchor": "5700 mAh（典型值）", "len": 80,
                "must": ["5700 mAh（典型值）", "电池额定容量为 5580 mAh"],
            },
            "充电": {
                "anchor": "充电 有线充电：手机支持最大超级快充 100 W（20V/5A）", "len": 280,
                "must": ["支持最大超级快充 100 W（20V/5A）", "支持 80 W 华为无线超级快充"],
            },
            "重量": {
                "anchor": "重量 约 220 克（含电池）", "len": 50,
                "must": ["约 220 克（含电池）"],
            },
        },
        "vmallMust": ["版本 12GB+256GB 12GB+512GB 12GB+1TB"],
        "priceMust": ['"productTitle":"HUAWEI Pura 90 Plus"', '"price":"5499"'],
        "notes": [
            f"{TODAY} 自动发现转人工终审：屏幕/处理器/影像/电池/充电/重量六项对照华为官网 Pura 90 Plus 规格页；容量组合取华为商城同型商品页「版本」列表；价格取官网 2026-10-28 发布会页产品卡 price=5499（12GB+256GB 起）",
        ],
    },
]


def fetch(u: str) -> str:
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        if raw[:2] == b"\x1f\x8b" or r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    return raw.decode("utf-8", "ignore")


def spec_text(s: str) -> str:
    s = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", s)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s).strip()


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def snip(text: str, anchor: str, n: int, label: str) -> str:
    i = text.find(anchor)
    if i < 0:
        raise SystemExit(f"[中止] {label} 找不到锚点：{anchor}")
    return text[i:i + n]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {r.get("id"): i for i, r in enumerate(data)}
    for c in CASES:
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        s_text = spec_text(fetch(c["specsUrl"]))
        e_text = html.unescape(fetch(c["eventUrl"]))
        e_text = re.sub(r"\s+", " ", e_text)
        if not c["vmallSnapshot"].exists():
            raise SystemExit(f"[中止] 缺少商城渲染快照：{c['vmallSnapshot']}")
        v_text = norm(c["vmallSnapshot"].read_text(encoding="utf-8", errors="ignore"))
        for frag in c["vmallMust"]:
            if frag not in v_text:
                raise SystemExit(f"[中止] 商城快照未见「{frag}」")
        for frag in c["priceMust"]:
            if frag not in e_text:
                raise SystemExit(f"[中止] 发布会页未见「{frag}」")
        if f'"releaseDate":"{c["dateValue"]}"' not in e_text:
            raise SystemExit(f"[中止] 发布会页未见 releaseDate={c['dateValue']}")

        field_audit = []
        evidence = {}
        for fname, spec in c["fields"].items():
            if "parts" in spec:
                parts = []
                for p in spec["parts"]:
                    ev = snip(s_text, p["anchor"], p["len"], f"{c['id']} {fname}")
                    for m in p["must"]:
                        if m not in s_text:
                            raise SystemExit(f"[中止] {c['id']} {fname} 原文片段未命中：{m}")
                    parts.append(ev)
                ev = "……".join(parts)
            else:
                ev = snip(s_text, spec["anchor"], spec["len"], f"{c['id']} {fname}")
                for m in spec["must"]:
                    if m not in s_text:
                        raise SystemExit(f"[中止] {c['id']} {fname} 原文片段未命中：{m}")
            evidence[fname] = ev
            field_audit.append({
                "field": fname,
                "value": c[{"屏幕": "display", "处理器": "chip", "影像": "camera", "电池": "battery",
                            "充电": "charging", "重量": "weight"}[fname]],
                "valueAtAudit": c[{"屏幕": "display", "处理器": "chip", "影像": "camera", "电池": "battery",
                                 "充电": "charging", "重量": "weight"}[fname]],
                "status": VERIFIED,
                "sourceUrl": c["specsUrl"],
                "evidenceText": ev,
                "note": "已核",
            })

        # 容量组合（华为商城版本列表；官网规格页只列 ROM）
        v_ev = snip(v_text, "版本 12GB+256GB", 60, f"{c['id']} 容量组合")
        field_audit.append({
            "field": "容量组合",
            "value": c["storage"],
            "valueAtAudit": c["storage"],
            "status": VERIFIED,
            "sourceUrl": c["vmallUrl"],
            "evidenceText": v_ev + " ｜官网规格页「存储」只列机身内存 ROM，RAM 取自华为商城同型商品页「版本」列表",
            "note": "已核（RAM 来自厂商商城页，ROM 容量档与官网规格页一致）",
        })
        # 日期
        date_ev = snip(e_text, f'"releaseDate":"{c["dateValue"]}"', 40, f"{c['id']} 日期")
        field_audit.append({
            "field": "正式发布/开售日期",
            "value": c["dateDisplay"],
            "valueAtAudit": c["dateValue"],
            "status": VERIFIED,
            "sourceUrl": c["eventUrl"],
            "evidenceText": date_ev,
            "note": "已核（官网发布会页 releaseDate）",
        })
        # 价格
        price_ev = snip(e_text, f'"productTitle":"{c["anchorPrefix"]}"', 240, f"{c['id']} 价格")
        field_audit.append({
            "field": "官方首发起售价",
            "value": c["priceValue"],
            "valueAtAudit": c["priceAtAudit"],
            "status": VERIFIED,
            "sourceUrl": c["eventUrl"],
            "evidenceText": price_ev + " ｜官网产品卡标价，按最小容量组合 12GB+256GB 记档",
            "note": "已核（价格来自厂商官网发布会页；档位按最小容量组合口径）",
        })

        specs = [
            {"group": "基本参数", "items": [
                ["产品名称", c["name"]],
                ["操作系统", c["os"]],
                ["首发参考价", c["priceValue"]],
                ["发布/开售", c["dateDisplay"]],
            ]},
            {"group": "屏幕", "items": [
                ["屏幕", c["display"]],
                ["屏幕玻璃", "第二代昆仑玻璃" if c["id"].endswith("2181465") else "昆仑玻璃"],
            ]},
            {"group": "性能与存储", "items": [
                ["处理器", c["chip"]],
                ["容量组合", c["storage"]],
            ]},
            {"group": "影像", "items": [
                ["后置摄像头", c["camera"].split("；")[0].replace("后置 ", "")],
                ["前置摄像头", c["camera"].split("；")[-1].replace("前置 ", "") if "；" in c["camera"] else "见官网规格页"],
            ]},
            {"group": "电池与充电", "items": [
                ["电池", c["battery"]],
                ["充电", c["charging"]],
            ]},
            {"group": "尺寸与重量", "items": [
                ["机身尺寸", c["dimensions"]],
                ["重量", c["weight"]],
            ]},
        ]
        spec_count = sum(len(g["items"]) for g in specs)

        rec = data[idx[c["id"]]]
        rec.update({
            "type": c["type"],
            "display": c["display"],
            "chip": c["chip"],
            "camera": c["camera"],
            "battery": c["battery"],
            "charging": c["charging"],
            "weight": c["weight"],
            "storage": c["storage"],
            "os": c["os"],
            "storageOptions": list(c["storageOptions"]),
            "priceCN": c["price"],
            "priceText": f"官方首发起售价（12GB+256GB），非当前售价",
            "selling": c["selling"],
            "bestFor": list(c["bestFor"]),
            "source": c["specsUrl"],
            "sourceName": "华为中国官网规格页 + 华为商城商品页（容量组合）",
            "verified": True,
            "launchMonth": c["launchMonth"],
            "launchDateDisplay": c["dateDisplay"],
            "priceType": "official_launch_msrp",
            "dataNote": "九字段均来自厂商自有域名：屏幕/处理器/影像/电池/充电/重量取自 consumer.huawei.com 规格页；日期与价格取自 consumer.huawei.com 发布会页；容量组合取自 vmall.com 同型商品页「版本」列表（官网规格页只列 ROM 不列 RAM）。",
            "announcementSource": c["eventUrl"],
            "priceSource": c["eventUrl"],
            "priceSourceName": "华为官网发布会页面（产品卡标价）",
            "quoteTargetStorage": "12GB+256GB",
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": "verified",
            "priceAuditStatus": "verified",
            "parameterAuditStatus": "verified",
            "specSource": c["specsUrl"],
            "specSourceName": "华为官网规格页（字段审计证据整理）",
            "specFieldCount": spec_count,
            "specCollectedAt": TODAY,
            "specs": specs,
            "fieldAudit": field_audit,
            "fieldExemptions": [],
            "eligibleForRanking": True,
            "eligibleForRecommendation": True,
        })
        old_notes = list(rec.get("auditNotes") or [])
        auto_note = next((n for n in old_notes if "自动监测发现" in n), None)
        notes = ([auto_note] if auto_note else []) + c["notes"] + [
            f"{TODAY} 九字段全部按官方原文核验（verified_official_page_reviewed），整机终审通过：auditStatus=verified，开放排名与推荐资格。",
        ]
        rec["auditNotes"] = notes

        # 详情文件与主库保持一致（specs + fieldAudit）
        detail_path = DETAIL / f"{c['id']}.json"
        detail_path.write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] {c['id']} {c['name']}：9 字段 verified，价格 {c['priceValue']}，容量组合 {c['storage']}")

    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
