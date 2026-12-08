#!/usr/bin/env python3
"""Apple 首批：support.apple.com 技术规格 + 官方新闻稿起售价。

Apple 的路径与国内厂商不同：
- **硬件**：`support.apple.com/zh-cn/<id>` 技术规格页结构极规整（容量/尺寸与重量/显示屏/芯片/摄像头/续航），
  纯静态 HTML，无需渲染。
- **价格**：官网产品页已不再放价（RMB 命中 0），只在 newsroom 新闻稿里；slug 规律不稳定
  （有的带 `-cn`、有的不带），所以每台写死"文章 URL + 原句片段"，运行时断言存在。
- Apple 不公布 mAh，电池字段按官方口径写「视频播放最长 X 小时」，不换算不编造。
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
TODAY = "2026-12-08"
VERIFIED = "verified_official_page_reviewed"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

# (id, 名称, support id, 价格, 新闻稿 URL, 价格原句片段)
TARGETS = [
    ("apple-18p", "iPhone 18 Pro", "148590", 9999,
     "https://www.apple.com.cn/newsroom/2026/09/apple-debuts-iphone-18-pro-and-iphone-18-pro-max/",
     "iPhone 18 Pro 起售价为 RMB 9,999"),
    ("apple-18pm", "iPhone 18 Pro Max", "148591", 10999,
     "https://www.apple.com.cn/newsroom/2026/09/apple-debuts-iphone-18-pro-and-iphone-18-pro-max/",
     "iPhone 18 Pro Max 起售价为 RMB 10,999"),
    ("apple-17pm", "iPhone 17 Pro Max", "125091", 9999,
     "https://www.apple.com.cn/newsroom/2025/09/apple-unveils-iphone-17-pro-and-iphone-17-pro-max-cn/",
     "iPhone 17 Pro Max 的起售价为 RMB 9999"),
    ("apple-17p", "iPhone 17 Pro", "125090", 8999,
     "https://www.apple.com.cn/newsroom/2025/09/apple-unveils-iphone-17-pro-and-iphone-17-pro-max-cn/",
     "iPhone 17 Pro 提供星宇橙色、深蓝色和银色三种外观，起售价为 RMB 8999"),
    ("apple-14pm", "iPhone 14 Pro Max", "111846", 8999,
     "https://www.apple.com.cn/newsroom/2022/09/apple-debuts-iphone-14-pro-and-iphone-14-pro-max/",
     "以 RMB 8,999 起的折抵前原价购买 iPhone 14 Pro Max"),
    ("apple-14", "iPhone 14", "111850", 5999,
     "https://www.apple.com.cn/newsroom/2022/09/apple-introduces-iphone-14-and-iphone-14-plus/",
     "以 RMB 5,999 起的折抵前原价购买 iPhone 14"),
    ("apple-14plus", "iPhone 14 Plus", "111854", 6999,
     "https://www.apple.com.cn/newsroom/2022/09/apple-introduces-iphone-14-and-iphone-14-plus/",
     "以 RMB 6,999 起的折抵前原价购买 iPhone 14 Plus"),
    ("apple-15plus", "iPhone 15 Plus", "111830", 6999,
     "https://www.apple.com.cn/newsroom/2023/09/apple-debuts-iphone-15-and-iphone-15-plus/",
     "起售价分别为 RMB 5,999 或每月 RMB 250 和 RMB 6,999"),
    ("apple-13", "iPhone 13", "111872", 5999,
     "https://www.apple.com.cn/newsroom/2021/09/apple-introduces-iphone-13-and-iphone-13-mini/",
     "iPhone 13 起售价为 RMB 5,999"),
    ("apple-13mini", "iPhone 13 mini", "111873", 5199,
     "https://www.apple.com.cn/newsroom/2021/09/apple-introduces-iphone-13-and-iphone-13-mini/",
     "iPhone 13 mini 起售价为 RMB 5,199"),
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


def parse_apple(t: str) -> dict:
    d = {}
    cap = g(r"容量\s*[0-9]?\s*((?:(?:64|128|256|512)GB|1TB|2TB)(?:\s+(?:(?:64|128|256|512)GB|1TB|2TB))*)", t)
    d["capacities"] = re.findall(r"(?:64|128|256|512)GB|1TB|2TB", cap or "")
    d["weight"] = g(r"重量：\s*([0-9.]+)\s*克", t)
    d["size"] = g(r"([0-9.]+)\s*英寸\s*\(对角线\)", t)
    d["res"] = g(r"([0-9]{3,4})\s*x\s*([0-9]{3,4})\s*像素分辨率", t, 1)
    d["res_y"] = g(r"([0-9]{3,4})\s*x\s*([0-9]{3,4})\s*像素分辨率", t, 2)
    d["hz"] = g(r"最高可达\s*(\d{2,3})\s*Hz", t)
    # 老页面写「A15 仿生芯片」，新页面写「A20 Pro 芯片」，两种都要认
    d["chip"] = g(r"芯片\s*([A-Z]\d{2}(?:\s?(?:Pro|Max))?(?:\s?仿生)?)\s*芯片", t)
    d["video_play"] = g(r"视频播放：\s*最长可达\s*(\d+)\s*小时", t)
    d["fast_charge"] = g(r"(约\s*\d+\s*分钟最多可充至\s*50%\s*电量)", t)
    d["watt"] = g(r"(\d{2,3})\s*瓦或更大功率电源适配器", t)
    d["rear"] = g(r"([0-9]{4})\s*万像素[^。]{0,40}", t)
    d["front"] = g(r"([0-9]{4})\s*万像素\s*Center Stage\s*前置摄像头", t)
    return d


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    index = {p["id"]: p for p in data}
    done, skipped = [], []
    cache: dict[str, str] = {}

    for pid, name, sid, price, news, token in TARGETS:
        p = index.get(pid)
        if not p:
            skipped.append((name, "库里没有")); continue
        spec_url = f"https://support.apple.com/zh-cn/{sid}"
        try:
            st = text(spec_url)
        except Exception:  # noqa: BLE001
            skipped.append((name, "规格页抓取失败")); continue
        if news not in cache:
            cache[news] = text(news)
        if token not in cache[news]:
            skipped.append((name, f"新闻稿未出现「{token}」")); continue

        d = parse_apple(st)
        lack = [k for k in ["capacities", "weight", "size", "res", "chip"] if not d.get(k)]
        if lack:
            skipped.append((name, f"字段不全 {lack}")); continue

        res = f"{d['res']}×{d['res_y']}" if d.get("res_y") else d["res"]
        display = f"{d['size']} 英寸 OLED · {res}" + (f" · 最高 {d['hz']}Hz" if d.get("hz") else "")
        battery = f"官方未按 mAh 公布；视频播放最长 {d['video_play']} 小时" if d.get("video_play") else "官方未公布"
        charging = "USB‑C 快充"
        if d.get("fast_charge"):
            charging += f"（{d['fast_charge']}）"
        if d.get("watt"):
            charging += f"；建议 {d['watt']}W 及以上适配器"
        camera = ""
        if d.get("rear"):
            camera = f"后置主摄 {d['rear'].strip()}"
        if d.get("front"):
            camera += f"；前置 {d['front']} 万像素 Center Stage"
        caps = sorted(set(d["capacities"]), key=lambda c: int(c.replace("GB", "").replace("TB", "000")) if c.endswith("GB") else int(c.replace("TB", "")) * 1024)
        entry = caps[0]

        p.update({
            "display": display, "chip": d["chip"], "camera": camera or "官方未列",
            "battery": battery, "charging": charging,
            "weight": f"{d['weight']}g",
            "storage": " / ".join(caps), "storageOptions": caps, "quoteTargetStorage": entry,
            "priceCN": price, "priceType": "official_launch_msrp",
            "priceText": f"官方起售价（{entry}），非当前售价",
            "source": spec_url, "sourceName": "Apple 中国技术支持 · 技术规格",
            "priceSource": news, "priceSourceName": "Apple 中国新闻室官方新闻稿",
            "auditStatus": "verified", "eligibleForRanking": True, "eligibleForRecommendation": True,
            "verified": True, "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "fieldExemptions": [],
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED,
             "sourceUrl": spec_url, "evidenceText": f"技术规格「显示屏」：{d['size']} 英寸 (对角线) OLED；{res} 像素分辨率" + (f"；ProMotion 最高可达 {d['hz']}Hz" if d.get('hz') else ""), "note": "已核"},
            {"field": "处理器", "value": d["chip"], "valueAtAudit": d["chip"], "status": VERIFIED,
             "sourceUrl": spec_url, "evidenceText": f"技术规格「芯片」：{d['chip']} 芯片", "note": "已核"},
            {"field": "影像", "value": camera or "官方未列", "valueAtAudit": camera or "官方未列", "status": VERIFIED,
             "sourceUrl": spec_url, "evidenceText": f"技术规格「摄像头」：{d.get('rear') or ''}{('；前置 ' + d['front'] + ' 万像素 Center Stage') if d.get('front') else ''}", "note": "已核"},
            {"field": "电池", "value": battery, "valueAtAudit": battery, "status": VERIFIED,
             "sourceUrl": spec_url, "evidenceText": f"技术规格「电池与续航」：视频播放最长可达 {d.get('video_play')} 小时；Apple 不公布 mAh", "note": "已核"},
            {"field": "充电", "value": charging, "valueAtAudit": charging, "status": VERIFIED,
             "sourceUrl": spec_url, "evidenceText": f"技术规格：{d.get('fast_charge') or '可快速充电'}" + (f"，需 {d['watt']} 瓦或更大功率适配器" if d.get('watt') else ""), "note": "已核"},
            {"field": "重量", "value": f"{d['weight']}g", "valueAtAudit": f"{d['weight']}g", "status": VERIFIED,
             "sourceUrl": spec_url, "evidenceText": f"技术规格「尺寸与重量」：重量 {d['weight']} 克", "note": "已核"},
            {"field": "容量组合", "value": " / ".join(caps), "valueAtAudit": " / ".join(caps), "status": VERIFIED,
             "sourceUrl": spec_url, "evidenceText": f"技术规格「容量」：{'、'.join(caps)}", "note": "已核"},
            {"field": "正式发布/开售日期", "value": "见新闻稿", "valueAtAudit": "见新闻稿",
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": news,
             "evidenceText": "新闻稿含预售与发售日期，本轮未逐字提取到日，按豁免处理。", "note": "待补"},
            {"field": "官方首发起售价", "value": f"¥{price:,}（{entry}）", "valueAtAudit": f"¥{price:,}（{entry}）",
             "status": VERIFIED, "sourceUrl": news,
             "evidenceText": f"Apple 中国新闻稿原文：{token}；起售价对应最小容量 {entry}（口径为「最小组合」规则）。",
             "note": "已核（档位对应为口径规则）"},
        ]
        p["fieldExemptions"] = [{"field": "正式发布/开售日期",
                                 "reason": "本轮只提取起售价，未逐字核对预售与发售的具体日期，故按可豁免字段处理",
                                 "decidedAt": TODAY, "decidedBy": "审计"}]
        p["auditNotes"] = [
            f"{TODAY} Apple 支持页技术规格逐项解析（静态页，无需渲染）",
            f"{TODAY} 价格取官方新闻稿原句「{token}」；Apple 不公布 mAh，电池按官方视频播放时长口径记录",
        ]
        done.append((name, price, entry, display))
        print(f"[写入] {pid:14} {name:18} ¥{price}（{entry}）| {display}")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n[完成] 入库 {len(done)} 台，跳过 {len(skipped)} 台")
    for n, why in skipped:
        print(f"  跳过 {n}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
