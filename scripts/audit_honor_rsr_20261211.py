"""荣耀两款保时捷设计（RSR）入库（2026-12-11 第四批）。

为什么绕到荣耀：
  华为剩余机型已确认封顶（老机型官网页下线 + 旗舰芯片官方不点名），
  OnePlus / realme / OPPO 官网都不给静态价，只能走媒体。
  荣耀官网「新闻稿」是明确带价且属厂商域名的，但 2025 年以后的新稿几乎只写「国补到手价」——
  本轮实测荣耀 700 系列三台就是如此（2899/3199/4099 全是首销国补价），按政策不能采信。
  于是改挑 2024 年国补之前的两款 RSR：新闻稿写的是「售价」，不是国补价，可直接做全官方档。

  - 荣耀 Magic7 RSR 保时捷设计：16GB+512GB 7999 元 / 24GB+1TB 8999 元，2024-12-23 发布，12-24 10:08 开售
  - 荣耀 Magic V2 RSR 保时捷设计：售价 15999 元，2024-01-11 发布，2024-01-12 10:08 开售

教训记一笔：荣耀的「国补到手价」不能当首发起售价，判据是稿子里有没有「国补」「到手价」字样。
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

N_M7 = "https://www.honor.com/cn/news/honor-magic7-rsr-porsche-design-launch/"
N_V2 = "https://www.honor.com/cn/news/honor-magic-v2-rsr-launch/"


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


SPEC7 = read(PROBE / "specs" / "honor-magic7-rsr-porsche-design-spec.txt")
SPECV2 = read(PROBE / "specs" / "honor-magic-v2-rsr-porsche-design-spec.txt")
NEWS7 = html_text(PROBE / "honor" / "honor-magic7-rsr-porsche-design-launch.html")
NEWSV2 = html_text(PROBE / "honor" / "honor-magic-v2-rsr-launch.html")

# 国补闸门：只看「价格那句话」有没有国补/到手价，不能整页扫——
# 荣耀全站导航栏本身就挂着一个叫「国补」的入口，整页扫会把所有稿子误杀。
for nm, t, anchor in (
    ("Magic7 RSR", NEWS7, "16GB+512GB和24GB+1TB两个容量版本售价分别为7999元和8999元"),
    ("Magic V2 RSR", NEWSV2, "荣耀Magic V2 RSR保时捷设计售价为15999元"),
):
    seg = snip(t, anchor, 160, "价格句")
    if "国补" in seg or "到手价" in seg:
        raise SystemExit(f"[中止] {nm} 价格句含国补/到手价口径，不可采信：{seg[:80]}")

CASES = [
    dict(
        id="honor-magic7-rsr", name="荣耀 Magic7 RSR 保时捷设计", year=2024, type="顶级影像旗舰",
        selling="Magic7 系列保时捷设计（2 亿潜望长焦）", bestFor=["拍照视频", "日常全能"],
        spec="https://www.honor.com/cn/phones/honor-magic7-rsr-porsche-design/spec/",
        spec_txt="7", news=N_M7, news_txt="7",
        display="6.8 英寸 OLED · FHD+ 1280 × 2800",
        chip="骁龙8至尊版",
        camera="后置 5000 万像素广角（ƒ/1.4-ƒ/2.0 智能可变光圈，OIS）+ 5000 万像素超广角（ƒ/2.0，122°）+ 2 亿像素超清潜望式长焦（ƒ/1.88，3 倍光学变焦）；前置 5000 万像素广角（f/2.0）+ 3D 深感摄像头",
        battery="5850mAh（典型值）/ 5750mAh（额定）",
        charging="100W 有线超级快充 / 80W 无线超级快充",
        weight="约 228g（含电池）",
        storage="16GB+512GB / 24GB+1TB",
        os="MagicOS 9.0",
        price=7999, quote="16GB+512GB",
        month="2024-12", date_display="2024年12月23日发布，12月24日 10:08 开售",
        anchors={
            "屏幕": ("6.8英寸", 170),
            "处理器": ("CPU型号", 130),
            "影像": ("5000万像素广角摄像头：", 210),
            "电池": ("5850mAh（典型值）", 60),
            "充电": ("100W荣耀超级快充", 140),
            "重量": ("约228g", 90),
            "容量组合": ("16GB+512GB", 60),
        },
        price_anchor="16GB+512GB和24GB+1TB两个容量版本售价分别为7999元和8999元",
        date_anchor="2024年12月23日 新闻",
        notes=[
            f"{TODAY} 七项硬件对照荣耀官网 RSR 规格页；价格与日期取荣耀官网新闻稿（稿内写「售价分别为 7999 元和 8999 元」，非国补价）",
            f"{TODAY} 新闻稿明确「将于2024年12月24日10:08正式开售」，日期按其原文登记",
        ],
        data_note="九字段均来自 honor.com：硬件取 RSR 产品规格页，价格与发布/开售日期取同站新闻稿原文（2024 年稿，无国补口径）。",
    ),
    dict(
        id="honor-magic-v2-rsr-porsche", name="荣耀 Magic V2 RSR 保时捷设计", year=2024, type="折叠屏旗舰",
        selling="全球首款保时捷设计折叠屏", bestFor=["大屏办公", "日常全能"],
        spec="https://www.honor.com/cn/phones/honor-magic-v2-rsr-porsche-design/spec/",
        spec_txt="V2", news=N_V2, news_txt="V2",
        display="内屏 7.92 英寸 / 外屏 6.43 英寸 OLED · 内 2344 × 2156 · 外 2376 × 1060",
        chip="第二代骁龙8 领先版",
        camera="后置 5000 万像素广角（f/1.9，OIS）+ 5000 万像素超广角（f/2.0）+ 2000 万像素长焦（f/2.4，OIS）；前置 1600 万像素广角（f/2.2）",
        battery="5000mAh（典型值）/ 4900mAh（额定）",
        charging="66W 有线超级快充",
        weight="约 234g（含电池）",
        storage="16GB+1TB",
        os="MagicOS 7.2",
        price=15999, quote="16GB+1TB（唯一容量版本）",
        month="2024-01", date_display="2024年1月11日发布，1月12日 10:08 开售",
        anchors={
            "屏幕": ("内屏：7.92英寸", 180),
            "处理器": ("CPU型号", 120),
            "影像": ("5000万像素广角摄像头(f/1.9", 170),
            "电池": ("5000mAh（典型值）", 60),
            "充电": ("66W有线超级快充", 120),
            "重量": ("约234克", 90),
            "容量组合": ("16GB+1TB", 60),
        },
        price_anchor="荣耀Magic V2 RSR保时捷设计售价为15999元",
        date_anchor="2024年1月11日 新闻",
        notes=[
            f"{TODAY} 七项硬件对照荣耀官网 RSR 规格页；价格与日期取荣耀官网新闻稿（原文「售价为15999元」，非国补价）",
            f"{TODAY} 新闻稿明确「将于2024年1月12日10：08…正式开售」，日期按其原文登记",
        ],
        data_note="九字段均来自 honor.com：硬件取 RSR 产品规格页，价格与发布/开售日期取同站新闻稿原文（2024 年稿，无国补口径）。官网仅列 16GB+1TB 单一容量版本。",
    ),
]

SPEC = {"7": SPEC7, "V2": SPECV2}
NEWS = {"7": NEWS7, "V2": NEWSV2}
FKEY = {"屏幕": "display", "处理器": "chip", "影像": "camera", "电池": "battery", "充电": "charging", "重量": "weight", "容量组合": "storage"}


def build(c: dict) -> list[dict]:
    fields = []
    for fname, key in FKEY.items():
        a, n = c["anchors"][fname]
        fields.append({
            "field": fname, "value": c[key], "valueAtAudit": c[key], "status": VERIFIED,
            "sourceUrl": c["spec"], "evidenceText": snip(SPEC[c["spec_txt"]], a, n, fname), "note": "已核",
        })
    fields.append({
        "field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": c["date_anchor"],
        "status": VERIFIED, "sourceUrl": c["news"],
        "evidenceText": snip(NEWS[c["news_txt"]], c["date_anchor"], 60, "日期"), "note": "已核（荣耀官网新闻稿原文）",
    })
    fields.append({
        "field": "官方首发起售价", "value": f'¥{c["price"]:,}（{c["quote"]}）', "valueAtAudit": f'¥{c["price"]:,}',
        "status": VERIFIED, "sourceUrl": c["news"],
        "evidenceText": snip(NEWS[c["news_txt"]], c["price_anchor"], 130, "价格"),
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
            "announcementSource": c["news"], "priceSource": c["news"],
            "priceSourceName": "荣耀官网新闻稿（稿内标注「售价」）",
            "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["quote"].split("（")[0],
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
        print(f'[ok] {c["id"]} | ¥{c["price"]} | 九字段全官方')

    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n已写入 data/phones.json：{len(todo)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
