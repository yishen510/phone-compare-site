#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第三十五批：HUAWEI Mate X6 典藏版 从归档提档（2026-12-29）。

通道（沿用第三十一批 Mate X6 的华为官网链路，且典藏版条目在国行规格页里独立列出）：
- 国行规格页 https://consumer.huawei.com/cn/phones/mate-x6/specs/ 同时含「HUAWEI Mate X6 典藏版」条目：
  16 GB RAM + 512 GB / 1 TB ROM；电池 5200 mAh 典型 / 5080 mAh 额定（标准版 5110/4990）；
  外屏第二代玄武钢化昆仑玻璃；屏幕/影像/充电/重量字段（与标准版同页给出）。
- 处理器：华为官网新加坡规格页 https://consumer.huawei.com/sg/phones/mate-x6/specs/ 原文「Processor Kirin 9020, Octa-core」。
- 日期：官网规格页不含日期，按可豁免字段登记（2024-11-26 发布、2024-12-06 10:08 开售，媒体口径）。
- 价格：荆楚网（湖北日报网）+ 湖北日报两源一致 ¥14,999（16GB+512GB）→ 媒体价。
→ 7 项已核（屏幕/处理器/影像/电池/充电/重量/容量组合）+ 1 项日期豁免 + 媒体价 = verified_press_price。

快照：_huawei_probe/specs/probe/huawei_matex6_cn_specs.txt、huawei_mate_x6_sg.txt、mx6col_cnhubei.txt、mx6col_hubeidaily.txt
运行：python scripts/audit_huawei_matex6_collector_20261229.py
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

SPEC_CN = "https://consumer.huawei.com/cn/phones/mate-x6/specs/"
SPEC_SG = "https://consumer.huawei.com/sg/phones/mate-x6/specs/"
PRICE_URLS = [
    "https://wh.cnhubei.com/content/2024-12/06/content_18722705.html",
    "https://news.hubeidaily.net/pc/c_3378052.html",
]

SNAP_FILES = {
    SPEC_CN: "huawei_matex6_cn_specs.txt",
    SPEC_SG: "huawei_mate_x6_sg.txt",
    PRICE_URLS[0]: "mx6col_cnhubei.txt",
    PRICE_URLS[1]: "mx6col_hubeidaily.txt",
}
TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / SNAP_FILES[key]
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[key] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[key]


def check_frags(key: str, frags: list[str], label: str) -> str:
    t = load(key)
    for f in frags:
        nf = re.sub(r"\s+", " ", f).strip()
        if nf not in t:
            raise SystemExit(f"[中止] {label} 片段未命中：{f!r}")
    return "；".join(frags)


