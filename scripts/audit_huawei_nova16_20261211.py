"""华为 nova 16 / nova 16z 入库（2026-12-11 第二批）。

本轮暴露的是华为 nova 系的结构性缺口：
  官网规格页对 nova 系普遍「只列机身内存 ROM、不列运行内存 RAM」——
  nova 15 / nova 15 Pro / nova 16 SE 的规格页与华为商城参数表都只有 ROM，容量组合因此无法官方核出；
  nova 16 / nova 16z 之所以能做，是因为这两台的商城 SKU 名称自带 RAM（「nova 16 12GB+256GB …」），
  「版本」列表也直接写 12GB+256GB / 12GB+512GB。
所以本批的容量组合来源是 vmall.com（厂商自有域名，允许）而不是规格页，其余八项仍取 huawei.com 规格页/发布会页。

注意：华为商城页面显示的是活动价（nova 16 商城 ¥3299 vs 首发 ¥2999），价格一律不取商城，只取发布会页产品卡。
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

E_N16 = "https://consumer.huawei.com/cn/press/events/2026/nova-16-series-and-all-scenario-new-product-launch-event/"
HTML_N16 = PROBE / "2026_nova-16-series-and-all-scenario-new-product-launch-event.html"

V_N16 = "https://www.vmall.com/product/comdetail/index.html?prdId=10086850799769"
V_N16Z = "https://www.vmall.com/product/comdetail/index.html?prdId=10086658434293"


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


SPEC_N16 = read(PROBE / "specs" / "nova16.txt")
SPEC_N16Z = read(PROBE / "specs" / "nova16-z.txt")
VM_N16 = read(PROBE / "vmall_nova16.txt")
VM_N16Z = read(PROBE / "vmall_nova16z.txt")
EV_N16 = norm(html.unescape(HTML_N16.read_text(encoding="utf-8", errors="ignore")))


def card(title_prefix: str, price: int) -> str:
    i = EV_N16.find('"productTitle":"' + title_prefix + '"')
    if i < 0:
        raise SystemExit(f"[中止] 发布会页找不到产品卡「{title_prefix}」")
    win = EV_N16[i : i + 900]
    if f'"price":"{price}"' not in win:
        raise SystemExit(f"[中止] 产品卡「{title_prefix}」未见 \"price\":\"{price}\"")
    return norm(EV_N16[i : i + 240])


if '"releaseDate":"2026.06.01"' not in EV_N16:
    raise SystemExit("[中止] nova 16 发布会页未见 releaseDate 2026.06.01")
DATE_EV = snip(EV_N16, '"releaseDate":"2026.06.01"', 40)

CASES = [
    dict(
        id="hua-nova16", name="HUAWEI nova 16", year=2026, type="中高端全能",
        selling="nova 16 标准版（麒麟9010S + 7000mAh）", bestFor=["日常全能", "拍照视频"],
        spec="https://consumer.huawei.com/cn/phones/nova16/specs/", st="n16", vt="n16", vurl=V_N16,
        display="6.68 英寸 OLED · 2800 × 1280 · 120Hz",
        chip="麒麟9010S",
        camera="后置 5000 万像素超高清（F1.9）+ 5000 万像素 RYYB 潜望长焦（F2.6，OIS）+ 红枫原色镜头；前置 5000 万像素超清人像（F2.4）",
        battery="7000mAh（典型容量）/ 6800mAh（额定容量）",
        charging="100W 有线超级快充（官方标注不支持无线充电）",
        weight="约 199g（含电池）",
        storage="12GB+256GB / 12GB+512GB",
        os="HarmonyOS 6.1",
        price=2999, quote="12GB+256GB",
        month="2026-06", date_display="2026年6月1日（官网发布会页 releaseDate）",
        anchors={
            "屏幕": ("n16", "6.68 英寸", 150),
            "处理器": ("n16", "麒麟9010S", 120),
            "影像": ("n16", "5000 万像素超高清镜头", 170),
            "电池": ("n16", "典型容量：7000 mAh", 90),
            "充电": ("n16", "支持最大超级快充 100 W（20V/5A）", 130),
            "重量": ("n16", "约 199 克", 80),
        },
        also=["不支持无线充电规格"],
        notes=[
            f"{TODAY} 屏幕/处理器/影像/电池/充电/重量六项对照华为官网 nova 16 规格页；价格取同站 nova 16 系列发布会页产品卡（price=2999）",
            f"{TODAY} 官网规格页「存储」只列机身内存 ROM（256GB/512GB），未列运行内存；容量组合改取华为商城同型商品页「版本」列表（12GB+256GB / 12GB+512GB），同为厂商自有域名",
            f"{TODAY} 华为商城页面显示 ¥3299 为当期活动价，与首发 ¥2999 不同，价格未采信商城口径",
        ],
        data_note="九字段来源分两处，均在厂商自有域名内：屏幕/处理器/影像/电池/充电/重量/日期/价格取自 huawei.com 规格页与发布会页；容量组合取自 vmall.com 同型商品页「版本」列表（官网规格页只列 ROM 不列 RAM）。",
    ),
    dict(
        id="huawei-nova-16z", name="HUAWEI nova 16z", year=2026, type="中高端全能",
        selling="nova 16z（麒麟8020 + 6000mAh）", bestFor=["日常全能", "长续航"],
        spec="https://consumer.huawei.com/cn/phones/nova16-z/specs/", st="n16z", vt="n16z", vurl=V_N16Z,
        display="6.7 英寸 OLED · 2412 × 1084 · 120Hz",
        chip="麒麟8020",
        camera="后置 5000 万像素超高清（F1.9）+ 1200 万像素 RYYB 长焦人像防抖（F2.4，OIS）+ 红枫原色镜头；前置 5000 万像素超清人像（F2.4）",
        battery="6000mAh（典型容量）/ 5870mAh（额定容量）",
        charging="100W 有线超级快充（官方标注不支持无线充电）",
        weight="约 196.5g（含电池）",
        storage="12GB+256GB / 12GB+512GB",
        os="HarmonyOS 6.1",
        price=2699, quote="12GB+256GB",
        month="2026-06", date_display="2026年6月1日（官网发布会页 releaseDate）",
        anchors={
            "屏幕": ("n16z", "6.7 英寸", 150),
            "处理器": ("n16z", "麒麟8020", 120),
            "影像": ("n16z", "5000 万像素超高清镜头", 170),
            "电池": ("n16z", "典型容量：6000 mAh", 90),
            "充电": ("n16z", "支持最大超级快充 100 W（20V/5A）", 130),
            "重量": ("n16z", "约 196.5 g", 90),
        },
        also=["不支持无线充电规格"],
        notes=[
            f"{TODAY} 六项硬件对照华为官网 nova 16z 规格页；价格取同站 nova 16 系列发布会页产品卡（price=2699）",
            f"{TODAY} 官网规格页只列 ROM，容量组合改取华为商城同型商品页「版本」列表（12GB+256GB / 12GB+512GB）",
        ],
        data_note="九字段来源分两处，均在厂商自有域名内：屏幕/处理器/影像/电池/充电/重量/日期/价格取自 huawei.com；容量组合取自 vmall.com 商品页「版本」列表。",
    ),
]

TXT = {"n16": SPEC_N16, "n16z": SPEC_N16Z}
VM = {"n16": VM_N16, "n16z": VM_N16Z}
FKEY = {"屏幕": "display", "处理器": "chip", "影像": "camera", "电池": "battery", "充电": "charging", "重量": "weight"}


def build_fields(c: dict) -> list[dict]:
    fields = []
    for fname, key in FKEY.items():
        t, anchor, n = c["anchors"][fname]
        fields.append({
            "field": fname, "value": c[key], "valueAtAudit": c[key],
            "status": VERIFIED, "sourceUrl": c["spec"],
            "evidenceText": snip(TXT[t], anchor, n, fname), "note": "已核",
        })
    for token in c["also"]:
        if token not in TXT[c["st"]]:
            raise SystemExit(f"[中止] {c['id']} 规格页未见「{token}」")
    # 容量组合：官方规格页只有 ROM，RAM 取商城版本列表
    vm = VM[c["vt"]]
    i = vm.find("版本")
    if i < 0:
        raise SystemExit(f"[中止] {c['id']} 商城页找不到「版本」")
    ver = norm(vm[i : i + 40])
    for combo in c["storage"].split(" / "):
        if combo not in ver:
            raise SystemExit(f"[中止] {c['id']} 商城版本列表未见 {combo}（实际：{ver}）")
    fields.append({
        "field": "容量组合", "value": c["storage"], "valueAtAudit": c["storage"],
        "status": VERIFIED, "sourceUrl": c["vurl"],
        "evidenceText": f"{ver}｜官网规格页「存储」只列机身内存 ROM（{c['storage'].split('+')[-1].replace('GB','').strip()} 档），RAM 取自商城同型商品页版本列表",
        "note": "已核（RAM 来自厂商商城页，ROM 与官网规格页一致）",
    })
    # 日期
    fields.append({
        "field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "2026.06.01",
        "status": VERIFIED, "sourceUrl": E_N16,
        "evidenceText": DATE_EV, "note": "已核（官网发布会页 releaseDate）",
    })
    # 价格
    pev = card("HUAWEI nova 16z" if c["id"] == "huawei-nova-16z" else "HUAWEI nova 16", c["price"])
    fields.append({
        "field": "官方首发起售价", "value": f'¥{c["price"]:,}（{c["quote"]}）',
        "valueAtAudit": f'¥{c["price"]:,}', "status": VERIFIED, "sourceUrl": E_N16,
        "evidenceText": f'{pev}｜官网产品卡标「起」，按最小容量组合取 {c["quote"]}',
        "note": "已核（价格来自厂商官网发布会页；档位按最小容量组合口径）",
    })
    return fields, ver


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r.get("id"): r for r in records}
    todo = []
    for c in CASES:
        if c["id"] not in by_id:
            raise SystemExit(f"[中止] 找不到 {c['id']}")
        fields, ver = build_fields(c)
        todo.append((c, fields))

    for c, fields in todo:
        r = by_id[c["id"]]
        r.update({
            "name": c["name"], "year": c["year"], "type": c["type"], "market": "中国大陆正式销售",
            "display": c["display"], "chip": c["chip"], "camera": c["camera"],
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "storage": c["storage"], "os": c["os"],
            "priceCN": c["price"], "priceText": f'官方首发起售价（{c["quote"]}），非当前售价',
            "selling": c["selling"], "bestFor": c["bestFor"],
            "source": c["spec"], "sourceName": "华为中国官网规格页 + 华为商城商品页（容量组合）",
            "verified": True,
            "launchMonth": c["month"], "launchDateDisplay": c["date_display"],
            "priceType": "official_launch_msrp",
            "storageOptions": [x.strip() for x in c["storage"].split("/")],
            "chinaOfficial": True, "dataNote": c["data_note"],
            "announcementSource": E_N16, "priceSource": E_N16,
            "priceSourceName": "华为官网 nova 16 系列发布会页面（产品卡标价）",
            "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["quote"],
            "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
            "auditNotes": (r.get("auditNotes") or []) + c["notes"],
            "fieldAudit": fields, "fieldExemptions": [],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })

    need = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
    for c, fields in todo:
        names = [f["field"] for f in fields]
        assert set(names) == set(need) and len(names) == 9, (c["id"], names)
        assert all(f["status"] == VERIFIED for f in fields), c["id"]
        r = by_id[c["id"]]
        assert r["priceCN"] == c["price"] and r["verified"] and r["eligibleForRanking"]
        print(f'[ok] {c["id"]} | {c["name"]} | ¥{c["price"]} | {c["quote"]} | 九字段全官方')

    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n已写入 data/phones.json：{len(todo)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
