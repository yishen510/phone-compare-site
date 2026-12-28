#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""荣耀 Magic3 Pro：从 official_source_exhausted 提档为 verified（2026-12-28）。

依据：
  A. 荣耀官网规格参数页 https://www.honor.com/cn/phones/honor-magic3-pro-series/spec/
     （渲染后默认页签为「荣耀Magic3 Pro」：骁龙888 Plus / 6.76" 2772×1344 120Hz /
      5000万广角 f/1.9 + 6400万黑白 f/1.8 + 6400万潜望 f/3.5 OIS + 1300万超广角 f/2.2 /
      前置 1300万 f/2.4 + 3D深感 / 4600mAh / 66W有线 + 50W无线 / 213g玻璃 212g素皮）
     快照：_huawei_probe/specs/hn_magic3proseries.txt
  B. 荣耀官网新闻《荣耀Magic3系列发布，售价4599元起》 https://www.honor.com/cn/news/magic/
     「荣耀Magic3 Pro 8GB+256GB版售价5999元，12GB+512GB版售价6799元」
     「8月12日22:00 开启预售，8月20日10点08分 全平台开售」
     快照：_huawei_probe/specs/honor_news_magic.txt

档位：九字段全部官网已核 → verified（无豁免、无媒体价）。
运行：python scripts/audit_honor_magic3pro_20261228.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SPEC_SNAP = ROOT / "_huawei_probe" / "specs" / "hn_magic3proseries.txt"
NEWS_SNAP = ROOT / "_huawei_probe" / "specs" / "honor_news_magic.txt"
TODAY = "2026-12-28"
VERIFIED = "verified_official_page_reviewed"
SPEC_URL = "https://www.honor.com/cn/phones/honor-magic3-pro-series/spec/"
NEWS_URL = "https://www.honor.com/cn/news/magic/"

spec_txt = re.sub(r"\s+", " ", SPEC_SNAP.read_text(encoding="utf-8", errors="ignore")).strip()
news_txt = re.sub(r"\s+", " ", NEWS_SNAP.read_text(encoding="utf-8", errors="ignore")).strip()

FRAG = {
    "屏幕": (spec_txt, ["6.76英寸", "FHD+ 2772 × 1344 像素", "OLED，最高支持120Hz刷新率"]),
    "处理器": (spec_txt, ["骁龙888 Plus", "Adreno 660"]),
    "影像": (spec_txt, [
        "5000万像素广角摄像头(f/1.9光圈) + 6400万像素黑白摄像头(f/1.8光圈) +6400万像素潜望式长焦摄像头(f/3.5光圈，OIS光学防抖) +1300万像素超广角摄像头(f/2.2光圈)",
        "1300万像素广角摄像头（f/2.4光圈）+ 3D深感摄像头",
    ]),
    "电池": (spec_txt, ["4600mAh（典型值）"]),
    "充电": (spec_txt, ["最大支持66W有线超级快充", "支持50W无线超级快充"]),
    "重量": (spec_txt, ["玻璃版：约213克（含电池）", "素皮版：约212克（含电池）"]),
    "容量组合": (spec_txt, ["全网通版 8GB+256GB", "全网通版 12GB+512GB", "全网通版 12GB+256GB"]),
    "正式发布/开售日期": (news_txt, ["8月12日22:00", "8月20日10点08分"]),
    "官方首发起售价": (news_txt, ["荣耀Magic3 Pro 8GB+256GB版售价5999元"]),
}

for k, (hay, arr) in FRAG.items():
    for f in arr:
        if re.sub(r"\s+", " ", f).strip() not in hay:
            raise SystemExit(f"[中止] {k} 片段未命中：{f!r}")

