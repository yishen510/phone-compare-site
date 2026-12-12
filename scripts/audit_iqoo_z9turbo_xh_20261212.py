"""iQOO Z9 Turbo 长续航版 入库（2026-12-12）——顺手修掉一个错价。

为什么这台值得做：
  vivo / iQOO 的 /vivo/param/<slug> 一页用**页签**挂多个版本，默认只渲染第一个版本；
  之前这台拿不到官方价，是因为没人点过页签。本轮写了 _jst/dump_variant.js：
  「点产品页签 → 再点『规格参数』页签 → 落盘文本」，长续航版的「建议零售价」就出来了。

顺带发现旧值错了：
  原记录 priceCN=2399，但官网建议零售价是 12GB+256GB 1899 / 12GB+512GB 2199 /
  16GB+256GB 2099 / 16GB+512GB 2399 —— 2399 是**最高配**的价，被当成了起售价（老毛病）。
  型号也能佐证是同名不同机：标准版 V2352A，长续航版 V2352GA。

九字段全部来自 vivo.com.cn 官方参数页（含「建议零售价」与「上市时间」），不必借媒体。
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
URL_ = "https://www.vivo.com.cn/vivo/param/iqooz9turbo"

SPECF = PROBE / "specs" / "iqoo_z9t_xh2.txt"
if not SPECF.exists() or SPECF.stat().st_size < 2000:
    raise SystemExit("[中止] 长续航版页签渲染落盘缺失")
SPEC = re.sub(r"\s+", " ", SPECF.read_text(encoding="utf-8", errors="ignore")).strip()


def snip(start: str, n: int = 150, what: str = "") -> str:
    i = SPEC.find(start)
    if i < 0:
        raise SystemExit(f"[中止] 找不到锚点「{start}」{('（' + what + '）') if what else ''}")
    return SPEC[i : i + n]


# 关键 token：必须是"长续航版"而非标准版的数值，否则点错页签也会悄悄通过
for token in ("典型容量：6400mAh", "V2352GA", "12GB+256GB：1899.00元", "2025年1月"):
    if token not in SPEC:
        raise SystemExit(f"[中止] 页面未见长续航版特征 token：{token}")
if "6000mAh" in SPEC:
    raise SystemExit("[中止] 页面出现标准版 6000mAh 电池，疑似页签没切成功")


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    rec = next((r for r in records if r.get("id") == "iqoo-z9-turbo"), None)
    if not rec:
        raise SystemExit("[中止] 找不到 iqoo-z9-turbo")

    fields = []

    def add(field, value, anchor, n=150, note="已核"):
        fields.append({
            "field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
            "sourceUrl": URL_, "evidenceText": snip(anchor, n, field), "note": note,
        })

    add("屏幕", "6.78 英寸 AMOLED · 2800 × 1260 · 最高 144Hz", "6.78英寸", 150)
    add("处理器", "第三代骁龙8s", "CPU型号", 110)
    add("影像", "后置 5000 万像素（索尼光喻 LYT-600，f/1.79）+ 800 万像素超广角（f/2.2）；前置 1600 万像素（f/2.45）",
        "后置摄像头像素", 90)
    add("电池", "6400mAh（典型）/ 6265mAh（额定）", "典型容量：6400mAh", 90)
    add("充电", "80W 闪充", "80W闪充", 80)
    add("重量", "196g", "重量 196g", 20)
    add("容量组合", "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB", "运行内存（RAM）", 130)
    add("正式发布/开售日期", "2025年1月（官网「上市时间」）", "上市时间", 30)
    add("官方首发起售价", "¥1,899（12GB+256GB）", "全网通（V2352GA）", 95,
        note="已核（官网「建议零售价」，非当前售价）")

    rec.update({
        "name": "iQOO Z9 Turbo 长续航版", "year": 2025, "type": "长续航性能中端",
        "market": "中国大陆正式销售",
        "display": "6.78 英寸 AMOLED · 2800 × 1260 · 最高 144Hz",
        "chip": "第三代骁龙8s",
        "camera": "后置 5000 万像素（索尼光喻 LYT-600，f/1.79）+ 800 万像素超广角（f/2.2）；前置 1600 万像素（f/2.45）",
        "battery": "6400mAh（典型）/ 6265mAh（额定）",
        "charging": "80W 闪充",
        "weight": "196g",
        "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB",
        "os": "OriginOS 4（基于 Android 14）",
        "priceCN": 1899,
        "priceText": "官方建议零售价（12GB+256GB），非当前售价",
        "selling": "Z9 Turbo 长续航版（6400mAh + 80W）", "bestFor": ["长续航", "游戏性能"],
        "source": URL_, "sourceName": "vivo 中国官网 iQOO Z9 Turbo 参数页（长续航版页签）",
        "verified": True, "launchMonth": "2025-01", "launchDateDisplay": "2025年1月（官网「上市时间」）",
        "priceType": "official_launch_msrp",
        "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB"],
        "chinaOfficial": True,
        "dataNote": "九字段均取自 vivo.com.cn 官方参数页的「长续航版」页签（型号代码 V2352GA，与标准版 V2352A 不同机）。官网同页列出四档建议零售价，本条取最小容量档。",
        "announcementSource": URL_, "priceSource": URL_,
        "priceSourceName": "vivo 官网参数页「建议零售价」",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": "12GB+256GB",
        "auditStatus": "verified",
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "auditNotes": (rec.get("auditNotes") or []) + [
            f"{TODAY} 九字段对照 vivo 官方参数页「iQOO Z9 Turbo 长续航版」页签；型号 V2352GA 与标准版 V2352A 区分明确",
            f"{TODAY} 修正旧错价：原 priceCN=2399 实为 16GB+512GB 档价，官网起售价（12GB+256GB）为 1899，本轮改正",
        ],
        "fieldAudit": fields,
        "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })

    need = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
    assert [f["field"] for f in fields] == need
    assert all(f["status"] == VERIFIED for f in fields)
    print("[ok] iqoo-z9-turbo | iQOO Z9 Turbo 长续航版 | ¥1899（原 2399 为高配档，已改正）")
    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print("已写入 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