C = dict(
    id="huawei-mate-x6-collector", name="HUAWEI Mate X6 典藏版",
    display="内屏 7.93 英寸 2440×2240 / 外屏 6.45 英寸 2440×1080，OLED LTPO 1-120Hz 自适应刷新率，1440Hz 高频 PWM 调光；典藏版外屏采用第二代玄武钢化昆仑玻璃",
    chip="华为麒麟 9020（Kirin 9020，八核）",
    camera="后置 5000 万像素超光变摄像头（F1.4-F4.0 十档物理可变光圈，RYYB，OIS）+ 4000 万像素超广角（F2.2，RYYB）+ 4800 万像素长焦微距（F3.0，RYYB，OIS）+ 150 万多光谱通道红枫原色摄像头；前置 内屏 800 万像素（F2.2）/ 外屏 800 万像素（F2.4）",
    battery="5200mAh（典型值）/ 5080mAh（额定容量）",
    charging="66W 有线超级快充（11V/6A）+ 50W 无线超级快充 + 7.5W 无线反向充电",
    weight="约 239g（含电池）",
    storage="16GB+512GB / 16GB+1TB（典藏版）",
    storageOptions=["16GB+512GB", "16GB+1TB"],
    os="HarmonyOS 4.3（支持升级至 HarmonyOS 5.0）",
    price=14999, quote="16GB+512GB",
    price_text="首销官方定价 ¥14,999（16GB+512GB；16GB+1TB 为 ¥15,999），非当前售价；按荆楚网（湖北日报网）与湖北日报一致报道标注「媒体价」",
    price_ev="荆楚网（湖北日报网）2024-12-06《湖北华为Mate X6正式开售》写明「12月06日上午10:08，华为Mate X6正式开售。其中12GB+256GB售价12999元，12GB+512GB售价13999元，典藏版16GB+512GB售价14999元，典藏版16GB+1TB售价15999元」；湖北日报 2024-11-26 报道写明「典藏版16GB+512GB售价14,999元，典藏版16GB+1TB售价15,999元」，并写 12月6日 10:08 正式开售。",
    price_src_name="荆楚网（湖北日报网）/ 湖北日报（首销价，两源交叉，对应 16GB+512GB）",
    price_keys=[PRICE_URLS[0], PRICE_URLS[1]],
    price_frags=["典藏版16GB+512GB售价14999元", "典藏版16GB+512GB售价14,999元"],
    date_display="2024年11月26日发布，12月6日 10:08 正式开售（媒体口径）",
    date_ev="华为官网 Mate X6 规格页不含发布/开售日期；2024年11月26日发布、12月6日 10:08 开售见荆楚网（湖北日报网）与湖北日报报道。",
    date_note="官方未列，按可豁免字段处理（展示标注媒体口径）",
    date_reason=("华为官网 Mate X6 规格页不含发布/开售日期字段；"
                 "典藏版发布（2024-11-26）与开售（2024-12-06 10:08）仅见荆楚网（湖北日报网）与湖北日报一致报道，按可豁免字段登记。"),
    launch_month="2024-11",
    fields=[
        ("屏幕", SPEC_CN, ["内屏：7.93 英寸", "外屏：6.45 英寸", "2440 × 2240", "2440 × 1080", "1440 Hz 高频 PWM 调光", "HUAWEI Mate X6 典藏版：第二代玄武钢化昆仑玻璃"]),
        ("处理器", SPEC_SG, ["Processor Kirin 9020, Octa-core"]),
        ("影像", SPEC_CN, ["5000 万像素超光变摄像头（F1.4-F4.0 十档物理可变光圈，RYYB，OIS）",
                           "4000 万像素超广角摄像头（F2.2 光圈，RYYB）",
                           "4800 万像素长焦微距摄像头（F3.0 光圈，RYYB，OIS）",
                           "150 万多光谱通道红枫原色摄像头",
                           "内屏前置：800 万像素摄像头（F2.2 光圈）",
                           "外屏前置：800 万像素摄像头（F2.4 光圈）"]),
        ("电池", SPEC_CN, ["HUAWEI Mate X6 典藏版 电池容量：5200 mAh（典型值）", "*电池额定容量为 5080 mAh"]),
        ("充电", SPEC_CN, ["支持最大超级快充 66 W（11V/6A）", "最大支持 50 W 华为无线超级快充，支持 7.5 W 无线反向充电。"]),
        ("重量", SPEC_CN, ["约 239 克"]),
        ("容量组合", SPEC_CN, ["16 GB RAM + 512 GB / 1 TB ROM"]),
    ],
    field_notes={
        "处理器": "已核（华为官网新加坡规格页原文 Kirin 9020；国行规格页含典藏版条目但不列处理器，典藏版为 Mate X6 系列高配版、同平台）",
        "电池": "已核（国行规格页「HUAWEI Mate X6 典藏版 电池容量：5200 mAh（典型值）/ 额定 5080 mAh」，与标准版 5110/4990 明确区分）",
        "容量组合": "已核（国行规格页「HUAWEI Mate X6 典藏版 16 GB RAM + 512 GB / 1 TB ROM」）",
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
        "status": UNVERIFIED, "sourceUrl": PRICE_URLS[0], "evidenceText": C["date_ev"],
        "note": C["date_note"],
    })
    price_val = f"¥{C['price']:,}（{C['quote']}，发布会口径）"
    fa.append({
        "field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
        "status": PRESS, "sourceUrl": PRICE_URLS[0], "sourceUrls": list(PRICE_URLS),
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
        "source": SPEC_CN, "sourceName": "华为官网 HUAWEI Mate X6 规格页（含 HUAWEI Mate X6 典藏版条目）",
        "verified": True,
        "launchMonth": C["launch_month"], "launchDateDisplay": C["date_display"],
        "priceType": "press_reported_launch",
        "dataNote": f"{TODAY} 提档复审：国行规格页已独立列出 Mate X6 典藏版条目（电池 5200/5080mAh、16GB+512GB/1TB、第二代玄武钢化昆仑玻璃），"
                    f"7 项硬件逐片段核验；处理器取华为官网新加坡规格页 Kirin 9020；日期按可豁免字段登记（媒体口径）；"
                    f"价格取荆楚网（湖北日报网）与湖北日报两源一致的 ¥{C['price']:,}（{C['quote']}）按「媒体价」展示。",
        "announcementSource": PRICE_URLS[0],
        "priceSource": PRICE_URLS[0], "priceSourceName": C["price_src_name"],
        "quoteTargetStorage": C["quote"],
        "quoteTargetStorageReason": f"首销价报道明确该档价格 ¥{C['price']:,}，与官网规格页典藏版容量档位对应。",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": SPEC_CN, "specSourceName": "华为官网 HUAWEI Mate X6 规格页（含典藏版）",
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "正式发布/开售日期", "reason": C["date_reason"],
                             "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })
    rec["auditNotes"] = list(rec.get("auditNotes") or []) + [
        f"{TODAY} 提档复审：7 项硬件按华为官方规格页（{SPEC_CN} 含典藏版条目）+ 新加坡规格页 Kirin 9020 逐片段核验",
        f"{TODAY} 日期按可豁免字段登记（媒体口径）；价格取荆楚网/湖北日报一致首销价 ¥{C['price']:,}（{C['quote']}），界面标注「媒体价」",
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