VAL = {
    "屏幕": "6.76 英寸 OLED · 2772×1344 · 最高 120Hz",
    "处理器": "高通骁龙 888 Plus",
    "影像": "后置 5000 万像素广角（f/1.9）+ 6400 万像素黑白（f/1.8）+ 6400 万像素潜望式长焦（f/3.5，OIS 光学防抖）+ 1300 万像素超广角（f/2.2）；前置 1300 万像素广角（f/2.4）+ 3D 深感摄像头",
    "电池": "4600mAh（典型值）",
    "充电": "66W 有线超级快充 + 50W 无线超级快充",
    "重量": "约 213g（玻璃版）/ 约 212g（素皮版）",
    "容量组合": "8GB+256GB / 12GB+256GB / 12GB+512GB",
    "正式发布/开售日期": "2021年8月12日发布，8月20日10:08开售",
    "官方首发起售价": "¥5,999（8GB+256GB）",
}
EV = {
    "屏幕": "规格页「屏幕」：屏幕尺寸 6.76英寸；屏幕分辨率 FHD+ 2772 × 1344 像素；屏幕类型 OLED，最高支持120Hz刷新率。",
    "处理器": "规格页「处理器」：CPU型号 骁龙888 Plus；CPU核数 八核；GPU Adreno 660。",
    "影像": "规格页「后置摄像头」：5000万像素广角摄像头(f/1.9光圈) + 6400万像素黑白摄像头(f/1.8光圈) +6400万像素潜望式长焦摄像头(f/3.5光圈，OIS光学防抖) +1300万像素超广角摄像头(f/2.2光圈)；"
            "「前置摄像头」：1300万像素广角摄像头（f/2.4光圈）+ 3D深感摄像头。",
    "电池": "规格页「电池」：电池容量 4600mAh（典型值）；备注：电池额定容量为 4500mAh。",
    "充电": "规格页「充电」：最大支持66W有线超级快充，需搭配原装超级快充充电器使用；支持50W无线超级快充，支持无线反向充电。",
    "重量": "规格页「尺寸与重量」：重量 玻璃版约213克（含电池）；素皮版约212克（含电池）。",
    "容量组合": "规格页「存储」：全网通版 8GB+256GB / 12GB+256GB / 12GB+512GB（另有移动全网通版 8GB+256GB）。",
    "正式发布/开售日期": "荣耀官网新闻（2021年8月12日）：8月12日22:00 正式开启预售，8月20日10点08分 全平台开售。",
    "官方首发起售价": "荣耀官网新闻：荣耀Magic3 Pro 8GB+256GB版售价5999元，12GB+512GB版售价6799元。",
}


