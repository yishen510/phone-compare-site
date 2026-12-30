#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第三十六批：三星 W27 从归档提档为 verified（2026-12-30）。

依据 2026-12-30 用户拍板：认可中国电信（心系天下 W 系联合发布方）官方发布稿作为官方来源，
`chinatelecom.com.cn` 已加入 OFFICIAL_HOSTS（仅限心系天下 W 系，不入其他品牌）。
- 屏幕/处理器/影像/电池/重量/容量组合：三星中国官网 https://www.samsung.com.cn/smartphones/samsung-w27/specs/
  （渲染快照 sam_w27_spec.txt）与产品页 https://www.samsung.com.cn/smartphones/samsung-w27/（sam_w27_overview.txt）；
- 充电：中国电信官网发布稿《超高端智能手机心系天下三星W27正式发布》原文「支持45W有线加速充电」；
- 日期：中国电信官网同稿「10月29日…正式发布」「11月13日全渠道正式开售」（稿头日期 2026-10-29）；
- 价格：三星中国官网三星商城购买页 https://www.samsung.com.cn/smartphones/samsung-w27/buy/
  （渲染快照 buy_w27.txt：¥18,999.00 / ¥21,999.00，与官方发布稿建议零售价一致）。
→ 9/9 全部官方已核，零豁免，verified 档。

快照：_huawei_probe/specs/sam/{sam_w27_spec,sam_w27_overview,buy_w27,samsung_w27_ctcc}.txt
运行：python scripts/audit_samsung_w27_20261230.py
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
PRESS = "cross_checked_press_reports"

SPEC_URL = "https://www.samsung.com.cn/smartphones/samsung-w27/specs/"
OV_URL = "https://www.samsung.com.cn/smartphones/samsung-w27/"
BUY_URL = "https://www.samsung.com.cn/smartphones/samsung-w27/buy/"
CTCC_URL = "https://www.chinatelecom.com.cn/ct/news/jtxw/169281.html"

TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / f"{key}.txt"
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[key] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[key]


def check(label: str, pairs: list[tuple[str, list[str]]]) -> str:
    for key, frags in pairs:
        t = load(key)
        for f in frags:
            nf = re.sub(r"\s+", " ", f).strip()
            if nf not in t:
                raise SystemExit(f"[中止] {label} 片段未命中（{key}）：{f!r}")
    return "；".join(f for _, frags in pairs for f in frags)


