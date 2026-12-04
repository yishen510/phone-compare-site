#!/usr/bin/env python3
"""字段核验（媒体价档）：华为 Pura 80 / Pro / Pro+ / Ultra 四台。

背景：华为中国大陆官网这四台的**规格页不列处理器**（从「玻璃类型」直接跳到
「操作系统」），与 Mate 系列不同，所以处理器无法从规格页取证。改用同域名的
官方客服问答页（`/cn/support/content/zh-cn16061257/`）——华为在那里明确写了
「Pura 80 Pro/Pro+/Ultra 使用麒麟9020芯片，Pura 80 使用麒麟9010S芯片」。

价格：官网规格页无价格；发布会页面的价格由商城接口 `queryMinPriceAndInv`
动态填充，代表的是**当前最低价**而非首发价，按 AUDIT_POLICY 不能拿来当首发价。
因此价格走媒体价档，取 ≥2 家独立媒体一致的发布会报价。

上市日期：官网不列，登记豁免（媒体口径 6 月发布/开售，未用来冒充官方日期）。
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
TODAY = "2026-12-04"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"

CHIP_PAGE = "https://consumer.huawei.com/cn/support/content/zh-cn16061257/"
CHIP_EVIDENCE_COMMON = (
    "华为官网客服问答《HUAWEI Pura 80系列手机芯片相关问题汇总》："
    "Pura 80系列全系使用麒麟旗舰芯片，Pura 80 Pro/Pro+/Ultra使用麒麟9020芯片，"
    "Pura 80使用麒麟9010S芯片。"
)
ANNOUNCE = "https://consumer.huawei.com/cn/press/events/2025/huawei-pura-80-series-and-new-product-launch-event/"

NBD = "https://www.nbd.com.cn/rss/tonghuashun/articles/3954897.html"
CNR = "https://www.cnr.cn/tech/techxp/20250612/t20250612_527206739.shtml"
NFNEWS = "https://www.nfnews.com/content/voApp8q06R.html"
HEBTV = "https://www.hebtv.com/0/0rmhlm/sydw/zw/hbfc/11948230.shtml"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

MODELS = [
    {
        "id": "hua-pura80",
        "spec": "https://consumer.huawei.com/cn/phones/pura80/specs/",
        "specName": "华为中国官网 HUAWEI Pura 80 规格参数页",
        "chip": "麒麟9010S",
        "chipToken": "Pura 80使用麒麟9010S芯片",
        "display": "6.6 英寸 OLED · FHD+ 2760×1256 · 1–120Hz LTPO",
        "displayEv": "规格页「屏幕」：尺寸 6.6 英寸（圆角设计，标准矩形对角线 6.58 英寸）；类型 OLED，支持 1-120 Hz LTPO 自适应刷新率、1440 Hz 高频 PWM 调光、300 Hz 触控采样率；分辨率 FHD+ 2760 × 1256 像素；第二代昆仑玻璃。",
        "displayTok": ["6.6 英寸", "FHD+ 2760 × 1256 像素", "1-120 Hz LTPO", "第二代昆仑玻璃"],
        "camera": "5000 万像素超聚光主摄（F1.4–F4.0，OIS）+ 1200 万像素潜望式长焦（F3.4，OIS）+ 1300 万像素超广角（F2.2）+ 150 万多光谱通道红枫原色摄像头",
        "cameraEv": "规格页「后置摄像头」：5000 万像素超聚光摄像头（F1.4-F4.0 光圈，OIS 光学防抖）、1200 万像素潜望式长焦摄像头（F3.4 光圈，OIS 光学防抖）、1300 万像素超广角摄像头（F2.2 光圈）、150 万多光谱通道红枫原色摄像头。",
        "cameraTok": ["5000 万像素超聚光摄像头（F1.4-F4.0 光圈，OIS 光学防抖）",
                      "1200 万像素潜望式长焦摄像头（F3.4 光圈，OIS 光学防抖）",
                      "1300 万像素超广角摄像头（F2.2 光圈）",
                      "150 万多光谱通道红枫原色摄像头"],
        "battery": "5600mAh（典型值）",
        "batteryEv": "规格页「电池」：5600 mAh（典型值），额定容量 5480 mAh，内置不可拆卸。",
        "batteryTok": ["5600 mAh（典型值）", "电池额定容量为 5480 mAh"],
        "charging": "66W 有线超级快充 / 50W 无线超级快充",
        "chargingEv": "规格页「充电」：有线最大超级快充 66 W（11V/6A），支持 5 W 有线反向充电；无线支持 50 W 华为无线超级快充，支持无线反向充电。",
        "chargingTok": ["最大超级快充 66 W", "50 W 华为无线超级快充"],
        "weight": "约 211g（含电池）",
        "weightEv": "规格页「尺寸与重量」：重量 约 211 克（含电池）。",
        "weightTok": ["约 211 克（含电池）"],
        "storage": "12GB+256GB / 12GB+512GB / 12GB+1TB",
        "storageEv": "规格页「存储」：运行内存 12 GB RAM；机身内存 256 GB / 512 GB / 1 TB ROM；不支持存储卡扩展。",
        "storageTok": ["12 GB RAM", "256 GB / 512 GB / 1 TB ROM"],
        "priceCN": 4699,
        "sku": "12GB+256GB",
        "press": [
            (NBD, "12+256GB 4699元"),
            (NFNEWS, "12GB+256GB售价4699元"),
            (HEBTV, "12G+256G定价4699元"),
        ],
        "pressEv": "每日经济新闻（引「华为终端」官方微博）：Pura 80 数字版三档 12GB+256GB 4699 元、12GB+512GB 5199 元、12GB+1TB 6199 元；南方+、河北网络广播电视台同日报道一致（12G+256G 定价 4699 元）。",
        "pressName": "每日经济新闻 / 南方+ / 河北网络广播电视台（口径一致）",
        "launchDisplay": "2025年7月30日开售（媒体口径，官网未列）",
        "type": "全能旗舰",
        "selling": "影像旗舰系列标准版：6.6 英寸直屏 + 红枫原色影像",
        "os": "HarmonyOS 5.1（官网注明可 HOTA 升级至 HarmonyOS 6 或以上）",
    },
    {
        "id": "hua-pura80p",
        "spec": "https://consumer.huawei.com/cn/phones/pura80-pro/specs/",
        "specName": "华为中国官网 HUAWEI Pura 80 Pro 规格参数页",
        "chip": "麒麟9020",
        "chipToken": "Pura 80 Pro/Pro+/Ultra使用麒麟9020芯片",
        "display": "6.8 英寸 OLED · FHD+ 2848×1276 · 1–120Hz LTPO",
        "displayEv": "规格页「屏幕」：尺寸 6.8 英寸；类型 OLED，支持 1-120 Hz LTPO 自适应刷新率、1440 Hz 高频 PWM 调光、300 Hz 触控采样率；分辨率 FHD+ 2848 × 1276 像素；第二代昆仑玻璃。",
        "displayTok": ["6.8 英寸", "FHD+ 2848 × 1276 像素", "1-120 Hz LTPO", "第二代昆仑玻璃"],
        "camera": "5000 万像素一英寸主摄（F1.6–F4.0，OIS）+ 4800 万像素超聚光微距长焦（F2.1，OIS）+ 4000 万像素超广角（F2.2）+ 150 万多光谱通道红枫原色摄像头",
        "cameraEv": "规格页「后置摄像头」：5000 万像素一英寸摄像头（F1.6-F4.0 光圈，OIS 光学防抖）、4800 万像素超聚光微距长焦摄像头（F2.1 光圈，OIS 光学防抖）、4000 万像素超广角摄像头（F2.2 光圈）、150 万多光谱通道红枫原色摄像头。",
        "cameraTok": ["5000 万像素一英寸摄像头（F1.6-F4.0 光圈，OIS 光学防抖）",
                      "4800 万像素超聚光微距长焦摄像头（F2.1 光圈，OIS 光学防抖）",
                      "4000 万像素超广角摄像头（F2.2 光圈）",
                      "150 万多光谱通道红枫原色摄像头"],
        "battery": "5700mAh（典型值）",
        "batteryEv": "规格页「电池」：5700 mAh（典型值），内置不可拆卸。",
        "batteryTok": ["5700 mAh（典型值）"],
        "charging": "100W 有线超级快充 / 80W 无线超级快充",
        "chargingEv": "规格页「充电」：有线最大超级快充 100 W（20V/5A），支持 18 W 有线反向充电；无线支持 80 W 华为无线超级快充，支持无线反向充电。",
        "chargingTok": ["最大超级快充 100 W", "80 W 华为无线超级快充"],
        "weight": "约 219g（含电池）",
        "weightEv": "规格页「尺寸与重量」：重量 约 219 克（含电池）。",
        "weightTok": ["约 219 克（含电池）"],
        "storage": "12GB+256GB / 12GB+512GB / 12GB+1TB",
        "storageEv": "规格页「存储」：运行内存 12 GB RAM；机身内存 256 GB / 512 GB / 1 TB ROM；不支持存储卡扩展。",
        "storageTok": ["12 GB RAM", "256 GB / 512 GB / 1 TB ROM"],
        "priceCN": 6499,
        "sku": "12GB+256GB",
        "press": [
            (CNR, "华为Pura 80 Pro售价6499元起"),
            (NBD, "Pura 80 Pro版本售价6499元起"),
            (NFNEWS, "华为Pura 80 Pro的起售价由6499元变为5699元"),
        ],
        "pressEv": "央广网：华为 Pura 80 Pro 售价 6499 元起，6 月 14 日 10:08 开售；每日经济新闻同口径（Pura 80 Pro 版本售价 6499 元起）。注：南方+ 报道 7 月 15 日前后该机限时降价 800 元至 5699 元，此处按 AUDIT_POLICY 取发布当时价 6499 元，并在界面标注为媒体口径。",
        "pressName": "央广网 / 每日经济新闻（口径一致）",
        "launchDisplay": "2025年6月14日开售（媒体口径，官网未列）",
        "type": "全能旗舰",
        "selling": "一英寸主摄 + 超聚光微距长焦",
        "os": "HarmonyOS 5.1（官网注明可 HOTA 升级至 HarmonyOS 6 或以上）",
    },
    {
        "id": "hua-pura80pp",
        "spec": "https://consumer.huawei.com/cn/phones/pura80-pro-plus/specs/",
        "specName": "华为中国官网 HUAWEI Pura 80 Pro+ 规格参数页",
        "chip": "麒麟9020",
        "chipToken": "Pura 80 Pro/Pro+/Ultra使用麒麟9020芯片",
        "display": "6.8 英寸 OLED · FHD+ 2848×1276 · 1–120Hz LTPO",
        "displayEv": "规格页「屏幕」：尺寸 6.8 英寸；类型 OLED，支持 1-120 Hz LTPO 自适应刷新率、1440 Hz 高频 PWM 调光、300 Hz 触控采样率；分辨率 FHD+ 2848 × 1276 像素；第二代玄武钢化昆仑玻璃。",
        "displayTok": ["6.8 英寸", "FHD+ 2848 × 1276 像素", "第二代玄武钢化昆仑玻璃"],
        "camera": "5000 万像素一英寸高动态主摄（F1.6–F4.0，OIS）+ 4800 万像素超聚光微距长焦（F2.1，OIS）+ 4000 万像素超广角（F2.2）+ 150 万多光谱通道红枫原色摄像头",
        "cameraEv": "规格页「后置摄像头」：5000 万像素一英寸高动态摄像头（F1.6-F4.0 光圈，OIS 光学防抖）、4800 万像素超聚光微距长焦摄像头（F2.1 光圈，OIS 光学防抖）、4000 万像素超广角摄像头（F2.2 光圈）、150 万多光谱通道红枫原色摄像头。",
        "cameraTok": ["5000 万像素一英寸高动态摄像头（F1.6-F4.0 光圈，OIS 光学防抖）",
                      "4800 万像素超聚光微距长焦摄像头（F2.1 光圈，OIS 光学防抖）",
                      "4000 万像素超广角摄像头（F2.2 光圈）",
                      "150 万多光谱通道红枫原色摄像头"],
        "battery": "5700mAh（典型值）",
        "batteryEv": "规格页「电池」：5700 mAh（典型值），内置不可拆卸。",
        "batteryTok": ["5700 mAh（典型值）"],
        "charging": "100W 有线超级快充 / 80W 无线超级快充",
        "chargingEv": "规格页「充电」：有线最大超级快充 100 W（20V/5A），支持 18 W 有线反向充电；无线支持 80 W 华为无线超级快充，支持无线反向充电。",
        "chargingTok": ["最大超级快充 100 W", "80 W 华为无线超级快充"],
        "weight": "约 219g（含电池）",
        "weightEv": "规格页「尺寸与重量」：重量 约 219 克（含电池）。",
        "weightTok": ["约 219 克（含电池）"],
        "storage": "16GB+512GB / 16GB+1TB",
        "storageEv": "规格页「存储」：运行内存 16 GB RAM；机身内存 512 GB / 1 TB ROM；不支持存储卡扩展。",
        "storageTok": ["16 GB RAM", "512 GB / 1 TB ROM"],
        "priceCN": 7999,
        "sku": "16GB+512GB",
        "press": [
            (CNR, "华为Pura 80 Pro+售价7999元起"),
            (NBD, "Pura 80 Pro+版本售价7999元起"),
            (NFNEWS, "华为Pura 80 Pro+的起售价由7999元变为7199元"),
        ],
        "pressEv": "央广网：华为 Pura 80 Pro+ 售价 7999 元起，6 月 14 日 10:08 开售；每日经济新闻同口径（Pura 80 Pro+ 版本售价 7999 元起）。注：南方+ 报道 7 月 15 日前后限时降价 800 元至 7199 元，此处取发布当时价 7999 元。",
        "pressName": "央广网 / 每日经济新闻（口径一致）",
        "launchDisplay": "2025年6月14日开售（媒体口径，官网未列）",
        "type": "全能旗舰",
        "selling": "釉色天成；一英寸高动态主摄，16GB 内存起步",
        "os": "HarmonyOS 5.1（官网注明可 HOTA 升级至 HarmonyOS 6 或以上）",
    },
    {
        "id": "hua-pura80u",
        "spec": "https://consumer.huawei.com/cn/phones/pura80-ultra/specs/",
        "specName": "华为中国官网 HUAWEI Pura 80 Ultra 规格参数页",
        "chip": "麒麟9020",
        "chipToken": "Pura 80 Pro/Pro+/Ultra使用麒麟9020芯片",
        "display": "6.8 英寸 OLED · FHD+ 2848×1276 · 1–120Hz LTPO",
        "displayEv": "规格页「屏幕」：尺寸 6.8 英寸；类型 OLED，支持 1-120 Hz LTPO 自适应刷新率、1440 Hz 高频 PWM 调光、300 Hz 触控采样率；分辨率 FHD+ 2848 × 1276 像素；第二代玄武钢化昆仑玻璃。",
        "displayTok": ["6.8 英寸", "FHD+ 2848 × 1276 像素", "第二代玄武钢化昆仑玻璃"],
        "camera": "5000 万像素一英寸超高动态主摄（F1.6–F4.0，OIS）+ 5000 万像素超大底长焦（F2.4，传感器位移防抖）+ 1250 万像素大底超长焦（F3.6，传感器位移防抖）+ 4000 万像素超广角（F2.2）+ 150 万多光谱通道红枫原色摄像头",
        "cameraEv": "规格页「后置摄像头」：5000 万像素一英寸超高动态摄像头（F1.6-F4.0 光圈，OIS 光学防抖）、5000 万像素超大底长焦摄像头（F2.4 光圈，传感器位移防抖）、1250 万像素大底超长焦摄像头（F3.6 光圈，传感器位移防抖）、4000 万像素超广角摄像头（F2.2 光圈）、150 万多光谱通道红枫原色摄像头。",
        "cameraTok": ["5000 万像素一英寸超高动态摄像头（F1.6-F4.0 光圈，OIS 光学防抖）",
                      "5000 万像素超大底长焦摄像头（F2.4 光圈，传感器位移防抖）",
                      "1250 万像素大底超长焦摄像头（F3.6 光圈，传感器位移防抖）",
                      "4000 万像素超广角摄像头（F2.2 光圈）",
                      "150 万多光谱通道红枫原色摄像头"],
        "battery": "5700mAh（典型值）",
        "batteryEv": "规格页「电池」：5700 mAh（典型值），内置不可拆卸。",
        "batteryTok": ["5700 mAh（典型值）"],
        "charging": "100W 有线超级快充 / 80W 无线超级快充",
        "chargingEv": "规格页「充电」：有线最大超级快充 100 W（20V/5A），支持 18 W 有线反向充电；无线支持 80 W 华为无线超级快充，支持无线反向充电。",
        "chargingTok": ["最大超级快充 100 W", "80 W 华为无线超级快充"],
        "weight": "约 233.5g（含电池）",
        "weightEv": "规格页「尺寸与重量」：重量 约 233.5 克（含电池）。",
        "weightTok": ["约 233.5 克（含电池）"],
        "storage": "16GB+512GB / 16GB+1TB",
        "storageEv": "规格页「存储」：运行内存 16 GB RAM；机身内存 512 GB / 1 TB ROM；不支持存储卡扩展。",
        "storageTok": ["16 GB RAM", "512 GB / 1 TB ROM"],
        "priceCN": 9999,
        "sku": "16GB+512GB",
        "press": [
            (CNR, "华为Pura 80 Ultra售价9999元起"),
            (NBD, "Pura 80 Ultra版本售价9999元起"),
        ],
        "pressEv": "央广网：华为 Pura 80 Ultra 售价 9999 元起，6 月 26 日 10:08 开售；每日经济新闻同口径（Pura 80 Ultra 版本售价 9999 元起，最高售价 10999 元）。",
        "pressName": "央广网 / 每日经济新闻（口径一致）",
        "launchDisplay": "2025年6月26日开售（媒体口径，官网未列）",
        "type": "影像旗舰",
        "selling": "一镜双目长焦 + 一英寸超高动态主摄",
        "os": "HarmonyOS 5.1（官网注明可 HOTA 升级至 HarmonyOS 6 或以上）",
    },
]

EXEMPT = {
    "field": "正式发布/开售日期",
    "reason": "华为官网这四台的规格页均不列上市/开售日期，发布会页面也没有日期字段；厂商侧无可引用的官方日期，按可豁免字段处理，未用媒体日期冒充官方。",
    "decidedAt": TODAY,
    "decidedBy": "审计",
}


def http_text(url: str, drop_scripts: bool = True) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=45) as r:
        blob = r.read()
        ctype = (r.headers.get("Content-Type") or "").lower()
    m = re.search(r"charset=([\w-]+)", ctype)
    if not m:
        m = re.search(rb'charset=["\']?([\w-]+)', blob[:4096])
    encs = ([m.group(1).decode() if isinstance(m.group(1), bytes) else m.group(1)] if m else []) + ["utf-8", "gb18030"]
    text = ""
    for enc in encs:
        try:
            cand = blob.decode(enc)
        except Exception:  # noqa: BLE001
            continue
        if "\ufffd" not in cand[:5000]:
            text = cand
            break
    if not text:
        text = blob.decode("utf-8", "ignore")
    if drop_scripts:
        text = re.sub(r"<script[\s\S]*?</script>", "", text)
    body = re.sub(r"<style[\s\S]*?</style>", "", text)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    by_id = {x["id"]: x for x in phones}

    missing = [m["id"] for m in MODELS if m["id"] not in by_id]
    if missing:
        print(f"[中止] 库里缺这些 id：{missing}")
        return 1

    chip_text = http_text(CHIP_PAGE, drop_scripts=False)
    print(f"[抓取] 芯片问答页 → {len(chip_text)} 字符")
    if "Pura 80系列全系使用麒麟旗舰芯片" not in chip_text:
        print("[中止] 芯片问答页未命中总述句，页面可能改版")
        return 1

    spec_cache: dict[str, str] = {}
    changes = []

    for m in MODELS:
        pid = m["id"]
        p = by_id[pid]
        spec = m["spec"]
        if spec not in spec_cache:
            spec_cache[spec] = http_text(spec)
            print(f"[抓取] {spec} → {len(spec_cache[spec])} 字符")
        stext = spec_cache[spec]

        if m["chipToken"] not in chip_text:
            print(f"[中止] {pid} 芯片证据未命中：{m['chipToken']}")
            return 1

        fields = [
            ("屏幕", m["display"], m["displayEv"], spec, m["displayTok"]),
            ("影像", m["camera"], m["cameraEv"], spec, m["cameraTok"]),
            ("电池", m["battery"], m["batteryEv"], spec, m["batteryTok"]),
            ("充电", m["charging"], m["chargingEv"], spec, m["chargingTok"]),
            ("重量", m["weight"], m["weightEv"], spec, m["weightTok"]),
            ("容量组合", m["storage"], m["storageEv"], spec, m["storageTok"]),
        ]
        for field, _v, _e, _u, toks in fields:
            miss = [t for t in toks if t not in stext]
            if miss:
                print(f"[中止] {pid} {field}：规格页找不到 {miss}")
                return 1

        hits = []
        for url, token in m["press"]:
            text = ""
            for _ in (1, 2):
                try:
                    text = http_text(url)
                    break
                except Exception:  # noqa: BLE001
                    continue
            if not text:
                print(f"[跳过] {pid} 抓取失败：{url}")
                continue
            if token not in text:
                print(f"[中止] {pid} 媒体来源未命中「{token}」：{url}")
                return 1
            hits.append(url)
        if len(hits) < 2:
            print(f"[中止] {pid} 媒体来源不足 2 家（成功 {len(hits)}）")
            return 1
        print(f"[核对] {pid} 七个硬件字段命中国官网规格页；{len(hits)} 家媒体口径一致 ¥{m['priceCN']}（{m['sku']}）")

        old_price = p.get("priceCN")
        if old_price is not None and int(old_price) != int(m["priceCN"]):
            print(f"[提示] {pid} 价格纠正：¥{old_price} → ¥{m['priceCN']}")

        p.update({
            "display": m["display"],
            "chip": m["chip"],
            "camera": m["camera"],
            "battery": m["battery"],
            "charging": m["charging"],
            "weight": m["weight"],
            "storage": m["storage"],
            "os": m["os"],
            "type": m["type"],
            "selling": m["selling"],
            "source": spec,
            "sourceName": m["specName"],
            "announcementSource": ANNOUNCE,
            "priceCN": m["priceCN"],
            "priceType": "press_reported_launch",
            "priceText": f"媒体口径首发价（{m['sku']}），非当前售价；官网规格页无价格，发布会页价格由商城接口动态填充，无法确认为首发价",
            "priceSource": hits[0],
            "priceSourceName": m["pressName"],
            "quoteTargetStorage": m["sku"],
            "storageOptions": [s.strip() for s in m["storage"].split("/")],
            "launchMonth": "2025-06",
            "launchDateDisplay": m["launchDisplay"],
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True,
            "eligibleForRecommendation": True,
            "verified": True,
            "parameterAuditStatus": "verified",
            "priceAuditStatus": "press_reported",
        })

        p["fieldAudit"] = [
            {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
             "sourceUrl": u, "evidenceText": e, "note": "已核"}
            for f, v, e, u, _t in fields
        ]
        p["fieldAudit"].insert(1, {
            "field": "处理器",
            "value": m["chip"],
            "valueAtAudit": m["chip"],
            "status": VERIFIED,
            "sourceUrl": CHIP_PAGE,
            "evidenceText": CHIP_EVIDENCE_COMMON,
            "note": "规格页无「处理器」条目，改由华为官网客服问答页取证",
        })
        p["fieldAudit"].append({
            "field": "正式发布/开售日期",
            "value": f"官方未列（媒体口径：{m['launchDisplay'].replace('（媒体口径，官网未列）', '')}）",
            "valueAtAudit": "官方未列",
            "status": "unverified_missing_or_insufficient_official_evidence",
            "sourceUrl": spec,
            "evidenceText": "华为官网规格页未列出上市/开售日期；发布会页面无日期字段。",
            "note": "官方未公布，按可豁免字段处理",
        })
        p["fieldAudit"].append({
            "field": "官方首发起售价",
            "value": f"¥{m['priceCN']:,}（{m['sku']}，媒体口径）",
            "valueAtAudit": f"¥{m['priceCN']:,}（{m['sku']}，媒体口径）",
            "status": PRESS,
            "sourceUrl": hits[0],
            "sourceUrls": hits,
            "evidenceText": m["pressEv"],
            "note": "官网无首发价可引用；媒体口径一致，界面标注「媒体价」",
        })
        p["fieldExemptions"] = [dict(EXEMPT)]
        p["auditNotes"] = [
            f"{TODAY} 七个硬件字段逐项对照华为中国官网规格页复核",
            f"{TODAY} 官网规格页不列处理器，改由华为官网客服问答页（zh-cn16061257）取证：{m['chip']}",
            f"{TODAY} 官网规格页无价格、发布会页价格由商城动态填充，价格取 {'/'.join(u.split('/')[2] for u in hits)} 一致的发布会报价 ¥{m['priceCN']}（{m['sku']}），界面标注「媒体价」",
            f"{TODAY} 上市日期官网不列，登记豁免，未用媒体日期冒充官方",
        ]
        changes.append((pid, p["name"], old_price, m["priceCN"]))

    expected = {"hua-pura80": 4699, "hua-pura80p": 6499, "hua-pura80pp": 7999, "hua-pura80u": 9999}
    for pid, want in expected.items():
        got = by_id[pid].get("priceCN")
        if got != want:
            print(f"[中止] 写入后价格校验失败：{pid} 期望 {want}，实际 {got}")
            return 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for pid, name, old, new in changes:
        print(f"[写入] {pid} {name} ¥{old} → ¥{new}，auditStatus=verified_press_price")
    return 0


if __name__ == "__main__":
    sys.exit(main())
