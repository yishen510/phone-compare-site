"""华为旗舰 5 台入库：Mate 90 Pro Max / Mate 90 RS / Mate XT 2 / Mate X7 / Mate 80 RS。

为什么这轮能直接上「九字段全官方」档（auditStatus=verified）：
  前几轮华为只有 20 台过审，卡点全在价格——官网规格页不给价、商城给的是活动价。
  这轮发现华为两条官方价格口径：
    1) 2024–2025 老版发布会页（/cn/press/events/<年>/<slug>/）页面里直接有产品卡
       <span class="series-item-price_origin">￥XXXX 起</span>，静态 HTML 可抓；
    2) 2026 新版发布会页改成 JSON 组件，"productTitle" 后面紧跟 "productData":{"price":"XXXX"}，
       实测值与该系列媒体口径的「起售价」逐位一致（Mate 90=5999、Mate 90 Pro=6999 已由前轮媒体档佐证）。
  两条都属厂商自有域名，价格不必再借媒体，直接 verified。

日期口径：发布会页自带 releaseDate（data-config 属性）或可见文案「发布会 2025.11.25」，
  取该场发布会日期登记为「正式发布/开售日期」，evidenceText 逐字引用页面原文。

本脚本只改 data/phones.json；index.html 与 data/detail/*.json 由后续流水线派生。
任何一条 token 对不上就整体中止，不写盘。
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

E_M90 = "https://consumer.huawei.com/cn/press/events/2026/huawei-mate-90-series-and-all-scenario-new-product-launch-event/"
E_XT2 = "https://consumer.huawei.com/cn/press/events/2026/harmonyos-7-and-huawei-mate-xt-2-and-all-scenario-new-product-launch-event/"
E_M80 = "https://consumer.huawei.com/cn/press/events/2025/huawei-mate-80-series-mate-x7-and-all-scenario-new-product-launch-event/"

F_M90PM = "https://consumer.huawei.com/cn/phones/mate90-pro-max/specs/"
F_M90RS = "https://consumer.huawei.com/cn/phones/mate90-rs-ultimate-design/specs/"
F_XT2 = "https://consumer.huawei.com/cn/phones/mate-xt-2-ultimate-design/specs/"
F_X7 = "https://consumer.huawei.com/cn/phones/mate-x7/specs/"
F_M80RS = "https://consumer.huawei.com/cn/phones/mate80-rs-ultimate-design/specs/"

HTML_M90 = PROBE / "2026_huawei-mate-90-series-and-all-scenario-new-product-launch-event.html"
HTML_XT2 = PROBE / "2026_harmonyos-7-and-huawei-mate-xt-2-and-all-scenario-new-product-launch-event.html"
HTML_M80 = PROBE / "2025_huawei-mate-80-series-mate-x7-and-all-scenario-new-product-launch-event.html"

TXT = {
    "m90pm": PROBE / "specs" / "mate90-pro-max.txt",
    "m90rs": PROBE / "specs" / "mate90-rs-ultimate-design.txt",
    "xt2": PROBE / "specs" / "mate-xt-2-ultimate-design.txt",
    "x7": PROBE / "specs" / "mate-x7.txt",
    "m80rs": PROBE / "specs" / "mate80-rs-ultimate-design.txt",
}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def read(p: Path, min_chars: int = 2000) -> str:
    if not p.exists() or p.stat().st_size < min_chars:
        raise SystemExit(f"[中止] 渲染落盘缺失或空壳：{p}（{p.stat().st_size if p.exists() else 0} 字节）")
    return norm(p.read_text(encoding="utf-8", errors="ignore"))


def snip(txt: str, start: str, n: int = 170, what: str = "") -> str:
    i = txt.find(start)
    if i < 0:
        raise SystemExit(f"[中止] 规格页原文找不到锚点「{start}」{('（' + what + '）') if what else ''}")
    return txt[i : i + n]


def card_price_json(txt: str, title_prefix: str, price: str) -> str:
    """2026 版发布会页：productTitle 后 900 字内必须出现 "price":"<price>"。"""
    i = txt.find('"productTitle":"' + title_prefix + '"')
    if i < 0:
        raise SystemExit(f"[中止] 发布会页找不到产品卡「{title_prefix}」")
    win = txt[i : i + 900]
    if f'"price":"{price}"' not in win:
        raise SystemExit(f"[中止] 产品卡「{title_prefix}」900 字内未见 \"price\":\"{price}\"")
    return norm(txt[i : i + 260])


def card_price_attr(txt: str, title: str, price: str) -> str:
    """2025 版发布会页：data-title 后 2000 字内必须出现 data-productprice 与「￥price 起」。"""
    i = txt.find('data-title="' + title)
    if i < 0:
        raise SystemExit(f"[中止] 发布会页找不到产品卡「{title}」")
    win = txt[i : i + 2000]
    if f'data-productprice="{price}"' not in win:
        raise SystemExit(f"[中止] 产品卡「{title}」未见 data-productprice=\"{price}\"")
    if f"￥{price} 起" not in win:
        raise SystemExit(f"[中止] 产品卡「{title}」未见可见价「￥{price} 起」")
    return f'产品卡 data-title="{title}"｜data-productprice="{price}"｜页面可见文案「￥{price} 起」'


SPEC_TEXT = {k: read(v) for k, v in TXT.items()}
EV_M90 = norm(html.unescape(HTML_M90.read_text(encoding="utf-8", errors="ignore")))
EV_XT2 = norm(html.unescape(HTML_XT2.read_text(encoding="utf-8", errors="ignore")))
EV_M80 = norm(html.unescape(HTML_M80.read_text(encoding="utf-8", errors="ignore")))


def date_ev(page_txt: str, token: str, url_note: str) -> str:
    if token not in page_txt:
        raise SystemExit(f"[中止] 发布会页未见日期 token「{token}」")
    i = page_txt.find(token)
    return norm(page_txt[max(0, i - 120) : i + 40])


# ——— 每台机的九字段：值 + 证据锚点 ———
# ev = (源文本 key, 锚点, 截取长度)
CASES = [
    dict(
        id="hua-mate90pm", name="HUAWEI Mate 90 Pro Max", year=2026, type="全能旗舰",
        selling="Mate 90 系列顶级影像旗舰", bestFor=["拍照视频", "日常全能"],
        spec=F_M90PM, spec_txt="m90pm", ev_page=E_M90, page_txt=EV_M90,
        display="6.9 英寸 双层 OLED · 2848 × 1320 · 1-120Hz LTPO",
        chip="麒麟9050 Pro",
        camera="后置 5000 万像素超高动态摄像头（F1.4-F4.0 光圈，OIS，RYYB）+ 4000 万像素超广角（F2.2，RYYB）+ 超大底 2 亿长焦（F2.6，OIS，长焦微距，RYYB）+ 第三代红枫原色摄像头；前置 1300 万像素超广角（F2.0，AF）+ 3D 深感摄像头",
        battery="6800mAh（典型值）/ 6615mAh（额定）",
        charging="100W 有线超级快充 / 50W 无线超级快充",
        weight="约 234g（标准版）/ 约 235g（典藏版）",
        storage="12GB+512GB / 12GB+1TB / 16GB+512GB / 16GB+1TB",
        os="HarmonyOS 7.0",
        price=9499, quote="12GB+512GB", price_mode="json", price_title="HUAWEI Mate 90 Pro Max",
        date_token='"releaseDate":"2026.10.01"', launch_month="2026-10",
        date_display="2026年10月1日（官网发布会页 releaseDate）",
        anchors={
            "屏幕": ("m90pm", "6.9 英寸", 150),
            "处理器": ("m90pm", "麒麟9050 Pro", 130),
            "影像": ("m90pm", "5000 万像素超高动态", 190),
            "电池": ("m90pm", "6800 mAh", 60),
            "充电": ("m90pm", "100 W（20V/5A）", 150),
            "重量": ("m90pm", "约 234 g", 90),
            "容量组合": ("m90pm", "12 GB / 16 GB RAM", 70),
        },
        notes=[
            f"{TODAY} 九字段逐条对照华为官网规格页；价格取同站 Mate 90 系列发布会页产品卡 JSON（price=9499），未借媒体口径",
            f"{TODAY} 处理器格官网同时列出「麒麟9050 Pro」与「麒麟9050」两行、未标明容量对应关系，本站按首行登记主型号并在 dataNote 标注",
            f"{TODAY} 官网把「标准版」与「典藏版」分列：标准版 12/16GB + 512GB/1TB，典藏版 16GB + 512GB/1TB。本条为 Mate 90 Pro Max 标准版，容量组合按标准版 RAM 与 ROM 交叉登记",
        ],
        data_note="九字段来自华为官网规格页与 Mate 90 系列发布会页（均在 huawei.com 域内）。官网处理器格对标准版同时列出麒麟9050 Pro 与麒麟9050，未标明容量对应关系，本站取首行麒麟9050 Pro。典藏版另列 16GB+512GB/1TB，不在本条容量组合内。",
    ),
    dict(
        id="hua-mate90rs", name="HUAWEI Mate 90 RS 非凡大师", year=2026, type="顶级全能旗舰",
        selling="Mate 90 系列 RS 非凡大师（高亮钛中框）", bestFor=["拍照视频", "日常全能", "大屏办公"],
        spec=F_M90RS, spec_txt="m90rs", ev_page=E_M90, page_txt=EV_M90,
        display="6.9 英寸 双层 OLED · 2848 × 1320 · 1-120Hz LTPO",
        chip="麒麟9050 Pro",
        camera="后置 5000 万像素超高动态摄像头（F1.4-F4.0 光圈，OIS，RYYB）+ 4000 万像素超广角（F2.2，RYYB）+ 超大底 2 亿长焦（F2.6，OIS，长焦微距，RYYB）+ 第三代红枫原色摄像头；前置 1300 万像素超广角（F2.0，AF）+ 3D 深感摄像头",
        battery="6800mAh（典型值）/ 6615mAh（额定）",
        charging="100W 有线超级快充 / 50W 无线超级快充",
        weight="约 248g（含电池）",
        storage="16GB+512GB / 16GB+1TB / 16GB+2TB",
        os="HarmonyOS 7.0",
        price=12999, quote="16GB+512GB", price_mode="json", price_title="HUAWEI Mate 90 RS",
        date_token='"releaseDate":"2026.10.01"', launch_month="2026-10",
        date_display="2026年10月1日（官网发布会页 releaseDate）",
        anchors={
            "屏幕": ("m90rs", "6.9 英寸", 150),
            "处理器": ("m90rs", "麒麟9050 Pro", 130),
            "影像": ("m90rs", "5000 万像素超高动态", 190),
            "电池": ("m90rs", "6800 mAh", 60),
            "充电": ("m90rs", "100 W（20V/5A）", 150),
            "重量": ("m90rs", "约 248 g", 90),
            "容量组合": ("m90rs", "16 GB RAM", 90),
        },
        notes=[
            f"{TODAY} 九字段逐条对照华为官网 RS 规格页；价格取同站 Mate 90 系列发布会页产品卡 JSON（price=12999），未借媒体口径",
            f"{TODAY} 前值（ZOL 口径）容量组合写作「16GB+512GB / 16GB+2TB」，漏了官网列出的 1TB 档，本轮按官网改正",
        ],
        data_note="九字段来自华为官网 RS 非凡大师规格页与 Mate 90 系列发布会页。官网容量为 16GB RAM + 512GB/1TB/2TB ROM，三档并存。",
    ),
    dict(
        id="hua-matext2", name="HUAWEI Mate XT 2 非凡大师", year=2026, type="折叠屏旗舰",
        selling="华为第二代三折叠，10.2 英寸三屏态", bestFor=["大屏办公", "拍照视频", "日常全能"],
        spec=F_XT2, spec_txt="xt2", ev_page=E_XT2, page_txt=EV_XT2,
        display="三屏态 10.2 英寸 / 折叠态 6.5 英寸 OLED · 内屏 2232 × 3184 · 外屏 2442 × 1140（外屏 1-120Hz、内屏 1-90Hz LTPO）",
        chip="麒麟9050 Pro",
        camera="后置 5000 万像素超高动态范围摄像头（F1.49-F4.0 连续可变光圈，OIS，RYYB，1/1.28 英寸）+ 4000 万像素超广角（F2.2，RYYB）+ 5000 万像素超大光圈潜望长焦（F2.2，RYYB，OIS）+ 第三代红枫原色摄像头；前置内屏/外屏均为 800 万像素超广角（F2.4）",
        battery="5600mAh（典型值）/ 5450mAh（额定）",
        charging="66W 有线超级快充 / 50W 无线超级快充",
        weight="约 299g（含电池；含屏幕表面层约 304g）",
        storage="16GB+256GB / 16GB+512GB / 16GB+1TB",
        os="HarmonyOS 7.0",
        price=19999, quote="16GB+256GB", price_mode="json", price_title="HUAWEI Mate XT 2 非凡大师",
        date_token='"releaseDate":"2026.09.07"', launch_month="2026-09",
        date_display="2026年9月7日（官网发布会页 releaseDate）",
        anchors={
            "屏幕": ("xt2", "折叠态：6.5 英寸", 190),
            "处理器": ("xt2", "麒麟9050 Pro", 130),
            "影像": ("xt2", "5000 万像素超高动态范围摄像头", 200),
            "电池": ("xt2", "5600 mAh", 60),
            "充电": ("xt2", "66 W（11V/6A）", 150),
            "重量": ("xt2", "约 299 克", 110),
            "容量组合": ("xt2", "16 GB RAM + 256 GB", 70),
        },
        notes=[
            f"{TODAY} 九字段逐条对照华为官网 Mate XT 2 规格页；价格取同站 2026 鸿蒙 7 + Mate XT 2 发布会页产品卡 JSON（price=19999）",
            f"{TODAY} 官网另列「灵盾防窥屏」16GB+512GB/1TB 与「手写笔套装（灵盾防窥屏）」16GB+2TB，均属同型号不同套装，本条按标准三档登记",
        ],
        data_note="九字段来自华为官网 Mate XT 2 规格页与 2026 鸿蒙 7 暨 Mate XT 2 发布会页。灵盾防窥屏版本与手写笔套装版本容量另列，不并本条。",
    ),
    dict(
        id="hua-matex7", name="HUAWEI Mate X7", year=2025, type="折叠屏旗舰",
        selling="Mate 系列大折叠（8 英寸内屏）", bestFor=["大屏办公", "日常全能"],
        spec=F_X7, spec_txt="x7", ev_page=E_M80, page_txt=EV_M80,
        display="内屏 8 英寸 / 外屏 6.49 英寸 可折叠 OLED · 内 2416 × 2210 · 外 2444 × 1080 · 1-120Hz LTPO",
        chip="麒麟9030 Pro",
        camera="后置 5000 万像素超高动态摄像头（F1.49-F4.0 十档物理可变光圈，RYYB，OIS）+ 4000 万像素超广角（F2.2，RYYB）+ 5000 万像素长焦微距（F2.2，RYYB，OIS）+ 第二代红枫原色摄像头；前置内屏 800 万（F2.2）/ 外屏 800 万（F2.4）",
        battery="5525mAh（典型值）/ 5395mAh（额定）；典藏版 5600mAh",
        charging="66W 有线超级快充 / 50W 无线超级快充",
        weight="约 235g（标准版）/ 约 236g（典藏版）",
        storage="12GB+256GB / 12GB+512GB",
        os="HarmonyOS 6.0",
        price=12999, quote="12GB+256GB", price_mode="attr", price_title="HUAWEI Mate X7",
        date_token="2025.11.25", launch_month="2025-11",
        date_display="2025年11月25日（官网发布会页可见文案「发布会 2025.11.25」）",
        anchors={
            "屏幕": ("x7", "内屏：8 英寸", 190),
            "处理器": ("x7", "麒麟9030 Pro", 150),
            "影像": ("x7", "5000 万像素超高动态摄像头（F1.49", 200),
            "电池": ("x7", "5525 mAh（典型值）", 110),
            "充电": ("x7", "66 W（11V/6A）", 150),
            "重量": ("x7", "约 235 g", 100),
            "容量组合": ("x7", "12 GB RAM + 256 GB", 70),
        },
        notes=[
            f"{TODAY} 九字段逐条对照华为官网 Mate X7 规格页；价格取同站 2025 Mate 80 系列｜Mate X7 发布会页产品卡（data-productprice=12999，页面可见「￥12999 起」）",
            f"{TODAY} 前值容量组合只写「12GB+512GB」，官网标准版为 12GB+256GB/512GB 两档，本轮按官网改正；典藏版 16GB+512GB/1TB 与 20GB+1TB 手写笔套装另计",
        ],
        data_note="九字段来自华为官网 Mate X7 规格页与 2025 年 Mate 80 系列暨 Mate X7 发布会页。典藏版（16GB+512GB/1TB）与 20GB+1TB 手写笔套装容量另列，不并本条。",
    ),
    dict(
        id="hua-mate80rs", name="HUAWEI Mate 80 RS 非凡大师", year=2025, type="全能旗舰",
        selling="Mate 80 系列 RS 非凡大师（高亮钛中框）", bestFor=["拍照视频", "日常全能"],
        spec=F_M80RS, spec_txt="m80rs", ev_page=E_M80, page_txt=EV_M80,
        display="6.9 英寸 双层 OLED · 2848 × 1320 · 1-120Hz LTPO",
        chip="麒麟9030 Pro",
        camera="后置 5000 万像素超高动态（F1.4-F4.0，OIS，RYYB）+ 4000 万像素超广角（F2.2，RYYB）+ 5000 万像素超聚光微距长焦（F2.1，OIS，RYYB）+ 5000 万像素超长焦（F3.2，OIS，RYYB）+ 第二代红枫原色摄像头；前置 1300 万像素超广角（F2.0，AF）+ 3D 深感摄像头",
        battery="6000mAh（典型值）/ 5870mAh（额定）",
        charging="100W 有线超级快充 / 80W 无线超级快充",
        weight="约 249g（含电池）",
        storage="20GB+512GB / 20GB+1TB",
        os="HarmonyOS 6.0",
        price=11999, quote="20GB+512GB", price_mode="attr", price_title="HUAWEI Mate 80 RS",
        date_token="2025.11.25", launch_month="2025-11",
        date_display="2025年11月25日（官网发布会页可见文案「发布会 2025.11.25」）",
        anchors={
            "屏幕": ("m80rs", "6.9 英寸", 150),
            "处理器": ("m80rs", "麒麟9030 Pro", 150),
            "影像": ("m80rs", "5000 万像素超高动态摄像头", 210),
            "电池": ("m80rs", "6000 mAh", 60),
            "充电": ("m80rs", "100 W（20V/5A）", 150),
            "重量": ("m80rs", "约 249 g", 90),
            "容量组合": ("m80rs", "20 GB RAM", 110),
        },
        notes=[
            f"{TODAY} 九字段逐条对照华为官网 RS 规格页；价格取同站 2025 Mate 80 系列发布会页产品卡（data-productprice=11999，页面可见「￥11999 起」）",
            f"{TODAY} 前值 chip 写作「麒麟 9030 系列（以官方型号页为准）」、容量只写「20GB+512GB」，本轮按官网原文改为「麒麟9030 Pro」与两档容量",
        ],
        data_note="九字段来自华为官网 Mate 80 RS 非凡大师规格页与 2025 年 Mate 80 系列发布会页。",
    ),
]


def build_fields(c: dict) -> list[dict]:
    fields = []
    for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
        key, anchor, n = c["anchors"][fname]
        ev = snip(SPEC_TEXT[key], anchor, n, fname)
        fields.append({
            "field": fname,
            "value": c[{"屏幕": "display", "处理器": "chip", "影像": "camera", "电池": "battery",
                        "充电": "charging", "重量": "weight", "容量组合": "storage"}[fname]],
            "valueAtAudit": c[{"屏幕": "display", "处理器": "chip", "影像": "camera", "电池": "battery",
                               "充电": "charging", "重量": "weight", "容量组合": "storage"}[fname]],
            "status": VERIFIED,
            "sourceUrl": c["spec"],
            "evidenceText": ev,
            "note": "已核",
        })

    # 日期
    dev = date_ev(c["page_txt"], c["date_token"], c["ev_page"])
    fields.append({
        "field": "正式发布/开售日期",
        "value": c["date_display"],
        "valueAtAudit": c["date_token"],
        "status": VERIFIED,
        "sourceUrl": c["ev_page"],
        "evidenceText": dev,
        "note": "已核（官网发布会页自带日期，逐字引用）",
    })

    # 价格
    if c["price_mode"] == "json":
        pev = card_price_json(c["page_txt"], c["price_title"], str(c["price"]))
    else:
        pev = card_price_attr(c["page_txt"], c["price_title"], str(c["price"]))
    fields.append({
        "field": "官方首发起售价",
        "value": f'¥{c["price"]:,}（{c["quote"]}）',
        "valueAtAudit": f'¥{c["price"]:,}',
        "status": VERIFIED,
        "sourceUrl": c["ev_page"],
        "evidenceText": f'{pev}｜报价档口径：官网产品卡标「起」，按最小容量组合取 {c["quote"]}',
        "note": "已核（价格来自厂商官网发布会页；档位对应关系按最小容量组合口径）",
    })
    return fields


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r.get("id"): r for r in records}
    todo = []
    for c in CASES:
        if c["id"] not in by_id:
            raise SystemExit(f"[中止] data/phones.json 里没有 {c['id']}")
        fields = build_fields(c)  # 先全部校验通过，再落盘
        todo.append((c, fields))

    for c, fields in todo:
        r = by_id[c["id"]]
        r.update({
            "name": c["name"], "year": c["year"], "type": c["type"], "market": "中国大陆正式销售",
            "display": c["display"], "chip": c["chip"], "camera": c["camera"],
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "storage": c["storage"], "os": c["os"],
            "priceCN": c["price"],
            "priceText": f'官方首发起售价（{c["quote"]}），非当前售价',
            "selling": c["selling"], "bestFor": c["bestFor"],
            "source": c["spec"], "sourceName": "华为中国官网规格页",
            "verified": True,
            "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "priceType": "official_launch_msrp",
            "storageOptions": [x.strip() for x in c["storage"].split("/")],
            "chinaOfficial": True,
            "dataNote": c["data_note"],
            "announcementSource": c["ev_page"],
            "priceSource": c["ev_page"],
            "priceSourceName": "华为官网发布会页面（产品卡标价）",
            "scoreMethod": "heuristic_preliminary",
            "quoteTargetStorage": c["quote"],
            "auditStatus": "verified",
            "priceAuditStatus": "verified",
            "parameterAuditStatus": "verified",
            "auditNotes": (r.get("auditNotes") or []) + c["notes"],
            "fieldAudit": fields,
            "fieldExemptions": [],
            "eligibleForRanking": True,
            "eligibleForRecommendation": True,
        })

    # 自检：九字段齐全 + 状态一致
    for c, fields in todo:
        r = by_id[c["id"]]
        names = [f["field"] for f in fields]
        need = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
        assert set(names) == set(need) and len(names) == 9, (c["id"], names)
        assert all(f["status"] == VERIFIED for f in fields), c["id"]
        assert r["priceCN"] == c["price"] and r["priceType"] == "official_launch_msrp"
        assert r["eligibleForRanking"] and r["eligibleForRecommendation"] and r["verified"]
        print(f'[ok] {c["id"]} | {c["name"]} | ¥{c["price"]} | {c["quote"]} | 九字段全官方')

    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n已写入 data/phones.json：{len(todo)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