C = dict(
    id="samsung-w27", name="三星 W27",
    display="主屏 8.0 英寸（直角）2504 × 2256 QXGA+ + 外屏 6.5 英寸（直角）2520 × 1080 FHD+ · 第二代动态 AMOLED · 最高 120Hz",
    chip="第五代骁龙8至尊版（for Galaxy，八核，CPU 主频 4.74GHz / 3.6GHz）",
    cameraRear="2 亿像素（F1.7）+ 5000 万像素（F1.9）+ 1000 万像素（F2.4，3 倍光学变焦）",
    cameraFront="1000 万像素（F2.2）+ 外屏前置 1000 万像素（F2.2）",
    battery="5000mAh（典型值）/ 4854mAh（额定容量，最小）",
    charging="45W 有线加速充电",
    weight="215g",
    storage="16GB+512GB / 16GB+1TB",
    storageOptions=["16GB+512GB", "16GB+1TB"],
    os="One UI 9",
    dims="折叠 158.4 × 72.8 × 8.9mm / 展开 158.4 × 143.2 × 4.1mm",
    price=18999, quote="16GB+512GB",
    price_text="官方建议零售价（16GB+512GB ¥18,999；16GB+1TB ¥21,999），非当前售价",
    date_value="2026年10月29日发布，11月13日全渠道正式开售（中国电信官方发布稿原文）",
    date_display="2026年10月29日发布，11月13日全渠道正式开售",
    selling="心系天下 W27（第五代骁龙8至尊版 for Galaxy、2亿像素主摄、5000mAh、展开 4.1mm）",
    bestFor=["大屏办公", "拍照视频", "商务旗舰"],
)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data if isinstance(data, list) else data.get("phones", [])
    idx = {r.get("id"): i for i, r in enumerate(records)}
    if C["id"] not in idx:
        raise SystemExit(f"[中止] 库里找不到 {C['id']}")
    rec = records[idx[C["id"]]]

    fa: list[dict] = []
    specs_def = [
        ("屏幕", SPEC_URL, [("sam_w27_spec", ["尺寸 8.0英寸(直角)/8.0英寸(圆角)", "分辨率 2504 x 2256 (QXGA+)", "类型 第二代动态AMOLED", "最高刷新率 120 Hz", "尺寸 (外屏) 6.5英寸(直角)/6.5英寸(圆角)", "分辨率 (外屏) 2520 x 1080 (FHD+)"])], C["display"], "已核（三星中国官网规格页原文）"),
        ("处理器", OV_URL, [("sam_w27_overview", ["第五代骁龙8至尊版（for Galaxy）处理器强劲赋能"]), ("sam_w27_spec", ["CPU 主频 4.74GHz, 3.6GHz", "CPU 核数 八核"])], C["chip"], "已核（三星中国官网产品页原文 + 规格页 CPU 主频/核数）"),
        ("影像", SPEC_URL, [("sam_w27_spec", ["后置摄像头 - 分辨率 (多重) 2亿像素+5000万像素+1000万像素", "后置摄像头 - 光圈 (多重) F1.7 , F1.9 , F2.4", "前置摄像头 - 分辨率 1000万像素", "外部前置自拍摄像头 - 分辨率 1000万像素"])], f"后置 {C['cameraRear']}；前置 {C['cameraFront']}", "已核（三星中国官网规格页原文）"),
        ("电池", SPEC_URL, [("sam_w27_spec", ["电池容量 (mAh, 典型值) 5000"]), ("sam_w27_overview", ["额定容量（最小）为4854毫安时"])], C["battery"], "已核（规格页 5000mAh 典型值；产品页脚注额定 4854mAh）"),
        ("充电", CTCC_URL, [("samsung_w27_ctcc", ["支持45W有线加速充电"])], C["charging"], "已核（中国电信官网《超高端智能手机心系天下三星W27正式发布》原文；心系天下联合发布方官方稿，2026-12-30 用户确认口径）"),
        ("重量", SPEC_URL, [("sam_w27_spec", ["重量 (g) 215"])], C["weight"], "已核（三星中国官网规格页原文）"),
        ("容量组合", SPEC_URL, [("sam_w27_spec", ["三星 W27（ 16GB+1TB）", "三星 W27（ 16GB+512GB）"])], C["storage"], "已核（三星中国官网规格页原文）"),
    ]
    for fname, url, pairs, val, note in specs_def:
        ev = check(C["id"] + " " + fname, pairs)
        fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                   "sourceUrl": url, "evidenceText": ev + "（原文摘录，快照逐片段校验）", "note": note})

    ev_date = check(C["id"] + " 日期", [("samsung_w27_ctcc", ["10月29日，中国电信携手三星电子举办心系天下三星W系列新品发布会", "超高端智能手机心系天下三星W27", "11月13日全渠道正式开售", "2026-10-29"])])
    fa.append({"field": "正式发布/开售日期", "value": C["date_value"], "valueAtAudit": C["date_value"],
               "status": VERIFIED, "sourceUrl": CTCC_URL, "evidenceText": ev_date + "（中国电信官网发布稿原文）",
               "note": "已核（中国电信官网 2026-10-29 稿：10月29日发布、11月13日全渠道正式开售；心系天下联合发布方官方稿）"})

    ev_price = check(C["id"] + " 价格", [
        ("samsung_w27_ctcc", ["心系天下三星W27 16GB+512GB版本建议零售价18,999元，16GB+1TB版本建议零售价21,999元"]),
        ("buy_w27", ["512GB | 16GB", "1TB | 16GB", "¥18,999.00", "¥21,999.00"]),
    ])
    fa.append({"field": "官方首发起售价", "value": f"¥{C['price']:,}（{C['quote']}）", "valueAtAudit": f"¥{C['price']:,}（{C['quote']}）",
               "status": VERIFIED, "sourceUrl": BUY_URL,
               "evidenceText": ev_price + "（三星商城购买页与官方发布稿一致）",
               "note": "已核（三星官网商城购买页 16GB+512GB ¥18,999.00；与官方发布稿建议零售价一致）"})

    price_short = f"¥{C['price']:,}（{C['quote']}，官方建议零售价）"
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
        "launchMonth": "2026-10", "launchDateDisplay": C["date_display"],
        "priceType": "official_launch_msrp", "auditStatus": "verified",
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "source": SPEC_URL, "sourceName": "三星中国官网 三星 W27 规格页",
        "specSource": SPEC_URL, "specSourceName": "三星中国官网 三星 W27 规格页",
        "specCollectedAt": TODAY, "specFieldCount": sum(len(g["items"]) for g in specs),
        "specs": specs, "fieldAudit": fa, "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "quoteTargetStorage": C["quote"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "priceSource": BUY_URL, "priceSourceName": "三星中国官网三星商城购买页",
        "announcementSource": CTCC_URL,
        "dataNote": (f"{TODAY} 提档复审：屏幕/处理器/影像/电池/重量/容量组合按三星中国官网规格页与产品页原文逐项核验；"
                     f"日期与 45W 有线加速充电按中国电信官网心系天下 W27 发布稿原文核验（联合发布方官方稿，2026-12-30 用户确认）；"
                     f"价格为三星商城购买页 ¥18,999（16GB+512GB），与官方发布稿建议零售价一致。9/9 全官方已核，零豁免。"),
    })
    rec["auditNotes"] = list(rec.get("auditNotes") or []) + [
        f"{TODAY} 提档复审：9 字段全部官方已核（三星官网规格页/产品页/购买页 + 中国电信官网心系天下 W27 发布稿日期与45W充电），零豁免",
        f"{TODAY} 档位 verified（9/9 已核，官方价 official_launch_msrp ¥18,999 16GB+512GB），可参与排名与推荐",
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
