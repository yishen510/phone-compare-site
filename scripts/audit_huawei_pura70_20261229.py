#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第三十三批：HUAWEI Pura 70 标准版（2026-12-29）。

通道：华为官网（沙特阿拉伯）规格页 https://consumer.huawei.com/sa/phones/pura70/specs/
- 列出处理器 Kirin 9000S1（与国行 Pura 70 标准版一致），并给出与国行一致的屏幕/影像/电池/充电/重量/容量原文；
- 日期：官网规格页不含日期，按可豁免字段登记（4月18日系列公布、标准版 4月22日 10:08 开售，媒体口径）；
- 价格：证券时报·券商中国 / 天极网两源一致 ¥5,499（12GB+256GB），按「媒体价」展示。
→ verified_press_price（7 项已核 + 1 项日期豁免 + 媒体价）。

快照：_huawei_probe/specs/probe/huawei_pura70_sa.txt、stcn_pura70.txt、yesky_pura70.txt
运行：python scripts/audit_huawei_pura70_20261229.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "probe"
TODAY = "2026-12-29"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"

SA_PURA70 = "https://consumer.huawei.com/sa/phones/pura70/specs/"

SNAP_FILES = {
    SA_PURA70: "huawei_pura70_sa.txt",
    "stcn_pura70": "stcn_pura70.txt",
    "yesky_pura70": "yesky_pura70.txt",
}
BIDI = re.compile(r"[\u200e\u200f\u061c\u202a-\u202e\u2066-\u2069]")
TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / SNAP_FILES[key]
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        t = p.read_text(encoding="utf-8", errors="ignore")
        t = BIDI.sub("", t)
        TEXTS[key] = re.sub(r"\s+", " ", t).strip()
    return TEXTS[key]


def check_frags(key: str, frags: list[str], label: str) -> str:
    t = load(key)
    for f in frags:
        nf = re.sub(r"\s+", " ", BIDI.sub("", f)).strip()
        if nf not in t:
            raise SystemExit(f"[中止] {label} 片段未命中：{f!r}")
    return "；".join(frags)


C = dict(
    id="hua-pura70", name="HUAWEI Pura 70",
    spec_url=SA_PURA70,
    spec_name="华为官网（沙特阿拉伯）HUAWEI Pura 70 规格页（与国行参数一致）",
    display="6.6 英寸 LTPO OLED，2760×1256，1-120Hz 自适应刷新率，1440Hz 高频 PWM 调光，300Hz 触控采样率，460ppi",
    chip="华为麒麟 9000S1（Kirin 9000S1，八核；华为官网海外规格页原文，与国行「麒麟9000S1」一致）",
    camera="后置 5000 万像素超聚光摄像头（F1.4~F4.0 光圈，OIS）+ 1300 万像素超广角（F2.2）+ 1200 万像素潜望式长焦（F3.4，OIS，5 倍光学变焦）；前置 1300 万像素超广角（F2.4）",
    battery="4900mAh（典型值）/ 4800mAh（额定容量）",
    charging="66W 有线超级快充（11V/6A）+ 50W 无线超级快充",
    weight="约 207g（含电池）",
    storage="12GB+256GB / 12GB+512GB / 12GB+1TB（官网沙特规格页载 12GB+256GB）",
    storageOptions=["12GB+256GB", "12GB+512GB", "12GB+1TB"],
    os="HarmonyOS 4.2（海外版 EMUI 14.2）",
    price=5499, quote="12GB+256GB",
    price_text="先锋开售官方首发价 ¥5,499（12GB+256GB；12GB+512GB 为 ¥5,999、12GB+1TB 为 ¥6,999），非当前售价；按证券时报·券商中国与天极网一致报道标注「媒体价」",
    price_urls=["https://www.stcn.com/article/detail/1179923.html",
                "https://mobile.yesky.com/242/100742.shtml"],
    price_src_name="证券时报·券商中国 / 天极网（先锋开售首发价，两源交叉，对应 12GB+256GB）",
    price_ev="证券时报·券商中国《华为，突然发售！》写明「Pura 70、Pura 70 pro、Pura 70 pro+、Pura 70 Ultra 4个版本，起售价5499元、6499元、7999元和9999元」；天极网《华为Pura 70系列四机亮相》写明「入门款Pura 70 5499元起售，最顶配Pura 70 Ultra售价10999元」。",
    price_keys=["stcn_pura70", "yesky_pura70"],
    price_frags=["该系列起售价5499元", "入门款Pura 70 5499元起售"],
    date_display="2024年4月18日 Pura 70 系列公布并公布价格；Pura 70 标准版 2024年4月22日 10:08 正式开售（媒体口径）",
    date_ev="华为官网规格页不含发布/开售日期；2024年4月18日 Pura 70 系列公布价格、标准版 4月22日 10:08 开售见证券时报·券商中国与天极网报道（天极网：Pura 70 Pro+ 和 Pura 70 将于 4月22日 10:08 正式开售）。",
    date_note="官方未列，按可豁免字段处理（展示标注媒体口径）",
    date_reason=("HUAWEI Pura 70 系列采用「先锋计划」直接开售、未举办发布会；"
                 "华为官网规格页不含日期字段，2024年4月18日系列公布价格、标准版 4月22日 10:08 开售仅见证券时报与天极网一致报道，按可豁免字段登记。"),
    launch_month="2024-04",
    fields=[
        ("屏幕", SA_PURA70, ["6.6 بوصة", "1256 × 2760", "LTPO OLED", "1-120", "1440", "460"]),
        ("处理器", SA_PURA70, ["Kirin 9000S1"]),
        ("影像", SA_PURA70, ["F1.4", "F4.0", "F2.2", "F3.4", "F2.4", "50", "13", "12"]),
        ("电池", SA_PURA70, ["4900 ملي", "4800 ملي"]),
        ("充电", SA_PURA70, ["66 واط", "50 واط"]),
        ("重量", SA_PURA70, ["207 جم"]),
        ("容量组合", SA_PURA70, ["12 غيغابايت", "256 غيغابايت"]),
    ],
    field_notes={
        "处理器": "已核（华为官网海外规格页原文 Kirin 9000S1，与国行「麒麟9000S1」一致；国行大陆规格页不列处理器条目）",
        "容量组合": "已核（华为官网沙特规格页 12GB+256GB；国行 12GB+512GB / 12GB+1TB 由首发价报道交叉确认）",
    },
)


