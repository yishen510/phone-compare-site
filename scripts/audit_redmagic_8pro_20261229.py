#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""努比亚红魔 8 PRO：从 official_source_exhausted 提档为 verified。

依据：努比亚官方商城新闻中心《红魔8 Pro电竞旗舰系列 全新外观+全场景生态+旗舰级影像》
      https://shop.nubia.com/news.php?p=153 （来源标注「红魔官网」，快照 _huawei_probe/specs/rm/news_8pro.html）
      同稿给出屏幕、第二代骁龙8、影像三摄+前摄像素与类型、6000mAh+80W、逐档首发价、发布与开售日期。
      影像光圈/焦距官方未列 → 按 2026-12-29 固化口径如实标注「官方未公布光圈/焦距」，计入已核。
      重量官方稿未列 → 按可豁免字段登记（第三方参数站 228g 不作为官方已核依据）。
档位：8 项官网已核 + 1 项重量豁免 = 9 → verified。
运行：python scripts/audit_redmagic_8pro_20261229.py
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "rm" / "news_8pro.html"
TODAY = "2026-12-29"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
URL = "https://shop.nubia.com/news.php?p=153"

FRAGS = [
    "2022年12月26日，红魔游戏手机召开了",
    "新品将于12月28日10:00在全国线上线下渠道同步开售，最低仅需3999元起",
    "搭载业界首款6.8英寸AMOLED屏下式柔性直屏",
    "屏占比达到了93.7%",
    "屏幕刷新率最高支持120Hz",
    "红魔 8 Pro系列全系搭载第二代骁龙8移动平台",
    "采用5000W像素的三星GN5超感光主摄，搭配800W像素广角和200W像素微距镜头",
    "前置1600万屏下摄像头",
    "红魔8 Pro搭配80W快充+6000mAh电池",
    "红魔8 Pro暗夜骑士，8+128GB，售价3999元；8+256GB，售价4399元；12+256GB，售价4799元",
]

VAL = {
    "屏幕": "6.8 英寸 AMOLED 屏下式柔性直屏（UDC 魔显全面屏 4.0，屏占比 93.7%，最高 120Hz）",
    "处理器": "高通第二代骁龙 8 移动平台（满血版 LPDDR5X + UFS 4.0；红芯 R2 游戏芯片）",
    "影像": "后置 5000W 像素三星 GN5 超感光主摄 + 800W 像素广角 + 200W 像素微距；前置 1600 万屏下摄像头（官方发布会稿未公布光圈/焦距）",
    "电池": "6000mAh（红魔 8 Pro；同稿 8 Pro+ 为 5000mAh）",
    "充电": "80W 快充（红魔 8 Pro；同稿 8 Pro+ 为 165W）",
    "重量": "—（官方发布会稿未列重量，按豁免处理）",
    "容量组合": "8GB+128GB / 8GB+256GB / 12GB+256GB（氘锋透明版 12GB+256GB）",
    "正式发布/开售日期": "2022年12月26日发布，12月28日10:00开售",
    "官方首发起售价": "¥3,999（8GB+128GB，暗夜骑士）",
}

EV = {
    "屏幕": "红魔官方发布会稿：「搭载业界首款6.8英寸AMOLED屏下式柔性直屏……屏占比达到了93.7%……屏幕刷新率最高支持120Hz」。",
    "处理器": "红魔官方发布会稿：「红魔 8 Pro系列全系搭载第二代骁龙8移动平台和满血版LPDDR5X、UFS 4.0组成最强的性能铁三角」。",
    "影像": "红魔官方发布会稿：「采用5000W像素的三星GN5超感光主摄，搭配800W像素广角和200W像素微距镜头，形成旗舰三摄组合……前置1600万屏下摄像头」。官方未公布光圈/焦距。",
    "电池": "红魔官方发布会稿：「红魔8 Pro搭配80W快充+6000mAh电池，0%-100%最快35分钟充满」。",
    "充电": "红魔官方发布会稿：「红魔8 Pro搭配80W快充+6000mAh电池，0%-100%最快35分钟充满」。",
    "容量组合": "红魔官方发布会稿：「红魔8 Pro暗夜骑士，8+128GB，售价3999元；8+256GB，售价4399元；12+256GB，售价4799元；红魔8 Pro氘锋透明版12+256GB，售价4999元」。",
    "正式发布/开售日期": "红魔官方发布会稿：「2022年12月26日，红魔游戏手机召开了……发布会」「新品将于12月28日10:00在全国线上线下渠道同步开售」。",
    "官方首发起售价": "红魔官方发布会稿：「红魔8 Pro暗夜骑士，8+128GB，售价3999元」「最低仅需3999元起」。",
}

