#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""小米 MIX Flip：从 official_source_exhausted 提档为 verified_press_price。

依据：
- 小米官网规格页（中国香港）https://www.mi.com/hk/product/xiaomi-mix-flip/specs
  快照 _huawei_probe/specs/probe/mixflip/mi_hk_specs.html
  给出屏幕/处理器/影像光学参数/电池/充电/重量/容量组合七项；
  与小米大陆官网概览页 https://www.mi.com/prod/xiaomi-mix-flip/ 的
  「第三代骁龙®8移动平台」「4780mAh小米金沙江电池」一致。
  （此前把国行 4665mAh 额定与港版 4780mAh 典型误判为地区差异，实为同一电池的两口径：
   小米官方 FAQ https://www.mi.com/hk/support/faq/details/KA-280565 明确「额定 4665mAh，典型 4780mAh」。）
- 小米官网发布新闻稿 https://www.mi.com/global/discover/article?id=3464
  快照 _huawei_probe/specs/probe/mixflip/mi_news_rendered.txt
  写明「Beijing, China, July 19, 2024 ... officially launching ... Xiaomi MIX Flip」与「starting at 5999 yuan」。
- 官方规格页仅列 12GB+512GB 一档，故容量组合取 12GB+512GB；
  对应首发价 ¥6,499 取 IT之家与新浪财经两家一致的「12GB+512GB 售价 6499 元」。

档位：8 项官网已核 + 1 项媒体价 = 9，零豁免 → verified_press_price。
运行：python scripts/audit_xiaomi_mixflip_20261229.py
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
PROBE = ROOT / "_huawei_probe" / "specs" / "probe" / "mixflip"
TODAY = "2026-12-29"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"
URL_SPECS = "https://www.mi.com/hk/product/xiaomi-mix-flip/specs"
URL_CN_OVERVIEW = "https://www.mi.com/prod/xiaomi-mix-flip/"
URL_NEWS = "https://www.mi.com/global/discover/article?id=3464"
PRICE_URLS = [
    "https://m.ithome.com/html/783030.htm",
    "https://finance.sina.com.cn/stock/relnews/hk/2024-07-20/doc-incesxkv7631704.shtml",
]

FRAGS_SPECS = [
    "處理器 Snapdragon® 8 Gen 3 行動平台",
    "儲存空間及 RAM 12GB+512GB LPDDR5X 8533Mbps + UFS 4.0",
    "內螢幕 6.86 吋 CrystalRes 1-120Hz 內螢幕 UTG 2912 x 1224，460ppi",
    "外螢幕 4.01 吋超大摺疊外螢幕",
    "重量：192 克",
    "4780mAh （典型值）電池 67W 超級快充",
    "Leica 主鏡頭 5000 萬像素 光影獵人 800 影像感應器 2.0µm 4 合 1 超級像素 ƒ/1.7 OIS 光學防手震 23 毫米等效焦距",
    "Leica 浮動長焦鏡頭 5000 萬像素 OV60A ƒ/2.0 47 毫米等效焦距",
    "32MP 螢幕內自拍鏡頭 3200 萬像素 ƒ/2.0 21 毫米等效焦距",
]
FRAGS_NEWS = [
    "Beijing, China, July 19, 2024",
    "officially launching the new Xiaomi MIX lineup",
    "starting at 5999 yuan",
]
FRAGS_PRICE = [
    "12GB+512GB 售价 6499 元",
    "12GB+512GB版本售价6499元",
]

