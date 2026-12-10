"""荣耀 3 台入库（2026-12-11 第五批）：X80 Pro Max / Magic Vs3 / 400 Pro。

这批的做法是把「荣耀归档页 299 条链接」一次性抓下来，按「价格那句话里有没有国补」分堆：
  脏堆：700 系列（2026-11）、WIN2 / WIN RT2、600 超级版 / 元气版、X70（正文）、Power、400 标准版句子
        —— 稿子里只有「国补到手价 / 国补后售价」，按政策不可采信；
  净堆：本批三台。它们的价格句都是「XXGB版本**售价**N 元」，国补价另起分句写在后面，
        取的是售价那一半，不是国补那一半。

本批三台：
  - 荣耀 X80 Pro Max   8+128GB 1999 元     2026-06-22 发布 / 06-26 10:08 开售
  - 荣耀 Magic Vs3     12+256GB 6999 元    2024-07-12 发布 / 07-19 10:08 开售
  - 荣耀 400 Pro       12+256GB 3399 元    2025-05-28 发布 / 06-06 10:00 开售

口径说明：
  X80 Pro Max 官网只写「最大 20V/4.5A 超级快充」不写瓦数（20V×4.5A=90W），
  我按原文登记并在 auditNotes 注明换算来源，不直接杜撰「90W」；该机官方未列无线充电。
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
PROBE = ROOT / "_huawei_probe"

TODAY = "2026-12-11"
VERIFIED = "verified_official_page_reviewed"

N = {
    "x80": "https://www.honor.com/cn/news/honor-x80-pro-max-launch/",
    "vs3": "https://www.honor.com/cn/news/honor-magic-v3-series-launch/",
    "400p": "https://www.honor.com/cn/news/honor-400-launch/",
}
NEWS_FILES = {
    "x80": PROBE / "honor" / "honor-x80-pro-max-launch.html",
    "vs3": PROBE / "honor" / "honor-magic-v3-series-launch.html",
    "400p": PROBE / "honor" / "honor-400-launch.html",
}
SPEC_FILES = {
    "x80": PROBE / "specs" / "honor-x80-pro-max-spec.txt",
    "vs3": PROBE / "specs" / "honor-magic-vs-3-spec.txt",
    "400p": PROBE / "specs" / "honor-400-pro-spec.txt",
}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def read(p: Path, min_chars: int = 2000) -> str:
    if not p.exists() or p.stat().st_size < min_chars:
        raise SystemExit(f"[中止] 落盘缺失或空壳：{p}")
    return norm(p.read_text(encoding="utf-8", errors="ignore"))


def html_text(p: Path) -> str:
    t = re.sub(r"<script[\s\S]*?</script>", "", p.read_text(encoding="utf-8", errors="ignore"))
    t = re.sub(r"<[^>]*>", " ", t)
    return norm(html.unescape(t))


def snip(txt: str, start: str, n: int = 170, what: str = "") -> str:
    i = txt.find(start)
    if i < 0:
        raise SystemExit(f"[中止] 找不到锚点「{start}」{('（' + what + '）') if what else ''}")
    return txt[i : i + n]


SPEC = {k: read(v) for k, v in SPEC_FILES.items()}
NEWS = {k: html_text(v) for k, v in NEWS_FILES.items()}

CASES = [
    dict(
        id="honor-x80-pro-max", name="荣耀 X80 Pro Max", year=2026, type="长续航中端",
        selling="X80 系列顶配（11000mAh 大电池）", bestFor=["长续航", "日常全能"],
        spec="https://www.honor.com/cn/phones/honor-x80-pro-max/spec/", st="x80", nt="x80",
        display="6.8 英寸 LTPS AMOLED · 2788 × 1280",
        chip="第五代骁龙6",
        camera="后置 5000 万像素摄像头（f/1.88，OIS）；前置 800 万像素（f/2.0）",
        battery="11000mAh（典型值）/ 10690mAh（额定）",
        charging="最大 20V/4.5A 有线超级快充（折合 90W，官网未标瓦数）/ 支持 27W 有线反向快充 / 官方未列无线充电",
        weight="约 203g（含电池）",
        storage="8GB+128GB / 8GB+256GB / 8GB+512GB / 12GB+512GB",
        os="MagicOS 10.0",
        price=1999, quote="8GB+128GB",
        month="2026-06", date_display="2026年6月22日发布，6月26日 10:08 开售",
        anchors={
            "屏幕": ("6.8英寸", 170),
            "处理器": ("CPU型号", 110),
            "影像": ("5000万像素摄像头（f/1.88", 90),
            "电池": ("11000mAh（典型值）", 60),
            "充电": ("支持（最大20V/4.5A超级快充", 130),
            "重量": ("约203克", 80),
            "容量组合": ("8GB+128GB", 60),
        },
        price_anchor="8GB+128GB版本售价1999元",
        date_anchor="2026年6月22日 新闻",
        notes=[
            f"{TODAY} 七项硬件对照荣耀官网 X80 Pro Max 规格页；价格取同站新闻稿原文「8GB+128GB版本售价1999元」（紧接的「国补优惠价1699.15元」未采用）",
            f"{TODAY} 官网充电段只写「最大 20V/4.5A 超级快充」不写瓦数，20V×4.5A=90W 为换算结果，故正文保留官网原始写法并注明折合；官网未列无线充电",
            f"{TODAY} 新闻稿明确「将于2026年6月26日10:08…正式开售」",
        ],
        data_note="九字段均来自 honor.com：硬件取 X80 Pro Max 规格页，价格与发布/开售日期取同站新闻稿。价格采用稿内「售价」而非同句的「国补优惠价」。充电瓦数为 20V×4.5A 换算，官网未直接标注。",
    ),
    dict(
        id="honor-magic-vs3", name="荣耀 Magic Vs3", year=2024, type="折叠屏旗舰",
        selling="Magic V3 同期发布的轻折叠", bestFor=["大屏办公", "日常全能"],
        spec="https://www.honor.com/cn/phones/honor-magic-vs-3/spec/", st="vs3", nt="vs3",
        display="内屏 7.92 英寸 / 外屏 6.43 英寸 OLED · 内 2344 × 2156 · 外 2376 × 1060",
        chip="第二代骁龙8",
        camera="后置 5000 万像素广角（f/1.9）+ 4000 万像素超广角（f/2.2）+ 800 万像素潜望式长焦（f/3.4，5 倍光学变焦）；前置内屏/外屏各 1600 万像素（f/2.2）",
        battery="5000mAh（典型值）/ 4900mAh（额定）",
        charging="66W 有线超级快充 / 50W 无线超级快充",
        weight="约 229g（绒黑色）/ 约 231g（其他配色）",
        storage="12GB+256GB / 12GB+512GB / 16GB+1TB",
        os="MagicOS 8.0.1",
        price=6999, quote="12GB+256GB",
        month="2024-07", date_display="2024年7月12日发布，7月19日 10:08 开售",
        anchors={
            "屏幕": ("内屏：7.92英寸", 180),
            "处理器": ("CPU型号", 110),
            "影像": ("5000万像素广角摄像头(f/1.9光圈)", 170),
            "电池": ("5000mAh（典型值）", 60),
            "充电": ("荣耀66W超级快充", 140),
            "重量": ("约229克", 110),
            "容量组合": ("12GB+256GB", 60),
        },
        price_anchor="荣耀Magic Vs3提供12 GB +256GB",
        date_anchor="2024年7月12日 新闻",
        notes=[
            f"{TODAY} 七项硬件对照荣耀官网 Magic Vs3 规格页；价格取同站 Magic V3 / Vs3 联合发布稿原文「荣耀Magic Vs3提供12GB+256GB、12GB+512GB、16GB+1TB三个容量版本售价6999元起」",
            f"{TODAY} 同场稿内没有国补口径（2024-07，国补尚未实施），属干净的官方售价",
        ],
        data_note="九字段均来自 honor.com：硬件取 Magic Vs3 规格页，价格与发布/开售日期取同站 2024-07-12 的 Magic V3 / Vs3 联合发布稿。",
    ),
    dict(
        id="honor-400-pro", name="荣耀 400 Pro", year=2025, type="中高端全能",
        selling="400 系列 Pro（7200mAh + 90W）", bestFor=["拍照视频", "日常全能"],
        spec="https://www.honor.com/cn/phones/honor-400-pro/spec/", st="400p", nt="400p",
        display="6.55 英寸 AMOLED · FHD+ 2736 × 1264",
        chip="第三代骁龙8",
        camera="后置 2 亿像素广角（f/1.9，OIS）+ 5000 万像素长焦（f/2.4，OIS）+ 1200 万像素超广角微距（f/2.2）；前置 5000 万像素广角（f/2.0）",
        battery="7200mAh（典型值）/ 7020mAh（额定）",
        charging="90W 有线超级快充 / 50W 无线超级快充",
        weight="约 204g（含电池）",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
        os="MagicOS 9.0",
        price=3399, quote="12GB+256GB",
        month="2025-05", date_display="2025年5月28日发布，6月6日 10:00 开售",
        anchors={
            "屏幕": ("6.55英寸", 170),
            "处理器": ("CPU型号", 120),
            "影像": ("2亿像素广角摄像头", 170),
            "电池": ("7200mAh（典型值）", 60),
            "充电": ("90W荣耀超级快充", 120),
            "重量": ("约204克", 80),
            "容量组合": ("12GB+256GB", 60),
        },
        price_anchor="荣耀400 Pro版12GB+256GB",
        date_anchor="2025年5月28日 新闻",
        notes=[
            f"{TODAY} 七项硬件对照荣耀官网 400 Pro 规格页；价格取同站 400 系列发布稿原文「荣耀400 Pro版12GB+256GB…版本售价分别为3399元…」（同句后半段「国补后售价分别为2899元…」未采用）",
            f"{TODAY} 该稿同时给标准版与 Pro 版价格，本条只取 Pro 版；标准版非本条对象",
        ],
        data_note="九字段均来自 honor.com：硬件取 400 Pro 规格页，价格与发布/开售日期取同站 400 系列发布稿。价格采用稿内「版本售价」而非「国补后售价」。",
    ),
]

FKEY = {"屏幕": "display", "处理器": "chip", "影像": "camera", "电池": "battery", "充电": "charging", "重量": "weight", "容量组合": "storage"}


def price_snip(c: dict) -> str:
    seg = snip(NEWS[c["nt"]], c["price_anchor"], 150, "价格句")
    if "国补后售价" in seg[: len(c["price_anchor"]) + 6]:
        raise SystemExit(f"[中止] {c['id']} 价格句取到了国补价：{seg[:60]}")
    if "售价" not in seg:
        raise SystemExit(f"[中止] {c['id']} 价格句未见「售价」字样：{seg[:60]}")
    return seg


def build(c: dict) -> list[dict]:
    fields = []
    for fname, key in FKEY.items():
        a, n = c["anchors"][fname]
        fields.append({
            "field": fname, "value": c[key], "valueAtAudit": c[key], "status": VERIFIED,
            "sourceUrl": c["spec"], "evidenceText": snip(SPEC[c["st"]], a, n, fname), "note": "已核",
        })
    fields.append({
        "field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": c["date_anchor"],
        "status": VERIFIED, "sourceUrl": N[c["nt"]],
        "evidenceText": snip(NEWS[c["nt"]], c["date_anchor"], 60, "日期"), "note": "已核（荣耀官网新闻稿原文）",
    })
    fields.append({
        "field": "官方首发起售价", "value": f'¥{c["price"]:,}（{c["quote"]}）', "valueAtAudit": f'¥{c["price"]:,}',
        "status": VERIFIED, "sourceUrl": N[c["nt"]], "evidenceText": price_snip(c),
        "note": "已核（荣耀官网新闻稿原文「售价」，非国补到手价）",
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
            "display": c["display"], "chip": c["chip"], "camera": c["camera"], "battery": c["battery"],
            "charging": c["charging"], "weight": c["weight"], "storage": c["storage"], "os": c["os"],
            "priceCN": c["price"], "priceText": f'官方首发起售价（{c["quote"]}），非当前售价',
            "selling": c["selling"], "bestFor": c["bestFor"],
            "source": c["spec"], "sourceName": "荣耀官网产品规格页",
            "verified": True, "launchMonth": c["month"], "launchDateDisplay": c["date_display"],
            "priceType": "official_launch_msrp",
            "storageOptions": [x.strip() for x in c["storage"].split("/")],
            "chinaOfficial": True, "dataNote": c["data_note"],
            "announcementSource": N[c["nt"]], "priceSource": N[c["nt"]],
            "priceSourceName": "荣耀官网新闻稿（稿内标注「售价」）",
            "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["quote"],
            "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
            "auditNotes": (r.get("auditNotes") or []) + c["notes"],
            "fieldAudit": fields, "fieldExemptions": [],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })

    need = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
    for c, fields in todo:
        assert [f["field"] for f in fields] == need, c["id"]
        assert all(f["status"] == VERIFIED for f in fields), c["id"]
        r = by_id[c["id"]]
        assert r["priceCN"] == c["price"] and r["verified"] and r["eligibleForRanking"]
        print(f'[ok] {c["id"]} | ¥{c["price"]} | {c["quote"]} | 九字段全官方')

    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n已写入 data/phones.json：{len(todo)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
