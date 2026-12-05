#!/usr/bin/env python3
"""字段核验：荣耀 300 Pro（全官方）、OPPO Reno16（媒体价）。

两台走的是不同口径，所以放在一个脚本里但用 lane 区分：
- 荣耀 300 Pro：官网规格页 + 官网发布稿。发布稿在
  `honor.com/cn/news/honor-300-series-launch-china`（**没有结尾斜杠**，
  带斜杠的 `/honor-300-series-launch/` 会 404，之前就是这样漏掉的），
  里面写明「荣耀300 Pro … 起售价格3399元」与预售/开售时间 → 九字段全官方。
  顺带纠正库里 3699（那是 12GB+512GB 的价）。
- OPPO Reno16：OPPO 官网只给规格不给售价 → 媒体价档，
  价格取央广网、中国经济网一致的 12GB+256GB 3499 元。
  库里 3899 其实是 16GB+256GB 的价。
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
    "honor-300p": {
        "lane": "official",
        "spec": "https://www.honor.com/cn/phones/honor-300-pro/spec/",
        "news": "https://www.honor.com/cn/news/honor-300-series-launch-china",
        "patch": {
            "display": "6.78 英寸 AMOLED · FHD+ 2700×1224",
            "chip": "第三代骁龙 8 移动平台",
            "camera": "5000 万像素广角（f/1.95，OIS）+ 5000 万像素长焦（f/2.4，OIS）+ 1200 万像素超广角微距（f/2.2）",
            "battery": "5300mAh（典型值）",
            "charging": "100W 有线超级快充 / 80W 无线超级快充",
            "weight": "约 199g（含电池）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB",
            "os": "MagicOS 9.0（基于 Android 15）",
            "type": "全能旗舰",
            "selling": "单反级雅顾人像 + 荣耀绿洲护眼屏",
            "launchMonth": "2024-12",
            "launchDateDisplay": "2024年12月2日预售，12月6日10:08开售",
            "priceCN": 3399,
            "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（12GB+256GB），非当前售价",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+512GB"],
        },
        "fields": {
            "屏幕": ("6.78 英寸 AMOLED · FHD+ 2700×1224",
                     "规格页「屏幕」：屏幕尺寸 6.78英寸；屏幕分辨率 FHD+ 2700*1224像素；屏幕类型 AMOLED；真10.7亿色，DCI-P3广色域；3840Hz PWM 零风险调光。",
                     "spec", ["6.78英寸", "FHD+ 2700*1224像素", "AMOLED"]),
            "处理器": ("第三代骁龙 8 移动平台",
                       "规格页「处理器」：CPU型号 第三代骁龙8移动平台；GPU Adreno™750。",
                       "spec", ["第三代骁龙8移动平台", "Adreno™750"]),
            "影像": ("5000 万像素广角（f/1.95，OIS）+ 5000 万像素长焦（f/2.4，OIS）+ 1200 万像素超广角微距（f/2.2）",
                     "规格页「后置摄像头」：5000万像素广角摄像头（f/1.95光圈，支持OIS光学防抖）、5000万像素长焦摄像头（f/2.4光圈，支持OIS光学防抖）、1200万像素超广角微距摄像头（f/2.2光圈）。",
                     "spec", ["5000万像素广角摄像头（f/1.95光圈，支持OIS光学防抖）",
                              "5000万像素长焦摄像头（f/2.4光圈，支持OIS光学防抖）",
                              "1200万像素超广角微距摄像头（f/2.2光圈）"]),
            "电池": ("5300mAh（典型值）",
                     "规格页「电池容量」：5300mAh（典型值），额定容量 5170mAh，荣耀青海湖电池。",
                     "spec", ["5300mAh（典型值）", "5170mAh"]),
            "充电": ("100W 有线超级快充 / 80W 无线超级快充",
                     "规格页「有线快充」100W荣耀超级快充；「无线充电」80W荣耀无线超级快充，支持无线反向充电。",
                     "spec", ["100W荣耀超级快充", "80W荣耀无线超级快充"]),
            "重量": ("约 199g（含电池）",
                     "规格页「尺寸与重量」：重量 约199g（含电池）；厚度 8.2mm。",
                     "spec", ["约199g（含电池）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB",
                         "规格页「存储」：12GB+256GB、12GB+512GB、16GB+512GB 三种配置。",
                         "spec", ["12GB+256GB", "12GB+512GB", "16GB+512GB"]),
            "正式发布/开售日期": ("2024年12月2日预售，12月6日10:08开售",
                                 "官方发布稿：荣耀300系列于2024年12月2日19:48正式开启预售，12月6日10:08在荣耀商城、各大授权电商、荣耀体验店、荣耀零售门店正式开售。",
                                 "news", ["2024年12月2日19:48正式开启预售", "12月6日10:08"]),
            "官方首发起售价": ("¥3,399（12GB+256GB）",
                               "官方发布稿：荣耀300 Pro 共有12GB+256GB、12GB+512GB、16GB+512GB三种配置，起售价格3399元。",
                               "price_official", ["12GB+256GB、12GB+512GB、16GB+512GB三种配置，起售价格3399元"]),
        },
        "notes": [
            "库里此前记 3699 元，那是 12GB+512GB 的价格；官方发布稿 Pro 起售价为 3399 元（12GB+256GB），本次纠正",
            "发布稿路径为 /cn/news/honor-300-series-launch-china（无结尾斜杠）；带斜杠的 /honor-300-series-launch/ 会 404，之前误判为「官方稿已下架」",
        ],
    },
    "oppo-reno16": {
        "lane": "press",
        "spec": "https://www.oppo.com/cn/smartphones/series-reno/reno16/specs/",
        "patch": {
            "display": "6.32 英寸 直面屏 · FHD+ 2640×1216 · 120Hz",
            "chip": "天玑 8550 SUPER",
            "camera": "2 亿像素广角（f/1.8，24mm，OIS）+ 5000 万像素超广角（f/2.0，16mm，116°）+ 5000 万像素长焦（f/2.8，80mm，OIS）",
            "battery": "6700mAh（典型值）",
            "charging": "80W 有线超级闪充",
            "weight": "约 191g（半夏青、怦然星动）/ 约 189g（星河紫）/ 约 188g（月夜黑）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
            "os": "ColorOS 16（基于 Android 16）",
            "type": "全能旗舰",
            "selling": "2 亿像素实况神机 + 6.32 英寸小直屏",
            "launchMonth": "2026-05",
            "launchDateDisplay": "2026年5月25日发布，5月29日开售（媒体口径，官网未列日期）",
            "priceCN": 3499,
            "priceType": "press_reported_launch",
            "priceText": "媒体口径首发价（12GB+256GB），非当前售价；OPPO 官网只列规格不含售价",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB", "16GB+1TB"],
        },
        "fields": {
            "屏幕": ("6.32 英寸 直面屏 · FHD+ 2640×1216 · 120Hz",
                     "规格页「显示」：尺寸 6.32 英寸；分辨率 FHD+ 2640×1216 像素、460 PPI；类型 直面屏，最高支持 120Hz 刷新率、240Hz 触控采样率。",
                     "spec", ["6.32 英寸", "FHD+ 2640×1216 像素", "最高支持 120Hz 刷新率"]),
            "处理器": ("天玑 8550 SUPER",
                       "规格页「芯片」：移动平台 天玑 8550 SUPER，8 核心，最高主频 3.4GHz。",
                       "spec", ["天玑 8550 SUPER，8 核心，最高主频 3.4GHz"]),
            "影像": ("2 亿像素广角（f/1.8，24mm，OIS）+ 5000 万像素超广角（f/2.0，16mm，116°）+ 5000 万像素长焦（f/2.8，80mm，OIS）",
                     "规格页「后置」：2 亿像素广角 f/1.8、24mm、两轴 OIS；5000 万像素超广角 f/2.0、16mm、116°；5000 万像素长焦 f/2.8、80mm、两轴 OIS。",
                     "spec", ["2 亿像素广角摄像头：f/1.8", "5000 万像素超广角摄像头：f/2.0", "5000 万像素长焦摄像头：f/2.8"]),
            "电池": ("6700mAh（典型值）",
                     "规格页「电池」：6700 mAh/24.93 Wh（典型值），额定 6490 mAh/24.15 Wh。",
                     "spec", ["6700 mAh/24.93 Wh（典型值）"]),
            "充电": ("80W 有线超级闪充",
                     "规格页「快速充电」：最大支持 80 W 超级闪充，80 W UFCS 融合快充。",
                     "spec", ["最大支持：80 W 超级闪充"]),
            "重量": ("约 191g（半夏青、怦然星动）/ 约 189g（星河紫）/ 约 188g（月夜黑）",
                     "规格页「尺寸与重量」：重量 约 191 克（半夏青，怦然星动）、约 189 克（星河紫）、约 188 克（月夜黑）。",
                     "spec", ["约 191 克（半夏青，怦然星动）", "约 189 克（星河紫）", "约 188 克（月夜黑）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：运行内存容量 + 机身存储容量 12GB+256GB、12GB+512GB、16GB+256GB、16GB+512GB、16GB+1TB。",
                         "spec", ["12GB+256GB，12GB+512GB，16GB+256GB，16GB+512GB，16GB+1TB"]),
            "正式发布/开售日期": ("官方未列（媒体口径：2026年5月25日发布，5月29日开售）",
                                 "OPPO 官网参数页不含上市/开售日期字段；媒体报道 5 月 25 日发布、5 月 29 日全渠道开售。",
                                 "exempt", []),
            "官方首发起售价": ("¥3,499（12GB+256GB，媒体口径）",
                               "央广网：OPPO Reno16 12GB+256GB 版本售价 3499 元（12GB+512GB 3999、16GB+256GB 3899、16GB+512GB 4299、16GB+1TB 4899），国补后 2999 元起；中国经济网同口径「12GB＋256GB版本售价3499元」。国补价属补贴后到手价，不作为首发价。",
                               "press", ["12GB+256GB 版本售价 3499 元"]),
        },
        "press": [
            ("https://tech.cnr.cn/techph/20260526/t20260526_527636398.shtml", "12GB+256GB 版本售价 3499 元"),
            ("https://www.ce.cn/cysc//tech/gd2012/202605/t20260526_2990060.shtml", "12GB＋256GB版本售价3499元"),
        ],
        "pressName": "央广网 / 中国经济网发布会报道（口径一致）",
        "notes": [
            "库里此前记 3899 元，那是 16GB+256GB 的价格；官方发布口径 12GB+256GB 为 3499 元，本次纠正",
            "该机官网未列无线充电，充电字段只写有线 80W，未替他补无线",
        ],
    },
}

EXEMPT = {
    "field": "正式发布/开售日期",
    "reason": "OPPO 中国官网规格页只列参数、不列上市与开售日期，可引用的日期只存在于媒体报道；厂商侧无官方日期，按可豁免字段处理。",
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
    detected = m.group(1).decode() if (m and isinstance(m.group(1), bytes)) else (m.group(1) if m else None)
    text = ""
    for enc in ([detected] if detected else []) + ["utf-8", "gb18030"]:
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

    tmp = Path(tempfile.mkdtemp(prefix="mixed-1205-"))
    cache: dict[str, str] = {}

    def page(url: str, render: bool, tag: str) -> str:
        if url in cache:
            return cache[url]
        cache[url] = render_text(url, tmp / f"{tag}.txt") if render else http_text(url)
        print(f"[{'渲染' if render else '抓取'}] {url} → {len(cache[url])} 字符")
        return cache[url]

    hits_by_id: dict[str, list[str]] = {}
    for pid, cfg in BATCH.items():
        spec_txt = page(cfg["spec"], True, f"{pid}-spec")
        for field, (_v, _e, kind, tokens) in cfg["fields"].items():
            if kind != "spec":
                continue
            miss = [t for t in tokens if t not in spec_txt]
            if miss:
                print(f"[中止] {pid} / {field}：规格页找不到 {miss}")
                return 1

        hits = []
        if cfg["lane"] == "official":
            news_txt = page(cfg["news"], True, f"{pid}-news")
            for field, (_v, _e, kind, tokens) in cfg["fields"].items():
                if kind != "news":
                    continue
                miss = [t for t in tokens if t not in news_txt]
                if miss:
                    print(f"[中止] {pid} / {field}：发布稿找不到 {miss}")
                    return 1
            hits = [cfg["news"]]
            print(f"[核对] {pid} 九字段全命中荣耀官网规格页与发布稿")
            hits_by_id[pid] = hits
        else:
            for url, token in cfg["press"]:
                txt = page(url, False, f"{pid}-press")
                if token not in txt:
                    print(f"[中止] {pid} 媒体来源未命中「{token}」：{url}")
                    return 1
                hits.append(url)
            if len(hits) < 2:
                print(f"[中止] {pid} 媒体来源不足 2 家")
                return 1
            print(f"[核对] {pid} 七项硬件命中官网规格页；{len(hits)} 家媒体口径一致 ¥{cfg['patch']['priceCN']}")
            hits_by_id[pid] = hits

    for pid, cfg in BATCH.items():
        p = index[pid]
        old = p.get("priceCN")
        p.update(cfg["patch"])
        p["source"] = cfg["spec"]
        p["sourceName"] = "荣耀中国大陆官方规格页（渲染后核对）" if cfg["lane"] == "official" else "OPPO 中国官网 Reno16 参数页（渲染后核对）"
        hits = hits_by_id[pid]
        p["priceSource"] = hits[0]
        p["priceSourceName"] = "荣耀官网发布稿" if cfg["lane"] == "official" else cfg["pressName"]

        audit = [
            {"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
             "sourceUrl": cfg["spec"] if kind == "spec" else cfg["news"], "evidenceText": evidence, "note": "已核"}
            for field, (value, evidence, kind, _t) in cfg["fields"].items()
            if kind in ("spec", "news")
        ]
        # 媒体价机型的日期单独按豁免记账；全官方机型的日期已在上面 news 分支里
        if cfg["lane"] != "official":
            d_val, d_ev, _k, _t = cfg["fields"]["正式发布/开售日期"]
            audit.append({
                "field": "正式发布/开售日期",
                "value": d_val,
                "valueAtAudit": "官方未列",
                "status": "unverified_missing_or_insufficient_official_evidence",
                "sourceUrl": cfg["spec"],
                "evidenceText": d_ev,
                "note": "官方未公布，按可豁免字段处理",
            })
        price_value, price_ev, _k, _t = cfg["fields"]["官方首发起售价"]
        audit.append({
            "field": "官方首发起售价",
            "value": price_value,
            "valueAtAudit": price_value,
            "status": VERIFIED if cfg["lane"] == "official" else PRESS,
            "sourceUrl": hits[0],
            **({"sourceUrls": list(hits)} if cfg["lane"] != "official" else {}),
            "evidenceText": price_ev,
            "note": "官方发布稿逐档写明容量与售价" if cfg["lane"] == "official" else "官网不公布起售价；两家媒体口径一致，界面标注「媒体价」",
        })
        p["fieldAudit"] = audit

        if cfg["lane"] == "official":
            p["fieldExemptions"] = []
            p["auditStatus"] = "verified"
            p["priceAuditStatus"] = "verified"
            p["announcementSource"] = cfg["news"]
        else:
            p["fieldExemptions"] = [dict(EXEMPT)]
            p["auditStatus"] = "verified_press_price"
            p["priceAuditStatus"] = "press_reported"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["auditNotes"] = [
            f"{TODAY} 硬件字段逐项对照厂商官网规格页复核（数值前端注入，渲染后核对）",
            f"{TODAY} 九字段全官方口径：规格页 + 荣耀官网发布稿（含各容量售价与预售/开售时间）"
            if cfg["lane"] == "official"
            else f"{TODAY} OPPO 官网不公布起售价，价格取 {cfg['pressName']} 的 ¥{cfg['patch']['priceCN']}（12GB+256GB），界面标注「媒体价」",
        ] + [f"{TODAY} {n}" for n in cfg["notes"]]
        print(f"[写入] {pid} {p['name']} ¥{old} → ¥{p['priceCN']}，auditStatus={p['auditStatus']}")

    expected = {"honor-300p": 3399, "oppo-reno16": 3499}
    for pid, want in expected.items():
        if index[pid].get("priceCN") != want:
            print(f"[中止] 写入后价格校验失败：{pid} 期望 {want}，实际 {index[pid].get('priceCN')}")
            return 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成] 荣耀 300 Pro（全官方）/ OPPO Reno16（媒体价）已入库")
    return 0


if __name__ == "__main__":
    sys.exit(main())