VAL = {
    "屏幕": "内屏 6.86 英寸 CrystalRes 1-120Hz UTG（2912×1224，460ppi，3000nits 峰值）+ 外屏 4.01 英寸（1392×1208，460ppi，120Hz）",
    "处理器": "高通第三代骁龙 8 移动平台（Snapdragon 8 Gen 3，4nm，1×Cortex-X4 3.3GHz + 3×A720 3.2GHz + 2×A720 3.0GHz + 2×A520 2.3GHz，Adreno GPU）",
    "影像": "后置徕卡主摄 5000 万像素光影猎人 800 ƒ/1.7（OIS，等效 23mm）+ 徕卡浮动长焦 5000 万像素 OV60A ƒ/2.0（等效 47mm）；前置 3200 万像素 ƒ/2.0（等效 21mm）",
    "电池": "4780mAh（典型值）/ 4665mAh（额定容量，小米金沙江电池）",
    "充电": "67W 超级快充（有线，支持 PD3.0 / PD2.0 / Mi-FC 2.0）",
    "重量": "192g（玻璃版，不含内屏保护膜）；小米凤羽纤维版约 190g",
    "容量组合": "12GB+512GB（LPDDR5X 8533Mbps + UFS 4.0；大陆版另有 12GB+256GB、16GB+1TB）",
    "正式发布/开售日期": "2024年7月19日正式发布（小米官网发布新闻稿；大陆版 7月23日开售）",
    "官方首发起售价": "¥6,499（12GB+512GB）",
}

EV = {
    "屏幕": "小米官网规格页：「螢幕 內螢幕 6.86 吋 CrystalRes 1-120Hz 內螢幕 UTG 2912 x 1224，460ppi……外螢幕 4.01 吋超大摺疊外螢幕 小米龍晶玻璃 1392 x 1208，460ppi 高達 120Hz」。",
    "处理器": "小米官网规格页：「處理器 Snapdragon® 8 Gen 3 行動平台 4nm 高效能製程 CPU: 1x Cortex-X4，高達 3.3GHz……GPU: Qualcomm® Adreno™ GPU」；小米大陆官网概览页 mi.com/prod/xiaomi-mix-flip/ 同写「第三代骁龙®8移动平台」。",
    "影像": "小米官网规格页「後置鏡頭」：「Leica 主鏡頭 5000 萬像素 光影獵人 800 影像感應器 2.0µm 4 合 1 超級像素 ƒ/1.7 OIS 光學防手震 23 毫米等效焦距」「Leica 浮動長焦鏡頭 5000 萬像素 OV60A ƒ/2.0 47 毫米等效焦距」；「前置自拍鏡頭」：「3200 萬像素 ƒ/2.0 21 毫米等效焦距」。",
    "电池": "小米官网规格页「電池及充電」：「4780mAh（典型值）電池」；小米官网 FAQ KA-280565：「雙電池的額定容量相當於4665mAh，雙電池的典型容量相當於4780mAh」，与大陆 overview 页「4780mAh小米金沙江电池」一致。",
    "充电": "小米官网规格页「電池及充電」：「67W 超級快充 支援 PD3.0、PD2.0 及 Mi-FC 2.0 USB Type-C 充電接口」。",
    "重量": "小米官网规格页「尺寸」：「重量：192 克* ……重量數據是在不使用內螢幕保護貼的測試條件下取得」；大陆首发媒体报道凤羽纤维版约 190g。",
    "容量组合": "小米官网规格页「儲存空間及 RAM」：「12GB+512GB LPDDR5X 8533Mbps + UFS 4.0」（该区域官网规格页只列此一档，故价格按 12GB+512GB 对应）。",
    "正式发布/开售日期": "小米官网发布新闻稿：「Beijing, China, July 19, 2024 - Xiaomi held the 2024 Lei Jun Annual Speech at the ShouGang Stadium, officially launching the new Xiaomi MIX lineup ... Also launched, Xiaomi MIX Flip ...」。",
}

PRICE_EV = (
    "IT之家《5999 元起，小米首款小折叠屏手机 MIX Flip 发布》列「12GB+256GB 售价 5999 元 / "
    "12GB+512GB 售价 6499 元 / 16GB+1TB 售价 7299 元」；"
    "新浪财经《雷军携“小折叠”重返手机发布会》写「12GB+256GB版本为5999元、12GB+512GB版本售价6499元、"
    "16GB+1TB版本售价7299元」，两源口径完全一致。本条取与官网规格页容量组合 12GB+512GB 对应的 6499 元。"
)

