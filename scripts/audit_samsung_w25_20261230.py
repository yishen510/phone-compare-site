#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第三十七批：三星 W25 / W25 Flip 从归档提档为 verified（2026-12-30）。

依据 2026-12-30 用户拍板（同一口径，仅限心系天下 W 系）：认可中国电信（联合发布方）官方发布稿
作为该系列「正式发布/开售日期」「价格」的官方来源，`chinatelecom.com.cn` 已加入 OFFICIAL_HOSTS。
- 日期：中国电信官网 2024-11-07 发布稿《匠心臻品 掌控随心 心系天下三星W25 | W25 Flip闪耀登场》
  https://www.chinatelecom.com.cn/ct/news/jtxw/152936.html
  原文「11月6日，中国电信携手三星电子隆重推出新一代超高端智能手机——心系天下三星W25 | W25 Flip。」
  「11月15日，心系天下三星W25系列全渠道正式开售。」（快照 samsung_w25_ctcc.txt）
- 价格：同稿「三星W25 16GB+512GB版本建议零售价15999元，三星W25 16GB+1TB版本建议零售价17999元，
  三星W25 Flip 12GB+512GB版本建议零售价9999元」，与三星商城购买页一致
  （buy_w25.txt：512GB | 16GB ¥15,999.00；1TB| 16GB ¥17,999.00；buy_w25flip.txt：512GB | 12GB ¥9,999.00）。
- 屏幕/处理器/影像/电池/重量/容量组合：三星中国官网规格页（sam_w25_spec.txt / sam_w25flip_spec.txt）
  与产品页（sam_w25_overview.txt / sam_w25flip_overview.txt）。
- 充电：三星中国官网规格页、产品页与中国电信发布稿均无充电功率条目 → 保留充电豁免（1 项豁免）。
→ 8 项官方已核（屏幕/处理器/影像/电池/重量/容量组合/日期/价格）+ 1 项充电豁免 = verified。

快照：_huawei_probe/specs/sam/{sam_w25_spec,sam_w25_overview,buy_w25,samsung_w25_ctcc,
      sam_w25flip_spec,sam_w25flip_overview,buy_w25flip}.txt
运行：python scripts/audit_samsung_w25_20261230.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "sam"
TODAY = "2026-12-30"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"

CTCC_URL = "https://www.chinatelecom.com.cn/ct/news/jtxw/152936.html"

TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / f"{key}.txt"
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[key] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[key]


def check(label: str, pairs: list[tuple]) -> str:
    for item in pairs:
        keys = item[0] if isinstance(item[0], (list, tuple)) else [item[0]]
        frags = item[1]
        texts = [load(k) for k in keys]
        for f in frags:
            nf = re.sub(r"\s+", " ", f).strip()
            if not any(nf in t for t in texts):
                raise SystemExit(f"[中止] {label} 片段未命中（{'/'.join(keys)}）：{f!r}")
    return "；".join(f for _, frags in pairs for f in frags)


CHARGE_VALUE = "官方未列（三星中国规格页/产品页与中国电信发布稿均不含充电功率）"
CHARGE_REASON = ("三星中国官网 W25 系列规格页与产品页均不公布有线/无线充电功率（无「充电/快充」条目），"
                 "中国电信 2024-11-07 官方发布稿亦未提及充电功率，该数值无法由官方页面确认，按可豁免字段登记。")

