#!/usr/bin/env python3
"""字段核验（媒体价档）：小米 14 Pro —— 小米 15 的替代方案。

小米 15 卡在来源：国行官网页面已下线（三个候选 URL 全 404），
Wayback / archive.today 在本机不可达（代理 502 / 直连超时），
小米海外站（global/hk/tw）虽有官方参数，但电池等规格与国行不同，不能冒充。

改用同代仍在官网的小米 14 Pro：参数页完整可核，价格由同一批发布会报道支撑
（环球网、中国青年网均写明小米 14 Pro 4999 元起）。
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
TODAY = "2026-12-04"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"

SPEC = "https://www.mi.com/xiaomi-14-pro/specs"
PRESS_SOURCES = [
    "https://3w.huanqiu.com/a/c36dc8/4F6qDQR4WtA",                        # 环球网
    "https://finance.youth.cn/finance_gdxw/202310/t20231027_14873478.htm", # 中国青年网
]

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

PATCH = {
    "display": "6.73 英寸 2K AMOLED 全等深微曲屏 · 3200×1440 · 120Hz",
    "chip": "第三代骁龙 8",
    "camera": "5000 万像素徕卡超动态主摄（光影猎人 900，1024 级可变光圈）+ 5000 万像素徕卡 75mm 浮动长焦 + 5000 万像素徕卡 115° 超广角",
    "battery": "4880mAh",
    "charging": "120W 有线秒充 / 50W 无线秒充",
    "weight": "223g（玻璃版）/ 230g（钛金属特别版）",
    "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
    "launchMonth": "2023-10",
    "launchDateDisplay": "2023年10月26日发布（媒体口径，官网未列）",
    "source": SPEC,
    "sourceName": "小米官网 Xiaomi 14 Pro 参数页",
    "priceCN": 4999,
    "priceType": "press_reported_launch",
    "priceText": "媒体口径首发价（12GB+256GB），非当前售价；厂商官网未公布起售价",
    "priceSource": PRESS_SOURCES[0],
    "priceSourceName": "环球网 / 中国青年网发布会报道（口径一致）",
    "auditStatus": "verified_press_price",
    "eligibleForRanking": True,
    "eligibleForRecommendation": True,
    "verified": True,
}

FIELDS = {
    "屏幕": ("6.73 英寸 2K AMOLED 全等深微曲屏 · 3200×1440 · 120Hz",
             "官网参数页「屏幕显示」：6.73 英寸 2K AMOLED 超视感屏；类型 全等深微曲屏；分辨率 3200 x 1440；显示帧率最高 120Hz。",
             SPEC, ["6.73 英寸 2K AMOLED 超视感屏", "类型：全等深微曲屏", "分辨率： 3200 x 1440", "显示帧率：最高 120Hz"]),
    "处理器": ("第三代骁龙 8", "官网参数页：第三代骁龙®8移动平台，动态性能调度 4.0。",
               SPEC, ["第三代骁龙®8移动平台"]),
    "影像": ("5000 万像素徕卡超动态主摄（光影猎人 900，1024 级可变光圈）+ 5000 万像素徕卡 75mm 浮动长焦 + 5000 万像素徕卡 115° 超广角",
             "官网参数页：徕卡超动态主摄 / 徕卡 75mm 浮动长焦 / 115° 徕卡超广角；光影猎人 900 定制影像传感器｜1024 级可变光圈。",
             SPEC, ["光影猎人900 定制影像传感器｜1024级可变光圈", "115° 徕卡超广角", "徕卡 75mm 浮动长焦"]),
    "电池": ("4880mAh", "官网参数页：4880mAh 超大电量。", SPEC, ["4880mAh 超大电量"]),
    "充电": ("120W 有线秒充 / 50W 无线秒充",
             "官网参数页：120W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充 / 无线反充。",
             SPEC, ["120W 小米澎湃有线秒充", "50W 小米澎湃无线秒充"]),
    "重量": ("223g（玻璃版）/ 230g（钛金属特别版）",
             "官网参数页「外观尺寸」：重量 223g（玻璃版）丨 230g（钛金属特别版）。",
             SPEC, ["重量：223g（玻璃版）丨 230g（钛金属特别版）"]),
    "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                 "官网参数页「内存容量」：运行内存 12GB/16GB，机身存储 256GB/512GB/1TB，最高 16GB+1TB。",
                 SPEC, ["运行内存：12GB / 16GB", "机身存储：256GB / 512GB / 1TB"]),
}

EXEMPT = {
    "field": "正式发布/开售日期",
    "reason": "小米官网参数页不列上市日期，仅有发布会与开售时间的媒体报道；厂商侧无可引用的官方日期，按可豁免字段处理。",
    "decidedAt": TODAY,
    "decidedBy": "审计",
}

PRESS_EVIDENCE = "环球网、中国青年网发布会报道：小米 14 Pro 售价 4999 元起，10 月 31 日开售。"


def render(url: str, out: Path) -> str:
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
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
    p = next((x for x in phones if x["id"] == "xia-14p"), None)
    if not p:
        print("[跳过] 库里没有 xia-14p")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="m14p-"))
    spec_text = render(SPEC, tmp / "spec.txt")
    print(f"[渲染] {SPEC} → {len(spec_text)} 字符")
    for field, (_v, _e, _u, tokens) in FIELDS.items():
        missing = [t for t in tokens if t not in spec_text]
        if missing:
            print(f"[中止] {field}：官网参数页找不到 {missing}")
            return 1
    print("[核对] 七个硬件字段证据均命中小米官网参数页")

    hits = []
    for url in PRESS_SOURCES:
        text = ""
        for _ in (1, 2):
            try:
                text = http_text(url)
                break
            except Exception:  # noqa: BLE001
                continue
        if not text:
            continue
        if "4999" not in text or "起" not in text:
            print(f"[中止] 媒体来源未给出 4999 元起：{url}")
            return 1
        hits.append(url)
    if len(hits) < 2:
        print(f"[中止] 媒体来源不足 2 家（成功 {len(hits)}）")
        return 1
    print(f"[核对] {len(hits)} 家媒体口径一致（4999 元起）")

    old_price = p.get("priceCN")
    p.update(PATCH)
    p["fieldAudit"] = [
        {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
         "sourceUrl": u, "evidenceText": e, "note": "已核"}
        for f, (v, e, u, _t) in FIELDS.items()
    ]
    p["fieldAudit"].append({
        "field": "正式发布/开售日期",
        "value": "官方未列（媒体口径：2023年10月26日发布）",
        "valueAtAudit": "官方未列",
        "status": "unverified_missing_or_insufficient_official_evidence",
        "sourceUrl": SPEC,
        "evidenceText": "小米官网参数页未列出上市/开售日期。",
        "note": "官方未公布，按可豁免字段处理",
    })
    p["fieldAudit"].append({
        "field": "官方首发起售价",
        "value": "¥4,999（12GB+256GB，媒体口径）",
        "valueAtAudit": "¥4,999（12GB+256GB，媒体口径）",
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
        f"{TODAY} 硬件字段逐项对照小米官网参数页复核（数值前端注入，渲染后核对）",
        f"{TODAY} 厂商官网不公布起售价，价格取环球网/中国青年网一致的发布会报价 4999 元起，界面标注「媒体价」",
        f"{TODAY} 本机为小米 15 的替代项：小米 15 国行页面已下线，存档站不可达，海外站参数与国行不符",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] xia-14p {p['name']} ¥{old_price} → ¥{p.get('priceCN')}，auditStatus=verified_press_price")
    return 0


if __name__ == "__main__":
    sys.exit(main())
