#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三星存量未过审：三星 W26 提档为 verified（2026-12-29）。

背景：2026-12-27 批次已把 W26 的 6 项硬件 + 官方商城价核到（7 项已核），
但缺官方上市日期 → 需同时豁免「充电」「日期」两项，7 项已核+2 项豁免被页面准入栅栏
（已核+媒体价 ≥ 8）挡下，当时保持待审。

本轮新证据：三星中国官网支持站「心系天下三星 W26 预约开启」官方预购页
https://support-cn.samsung.com.cn/campaign/event/psg/2025/preorder/w26/index.html
写明「预约时间：2025年10月11日17:00~2025年10月16日24:00」「取机时间：2025年10月17日起」
「10月17日正式上市后」→ 日期可核（官方页面）。
→ 8 项已核（屏幕/处理器/影像/电池/重量/容量组合/日期/官方价）+ 1 项充电豁免 = verified。

快照：_huawei_probe/specs/sam/sam_w26_spec.txt、sam_w26_overview.txt、buy_w26.txt、sam_w26_preorder.txt
运行：python scripts/audit_samsung_w26_20261229.py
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
TODAY = "2026-12-29"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / f"{key}.txt"
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[key] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[key]


def check(label: str, snaps: list[str], frags: list[str]) -> str:
    for f in frags:
        nf = re.sub(r"\s+", " ", f).strip()
        if not any(nf in load(k) for k in snaps):
            raise SystemExit(f"[中止] {label} 片段未命中：{f!r}")
    return "；".join(frags) + "（三星中国官网原文摘录）"


SPEC_URL = "https://www.samsung.com.cn/smartphones/samsung-w26/specs/"
OV_URL = "https://www.samsung.com.cn/smartphones/samsung-w26/"
BUY_URL = "https://www.samsung.com.cn/smartphones/samsung-w26/buy/"
PREORDER_URL = "https://support-cn.samsung.com.cn/campaign/event/psg/2025/preorder/w26/index.html"

