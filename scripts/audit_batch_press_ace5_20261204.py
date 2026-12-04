#!/usr/bin/env python3
"""字段核验（媒体价档）：一加 Ace 5。

一加中国官网只给规格、不给起售价（走电商渠道），故沿用媒体价档：
硬件七项对照 oneplus.com/cn/ace-5/specs；价格取中国经济新闻网、中国商报网
两家一致的发布会报价 2299 元起；上市日期官网不列，登记豁免。

顺带纠正库里的两处：电池 6400mAh → 6415mAh（典型值）；容量组合补全。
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
TODAY = "2026-12-04"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"

SPEC = "https://www.oneplus.com/cn/ace-5/specs"
DUMP = Path(__file__).resolve().parents[1] / "_jst" / "dump_rendered.js"
PRESS_SOURCES = [
    "https://www.cet.com.cn/wzsy/kjzx/10153637.shtml",   # 中国经济新闻网
    "https://www.zgswcn.com/news.html?aid=241344",       # 中国商报网
]

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

PATCH = {
    "display": "6.78 英寸 AMOLED 直面屏 · FHD+ 2780×1264 · 1–120Hz",
    "chip": "高通第三代骁龙 8",
    "camera": "5000 万像素广角主摄（f/1.8，OIS）+ 800 万像素超广角（112°）+ 200 万像素微距",
    "battery": "6415mAh（典型值）",
    "charging": "80W 有线超级闪充",
    "weight": "约 206g（全速黑、引力钛）/ 约 223g（天青瓷-陶瓷特别版）",
    "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
    "launchMonth": "2024-12",
    "launchDateDisplay": "2024年12月26日发布（媒体口径，官网未列日期）",
    "source": SPEC,
    "sourceName": "一加中国官网 Ace 5 规格页",
    "priceCN": 2299,
    "priceType": "press_reported_launch",
    "priceText": "媒体口径首发价（12GB+256GB），非当前售价；厂商官网未公布起售价",
    "priceSource": PRESS_SOURCES[0],
    "priceSourceName": "中国经济新闻网 / 中国商报网发布会报道（口径一致）",
    "auditStatus": "verified_press_price",
    "eligibleForRanking": True,
    "eligibleForRecommendation": True,
    "verified": True,
}

FIELDS = {
    "屏幕": ("6.78 英寸 AMOLED 直面屏 · FHD+ 2780×1264 · 1–120Hz",
             "规格页「屏幕」：尺寸 6.78 英寸；直面屏；分辨率 FHD+ 2780×1264 像素；刷新率 1-120Hz 智能切换，最高 120Hz。",
             SPEC, ["尺寸：6.78 英寸", "分辨率：FHD+ 2780×1264像素", "刷新率：1-120Hz智能切换，最高支持120Hz"]),
    "处理器": ("高通第三代骁龙 8",
               "规格页「处理平台」：平台 高通第三代骁龙®8 移动平台，4nm 工艺。",
               SPEC, ["平台：高通第三代骁龙®8 移动平台"]),
    "影像": ("5000 万像素广角主摄（f/1.8，OIS）+ 800 万像素超广角（112°）+ 200 万像素微距",
             "规格页「相机」：广角主摄 5000 万像素 f/1.8，两轴 OIS；超广角 800 万像素 f/2.2、112° 广视角；微距 200 万像素 f/2.4。",
             SPEC, ["广角（主摄) ：5000 万像素", "超广角摄像头: 800 万像素", "微距摄像头: 200 万像素"]),
    "电池": ("6415mAh（典型值）",
             "规格页「电池与充电」：电池 6415mAh/24.57Wh（典型值），额定 6285mAh。",
             SPEC, ["6415mAh/24.57Wh (典型值)"]),
    "充电": ("80W 有线超级闪充", "规格页「电池与充电」：有线快充 80W 超级闪充。", SPEC, ["有线快充：80W 超级闪充"]),
    "重量": ("约 206g（全速黑、引力钛）/ 约 223g（天青瓷-陶瓷特别版）",
             "规格页「外观尺寸」：重量 约 206g（全速黑，引力钛）约 223g（天青瓷-陶瓷特别版）。",
             SPEC, ["重量：约 206g（全速黑，引力钛）约 223g（天青瓷-陶瓷特别版）"]),
    "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                 "规格页「存储」：配置组合 12GB+256GB、12GB+512GB、16GB+256GB、16GB+512GB、16GB+1TB。",
                 SPEC, ["配置组合：12GB+256GB、12GB+512GB、16GB+256GB、16GB+512GB、16GB+1TB"]),
}

EXEMPT = {
    "field": "正式发布/开售日期",
    "reason": "一加中国官网只列规格不列上市日期，仅有发布会与开售时间的媒体报道；厂商侧无可引用的官方日期，按可豁免字段处理。",
    "decidedAt": TODAY,
    "decidedBy": "审计",
}

PRESS_EVIDENCE = "中国经济新闻网、中国商报网报道：2024 年 12 月 26 日一加 Ace 5 系列发布，一加 Ace 5 售价 2299 元起。"


def render_text(url: str, out: Path) -> str:
    """部分新闻站正文由前端渲染（curl 只拿到模板），退回浏览器取文。"""
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(Path(__file__).resolve().parents[1]),
                          capture_output=True, text=True, encoding="utf-8", timeout=180)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=45) as r:
        blob = r.read()
        ctype = (r.headers.get("Content-Type") or "").lower()
    m = re.search(r"charset=([\w-]+)", ctype)
    for enc in ([m.group(1)] if m else []) + ["utf-8", "gb18030"]:
        try:
            text = blob.decode(enc)
            if "\ufffd" not in text[:2000]:
                break
        except Exception:  # noqa: BLE001
            continue
    else:
        text = blob.decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", text)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    p = next((x for x in phones if x["id"] == "op-ace5"), None)
    if not p:
        print("[跳过] 库里没有 op-ace5")
        return 1

    spec_text = http_text(SPEC)
    print(f"[抓取] {SPEC} → {len(spec_text)} 字符")
    for field, (_v, _e, _u, tokens) in FIELDS.items():
        missing = [t for t in tokens if t not in spec_text]
        if missing:
            print(f"[中止] {field}：官网规格页找不到 {missing}")
            return 1
    print("[核对] 七个硬件字段证据均命中一加官网规格页")

    hits, failed = [], []
    for url in PRESS_SOURCES:
        text = ""
        for attempt in (1, 2):
            try:
                text = http_text(url)
                break
            except Exception as exc:  # noqa: BLE001
                if attempt == 2:
                    failed.append(f"{url} ({exc})")
        if not text or "2299" not in text:
            # 新闻站常把正文塞进前端模板，抓不到就渲染一次再判
            try:
                text = render_text(url, Path(tempfile.mkdtemp(prefix="ace5-")) / "p.txt")
            except Exception:  # noqa: BLE001
                text = ""
        if not text:
            continue
        if "2299" not in text or "起" not in text:
            print(f"[中止] 媒体来源未给出 2299 元起：{url}")
            return 1
        hits.append(url)
    if len(hits) < 2:
        print(f"[中止] 媒体来源不足 2 家（成功 {len(hits)}）：{failed}")
        return 1
    print(f"[核对] {len(hits)} 家媒体口径一致（2299 元起）")

    old_price = p.get("priceCN")
    p.update(PATCH)
    p["fieldAudit"] = [
        {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
         "sourceUrl": u, "evidenceText": e, "note": "已核"}
        for f, (v, e, u, _t) in FIELDS.items()
    ]
    p["fieldAudit"].append({
        "field": "正式发布/开售日期",
        "value": "官方未列（媒体口径：2024年12月26日发布）",
        "valueAtAudit": "官方未列",
        "status": "unverified_missing_or_insufficient_official_evidence",
        "sourceUrl": SPEC,
        "evidenceText": "一加中国官网规格页未列出上市/开售日期。",
        "note": "官方未公布，按可豁免字段处理",
    })
    p["fieldAudit"].append({
        "field": "官方首发起售价",
        "value": "¥2,299（12GB+256GB，媒体口径）",
        "valueAtAudit": "¥2,299（12GB+256GB，媒体口径）",
        "status": PRESS,
        "sourceUrl": hits[0],
        "sourceUrls": hits,
        "evidenceText": PRESS_EVIDENCE,
        "note": "厂商官网不公布起售价；两家媒体口径一致",
    })
    p["fieldExemptions"] = [EXEMPT]
    p["parameterAuditStatus"] = "verified"
    p["priceAuditStatus"] = "press_reported"
    p["auditNotes"] = [
        f"{TODAY} 硬件字段逐项对照一加中国官网规格页复核",
        f"{TODAY} 厂商官网不公布起售价，价格取中国经济新闻网/中国商报网一致的发布会报价 2299 元起，界面标注「媒体价」",
        f"{TODAY} 修正电池容量：6400mAh → 6415mAh（官网典型值）；容量组合补齐 12GB+512GB、16GB+256GB",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] op-ace5 {p['name']} ¥{old_price} → ¥{p.get('priceCN')}，auditStatus=verified_press_price")
    return 0


if __name__ == "__main__":
    sys.exit(main())
