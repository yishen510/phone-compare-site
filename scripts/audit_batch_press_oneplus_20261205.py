#!/usr/bin/env python3
"""字段核验（媒体价档）：一加 15 / 一加 Ace 5 Pro / 一加 13T（补 ¥3,000–3,999 档）。

一加中国官网只给规格、不给起售价（走 OPPO 商城/电商渠道），故沿用媒体价档：
- 硬件七项逐项对照 oneplus.com/cn/<型号>/specs；
- 价格取两家独立媒体一致的发布会报价，每台都写明具体容量与金额；
- 上市日期官网不列，登记豁免，媒体日期只进 launchDateDisplay，不冒充官方。

取文方式按页而异：Ace 5 Pro 的规格表是服务端渲染的（curl 就有），
一加 15 / 13T 的参数表由前端注入（curl 只拿到 meta 描述里的 mAh），必须渲染后核对。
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

BATCH: dict[str, dict] = {
    "op-15": {
        "name": "一加 15",
        "spec": "https://www.oneplus.com/cn/15/specs",
        "render": True,
        "patch": {
            "display": "6.78 英寸 直面屏 · FHD+ 2772×1272 · 1–120Hz（部分场景最高 165Hz）",
            "chip": "第五代骁龙®8 至尊版移动平台",
            "camera": "5000 万像素广角（f/1.8，24mm，OIS）+ 5000 万像素超广角（f/2.0，16mm，116°）+ 5000 万像素长焦（f/2.8，85mm，OIS）",
            "battery": "7300mAh（典型值，双电芯等效）",
            "charging": "120W 有线超级闪充 / 50W 无线闪充",
            "weight": "约 211g（原色沙丘）/ 约 215g（绝对黑、雾光紫）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
            "os": "ColorOS 16（基于 Android 16）",
            "type": "全能旗舰",
            "selling": "165Hz 超高刷 + 7300mAh 冰川电池 + 三 5000 万像素影像",
            "launchMonth": "2025-10",
            "launchDateDisplay": "2025年10月27日发布，10月28日10:00开售（媒体口径，官网未列日期）",
            "priceCN": 3999,
            "priceType": "press_reported_launch",
            "priceText": "媒体口径首发价（12GB+256GB），非当前售价；一加官网只列规格不含售价",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        },
        "fields": {
            "屏幕": ("6.78 英寸 直面屏 · FHD+ 2772×1272 · 1–120Hz（部分场景最高 165Hz）",
                     "规格页「屏幕」：屏幕尺寸 6.78 英寸；直面屏；分辨率 FHD+ 2772×1272 像素；屏幕刷新率 1-120Hz 智能切换，部分场景最高支持 165Hz。",
                     "spec", ["6.78 英寸", "FHD+ 2772×1272 像素", "1-120Hz 智能切换，部分场景最高支持 165Hz"]),
            "处理器": ("第五代骁龙®8 至尊版移动平台",
                       "规格页「处理平台」：CPU型号 第五代骁龙®8至尊版移动平台，3 纳米，GPU Adreno™840@1200MHz。",
                       "spec", ["第五代骁龙®8至尊版移动平台", "Adreno™840@1200MHz"]),
            "影像": ("5000 万像素广角（f/1.8，24mm，OIS）+ 5000 万像素超广角（f/2.0，16mm，116°）+ 5000 万像素长焦（f/2.8，85mm，OIS）",
                     "规格页「后置摄像头」：广角（主摄）5000 万像素 f/1.8、等效 24 毫米、两轴 OIS；超广角 5000 万像素 f/2.0、16 毫米、116°；长焦 5000 万像素 f/2.8、85 毫米、两轴 OIS。",
                     "spec", ["广角（主摄）：5000 万像素", "超广角摄像头：5000 万像素", "长焦摄像头：5000 万像素"]),
            "电池": ("7300mAh（典型值，双电芯等效）",
                     "规格页「电池」：2×3650 mAh/27.6 Wh（典型值），等效 7300 mAh；额定 2×3575 mAh，等效 7150 mAh。",
                     "spec", ["2×3650 mAh/27.6 Wh（典型值），等效 7300 mAh 电池能量"]),
            "充电": ("120W 有线超级闪充 / 50W 无线闪充",
                     "规格页「快速充电」：最大支持 120 W 超级闪充、120 W UFCS 融合快充；无线充电最大支持 50 W 无线闪充。",
                     "spec", ["最大支持：120 W 超级闪充", "50 W 无线闪充"]),
            "重量": ("约 211g（原色沙丘）/ 约 215g（绝对黑、雾光紫）",
                     "规格页「外观尺寸」：机身重量 约 211 克（原色沙丘）、约 215 克（绝对黑，雾光紫）。",
                     "spec", ["约 211 克（原色沙丘）", "约 215 克（绝对黑，雾光紫）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：运行内存容量+机身存储容量 12GB+256GB、12GB+512GB、16GB+256GB、16GB+512GB、16GB+1TB。",
                         "spec", ["12GB+256GB，12GB+512GB，16GB+256GB，16GB+512GB，16GB+1TB"]),
            "官方首发起售价": ("¥3,999（12GB+256GB，媒体口径）",
                               "中国经济新闻网发布会报道逐档列出：12GB+256GB 售价 3999 元、16GB+256GB 4299 元、12GB+512GB 4599 元、16GB+512GB 4899 元、16GB+1TB 5399 元；网易（齐鲁壹点）同口径「12GB+256GB售价3999元」。",
                               "press", ["12GB+256GB，售价 3999 元"]),
        },
        "press": [
            ("https://www.cet.com.cn/wzsy/kjzx/10271741.shtml", "12GB+256GB，售价 3999 元"),
            ("https://www.163.com/dy/article/KCUV8UDJ0530WJIN.html", "12GB+256GB售价3999元"),
        ],
        "pressName": "中国经济新闻网 / 网易（齐鲁壹点）发布会报道（口径一致）",
        "notes": ["一加 15 于 10 月 28 日 10:00 开售，价格按 12GB+256GB 3999 元记，未按当前电商到手价改写"],
    },
    "op-ace5p": {
        "name": "一加 Ace 5 Pro",
        "spec": "https://www.oneplus.com/cn/ace-5-pro/specs",
        "render": False,
        "patch": {
            "display": "6.78 英寸 直面屏 · FHD+ 2780×1264 · 1–120Hz",
            "chip": "高通骁龙®8 至尊版移动平台",
            "camera": "5000 万像素广角（f/1.8，24mm，OIS）+ 800 万像素超广角（f/2.2，16mm，112°）+ 200 万像素微距（f/2.4）",
            "battery": "6100mAh（典型值，双电芯等效）",
            "charging": "100W 有线超级闪充",
            "weight": "约 203g（星穹紫、潜航黑）/ 约 217g（白月瓷-陶瓷特别版）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
            "os": "ColorOS 15（基于 Android 15）",
            "type": "游戏性能",
            "selling": "骁龙 8 至尊版 + 6100mAh 冰川电池 + 100W 快充",
            "launchMonth": "2024-12",
            "launchDateDisplay": "2024年12月26日发布，12月31日10:00开售（媒体口径，官网未列日期）",
            "priceCN": 3399,
            "priceType": "press_reported_launch",
            "priceText": "媒体口径首发价（12GB+256GB），非当前售价；一加官网只列规格不含售价",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        },
        "fields": {
            "屏幕": ("6.78 英寸 直面屏 · FHD+ 2780×1264 · 1–120Hz",
                     "规格页「屏幕」：尺寸 6.78 英寸；直面屏；分辨率 FHD+ 2780×1264 像素；刷新率 1-120Hz 智能切换，最高支持 120Hz。",
                     "spec", ["尺寸：6.78 英寸", "分辨率：FHD+ 2780×1264像素", "刷新率：1-120Hz智能切换，最高支持120Hz"]),
            "处理器": ("高通骁龙®8 至尊版移动平台",
                       "规格页「处理平台」：平台 高通骁龙®8 至尊版移动平台，SoC 工艺 3nm，GPU Adreno™ 830。",
                       "spec", ["平台：高通骁龙®8 至尊版移动平台"]),
            "影像": ("5000 万像素广角（f/1.8，24mm，OIS）+ 800 万像素超广角（f/2.2，16mm，112°）+ 200 万像素微距（f/2.4）",
                     "规格页「相机」：广角（主摄）5000 万像素 f/1.8、24mm、两轴 OIS；超广角 800 万像素 f/2.2、16mm、112°；微距 200 万像素 f/2.4、22mm。",
                     "spec", ["广角（主摄）：5000 万像素", "超广角摄像头: 800 万像素", "微距摄像头: 200 万像素"]),
            "电池": ("6100mAh（典型值，双电芯等效）",
                     "规格页「电池与充电」：电池 不可拆卸，双电芯等效 6100mAh（典型值），额定等效 5940mAh。",
                     "spec", ["电池：不可拆卸，双电芯等效 6100mAh"]),
            "充电": ("100W 有线超级闪充", "规格页「电池与充电」：有线快充 100W 超级闪充。", "spec", ["有线快充：100W 超级闪充"]),
            "重量": ("约 203g（星穹紫、潜航黑）/ 约 217g（白月瓷-陶瓷特别版）",
                     "规格页「外观尺寸」：重量 约 203g（星穹紫，潜航黑）、约 217g（白月瓷-陶瓷特别版）。",
                     "spec", ["约 203g（星穹紫 , 潜航黑）", "约 217g（白月瓷-陶瓷特别版）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：配置组合 12GB+256GB、12GB+512GB、16GB+256GB、16GB+512GB、16GB+1TB。",
                         "spec", ["配置组合：12GB+256GB、12GB+512GB、16GB+256GB、16GB+512GB、16GB+1TB"]),
            "官方首发起售价": ("¥3,399（12GB+256GB，媒体口径）",
                               "腾讯新闻发布会汇总：一加Ace5 Pro 12GB+256GB：3399元（16GB+256GB 3699 元、12GB+512GB 3999 元、16GB+512GB 4199 元、16GB+1TB 4699 元）；IT之家同口径「一加 Ace 5 Pro 12GB+256GB：3399 元」。",
                               "press", ["12GB+256GB：3399元"]),
        },
        "press": [
            ("https://news.qq.com/rain/a/20241226A0AI0M00", "12GB+256GB：3399元"),
            ("https://m.ithome.com/html/820382.htm", "一加 Ace 5 Pro 12GB+256GB：3399 元"),
        ],
        "pressName": "腾讯新闻 / IT之家发布会报道（口径一致）",
        "notes": ["微距按官网规格页记 200 万像素（第三方参数页写 1600 万，属转写错误，不采信）"],
    },
    "op-13t": {
        "name": "一加 13T",
        "spec": "https://www.oneplus.com/cn/13t/specs",
        "render": True,
        "patch": {
            "display": "6.32 英寸 直面屏 · FHD+ 2640×1216 · 1–120Hz",
            "chip": "骁龙®8 至尊版移动平台",
            "camera": "5000 万像素广角（f/1.8，24mm，OIS）+ 5000 万像素长焦（f/2.0，2 倍光学）",
            "battery": "6260mAh（典型值）",
            "charging": "80W 有线超级闪充",
            "weight": "约 185g（含电池）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
            "os": "ColorOS 15（基于 Android 15）",
            "type": "全能旗舰",
            "selling": "6.32 英寸小直屏 + 6260mAh 冰川电池",
            "launchMonth": "2025-04",
            "launchDateDisplay": "2025年4月24日发布，4月30日10:00开售（媒体口径，官网未列日期）",
            "priceCN": 3399,
            "priceType": "press_reported_launch",
            "priceText": "媒体口径首发价（12GB+256GB），非当前售价；一加官网只列规格不含售价",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        },
        "fields": {
            "屏幕": ("6.32 英寸 直面屏 · FHD+ 2640×1216 · 1–120Hz",
                     "规格页「屏幕」：屏幕尺寸 6.32 英寸；直面屏；分辨率 FHD+ 2640×1216 像素；刷新率 1-120Hz 智能切换，最高支持 120Hz。",
                     "spec", ["6.32 英寸", "FHD+ 2640×1216像素", "1-120Hz 智能切换，最高支持 120Hz"]),
            "处理器": ("骁龙®8 至尊版移动平台",
                       "规格页「处理平台」：CPU型号 骁龙®8至尊版移动平台，3 纳米，GPU Adreno™ 830 @1100MHz。",
                       "spec", ["骁龙®8至尊版移动平台", "Adreno™ 830 @1100MHz"]),
            "影像": ("5000 万像素广角（f/1.8，24mm，OIS）+ 5000 万像素长焦（f/2.0，2 倍光学）",
                     "规格页「后置摄像头」：5000 万像素广角 f/1.8、24 毫米、两轴 OIS；5000 万像素长焦 f/2.0，支持 2 倍光学长焦。",
                     "spec", ["5000 万像素广角摄像头：f/1.8", "5000 万像素长焦摄像头：f/2.0"]),
            "电池": ("6260mAh（典型值）",
                     "规格页「电池容量」：6260 mAh/23.98 Wh（典型值），额定 6145 mAh/23.54 Wh。",
                     "spec", ["6260 mAh/23.98 Wh（典型值）"]),
            "充电": ("80W 有线超级闪充",
                     "规格页「快速充电」：80 W 融合快充，80 W 超级闪充。",
                     "spec", ["80 W 融合快充，80 W 超级闪充"]),
            "重量": ("约 185g（含电池）", "规格页「外观尺寸」：机身重量 约 185 克。", "spec", ["约 185 克"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：RAM容量+ROM容量 12GB+256GB、12GB+512GB、16GB+256GB、16GB+512GB、16GB+1TB。",
                         "spec", ["12GB+256GB,12GB+512GB,16GB+256GB,16GB+512GB,16GB+1TB"]),
            "官方首发起售价": ("¥3,399（12GB+256GB，媒体口径）",
                               "深圳新闻网：售价如下 12GB＋256GB版本3399元（国补后2899元）…16GB+1TB版本4499元；成都商报同口径「起售价 3399 元，国补到手价2899 元起」。国补价为补贴后到手价，不作为首发价。",
                               "press", ["12GB＋256GB版本3399元"]),
        },
        "press": [
            ("https://www.sznews.com/news/content/2025-04/24/content_31548925.htm", "12GB＋256GB版本3399元"),
            ("https://static.cdsb.com/micropub/HxhArticles/202504/25/a728a1a5e55efa9f601460bf2ccec984.html", "起售价 3399 元"),
        ],
        "pressName": "深圳新闻网 / 成都商报发布会报道（口径一致）",
        "notes": ["该机没有超广角，后置只有广角+长焦两颗，影像描述按官网规格页如实写，未沿用第三方「三摄」说法"],
    },
}

EXEMPT = {
    "field": "正式发布/开售日期",
    "reason": "一加中国官网规格页只列参数、不列上市与开售日期，可引用的日期只存在于媒体报道；厂商侧无官方日期，按可豁免字段处理。",
    "decidedAt": TODAY,
    "decidedBy": "审计",
}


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


def render_text(url: str, out: Path) -> str:
    proc = subprocess.run(
        ["node", str(DUMP), url, str(out), "9000"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=240,
    )
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}: {(proc.stdout or '')[-200:]}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    missing = [pid for pid in BATCH if pid not in index]
    if missing:
        print(f"[中止] 库里缺这些 id：{missing}")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="oneplus-1205-"))
    spec_texts: dict[str, str] = {}
    press_texts: dict[str, str] = {}

    for pid, cfg in BATCH.items():
        url = cfg["spec"]
        try:
            spec_texts[url] = render_text(url, tmp / f"{pid}-spec.txt") if cfg["render"] else http_text(url)
        except Exception as exc:  # noqa: BLE001
            print(f"[中止] {exc}")
            return 1
        print(f"[{'渲染' if cfg['render'] else '抓取'}] {url} → {len(spec_texts[url])} 字符")

    for pid, cfg in BATCH.items():
        for field, (_v, _e, kind, tokens) in cfg["fields"].items():
            if kind != "spec":
                continue
            page = spec_texts[cfg["spec"]]
            miss = [t for t in tokens if t not in page]
            if miss:
                print(f"[中止] {pid} / {field}：官网规格页找不到 {miss}")
                return 1

        hits = []
        for url, token in cfg["press"]:
            if url not in press_texts:
                text = ""
                for _ in (1, 2):
                    try:
                        text = http_text(url)
                        break
                    except Exception:  # noqa: BLE001
                        continue
                if not text:
                    text = render_text(url, tmp / f"{pid}-press.txt")
                press_texts[url] = text
            page = press_texts[url]
            if token not in page:
                print(f"[中止] {pid} 媒体来源未命中「{token}」：{url}")
                return 1
            hits.append(url)
        if len(hits) < 2:
            print(f"[中止] {pid} 媒体来源不足 2 家（成功 {len(hits)}）")
            return 1
        print(f"[核对] {pid} 七项硬件命中国官网；{len(hits)} 家媒体口径一致 ¥{cfg['patch']['priceCN']}（12GB+256GB）")

    for pid, cfg in BATCH.items():
        p = index[pid]
        old = p.get("priceCN")
        p.update(cfg["patch"])
        p["source"] = cfg["spec"]
        p["sourceName"] = "一加中国官网规格页（渲染后核对）" if cfg["render"] else "一加中国官网规格页"
        p["priceSource"] = cfg["press"][0][0]
        p["priceSourceName"] = cfg["pressName"]
        p["auditStatus"] = "verified_press_price"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "press_reported"

        audit = [
            {"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
             "sourceUrl": cfg["spec"], "evidenceText": evidence, "note": "已核"}
            for field, (value, evidence, _k, _t) in cfg["fields"].items()
            if _k == "spec"
        ]
        audit.append({
            "field": "正式发布/开售日期",
            "value": f"官方未列（媒体口径：{cfg['patch']['launchDateDisplay'].split('（')[0]}）",
            "valueAtAudit": "官方未列",
            "status": "unverified_missing_or_insufficient_official_evidence",
            "sourceUrl": cfg["spec"],
            "evidenceText": "一加中国官网规格参数页不含上市/开售日期字段。",
            "note": "官方未公布，按可豁免字段处理",
        })
        price_value, price_ev, _k, _t = cfg["fields"]["官方首发起售价"]
        audit.append({
            "field": "官方首发起售价",
            "value": price_value,
            "valueAtAudit": price_value,
            "status": PRESS,
            "sourceUrl": hits[0],
            "sourceUrls": list(hits),
            "evidenceText": price_ev,
            "note": "一加官网不公布起售价；两家媒体口径一致，界面标注「媒体价」",
        })
        p["fieldAudit"] = audit
        p["fieldExemptions"] = [dict(EXEMPT)]
        p["auditNotes"] = [
            f"{TODAY} 七项硬件字段逐项对照一加中国官网规格页复核",
            f"{TODAY} 一加官网不公布起售价，价格取 {cfg['pressName']} 的 ¥{cfg['patch']['priceCN']}（12GB+256GB），界面标注「媒体价」",
            f"{TODAY} 上市日期官网不列，登记豁免，媒体日期只写在展示字段、不冒充官方",
        ] + [f"{TODAY} {n}" for n in cfg["notes"]]
        print(f"[写入] {pid} {p['name']} ¥{old} → ¥{p['priceCN']}，auditStatus=verified_press_price")

    expected = {"op-15": 3999, "op-ace5p": 3399, "op-13t": 3399}
    for pid, want in expected.items():
        if index[pid].get("priceCN") != want:
            print(f"[中止] 写入后价格校验失败：{pid} 期望 {want}，实际 {index[pid].get('priceCN')}")
            return 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成] 一加 15 / Ace 5 Pro / 13T 已按媒体价档入库")
    return 0


if __name__ == "__main__":
    sys.exit(main())