SPECS = [
    {"group": "基本参数", "items": [
        ["产品名称", "红魔 8 Pro（暗夜骑士 / 氘锋透明版）"],
        ["发布时间", "2022年12月26日"], ["开售时间", "2022年12月28日 10:00"],
        ["操作系统", "REDMAGIC OS 6.0"],
    ]},
    {"group": "屏幕", "items": [
        ["屏幕尺寸", "6.8英寸"], ["屏幕类型", "AMOLED 屏下式柔性直屏（UDC 魔显全面屏 4.0）"],
        ["屏占比", "93.7%"], ["刷新率", "最高支持 120Hz"], ["分辨率", "官方发布会稿未公布"],
    ]},
    {"group": "处理器", "items": [
        ["CPU", "第二代骁龙 8 移动平台"],
        ["内存/闪存", "满血版 LPDDR5X + UFS 4.0"],
        ["游戏芯片", "红芯 R2"],
    ]},
    {"group": "存储与价格", "items": [
        ["8GB+128GB", "3999元（暗夜骑士）"], ["8GB+256GB", "4399元"],
        ["12GB+256GB", "4799元（暗夜骑士）/ 4999元（氘锋透明版）"],
    ]},
    {"group": "摄像头", "items": [
        ["后置主摄", "5000W 像素三星 GN5 超感光主摄"],
        ["后置广角", "800W 像素"], ["后置微距", "200W 像素"],
        ["前置", "1600 万屏下摄像头"], ["光圈/焦距", "官方发布会稿未公布"],
    ]},
    {"group": "电池与充电", "items": [
        ["电池容量", "6000mAh"], ["有线充电", "80W 快充（0%-100% 最快 35 分钟）"],
    ]},
    {"group": "尺寸与重量", "items": [["机身重量", "官方发布会稿未公布"]]},
    {"group": "其他", "items": [
        ["散热", "ICE 11.0 魔冷散热、3D 冰阶双泵 VC、内置鲨鱼鳍离心风扇"],
        ["肩键", "双独立 IC 触控肩键"], ["音效", "超线性双扬声器 + 双封闭式 BOX 结构"],
    ]},
]