SPECS = [
    {"group": "基本参数", "items": [
        ["产品名称", "Xiaomi MIX Flip"], ["发布时间", "2024年7月19日（中国大陆 7月23日开售）"],
        ["操作系统", "Xiaomi HyperOS"],
    ]},
    {"group": "尺寸与重量", "items": [
        ["展开高度", "167.5mm"], ["折叠高度", "85.54mm"], ["宽度", "74.02mm"],
        ["展开厚度", "7.6mm（下侧）| 7.8mm（上侧外屏幕）"], ["折叠厚度", "15.99mm"],
        ["重量", "192g（不含内屏保护膜）"],
    ]},
    {"group": "存储与处理器", "items": [
        ["处理器", "Snapdragon 8 Gen 3 行动平台（4nm）"],
        ["CPU", "1x Cortex-X4 3.3GHz + 3x Cortex-A720 3.2GHz + 2x Cortex-A720 3.0GHz + 2x Cortex-A520 2.3GHz"],
        ["GPU", "Qualcomm Adreno GPU"],
        ["储存空间及 RAM", "12GB+512GB LPDDR5X 8533Mbps + UFS 4.0"],
    ]},
    {"group": "屏幕", "items": [
        ["内屏幕", "6.86 吋 CrystalRes 1-120Hz 内屏幕 UTG，2912 x 1224，460ppi，峰值 3000nits"],
        ["外屏幕", "4.01 吋超大折叠外屏幕，小米龙晶玻璃，1392 x 1208，460ppi，最高 120Hz"],
    ]},
    {"group": "后置镜头", "items": [
        ["徕卡主镜头", "5000 萬像素 光影獵人 800 影像感應器，2.0µm 4 合 1 超級像素，ƒ/1.7，OIS，23 毫米等效焦距"],
        ["徕卡浮动长焦镜头", "5000 萬像素 OV60A，ƒ/2.0，47 毫米等效焦距"],
    ]},
    {"group": "前置镜头", "items": [
        ["屏幕内自拍镜头", "3200 萬像素，ƒ/2.0，21 毫米等效焦距，89.6˚ FOV"],
    ]},
    {"group": "电池与充电", "items": [
        ["电池", "4780mAh（典型值）/ 4665mAh（额定容量）"],
        ["有线充电", "67W 超级快充，支援 PD3.0、PD2.0 及 Mi-FC 2.0"],
    ]},
]


def norm(raw: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw))).strip()