CASES = [
    dict(
        id="samsung-w25", name="三星 W25",
        spec_url="https://www.samsung.com.cn/smartphones/samsung-w25/specs/",
        ov_url="https://www.samsung.com.cn/smartphones/samsung-w25/",
        buy_url="https://www.samsung.com.cn/smartphones/samsung-w25/buy/",
        type="折叠屏旗舰", bestFor=["大屏办公", "拍照视频", "商务旗舰"],
        selling="心系天下 W25（第三代骁龙8 for Galaxy、2亿像素主摄、4400mAh、陶瓷背板）",
        display="主屏 8.0 英寸（直角）2184 × 1968 QXGA+ + 外屏 6.5 英寸（直角）2520 × 1080 FHD+ · 第二代动态 AMOLED · 最高 120Hz",
        chip="第三代骁龙8移动平台（for Galaxy，八核，CPU 主频 3.39GHz / 3.1GHz / 2.9GHz / 2.2GHz）",
        cameraRear="2 亿像素（F1.8）+ 1200 万像素（F2.2）+ 1000 万像素（F2.4，3 倍光学变焦）",
        cameraFront="内屏前置 400 万像素（F1.8）+ 外屏前置 1000 万像素（F2.2）",
        battery="4400mAh（典型值）",
        weight="255g", storage="16GB+512GB / 16GB+1TB",
        storageOptions=["16GB+512GB", "16GB+1TB"],
        os="Android / One UI", dims="折叠 157.9 × 72.8 × 10.6mm / 展开 157.9 × 142.6 × 4.9mm",
        price=15999, quote="16GB+512GB",
        price_text="官方建议零售价（16GB+512GB ¥15,999；16GB+1TB ¥17,999），非当前售价",
        date_value="2024年11月6日发布，11月15日全渠道正式开售（中国电信官方发布稿原文）",
        date_display="2024年11月6日发布，11月15日全渠道正式开售",
        launch_month="2024-11",
        frags={
            "屏幕": (["sam_w25_spec"], ["尺寸 8.0英寸(直角)/8.0英寸(圆角)", "分辨率 2184 x 1968 (QXGA+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz", "尺寸 (外屏) 6.5英寸(直角)/6.5英寸(圆角)", "分辨率 (外屏) 2520 x 1080 (FHD+)"]),
            "处理器": (["sam_w25_overview", "sam_w25_spec"], ["第三代骁龙8移动平台（for Galaxy）", "CPU 主频 3.39GHz, 3.1GHz, 2.9GHz, 2.2GHz", "CPU 核数 八核"]),
            "影像": (["sam_w25_spec"], ["后置摄像头 - 分辨率 (多重) 2亿像素+1200万像素+1000万像素", "后置摄像头 - 光圈 (多重) F1.8 , F2.2 , F2.4", "光学变焦3倍", "前置摄像头-分辨率 400万像素", "内屏前置摄像头-光圈 F1.8", "外屏前置摄像头-分辨率 1000万像素", "外屏前置摄像头-光圈 F2.2"]),
            "电池": (["sam_w25_spec"], ["电池容量 (mAh, 典型值) 4400"]),
            "重量": (["sam_w25_spec"], ["重量 (g) 255"]),
            "容量组合": (["sam_w25_spec"], ["三星 W25（ 16GB+1TB）", "三星 W25（ 16GB+512GB）"]),
        },
        date_frags=[("samsung_w25_ctcc", ["2024-11-07", "11月6日，中国电信携手三星电子隆重推出新一代超高端智能手机——心系天下三星W25 | W25 Flip。", "即日起，心系天下三星W25系列开启同步预约", "11月15日，心系天下三星W25系列全渠道正式开售。"])],
        price_frags=[("samsung_w25_ctcc", ["三星W25 16GB+512GB版本建议零售价15999元，三星W25 16GB+1TB版本建议零售价17999元"]),
                     ("buy_w25", ["512GB | 16GB", "1TB| 16GB", "¥15,999.00", "¥17,999.00"])],
        price_note="已核（中国电信官网发布稿建议零售价与三星官网商城购买页一致，16GB+512GB ¥15,999.00；心系天下联合发布方官方稿，2026-12-30 用户确认口径）",
    ),
    dict(
        id="samsung-w25-flip", name="三星 W25 Flip",
        spec_url="https://www.samsung.com.cn/smartphones/samsung-w25-flip/specs/",
        ov_url="https://www.samsung.com.cn/smartphones/samsung-w25-flip/",
        buy_url="https://www.samsung.com.cn/smartphones/samsung-w25-flip/buy/",
        type="折叠屏旗舰", bestFor=["小折叠", "拍照视频", "商务旗舰"],
        selling="心系天下 W25 Flip（第三代骁龙8 for Galaxy、掌心折叠、4000mAh、198g）",
        display="主屏 6.7 英寸（直角）2640 × 1080 FHD+ + 外屏 3.4 英寸（直角）720 × 748 · 第二代动态 AMOLED · 最高 120Hz",
        chip="第三代骁龙8移动平台（for Galaxy，八核，CPU 主频 3.39GHz / 3.1GHz / 2.9GHz / 2.2GHz）",
        cameraRear="5000 万像素（F1.8）+ 1200 万像素（F2.2）",
        cameraFront="1000 万像素（F2.2）",
        battery="4000mAh（典型值）",
        weight="198g", storage="12GB+512GB",
        storageOptions=["12GB+512GB"],
        os="Android / One UI", dims="展开 165.1 × 71.9 × 6.9mm / 折叠 85.1 × 71.9 × 14.9mm",
        price=9999, quote="12GB+512GB",
        price_text="官方建议零售价（12GB+512GB ¥9,999），非当前售价",
        date_value="2024年11月6日发布，11月15日全渠道正式开售（中国电信官方发布稿原文）",
        date_display="2024年11月6日发布，11月15日全渠道正式开售",
        launch_month="2024-11",
        frags={
            "屏幕": (["sam_w25flip_spec"], ["尺寸 6.7英寸(直角)/6.6英寸(圆角)", "分辨率 2640 x 1080 (FHD+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz", "尺寸 (外屏) 3.4英寸(直角)/3.3英寸(圆角)", "分辨率 (外屏) 720 x 748"]),
            "处理器": (["sam_w25flip_overview", "sam_w25flip_spec"], ["第三代骁龙8移动平台（for Galaxy） ，带来持久、流畅的影音、娱乐与办公体验", "CPU 主频 3.39GHz,3.1GHz,2.9GHz,2.2GHz", "CPU 核数 八核"]),
            "影像": (["sam_w25flip_spec"], ["后置摄像头 - 分辨率 (多重) 5000万像素 + 1200万像素", "后置摄像头 - 光圈 (多重) F1.8 , F2.2", "前置摄像头 - 分辨率 1000万像素", "前置摄像头 - 光圈 F2.2"]),
            "电池": (["sam_w25flip_spec"], ["电池容量 (mAh, 典型值) 4000"]),
            "重量": (["sam_w25flip_spec"], ["重量 (g) 198"]),
            "容量组合": (["sam_w25flip_spec"], ["内存(GB) 12 存储 (GB) 512"]),
        },
        date_frags=[("samsung_w25_ctcc", ["2024-11-07", "11月6日，中国电信携手三星电子隆重推出新一代超高端智能手机——心系天下三星W25 | W25 Flip。", "即日起，心系天下三星W25系列开启同步预约", "11月15日，心系天下三星W25系列全渠道正式开售。"])],
        price_frags=[("samsung_w25_ctcc", ["三星W25 Flip 12GB+512GB版本建议零售价9999元"]),
                     ("buy_w25flip", ["512GB | 12GB", "¥9,999.00"])],
        price_note="已核（中国电信官网发布稿建议零售价与三星官网商城购买页一致，12GB+512GB ¥9,999.00；心系天下联合发布方官方稿，2026-12-30 用户确认口径）",
    ),
]