C = dict(
    id="samsung-w26", name="三星 W26",
    display="主屏 8.0 英寸（直角）2184 × 1968 + 外屏 6.5 英寸（直角）2520 × 1080 · 第二代动态 AMOLED · 最高 120Hz",
    chip="骁龙8至尊版移动平台（for Galaxy，八核，CPU 主频 4.47GHz / 3.5GHz）",
    cameraRear="2 亿像素（F1.7）+ 1200 万像素（F2.2）+ 1000 万像素（F2.4，3 倍光学变焦）",
    cameraFront="1000 万像素（F2.2）+ 外屏前置 1000 万像素（F2.2）",
    battery="4400mAh（典型值）/ 4272mAh（额定容量，最小）",
    charging="官方未列（三星中国规格页与概述页均不含充电功率）",
    weight="215g",
    storage="16GB+512GB / 16GB+1TB",
    storageOptions=["16GB+512GB", "16GB+1TB"],
    os="One UI 8",
    dims="折叠 158.4 × 72.8 × 8.9mm / 展开 158.4 × 143.2 × 4.2mm",
    price=16999, quote="16GB+512GB",
    price_text="官方建议零售价（16GB+512GB ¥16,999；16GB+1TB ¥18,999），非当前售价",
    date_value="2025年10月11日17:00 开启预约，10月17日正式上市（三星官方预购页原文）",
    date_display="2025年10月11日发布并开启预约，10月17日正式开售",
    date_reason=(
        "三星中国官网规格页/概述页不含上市日期字段；上市日期按三星中国官网支持站「心系天下三星 W26 预约开启」"
        "官方预购页原文核验（预约 2025年10月11日17:00~10月16日24:00，10月17日正式上市/取机）。"
    ),
    charge_reason="三星中国官网 W26 规格页与概述页均不公布有线/无线充电功率（无「充电/快充」条目），该数值无法由厂商页面确认，按可豁免字段登记。",
    selling="心系天下 W26（骁龙8至尊版 for Galaxy、2亿像素主摄、4400mAh、215g 轻薄折叠）",
    bestFor=["大屏办公", "拍照视频", "商务旗舰"],
    frags={
        "屏幕": (["sam_w26_spec"], ["尺寸 8.0英寸(直角)/8.0英寸(圆角)", "分辨率 2184 x 1968 (QXGA+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz", "尺寸 (外屏) 6.5英寸(直角)/6.5英寸(圆角)", "分辨率 (外屏) 2520 x 1080 (FHD+)"]),
        "处理器": (["sam_w26_overview"], ["三星 W26搭载骁龙8至尊版移动平台（for Galaxy）"]),
        "影像": (["sam_w26_spec"], ["后置摄像头 - 分辨率 (多重) 2亿像素+1200万像素+1000万像素", "后置摄像头 - 光圈 (多重) F1.7 , F2.2 , F2.4", "前置摄像头 - 分辨率 1000万像素", "外部前置自拍摄像头 - 分辨率 1000万像素"]),
        "电池": (["sam_w26_spec"], ["电池容量 (mAh, 典型值) 4400", "额定容量（最小）为4272毫安时"]),
        "重量": (["sam_w26_spec"], ["重量 (g) 215"]),
        "容量组合": (["sam_w26_spec"], ["三星 W26（ 16GB+1TB）", "三星 W26（ 16GB+512GB）"]),
        "日期": (["sam_w26_preorder"], ["2025年10月11日17:00~2025年10月16日24:00", "取机时间：2025年10月17日起", "10月17日正式上市后"]),
        "价格": (["buy_w26"], ["512GB | 16GB", "1TB | 16GB", "¥16,999.00", "¥18,999.00"]),
    },
)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {r.get("id"): i for i, r in enumerate(data)}
    if C["id"] not in idx:
        raise SystemExit(f"[中止] 库里找不到 {C['id']}")
    rec = data[idx[C["id"]]]

    fa: list[dict] = []
    for fname in ["屏幕", "处理器", "影像", "电池", "重量", "容量组合"]:
        url = OV_URL if fname == "处理器" else SPEC_URL
        val = {
            "屏幕": C["display"], "处理器": C["chip"],
            "影像": f"后置 {C['cameraRear']}；前置 {C['cameraFront']}",
            "电池": C["battery"], "重量": C["weight"], "容量组合": C["storage"],
        }[fname]
        snaps, frags = C["frags"][fname]
        ev = check(C["id"] + " " + fname, snaps, frags)
        fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                   "sourceUrl": url, "evidenceText": ev,
                   "note": "已核（三星中国官网原文；快照落盘逐片段校验）"})

    fa.append({"field": "充电", "value": C["charging"], "valueAtAudit": "官方未列",
               "status": UNVERIFIED, "sourceUrl": SPEC_URL,
               "evidenceText": "三星中国官网规格页与概述页均无「充电/快充」条目，仅标注电池容量。",
               "note": "官方未列，按可豁免字段处理"})

    ev_date = check(C["id"] + " 日期", *C["frags"]["日期"])
    fa.append({"field": "正式发布/开售日期", "value": C["date_value"], "valueAtAudit": C["date_value"],
               "status": VERIFIED, "sourceUrl": PREORDER_URL, "evidenceText": ev_date,
               "note": "已核（三星中国官网支持站「心系天下三星 W26 预约开启」官方预购页原文）"})

    ev_price = check(C["id"] + " 价格", *C["frags"]["价格"])
    fa.append({"field": "官方首发起售价", "value": f"¥{C['price']:,}（{C['quote']}）",
               "valueAtAudit": f"¥{C['price']:,}（{C['quote']}）", "status": VERIFIED,
               "sourceUrl": BUY_URL,
               "evidenceText": "三星商城购买页（samsung.com.cn）：" + "；".join(C["frags"]["价格"][1]) + "（三星中国官网原文摘录）",
               "note": "已核（三星中国官网商城购买页在售价，与发布会建议零售价一致）"})

    price_short = f"¥{C['price']:,}（{C['quote']}，官方商城价）"
    specs = [
        {"group": "基本参数", "items": [
            ["产品名称", C["name"]], ["操作系统", C["os"]],
            ["首发参考价", price_short], ["发布/开售", C["date_display"]],
        ]},
        {"group": "屏幕", "items": [["屏幕", C["display"]]]},
        {"group": "性能与存储", "items": [["处理器", C["chip"]], ["容量组合", C["storage"]]]},
        {"group": "影像", "items": [["后置摄像头", C["cameraRear"]], ["前置摄像头", C["cameraFront"]]]},
        {"group": "电池与充电", "items": [["电池", C["battery"]], ["充电", C["charging"]]]},
        {"group": "尺寸与重量", "items": [["机身尺寸", C["dims"]], ["重量", C["weight"]]]},
    ]
    rec.update({
        "name": C["name"], "type": "折叠屏旗舰", "display": C["display"], "chip": C["chip"],
        "camera": f"后置 {C['cameraRear']}；前置 {C['cameraFront']}",
        "battery": C["battery"], "charging": C["charging"], "weight": C["weight"],
        "storage": C["storage"], "os": C["os"], "storageOptions": list(C["storageOptions"]),
        "priceCN": C["price"], "priceText": C["price_text"],
        "selling": C["selling"], "bestFor": list(C["bestFor"]), "verified": True,
        "launchMonth": "2025-10", "launchDateDisplay": C["date_display"],
        "priceType": "official_launch_msrp", "auditStatus": "verified",
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "source": SPEC_URL, "sourceName": "三星中国官网 三星 W26 规格页",
        "specSource": SPEC_URL, "specSourceName": "三星中国官网 三星 W26 规格页",
        "specCollectedAt": TODAY, "specFieldCount": sum(len(g["items"]) for g in specs),
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [{"field": "充电", "reason": C["charge_reason"], "decidedAt": TODAY, "decidedBy": "审计"}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "quoteTargetStorage": C["quote"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "priceSource": BUY_URL, "priceSourceName": "三星中国官网三星商城购买页（在售价）",
        "announcementSource": PREORDER_URL,
        "dataNote": (f"{TODAY} 三星存量转官方终审：屏幕/处理器/影像/电池/重量/容量组合按三星中国官网规格页、概述页与商城购买页原文逐项核验；"
                     f"上市日期按三星中国官网支持站「心系天下三星 W26 预约开启」官方预购页原文核验；"
                     f"价格为官网商城在售价（与发布会建议零售价一致）；充电官网不列，登记豁免。"),
    })
    rec["auditNotes"] = list(rec.get("auditNotes") or []) + [
        f"{TODAY} 三星存量补核：日期按三星中国官网支持站 W26 预约页原文核验（2025年10月11日17:00 预约，10月17日正式上市）",
        f"{TODAY} 档位 verified（屏幕/处理器/影像/电池/重量/容量组合/日期/官方价 8 项已核 + 充电 1 项豁免），可参与排名与推荐",
    ]
    for k in ("blockedReason", "blockedCheckedAt"):
        rec.pop(k, None)

    (DETAIL / f"{C['id']}.json").write_text(
        json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print(f"[OK] {C['id']} {C['name']}：verified，¥{C['price']:,}（{C['quote']}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
