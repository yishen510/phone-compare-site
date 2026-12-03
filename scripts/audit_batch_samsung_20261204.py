#!/usr/bin/env python3
"""字段核验第五批：三星 Galaxy S25（补 5000–5999，引入三星品牌）。

三星中国官网的规格页同样是前端注入，沿用 dump_rendered.js 渲染后取原文。
价格/日期/芯片/容量来自同站发布稿（news/product/galaxy-s25-ai/），原文写明：
2025-02-11 发布、02-14 开售；S25 建议零售价 5,999 元起，12GB+256GB / 12GB+512GB。

充电字段：三星中国官网规格页与发布稿都不公布充电功率（整页无"充电/快充"字样），
按可豁免字段处理——理由与决定日期写入 fieldExemptions，与 iPhone 15 的处理一致。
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
TODAY = "2026-12-04"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"

SPEC = "https://www.samsung.com.cn/smartphones/galaxy-s25/specs/"
NEWS = "https://www.samsung.com.cn/news/product/galaxy-s25-ai/"

BATCH: dict[str, dict] = {
    "sam-25": {
        "name": "三星 Galaxy S25",
        "patch": {
            "display": "6.2 英寸（直角）/ 6.0 英寸（圆角）· 第二代动态 AMOLED · 2340×1080 · 120Hz",
            "chip": "骁龙 8 至尊版移动平台（for Galaxy）",
            "camera": "5000 万像素广角 + 1000 万像素长焦（3x 光学）+ 1200 万像素超广角；前置 1200 万像素",
            "battery": "4000mAh（典型值）",
            "weight": "162g",
            "storage": "12GB+256GB / 12GB+512GB",
            "launchMonth": "2025-02",
            "launchDateDisplay": "2025年2月11日发布，2月14日开售",
            "source": SPEC,
            "sourceName": "三星中国官网 Galaxy S25 规格页",
            "priceCN": 5999,
            "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": NEWS,
            "priceSourceName": "三星中国新闻中心 Galaxy S25 系列发布稿",
        },
        "fields": {
            "屏幕": ("6.2 英寸（直角）/ 6.0 英寸（圆角）· 第二代动态 AMOLED · 2340×1080 · 120Hz",
                     "规格页「显示屏」：尺寸 6.2英寸(直角)/6.0英寸(圆角)；分辨率 2340 x 1080 (FHD+)；类型 第二代动态AMOLED；最高刷新率 120 Hz。",
                     SPEC, ["6.2英寸(直角)/6.0英寸(圆角)", "2340 x 1080 (FHD+)", "第二代动态AMOLED", "120 Hz"]),
            "处理器": ("骁龙 8 至尊版移动平台（for Galaxy）",
                       "发布稿：Galaxy S25 系列全系搭载骁龙8至尊版移动平台（for Galaxy）。",
                       NEWS, ["骁龙8至尊版移动平台（for Galaxy）"]),
            "影像": ("5000 万像素广角 + 1000 万像素长焦（3x 光学）+ 1200 万像素超广角；前置 1200 万像素",
                     "规格页「摄像头」：后置分辨率 5000万像素+1000万像素+1200万像素；OIS 支持；光学变焦 3 倍；前置 1200 万像素。",
                     SPEC, ["5000万像素+1000万像素+1200万像素", "光学变焦3倍", "前置摄像头 - 分辨率"]),
            "电池": ("4000mAh（典型值）",
                     "规格页「电池」：电池容量 (mAh, 典型值) 4000。",
                     SPEC, ["电池容量 (mAh, 典型值) 4000"]),
            "重量": ("162g", "规格页「重量」：重量 (g) 162。", SPEC, ["重量 (g) 162"]),
            "容量组合": ("12GB+256GB / 12GB+512GB",
                         "发布稿：Galaxy S25 提供 12GB+256GB 和 12GB+512GB 两种存储规格；规格页「存储/内存」列出内存 12GB、存储 256GB。",
                         NEWS, ["12GB+256GB和12GB+512GB"]),
            "正式发布/开售日期": ("2025年2月11日发布，2月14日开售",
                                 "发布稿：2025年2月11日正式推出 Galaxy S25 系列；2月14日全渠道正式开售。",
                                 NEWS, ["2025年2月11日", "2月14日"]),
            "官方首发起售价": ("¥5,999（12GB+256GB）",
                               "发布稿：Galaxy S25 建议零售价 5,999 元起。",
                               NEWS, ["Galaxy S25建议零售价5,999元起"]),
        },
        "exempt": {
            "field": "充电",
            "value": "官方未公布充电功率",
            "evidence": "三星中国官网规格页整页无「充电/快充」条目，发布稿亦未给出有线或无线充电功率，仅有电池容量。",
            "reason": "三星中国官网规格页与发布稿均不公布充电功率（无「充电/快充」条目），仅标注电池容量；该数值无法由厂商侧确认。",
            "decidedAt": TODAY,
        },
    },
}


def render(url: str, out: Path) -> str:
    proc = subprocess.run(
        ["node", str(DUMP), url, str(out), "9000"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=180,
    )
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}: {(proc.stdout or '')[-200:]} {(proc.stderr or '')[-200:]}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}
    tmp = Path(tempfile.mkdtemp(prefix="samsung-"))

    urls = {SPEC, NEWS}
    texts: dict[str, str] = {}
    for i, url in enumerate(sorted(urls)):
        try:
            texts[url] = render(url, tmp / f"p{i}.txt")
        except Exception as exc:  # noqa: BLE001
            print(f"[中止] {exc}")
            return 1
        print(f"[渲染] {url} → {len(texts[url])} 字符")

    for pid, cfg in BATCH.items():
        for field, (_v, _e, url, tokens) in cfg["fields"].items():
            missing = [t for t in tokens if t not in texts[url]]
            if missing:
                print(f"[中止] {pid} / {field}：页面里找不到 {missing}")
                return 1
        # 充电豁免：断言"页面确实没有充电条目"，而不是假设
        if "充电" in texts[SPEC] or "快充" in texts[SPEC]:
            print(f"[中止] {pid}：规格页出现了充电相关字样，豁免前提不成立，需人工复核")
            return 1
        print(f"[核对] {pid} 八字段证据命中官方原文，充电确认官方未公布（可豁免）")

    for pid, cfg in BATCH.items():
        p = index.get(pid)
        if not p:
            print(f"[跳过] 库里没有 {pid}")
            continue
        p.update(cfg["patch"])
        audit = [
            {
                "field": field,
                "value": value,
                "valueAtAudit": value,
                "status": VERIFIED,
                "sourceUrl": url,
                "evidenceText": evidence,
                "note": "已核",
            }
            for field, (value, evidence, url, _t) in cfg["fields"].items()
        ]
        ex = cfg["exempt"]
        audit.append({
            "field": ex["field"],
            "value": ex["value"],
            "valueAtAudit": ex["value"],
            "status": UNVERIFIED,
            "sourceUrl": SPEC,
            "evidenceText": ex["evidence"],
            "note": "官方未公布，按可豁免字段处理",
        })
        p["fieldAudit"] = audit
        p["fieldExemptions"] = [{
            "field": ex["field"],
            "reason": ex["reason"],
            "decidedAt": ex["decidedAt"],
            "decidedBy": "审计",
        }]
        p["auditStatus"] = "verified"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "verified"
        p["charging"] = ex["value"]
        p["auditNotes"] = [
            f"{TODAY} 八字段逐项对照三星中国官网规格页与发布稿复核（规格页数值为前端注入，渲染后核对）",
            f"{TODAY} 充电功率官方不公布（规格页无充电条目），按可豁免字段处理并记录理由",
            f"{TODAY} 价格与开售日期取自官方发布稿：5,999 元起，2025-02-11 发布 / 02-14 开售",
        ]
        print(f"[写入] {pid} {p['name']} ¥{p.get('priceCN')} → auditStatus=verified（8 项已核 + 1 项豁免）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
