"""华为 4 台「只公布 ROM、不公布运存」机型入库（2026-12-11 第三批）。

这批解决的是上一轮认定「硬阻塞」的那一类：
  华为 nova / 畅享 系官网规格页只写「机身内存（ROM）」，从不写运行内存（RAM），
  而容量组合是不可豁免字段 → 一度以为做不了。
  但库里已有的 4 台畅享（90 / 90 Plus / 100 Pro / 100 Pro Max）当初就是这么过的：
  storage 写成「128GB / 256GB（厂商未公布运存）」，容量组合证据直接引官网 ROM 原文。
  既然平台已经接受「厂商未公布运存」这一显式标注，nova 15 / nova 15 Pro / nova 16 SE
  与畅享 90 Pro Max 就都按同一口径处理，口径一致、且写明了缺什么。

另一处：畅享 90 Pro Max 的官网规格页整页没有「处理器」段，
  芯片改取华为商城同型商品页的「CPU型号」（vmall.com 属厂商自有域名，参数表逐字可引）。
  实测商城页还给「上市时间 2026年3月」，与本场发布会 releaseDate 2026.03.23 互相对上。

价格一律取发布会页产品卡，不取商城（商城显示活动价）。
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

E_SPRING = "https://consumer.huawei.com/cn/press/events/2026/huawei-all-scenario-new-product-spring-launch-event/"
E_N15 = "https://consumer.huawei.com/cn/press/events/2025/nova-15-series-and-all-scenario-new-product-launch-event/"
E_ZJ = "https://consumer.huawei.com/cn/press/events/2026/zunjie-flagship-mpv-and-huawei-all-scenario-new-product-launch-event/"

EV = {
    "spring": E_SPRING,
    "n15": E_N15,
    "zj": E_ZJ,
}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def read(p: Path, min_chars: int = 2000) -> str:
    if not p.exists() or p.stat().st_size < min_chars:
        raise SystemExit(f"[中止] 落盘缺失或空壳：{p}")
    return norm(p.read_text(encoding="utf-8", errors="ignore"))


def snip(txt: str, start: str, n: int = 170, what: str = "") -> str:
    i = txt.find(start)
    if i < 0:
        raise SystemExit(f"[中止] 找不到锚点「{start}」{('（' + what + '）') if what else ''}")
    return txt[i : i + n]


PAGE = {
    "spring": norm(html.unescape((PROBE / "2026_huawei-all-scenario-new-product-spring-launch-event.html").read_text(encoding="utf-8", errors="ignore"))),
    "n15": norm(html.unescape((PROBE / "2025_nova-15-series-and-all-scenario-new-product-launch-event.html").read_text(encoding="utf-8", errors="ignore"))),
    "zj": norm(html.unescape((PROBE / "2026_zunjie-flagship-mpv-and-huawei-all-scenario-new-product-launch-event.html").read_text(encoding="utf-8", errors="ignore"))),
}

SPEC = {k: read(PROBE / "specs" / f"{k}.txt") for k in ["changxiang-90-pro-max", "nova15", "nova15-pro", "nova16-se"]}
VM_C90PM = read(PROBE / "vm_changxiang-90-pro-max.txt")


def card(page: str, title: str, price: int) -> str:
    t = PAGE[page]
    i = t.find('"productTitle":"' + title + '"')
    if i < 0:
        raise SystemExit(f"[中止] {page} 页找不到产品卡「{title}」")
    win = t[i : i + 900]
    if f'"price":"{price}"' not in win:
        raise SystemExit(f"[中止] 产品卡「{title}」未见 \"price\":\"{price}\"")
    return norm(t[i : i + 240])


def date_ev(page: str, stamp: str) -> str:
    token = f'"releaseDate":"{stamp}"'
    if token not in PAGE[page]:
        raise SystemExit(f"[中止] {page} 页未见 {token}")
    return snip(PAGE[page], token, 36)


CASES = [
    dict(
        id="huawei-changxiang-90-pro-max", name="HUAWEI 畅享 90 Pro Max", year=2026, type="长续航中端",
        selling="畅享 90 系列顶配（8500mAh 大电池）", bestFor=["长续航", "日常全能"],
        spec="https://consumer.huawei.com/cn/phones/changxiang-90-pro-max/specs/",
        vmall="https://www.vmall.com/product/comdetail/index.html?prdId=10086270081540",
        txt="changxiang-90-pro-max",
        display="6.84 英寸 OLED · 2756 × 1272 · 120Hz",
        chip="麒麟8000", chip_from_vmall="CPU型号 麒麟8000",
        camera="后置 5000 万像素超感知摄像头（F1.9 光圈，RYYB 传感器）+ 红枫原色镜头；前置 800 万像素（F2.0 光圈）",
        battery="8500mAh（典型值）/ 8320mAh（额定）",
        charging="40W 有线超级快充 Turbo",
        weight="约 232g（含电池）",
        storage="128GB / 256GB / 512GB（厂商未公布运存）",
        os="HarmonyOS 6.0",
        price=1899, quote="128GB", page="spring", title="华为畅享 90 Pro Max",
        stamp="2026.03.23", month="2026-03", date_display="2026年3月23日（官网发布会页 releaseDate）",
        anchors={
            "屏幕": ("6.84 英寸", 170),
            "影像": ("5000 万像素超感知摄像头", 120),
            "电池": ("8500 mAh", 60),
            "充电": ("支持最大超级快充 40 W Turbo", 120),
            "重量": ("约 232 g", 80),
            "容量组合": ("128 GB / 256 GB / 512 GB ROM", 60),
        },
        notes=[
            f"{TODAY} 屏幕/影像/电池/充电/重量五项对照华为官网畅享 90 Pro Max 规格页；价格取同站 2026 春季全场景发布会页产品卡（price=1899）",
            f"{TODAY} 官网规格页整页无「处理器」段，芯片改取华为商城同型商品页参数表「CPU型号 麒麟8000」（vmall.com，厂商自有域名）",
            f"{TODAY} 官网规格页只列机身内存 ROM（128/256/512GB），未列运行内存；容量组合按库内畅享系列既有口径写作「厂商未公布运存」，与商城「版本」列表一致",
        ],
        data_note="九字段来源：屏幕/影像/电池/充电/重量/日期/价格取自 huawei.com 规格页与 2026 春季发布会页；处理器取自 vmall.com 同型商品页参数表（官网规格页无处理器段）；容量组合为官网 ROM 三档，运存厂商未公布。",
    ),
    dict(
        id="huawei-nova-15", name="HUAWEI nova 15", year=2025, type="中高端全能",
        selling="nova 15 标准版", bestFor=["日常全能", "拍照视频"],
        spec="https://consumer.huawei.com/cn/phones/nova15/specs/", vmall=None, txt="nova15",
        display="6.7 英寸 OLED · 2412 × 1084 · 120Hz",
        chip="麒麟8020", chip_from_vmall=None,
        camera="后置 5000 万像素超高清（F1.9）+ 1200 万像素 RYYB 长焦人像防抖（F2.4，OIS）+ 红枫原色镜头；前置 5000 万像素超清人像（F2.4）",
        battery="6000mAh（典型值）/ 5870mAh（额定）",
        charging="100W 有线超级快充",
        weight="约 196g（含电池）",
        storage="256GB / 512GB（厂商未公布运存）",
        os="HarmonyOS 6.0",
        price=2999, quote="256GB", page="n15", title="HUAWEI nova 15",
        stamp="2025.12.22", month="2025-12", date_display="2025年12月22日（官网发布会页 releaseDate）",
        anchors={
            "屏幕": ("6.7 英寸", 170),
            "处理器": ("麒麟8020", 120),
            "影像": ("5000 万像素超高清镜头", 140),
            "电池": ("6000 mAh", 60),
            "充电": ("手机支持最大超级快充 100 W（20V/5A）", 100),
            "重量": ("约 196 克", 80),
            "容量组合": ("256 GB / 512 GB ROM", 60),
        },
        notes=[
            f"{TODAY} 七项硬件对照华为官网 nova 15 规格页；价格取同站 nova 15 系列发布会页产品卡（price=2999）",
            f"{TODAY} 官网规格页「存储」只列机身内存 ROM（256/512GB），未列运行内存；容量组合按库内既有口径标注「厂商未公布运存」",
        ],
        data_note="九字段来自华为官网 nova 15 规格页与 2025 nova 15 系列发布会页。官网只列 ROM 不列 RAM，容量组合已标注厂商未公布运存。",
    ),
    dict(
        id="hua-nova15p", name="HUAWEI nova 15 Pro", year=2025, type="中高端全能",
        selling="nova 15 Pro（1-120Hz LTPO + 6500mAh）", bestFor=["拍照视频", "日常全能"],
        spec="https://consumer.huawei.com/cn/phones/nova15-pro/specs/", vmall=None, txt="nova15-pro",
        display="6.84 英寸 OLED · 2856 × 1320 · 1-120Hz LTPO",
        chip="麒麟9010S", chip_from_vmall=None,
        camera="后置 5000 万像素 RYYB 超感知防抖（F1.8，OIS）+ 1200 万像素 RYYB 长焦人像防抖（F2.4，OIS）+ 1300 万像素 RYYB 超广角微距（F2.2）+ 红枫原色镜头；前置 5000 万像素超聚光人像（F2.0）+ 红枫原色镜头（F2.4）",
        battery="6500mAh（典型值）/ 6370mAh（额定）",
        charging="100W 有线超级快充",
        weight="约 202g（含电池）",
        storage="256GB / 512GB（厂商未公布运存）",
        os="HarmonyOS 6.0",
        price=3799, quote="256GB", page="n15", title="HUAWEI nova 15 Pro",
        stamp="2025.12.22", month="2025-12", date_display="2025年12月22日（官网发布会页 releaseDate）",
        anchors={
            "屏幕": ("6.84 英寸", 170),
            "处理器": ("麒麟9010S", 120),
            "影像": ("5000 万像素 RYYB 超感知防抖镜头", 200),
            "电池": ("6500 mAh", 60),
            "充电": ("手机支持最大超级快充 100 W（20V/5A）", 100),
            "重量": ("约 202 克", 80),
            "容量组合": ("256 GB / 512 GB ROM", 60),
        },
        notes=[
            f"{TODAY} 七项硬件对照华为官网 nova 15 Pro 规格页；价格取同站 nova 15 系列发布会页产品卡（price=3799）",
            f"{TODAY} 官网只列 ROM（256/512GB）不列 RAM，容量组合标注「厂商未公布运存」；官网另注 256GB 全网通版含昆仑玻璃与铝硅玻璃两种材质",
        ],
        data_note="九字段来自华为官网 nova 15 Pro 规格页与 2025 nova 15 系列发布会页。官网只列 ROM 不列 RAM，容量组合已标注厂商未公布运存。",
    ),
    dict(
        id="huawei-nova-16-se", name="HUAWEI nova 16 SE", year=2026, type="长续航中端",
        selling="nova 16 SE（8500mAh + 66W Turbo）", bestFor=["长续航", "日常全能"],
        spec="https://consumer.huawei.com/cn/phones/nova16-se/specs/", vmall=None, txt="nova16-se",
        display="6.84 英寸 OLED · 2756 × 1272 · 120Hz",
        chip="麒麟8020", chip_from_vmall=None,
        camera="后置 5000 万像素超感知摄像头（F1.9 光圈，RYYB 传感器）+ 红枫原色镜头；前置 3200 万像素（F2.2 光圈）",
        battery="8500mAh（典型值）/ 8320mAh（额定）",
        charging="66W 有线超级快充 Turbo",
        weight="约 229g（含电池）",
        storage="128GB / 256GB / 512GB（厂商未公布运存）",
        os="HarmonyOS 6.1",
        price=2499, quote="128GB", page="zj", title="HUAWEI nova 16 SE",
        stamp="2026.08.05", month="2026-08", date_display="2026年8月5日（官网发布会页 releaseDate）",
        anchors={
            "屏幕": ("6.84 英寸", 170),
            "处理器": ("麒麟8020", 120),
            "影像": ("5000 万像素超感知摄像头", 130),
            "电池": ("8500 mAh", 60),
            "充电": ("支持最大超级快充 66 W Turbo", 110),
            "重量": ("约 229 g", 80),
            "容量组合": ("128G / 256 GB / 512 GB", 60),
        },
        notes=[
            f"{TODAY} 七项硬件对照华为官网 nova 16 SE 规格页；价格取同站 2026 尊界暨全场景发布会页产品卡（price=2499）",
            f"{TODAY} 官网只列 ROM（128/256/512GB，原文写作「128G」）不列 RAM，容量组合标注「厂商未公布运存」",
        ],
        data_note="九字段来自华为官网 nova 16 SE 规格页与 2026 尊界暨全场景发布会页（该场含 nova 16 SE 首发）。官网只列 ROM 不列 RAM，容量组合已标注厂商未公布运存。",
    ),
]

FKEY = {"屏幕": "display", "影像": "camera", "电池": "battery", "充电": "charging", "重量": "weight", "容量组合": "storage"}


def build(c: dict) -> list[dict]:
    fields = []
    for fname, key in FKEY.items():
        anchor, n = c["anchors"][fname]
        fields.append({
            "field": fname, "value": c[key], "valueAtAudit": c[key], "status": VERIFIED,
            "sourceUrl": c["spec"], "evidenceText": snip(SPEC[c["txt"]], anchor, n, fname), "note": "已核",
        })
    # 处理器：官网规格页有就引规格页，没有就引商城参数表
    if c["chip_from_vmall"]:
        ev = snip(VM_C90PM, c["chip_from_vmall"], 90, "处理器")
        fields.append({
            "field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
            "sourceUrl": c["vmall"], "evidenceText": ev,
            "note": "已核（官网规格页无处理器段，取华为商城同型商品页参数表）",
        })
    else:
        anchor, n = c["anchors"]["处理器"]
        fields.append({
            "field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
            "sourceUrl": c["spec"], "evidenceText": snip(SPEC[c["txt"]], anchor, n, "处理器"), "note": "已核",
        })
    fields.append({
        "field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": c["stamp"], "status": VERIFIED,
        "sourceUrl": EV[c["page"]], "evidenceText": date_ev(c["page"], c["stamp"]), "note": "已核（官网发布会页 releaseDate）",
    })
    fields.append({
        "field": "官方首发起售价", "value": f'¥{c["price"]:,}（{c["quote"]} 档）', "valueAtAudit": f'¥{c["price"]:,}',
        "status": VERIFIED, "sourceUrl": EV[c["page"]],
        "evidenceText": f'{card(c["page"], c["title"], c["price"])}｜官网产品卡标「起」，按最小容量档取 {c["quote"]}',
        "note": "已核（价格来自厂商官网发布会页）",
    })
    # 顺序固定成九字段标准顺序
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
            "priceCN": c["price"], "priceText": f'官方首发起售价（{c["quote"]} 档），非当前售价',
            "selling": c["selling"], "bestFor": c["bestFor"],
            "source": c["spec"],
            "sourceName": "华为中国官网规格页" + ("（处理器另取华为商城参数表）" if c["chip_from_vmall"] else ""),
            "verified": True, "launchMonth": c["month"], "launchDateDisplay": c["date_display"],
            "priceType": "official_launch_msrp",
            "storageOptions": [x.strip() for x in c["storage"].replace("（厂商未公布运存）", "").split("/")],
            "chinaOfficial": True, "dataNote": c["data_note"],
            "announcementSource": EV[c["page"]], "priceSource": EV[c["page"]],
            "priceSourceName": "华为官网发布会页面（产品卡标价）",
            "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["quote"],
            "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
            "auditNotes": (r.get("auditNotes") or []) + c["notes"],
            "fieldAudit": fields, "fieldExemptions": [],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })

    need = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
    for c, fields in todo:
        names = [f["field"] for f in fields]
        assert names == need, (c["id"], names)
        assert all(f["status"] == VERIFIED for f in fields), c["id"]
        r = by_id[c["id"]]
        assert r["priceCN"] == c["price"] and r["verified"] and r["eligibleForRanking"]
        assert r["storageOptions"] and all(r["storageOptions"]), c["id"]
        print(f'[ok] {c["id"]} | ¥{c["price"]} | {c["quote"]} | 九字段全官方')

    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n已写入 data/phones.json：{len(todo)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