def main() -> int:
    snap_specs = norm((PROBE / "mi_hk_specs.html").read_text(encoding="utf-8", errors="ignore"))
    snap_news = norm((PROBE / "mi_news_rendered.txt").read_text(encoding="utf-8", errors="ignore"))
    snap_i = norm((PROBE / "ithome.txt").read_text(encoding="utf-8", errors="ignore"))
    snap_s = norm((PROBE / "sina.txt").read_text(encoding="utf-8", errors="ignore"))
    for f in FRAGS_SPECS:
        if f not in snap_specs:
            raise SystemExit(f"[中止] 小米官网规格页快照未命中：{f!r}")
    for f in FRAGS_NEWS:
        if f not in snap_news:
            raise SystemExit(f"[中止] 小米官网发布新闻稿快照未命中：{f!r}")
    if FRAGS_PRICE[0] not in snap_i or FRAGS_PRICE[1] not in snap_s:
        raise SystemExit("[中止] IT之家/新浪财经价格快照未命中")
    for u in PRICE_URLS:
        if not u.startswith("https://"):
            raise SystemExit(f"[中止] 媒体价来源非 https：{u}")

    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data["phones"] if isinstance(data, dict) and "phones" in data else data
    rec = next((r for r in records if r.get("id") == "xia-mixflip"), None)
    if rec is None:
        raise SystemExit("[中止] 找不到 xia-mixflip")

    fa = [{
        "field": fname, "value": VAL[fname], "valueAtAudit": VAL[fname],
        "status": VERIFIED,
        "sourceUrl": URL_NEWS if fname == "正式发布/开售日期" else URL_SPECS,
        "evidenceText": EV[fname],
        "note": (
            "已核（小米官网发布新闻稿原文，2024-07-19 正式发布）"
            if fname == "正式发布/开售日期"
            else "已核（小米官网规格页原文；与大陆官网概览页 mi.com/prod/xiaomi-mix-flip/ 交叉一致，"
                 "电池 4780mAh 典型 / 4665mAh 额定为同一电池两口径，非地区差异）"
        ),
    } for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期"]]
    fa.append({
        "field": "官方首发起售价", "value": VAL["官方首发起售价"], "valueAtAudit": VAL["官方首发起售价"],
        "status": PRESS, "sourceUrl": PRICE_URLS[0], "sourceUrls": PRICE_URLS,
        "evidenceText": PRICE_EV,
        "note": "媒体口径（小米官网规格页只列容量不列售价，官方新闻稿仅写「5999元起」未映射 SKU；IT之家与新浪财经两家一致确认 12GB+512GB 档 ¥6,499）",
    })

    rec.pop("blockedReason", None)
    rec.pop("blockedCheckedAt", None)
    rec.update({
        "display": VAL["屏幕"], "chip": VAL["处理器"], "camera": VAL["影像"],
        "battery": VAL["电池"], "charging": VAL["充电"], "weight": VAL["重量"],
        "storage": VAL["容量组合"],
        "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+1TB"],
        "os": "Xiaomi HyperOS",
        "priceCN": 6499, "priceType": "press_reported_launch",
        "priceText": "发布会口径首发价 ¥6,499（12GB+512GB；大陆版 12GB+256GB 为 ¥5,999、16GB+1TB 为 ¥7,299），非当前售价",
        "selling": "小米首款小折叠屏，4.01 英寸全尺寸外屏 + 6.86 英寸内屏，第三代骁龙 8，徕卡双摄，4780mAh + 67W",
        "bestFor": ["便携折叠", "拍照视频", "日常全能"],
        "source": URL_SPECS, "sourceName": "小米官网规格页（中国香港；与大陆官网概览页交叉一致）",
        "verified": True, "launchMonth": "2024-07", "launchDateDisplay": VAL["正式发布/开售日期"],
        "announcementSource": URL_NEWS, "priceSource": PRICE_URLS[0],
        "priceSourceName": "IT之家 / 新浪财经（发布会首发价，两源交叉，对应 12GB+512GB）",
        "quoteTargetStorage": "12GB+512GB",
        "quoteTargetStorageReason": "官网规格页列 12GB+512GB，且 IT之家与新浪财经均明确该档首发价 6499 元。",
        "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported",
        "parameterAuditStatus": "verified",
        "specSource": URL_SPECS, "specSourceName": "小米官网规格页（中国香港）",
        "specFieldCount": sum(len(g["items"]) for g in SPECS), "specCollectedAt": TODAY,
        "specs": SPECS, "fieldAudit": fa, "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "dataNote": f"{TODAY} 提档复审：纠错此前把国行 4665mAh（额定）与官网 4780mAh（典型）误判为地区差异；"
                    f"大陆官网概览页可交叉确认第三代骁龙8与 4780mAh，完整规格取同厂商官网（中国香港）规格页，"
                    f"发布日期取小米官网发布新闻稿；按官网规格页 12GB+512GB 档对齐 IT之家与新浪财经一致的 ¥6,499，零豁免。",
    })
    sa = rec.get("sourceAudit")
    if isinstance(sa, dict):
        sa["officialSpecSource"] = URL_SPECS
        sa["launchOrPriceSource"] = URL_NEWS
        sa["checkedAt"] = TODAY
    notes = list(rec.get("auditNotes") or [])
    notes.append(
        f"{TODAY} 提档复审：此前被误判的「港版 4780mAh vs 国行 4665mAh」实为典型/额定两口径（小米官方 FAQ KA-280565 明示）；"
        f"小米官网规格页（中国香港）给出 6.86\"/4.01\" 双屏、Snapdragon 8 Gen 3、徕卡 F1.7+F2.0、4780mAh+67W、192g、12GB+512GB，"
        f"小米官网新闻稿确认 2024-07-19 发布；价格按 12GB+512GB 取 IT之家与新浪财经一致报道 ¥6,499 → "
        f"从 official_source_exhausted 改为 verified_press_price。"
    )
    rec["auditNotes"] = notes
    (DETAIL / "xia-mixflip.json").write_text(
        json.dumps({"specs": SPECS, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("[OK] xia-mixflip 小米 MIX Flip：verified_press_price，¥6,499（12GB+512GB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
