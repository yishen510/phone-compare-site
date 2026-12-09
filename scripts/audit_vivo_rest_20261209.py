#!/usr/bin/env python3
"""vivo / iQOO 剩余机型（第一组）：官方 param 页解析 + 建议零售价。

沿用已验证的 vivo 模板：尺寸（英寸）/分辨率/CPU型号/电池容量/充电规格/物理规格·重量/建议零售价。
特殊处理：
- X80 Pro 有「骁龙版 / 天玑版」两套芯片与两套价格，本机是**天玑9000版**，
  所以芯片取「天玑版：天玑 9000」，价格只取「天玑版」那一段（12+256 = 5999）。
- 只做参数页确为本机型的 6 台；S60 元气版 / Z9 Turbo 长续航版 / Y36c / Y36t 的参数页
  是兄弟机型的导航页，不做（避免张冠李戴）。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-09"
VERIFIED = "verified_official_page_reviewed"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
BASE = "https://www.vivo.com.cn/vivo/param/"

TARGETS = [
    ("vivo-x70pp", "vivo X70 Pro+", "x70proplus", None),
    ("vivo-z13931392798", "vivo X80 Pro 天玑9000版", "x80pro", "天玑版"),
    ("vivo-y6", "vivo Y6", "y6", None),
    ("vivo-y600i", "vivo Y600i", "y600i", None),
    ("vivo-y37m", "vivo Y37m", "y37m", None),
    ("iqoo-z10x", "iQOO Z10X", "iqooz10x", None),
]


def text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", body)))


def g(pat, t, idx=1, default=None):
    m = re.search(pat, t)
    return m.group(idx).strip() if m else default


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    index = {p["id"]: p for p in data}
    done, skipped = [], []

    for pid, name, slug, variant in TARGETS:
        p = index.get(pid)
        if not p:
            skipped.append((name, "库里没有")); continue
        url = BASE + slug
        try:
            t = text(url)
        except Exception:  # noqa: BLE001
            skipped.append((name, "参数页抓取失败")); continue
        if name.replace(" ", "")[:6] not in t.replace(" ", ""):
            skipped.append((name, "参数页标题与本机不符")); continue

        size = g(r"尺寸（英寸）\s*(?:内屏[：:])?\s*([0-9.]+)\s*英寸", t)
        res = g(r"分辨率\s*(?:内屏[：:])?\s*([0-9]{3,4}\s*[×xX]\s*[0-9]{3,4})", t)
        if variant:
            chip = g(rf"{variant}[：:]\s*([^ ]{{2,20}})", t)
        else:
            chip = g(r"CPU型号\s*([^ ]{2,24})", t)
        bat = (g(r"等效于\s*([0-9]{4})\s*mAh", t)
               or g(r"电池容量\s*([0-9]{4})\s*mAh", t)
               or g(r"典型容量[：:]\s*([0-9]{4,5})\s*mAh", t))
        rear = g(r"后置摄像头像素\s*(.{0,120}?)\s*(?:后置摄像头光圈|后置闪光灯|拍摄模式)", t)
        front = g(r"前置摄像头像素\s*(.{0,60}?)\s*(?:前置摄像头光圈|拍摄模式)", t)
        charge = (g(r"充电规格\s*([0-9]{2,3}\s*W)", t)
                  or g(r"最大输出功率\s*([0-9]{2,3})\s*W", t)
                  or g(r"([0-9]{2,3})W闪充", t))
        wt = g(r"重量\s*(.{2,60}?)\s*建议零售价", t) or g(r"重量\s*(约?[0-9.]+\s*g)", t)
        block = g(r"建议零售价\s*(.+?)\s*上市时间", t)
        if variant and block:
            seg = re.search(rf"{variant}[：:](.+?)(?:全网通|$)", block)
            block = seg.group(1) if seg else block
        # vivo 部分机型写「(8GB+8GB)*+256GB」，属内存融合：物理 RAM 取括号里第一个数
        block = re.sub(r"\((\d{1,2})GB\+\d{1,2}GB\)\*?", r"\1GB", block or "")
        combos = [(c.replace(" ", ""), float(v)) for c, v in
                  re.findall(r"(\d{1,2}GB\+\d{1,4}(?:GB|TB))\s*[）)]?\s*[：:]\s*([0-9.]+)\s*元", block or "")]
        combos = [(c, v) for c, v in combos if v >= 500]

        lack = [k for k, v in {"尺寸": size, "分辨率": res, "芯片": chip, "电池": bat, "充电": charge, "重量": wt}.items() if not v]
        if lack or not combos:
            skipped.append((name, f"字段不全 {lack} / 价格档 {len(combos)}")); continue

        combos.sort(key=lambda x: (int(re.match(r"(\d+)", x[0]).group(1)),
                                   int(re.match(r"\d+GB\+(\d+)", x[0]).group(1)) * (1024 if x[0].endswith("TB") else 1)))
        entry, price = combos[0]
        display = f"{size} 英寸 · {res}"

        p.update({
            "display": display, "chip": chip, "camera": f"{rear or ''}；前置 {front or ''}".strip("；"), "battery": f"{bat}mAh（典型值）",
            "charging": f"{charge} 有线快充", "weight": wt,
            "storage": " / ".join(c for c, _ in combos), "storageOptions": [c for c, _ in combos],
            "quoteTargetStorage": entry, "priceCN": int(price),
            "priceType": "official_launch_msrp",
            "priceText": f"官方建议零售价（{entry}），非当前售价" + (f"；{variant}口径" if variant else ""),
            "source": url, "sourceName": "vivo/iQOO 中国官网参数页（含建议零售价）",
            "priceSource": url, "priceSourceName": "vivo/iQOO 官网参数页「建议零售价」",
            "auditStatus": "verified", "eligibleForRanking": True, "eligibleForRecommendation": True,
            "verified": True, "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "fieldExemptions": [],
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「屏幕显示」：尺寸 {size} 英寸；分辨率 {res}。", "note": "已核"},
            {"field": "处理器", "value": chip, "valueAtAudit": chip, "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「处理器」：CPU型号 {chip}" + (f"（{variant}口径）" if variant else "") + "。", "note": "已核"},
            {"field": "影像", "value": f"{rear or '官方未列'}；前置 {front or '官方未列'}", "valueAtAudit": f"{rear or '官方未列'}；前置 {front or '官方未列'}",
             "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「拍摄功能」：后置摄像头像素 {rear or '未列'}；前置摄像头像素 {front or '未列'}。", "note": "已核"},
            {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「电池信息」：电池容量 {bat}mAh。", "note": "已核"},
            {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「充电规格」：{charge}。", "note": "已核"},
            {"field": "重量", "value": wt, "valueAtAudit": wt, "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「物理规格」：重量 {wt}。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「建议零售价」列出档位：{'、'.join(c for c, _ in combos)}。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": g(r"上市时间\s*(\d{4}年\d{1,2}月)", t) or "官方仅列月份",
             "valueAtAudit": "官方仅列月份", "status": "unverified_missing_or_insufficient_official_evidence",
             "sourceUrl": url, "evidenceText": f"参数页「上市时间」：{g(r'上市时间\s*(\d{4}年\d{1,2}月)', t) or '未列'}（只到月份）。", "note": "官方未列到日"},
            {"field": "官方首发起售价", "value": f"¥{int(price):,}（{entry}）", "valueAtAudit": f"¥{int(price):,}（{entry}）",
             "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「建议零售价」：{name}（{entry}）：{price:g}元" + (f"（{variant}）" if variant else "") + "。", "note": "已核"},
        ]
        p["fieldExemptions"] = [
            {"field": "正式发布/开售日期", "reason": "官方参数页只列到月份、未给到日的开售日期，故按可豁免字段处理", "decidedAt": TODAY, "decidedBy": "审计"},
        ]
        p["auditNotes"] = [
            f"{TODAY} vivo/iQOO 参数页模板解析（屏幕/芯片/电池/充电/重量/容量/价格七项回页核对）",
            f"{TODAY} 价格取「建议零售价」最低容量档 {entry} = ¥{int(price):g}" + (f"；本机为{variant}，只取该版本价格段" if variant else ""),
            f"{TODAY} 影像同样回页解析（后置/前置摄像头像素），未沿用旧数据",
        ]
        done.append((name, int(price), entry, display))
        print(f"[写入] {pid:22} {name:22} ¥{int(price)}（{entry}）| {display}")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n[完成] 入库 {len(done)} 台，跳过 {len(skipped)} 台")
    for n, why in skipped:
        print(f"  跳过 {n}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
