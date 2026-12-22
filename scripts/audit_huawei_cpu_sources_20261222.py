# -*- coding: utf-8 -*-
"""华为 7 台处理器来源补齐（2026-12-22，第二轮）：
- nova 14 / nova 14 Pro：取华为香港官网规格页原文（同厂商域名官方页面，逐字引用）
- Mate 70 / Mate 70 Pro / Mate 70 Pro+ / nova 14 Ultra / 畅享 70X：
  华为中国大陆官网仍无处理器原文，按政策第三方参数不作入场依据，
  但把可交叉核对的第三方来源（媒体 / 词条）写进 fieldAudit 作参考，状态记
  cross_checked_secondary_source，note 写明「规格页无『处理器』条目」与「不满足处理器取证例外，整机仍待审」。

依据（2026-12-22 实抓校验）：
  - https://consumer.huawei.com/hk/phones/nova14/specs/      「處理器 Kirin 8000 octa-core」
  - https://consumer.huawei.com/hk/phones/nova14-pro/specs/  「處理器 Kirin 8020 octa-core」
  - https://finance.sina.cn/tech/2024-12-05/detail-incyksvt3078465.d.html
      「Mate 70搭载了今年上半年中期改款的麒麟9010……Mate 70 Pro/Pro+/RS则首发麒麟9020」
  - https://m.ithome.com/html/815614.htm 「新一代麒麟 9020 芯片」
  - https://news.pconline.com.cn/1927/19277993.html 「nova 14标准版搭载麒麟8000，nova 14 Pro和nova 14 Ultra搭载麒麟8020」
  - https://www.ithome.com/0/822/89.htm 「麒麟 8000A」；https://ku.ithome.com/shareproduct/46199 「处理器 华为海思 麒麟8000A」
  - https://baike.baidu.com/item/HUAWEI%20Mate%2070/64325200 「CPU型号 麒麟9010」
  - https://baike.baidu.com/item/HUAWEI%20nova%2014/65682291 「nova 14 Pro与nova 14 Ultra搭载麒麟8020芯片」
"""
from __future__ import annotations

import gzip
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-22"
VERIFIED = "verified_official_page_reviewed"
SECONDARY = "cross_checked_secondary_source"

HK14 = "https://consumer.huawei.com/hk/phones/nova14/specs/"
HK14P = "https://consumer.huawei.com/hk/phones/nova14-pro/specs/"
SINA = "https://finance.sina.cn/tech/2024-12-05/detail-incyksvt3078465.d.html"
ITHOME_MATE = "https://m.ithome.com/html/815614.htm"
PCONLINE_NOVA = "https://news.pconline.com.cn/1927/19277993.html"
ITHOME_CX_NEWS = "https://www.ithome.com/0/822/89.htm"
ITHOME_CX_DB = "https://ku.ithome.com/shareproduct/46199"
BAIKE_MATE70 = "https://baike.baidu.com/item/HUAWEI%20Mate%2070/64325200"
BAIKE_NOVA14 = "https://baike.baidu.com/item/HUAWEI%20nova%2014/65682291"

OFFICIAL_CASES = {
    "hua-nova14": {
        "chip": "麒麟 8000",
        "value": "麒麟 8000（Kirin 8000 octa-core）",
        "url": HK14,
        "quote": "處理器 Kirin 8000 octa-core",
        "note": (
            "规格页无『处理器』条目（华为中国大陆官网从「玻璃类型」直接跳到「操作系统」）。"
            "处理器取同厂商官网（华为香港）规格页原文「處理器 Kirin 8000 octa-core」；"
            "该页为港版 nova 14（型号 TLR-LX9、系统 EMUI 14.2），国行为 TLR-AL00、HarmonyOS 5.0，"
            "区域版本不同但同型号名，芯片型号一致；第三方太平洋科技稿「nova 14标准版搭载麒麟8000」同口径。"
        ),
    },
    "hua-nova14p": {
        "chip": "麒麟 8020",
        "value": "麒麟 8020（Kirin 8020 octa-core）",
        "url": HK14P,
        "quote": "處理器 Kirin 8020 octa-core",
        "note": (
            "规格页无『处理器』条目（华为中国大陆官网从「玻璃类型」直接跳到「操作系统」）。"
            "处理器取同厂商官网（华为香港）规格页原文「處理器 Kirin 8020 octa-core」；"
            "该页为港版 nova 14 Pro（系统 EMUI 15.0），国行为 HarmonyOS 5.0，"
            "区域版本不同但同型号名，芯片型号一致；第三方太平洋科技稿「nova 14 Pro和nova 14 Ultra搭载麒麟8020」同口径。"
        ),
    },
}