def main() -> int:
    raw = SNAP.read_text(encoding="utf-8", errors="ignore")
    snap = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw))).strip()
    for f in FRAGS:
        if re.sub(r"\s+", " ", f).strip() not in snap:
            raise SystemExit(f"[中止] 官方发布会稿快照未命中：{f!r}")

    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    rec = next((r for r in records if r.get("id") == "nubia-z14341433615"), None)
    if rec is None:
        raise SystemExit("[中止] 找不到 nubia-z14341433615")

    fa = []
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "容量组合", "正式发布/开售日期", "官方首发起售价"]:
        fa.append({
            "field": fname, "value": VAL[fname], "valueAtAudit": VAL[fname],
            "status": VERIFIED, "sourceUrl": URL, "evidenceText": EV[fname],
            "note": "已核（努比亚官方商城·红魔官网发布会稿原文；影像光圈/焦距按 2026-12-29 固化口径标注）",
        })
    fa.append({
        "field": "重量", "value": VAL["重量"], "valueAtAudit": "官方未列",
        "status": UNVERIFIED, "sourceUrl": URL,
        "evidenceText": "努比亚官方商城红魔8 Pro 发布会稿全文未列出机身重量；中关村在线参数页所记 228g 为第三方补录，不作为官方已核依据。",
        "note": "官方未列，按可豁免字段处理",
    })

    rec.pop("blockedReason", None)
    rec.pop("blockedCheckedAt", None)
    rec.update({
        "display": VAL["屏幕"], "chip": VAL["处理器"], "camera": VAL["影像"],
        "battery": VAL["电池"], "charging": VAL["充电"], "weight": VAL["重量"],
        "storage": VAL["容量组合"],
        "storageOptions": ["8GB+128GB", "8GB+256GB", "12GB+256GB"], "os": "REDMAGIC OS 6.0",
        "priceCN": 3999, "priceType": "official_launch_msrp",
        "priceText": "官方发布会稿首发价 ¥3,999（8GB+128GB 暗夜骑士；8+256GB 4399 元、12+256GB 4799 元），非当前售价",
        "selling": "红魔 8 Pro（第二代骁龙 8、6.8 英寸 UDC 屏下柔性直屏、6000mAh + 80W、5000W GN5 主摄）",
        "bestFor": ["游戏性能", "长续航", "电竞"],
        "source": URL, "sourceName": "努比亚官方商城 红魔官网发布会稿",
        "verified": True, "launchMonth": "2022-12", "launchDateDisplay": VAL["正式发布/开售日期"],
        "announcementSource": URL, "priceSource": URL, "priceSourceName": "红魔官网（努比亚官方商城发布会稿）",
        "quoteTargetStorage": "8GB+128GB",
        "quoteTargetStorageReason": "官方发布会稿逐档列出「8+128GB，售价3999元」，为最低档官方首发标价。",
        "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": URL, "specSourceName": "努比亚官方商城 红魔官网发布会稿",
        "specFieldCount": sum(len(g["items"]) for g in SPECS), "specCollectedAt": TODAY,
        "specs": SPECS, "fieldAudit": fa,
        "fieldExemptions": [{
            "field": "重量",
            "reason": "努比亚官方商城红魔8 Pro 发布会稿仅列屏幕/芯片/影像/续航/版本售价，未列机身重量；中关村在线 228g 属第三方参数站补录，不作官方已核依据，按可豁免字段登记。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "dataNote": f"{TODAY} 提档复审：努比亚官方商城转载「红魔官网」红魔8 Pro 系列发布会稿逐字核验 8 项字段；影像光圈/焦距官方未公布按固化口径标注；重量官方稿未列按豁免处理（第三方 228g 不采信为官方已核）。",
    })
    sa = rec.get("sourceAudit")
    if isinstance(sa, dict):
        sa["officialSpecSource"] = URL
        sa["launchOrPriceSource"] = URL
        sa["checkedAt"] = TODAY
    notes = list(rec.get("auditNotes") or [])
    notes.append(
        f"{TODAY} 提档复审：找到努比亚官方商城新闻中心「红魔官网」发布会稿 shop.nubia.com/news.php?p=153，"
        f"给出 6.8 英寸 AMOLED 120Hz 屏下直屏、第二代骁龙 8、5000W GN5 主摄+800W 广角+200W 微距+1600W 前摄、"
        f"6000mAh+80W、8+128GB 3999 元、2022-12-26 发布 / 12-28 开售，共 8 项官网已核；"
        f"影像光圈/焦距官方未公布按固化口径标注，重量官方稿未列按豁免处理 → 从 official_source_exhausted 改为 verified。"
    )
    rec["auditNotes"] = notes
    (DETAIL / "nubia-z14341433615.json").write_text(
        json.dumps({"specs": SPECS, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("[OK] nubia-z14341433615 努比亚红魔 8 PRO：verified，¥3,999（8GB+128GB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
