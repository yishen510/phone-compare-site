#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把剩余「待审」记录统一归档为官方来源已耗尽终态（2026-12-28）。

背景：待审 97 台已逐台核实（见 reports/2026-12-28_pending_blockers.md），
按现行口径（官网原文可引用、处理器/影像光学参数不可豁免）无一台可完成必需字段。
本脚本只做状态归档，不改任何字段证据、不开资格：
  - auditStatus -> official_source_exhausted
  - 新增 blockedReason / blockedCheckedAt
  - auditNotes 追加一条带日期的归档说明
  - eligibleForRanking / eligibleForRecommendation 强制 False
运行：python scripts/mark_official_source_exhausted_20261228.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-28"

REASON = {
    "Huawei": "官方规格页/新闻稿不披露处理器型号（处理器不可豁免）；旧款规格页现多跳通用壳，2026-12-28 复测无「麒麟/处理器」原文",
    "Samsung": "中国官网规格页不写处理器型号；S23/S25 新闻稿有芯片但规格页已下线，其余规格页多已下线；Z Flip7/Flip7 FE/S22 系规格页在但无处理器",
    "realme": "官网产品/规格页已下线（realme.com/cn/* 404）",
    "OPPO": "官网产品页 404、sitemap 无条目；A6 Max 支持文章为图片、A6l 无条目、A3i 缺影像光学参数/屏幕分辨率/重量",
    "OnePlus": "oneplus.com/cn 规格页已下线；支持页有参数但影像无光圈",
    "vivo": "/vivo/<slug>/param 渲染后只剩导航壳（产品页已下线）",
    "Honor": "honor.com/cn 产品页 404（magic3-pro）",
    "Xiaomi": "mi.com/prod/xiaomi-mix-flip/specs 渲染仅进网许可壳，无逐字段参数",
    "NIO": "官网无对应产品参数页（nio.com 未列入官方域名白名单）",
    "Maimang": "官方无参数页",
    "ZTE": "zte.com.cn 产品页 404/跳 404 页",
    "Coolpad": "官方无参数页（coolpad.com 未列入官方域名白名单）",
    "Polestar": "官方无参数页（polestar.com 未列入官方域名白名单）",
    "ASUS": "rog.asus.com.cn 无 Zenfone 11 Ultra 页面（404）；www.asus.com.cn 302 到 w3 首页",
}
NUBIA_DEFAULT = "海外官方规格页(redmagic.gg)无该型号或与国行不符；国行参数只在商城长图（不可引用）；国行文字参数页无该 pid"
NUBIA = {
    "redmagic-10p": "国行 10 Pro 为 6500mAh+80W，海外 redmagic-10-pro 页写 7050mAh+100W（实为国行 10 Pro+ 规格），不可当国行值；国行参数页 detail/1961/* 返回商品不存在",
    "nubia-11-air": "国行 120W 快充，海外 redmagic-11-air 页写 80W；国行文字参数页不存在（detail/2086/3115 商品不存在）",
    "nubia-11pro": "红魔 11 Pro+（Plus）海外无独立规格页（redmagic-11-pro-plus 为落地页）；国行文字参数页无",
    "nubia-11s-pro": "红魔 11S Pro+ 国行 Plus 版；海外 redmagic-11s-pro-plus 为落地页；国行文字参数页无",
    "nubia-redmagic12-proplus": "红魔 12 Pro+ 海外 redmagic-12-pro-plus 404；国行文字参数页 detail/2178/3332 商品不存在",
    "nubia-10s-pro": "红魔 10S Pro+ 海外 redmagic-10s-pro-plus 为落地页；国行文字参数页无",
    "nubia-9s-pro": "红魔 9S Pro+ 海外 404；国行文字参数页只有 9S Pro 表（1896/2646），不含 Plus 规格",
    "nubia-9-pro": "红魔 9 Pro+ 大黄蜂限定典藏版：官方文字参数页只有 9 Pro 表（1858 系），无限定版单独参数/价格",
    "nubia-z14651464807": "努比亚 Z50 Ultra：无官方文字参数页（商城页/长图体系）",
    "nubia-z19611960082": "努比亚 Z60 Ultra：无官方文字参数页（商城页/长图体系）",
    "nubia-z14341433615": "红魔 8 Pro：海外 redmagic-8-pro 非规格页（落地页）；国行文字参数页不存在",
    "nubia-navix-ultra": "努比亚 NaviX Ultra：官方参数仅长图，文字参数页不存在",
    "nubia-z60s-pro": "努比亚 Z60S Pro：官方参数仅长图，文字参数页不存在",
    "nubia-1994765": "努比亚小牛：官方参数仅长图，文字参数页不存在",
}


def blocked_reason(rec: dict) -> str:
    rid = rec.get("id") or ""
    if rid in NUBIA:
        return NUBIA[rid]
    brand = rec.get("brand")
    if brand == "nubia":
        return NUBIA_DEFAULT
    return REASON.get(brand, "官方无可用参数页")


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    n = 0
    for rec in records:
        if rec.get("auditStatus") in ("verified", "verified_press_price"):
            continue
        prior = rec.get("auditStatus")
        rec["auditStatus"] = "official_source_exhausted"
        rec["blockedReason"] = blocked_reason(rec)
        rec["blockedCheckedAt"] = TODAY
        rec["eligibleForRanking"] = False
        rec["eligibleForRecommendation"] = False
        notes = list(rec.get("auditNotes") or [])
        extra = f"（归档前状态 {prior}）" if prior else ""
        notes.append(
            f"{TODAY} 复核归档：官网可引用来源已耗尽，无法完成必需字段（处理器/影像光学参数不可豁免）{extra}；"
            f"原因：{rec['blockedReason']}；状态置为 official_source_exhausted，不参与排名与推荐。"
        )
        rec["auditNotes"] = notes
        n += 1
    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print(f"已归档 {n} 条为 official_source_exhausted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
