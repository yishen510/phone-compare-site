#!/usr/bin/env python3
"""字段核验第四批：荣耀 Magic8 / Magic8 Pro（补 4000–4999 与 5000–5999）。

为什么换打法：荣耀规格页的数值是前端注入的，curl 只能拿到标签壳（"重量 屏幕 屏幕尺寸…"
后面全空）。所以这里先用 _jst/dump_rendered.js 真渲染一次页面拿到可见文本，再断言
证据原文确实出现在文本里——仍然是"引用页面原文"，只是取文的方式换成了浏览器。

价格与日期来自同系列官方发布稿（honor.com/cn/news/honor-magic8-launch/），
原文写明：2025 年 10 月 15 日发布、10 月 23 日启售；Magic8 4499 元起、Magic8 Pro 5699 元起。

同时纠正库里的模糊描述：标准版此前写"7000mAh 以上 / 最高 120W"，实为 7000mAh + 90W 有线；
Pro 版的屏幕、处理器此前是"以官网为准"的占位文字。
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
TODAY = "2026-12-03"
VERIFIED = "verified_official_page_reviewed"

SPEC_M8 = "https://www.honor.com/cn/phones/honor-magic8/spec/"
SPEC_M8P = "https://www.honor.com/cn/phones/honor-magic8-pro/spec/"
NEWS = "https://www.honor.com/cn/news/honor-magic8-launch/"

LAUNCH_VALUE = "2025年10月15日发布，10月23日开售"

BATCH: dict[str, dict] = {
    "honor-magic8": {
        "name": "荣耀 Magic8",
        "spec": SPEC_M8,
        "patch": {
            "display": "6.58 英寸 OLED · FHD+ 1256×2760 · 120Hz LTPO",
            "chip": "第五代骁龙 8 至尊版移动平台",
            "camera": "5000 万像素主摄（1/1.56\"，OIS）+ 5000 万像素超广角（122°）+ 6400 万像素超夜神潜望长焦（3x，OIS）；前置 5000 万像素",
            "battery": "7000mAh（典型值）",
            "charging": "90W 有线超级快充 / 80W 无线超级快充",
            "weight": "约 205g（含电池）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2025-10",
            "launchDateDisplay": "2025年10月15日发布，10月23日开售",
            "source": SPEC_M8,
            "sourceName": "荣耀中国大陆官方规格页",
            "priceCN": 4499,
            "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（12GB+256GB），非当前售价",
            "priceSource": NEWS,
            "priceSourceName": "荣耀官网 Magic8 系列发布稿",
        },
        "fields": {
            "屏幕": ("6.58 英寸 OLED · FHD+ 1256×2760 · 120Hz LTPO",
                     "规格页「屏幕」：屏幕尺寸 6.58英寸；分辨率 FHD+ 1256×2760 像素；屏幕类型 OLED；显示技术含 120Hz LTPO 自适应动态刷新率。",
                     SPEC_M8, ["6.58英寸", "FHD+ 1256×2760 像素", "屏幕类型 OLED", "120Hz LTPO自适应动态刷新率"]),
            "处理器": ("第五代骁龙 8 至尊版移动平台",
                       "规格页「处理器」：CPU型号 第五代骁龙8至尊版移动平台。",
                       SPEC_M8, ["第五代骁龙", "8至尊版移动平台"]),
            "影像": ("5000 万像素主摄（1/1.56\"，OIS）+ 5000 万像素超广角（122°）+ 6400 万像素超夜神潜望长焦（3x，OIS）；前置 5000 万像素",
                     "规格页「后置摄像头」：5000万主摄 1/1.56英寸、5000万超广角 122°、6400万超夜神长焦（潜望式、3x 光学）。",
                     SPEC_M8, ["5000万主摄", "6400万超夜神长焦", "潜望式长焦"]),
            "电池": ("7000mAh（典型值）",
                     "规格页「电池容量」：7000mAh（典型值），额定 6820mAh。",
                     SPEC_M8, ["7000mAh（典型值）"]),
            "充电": ("90W 有线超级快充 / 80W 无线超级快充",
                     "规格页「有线快充」90W荣耀超级快充；「无线充电」80W荣耀无线超级快充。",
                     SPEC_M8, ["90W荣耀超级快充", "80W荣耀无线超级快充"]),
            "重量": ("约 205g（含电池）",
                     "规格页「尺寸与重量」：重量 约205g（含电池）。",
                     SPEC_M8, ["约205g（含电池）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB。",
                         SPEC_M8, ["12GB+256GB", "12GB+512GB", "16GB+1TB"]),
            "正式发布/开售日期": (LAUNCH_VALUE,
                                 "官方发布稿：荣耀Magic8系列已于2025年10月15日正式发布，并在10月23日在荣耀官方渠道及合作平台启售。",
                                 NEWS, ["2025年10月15日正式发布", "10月23日"]),
            "官方首发起售价": ("¥4,499（12GB+256GB）",
                               "官方发布稿：荣耀Magic8标准版售价4499元起。",
                               NEWS, ["售价4499元起"]),
        },
    },
    "honor-magic8-pro": {
        "name": "荣耀 Magic8 Pro",
        "spec": SPEC_M8P,
        "patch": {
            "display": "6.71 英寸 OLED · FHD+ 1256×2808 · 120Hz LTPO",
            "chip": "第五代骁龙 8 至尊版移动平台",
            "camera": "5000 万像素超夜神主摄（1/1.3\"，OIS）+ 5000 万像素超广角（122°）+ 2 亿像素超夜神潜望长焦（3.7x，OIS）；前置 5000 万像素",
            "battery": "7200mAh（典型值）",
            "charging": "120W 有线超级快充 / 80W 无线超级快充",
            "weight": "约 219g（含电池）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2025-10",
            "launchDateDisplay": "2025年10月15日发布，10月23日开售",
            "source": SPEC_M8P,
            "sourceName": "荣耀中国大陆官方规格页",
            "priceCN": 5699,
            "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（12GB+256GB），非当前售价",
            "priceSource": NEWS,
            "priceSourceName": "荣耀官网 Magic8 系列发布稿",
        },
        "fields": {
            "屏幕": ("6.71 英寸 OLED · FHD+ 1256×2808 · 120Hz LTPO",
                     "规格页「屏幕」：屏幕尺寸 6.71英寸；分辨率 FHD+ 1256 x 2808 像素；屏幕类型 OLED；显示技术含 120Hz LTPO。",
                     SPEC_M8P, ["6.71英寸", "FHD+ 1256 x 2808 像素", "屏幕类型 OLED", "120Hz LTPO"]),
            "处理器": ("第五代骁龙 8 至尊版移动平台",
                       "规格页「处理器」：CPU型号 第五代骁龙8至尊版移动平台。",
                       SPEC_M8P, ["第五代骁龙", "8至尊版移动平台"]),
            "影像": ("5000 万像素超夜神主摄（1/1.3\"，OIS）+ 5000 万像素超广角（122°）+ 2 亿像素超夜神潜望长焦（3.7x，OIS）；前置 5000 万像素",
                     "规格页「后置摄像头」：5000万超夜神主摄 1/1.3英寸、5000万超广角 122°、2亿超夜神长焦（潜望式、3.7x 光学）。",
                     SPEC_M8P, ["5000万超夜神主摄", "2亿超夜神长焦", "潜望式长焦"]),
            "电池": ("7200mAh（典型值）",
                     "规格页「电池容量」：7200mAh（典型值），额定 7020mAh。",
                     SPEC_M8P, ["7200mAh（典型值）"]),
            "充电": ("120W 有线超级快充 / 80W 无线超级快充",
                     "规格页「有线快充」120W荣耀超级快充；「无线充电」80W荣耀无线超级快充。",
                     SPEC_M8P, ["120W荣耀超级快充", "80W荣耀无线超级快充"]),
            "重量": ("约 219g（含电池）",
                     "规格页「尺寸与重量」：重量 约219g（含电池）。",
                     SPEC_M8P, ["约219g（含电池）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB。",
                         SPEC_M8P, ["12GB+256GB", "12GB+512GB", "16GB+1TB"]),
            "正式发布/开售日期": (LAUNCH_VALUE,
                                 "官方发布稿：荣耀Magic8系列已于2025年10月15日正式发布，并在10月23日在荣耀官方渠道及合作平台启售。",
                                 NEWS, ["2025年10月15日正式发布", "10月23日"]),
            "官方首发起售价": ("¥5,699（12GB+256GB）",
                               "官方发布稿：荣耀Magic8 Pro配备…售价5699元起。",
                               NEWS, ["售价5699元起"]),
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
    tmp = Path(tempfile.mkdtemp(prefix="honor-"))

    urls: set[str] = set()
    for cfg in BATCH.values():
        urls.add(cfg["spec"])
        urls.update(u for (_v, _e, u, _t) in cfg["fields"].values())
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
        print(f"[核对] {pid} 九字段证据均命中官方页面原文")

    changed = []
    for pid, cfg in BATCH.items():
        p = index.get(pid)
        if not p:
            print(f"[跳过] 库里没有 {pid}")
            continue
        old_price = p.get("priceCN")
        p.update(cfg["patch"])
        p["fieldAudit"] = [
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
        p["fieldExemptions"] = []
        p["auditStatus"] = "verified"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "verified"
        p["auditNotes"] = [
            f"{TODAY} 九字段逐项对照荣耀官方规格页复核（数值由前端注入，已用浏览器渲染后取原文）",
            f"{TODAY} 发布与开售日期取自官方发布稿：2025-10-15 发布、10-23 开售",
            f"{TODAY} 纠正此前的模糊描述（标准版充电并非 120W，实为 90W 有线 + 80W 无线）",
        ]
        changed.append((pid, p["name"], old_price, p.get("priceCN")))

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for pid, name, old, new in changed:
        print(f"[写入] {pid} {name} ¥{old} → ¥{new}，auditStatus=verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
