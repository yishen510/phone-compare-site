"""三星 Galaxy S25 Edge 入库（2026-12-12）。

三星这条线之前被判「规格页只有 CPU 主频、没有芯片型号」，本轮摸到了正确的两段式来源：
  - 硬件/容量 ← samsung.com.cn/smartphones/<slug>/specs/ （表格里有屏幕、影像、电池、重量、内存/存储）
  - 芯片/价格/日期 ← samsung.com.cn/news/product/<slug>/ （三星中国自己的发布稿）

S25 Edge 的发布稿原文（逐字）：
  「三星Galaxy S25 Edge搭载Galaxy S25系列先进的 骁龙8至尊版移动平台（for Galaxy）」
  「12GB+256GB版本建议零售价7,999元，12GB+512GB版本建议零售价8,999元」
  「5月23日0时，三星Galaxy S25系列全渠道正式开售」
→ 芯片与「建议零售价」都是官方口径，不必借媒体。

充电：三星中国规格页整页不含充电功率字段（与库内 sam-25 / sam-zf7 一致），走豁免。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
PROBE = ROOT / "_huawei_probe"

TODAY = "2026-12-12"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"

SPEC_URL = "https://www.samsung.com.cn/smartphones/galaxy-s25-edge/specs/"
NEWS_URL = "https://www.samsung.com.cn/news/product/galaxy-s25-edge/"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def read(p: Path, min_chars: int = 1500) -> str:
    if not p.exists() or p.stat().st_size < min_chars:
        raise SystemExit(f"[中止] 落盘缺失或空壳：{p}")
    return norm(p.read_text(encoding="utf-8", errors="ignore"))


SPEC = read(PROBE / "specs" / "sam_s25e_spec.txt", 3000)
NEWS = read(PROBE / "sam_s25e_news.txt", 3000)


def snip(src: str, start: str, n: int = 150, what: str = "") -> str:
    i = src.find(start)
    if i < 0:
        raise SystemExit(f"[中止] 找不到锚点「{start}」{('（' + what + '）') if what else ''}")
    return src[i : i + n]


# 闸门：必须是 S25 Edge 自己的数值，别和 S25 / S25 Ultra 串档
for token in ("6.7英寸(直角)/6.5英寸(圆角)", "3120 x 1440", "3900", "163", "Galaxy S25 Edge (12GB+256GB)"):
    if token not in SPEC:
        raise SystemExit(f"[中止] 规格页未见 S25 Edge 特征 token：{token}")
for token in ("骁龙8至尊版移动平台（for Galaxy）", "12GB+256GB版本建议零售价7,999元", "5月23日0时"):
    if token not in NEWS:
        raise SystemExit(f"[中止] 发布稿未见特征 token：{token}")

FIELDS = [
    ("屏幕", "6.7 英寸（直角）/ 6.5 英寸（圆角）第二代动态 AMOLED · 3120 × 1440（Quad HD+）· 120Hz",
     SPEC, "6.7英寸(直角)/6.5英寸(圆角)", 130),
    ("影像", "后置 2 亿像素（F1.7，OIS）+ 1200 万像素（F2.2）；前置 1200 万像素（F2.2）；8K 30fps 视频",
     SPEC, "2亿像素+1200万像素", 120),
    ("电池", "3900mAh（典型值）", SPEC, "电池容量 (mAh, 典型值)", 40),
    ("重量", "163g", SPEC, "重量 (g)", 20),
    ("容量组合", "12GB+256GB / 12GB+512GB", SPEC, "Galaxy S25 Edge (12GB+256GB)", 80),
    ("处理器", "骁龙8至尊版（for Galaxy）", NEWS, "骁龙8至尊版移动平台（for Galaxy）", 60),
]


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    rec = next((r for r in records if r.get("id") == "sam-25e"), None)
    if not rec:
        raise SystemExit("[中止] 找不到 sam-25e")

    fields = []
    for fname, value, src, anchor, n in FIELDS:
        fields.append({
            "field": fname, "value": value, "valueAtAudit": value, "status": VERIFIED,
            "sourceUrl": NEWS_URL if src is NEWS else SPEC_URL,
            "evidenceText": snip(src, anchor, n, fname), "note": "已核",
        })
    fields.append({
        "field": "充电", "value": "官方未列（三星中国规格页与发布稿均不含充电功率）",
        "valueAtAudit": "官方未列", "status": UNVERIFIED, "sourceUrl": SPEC_URL,
        "evidenceText": "三星中国 S25 Edge 规格页无「充电/快充」字段，发布稿亦未给出充电功率。",
        "note": "官方未公布，按可豁免字段处理（与库内 sam-25 / sam-zf7 同口径）",
    })
    fields.append({
        "field": "正式发布/开售日期", "value": "2025年5月23日 0 时开售（官网发布稿「上市信息」）",
        "valueAtAudit": "5月23日0时", "status": VERIFIED, "sourceUrl": NEWS_URL,
        "evidenceText": snip(NEWS, "5月23日0时", 40, "日期"), "note": "已核（三星中国发布稿）",
    })
    fields.append({
        "field": "官方首发起售价", "value": "¥7,999（12GB+256GB，建议零售价）",
        "valueAtAudit": "¥7,999", "status": VERIFIED, "sourceUrl": NEWS_URL,
        "evidenceText": snip(NEWS, "12GB+256GB版本建议零售价7,999元", 40, "价格"),
        "note": "已核（官网发布稿「建议零售价」）",
    })
    order = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
    fields = sorted(fields, key=lambda f: order.index(f["field"]))

    rec.update({
        "name": "三星 Galaxy S25 Edge", "year": 2025, "type": "超薄旗舰",
        "market": "中国大陆正式销售",
        "display": "6.7 英寸（直角）/ 6.5 英寸（圆角）第二代动态 AMOLED · 3120 × 1440（Quad HD+）· 120Hz",
        "chip": "骁龙8至尊版（for Galaxy）",
        "camera": "后置 2 亿像素（F1.7，OIS）+ 1200 万像素（F2.2）；前置 1200 万像素（F2.2）；8K 30fps 视频",
        "battery": "3900mAh（典型值）",
        "charging": "官方未列（三星中国规格页与发布稿均不含充电功率）",
        "weight": "163g",
        "storage": "12GB+256GB / 12GB+512GB",
        "os": "Android（三星 One UI）",
        "priceCN": 7999,
        "priceText": "官方建议零售价（12GB+256GB），非当前售价",
        "selling": "三星超薄旗舰（5.8mm / 163g）", "bestFor": ["轻薄便携", "拍照视频"],
        "source": SPEC_URL, "sourceName": "三星中国官网规格页",
        "verified": True, "launchMonth": "2025-05",
        "launchDateDisplay": "2025年5月23日 0 时开售（官网发布稿）",
        "priceType": "official_launch_msrp",
        "storageOptions": ["12GB+256GB", "12GB+512GB"],
        "chinaOfficial": True,
        "dataNote": "屏幕/影像/电池/重量/容量组合取自三星中国官网规格页；处理器、发布日期与「建议零售价」取自三星中国发布稿（samsung.com.cn/news/product/galaxy-s25-edge/），两处均在厂商自有域名。充电功率官方未列，按可豁免字段处理。",
        "announcementSource": NEWS_URL, "priceSource": NEWS_URL,
        "priceSourceName": "三星中国发布稿（「建议零售价」）",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": "12GB+256GB",
        "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "auditNotes": (rec.get("auditNotes") or []) + [
            f"{TODAY} 屏幕/影像/电池/重量/容量组合对照三星中国规格页；处理器与价格取同站发布稿原文（骁龙8至尊版 for Galaxy、建议零售价 7999/8999）",
            f"{TODAY} 三星这条线此前判定「规格页只有主频无芯片」——补上发布稿后芯片与价格都是官方口径；充电功率官方确实不列，走豁免",
        ],
        "fieldAudit": fields,
        "fieldExemptions": [{
            "field": "充电",
            "reason": "三星中国官网规格页与发布稿均不列充电功率，与库内 sam-25 / sam-zf7 同情况，无可引用官方数值",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })

    assert [f["field"] for f in fields] == order
    assert sum(1 for f in fields if f["status"] == VERIFIED) == 8
    print("[ok] sam-25e | 三星 Galaxy S25 Edge | ¥7999 | 建议零售价（官方）")
    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print("已写入 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
