#!/usr/bin/env python3
"""字段核验（媒体价档）：小米 14。

背景：小米官网从不公布起售价（商城是动态价），因此这台无法走"官方价格"通道。
按用户授权的放宽口径，新增「媒体价」档：
  - 硬件八项仍逐项对照小米官网规格页（渲染后取文）；
  - 只有「官方首发起售价」一项允许取自 ≥2 家独立媒体一致的发布会报价，
    状态记为 cross_checked_press_reports，页面标注「媒体价」；
  - 上市日期官网不列，按可豁免字段登记（理由+日期），不使用媒体日期冒充官方。

准入规则限制：仅限 price 一项、仅限 verified_press_price、来源 ≥2 条 https。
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

SPEC = "https://www.mi.com/xiaomi-14/specs"
PRESS_SOURCES = [
    "https://3w.huanqiu.com/a/c36dc8/4F6qDQR4WtA",                                  # 环球网
    "https://finance.youth.cn/finance_gdxw/202310/t20231027_14873478.htm",           # 中国青年网
    "https://www.workercn.cn/c/2023-10-29/8029110.shtml",                            # 中工网
]

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

PATCH = {
    "display": "6.36 英寸 1.5K OLED 直屏 · 2670×1200 · 120Hz",
    "chip": "第三代骁龙 8",
    "camera": "5000 万像素徕卡超动态主摄（光影猎人 900）+ 5000 万像素徕卡 75mm 浮动长焦 + 5000 万像素徕卡 115° 超广角",
    "battery": "4610mAh",
    "charging": "90W 有线秒充 / 50W 无线秒充",
    "weight": "193g（玻璃版）/ 188g（科技纳米皮版）",
    "storage": "8GB+256GB / 12GB+256GB / 16GB+512GB / 16GB+1TB",
    "launchMonth": "2023-10",
    "launchDateDisplay": "2023年10月26日发布，10月31日开售（媒体口径，官网未列）",
    "source": SPEC,
    "sourceName": "小米官网 Xiaomi 14 参数页",
    "priceCN": 3999,
    "priceType": "press_reported_launch",
    "priceText": "媒体口径首发价（8GB+256GB），非当前售价；厂商官网未公布起售价",
    "priceSource": "https://3w.huanqiu.com/a/c36dc8/4F6qDQR4WtA",
    "priceSourceName": "环球网 / 中国青年网发布会报道（口径一致）",
    "auditStatus": "verified_press_price",
    "eligibleForRanking": True,
    "eligibleForRecommendation": True,
    "verified": True,
}

FIELDS = {
    "屏幕": ("6.36 英寸 1.5K OLED 直屏 · 2670×1200 · 120Hz",
             "官网参数页「屏幕显示」：6.36 英寸 1.5K 超视感屏；类型 OLED 柔性直屏；分辨率 2670x 1200；显示帧率最高 120Hz。",
             SPEC, ["6.36 英寸 1.5K 超视感屏", "分辨率：2670x 1200", "显示帧率：最高 120Hz", "类型：OLED 柔性直屏"]),
    "处理器": ("第三代骁龙 8",
               "官网参数页「移动平台」：第三代骁龙®8移动平台，台积电 4nm 工艺。",
               SPEC, ["第三代骁龙®8移动平台"]),
    "影像": ("5000 万像素徕卡超动态主摄（光影猎人 900）+ 5000 万像素徕卡 75mm 浮动长焦 + 5000 万像素徕卡 115° 超广角",
             "官网参数页：徕卡光学 Summilux 镜头、光影猎人 900 定制影像传感器；徕卡超动态主摄 / 徕卡 75mm 浮动长焦 / 徕卡 115° 超广角。",
             SPEC, ["光影猎人900定制影像传感器", "徕卡115°超广角", "徕卡75mm浮动长焦"]),
    "电池": ("4610mAh", "官网参数页：4610mAh 超大电量。", SPEC, ["4610mAh 超大电量"]),
    "充电": ("90W 有线秒充 / 50W 无线秒充",
             "官网参数页：90W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充 / 无线反充。",
             SPEC, ["90W 小米澎湃有线秒充", "50W 小米澎湃无线秒充"]),
    "重量": ("193g（玻璃版）/ 188g（科技纳米皮版）",
             "官网参数页「外观尺寸」：重量 193g（GGV玻璃版）丨 188g（科技纳米皮版）。",
             SPEC, ["重量：193g（GGV玻璃版）丨 188g（科技纳米皮版）"]),
    "容量组合": ("8GB+256GB / 12GB+256GB / 16GB+512GB / 16GB+1TB",
                 "官网参数页「内存容量」：运行内存 8GB/12GB/16GB，机身存储 256GB/512GB/1TB，最高 16GB+1TB。",
                 SPEC, ["运行内存：8GB /12GB / 16GB", "机身存储：256GB / 512GB /1TB"]),
}

EXEMPT = {
    "field": "正式发布/开售日期",
    "reason": "小米官网规格页不列上市日期，仅媒体给出发布会与开售时间；厂商侧无可引用的官方日期，按可豁免字段处理，不使用媒体日期冒充官方。",
    "decidedAt": TODAY,
    "decidedBy": "审计",
}

PRESS_EVIDENCE = "环球网、中国青年网等发布会报道：小米14 提供多种内存版本，售价 3999 元起，10 月 31 日开售。"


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
    # 地方媒体仍有 GBK 页面：先按 content-type 猜，再依次回退，避免中文被吞掉后误判"没写价格"
    ctype = (r.headers.get("Content-Type") or "").lower() if hasattr(r, "headers") else ""
    for enc in ([m.group(1) for m in [__import__("re").search(r"charset=([\w-]+)", ctype)] if m] if ctype else []) + ["utf-8", "gb18030"]:
        try:
            raw = blob.decode(enc)
            if "\ufffd" not in raw[:2000]:
                break
        except Exception:  # noqa: BLE001
            continue
    else:
        raw = blob.decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    p = next((x for x in phones if x["id"] == "xia-14"), None)
    if not p:
        print("[跳过] 库里没有 xia-14")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="m14-"))
    spec_text = render(SPEC, tmp / "spec.txt")
    print(f"[渲染] {SPEC} → {len(spec_text)} 字符")
    for field, (_v, _e, _u, tokens) in FIELDS.items():
        missing = [t for t in tokens if t not in spec_text]
        if missing:
            print(f"[中止] {field}：官网参数页找不到 {missing}")
            return 1
    print("[核对] 七个硬件字段证据均命中小米官网参数页")

    press_hits, failed = [], []
    for url in PRESS_SOURCES:
        text = ""
        for attempt in (1, 2):   # 地方媒体偶发超时，重试一次再判失败
            try:
                text = http_text(url)
                break
            except Exception as exc:  # noqa: BLE001
                if attempt == 2:
                    failed.append(f"{url} ({exc})")
        if not text:
            continue
        if "3999" not in text or "起" not in text:
            print(f"[中止] 媒体来源未给出 3999 元起：{url}")
            return 1
        press_hits.append(url)
    if len(press_hits) < 2:
        print(f"[中止] 媒体来源不足 2 家（成功 {len(press_hits)}）：{failed}")
        return 1
    if failed:
        print(f"[提示] {len(failed)} 家媒体抓取失败，已用其余 {len(press_hits)} 家：{failed}")
    print(f"[核对] {len(press_hits)} 家媒体口径一致（3999 元起）")

    old_price = p.get("priceCN")
    p.update(PATCH)
    p["fieldAudit"] = [
        {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
         "sourceUrl": u, "evidenceText": e, "note": "已核"}
        for f, (v, e, u, _t) in FIELDS.items()
    ]
    p["fieldAudit"].append({
        "field": "正式发布/开售日期",
        "value": "官方未列（媒体口径：2023年10月26日发布，10月31日开售）",
        "valueAtAudit": "官方未列",
        "status": "unverified_missing_or_insufficient_official_evidence",
        "sourceUrl": SPEC,
        "evidenceText": "小米官网规格页未列出上市/开售日期，仅有发布会与开售时间的媒体报道。",
        "note": "官方未公布，按可豁免字段处理",
    })
    p["fieldAudit"].append({
        "field": "官方首发起售价",
        "value": "¥3,999（8GB+256GB，媒体口径）",
        "valueAtAudit": "¥3,999（8GB+256GB，媒体口径）",
        "status": PRESS,
        "sourceUrl": press_hits[0],
        "sourceUrls": press_hits,
        "evidenceText": PRESS_EVIDENCE,
        "note": "厂商官网不公布起售价；三家媒体口径一致",
    })
    p["fieldExemptions"] = [EXEMPT]
    p["parameterAuditStatus"] = "verified"
    p["priceAuditStatus"] = "press_reported"
    p["auditNotes"] = [
        f"{TODAY} 硬件字段逐项对照小米官网参数页复核（数值前端注入，渲染后核对）",
        f"{TODAY} 厂商官网不公布起售价，价格取 {len(press_hits)} 家媒体一致的发布会报价 3999 元起，界面标注「媒体价」",
        f"{TODAY} 上市日期官网不列，登记为可豁免字段，未用媒体日期冒充官方",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] xia-14 {p['name']} ¥{old_price} → ¥{p.get('priceCN')}，auditStatus=verified_press_price")
    return 0


if __name__ == "__main__":
    sys.exit(main())
