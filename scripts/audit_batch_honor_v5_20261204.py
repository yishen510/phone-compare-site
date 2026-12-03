#!/usr/bin/env python3
"""字段核验第六批：荣耀 Magic V5（补 ¥6,000 以上档，折叠屏）。

规格页同样是前端注入，沿用 dump_rendered.js 渲染后核对。
价格/日期来自官方发布稿：2025-07-02 发布、07-04 开售、售价 8999 元起。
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

SPEC = "https://www.honor.com/cn/phones/honor-magic-v5/spec/"
NEWS = "https://www.honor.com/cn/news/honor-magic-v5-launch/"

BATCH: dict[str, dict] = {
    "honor-v5": {
        "name": "荣耀 Magic V5",
        "patch": {
            "display": "内屏 7.95 英寸 2352×2172 / 外屏 6.43 英寸 2376×1060 · OLED",
            "chip": "骁龙 8 至尊版移动平台",
            "camera": "5000 万像素广角（f/1.6）+ 5000 万像素超广角（f/2.0）+ 6400 万像素潜望式长焦（f/2.5，激光对焦）",
            "battery": "5820mAh（典型，12GB+256GB / 16GB+512GB）/ 6100mAh（16GB+1TB）",
            "charging": "66W 有线超级快充 / 50W 无线超级快充",
            "weight": "约 217g（暖白色）/ 约 222g（其他颜色）",
            "storage": "12GB+256GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2025-07",
            "launchDateDisplay": "2025年7月2日发布，7月4日开售",
            "source": SPEC,
            "sourceName": "荣耀中国大陆官方规格页",
            "priceCN": 8999,
            "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（12GB+256GB），非当前售价",
            "priceSource": NEWS,
            "priceSourceName": "荣耀官网 Magic V5 发布稿",
        },
        "fields": {
            "屏幕": ("内屏 7.95 英寸 2352×2172 / 外屏 6.43 英寸 2376×1060 · OLED",
                     "规格页「屏幕」：内屏 7.95英寸 2352x2172像素；外屏 6.43英寸 2376x1060像素。",
                     SPEC, ["内屏：7.95英寸", "外屏：6.43英寸", "内屏：2352x2172像素", "外屏：2376x1060像素"]),
            "处理器": ("骁龙 8 至尊版移动平台",
                       "规格页「处理器」：CPU型号 骁龙8至尊版移动平台。",
                       SPEC, ["CPU型号 骁龙8至尊版移动平台"]),
            "影像": ("5000 万像素广角（f/1.6）+ 5000 万像素超广角（f/2.0）+ 6400 万像素潜望式长焦（f/2.5，激光对焦）",
                     "规格页「后置摄像头」：5000万像素广角 f/1.6、5000万像素超广角 f/2.0、6400万像素潜望式长焦 f/2.5。",
                     SPEC, ["5000万像素广角摄像头(f/1.6光圈)", "6400万像素潜望式长焦摄像头"]),
            "电池": ("5820mAh（典型，12GB+256GB / 16GB+512GB）/ 6100mAh（16GB+1TB）",
                     "规格页「电池容量」：16GB+1TB 版本 6100mAh，其他版本 5820mAh（均为典型值）。",
                     SPEC, ["16GB+1TB 版本：6100mAh（典型值）", "其他版本：5820mAh（典型值）"]),
            "充电": ("66W 有线超级快充 / 50W 无线超级快充",
                     "规格页「有线快充」66W荣耀超级快充；「无线充电」50W荣耀无线超级快充。",
                     SPEC, ["66W荣耀超级快充", "50W荣耀无线超级快充"]),
            "重量": ("约 217g（暖白色）/ 约 222g（其他颜色）",
                     "规格页「尺寸与重量」：暖白色版本约217克，其他颜色版本约222克（均含电池）。",
                     SPEC, ["暖白色版本：约217克（含电池）", "其他颜色版本：约222克（含电池）"]),
            "容量组合": ("12GB+256GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：12GB+256GB、16GB+512GB、16GB+1TB。",
                         SPEC, ["12GB+256GB", "16GB+512GB", "16GB+1TB"]),
            "正式发布/开售日期": ("2025年7月2日发布，7月4日开售",
                                 "发布稿：2025年7月2日举办新品发布会；荣耀Magic V5 将于7月4日正式开售。",
                                 NEWS, ["2025年7月2日", "7月4日"]),
            "官方首发起售价": ("¥8,999（12GB+256GB）",
                               "发布稿：荣耀Magic V5 售价8999元起。",
                               NEWS, ["售价8999元起"]),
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
    tmp = Path(tempfile.mkdtemp(prefix="honor-v5-"))

    texts: dict[str, str] = {}
    for i, url in enumerate([SPEC, NEWS]):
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
        print(f"[核对] {pid} 九字段证据均命中官方页面原文")

    for pid, cfg in BATCH.items():
        p = index.get(pid)
        if not p:
            print(f"[跳过] 库里没有 {pid}")
            continue
        p.update(cfg["patch"])
        p["fieldAudit"] = [
            {"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
             "sourceUrl": url, "evidenceText": evidence, "note": "已核"}
            for field, (value, evidence, url, _t) in cfg["fields"].items()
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
            f"{TODAY} 电池容量按存储版本区分：16GB+1TB 为 6100mAh，其余 5820mAh",
            f"{TODAY} 价格与日期取自官方发布稿：8999 元起，2025-07-02 发布 / 07-04 开售",
        ]
        print(f"[写入] {pid} {p['name']} ¥{p.get('priceCN')} → auditStatus=verified")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