def detail_specs() -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", "荣耀 Magic3 Pro"],
            ["发布时间", "2021年8月12日"],
            ["开售时间", "2021年8月20日 10:08"],
            ["操作系统", "Magic UI 5.0（基于 Android 11）"],
            ["机身颜色", "晨晖金 / 亮黑色 / 釉白色"],
        ]},
        {"group": "尺寸与重量", "items": [
            ["长度", "162.8mm"], ["宽度", "74.9mm"],
            ["厚度", "玻璃版 8.99mm / 素皮版 9.5mm"],
            ["重量", "玻璃版约 213g（含电池）/ 素皮版约 212g（含电池）"],
        ]},
        {"group": "屏幕", "items": [
            ["屏幕尺寸", "6.76 英寸"],
            ["屏幕分辨率", "FHD+ 2772 × 1344 像素"],
            ["屏幕类型", "OLED，最高支持 120Hz 刷新率"],
            ["屏幕色彩", "真 10.7 亿色，DCI-P3 广色域"],
            ["屏幕像素密度", "456 PPI"],
            ["屏幕触控", "多点触控，最多支持 10 点触控"],
        ]},
        {"group": "处理器", "items": [
            ["CPU 型号", "骁龙 888 Plus"],
            ["CPU 核数", "八核"],
            ["CPU 主频", "1×Cortex-X1 3.0GHz + 3×Cortex-A78 2.42GHz + 4×Cortex-A55 1.8GHz"],
            ["GPU", "Adreno 660"],
        ]},
        {"group": "存储", "items": [
            ["容量组合", "8GB+256GB / 12GB+256GB / 12GB+512GB（另有移动全网通版 8GB+256GB）"],
        ]},
        {"group": "后置摄像头", "items": [
            ["后置摄像头", "5000 万像素广角（f/1.9 光圈）+ 6400 万像素黑白（f/1.8 光圈）+ 6400 万像素潜望式长焦（f/3.5 光圈，OIS 光学防抖）+ 1300 万像素超广角（f/2.2 光圈）"],
            ["变焦模式", "3.5 倍光学变焦、10 倍混合变焦、100 倍数字变焦"],
            ["视频拍摄", "最大支持 4K（3840×2160）视频录制"],
        ]},
        {"group": "前置摄像头", "items": [
            ["前置摄像头", "1300 万像素广角（f/2.4 光圈）+ 3D 深感摄像头"],
            ["人脸识别", "支持 3D 人脸识别"],
        ]},
        {"group": "电池与充电", "items": [
            ["电池容量", "4600mAh（典型值）；额定容量 4500mAh"],
            ["有线充电", "最大支持 66W 有线超级快充"],
            ["无线充电", "支持 50W 无线超级快充，支持无线反向充电"],
        ]},
        {"group": "防护与其他", "items": [
            ["防尘抗水", "支持防尘抗水（IP68）"],
            ["指纹识别", "屏内指纹"],
            ["NFC / 红外", "支持 NFC；支持红外遥控"],
        ]},
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    rec = next((r for r in records if r.get("id") == "honor-magic3-pro"), None)
    if rec is None:
        raise SystemExit("[中止] 找不到 honor-magic3-pro")

    fa = []
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
        fa.append({
            "field": fname, "value": VAL[fname], "valueAtAudit": VAL[fname], "status": VERIFIED,
            "sourceUrl": SPEC_URL, "evidenceText": EV[fname],
            "note": "已核（荣耀官网 荣耀Magic3 Pro 规格参数页原文；快照逐片段校验）",
        })
    for fname in ["正式发布/开售日期", "官方首发起售价"]:
        fa.append({
            "field": fname, "value": VAL[fname], "valueAtAudit": VAL[fname], "status": VERIFIED,
            "sourceUrl": NEWS_URL, "evidenceText": EV[fname],
            "note": "已核（荣耀官网新闻《荣耀Magic3系列发布，售价4599元起》原文）",
        })

    specs = detail_specs()
    rec.pop("blockedReason", None)
    rec.pop("blockedCheckedAt", None)
    rec.update({
        "display": VAL["屏幕"], "chip": VAL["处理器"], "camera": VAL["影像"],
        "battery": VAL["电池"], "charging": VAL["充电"], "weight": VAL["重量"],
        "storage": VAL["容量组合"], "storageOptions": ["8GB+256GB", "12GB+256GB", "12GB+512GB"],
        "os": "Magic UI 5.0（Based on Android 11）",
        "priceCN": 5999, "priceType": "official_launch_msrp",
        "priceText": "官方首发起售价（8GB+256GB 5999 元；12GB+512GB 6799 元），非当前售价",
        "selling": "荣耀 Magic3 Pro（骁龙888 Plus、6.76英寸120Hz曲面屏、多主摄计算摄影、66W有线+50W无线）",
        "bestFor": ["拍照视频", "日常全能", "大屏办公"],
        "source": SPEC_URL, "sourceName": "荣耀官网 荣耀Magic3 Pro 规格参数页",
        "verified": True, "launchMonth": "2021-08",
        "launchDateDisplay": VAL["正式发布/开售日期"],
        "announcementSource": NEWS_URL,
        "priceSource": NEWS_URL,
        "priceSourceName": "荣耀官网新闻《荣耀Magic3系列发布，售价4599元起》",
        "quoteTargetStorage": "8GB+256GB",
        "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": SPEC_URL, "specSourceName": "荣耀官网 荣耀Magic3 Pro 规格参数页",
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa, "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "dataNote": f"{TODAY} 官网转人工终审：九字段全部按荣耀官网原文核验（规格页 + 系列发布稿），无豁免、无媒体价。",
    })
    sa = rec.get("sourceAudit")
    if isinstance(sa, dict):
        sa["officialSpecSource"] = SPEC_URL
        sa["launchOrPriceSource"] = NEWS_URL
        sa["checkedAt"] = TODAY
    notes = list(rec.get("auditNotes") or [])
    notes.append(
        f"{TODAY} 提档复审：荣耀官网仍在线「荣耀Magic3 Pro」规格页（系列规格页默认页签）+ 官网新闻稿《荣耀Magic3系列发布，售价4599元起》，"
        f"九字段（屏幕/处理器/影像含光圈/电池/充电/重量/容量/日期/价 5999 元 8+256）官网原文齐全，"
        f"从 official_source_exhausted 改为 verified。"
    )
    rec["auditNotes"] = notes
    (DETAIL / "honor-magic3-pro.json").write_text(
        json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("[OK] honor-magic3-pro 荣耀 Magic3 Pro：verified，¥5,999（8GB+256GB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
