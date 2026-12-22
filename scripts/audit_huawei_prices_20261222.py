#!/usr/bin/env python3
"""华为 7 台待审机型：核完首发价（2026-12-22）。

范围（官网规格页仍在线、此前卡的 7 台）：
  Mate 70 / Mate 70 Pro / Mate 70 Pro+ / nova 14 / nova 14 Pro / nova 14 Ultra / 畅享 70X

本轮只收口「官方首发起售价」与容量口径，不改变整机待审状态：
  - 价格按发布会/首销报道（≥2 家一致）核到具体档位；官网规格页不列价格与日期；
  - 顺带把官网规格页「存储」段的容量档位与规格页 URL 写进容量组合字段；
  - 处理器仍为华为官网不披露的字段（规格页无「处理器」条目），整机继续保持待审，
    auditStatus 不升级、eligibleForRanking / eligibleForRecommendation 保持 false。

来源（均实测可抓取且含对应数字）：
  Mate 70 系列：华为官方资讯页（feeds-drcn.cloud.huawei.com.cn）+ 证券时报网
  nova 14 系列：新华财经（cnfin.com）+ 安徽网 / 腾讯新闻
  畅享 70X：上证报中国证券网（cnstock.com）+ 中证网（cs.com.cn）

用法：python scripts/audit_huawei_prices_20261222.py
"""
from __future__ import annotations

import gzip
import json
import re
import ssl
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-22"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/126.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9",
}
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

MATE_FEED = ("https://feeds-drcn.cloud.huawei.com.cn/landingpage/latest?docid=1051001ec8a295b129d038f893602d601fc60ac"
             "&to_app=hwbrowser&dy_scenario=relate&tn=005c768555e5ea6c40899e1ce831e607d7a591047fee102ec3bd7ea191abc29c"
             "&channel=HW_TRENDING&ctype=news&cpid=666&r=CN")
MATE_STCN = "https://www.stcn.com/article/detail/1427767.html"
NOVA_CNFIN = "https://www.cnfin.com/gs-lb/detail/20250519/4235735_1.html"
NOVA_AHWANG = "https://m.ahwang.cn/p/2860263.html"
CX_CNSTOCK = "https://www.cnstock.com/commonDetail/340710?commTag=true"
CX_CS = "https://jnzstatic.cs.com.cn/zzb/htmlInfo/90ac95ab63c2c647cb69e3f6eac24af6.html"

MATE_TIERS = {
    "hua-mate70": ("12GB+256GB", 5499, "12GB+256GB 5499 元、12GB+512GB 5999 元、12GB+1TB 6999 元"),
    "hua-mate70p": ("12GB+256GB", 6499, "12GB+256GB 6499 元、12GB+512GB 6999 元、12GB+1TB 7999 元"),
    "hua-mate70pp": ("16GB+512GB", 8499, "16GB+512GB 8499 元、16GB+1TB 9499 元"),
}

