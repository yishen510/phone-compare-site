#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三星 Z Flip7 / Z Flip7 FE：把「日期 / 价格」从第三方口径升级为三星中国官网发布稿原文（2026-12-28）。

背景：
- 两台机型的三星中国官网规格页与发布稿仍在线，但官网不公布处理器型号与充电功率（两个不可豁免项），
  因此仍无法过审；本轮只把能拿到官方原文的字段补硬，不改动审核档位、不开排名资格。
- 三星中国官网发布稿 https://www.samsung.com.cn/news/product/z-flip7/ （2025-07-09）：
  「发售信息 三星Galaxy Z Flip7将于7月9日23:00…正式开启预约，并于7月25日全渠道正式开售…
   厂商建议零售价7999元起；三星Galaxy Z Flip7 FE提供炫熠黑与炫羽白两种配色，厂商建议零售价6499元。」
- 因此：
  * sam-zflip7：「正式发布/开售日期」由 cross_checked（ZOL 07-22）改为官网已核（07-09 预约 / 07-25 开售）。
  * samsung-galaxy-z-flip7-fe：新增「官方首发起售价」字段并把价格从 price_pending 改为 official_launch_msrp 6499 元；
    「正式发布/开售日期」改为官网已核（与 Z Flip7 同步推出，2025-07-09；开售日期官网未列）。

快照：_huawei_probe/specs/sam/news_zflip7.txt（Edge/CDP 渲染 samsung.com.cn/news/product/z-flip7/）
运行：python scripts/patch_samsung_zflip7_official_20261228.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
SNAP = ROOT / "_huawei_probe" / "specs" / "sam" / "news_zflip7.txt"
TODAY = "2026-12-28"
VERIFIED = "verified_official_page_reviewed"
NEWS_URL = "https://www.samsung.com.cn/news/product/z-flip7/"

FRAGS = [
    "2025年7月9日，三星电子正式发布",
    "三星Galaxy Z Flip7将于7月9日23:00",
    "正式开启预约，并于7月25日全渠道正式开售",
    "厂商建议零售价7999元起",
    "三星Galaxy Z Flip7 FE提供炫熠黑与炫羽白两种配色，厂商建议零售价6499元",
    "三星电子还同步推出了三星Galaxy Z Flip7 FE",
]

text = re.sub(r"\s+", " ", SNAP.read_text(encoding="utf-8", errors="ignore")).strip()
for f in FRAGS:
    if f not in text:
        raise SystemExit(f"[中止] 发布稿片段未命中：{f!r}")

raw = json.loads(DB.read_text(encoding="utf-8"))
records = raw["phones"] if isinstance(raw, dict) and "phones" in raw else raw
by_id = {r["id"]: r for r in records}

# ---------------- 1. sam-zflip7 ----------------
z7 = by_id["sam-zflip7"]
f_date = next((f for f in z7["fieldAudit"] if f.get("field") == "正式发布/开售日期"), None)
if f_date is None:
    raise SystemExit("[中止] sam-zflip7 缺「正式发布/开售日期」字段")
f_date.update({
    "value": "2025年7月9日开启预约，7月25日全渠道开售",
    "valueAtAudit": "2025年7月9日开启预约，7月25日全渠道开售",
    "status": VERIFIED,
    "sourceUrl": NEWS_URL,
    "evidenceText": "「三星Galaxy Z Flip7将于7月9日23:00…正式开启预约，并于7月25日全渠道正式开售。」（三星中国官网发布稿原文）",
    "note": "已核（2026-12-28 三星中国官网发布稿「发售信息」）；原 ZOL 口径 2025年07月22日为第三方参数站日期",
})
z7["launchMonth"] = "2025-07"
z7["launchDateDisplay"] = "2025年7月9日开启预约，7月25日全渠道开售"
z7["auditNotes"].append(
    "2026-12-28 按三星中国官网发布稿（samsung.com.cn/news/product/z-flip7/）将「正式发布/开售日期」升级为官网已核"
    "（2025年7月9日开启预约，7月25日全渠道开售）；处理器型号与充电功率三星中国官网未公布（均不可豁免），"
    "故 key fields 未齐、维持 partial_verified、不参与排名。"
)

# ---------------- 2. samsung-galaxy-z-flip7-fe ----------------
fe = by_id["samsung-galaxy-z-flip7-fe"]
fe["priceCN"] = 6499
fe["priceType"] = "official_launch_msrp"
fe["priceAuditStatus"] = "verified"
fe["priceSource"] = NEWS_URL
fe["priceSourceName"] = "三星中国官网 Galaxy Z Flip7 系列发布稿（同稿公布 Z Flip7 FE 建议零售价）"
fe["priceText"] = "官方建议零售价（2025-07-09 官方发布稿，非当前售价）"
fe["announcementSource"] = NEWS_URL
fe["source"] = NEWS_URL
fe["sourceName"] = "三星中国官网发布稿（字段核验状态见 auditStatus）"
fe["quoteTargetStorage"] = "8GB+256GB"

f_fe_date = next((f for f in fe["fieldAudit"] if f.get("field") == "正式发布/开售日期"), None)
if f_fe_date is None:
    raise SystemExit("[中止] z-flip7-fe 缺「正式发布/开售日期」字段")
f_fe_date.update({
    "value": "2025年7月9日发布（与 Galaxy Z Flip7 同步推出；开售日期官网未列）",
    "valueAtAudit": "2025年7月9日发布（与 Galaxy Z Flip7 同步推出；开售日期官网未列）",
    "status": VERIFIED,
    "sourceUrl": NEWS_URL,
    "evidenceText": "「2025年7月9日，三星电子正式发布…」「三星电子还同步推出了三星Galaxy Z Flip7 FE」（三星中国官网发布稿原文）",
    "note": "已核（2026-12-28 三星中国官网发布稿）；发布稿只写「同步推出」与价格，未单列开售日期",
})

f_price = next((f for f in fe["fieldAudit"] if f.get("field") == "官方首发起售价"), None)
price_field = {
    "field": "官方首发起售价",
    "value": "6499元（8GB+256GB）",
    "valueAtAudit": "6499元（8GB+256GB）",
    "status": VERIFIED,
    "sourceUrl": NEWS_URL,
    "evidenceText": "「三星Galaxy Z Flip7 FE提供炫熠黑与炫羽白两种配色，厂商建议零售价6499元。」（三星中国官网发布稿原文）",
    "note": "已核（2026-12-28 三星中国官网发布稿原文）；2026-12-28 前为 price_pending（价格待核）",
}
if f_price is None:
    fe["fieldAudit"].append(price_field)
else:
    f_price.update(price_field)

fe["launchMonth"] = "2025-07"
fe["launchDateDisplay"] = "2025年7月9日发布（与 Galaxy Z Flip7 同步推出）"
fe["auditNotes"].append(
    "2026-12-28 按三星中国官网发布稿补价与日期：Z Flip7 FE 与 Z Flip7 同步推出（2025年7月9日），"
    "厂商建议零售价 6499 元（8GB+256GB）；价格由 price_pending 改为 official_launch_msrp，"
    "新增「官方首发起售价」字段。处理器型号官网未公布（不可豁免），暂不满足过审门槛。"
)

DB.write_text(json.dumps(raw, ensure_ascii=False, indent=2).replace("\n", "\r\n"), encoding="utf-8", newline="")
print("已写回 data/phones.json：sam-zflip7 日期升级官网已核；samsung-galaxy-z-flip7-fe 补官方价 6499 元 + 官网日期")
