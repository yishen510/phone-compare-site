#!/usr/bin/env python3
"""字段核验：荣耀 Magic V3（折叠屏，荣耀官方口径）。

荣耀折叠屏规格页写法是「屏幕尺寸 内屏：7.92英寸 / 外屏：6.43英寸」，
与 vivo 折叠屏同一类，但字段标签不同（荣耀用「屏幕尺寸 / 屏幕分辨率」，vivo 用「尺寸（英寸）/ 分辨率」），
所以这里单独一套正则。

价格与日期来自荣耀官网发布稿：12GB+256GB / 16GB+512GB / 16GB+1TB，售价 8999 元起；
2024-07-12 16:18 预售、07-19 10:08 开售 → 九字段全官方，不走媒体价档。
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

SPEC = "https://www.honor.com/cn/phones/honor-magic-v3/spec/"
NEWS = "https://www.honor.com/cn/news/honor-magic-v3-series-launch/"

PATCH = {
    "display": "内屏 7.92 英寸 2344×2156（可折叠柔性 OLED）/ 外屏 6.43 英寸 2376×1060 · OLED",
    "chip": "第三代骁龙 8 移动平台",
    "camera": "5000 万像素广角（f/1.6）+ 4000 万像素超广角（f/2.2）+ 5000 万像素潜望式长焦（f/3.0，激光对焦）；前置 2000 万像素（内屏 + 外屏各一颗）",
    "battery": "5150mAh（典型值）",
    "charging": "66W 有线超级快充 / 50W 无线超级快充",
    "weight": "约 226g（绒黑色）/ 约 230g（其他颜色）",
    "storage": "12GB+256GB / 16GB+512GB / 16GB+1TB",
    "os": "MagicOS 8.0.1（基于 Android 14）",
    "type": "折叠屏",
    "selling": "9.2mm 轻薄折叠 + 潜望长焦 + 5150mAh 青海湖电池",
    "launchMonth": "2024-07",
    "launchDateDisplay": "2024年7月12日16:18预售，7月19日10:08开售",
    "priceCN": 8999,
    "priceType": "official_launch_msrp",
    "priceText": "官方首发起售价（12GB+256GB），非当前售价",
    "quoteTargetStorage": "12GB+256GB",
    "storageOptions": ["12GB+256GB", "16GB+512GB", "16GB+1TB"],
}

FIELDS = {
    "屏幕": ("内屏 7.92 英寸 2344×2156（可折叠柔性 OLED）/ 外屏 6.43 英寸 2376×1060 · OLED",
             "规格页「屏幕」：屏幕尺寸 内屏：7.92英寸、外屏：6.43英寸；屏幕分辨率 内屏：2344x2156像素、外屏：2376x1060像素；屏幕类型 内屏：可折叠柔性OLED屏、外屏：OLED；4320Hz PWM 调光。",
             "spec", ["内屏：7.92英寸", "外屏：6.43英寸", "内屏：2344x2156像素", "外屏：2376x1060像素",
                      "内屏：可折叠柔性OLED屏"]),
    "处理器": ("第三代骁龙 8 移动平台",
               "规格页「处理器」：CPU型号 第三代骁龙8移动平台；GPU Adreno 750。",
               "spec", ["CPU型号 第三代骁龙8移动平台", "Adreno 750"]),
    "影像": ("5000 万像素广角（f/1.6）+ 4000 万像素超广角（f/2.2）+ 5000 万像素潜望式长焦（f/3.0，激光对焦）；前置 2000 万像素（内屏 + 外屏各一颗）",
             "规格页「后置摄像头」：5000万像素广角摄像头(f/1.6光圈)、4000万像素超广角摄像头(f/2.2光圈)、5000万像素潜望式长焦摄像头(f/3.0 光圈)，支持激光对焦；「前置摄像头」2000万像素广角（f/2.2，内屏）与 2000万像素广角（f/2.2，外屏）。",
             "spec", ["5000万像素广角摄像头(f/1.6光圈)", "4000万像素超广角摄像头(f/2.2光圈)",
                      "5000万像素潜望式长焦摄像头(f/3.0 光圈)", "2000万像素广角摄像头（f/2.2光圈，内屏）",
                      "2000万像素广角摄像头（f/2.2光圈，外屏）"]),
    "电池": ("5150mAh（典型值）",
             "规格页「电池容量」：5150mAh（典型值），额定容量 5050mAh，第三代荣耀青海湖电池。",
             "spec", ["5150mAh（典型值）", "电池额定容量为 5050mAh"]),
    "充电": ("66W 有线超级快充 / 50W 无线超级快充",
             "规格页「有线快充」荣耀66W超级快充；「无线充电」50W荣耀无线超级快充，支持无线反向充电。",
             "spec", ["荣耀66W超级快充", "50W荣耀无线超级快充"]),
    "重量": ("约 226g（绒黑色）/ 约 230g（其他颜色）",
             "规格页「尺寸与重量」：重量 绒黑色版本：约226克（含电池）、其他颜色版本：约230克（含电池）。",
             "spec", ["绒黑色版本：约226克（含电池）", "其他颜色版本：约230克（含电池）"]),
    "容量组合": ("12GB+256GB / 16GB+512GB / 16GB+1TB",
                 "规格页「存储」：12GB+256GB、16GB+512GB、16GB+1TB 三种容量组合。",
                 "spec", ["12GB+256GB", "16GB+512GB", "16GB+1TB"]),
    "正式发布/开售日期": ("2024年7月12日16:18预售，7月19日10:08开售",
                         "官方发布稿：荣耀Magic V3 将于2024年7月12日16:18开启预售，7月19日10:08 在荣耀商城、各大授权电商、荣耀体验店、授权零售门店正式开售。",
                         "news", ["2024年7月12日16:18开启预售", "7月19日10:08"]),
    "官方首发起售价": ("¥8,999（12GB+256GB）",
                       "官方发布稿：荣耀Magic V3 提供12GB+256GB、16 GB +512GB、16 GB +1TB三个容量版本，售价8999元起。",
                       "news", ["12GB+256GB、16 GB +512GB、16 GB +1TB三个容量版本，售价8999元起"]),
}


def render_text(url: str, out: Path) -> str:
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=240)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}: {(proc.stdout or '')[-200:]}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    p = next((x for x in data if x["id"] == "honor-v3"), None)
    if not p:
        print("[跳过] 库里没有 honor-v3")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="honor-v3-"))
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
        f"{TODAY} 价格与预售/开售日期取自荣耀官网发布稿，发布稿逐档写明容量与 8999 元起售价",
    ]

    if p.get("priceCN") != 8999:
        print(f"[中止] 写入后价格校验失败：实际 {p.get('priceCN')}")
        return 1
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] honor-v3 {p['name']} ¥{old} → ¥{p['priceCN']}，auditStatus=verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