SECONDARY_CASES = {
    "hua-mate70": {
        "chip": "麒麟 9010",
        "value": "麒麟 9010",
        "sources": [
            (SINA, "Mate 70搭载了今年上半年中期改款的麒麟9010，也就是和华为Pura 70系列一样。"),
            (BAIKE_MATE70, "CPU型号 麒麟9010"),
        ],
        "ev": "新浪科技（快科技稿）2024-12-05：「Mate 70搭载了今年上半年中期改款的麒麟9010，也就是和华为Pura 70系列一样。Mate 70 Pro/Pro+/RS则首发麒麟9020」；百度百科词条 CPU型号：麒麟9010",
    },
    "hua-mate70p": {
        "chip": "麒麟 9020",
        "value": "麒麟 9020",
        "sources": [
            (SINA, "Mate 70 Pro/Pro+/RS则首发麒麟9020"),
            (ITHOME_MATE, "新一代麒麟 9020 芯片"),
        ],
        "ev": "新浪科技（快科技稿）2024-12-05：「Mate 70 Pro/Pro+/RS则首发麒麟9020」；IT之家 2024-12-04：「得益于原生鸿蒙操作系统和新一代麒麟 9020 芯片的加持」",
    },
    "hua-mate70pp": {
        "chip": "麒麟 9020",
        "value": "麒麟 9020",
        "sources": [
            (SINA, "Mate 70 Pro/Pro+/RS则首发麒麟9020"),
            (ITHOME_MATE, "新一代麒麟 9020 芯片"),
        ],
        "ev": "新浪科技（快科技稿）2024-12-05：「Mate 70 Pro/Pro+/RS则首发麒麟9020」；IT之家 2024-12-04：「得益于原生鸿蒙操作系统和新一代麒麟 9020 芯片的加持」",
    },
    "huawei-z21292128093": {
        "chip": "麒麟 8020",
        "value": "麒麟 8020",
        "sources": [
            (PCONLINE_NOVA, "nova 14 Pro和nova 14 Ultra搭载麒麟8020"),
            (BAIKE_NOVA14, "nova 14 Pro与nova 14 Ultra搭载麒麟8020芯片"),
        ],
        "ev": "太平洋科技 2025-05-19：「其中nova 14标准版搭载麒麟8000，nova 14 Pro和nova 14 Ultra搭载麒麟8020」；百度百科 nova 14 词条：「nova 14 Pro与nova 14 Ultra搭载麒麟8020芯片」",
    },
    "huawei-changxiang-70x": {
        "chip": "麒麟 8000A",
        "value": "麒麟 8000A",
        "sources": [
            (ITHOME_CX_DB, "处理器 华为海思 麒麟8000A"),
            (ITHOME_CX_NEWS, "预计首发麒麟 8000A"),
        ],
        "ev": "IT之家产品百科：处理器 华为海思 麒麟8000A 六核；IT之家 2025-01-03 发布稿：「SoC：爆料为首发麒麟 8000A 平台」（发布时口径为爆料/预计）",
    },
}


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"})
    r = urllib.request.urlopen(req, timeout=25)
    raw = r.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    for enc in ("utf-8", "gbk"):
        try:
            return raw.decode(enc)
        except Exception:
            pass
    return raw.decode("utf-8", "ignore")


def norm_text(raw: str) -> str:
    txt = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return re.sub(r"\s+", " ", txt)