def promote(data, C: dict) -> None:
    records = data if isinstance(data, list) else data.get("phones", [])
    idx = {r.get("id"): i for i, r in enumerate(records)}
    if C["id"] not in idx:
        raise SystemExit(f"[中止] 库里找不到 {C['id']}")
    rec = records[idx[C["id"]]]

    fa: list[dict] = []
    src_map = [
        ("屏幕", C["spec_url"], None, "已核（三星中国官网规格页原文）"),
        ("处理器", C["ov_url"], None, "已核（三星中国官网产品页原文 + 规格页 CPU 主频/核数）"),
        ("影像", C["spec_url"], None, "已核（三星中国官网规格页原文）"),
        ("电池", C["spec_url"], None, "已核（三星中国官网规格页原文）"),
        ("重量", C["spec_url"], None, "已核（三星中国官网规格页原文）"),
        ("容量组合", C["spec_url"], None, "已核（三星中国官网规格页原文）"),
    ]
    values = {
        "屏幕": C["display"], "处理器": C["chip"],
        "影像": f"后置 {C['cameraRear']}；前置 {C['cameraFront']}",
        "电池": C["battery"], "重量": C["weight"], "容量组合": C["storage"],
    }
    for fname, url, _u, note in src_map:
        ev = check(f"{C['id']} {fname}", [C["frags"][fname]])
        fa.append({"field": fname, "value": values[fname], "valueAtAudit": values[fname],
                   "status": VERIFIED, "sourceUrl": url,
                   "evidenceText": ev + "（原文摘录，快照逐片段校验）", "note": note})

    fa.append({"field": "充电", "value": CHARGE_VALUE, "valueAtAudit": "官方未列",
               "status": UNVERIFIED, "sourceUrl": C["spec_url"],
               "evidenceText": "三星中国官网规格页/产品页均无「充电/快充」条目；中国电信 2024-11-07 发布稿全文亦无充电功率表述。",
               "note": "官方未列，按可豁免字段处理"})

    ev_date = check(f"{C['id']} 日期", C["date_frags"])
    fa.append({"field": "正式发布/开售日期", "value": C["date_value"], "valueAtAudit": C["date_value"],
               "status": VERIFIED, "sourceUrl": CTCC_URL,
               "evidenceText": ev_date + "（中国电信官网发布稿原文）",
               "note": "已核（中国电信官网 2024-11-07 稿：11月6日发布、11月15日全渠道正式开售；心系天下联合发布方官方稿，2026-12-30 用户确认口径）"})

    ev_price = check(f"{C['id']} 价格", C["price_frags"])
    fa.append({"field": "官方首发起售价", "value": f"¥{C['price']:,}（{C['quote']}）", "valueAtAudit": f"¥{C['price']:,}（{C['quote']}）",
               "status": VERIFIED, "sourceUrl": C["buy_url"],
               "evidenceText": ev_price + "（三星商城购买页与中国电信官方发布稿建议零售价一致）",
               "note": C["price_note"]})

    price_short = f"¥{C['price']:,}（{C['quote']}，官方建议零售价）"
    specs = [
        {"group": "基本参数", "items": [
            ["产品名称", C["name"]], ["操作系统", C["os"]],
            ["首发参考价", price_short], ["发布/开售", C["date_display"]],
        ]},
        {"group": "屏幕", "items": [["屏幕", C["display"]]]},
        {"group": "性能与存储", "items": [["处理器", C["chip"]], ["容量组合", C["storage"]]]},
        {"group": "影像", "items": [["后置摄像头", C["cameraRear"]], ["前置摄像头", C["cameraFront"]]]},
        {"group": "电池与充电", "items": [["电池", C["battery"]], ["充电", CHARGE_VALUE]]},
        {"group": "尺寸与重量", "items": [["机身尺寸", C["dims"]], ["重量", C["weight"]]]},
    ]
    rec.update({
        "name": C["name"], "type": C["type"], "display": C["display"], "chip": C["chip"],
        "camera": f"后置 {C['cameraRear']}；前置 {C['cameraFront']}",
        "battery": C["battery"], "charging": CHARGE_VALUE, "weight": C["weight"],
        "storage": C["storage"], "os": C["os"], "storageOptions": list(C["storageOptions"]),
        "priceCN": C["price"], "priceText": C["price_text"],
        "selling": C["selling"], "bestFor": list(C["bestFor"]), "verified": True,
        "launchMonth": C["launch_month"], "launchDateDisplay": C["date_display"],
        "priceType": "official_launch_msrp", "auditStatus": "verified",
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "source": C["spec_url"], "sourceName": f"三星中国官网 {C['name']} 规格页",
        "specSource": C["spec_url"], "specSourceName": f"三星中国官网 {C['name']} 规格页",
        "specCollectedAt": TODAY, "specFieldCount": sum(len(g["items"]) for g in specs),
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "充电", "reason": CHARGE_REASON, "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "quoteTargetStorage": C["quote"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "priceSource": C["buy_url"], "priceSourceName": "三星中国官网三星商城购买页",
        "announcementSource": CTCC_URL,
        "dataNote": (f"{TODAY} 提档复审：屏幕/处理器/影像/电池/重量/容量组合按三星中国官网规格页与产品页原文逐项核验；"
                     f"日期与建议零售价按中国电信官网 2024-11-07 心系天下 W25 | W25 Flip 发布稿原文核验（联合发布方官方稿，2026-12-30 用户确认），"
                     f"价格与三星商城购买页一致；充电官方各页均未列，登记豁免。8 项已核 + 1 项豁免 = verified。"),
    })
    rec["auditNotes"] = list(rec.get("auditNotes") or []) + [
        f"{TODAY} 提档复审：8 字段官方已核（三星官网规格页/产品页/购买页 + 中国电信官网心系天下 W25|W25 Flip 发布稿日期与建议零售价），充电 1 项豁免",
        f"{TODAY} 档位 verified（¥{C['price']:,} {C['quote']}，official_launch_msrp），可参与排名与推荐",
    ]
    for k in ("blockedReason", "blockedCheckedAt"):
        rec.pop(k, None)

    (DETAIL / f"{C['id']}.json").write_text(
        json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(f"[OK] {C['id']} {C['name']}：verified（8 已核 + 充电豁免），¥{C['price']:,}（{C['quote']}）")


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    for C in CASES:
        promote(data, C)
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
