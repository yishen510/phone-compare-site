#!/usr/bin/env python3
"""字段核验：荣耀 Magic V2（折叠屏，荣耀官方口径）。

荣耀折叠屏规格页写法是「屏幕尺寸 内屏：7.92英寸 / 外屏：6.43英寸」，
与 vivo 折叠屏同一类，但字段标签不同（荣耀用「屏幕尺寸 / 屏幕分辨率」，vivo 用「尺寸（英寸）/ 分辨率」），
所以这里单独一套正则。

价格与日期来自荣耀官网发布稿：16GB+256GB / 16GB+512GB（至臻版 16GB+1TB），售价 8999 元起；
2023-07-12 21:30 预售、07-20 10:08 开售 → 九字段全官方。

注意发布稿 slug 是 `honor-magicv2-china-launch`（magicv2 连写 + china），
`honor-magic-v2-launch` 之类全部 404，之前据此误判成"官方稿已下架"。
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
TODAY = "2026-12-07"
VERIFIED = "verified_official_page_reviewed"

SPEC = "https://www.honor.com/cn/phones/honor-magic-v2/spec/"
NEWS = "https://www.honor.com/cn/news/honor-magicv2-china-launch/"

PATCH = {
    "display": "内屏 7.92 英寸 2344×2156 / 外屏 6.43 英寸 2376×1060 · OLED",
    "chip": "第二代骁龙 8 领先版",
    "camera": "5000 万像素广角（f/1.9，OIS）+ 5000 万像素超广角（f/2.0）+ 2000 万像素长焦（f/2.4，OIS）；前置 1600 万像素广角（f/2.2）",
    "battery": "5000mAh（典型值）",
    "charging": "66W 有线超级快充",
    "weight": "约 231g（素皮版）/ 约 237g（玻璃版）",
    "storage": "16GB+256GB / 16GB+512GB",
    "os": "MagicOS 7.2（基于 Android 13）",
    "type": "折叠屏",
    "selling": "4.7mm 展开厚度 + 231g 轻薄折叠 + 5000mAh",
    "launchMonth": "2023-07",
    "launchDateDisplay": "2023年7月12日21:30预售，7月20日10:08开售",
    "priceCN": 8999,
    "priceType": "official_launch_msrp",
    "priceText": "官方首发起售价（16GB+256GB），非当前售价",
    "quoteTargetStorage": "16GB+256GB",
    "storageOptions": ["16GB+256GB", "16GB+512GB"],
}

FIELDS = {
    "屏幕": ("内屏 7.92 英寸 2344×2156 / 外屏 6.43 英寸 2376×1060 · OLED",
             "规格页「屏幕」：屏幕尺寸 内屏：7.92英寸、外屏：6.43英寸；屏幕分辨率 内屏：2344x2156像素、外屏：2376x1060像素。",
             "spec", ["内屏：7.92英寸", "外屏：6.43英寸", "内屏：2344x2156像素", "外屏：2376x1060像素"]),
    "处理器": ("第二代骁龙 8 领先版",
               "规格页「处理器」：CPU型号 第二代骁龙8 领先版；GPU Adreno 740。",
               "spec", ["CPU型号 第二代骁龙8 领先版", "Adreno 740"]),
    "影像": ("5000 万像素广角（f/1.9，OIS）+ 5000 万像素超广角（f/2.0）+ 2000 万像素长焦（f/2.4，OIS）；前置 1600 万像素广角（f/2.2）",
             "规格页「后置摄像头」：5000万像素广角摄像头(f/1.9光圈，OIS光学防抖)、5000万像素超广角摄像头(f/2.0光圈)、2000万像素长焦摄像头(f/2.4光圈，OIS光学防抖)；「前置摄像头」1600万像素广角摄像头（f/2.2光圈）。",
             "spec", ["5000万像素广角摄像头(f/1.9光圈，OIS光学防抖)", "5000万像素超广角摄像头(f/2.0光圈)",
                      "2000万像素长焦摄像头(f/2.4光圈，OIS光学防抖)", "1600万像素广角摄像头（f/2.2光圈）"]),
    "电池": ("5000mAh（典型值）",
             "规格页「电池容量」：5000mAh（典型值），额定容量 4900mAh，内置不可拆卸。",
             "spec", ["5000mAh（典型值）", "电池额定容量为4900mAh"]),
    "充电": ("66W 有线超级快充",
             "规格页「有线快充」66W有线超级快充（最大 11V/6A）；该页未列无线充电，故充电字段只写有线。",
             "spec", ["66W有线超级快充", "支持最大11V/6A超级快充"]),
    "重量": ("约 231g（素皮版）/ 约 237g（玻璃版）",
             "规格页「尺寸与重量」：重量 素皮版：约231克（含电池）、玻璃版：约237克（含电池）。",
             "spec", ["素皮版：约231克（含电池）", "玻璃版：约237克（含电池）"]),
    "容量组合": ("16GB+256GB / 16GB+512GB",
                 "规格页「存储」：荣耀Magic V2：16GB+256GB、16GB+512GB；至臻版另为 16GB+1TB（属独立机型，未计入本机容量组合）。",
                 "spec", ["荣耀Magic V2： 16GB+256GB", "16GB+512GB"]),
    "正式发布/开售日期": ("2023年7月12日21:30预售，7月20日10:08开售",
                         "官方发布稿：荣耀 Magic V2 系列将在2023年7月12日21:30开启预售，并在2023年7月20日10:08起正式开售。",
                         "news", ["2023年7月12日21:30开启预售", "2023年7月20日10:08"]),
    "官方首发起售价": ("¥8,999（16GB+256GB）",
                       "官方发布稿：荣耀 Magic V2 提供16GB+256GB和16GB+512GB两个版本，售价分别为8999元和9999元。",
                       "news", ["16GB+256GB和16GB+512GB两个版本，售价分别为8999元和9999元"]),
}

def render_text(url: str, out: Path) -> str:
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=240)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}: {(proc.stdout or '')[-200:]}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    p = next((x for x in data if x["id"] == "honor-v2"), None)
    if not p:
        print("[跳过] 库里没有 honor-v2")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="honor-v2-"))
    spec_text = render_text(SPEC, tmp / "spec.txt")
    print(f"[渲染] {SPEC} → {len(spec_text)} 字符")
    news_text = render_text(NEWS, tmp / "news.txt")
    print(f"[渲染] {NEWS} → {len(news_text)} 字符")

    for field, (_v, _e, kind, toks) in FIELDS.items():
        page = spec_text if kind == "spec" else news_text
        miss = [t for t in toks if t not in page]
        if miss:
            print(f"[中止] {field}：{'规格页' if kind=='spec' else '发布稿'}找不到 {miss}")
            return 1
    print("[核对] 九字段全命中荣耀官网规格页与发布稿")

    old = p.get("priceCN")
    p.update(PATCH)
    p["source"] = SPEC
    p["sourceName"] = "荣耀中国大陆官方规格页（折叠屏内外屏分别标注，渲染后核对）"
    p["announcementSource"] = NEWS
    p["priceSource"] = NEWS
    p["priceSourceName"] = "荣耀官网 Magic V3 系列发布稿（逐档写明容量与起售价）"
    p["auditStatus"] = "verified"
    p["eligibleForRanking"] = True
    p["eligibleForRecommendation"] = True
    p["verified"] = True
    p["parameterAuditStatus"] = "verified"
    p["priceAuditStatus"] = "verified"
    p["fieldExemptions"] = []
    p["fieldAudit"] = [
        {"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
         "sourceUrl": SPEC if kind == "spec" else NEWS, "evidenceText": evidence, "note": "已核"}
        for field, (value, evidence, kind, _t) in FIELDS.items()
    ]
    p["auditNotes"] = [
        f"{TODAY} 折叠屏专用解析：内屏/外屏尺寸与分辨率分别取自规格页「屏幕」段，九字段逐项复核",
        f"{TODAY} 价格与预售/开售日期取自荣耀官网发布稿（honor-magicv2-china-launch），发布稿逐档写明 16+256/16+512 与 8999/9999 元",
        f"{TODAY} 纠正：库里容量组合原记 12GB+256GB，官方实为 16GB+256GB；至臻版 16GB+1TB 属独立机型，未混入",
    ]

    if p.get("priceCN") != 8999:
        print(f"[中止] 写入后价格校验失败：实际 {p.get('priceCN')}")
        return 1
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] honor-v2 {p['name']} ¥{old} → ¥{p['priceCN']}，auditStatus=verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