def main() -> int:
    # 1) 抓取校验：官网港版规格页与媒体原文必须仍含所引句子
    checks = [(HK14, "處理器 Kirin 8000 octa-core"), (HK14P, "處理器 Kirin 8020 octa-core")]
    for c in SECONDARY_CASES.values():
        for s_url, s_quote in c["sources"]:
            # 百度百科对脚本抓取会 403，只作人工可点开的交叉词条，不参与抓取断言
            if "baike.baidu.com" in s_url:
                continue
            checks.append((s_url, s_quote))
    for url, quote in checks:
        try:
            t = norm_text(get(url))
        except Exception as e:
            print(f"[中止] 抓取失败 {url}: {e}")
            return 1
        if quote not in t:
            print(f"[中止] {url} 未见引文：{quote}")
            return 1
        print(f"[核对] {url} OK：{quote[:40]}")

    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p.get("id"): i for i, p in enumerate(data)}
    all_ids = list(OFFICIAL_CASES) + list(SECONDARY_CASES)
    missing = [i for i in all_ids if i not in idx]
    if missing:
        print("[中止] 找不到记录：", missing)
        return 1

    for cid, c in OFFICIAL_CASES.items():
        p = data[idx[cid]]
        p["chip"] = c["chip"]
        fa = p.get("fieldAudit") or []
        hit = False
        for f in fa:
            if f.get("field") == "处理器":
                hit = True
                f.update({
                    "value": c["value"], "valueAtAudit": c["value"],
                    "status": VERIFIED, "sourceUrl": c["url"], "evidenceText": c["quote"],
                    "note": c["note"],
                })
        if not hit:
            fa.append({"field": "处理器", "value": c["value"], "valueAtAudit": c["value"],
                       "status": VERIFIED, "sourceUrl": c["url"], "evidenceText": c["quote"],
                       "note": c["note"]})
        p["fieldAudit"] = fa
        notes = [n for n in (p.get("auditNotes") or [])]
        marker = f"{TODAY} 处理器来源补齐"
        notes = [n for n in notes if not str(n).startswith(marker)]
        notes.append(f"{marker}：取华为香港官网规格页原文「{c['quote']}」（{c['url']}）。"
                     "国行规格页无『处理器』条目、国内商城对比页该栏为「-」；港版与国行区域版本不同（芯片型号同），已在 note 注明。"
                     "已核字段：容量组合 + 处理器（2 项），其余硬件仍为第三方参数，整机未达 7 项已核门槛，继续待审。")
        p["auditNotes"] = notes
        print(f"[官方页] {cid:24s} {p.get('name')} chip→{c['chip']} 处理器={VERIFIED}")

    for cid, c in SECONDARY_CASES.items():
        p = data[idx[cid]]
        p["chip"] = c["chip"]
        urls = [u for u, _ in c["sources"]]
        fa = p.get("fieldAudit") or []
        hit = False
        for f in fa:
            if f.get("field") == "处理器":
                hit = True
                f.update({
                    "field": "处理器",
                    "value": c["value"], "valueAtAudit": c["value"],
                    "status": SECONDARY,
                    "sourceUrl": urls[0], "sourceUrls": urls,
                    "evidenceText": c["ev"],
                    "note": (
                        "规格页无『处理器』条目（华为中国大陆官网从「玻璃类型」直接跳到「操作系统」）；"
                        "华为国内官网/产品页/支持站与华为商城官方对比页均不列处理器型号。"
                        "本条为第三方媒体/词条交叉参考（非厂商官网原文），按 AUDIT_POLICY 处理器取证例外不作准入依据，"
                        "整机维持待审、不参与排名/推荐。"
                    ),
                })
        if not hit:
            fa.append({
                "field": "处理器", "value": c["value"], "valueAtAudit": c["value"],
                "status": SECONDARY, "sourceUrl": urls[0], "sourceUrls": urls,
                "evidenceText": c["ev"],
                "note": (
                    "规格页无『处理器』条目；华为国内官网/产品页/支持站与华为商城官方对比页均不列处理器型号。"
                    "本条为第三方媒体/词条交叉参考（非厂商官网原文），按 AUDIT_POLICY 处理器取证例外不作准入依据，"
                    "整机维持待审、不参与排名/推荐。"
                ),
            })
        p["fieldAudit"] = fa
        notes = [n for n in (p.get("auditNotes") or [])]
        marker = f"{TODAY} 处理器来源补齐"
        notes = [n for n in notes if not str(n).startswith(marker)]
        notes.append(f"{marker}：官方无原文，处理器填第三方交叉来源（{c['value']}；{' + '.join(urls)}），"
                     "status=cross_checked_secondary_source；按政策第三方不作处理器入场依据，整机继续待审、不参与排名/推荐。")
        p["auditNotes"] = notes
        print(f"[第三方] {cid:24s} {p.get('name')} chip→{c['chip']} 处理器={SECONDARY}")

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次补处理器来源 {len(all_ids)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
