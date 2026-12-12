"""三星 Galaxy S25+ / S25 Ultra 入库（2026-12-12）。

上一轮把三星的做法摸清后，本轮先做了一件事：把 34 台待办机型的 news/product slug 按候选名
批量试了 54 个（_huawei_probe/scan_samsung_slugs.py），只命中 5 篇——
`galaxy-s25`、`z-flip7`、`galaxy-s26`、`galaxy-s23`、`galaxy-z-trifold`。

其中真正能用的是 **galaxy-s25-ai** 这篇（已有 sam-25 就在用它），它把三台的「建议零售价」全写成了文字：
  「Galaxy S25 Ultra…建议零售价9,699元起，至高提供16GB+1TB存储规格；
    …其中Galaxy S25+建议零售价6,999元起，Galaxy S25建议零售价5,999元起，
    两款机型均提供12GB+256GB和12GB+512GB两种存储规格」
  「2月14日 全渠道正式开售」
芯片也在这篇：「骁龙8至尊版移动平台（for Galaxy）」。

因此本轮补 S25+ 与 S25 Ultra 两台（S25 已在库）。
S25+ 的硬件要从 galaxy-s25/specs/ 的**变体页签**切过去取，否则拿到的是 S25 的 6.2 英寸/4000mAh。

被排除的：z-flip7 / galaxy-s26 / galaxy-s23 / galaxy-z-trifold ——
  要么只写「3纳米处理器」不点名型号（Z Flip7 / Z Flip7 FE），
  要么整篇没有价格、价格在图片里（S26 系列、S23 系列、TriFold）。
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

NEWS_URL = "https://www.samsung.com.cn/news/product/galaxy-s25-ai/"
SPEC_S25 = "https://www.samsung.com.cn/smartphones/galaxy-s25/specs/"
SPEC_S25U = "https://www.samsung.com.cn/smartphones/galaxy-s25-ultra/specs/"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def read(p: Path, min_chars: int = 1500) -> str:
    if not p.exists() or p.stat().st_size < min_chars:
        raise SystemExit(f"[中止] 落盘缺失或空壳：{p}")
    return norm(p.read_text(encoding="utf-8", errors="ignore"))


SPEC_P = read(PROBE / "specs" / "sam_s25p_spec.txt", 3000)
SPEC_U = read(PROBE / "specs" / "sam_s25u_spec.txt", 3000)
NEWS = read(PROBE / "sam_s25ai_news.txt", 3000)


def snip(src: str, start: str, n: int = 150, what: str = "") -> str:
    i = src.find(start)
    if i < 0:
        raise SystemExit(f"[中止] 找不到锚点「{start}」{('（' + what + '）') if what else ''}")
    return src[i : i + n]


# 防串档闸门：三台 S25 的屏幕/电池/重量各不相同，取错页签一定露馅
for token in ("6.7英寸(直角)/6.5英寸(圆角)", "3120 x 1440", "4900", "190", "Galaxy S25+ (12GB+256GB)"):
    if token not in SPEC_P:
        raise SystemExit(f"[中止] S25+ 规格页未见特征 token：{token}")
if "4000" in SPEC_P.split("电池容量 (mAh, 典型值)")[1][:20]:
    raise SystemExit("[中止] S25+ 取到了 S25 的 4000mAh 电池，页签没切成功")
for token in ("6.9英寸(直角)/6.8英寸(圆角)", "2亿像素+5000万像素+5000万像素+1000万像素", "5000", "218"):
    if token not in SPEC_U:
        raise SystemExit(f"[中止] S25 Ultra 规格页未见特征 token：{token}")
for token in ("骁龙8至尊版移动平台（for Galaxy）", "Galaxy S25+建议零售价6,999元起", "建议零售价9,699元起", "2月14日 全渠道正式开售"):
    if token not in NEWS:
        raise SystemExit(f"[中止] S25 系列发布稿未见特征 token：{token}")

CASES = [
    dict(
        id="sam-25p", name="三星 Galaxy S25+", year=2025, type="旗舰大屏", spec=SPEC_P, spec_url=SPEC_S25,
        display="6.7 英寸（直角）/ 6.5 英寸（圆角）第二代动态 AMOLED · 3120 × 1440（Quad HD+）· 120Hz",
        camera="后置 5000 万像素（F1.8）+ 1000 万像素（F2.4）+ 1200 万像素（F2.2），3 倍光学变焦；前置 1200 万像素（F2.2）",
        battery="4900mAh（典型值）", weight="190g",
        storage="12GB+256GB / 12GB+512GB", price=6999, quote="12GB+256GB",
        anchors={"屏幕": ("6.7英寸(直角)/6.5英寸(圆角)", 100), "影像": ("5000万像素+1000万像素+1200万像素", 130),
                 "电池": ("电池容量 (mAh, 典型值)", 40), "重量": ("重量 (g)", 20),
                 "容量组合": ("Galaxy S25+ (12GB+256GB)", 80)},
        price_anchor="Galaxy S25+建议零售价6,999元起",
        selling="S25 系列大屏款（4900mAh / 190g）", bestFor=["日常全能", "拍照视频"],
    ),
    dict(
        id="sam-25u", name="三星 Galaxy S25 Ultra", year=2025, type="顶级影像旗舰", spec=SPEC_U, spec_url=SPEC_S25U,
        display="6.9 英寸（直角）/ 6.8 英寸（圆角）第二代动态 AMOLED · 3120 × 1440（Quad HD+）· 120Hz",
        camera="后置 2 亿像素（F1.7）+ 5000 万像素（F3.4）+ 5000 万像素（F1.9）+ 1000 万像素（F2.4），3 倍与 5 倍光学变焦；前置 1200 万像素（F2.2）",
        battery="5000mAh（典型值）", weight="218g",
        storage="12GB+256GB / 12GB+512GB / 16GB+1TB", price=9699, quote="12GB+256GB",
        anchors={"屏幕": ("6.9英寸(直角)/6.8英寸(圆角)", 100),
                 "影像": ("2亿像素+5000万像素+5000万像素+1000万像素", 140),
                 "电池": ("电池容量 (mAh, 典型值)", 40), "重量": ("重量 (g)", 20),
                 "容量组合": ("Galaxy S25 Ultra (12GB+256GB)", 130)},
        price_anchor="建议零售价9,699元起",
        selling="S25 系列顶配（2 亿四摄 + S Pen）", bestFor=["拍照视频", "日常全能"],
    ),
]


def build(c: dict) -> list[dict]:
    fields = []
    for fname, (a, n) in c["anchors"].items():
        value = {"屏幕": c["display"], "影像": c["camera"], "电池": c["battery"],
                 "重量": c["weight"], "容量组合": c["storage"]}[fname]
        fields.append({
            "field": fname, "value": value, "valueAtAudit": value, "status": VERIFIED,
            "sourceUrl": c["spec_url"], "evidenceText": snip(c["spec"], a, n, fname), "note": "已核",
        })
    fields.append({
        "field": "处理器", "value": "骁龙8至尊版（for Galaxy）", "valueAtAudit": "骁龙8至尊版移动平台（for Galaxy）",
        "status": VERIFIED, "sourceUrl": NEWS_URL,
        "evidenceText": snip(NEWS, "骁龙8至尊版移动平台（for Galaxy）", 40, "处理器"), "note": "已核（三星中国发布稿）",
    })
    fields.append({
        "field": "充电", "value": "官方未列（三星中国规格页与发布稿均不含充电功率）",
        "valueAtAudit": "官方未列", "status": UNVERIFIED, "sourceUrl": c["spec_url"],
        "evidenceText": "三星中国 S25 系列规格页无「充电/快充」字段，发布稿亦未给出充电功率。",
        "note": "官方未公布，按可豁免字段处理（与库内 sam-25 / sam-zf7 / sam-25e 同口径）",
    })
    fields.append({
        "field": "正式发布/开售日期", "value": "2025年2月14日 全渠道正式开售", "valueAtAudit": "2月14日 全渠道正式开售",
        "status": VERIFIED, "sourceUrl": NEWS_URL,
        "evidenceText": snip(NEWS, "2月14日 全渠道正式开售", 26, "日期"), "note": "已核（三星中国发布稿）",
    })
    fields.append({
        "field": "官方首发起售价", "value": f'¥{c["price"]:,}（{c["quote"]}，建议零售价）',
        "valueAtAudit": f'¥{c["price"]:,}', "status": VERIFIED, "sourceUrl": NEWS_URL,
        "evidenceText": snip(NEWS, c["price_anchor"], 30, "价格"), "note": "已核（发布稿「建议零售价」）",
    })
    order = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
    return sorted(fields, key=lambda f: order.index(f["field"]))


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r.get("id"): r for r in records}
    todo = []
    for c in CASES:
        if c["id"] not in by_id:
            raise SystemExit(f"[中止] 找不到 {c['id']}")
        todo.append((c, build(c)))

    for c, fields in todo:
        r = by_id[c["id"]]
        r.update({
            "name": c["name"], "year": c["year"], "type": c["type"], "market": "中国大陆正式销售",
            "display": c["display"], "chip": "骁龙8至尊版（for Galaxy）", "camera": c["camera"],
            "battery": c["battery"], "charging": "官方未列（三星中国规格页与发布稿均不含充电功率）",
            "weight": c["weight"], "storage": c["storage"], "os": "Android（三星 One UI）",
            "priceCN": c["price"], "priceText": f'官方建议零售价（{c["quote"]}），非当前售价',
            "selling": c["selling"], "bestFor": c["bestFor"],
            "source": c["spec_url"], "sourceName": "三星中国官网规格页",
            "verified": True, "launchMonth": "2025-02", "launchDateDisplay": "2025年2月14日 全渠道开售",
            "priceType": "official_launch_msrp",
            "storageOptions": [x.strip() for x in c["storage"].split("/")],
            "chinaOfficial": True,
            "dataNote": "屏幕/影像/电池/重量/容量组合取自三星中国官网规格页（S25+ 需切到「Galaxy S25+」页签）；处理器、发布日期与建议零售价取自三星中国同站发布稿 galaxy-s25-ai。充电功率官方未列，按可豁免字段处理。",
            "announcementSource": NEWS_URL, "priceSource": NEWS_URL,
            "priceSourceName": "三星中国发布稿（「建议零售价」）",
            "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["quote"],
            "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
            "auditNotes": (r.get("auditNotes") or []) + [
                f"{TODAY} 硬件对照三星中国规格页（S25+ 切页签取 6.7″/4900mAh/190g，避开 S25 的 6.2″/4000mAh/162g）；处理器与建议零售价取同站发布稿原文",
                f"{TODAY} 三星待办 34 台的 news slug 已批量试过（54 个候选仅 5 篇命中），本篇是唯一同时给芯片型号与文字价格的",
            ],
            "fieldAudit": fields,
            "fieldExemptions": [{
                "field": "充电",
                "reason": "三星中国官网规格页与发布稿均不列充电功率，与库内 sam-25 / sam-zf7 / sam-25e 同情况，无可引用官方数值",
                "decidedAt": TODAY, "decidedBy": "审计",
            }],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })

    need = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
    for c, fields in todo:
        assert [f["field"] for f in fields] == need, c["id"]
        assert sum(1 for f in fields if f["status"] == VERIFIED) == 8, c["id"]
        print(f'[ok] {c["id"]} | {c["name"]} | ¥{c["price"]} | 建议零售价（官方）')

    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n已写入 data/phones.json：{len(todo)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
