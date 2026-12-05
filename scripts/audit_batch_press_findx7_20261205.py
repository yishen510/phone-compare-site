#!/usr/bin/env python3
"""字段核验（媒体价档）：OPPO Find X7（补 ¥3,000–3,999 档）。

OPPO 官网参数页纯前端渲染（curl 只有空壳），渲染后逐字段核对。
价格取三家媒体一致的发布会报价：12GB+256GB 3999 元。
该机发布于 2024-01-08，早于国补政策，媒体报道的是首发价本身，不必从国补价反推。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-05"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

SPEC = "https://www.oppo.com/cn/smartphones/series-find/find-x7/specs/"
PRESS_SOURCES = [
    ("https://m.gxfin.com/article/tech/sj/default/2024-01-09/401288.html", "12GB+256GB版本售价3999元"),
    ("https://www.sznews.com/news/content/mb/2024-01/08/content_30689396.htm", "12＋256GB售3999元"),
    ("https://news.qq.com/rain/a/20240110A06SR200", "3999 元起售"),
]

PATCH = {
    "display": "6.78 英寸 OLED 曲面屏 · 2780×1264 · 1–120Hz 自适应",
    "chip": "天玑9300 移动平台",
    "camera": "5000 万像素广角（f/1.6，23mm，OIS）+ 5000 万像素超广角（f/2.0，119°，3.5cm 微距）+ 6400 万像素潜望长焦（f/2.6，70mm，OIS）",
    "battery": "5000mAh（典型值，双电芯等效）",
    "charging": "100W 有线超级闪充",
    "weight": "206g（星空黑、烟云紫、白日梦想家）/ 202g（海阔天空、大漠银月）",
    "storage": "12GB+256GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
    "os": "ColorOS（基于 Android，出厂版本以官方为准）",
    "type": "影像旗舰",
    "selling": "全大核天玑9300 + 超光影三主摄 + 哈苏人像",
    "launchMonth": "2024-01",
    "launchDateDisplay": "2024年1月8日发布，1月12日10:00开售（媒体口径，官网未列日期）",
    "priceCN": 3999,
    "priceType": "press_reported_launch",
    "priceText": "媒体口径首发价（12GB+256GB），非当前售价；OPPO 官网只列规格不含售价",
    "quoteTargetStorage": "12GB+256GB",
    "storageOptions": ["12GB+256GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
}

FIELDS = {
    "屏幕": ("6.78 英寸 OLED 曲面屏 · 2780×1264 · 1–120Hz 自适应",
             "规格页「显示」：尺寸 6.78 英寸（对角线）；分辨率 2780×1264 像素、450 PPI；类型 OLED 曲面屏，1～120Hz 自适应刷新率。",
             ["6.78 英寸（对角线）", "2780×1264 像素", "1～120Hz 自适应刷新率"]),
    "处理器": ("天玑9300 移动平台",
               "规格页「芯片」：移动平台 天玑9300 移动平台，8 核心，最高主频 3.25GHz。",
               ["天玑9300 移动平台，8 核心，最高主频 3.25GHz"]),
    "影像": ("5000 万像素广角（f/1.6，23mm，OIS）+ 5000 万像素超广角（f/2.0，119°，3.5cm 微距）+ 6400 万像素潜望长焦（f/2.6，70mm，OIS）",
             "规格页「后置」：5000 万像素大底广角 ƒ/1.6、23 毫米、OIS；5000 万像素超广角 ƒ/2.0、119°、支持 3.5 厘米微距；6400 万像素超光感潜望长焦 ƒ/2.6、70 毫米、OIS。",
             ["5000 万像素大底广角摄像头：ƒ/1.6", "5000 万像素超广角摄像头：ƒ/2.0",
              "6400 万像素超光感潜望长焦摄像头：ƒ/2.6"]),
    "电池": ("5000mAh（典型值，双电芯等效）",
             "规格页「电池容量」：典型容量 2500 mAh（双电芯串联设计，等效于 5000 mAh）；额定 2430 mAh（等效 4860 mAh）。",
             ["典型容量：2500 mAh（双电芯串联设计，等效于 5000 mAh）"]),
    "充电": ("100W 有线超级闪充", "规格页「快速充电」：100 W 超级闪充。", ["100 W 超级闪充"]),
    "重量": ("206g（星空黑、烟云紫、白日梦想家）/ 202g（海阔天空、大漠银月）",
             "规格页「尺寸与重量」：重量 206 克（星空黑，烟云紫，白日梦想家）、202 克（海阔天空，大漠银月）。",
             ["206 克（星空黑，烟云紫，白日梦想家）", "202 克（海阔天空，大漠银月）"]),
    "容量组合": ("12GB+256GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                 "规格页「存储」：运行内存容量 + 机身存储容量 12GB+256GB、16GB+256GB、16GB+512GB、16GB+1TB。",
                 ["12GB+256GB，16GB+256GB，16GB+512GB，16GB+1TB"]),
}

EXEMPT = {
    "field": "正式发布/开售日期",
    "reason": "OPPO 官网参数页只列参数、不列上市与开售日期，可引用的日期只存在于媒体报道；厂商侧无官方日期，按可豁免字段处理。",
    "decidedAt": TODAY,
    "decidedBy": "审计",
}


def http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=45) as r:
        blob = r.read()
        ctype = (r.headers.get("Content-Type") or "").lower()
    m = re.search(r"charset=([\w-]+)", ctype)
    if not m:
        m = re.search(rb'charset=["\']?([\w-]+)', blob[:4096])
    det = m.group(1).decode() if (m and isinstance(m.group(1), bytes)) else (m.group(1) if m else None)
    text = ""
    for enc in ([det] if det else []) + ["utf-8", "gb18030"]:
        try:
            cand = blob.decode(enc)
        except Exception:  # noqa: BLE001
            continue
        if "\ufffd" not in cand[:5000]:
            text = cand
            break
    if not text:
        text = blob.decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", text)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def render_text(url: str, out: Path) -> str:
    proc = subprocess.run(
        ["node", str(DUMP), url, str(out), "10000"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=240,
    )
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}: {(proc.stdout or '')[-200:]}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    p = next((x for x in phones if x["id"] == "oppo-x7"), None)
    if not p:
        print("[跳过] 库里没有 oppo-x7")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="findx7-"))
    spec_text = render_text(SPEC, tmp / "spec.txt")
    print(f"[渲染] {SPEC} → {len(spec_text)} 字符")
    for field, (_v, _e, tokens) in FIELDS.items():
        miss = [t for t in tokens if t not in spec_text]
        if miss:
            print(f"[中止] {field}：官网参数页找不到 {miss}")
            return 1
    print("[核对] 七项硬件 + 容量组合均命中 OPPO 官网参数页原文")

    hits = []
    for url, token in PRESS_SOURCES:
        txt = ""
        for _ in (1, 2):
            try:
                txt = http_text(url)
                break
            except Exception:  # noqa: BLE001
                continue
        if not txt:
            print(f"[跳过] 抓取失败：{url}")
            continue
        if token not in txt:
            print(f"[中止] 媒体来源未命中「{token}」：{url}")
            return 1
        hits.append(url)
    if len(hits) < 2:
        print(f"[中止] 媒体来源不足 2 家（成功 {len(hits)}）")
        return 1
    print(f"[核对] {len(hits)} 家媒体口径一致：12GB+256GB 3999 元")

    old = p.get("priceCN")
    p.update(PATCH)
    p["source"] = SPEC
    p["sourceName"] = "OPPO 中国官网 Find X7 参数页（渲染后核对）"
    p["priceSource"] = hits[0]
    p["priceSourceName"] = "中国网财经 / 深圳新闻网 / 腾讯新闻（IT时报）发布会报道（口径一致）"
    p["auditStatus"] = "verified_press_price"
    p["eligibleForRanking"] = True
    p["eligibleForRecommendation"] = True
    p["verified"] = True
    p["parameterAuditStatus"] = "verified"
    p["priceAuditStatus"] = "press_reported"

    audit = [
        {"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": evidence, "note": "已核"}
        for field, (value, evidence, _t) in FIELDS.items()
    ]
    audit.append({
        "field": "正式发布/开售日期",
        "value": "官方未列（媒体口径：2024年1月8日发布，1月12日10:00开售）",
        "valueAtAudit": "官方未列",
        "status": "unverified_missing_or_insufficient_official_evidence",
        "sourceUrl": SPEC,
        "evidenceText": "OPPO 官网 Find X7 参数页不含上市/开售日期字段。",
        "note": "官方未公布，按可豁免字段处理",
    })
    audit.append({
        "field": "官方首发起售价",
        "value": "¥3,999（12GB+256GB，媒体口径）",
        "valueAtAudit": "¥3,999（12GB+256GB，媒体口径）",
        "status": PRESS,
        "sourceUrl": hits[0],
        "sourceUrls": list(hits),
        "evidenceText": "中国网财经：Find X7 12GB+256GB 版本售价 3999 元（16+256 4299、16+512 4599、16+1TB 4999）；深圳新闻网：12＋256GB 售 3999 元；腾讯新闻（IT时报）：Find X7 标准版 3999 元起售，1月12日 10:00 全面开售。该机发布于国补政策之前，报道即首发价。",
        "note": "OPPO 官网不公布起售价；三家媒体口径一致，界面标注「媒体价」",
    })
    p["fieldAudit"] = audit
    p["fieldExemptions"] = [dict(EXEMPT)]
    p["auditNotes"] = [
        f"{TODAY} 七项硬件 + 容量组合逐项对照 OPPO 官网参数页复核（纯前端渲染，渲染后核对）",
        f"{TODAY} OPPO 官网不公布起售价，价格取中国网财经/深圳新闻网/腾讯新闻一致的 3999 元（12GB+256GB），界面标注「媒体价」",
        f"{TODAY} 上市日期官网不列，登记豁免，媒体日期只写在展示字段、不冒充官方",
        f"{TODAY} 该机 2024-01 发布，早于国补政策，媒体给出的是首发价本身，非补贴后到手价",
    ]

    if p.get("priceCN") != 3999:
        print(f"[中止] 写入后价格校验失败：期望 3999，实际 {p.get('priceCN')}")
        return 1
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] oppo-x7 {p['name']} ¥{old} → ¥{p['priceCN']}，auditStatus=verified_press_price")
    return 0


if __name__ == "__main__":
    sys.exit(main())
