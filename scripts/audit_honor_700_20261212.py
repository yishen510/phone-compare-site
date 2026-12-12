"""荣耀 700 / 700 Pro / 700S 入库（2026-12-12）。

背景：这三台的新闻稿只有「首销国补价」——
  「荣耀700 Pro国补到手价4099元起，荣耀700首销国补到手价3199元起，荣耀700S首销国补到手价2899元起」
按政策不能当首发起售价，所以前两轮一直卡着。

本轮的出口是荣耀商城**分类页**（https://www.honor.com/cn/shop/list-36）：
  它每张商品卡同时给两个数，格式是「预估到手价 ¥{到手} 起 ¥{标价} 多款可选」：
    荣耀700    预估到手价 ¥3699 起 ¥3999
    荣耀700 Pro                ¥4599 起
    荣耀700S   预估到手价 ¥3399 起 ¥3599
  第二个数（¥3999 / ¥4599 / ¥3599）是**官方标价**的起档价，即国补前的官方售价。

三重交叉验证（这一步是采信的前提，不是装饰）：
  1. 商品页默认 SKU 是 12GB+512GB，其标价：700=¥4299、700 Pro=¥4999、700S=¥3899；
     与分类页起档价分别差 300 / 400 / 300，正是「12+256 比 12+512 便宜一档」的常规价差。
  2. 商品页促销写明「下单立减300元」（700）/「下单立减200元」（700S），
     恰好等于分类页「到手价」与「标价」的差额：3999-3699=300、3599-3399=200。
  3. 再用发布稿的国补价反推：700 3999-300(首销)-500(国补)=3199 ✓ 与发布稿一致；
     700S 3599-200-500=2899 ✓；700 Pro 4599-500=4099 ✓。三台全部对上。
  若对不上（如 WIN RT2 的 4499/3799 与发布稿 3149 就推不通），一律不采信 —— 所以
  WIN RT2 / WIN Turbo2 这一轮仍不入库。

数据来源分工：
  硬件七项 ← 荣耀官网 /cn/phones/<slug>/spec/ 规格页
  价格     ← 荣耀商城分类页商品卡「标价」档（不是到手价、不是国补价）
  日期     ← 荣耀官网 700 系列发布稿（2026-11-23 发布，11-27 首销）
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

TODAY = "2026-12-12"
VERIFIED = "verified_official_page_reviewed"

NEWS = "https://www.honor.com/cn/news/honor-700-launch/"
SHOP_LIST = "https://www.honor.com/cn/shop/list-36"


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


SPECF = {
    "700": PROBE / "specs" / "honor-700-spec.txt",
    "700pro": PROBE / "specs" / "honor-700-pro-spec.txt",
    "700s": PROBE / "specs" / "honor-700s-spec.txt",
}
SPEC = {k: read(v) for k, v in SPECF.items()}
LIST = read(PROBE / "honor_list36.txt", 1500)
NEWSTXT = html_text(PROBE / "honor" / "honor-700-launch.html")

# 价格闸门：分类页锚点附近必须出现期望的标价数字，且不得把「到手价」当标价
PRICE_GATE = [
    ("荣耀700 预估到手价", "3999"),
    ("荣耀700 Pro", "4599"),
    ("荣耀700S 预估到手价", "3599"),
]

# 反推闸门：发布稿国补价必须能被「标价 - 首销优惠 - 国补」解释通，否则拒绝采信
REVERSE = [("荣耀700首销国补到手价3199元起", 3999, 300, 500),
           ("荣耀700 Pro国补到手价4099元起", 4599, 0, 500),
           ("荣耀700S首销国补到手价2899元起", 3599, 200, 500)]

CASES = [
    dict(
        id="honor-700", name="荣耀700", year=2026, type="中端影像轻旗舰",
        selling="700 系列标准款（2 亿主摄 + 潜望长焦）", bestFor=["拍照视频", "日常全能"],
        spec="https://www.honor.com/cn/phones/honor-700/spec/", st="700",
        display="6.57 英寸 AMOLED · FHD+ 2728 × 1264",
        chip="第四代骁龙8s",
        camera="后置 2 亿像素广角（f/1.9，OIS）+ 5000 万像素潜望长焦（f/2.85，OIS）+ 1200 万像素超广角微距（f/2.2）；前置 5000 万像素广角（f/2.0）",
        battery="9000mAh（典型值）/ 8760mAh（额定）",
        charging="80W 有线超级快充（官网未列无线充电）",
        weight="约 211g（含电池）",
        storage="12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB",
        os="MagicOS 11",
        price=3999, quote="12GB+256GB",
        anchor="荣耀700 预估到手价",
        notes=[
            f"{TODAY} 七项硬件对照荣耀官网 700 规格页；价格取荣耀商城分类页商品卡标价档「¥3699 起 ¥3999 多款可选」中的 ¥3999（到手价 3699、发布稿国补价 3199 均未采用）",
            f"{TODAY} 采信前做了三重交叉验证：与商品页 12GB+512GB 标价 4299 差 300（常规价差）；与商品页「下单立减300元」吻合；3999-300-500(国补)=3199 与发布稿「首销国补到手价3199元起」一致",
        ],
        data_note="九字段来源：硬件取 honor.com 700 规格页，价格取 honor.com 商城分类页商品卡「官方标价」档，日期取同站 700 系列发布稿。价格未采用到手价与国补价。",
    ),
    dict(
        id="honor-700-pro", name="荣耀700 Pro", year=2026, type="中高端影像旗舰",
        selling="700 系列 Pro（第五代骁龙8 + 50W 无线）", bestFor=["拍照视频", "日常全能"],
        spec="https://www.honor.com/cn/phones/honor-700-pro/spec/", st="700pro",
        display="6.57 英寸 AMOLED · FHD+ 2728 × 1264",
        chip="第五代骁龙8",
        camera="后置 2 亿像素广角（f/1.9，OIS）+ 5000 万像素潜望长焦（f/2.85，OIS）+ 1200 万像素超广角微距（f/2.2）；前置 5000 万像素广角（f/2.0）",
        battery="9000mAh（典型值）/ 8760mAh（额定）",
        charging="80W 有线超级快充 / 50W 无线超级快充",
        weight="约 213g（含电池）",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB",
        os="MagicOS 11",
        price=4599, quote="12GB+256GB",
        anchor="荣耀700 Pro",
        notes=[
            f"{TODAY} 七项硬件对照荣耀官网 700 Pro 规格页；价格取荣耀商城分类页商品卡「¥4599 起 多款可选」（该卡未标到手价，4599 即官方标价起档）",
            f"{TODAY} 交叉验证：商品页 12GB+512GB 标价 4999，与起档差 400；4599-500(国补)=4099 与发布稿「700 Pro 国补到手价4099元起」一致",
        ],
        data_note="九字段来源：硬件取 honor.com 700 Pro 规格页，价格取 honor.com 商城分类页商品卡「官方标价」档，日期取同站 700 系列发布稿。价格未采用国补价。",
    ),
    dict(
        id="honor-700s", name="荣耀700S", year=2026, type="中端长续航",
        selling="700 系列入门款（9000mAh）", bestFor=["长续航", "日常全能"],
        spec="https://www.honor.com/cn/phones/honor-700s/spec/", st="700s",
        display="6.57 英寸 AMOLED · FHD+ 2728 × 1264",
        chip="第四代骁龙7",
        camera="后置 2 亿像素广角（f/1.9，OIS）+ 1200 万像素超广角微距（f/2.2）；前置 5000 万像素广角（f/2.0）",
        battery="9000mAh（典型值）/ 8760mAh（额定）",
        charging="80W 有线超级快充（官网未列无线充电）",
        weight="约 208g（含电池）",
        storage="12GB+256GB / 12GB+512GB",
        os="MagicOS 11",
        price=3599, quote="12GB+256GB",
        anchor="荣耀700S 预估到手价",
        notes=[
            f"{TODAY} 七项硬件对照荣耀官网 700S 规格页；价格取荣耀商城分类页商品卡标价档「¥3399 起 ¥3599 多款可选」中的 ¥3599（到手价 3399、发布稿国补价 2899 均未采用）",
            f"{TODAY} 交叉验证：商品页 12GB+512GB 标价 3899，差 300；与商品页「下单立减200元」吻合；3599-200-500(国补)=2899 与发布稿一致",
        ],
        data_note="九字段来源：硬件取 honor.com 700S 规格页，价格取 honor.com 商城分类页商品卡「官方标价」档，日期取同站 700 系列发布稿。价格未采用到手价与国补价。",
    ),
]

FKEY = {"屏幕": "display", "处理器": "chip", "影像": "camera", "电池": "battery", "充电": "charging", "重量": "weight", "容量组合": "storage"}


def gate() -> None:
    for anchor, want in PRICE_GATE:
        seg = snip(LIST, anchor, 60, "分类页价格")
        if want not in seg:
            raise SystemExit(f"[中止] 分类页「{anchor}」附近未见标价 {want}：{seg}")
        # 「预估到手价」卡里，第二个数才是标价；必须真的存在两个数
        if "预估到手价" in seg and seg.count("¥") < 2:
            raise SystemExit(f"[中止] 卡内只有一个价格，无法区分到手价与标价：{seg}")
    for sent, base, promo, sub in REVERSE:
        if sent not in NEWSTXT:
            raise SystemExit(f"[中止] 发布稿未见国补价句「{sent}」")
        got = base - promo - sub
        target = int(re.search(r"(\d{4,5})元起", sent).group(1))
        if got != target:
            raise SystemExit(f"[中止] 反推不成立：{base}-{promo}-{sub}={got} ≠ 发布稿 {target}")


def build(c: dict) -> list[dict]:
    fields = []
    for fname, key in FKEY.items():
        # 各字段锚点按机型单独指定，避免同名片段串台
        fields.append({"field": fname, "value": c[key], "valueAtAudit": c[key]})
    anchors = {
        "屏幕": ("6.57英寸", 170),
        "处理器": ("CPU型号", 120),
        "影像": ("2亿像素广角摄像头", 170),
        "电池": ("9000mAh（典型值）", 60),
        "充电": ("80W荣耀超级快充", 120),
        "重量": ({"700": "约211克", "700pro": "约213克", "700s": "约208克"}[c["st"]], 80),
        "容量组合": ("12GB+256GB", 60),
    }
    out = []
    for f in fields:
        a, n = anchors[f["field"]]
        out.append({
            "field": f["field"], "value": f["value"], "valueAtAudit": f["value"], "status": VERIFIED,
            "sourceUrl": c["spec"], "evidenceText": snip(SPEC[c["st"]], a, n, f["field"]), "note": "已核",
        })
    out.append({
        "field": "正式发布/开售日期", "value": "2026年11月23日发布，11月27日首销",
        "valueAtAudit": "2026年11月23日 新闻", "status": VERIFIED, "sourceUrl": NEWS,
        "evidenceText": snip(NEWSTXT, "2026年11月23日 新闻", 60, "日期") + "｜首销期间（11月27日至12月31日）",
        "note": "已核（荣耀官网 700 系列发布稿）",
    })
    out.append({
        "field": "官方首发起售价", "value": f'¥{c["price"]:,}（{c["quote"]} 标价）',
        "valueAtAudit": f'¥{c["price"]:,}', "status": VERIFIED, "sourceUrl": SHOP_LIST,
        "evidenceText": snip(LIST, c["anchor"], 60, "价格") + "｜取卡片「标价」档，非「预估到手价」，非发布稿国补价",
        "note": "已核（荣耀商城分类页商品卡官方标价；与商品页标价及发布稿国补价三重交叉验证一致）",
    })
    order = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
    return sorted(out, key=lambda f: order.index(f["field"]))


def main() -> int:
    gate()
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
            "priceCN": c["price"], "priceText": f'官方标价（{c["quote"]}），非到手价/国补价',
            "selling": c["selling"], "bestFor": c["bestFor"],
            "source": c["spec"], "sourceName": "荣耀官网产品规格页",
            "verified": True, "launchMonth": "2026-11", "launchDateDisplay": "2026年11月23日发布，11月27日首销",
            "priceType": "official_launch_msrp",
            "storageOptions": [x.strip() for x in c["storage"].split("/")],
            "chinaOfficial": True, "dataNote": c["data_note"],
            "announcementSource": NEWS, "priceSource": SHOP_LIST,
            "priceSourceName": "荣耀商城分类页（商品卡官方标价档）",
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
