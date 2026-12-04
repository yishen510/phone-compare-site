#!/usr/bin/env python3
"""字段核验：荣耀 500 Pro、荣耀 WIN（补 ¥3,000–3,999 档）。

两台都是九字段全官方口径，不走媒体价档：
- 规格页数值前端注入，沿用 dump_rendered.js 渲染后核对；
- 价格与日期来自荣耀官网发布稿（同域名 /cn/news/），发布稿把 SKU 与价格逐档写清。

顺带纠正荣耀 500 Pro 的价格：库里写 3299，官方发布稿是 12GB+256GB **3599 元**
（3299 是荣耀 500 标准版 16GB+512GB 的价格，被串到 Pro 上了）。

荣耀 WIN 的 3999 元在发布稿里写作「起售价」，同段的首销优惠名单只列
12GB+512GB / 16GB+512GB / 16GB+1TB、不含最低容量款，而官方规格页存储首档正是
12GB+256GB —— 「起售价」按定义即最低容量款价格，故记作 12GB+256GB，未作猜测性分配。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-05"
VERIFIED = "verified_official_page_reviewed"

BATCH: dict[str, dict] = {
    "honor-500p": {
        "spec": "https://www.honor.com/cn/phones/honor-500-pro/spec/",
        "news": "https://www.honor.com/cn/news/honor-500-launch/",
        "patch": {
            "display": "6.55 英寸 AMOLED · FHD+ 2736×1264",
            "chip": "骁龙 8 至尊版移动平台",
            "camera": "2 亿像素广角（f/1.9，OIS）+ 5000 万像素长焦（f/2.4，OIS）+ 1200 万像素超广角微距（f/2.2，支持自动对焦）",
            "battery": "8000mAh（典型值）",
            "charging": "80W 有线超级快充 / 50W 无线超级快充",
            "weight": "约 201g（含电池）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "os": "MagicOS 10（基于 Android 16）",
            "launchMonth": "2025-11",
            "launchDateDisplay": "2025年11月24日发布，11月27日10:00开售",
            "type": "全能旗舰",
            "selling": "2 亿像素人像 + 8000mAh 青海湖电池",
            "priceCN": 3599,
            "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（12GB+256GB），非当前售价",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        },
        "fields": {
            "屏幕": ("6.55 英寸 AMOLED · FHD+ 2736×1264",
                     "规格页「屏幕」：屏幕尺寸 6.55英寸；屏幕分辨率 FHD+ 2736x1264 像素；屏幕类型 AMOLED；真10.7亿色，DCI-P3广色域；3840Hz 超高频 PWM 调光。",
                     "spec", ["6.55英寸", "FHD+ 2736x1264 像素", "AMOLED"]),
            "处理器": ("骁龙 8 至尊版移动平台",
                       "规格页「处理器」：CPU型号 骁龙8至尊版移动平台；八核；GPU Adreno 830。",
                       "spec", ["骁龙8至尊版移动平台", "Adreno 830"]),
            "影像": ("2 亿像素广角（f/1.9，OIS）+ 5000 万像素长焦（f/2.4，OIS）+ 1200 万像素超广角微距（f/2.2，支持自动对焦）",
                     "规格页「后置摄像头」：2亿像素广角摄像头（f/1.9光圈，支持OIS光学防抖）、5000万像素长焦摄像头（f/2.4光圈，支持OIS光学防抖）、1200万像素超广角微距摄像头（f/2.2光圈），支持自动对焦。",
                     "spec", ["2亿像素广角摄像头（f/1.9光圈，支持OIS光学防抖）",
                              "5000万像素长焦摄像头（f/2.4光圈，支持OIS光学防抖）",
                              "1200万像素超广角微距摄像头（f/2.2光圈）"]),
            "电池": ("8000mAh（典型值）",
                     "规格页「电池容量」：8000mAh（典型值），额定容量 7800mAh，荣耀青海湖电池。",
                     "spec", ["8000mAh（典型值）", "7800mAh"]),
            "充电": ("80W 有线超级快充 / 50W 无线超级快充",
                     "规格页「有线快充」80W荣耀超级快充（另支持 27W 有线反向充电）；「无线充电」支持 50W 荣耀无线超级快充，支持无线反向充电。",
                     "spec", ["80W荣耀超级快充", "50W荣耀无线超级快充"]),
            "重量": ("约 201g（含电池）",
                     "规格页「尺寸与重量」：重量 约201克（含电池）；厚度 7.75mm。",
                     "spec", ["约201克（含电池）", "7.75mm"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB 四个容量组合。",
                         "spec", ["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"]),
            "正式发布/开售日期": ("2025年11月24日发布，11月27日10:00开售",
                                 "官方发布稿：11月24日，荣耀500系列在杭州正式发布；并于11月27日10:00全渠道正式开售。",
                                 "news", ["11月24日", "11月27日10:00"]),
            "官方首发起售价": ("¥3,599（12GB+256GB）",
                               "官方发布稿：荣耀500 Pro版12GB+256GB、12GB+512GB、16GB+512GB和16GB+1TB版本售价分别为3599元、3899元、4199元和4799元。",
                               "news", ["3599元、3899元、4199元和4799元"]),
        },
        "notes": [
            "库里此前记 3299 元，是荣耀500标准版 16GB+512GB 的价格；官方发布稿 Pro 起售价为 3599 元（12GB+256GB），本次纠正",
            "容量组合补上 16GB+1TB（官网发布稿与规格页均有该档）",
        ],
    },
    "honor-win": {
        "spec": "https://www.honor.com/cn/phones/honor-win/spec/",
        "news": "https://www.honor.com/cn/news/honor-win-launch/",
        "patch": {
            "display": "6.83 英寸 OLED · FHD+ 1272×2800",
            "chip": "第五代骁龙 8 至尊版移动平台",
            "camera": "5000 万像素主摄（1/1.56 英寸，f/1.95，OIS）+ 5000 万像素长焦（f/2.4，OIS）+ 1200 万像素超广角微距（f/2.2，112°）",
            "battery": "10000mAh（典型值）",
            "charging": "100W 有线超级快充 / 80W 无线超级快充",
            "weight": "约 229g（含电池）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "os": "MagicOS 10（基于 Android 16）",
            "launchMonth": "2025-12",
            "launchDateDisplay": "2025年12月26日发布并开售",
            "type": "游戏性能",
            "selling": "185Hz 电竞屏 + 10000mAh 青海湖电池 + 东风涡轮散热",
            "priceCN": 3999,
            "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（12GB+256GB），非当前售价",
            "quoteTargetStorage": "12GB+256GB",
            "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        },
        "fields": {
            "屏幕": ("6.83 英寸 OLED · FHD+ 1272×2800",
                     "规格页「屏幕」：屏幕尺寸 6.83英寸；屏幕分辨率 FHD+ 1272*2800；屏幕类型 OLED；真10.7亿色，DCI-P3广色域；全局峰值亮度 2000nits。发布稿另有 185Hz 刷新率与 5920Hz PWM 调光。",
                     "spec", ["6.83英寸", "FHD+ 1272*2800", "OLED"]),
            "处理器": ("第五代骁龙 8 至尊版移动平台",
                       "规格页「处理器」：CPU型号 第五代骁龙8至尊版移动平台；发布稿称其为「第五代骁龙8至尊芯片」。",
                       "spec", ["第五代骁龙", "至尊版移动平台"]),
            "影像": ("5000 万像素主摄（1/1.56 英寸，f/1.95，OIS）+ 5000 万像素长焦（f/2.4，OIS）+ 1200 万像素超广角微距（f/2.2，112°）",
                     "规格页「后置摄像头」：5000万主摄（1/1.56英寸、ƒ/1.95光圈、支持OIS光学防抖）、5000万像素长焦摄像头（ƒ/2.4光圈，支持OIS光学防抖）、1200万像素超广角微距摄像头（ƒ/2.2光圈，最大112°超广视角）。",
                     "spec", ["5000万主摄（1/1.56英寸", "5000万像素长焦摄像头", "1200万像素超广角微距摄像头"]),
            "电池": ("10000mAh（典型值）",
                     "规格页「电池容量」：10000mAh（典型值），荣耀青海湖电池；发布稿称「10000mAh 巨无霸青海湖电池」。",
                     "spec", ["10000mAh（典型值）"]),
            "充电": ("100W 有线超级快充 / 80W 无线超级快充",
                     "规格页「有线快充」有线充电支持最大100W（20V/5A）超级快充，支持 27W 有线反向快充；「无线充电」支持 80W 荣耀无线超级快充，支持无线反向充电。",
                     "spec", ["有线充电支持最大100W（20V/5A）超级快充", "支持80W荣耀无线超级快充"]),
            "重量": ("约 229g（含电池）",
                     "规格页「尺寸与重量」：重量 约229g（含电池）。",
                     "spec", ["约229g（含电池）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB 四个容量组合。",
                         "spec", ["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"]),
            "正式发布/开售日期": ("2025年12月26日发布并开售",
                                 "官方发布稿：12月26日，荣耀在成都举办新品发布会，正式发布荣耀WIN系列；文末称该系列「现已全面开售」。页面发布时间为 2025-12-26。",
                                 "news", ["12月26日", "现已全面开售"]),
            "官方首发起售价": ("¥3,999（12GB+256GB）",
                               "官方发布稿：荣耀WIN与荣耀WIN RT起售价分别为3999元和2699元；同段首销优惠仅涉荣耀WIN 12GB+512GB、16GB+512GB、16GB+1TB，不含最低容量款；官方规格页存储首档为 12GB+256GB，故 3999 元对应 12GB+256GB。",
                               "news", ["起售价分别为3999元和2699元"]),
        },
        "notes": [
            "「起售价 3999 元」与最低容量 12GB+256GB 的对应关系，依据官方规格页存储首档 + 发布稿首销优惠名单不含该档，未作其它版本的猜测性分配",
        ],
    },
}


def render(url: str, out: Path) -> str:
    proc = subprocess.run(
        ["node", str(DUMP), url, str(out), "9000"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=240,
    )
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}: {(proc.stdout or '')[-200:]} {(proc.stderr or '')[-200:]}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    missing_ids = [pid for pid in BATCH if pid not in index]
    if missing_ids:
        print(f"[中止] 库里缺这些 id：{missing_ids}")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="honor-1205-"))
    texts: dict[str, str] = {}
    for pid, cfg in BATCH.items():
        for kind in ("spec", "news"):
            url = cfg[kind]
            if url in texts:
                continue
            try:
                texts[url] = render(url, tmp / f"{pid}-{kind}.txt")
            except Exception as exc:  # noqa: BLE001
                print(f"[中止] {exc}")
                return 1
            print(f"[渲染] {url} → {len(texts[url])} 字符")

    for pid, cfg in BATCH.items():
        for field, (_v, _e, kind, tokens) in cfg["fields"].items():
            page = texts[cfg[kind]]
            miss = [t for t in tokens if t not in page]
            if miss:
                print(f"[中止] {pid} / {field}：页面里找不到 {miss}")
                return 1
        print(f"[核对] {pid} 九字段证据均命中荣耀官网原文（规格页 + 发布稿）")

    for pid, cfg in BATCH.items():
        p = index[pid]
        old = p.get("priceCN")
        p.update(cfg["patch"])
        p["source"] = cfg["spec"]
        p["sourceName"] = "荣耀中国大陆官方规格页（渲染后核对）"
        p["announcementSource"] = cfg["news"]
        p["priceSource"] = cfg["news"]
        p["priceSourceName"] = "荣耀官网发布稿（含各容量版本售价）"
        p["fieldAudit"] = [
            {"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
             "sourceUrl": cfg[kind], "evidenceText": evidence, "note": "已核"}
            for field, (value, evidence, kind, _t) in cfg["fields"].items()
        ]
        p["fieldExemptions"] = []
        p["auditStatus"] = "verified"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "verified"
        p["auditNotes"] = [
            f"{TODAY} 九字段逐项对照荣耀官方规格页复核（数值前端注入，渲染后核对）",
            f"{TODAY} 价格与发布/开售日期取自荣耀官网发布稿（同域名 /cn/news/），发布稿逐档写明容量与售价",
        ] + [f"{TODAY} {n}" for n in cfg["notes"]]
        print(f"[写入] {pid} {p['name']} ¥{old} → ¥{p['priceCN']}，auditStatus=verified")

    expected = {"honor-500p": 3599, "honor-win": 3999}
    for pid, want in expected.items():
        if index[pid].get("priceCN") != want:
            print(f"[中止] 写入后价格校验失败：{pid} 期望 {want}，实际 {index[pid].get('priceCN')}")
            return 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成] 荣耀 500 Pro / 荣耀 WIN 已按九字段全官方口径入库")
    return 0


if __name__ == "__main__":
    sys.exit(main())
