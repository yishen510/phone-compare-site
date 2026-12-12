"""一加 Ace 3 Pro 入库（2026-12-12）。

为什么挑这台：
  vivo 的 Y36c / Y36t 已经确认官网参数页下线（param/y36c 渲染出来只剩导航，没有规格数据），
  华为剩余机型封顶，荣耀剩余 20 台里 10 多台连发布稿都没有。
  一加官网规格页对 2024 年的 Ace 3 Pro 仍然在线（/cn/ace-3-pro/specs，132KB 真实页面），
  而它的定价在媒体上是干净的「售价 3199 元起」——没有国补字样，属于可采信的媒体价档。

口径（完全照抄库里 op-13 的媒体价档结构）：
  硬件七项 ← oneplus.com 官方规格页（厂商域名，verified_official_page_reviewed）
  日期     ← 官网不列上市日期，登记为未核实 + 走豁免（与 op-13 同处理）
  价格     ← ≥2 家独立媒体同一数字，cross_checked_press_reports，auditStatus=verified_press_price

价格三源交叉：新华网 / 中国经济新闻网 / 环球网 均写「一加 Ace 3 Pro 售价 3199 元起」，
另 ZOL 给出完整价目（12+256=3199、16+256=3499、16+512=3799、24+1TB=4399），逐档一致。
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
PRESS = "cross_checked_press_reports"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"

SPEC_URL = "https://www.oneplus.com/cn/ace-3-pro/specs"

MEDIA = [
    ("新华网", "https://www.news.cn/tech/20240628/ff5e94d90901448596b73e921a74a4f6/c.html",
     "一加Ace 3 Pro售价 3199 元起"),
    ("中国经济新闻网", "https://www.cet.com.cn/cms/show-10071564.html",
     "一加 Ace 3 Pro 售价 3199 元起"),
    ("环球网", "https://3w.huanqiu.com/a/c36dc8/4IO6gWlkelt",
     "一加 Ace 3 Pro的起售价为3199元"),
]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def snip(txt: str, start: str, n: int = 170, what: str = "") -> str:
    i = txt.find(start)
    if i < 0:
        raise SystemExit(f"[中止] 找不到锚点「{start}」{('（' + what + '）') if what else ''}")
    return txt[i : i + n]


SPECF = PROBE / "specs" / "op_ace3pro.txt"
if not SPECF.exists() or SPECF.stat().st_size < 2000:
    raise SystemExit("[中止] Ace 3 Pro 规格页渲染落盘缺失")
SPEC = norm(SPECF.read_text(encoding="utf-8"))

# 价格闸门：三个媒体都必须是 3199，且不得出现国补/到手价字样
for name, url, quote in MEDIA:
    if "3199" not in quote:
        raise SystemExit(f"[中止] {name} 引文里没有 3199：{quote}")
    if any(w in quote for w in ("国补", "到手价", "补贴")):
        raise SystemExit(f"[中止] {name} 引文含促销口径：{quote}")

FIELDS = [
    ("屏幕", "6.78 英寸 3D AMOLED 柔性曲面屏 · 2780 × 1264 · 1-120Hz 自适应", ("尺寸：6.78 英寸", 150)),
    ("处理器", "第三代骁龙8", ("平台：第三代骁龙 8 移动平台", 130)),
    ("影像", "后置 5000 万像素广角（f/1.8，6P，OIS，AF，等效 24mm）+ 800 万像素超广角（f/2.2，等效 16mm）+ 200 万像素微距（f/2.4，等效 22mm）；前置 1600 万像素（f/2.4）", ("广角像头：5000 万像素", 160)),
    ("电池", "6100mAh（双电芯等效）", ("电池：不可拆卸，双电芯等效 6100mAh", 40)),
    ("充电", "100W 有线超级闪充", ("有线快充：100W 超级闪充", 40)),
    ("重量", "约 212g（玻璃）/ 约 207g（皮革）/ 约 225g（陶瓷）", ("重量：约 212g（玻璃）", 60)),
    ("容量组合", "12GB+256GB / 16GB+256GB / 16GB+512GB / 24GB+1TB", ("配置组合：12GB+256GB", 70)),
]


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    rec = next((r for r in records if r.get("id") == "oneplus-z20312030190"), None)
    if not rec:
        raise SystemExit("[中止] 找不到 oneplus-z20312030190")

    fields = []
    for fname, value, (a, n) in FIELDS:
        fields.append({
            "field": fname, "value": value, "valueAtAudit": value, "status": VERIFIED,
            "sourceUrl": SPEC_URL, "evidenceText": snip(SPEC, a, n, fname), "note": "已核",
        })
    fields.append({
        "field": "正式发布/开售日期", "value": "官方未列（媒体口径：2024年6月27日发布，7月3日10:00开售）",
        "valueAtAudit": "官方未列", "status": UNVERIFIED, "sourceUrl": SPEC_URL,
        "evidenceText": "一加官网规格页不列上市/开售日期。",
        "note": "官方未公布，按可豁免字段处理",
    })
    fields.append({
        "field": "官方首发起售价", "value": "¥3,199（12GB+256GB）", "valueAtAudit": "¥3,199",
        "status": PRESS,
        "sourceUrls": [u for _, u, _ in MEDIA],
        "evidenceText": "；".join(f"{n}：「{q}」" for n, _, q in MEDIA)
        + "｜三家口径逐位一致；ZOL 完整价目 16+256=3499、16+512=3799、24+1TB=4399，与本条起售价档位关系自洽",
        "note": "已核（三家媒体一致，无国补/到手价字样）",
    })

    rec.update({
        "name": "一加 Ace 3 Pro", "year": 2024, "type": "性能旗舰", "market": "中国大陆正式销售",
        "display": "6.78 英寸 3D AMOLED 柔性曲面屏 · 2780 × 1264 · 1-120Hz 自适应",
        "chip": "第三代骁龙8",
        "camera": "后置 5000 万像素广角（f/1.8，6P，OIS，AF，等效 24mm）+ 800 万像素超广角（f/2.2，等效 16mm）+ 200 万像素微距（f/2.4，等效 22mm）；前置 1600 万像素（f/2.4）",
        "battery": "6100mAh（双电芯等效）",
        "charging": "100W 有线超级闪充",
        "weight": "约 212g（玻璃）/ 约 207g（皮革）/ 约 225g（陶瓷）",
        "storage": "12GB+256GB / 16GB+256GB / 16GB+512GB / 24GB+1TB",
        "os": "ColorOS 14.1",
        "priceCN": 3199,
        "priceText": "官方首发起售价（12GB+256GB），非当前售价",
        "selling": "Ace 3 系列顶配（6100mAh + 100W）", "bestFor": ["游戏性能", "日常全能"],
        "source": SPEC_URL, "sourceName": "一加中国官网规格页",
        "verified": True, "launchMonth": "2024-06",
        "launchDateDisplay": "2024年6月27日发布，7月3日10:00开售（媒体口径，官网未列）",
        "priceType": "press_reported_launch",
        "storageOptions": ["12GB+256GB", "16GB+256GB", "16GB+512GB", "24GB+1TB"],
        "chinaOfficial": True,
        "dataNote": "硬件七项来自 oneplus.com 官方规格页；官网不列上市日期，日期按可豁免字段处理并标注媒体口径；价格由新华网、中国经济新闻网、环球网三家一致报道（无国补价口径）。",
        "announcementSource": MEDIA[0][1], "priceSource": MEDIA[0][1],
        "priceSourceName": "新华网 / 中国经济新闻网 / 环球网 发布会报道（口径一致）",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": "12GB+256GB",
        "auditStatus": "verified_press_price",
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "auditNotes": (rec.get("auditNotes") or []) + [
            f"{TODAY} 七项硬件对照一加官网 Ace 3 Pro 规格页（/cn/ace-3-pro/specs 仍在线）",
            f"{TODAY} 价格走媒体价档：新华网、中国经济新闻网、环球网三家均写「售价 3199 元起」，逐位一致，无国补/到手价口径",
            f"{TODAY} 官网规格页不列上市日期，日期未核实并登记豁免（媒体口径 2024-06-27 发布、07-03 开售）",
        ],
        "fieldAudit": fields,
        "fieldExemptions": [{
            "field": "正式发布/开售日期",
            "reason": "一加官网规格页不列上市与开售日期，媒体仅报道到日、无官方口径可引，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })

    need = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
    assert [f["field"] for f in fields] == need
    assert sum(1 for f in fields if f["status"] == VERIFIED) == 7
    assert sum(1 for f in fields if f["status"] == PRESS) == 1
    print("[ok] oneplus-z20312030190 | 一加 Ace 3 Pro | ¥3199 | 媒体价档（3 家一致）")

    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print("已写入 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
