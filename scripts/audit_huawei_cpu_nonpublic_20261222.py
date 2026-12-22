# -*- coding: utf-8 -*-
"""华为 7 台（Mate 70 / Mate 70 Pro / Mate 70 Pro+ / nova 14 / nova 14 Pro / nova 14 Ultra / 畅享 70X）
处理器字段的「官网无原文」结论留档（2026-12-22）。

背景：这 7 台首发价已按媒体口径核完，仅差处理器一项。本轮对华为中国大陆官网做了全站核查：
  1) CN 规格页（consumer.huawei.com/cn/phones/<slug>/specs/）从「玻璃类型」直接跳到「操作系统」，
     无「处理器」条目；CN 产品页（consumer.huawei.com/cn/phones/<slug> 与 www.huaweidevice.com/cn/phones/<slug>）
     全文无「麒麟 / Kirin」字样。
  2) 华为商城（vmall.com）官方机型对比页里，nova 14（TLR-AL00）与 nova 14 Ultra（MRT-AL10）的
     「CPU型号」一栏均为「-」；详情页规格参数也没有 CPU 字段。
  3) 华为官方客服问答页「HUAWEI Pura 80系列手机芯片相关问题汇总」（zh-cn16061257）写明：
     「除Pura 80系列外，Mate XTs也使用麒麟9020芯片，其他在售产品暂无相关信息。」
  4) 华为香港 / 沙特 / 马来 / 菲律宾 / 南非 / 拉美等海外官网规格页里，nova 14 写「Kirin 8000 octa-core」、
     nova 14 Pro 写「Kirin 8020 octa-core」，但那是港版/海外版（如港版 nova 14 型号 TLR-LX9、系统 EMUI 14.2），
     与国行（TLR-AL00、HarmonyOS 5.0）不是同一区域版本；Mate 70 三台、nova 14 Ultra、畅享 70X
     在所有区域站点均无含处理器型号的页面。

结论：按 AUDIT_POLICY.md「处理器字段的取证例外」，只认同厂商域名下针对该机型的官方说明页原文，
港版/海外版页面属地区不符、第三方参数页（ZOL/太平洋）不作处理器来源，故 7 台处理器一律不入证，
整机维持待审、不参与排名/推荐，价格维持已核的媒体口径。本脚本只做结论留档，不升级任何状态。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-22"

FAQ_URL = "https://consumer.huawei.com/cn/support/content/zh-cn16061257/"
FAQ_QUOTE = "除Pura 80系列外，Mate XTs也使用麒麟9020芯片，其他在售产品暂无相关信息"

# 有 vmall 官方对比页「CPU型号 = -」原文核过的两台
VMALL_BLANK = {
    "hua-nova14": "华为商城官方机型对比页（nova 14 / TLR-AL00）「CPU型号」一栏为「-」",
    "huawei-z21292128093": "华为商城官方机型对比页（nova 14 Ultra / MRT-AL10）「CPU型号」一栏为「-」",
}

CASES = [
    ("hua-mate70", "hua-mate70"),
    ("hua-mate70p", "hua-mate70p"),
    ("hua-mate70pp", "hua-mate70pp"),
    ("hua-nova14", "hua-nova14"),
    ("hua-nova14p", "hua-nova14p"),
    ("huawei-z21292128093", "huawei-z21292128093"),
    ("huawei-changxiang-70x", "huawei-changxiang-70x"),
]


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    r = urllib.request.urlopen(req, timeout=30)
    raw = r.read()
    return raw.decode("utf-8", "ignore")


def main() -> int:
    # 先复核官方客服问答页原文仍在，防止留档引用了已失效的句子
    page = fetch(FAQ_URL)
    if FAQ_QUOTE not in page:
        print(f"[中止] 官方问答页未见引文：{FAQ_QUOTE}")
        return 1
    print(f"[核对] 官方问答页引文命中：{FAQ_QUOTE}")

    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p.get("id"): i for i, p in enumerate(data)}
    missing = [cid for cid, _ in CASES if cid not in idx]
    if missing:
        print("[中止] 找不到记录：", missing)
        return 1

    for cid, _ in CASES:
        p = data[idx[cid]]
        fa = p.get("fieldAudit") or []
        vmall = VMALL_BLANK.get(cid)

        # 1) 处理器字段审计行：补齐 note（说明规格页无该条目、为何不引用海外页）
        hit = False
        for f in fa:
            if f.get("field") == "处理器":
                hit = True
                base = "规格页无『处理器』条目（华为中国大陆官网从「玻璃类型」直接跳到「操作系统」）。"
                f["note"] = (
                    base
                    + "2026-12-22 全站复核：CN 产品页与支持站均无处理器型号原文"
                    + ("；" + vmall if vmall else "")
                    + f"；官方客服问答页（{FAQ_URL}）写明「其他在售产品暂无相关信息」；"
                    "港版/海外官网虽有 Kirin 型号，但属不同区域版本（港版系统/型号不同）不引用。"
                    "保留第三方参数站展示值，处理器不入证，整机维持待审。"
                )
        if not hit:
            # Mate 70 三台 fieldAudit 原本没有处理器行，补一行未核验记录，便于审计看出缺口
            fa.append(
                {
                    "field": "处理器",
                    "value": "官方未公布（第三方参数站展示值，未经官方核对）",
                    "valueAtAudit": "官方未公布（第三方参数站展示值，未经官方核对）",
                    "status": "unverified_missing_or_insufficient_official_evidence",
                    "sourceUrl": FAQ_URL,
                    "evidenceText": FAQ_QUOTE,
                    "note": (
                        "规格页无『处理器』条目。2026-12-22 全站复核：CN 规格页/产品页/支持站均无处理器型号原文，"
                        "华为商城官方对比页该机「CPU型号」为「-」；官方客服问答页写明「其他在售产品暂无相关信息」；"
                        "海外/港版官网无该机型页面。value 为第三方参数站展示值（未经官方核对），不作准入依据。"
                    ),
                }
            )
            p["fieldAudit"] = fa

        # 2) auditNotes 留档结论
        notes = list(p.get("auditNotes") or [])
        marker = f"{TODAY} 处理器核查结论"
        if not any(str(n).startswith(marker) for n in notes):
            notes.append(
                f"{marker}：华为中国大陆官网无处理器原文（规格页无「处理器」条目；产品页与支持站无麒麟/Kirin 字样"
                + ("；" + vmall if vmall else "")
                + f"；官方问答页 {FAQ_URL} 写明「其他在售产品暂无相关信息」）。"
                "港版/海外官网仅 nova 14 / nova 14 Pro 列有 Kirin，属不同区域版本不引用；"
                "第三方参数页按政策不作处理器来源。处理器维持未核验，整机继续待审、不参与排名/推荐。"
            )
        p["auditNotes"] = notes

        print(f"[留档] {cid:24s} {p.get('name')} 状态 {p.get('auditStatus')} 处理器行={'已有' if hit else '补未核验'}")

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次留档 {len(CASES)} 台（不升级整机状态）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