CASES = [
    dict(
        id="hua-mate70", name="HUAWEI Mate 70", slug="mate70",
        price=5499, entry="12GB+256GB",
        tiers="12GB+256GB 5499 元、12GB+512GB 5999 元、12GB+1TB 6999 元",
        date_display="2024 年 11 月 26 日发布、12 月 4 日开售（媒体口径）",
        storage=["12GB+256GB", "12GB+512GB", "12GB+1TB"],
        storage_ev="官网规格页「存储」：运行内存（RAM）12 GB；机身内存（ROM）256 GB / 512 GB / 1 TB。",
        spec_tokens=["12 GB RAM", "256 GB / 512 GB / 1 TB ROM"],
        srcs=[MATE_FEED, MATE_STCN],
        ev="华为官方资讯页《HUAWEI Mate 70系列重磅亮相，售价5499元起》：「HUAWEI Mate 70 12G+256G版5499元、12GB+512GB版5999元、12G+1T版6999元……Pro 12G+256G版6499元、12G+512G版6999元、12G+1T版7999元；Pro+ 16G+512G版8499元、16G+1T版9499元」；"
           "证券时报网 2024-11-26：「华为Mate 70价格5499元起，华为Mate 70 Pro售价6499元起，华为Mate 70 Pro+售价8499元起」。",
        check=["5499", "5999", "6999"],
    ),
    dict(
        id="hua-mate70p", name="HUAWEI Mate 70 Pro", slug="mate70-pro",
        price=6499, entry="12GB+256GB",
        tiers="12GB+256GB 6499 元、12GB+512GB 6999 元、12GB+1TB 7999 元",
        date_display="2024 年 11 月 26 日发布、12 月 4 日开售（媒体口径）",
        storage=["12GB+256GB", "12GB+512GB", "12GB+1TB"],
        storage_ev="官网规格页「存储」：运行内存（RAM）12 GB / 16 GB；机身内存（ROM）256 GB / 512 GB / 1 TB；发布会价目表列 12GB+256GB / 12GB+512GB / 12GB+1TB 三档。",
        spec_tokens=["12 GB / 16 GB RAM", "256 GB / 512 GB / 1 TB ROM"],
        srcs=[MATE_FEED, MATE_STCN],
        ev="华为官方资讯页：「HUAWEI Mate 70 Pro 12G+256G版6499元、12G+512G版6999元、12G+1T版7999元」；"
           "证券时报网 2024-11-26：「华为Mate 70 Pro售价6499元起」。",
        check=["6499", "6999", "7999"],
    ),
    dict(
        id="hua-mate70pp", name="HUAWEI Mate 70 Pro+", slug="mate70-pro-plus",
        price=8499, entry="16GB+512GB",
        tiers="16GB+512GB 8499 元、16GB+1TB 9499 元",
        date_display="2024 年 11 月 26 日发布、12 月 4 日开售（媒体口径）",
        storage=["16GB+512GB", "16GB+1TB"],
        storage_ev="官网规格页「存储」：运行内存（RAM）16 GB；机身内存（ROM）512 GB / 1 TB。",
        spec_tokens=["16 GB RAM", "512 GB / 1 TB ROM"],
        srcs=[MATE_FEED, MATE_STCN],
        ev="华为官方资讯页：「HUAWEI Mate 70 Pro+ 16G+512G版8499元、16G+1T版9499元」；"
           "证券时报网 2024-11-26：「华为Mate 70 Pro+售价8499元起」。",
        check=["8499", "9499"],
    ),
    dict(
        id="hua-nova14", name="HUAWEI nova 14", slug="nova14",
        price=2699, entry="256GB",
        tiers="256GB 版 2699 元起",
        date_display="2025 年 5 月 19 日发布、5 月 30 日开售（媒体口径）",
        storage=["256GB", "512GB"],
        storage_ev="官网规格页「存储」：机身内存 256 GB / 512 GB ROM（华为未公布运存）。",
        spec_tokens=["256 GB / 512 GB ROM"],
        srcs=[NOVA_CNFIN, NOVA_AHWANG],
        ev="新华财经 2025-05-19：「nova 14 售价2699元起，将于5月30日开售；nova 14 Pro 售价3499元起，nova 14 Ultra 售价4199元起，将于5月23日开售」；"
           "安徽网同日稿：「nova 14 系列于2025年5月23日起开售，nova 14 起售价2699元，nova 14 Pro 起售价3499元，nova 14 Ultra 起售价4199元」。",
        check=["2699"],
    ),
    dict(
        id="hua-nova14p", name="HUAWEI nova 14 Pro", slug="nova14-pro",
        price=3499, entry="256GB",
        tiers="256GB 版 3499 元起",
        date_display="2025 年 5 月 19 日发布、5 月 23 日开售（媒体口径）",
        storage=["256GB", "512GB", "1TB"],
        storage_ev="官网规格页「存储」：机身内存 256 GB / 512 GB / 1 TB ROM（华为未公布运存）。",
        spec_tokens=["256 GB / 512 GB / 1 TB ROM"],
        srcs=[NOVA_CNFIN, NOVA_AHWANG],
        ev="新华财经 2025-05-19：「nova 14 Pro 售价3499元起，nova 14 Ultra 售价4199元起，将于5月23日开售」；"
           "安徽网同日稿：「nova 14 Pro 起售价3499元」。",
        check=["3499"],
    ),
    dict(
        id="huawei-z21292128093", name="HUAWEI nova 14 Ultra", slug="nova14-ultra",
        price=4199, entry="256GB",
        tiers="256GB 版 4199 元起",
        date_display="2025 年 5 月 19 日发布、5 月 23 日开售（媒体口径）",
        storage=["256GB", "512GB", "1TB"],
        storage_ev="官网规格页「存储」：机身内存 256 GB / 512 GB / 1 TB ROM（华为未公布运存）。",
        spec_tokens=["256 GB / 512 GB / 1 TB ROM"],
        srcs=[NOVA_CNFIN, NOVA_AHWANG],
        ev="新华财经 2025-05-19：「nova 14 Ultra 售价4199元起，将于5月23日开售」；"
           "安徽网同日稿：「nova 14 Ultra 起售价4199元」。",
        check=["4199"],
    ),
    dict(
        id="huawei-changxiang-70x", name="HUAWEI 畅享 70X", slug="changxiang-70x",
        price=1799, entry="128GB",
        tiers="128GB 1799 元、256GB 1999 元、512GB 2299 元",
        date_display="2025 年 1 月 3 日发布、1 月 10 日开售（媒体口径）",
        storage=["128GB", "256GB", "512GB"],
        storage_ev="官网规格页「存储」：机身内存 128 GB / 256 GB / 512 GB ROM（华为未公布运存）。",
        spec_tokens=["128 GB / 256 GB / 512 GB ROM"],
        srcs=[CX_CNSTOCK, CX_CS],
        ev="上证报中国证券网 2025-01-03：「华为畅享70X 售价：8GB+128GB 1799元，8GB+256GB 1999元，8GB+512GB 2299元……1月10日10:08正式开售」；"
           "中证网 2025-01-03：「畅享 70X 128GB版本售价1799元、256GB版本售价1999元、512GB版本售价2299元」。",
        check=["1799", "1999", "2299"],
    ),
]


def fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=35, context=CTX) as r:
        b = r.read()
        if r.headers.get("Content-Encoding") == "gzip" or b[:2] == b"\x1f\x8b":
            b = gzip.decompress(b)
    return b.decode("utf-8", "ignore")


def page_text(url: str) -> str:
    h = fetch_html(url)
    h = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", h)
    h = re.sub(r"<[^>]+>", "\n", h)
    return unescape(h)


def nows(s: str) -> str:
    return re.sub(r"\s+", "", s)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: i for i, p in enumerate(data)}
    for c in CASES:
        if c["id"] not in idx:
            print(f"[中止] 库内不存在 {c['id']}")
            return 1
        old = data[idx[c["id"]]]
        if old.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：库内 {old.get('name')} vs {c['name']}")
            return 1
        spec_url = f"https://consumer.huawei.com/cn/phones/{c['slug']}/specs/"
        st = page_text(spec_url)
        sn = nows(st)
        for tok in c["spec_tokens"]:
            if nows(tok) not in sn:
                print(f"[中止] {c['id']} 规格页缺少 token：{tok}")
                return 1
        for si, u in enumerate(c["srcs"]):
            h = fetch_html(u)
            need = c["check"] if si == 0 else [str(c["price"])]
            for n in need:
                if n not in h:
                    print(f"[中止] {c['id']} 来源 {u} 未见 {n}")
                    return 1
        price_value = f"¥{c['price']:,}（{c['entry']}，起售）"

        p = dict(old)
        p.update({
            "priceCN": c["price"],
            "priceType": "press_reported_launch",
            "priceText": f"媒体口径首发价：{c['tiers']}（官网规格页不列价格）",
            "priceSource": c["srcs"][0], "priceSourceName": "发布会/首销报道（媒体口径，≥2 家一致）",
            "announcementSource": c["srcs"][0],
            "launchDateDisplay": c["date_display"],
            "priceAuditStatus": "verified",
            "storageOptions": c["storage"],
            "storage": " / ".join(c["storage"]) + "（运存未公布）" if all("+" not in x for x in c["storage"])
                       else " / ".join(c["storage"]),
            "verified": False,
            "eligibleForRanking": False, "eligibleForRecommendation": False,
        })
        if not p.get("auditStatus"):
            p["auditStatus"] = "needs_parameter_price_audit"

        fa = list(p.get("fieldAudit") or [])
        # 容量组合：官网规格页原文
        found_cap = False
        for a in fa:
            if a.get("field") == "容量组合":
                a.update({"value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
                          "sourceUrl": spec_url, "evidenceText": c["storage_ev"],
                          "note": "已按华为官网规格页存储段核对"})
                found_cap = True
        if not found_cap:
            fa.append({"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"],
                       "status": VERIFIED, "sourceUrl": spec_url,
                       "evidenceText": c["storage_ev"], "note": "已按华为官网规格页存储段核对"})
        # 官方首发起售价：两家媒体一致
        found_price = False
        for a in fa:
            if a.get("field") == "官方首发起售价":
                a.clear()
                a.update({"field": "官方首发起售价", "value": price_value, "valueAtAudit": price_value,
                          "status": PRESS, "sourceUrls": list(c["srcs"]),
                          "evidenceText": c["ev"],
                          "note": "发布会/首销报道 ≥2 家一致；处理器官方未披露，整机仍待审"})
                found_price = True
        if not found_price:
            fa.append({"field": "官方首发起售价", "value": price_value, "valueAtAudit": price_value,
                       "status": PRESS, "sourceUrls": list(c["srcs"]),
                       "evidenceText": c["ev"],
                       "note": "发布会/首销报道 ≥2 家一致；处理器官方未披露，整机仍待审"})
        p["fieldAudit"] = fa

        notes = list(p.get("auditNotes") or [])
        notes.append(f"{TODAY} 首发价核完：{c['tiers']}（两家来源一致，媒体口径）；官网规格页网址 {spec_url} 存储段已逐条核对")
        notes.append(f"{TODAY} 处理器仍为华为官网不披露项（规格页无「处理器」条目），整机继续保持待审，不参与排名/推荐")
        p["auditNotes"] = notes
        data[idx[c["id"]]] = p
        print(f"[更新] {c['id']:24s} {c['name']} ¥{c['price']}（{c['entry']}） 状态仍为 {p.get('auditStatus')}")

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次 {len(CASES)} 台（仅核价，不升级整机状态）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
