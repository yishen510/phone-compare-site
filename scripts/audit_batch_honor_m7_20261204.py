#!/usr/bin/env python3
"""字段核验第九批：荣耀 Magic7（补 ¥4,000–4,999，凑齐五档 8/7/7/7/7）。

规格页前端注入 → dump_rendered.js 渲染后核对；
价格/日期来自官方发布稿：2024-10-30 预售、11-08 开售、4499 元起。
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

SPEC = "https://www.honor.com/cn/phones/honor-magic7/spec/"
NEWS = "https://www.honor.com/cn/news/honor-magic7-launch/"

PATCH = {
    "display": "6.78 英寸 OLED · FHD+ 1264×2800 · 1–120Hz LTPO",
    "chip": "骁龙 8 至尊版移动平台",
    "camera": "5000 万像素广角（1/1.3\"，OIS）+ 5000 万像素超广角（122°）+ 5000 万像素长焦（3x，OIS）",
    "battery": "5650mAh（典型值）",
    "charging": "100W 有线超级快充 / 80W 无线超级快充",
    "weight": "约 199g（含电池）",
    "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
    "launchMonth": "2024-11",
    "launchDateDisplay": "2024年10月30日预售，11月8日开售",
    "source": SPEC,
    "sourceName": "荣耀中国大陆官方规格页",
    "priceCN": 4499,
    "priceType": "official_launch_msrp",
    "priceText": "官方首发起售价（12GB+256GB），非当前售价",
    "priceSource": NEWS,
    "priceSourceName": "荣耀官网 Magic7 系列发布稿",
}

FIELDS = {
    "屏幕": ("6.78 英寸 OLED · FHD+ 1264×2800 · 1–120Hz LTPO",
             "规格页「屏幕」：6.78英寸；FHD+ 1264x2800像素；屏幕类型 OLED；屏幕显示含 1~120Hz LTPO 自适应动态刷新率。",
             SPEC, ["6.78英寸", "FHD+ 1264x2800像素", "屏幕类型", "1~120Hz LTPO自适应动态刷新率"]),
    "处理器": ("骁龙 8 至尊版移动平台", "规格页「处理器」：CPU型号 骁龙8至尊版移动平台。",
               SPEC, ["CPU型号", "8至尊版移动平台"]),
    "影像": ("5000 万像素广角（1/1.3\"，OIS）+ 5000 万像素超广角（122°）+ 5000 万像素长焦（3x，OIS）",
             "规格页「后置摄像头」：5000万广角 1/1.3英寸 OIS、5000万超广角 122°、5000万长焦 3x OIS。",
             SPEC, ["5000万像素广角摄像头：1/1.3英寸超大底感光元件", "5000万像素超广角摄像头", "3x光学变焦"]),
    "电池": ("5650mAh（典型值）", "规格页「电池容量」：5650mAh（典型值），额定 5550mAh。",
             SPEC, ["5650mAh（典型值）"]),
    "充电": ("100W 有线超级快充 / 80W 无线超级快充",
             "规格页「有线快充」100W荣耀超级快充；「无线充电」80W荣耀无线超级快充。",
             SPEC, ["100W荣耀超级快充", "80W荣耀无线超级快充"]),
    "重量": ("约 199g（含电池）", "规格页「尺寸与重量」：重量 约199克（含电池）。",
             SPEC, ["约199克（含电池）"]),
    "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                 "规格页「存储」：12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB。",
                 SPEC, ["12GB+256GB", "12GB+512GB", "16GB+1TB"]),
    "正式发布/开售日期": ("2024年10月30日预售，11月8日开售",
                         "发布稿：荣耀Magic7和荣耀Magic7 Pro将于2024年10月30日21:30开启预售，11月8日10:08正式开售。",
                         NEWS, ["2024年10月30日21:30开启预售", "11月8日10:08"]),
    "官方首发起售价": ("¥4,499（12GB+256GB）",
                       "发布稿：荣耀Magic7 提供四个容量版本，售价4499元起。",
                       NEWS, ["售价4499元起"]),
}


def render(url: str, out: Path) -> str:
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=180)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    p = next((x for x in phones if x["id"] == "honor-magic7"), None)
    if not p:
        print("[跳过] 库里没有 honor-magic7")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="magic7-"))
    texts = {}
    for i, url in enumerate([SPEC, NEWS]):
        texts[url] = render(url, tmp / f"p{i}.txt")
        print(f"[渲染] {url} → {len(texts[url])} 字符")

    for field, (_v, _e, url, tokens) in FIELDS.items():
        missing = [t for t in tokens if t not in texts[url]]
        if missing:
            print(f"[中止] {field}：页面里找不到 {missing}")
            return 1
    print("[核对] honor-magic7 九字段证据均命中官方页面原文")

    p.update(PATCH)
    p["fieldAudit"] = [
        {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
         "sourceUrl": u, "evidenceText": e, "note": "已核"}
        for f, (v, e, u, _t) in FIELDS.items()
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
        f"{TODAY} 价格与日期取自官方发布稿：4499 元起，2024-10-30 预售 / 11-08 开售",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] honor-magic7 {p['name']} ¥{p.get('priceCN')} → auditStatus=verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