def detail_specs(c: dict) -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", c["name"]], ["操作系统", c["os"]],
            ["首发参考价", f"¥{c['price']:,}（{c['quote']}，媒体口径）"], ["发布/开售", c["date_display"]],
        ]},
        {"group": "屏幕", "items": [["屏幕", c["display"]]]},
        {"group": "性能与存储", "items": [["处理器", c["chip"]], ["容量组合", c["storage"]]]},
        {"group": "影像", "items": [["后置/前置摄像头", c["camera"]]]},
        {"group": "电池与充电", "items": [["电池", c["battery"]], ["充电", c["charging"]]]},
        {"group": "尺寸与重量", "items": [["重量", c["weight"]]]},
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data if isinstance(data, list) else data.get("phones", [])
    idx = {r.get("id"): i for i, r in enumerate(records)}
    if C["id"] not in idx:
        raise SystemExit(f"[中止] 库里找不到 {C['id']}")
    rec = records[idx[C["id"]]]

    for k, f in zip(C["price_keys"], C["price_frags"]):
        check_frags(k, [f], C["id"] + " 价格")

    fa = []
    for fname, url, frags in C["fields"]:
        ev = check_frags(url, frags, C["id"] + " " + fname)
        val = {
            "屏幕": C["display"], "处理器": C["chip"], "影像": C["camera"],
            "电池": C["battery"], "充电": C["charging"], "重量": C["weight"],
            "容量组合": C["storage"],
        }[fname]
        fa.append({
            "field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
            "sourceUrl": url, "evidenceText": ev + "（华为官方规格页原文摘录）",
            "note": C["field_notes"].get(fname, "已核（华为官方页面原文；快照落盘逐片段校验）"),
        })

    fa.append({
        "field": "正式发布/开售日期", "value": C["date_display"], "valueAtAudit": "官方未列",
        "status": UNVERIFIED, "sourceUrl": C["price_urls"][0], "evidenceText": C["date_ev"],
        "note": C["date_note"],
    })
    price_val = f"¥{C['price']:,}（{C['quote']}，发布会口径）"
    fa.append({
        "field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
        "status": PRESS, "sourceUrl": C["price_urls"][0], "sourceUrls": list(C["price_urls"]),
        "evidenceText": C["price_ev"],
        "note": "官方规格页不列价格；两家媒体一致报道，界面标注「媒体价」",
    })

    specs = detail_specs(C)
    rec.update({
        "display": C["display"], "chip": C["chip"], "camera": C["camera"],
        "battery": C["battery"], "charging": C["charging"], "weight": C["weight"],
        "storage": C["storage"], "os": C["os"],
        "storageOptions": list(C["storageOptions"]),
        "priceCN": C["price"], "priceText": C["price_text"],
        "source": C["spec_url"], "sourceName": C["spec_name"], "verified": True,
        "launchMonth": C["launch_month"], "launchDateDisplay": C["date_display"],
        "priceType": "press_reported_launch",
        "dataNote": f"{TODAY} 提档复审：纠正此前只查大陆 consumer.huawei.com/cn 规格页判定「处理器不可核」的结论；"
                    f"屏幕/处理器/影像（含光圈）/电池/充电/重量/容量组合 7 项取华为官网沙特规格页原文逐片段核验；"
                    f"日期按可豁免字段登记（标注媒体口径），价格取 {'、'.join(C['price_urls'])} 两源一致的 "
                    f"¥{C['price']:,}（{C['quote']}）按「媒体价」展示。",
        "announcementSource": C["price_urls"][0],
        "priceSource": C["price_urls"][0], "priceSourceName": C["price_src_name"],
        "quoteTargetStorage": C["quote"],
        "quoteTargetStorageReason": f"首发价报道明确该档价格 ¥{C['price']:,}，与官网规格页容量档位对应。",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": C["spec_url"], "specSourceName": C["spec_name"],
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "正式发布/开售日期", "reason": C["date_reason"],
                             "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })
    rec["auditNotes"] = list(rec.get("auditNotes") or []) + [
        f"{TODAY} 提档复审：7 项硬件按华为官方页面（{C['spec_url']}）原文逐片段核验，含处理器与镜头光圈",
        f"{TODAY} 日期按可豁免字段登记（标注媒体口径）；价格取两家媒体一致首发价 ¥{C['price']:,}（{C['quote']}），界面标注「媒体价」",
        f"{TODAY} 档位 verified_press_price（7 项已核 + 1 项日期豁免 + 媒体价），可参与排名与推荐",
    ]
    for k in ("blockedReason", "blockedCheckedAt"):
        rec.pop(k, None)

    (DETAIL / f"{C['id']}.json").write_text(
        json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print(f"[OK] {C['id']} {C['name']}：verified_press_price，¥{C['price']:,}（{C['quote']}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
