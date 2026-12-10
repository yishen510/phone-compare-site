#!/usr/bin/env python3
"""vivo S60 元气版：九字段全官方，走 verified 档。

**vivo 官网参数页直接写「建议零售价」** —— 这是继苹果之后第二个"官网就给价"的品牌，
用它比找两家媒体省事得多：`https://www.vivo.com.cn/vivo/param/s60e`。

页面原文：
  建议零售价 全网通（V2572A）：
    vivo S60 元气版（8GB+256GB）：2899.00元
    vivo S60 元气版（12GB+256GB）：3199.00元
    vivo S60 元气版（12GB+512GB）：3499.00元
  上市时间 2026年5月
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TMP = ROOT / "_jst" / "tmp"
TODAY = "2026-12-10"
VERIFIED = "verified_official_page_reviewed"

PARAM = "https://www.vivo.com.cn/vivo/param/s60e"
NEWS = "https://www.vivo.com.cn/brand/news/detail?id=1361&type=0"

CASE = dict(
    id="vivo-s60yuanqi", name="vivo S60元气版",
    price=2899, entry="8GB+256GB",
    combos=["8GB+256GB", "12GB+256GB", "12GB+512GB"],
    display="6.59 英寸 AMOLED · 2750×1260 · 最高 144Hz",
    displayTokens=["6.59英寸", "2750×1260", "AMOLED", "60Hz/90Hz/120Hz/144Hz"],
    chip="天玑 7500 满血版", chipToken="天玑 7500 满血版",
    camera="5000 万像素索尼大底柔光主摄 + 110° 超广角；前置 5000 万像素",
    cameraTokens=["5000 万索尼大底柔光主摄", "110° 超视野低畸变超广角镜头", "5000万像素"],
    battery="7200mAh（典型值）", batteryToken="典型容量：7200mAh",
    weight="196克（初夏绿、仲夏夜）/199克（星星海）", weightToken="初夏绿、仲夏夜:约196g",
)


def norm(t: str) -> str:
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s*×\s*", "×", t)
    return t


def fetch_text(url: str) -> str:
    raw = urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}),
        timeout=30,
    ).read().decode("utf-8", "ignore")
    return re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", raw))).replace(",", "")


def main() -> int:
    c = CASE
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}
    p = idx.get(c["id"])
    if not p or p.get("name") != c["name"]:
        print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
        return 1

    TMP.mkdir(parents=True, exist_ok=True)
    out = TMP / "v-s60e-run.txt"
    r = subprocess.run(["node", str(DUMP), PARAM, str(out), "7000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists() or out.stat().st_size < 2000:
        # 实测 vivo 参数页偶尔返回空壳（0 字节），必须挡掉，否则会拿空文本做 token 校验
        print(f"[中止] {c['name']} 官网参数页渲染失败或返回空壳（{out.stat().st_size if out.exists() else '无文件'} 字节）")
        return 1

    t = norm(out.read_text(encoding="utf-8"))
    for tok in c["displayTokens"] + c["cameraTokens"] + [
            c["chipToken"], c["weightToken"], c["batteryToken"],
            "建议零售价", "90W闪充", "2026年5月"]:
        if tok not in t:
            print(f"[中止] {c['name']} 官网参数页未见「{tok}」")
            return 1
    for combo in c["combos"]:
        if combo not in t:
            print(f"[中止] {c['name']} 参数页缺容量档「{combo}」")
            return 1
    # 三档建议零售价必须逐档在页面里，且与要写入的一致
    prices = {"8GB+256GB": 2899, "12GB+256GB": 3199, "12GB+512GB": 3499}
    for combo, val in prices.items():
        # 页面原文第三档写作「（12GB+512GB）： 3499.00元」，冒号后多一个空格，故拆成两段核
        if combo not in t or f"{val}.00元" not in t:
            print(f"[中止] 参数页未见「{combo} / {val}.00元」的建议零售价原文")
            return 1

    news = fetch_text(NEWS)
    if "6月3日正式开售" not in news:
        print("[中止] vivo 新闻稿未见「6 月 3 日正式开售」")
        return 1

    old = p.get("priceCN")
    print(f"[自检] {c['id']} | {c['name']} | ¥{old} → ¥{c['price']}（{c['entry']}） | "
          f"{c['display']} | {c['chip']} | {c['weight']} | {c['battery']}")

    p.update({
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": "90W 有线快充", "weight": c["weight"],
        "storage": " / ".join(c["combos"]), "storageOptions": c["combos"],
        "quoteTargetStorage": c["entry"],
        "priceCN": c["price"], "priceType": "official_launch_msrp",
        "priceText": f"官方建议零售价（{c['entry']}），非当前售价",
        "source": PARAM, "sourceName": "vivo 中国官网参数页（含建议零售价）",
        "priceSource": PARAM, "priceSourceName": "vivo 官网参数页「建议零售价」原文",
        "announcementSource": NEWS,
        "specSource": PARAM, "specSourceName": "vivo 中国官网参数页",
        "auditStatus": "verified",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        "launchMonth": "2026-05", "launchDateDisplay": "2026年06月03日",
        "dataNote": "九字段全部取自 vivo 官网：硬件与建议零售价来自参数页，"
                    "开售日期来自 vivo 官网新闻稿；参数页直接列「建议零售价」，无需媒体口径",
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": c["display"], "valueAtAudit": c["display"], "status": VERIFIED,
         "sourceUrl": PARAM,
         "evidenceText": "参数页「屏幕显示」：尺寸 6.59 英寸；分辨率 2750 × 1260；屏幕材质 AMOLED；"
                         "刷新率 60Hz/90Hz/120Hz/144Hz。",
         "note": "已核"},
        {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
         "sourceUrl": PARAM, "evidenceText": "参数页「处理器」：CPU 型号 天玑 7500 满血版。", "note": "已核"},
        {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
         "sourceUrl": PARAM,
         "evidenceText": "参数页「拍摄功能」：后置双摄 5000 万索尼大底柔光主摄 + 110° 超视野低畸变超广角镜头；"
                         "前置摄像头 5000 万像素。",
         "note": "已核"},
        {"field": "电池", "value": c["battery"], "valueAtAudit": c["battery"], "status": VERIFIED,
         "sourceUrl": PARAM, "evidenceText": "参数页「电池容量」：单电芯，典型容量 7200mAh（3.74V）。",
         "note": "已核"},
        {"field": "充电", "value": "90W 有线快充", "valueAtAudit": "90W 有线快充", "status": VERIFIED,
         "sourceUrl": PARAM, "evidenceText": "参数页「充电规格」：最大支持 90W 闪充（11V 8.2A）。", "note": "已核"},
        {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
         "sourceUrl": PARAM, "evidenceText": "参数页「物理规格」：重量 星星海约 199g；初夏绿、仲夏夜约 196g。",
         "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
         "sourceUrl": PARAM, "evidenceText": "参数页「建议零售价」条目下列出 8GB+256GB、12GB+256GB、12GB+512GB 三档。",
         "note": "已核"},
        {"field": "正式发布/开售日期", "value": "2026年5月上市、6月3日开售",
         "valueAtAudit": "2026年5月上市、6月3日开售", "status": VERIFIED, "sourceUrl": NEWS,
         "evidenceText": "vivo 官网新闻稿：vivo S60 系列即日起开启预售，并于 6 月 3 日正式开售；"
                         "参数页「上市时间」写 2026 年 5 月。",
         "note": "官方新闻稿给到日"},
        {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
         "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）", "status": VERIFIED, "sourceUrl": PARAM,
         "evidenceText": "参数页「建议零售价」原文：vivo S60 元气版（8GB+256GB）：2899.00 元；"
                         "（12GB+256GB）：3199.00 元；（12GB+512GB）：3499.00 元。",
         "note": "官网参数页直接列建议零售价"},
    ]
    p["fieldExemptions"] = []
    p["auditNotes"] = [
        f"{TODAY} 九字段全部官方：硬件与建议零售价取 vivo 官网参数页 {PARAM}",
        f"{TODAY} 开售日取 vivo 官网新闻稿「6 月 3 日正式开售」，上市月份取参数页「2026 年 5 月」",
        f"{TODAY} vivo 参数页直接写「建议零售价」，是继苹果之后第二个官网给价的品牌，无需媒体口径",
    ]
    print(f"[写入] {p['id']} {p['name']} ¥{c['price']}（{c['entry']}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
