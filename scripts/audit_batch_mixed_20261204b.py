#!/usr/bin/env python3
"""字段核验第十批：vivo X90 / vivo X200 / iPhone 17 / 荣耀 Magic V6。

目标：把五个价位档凑成 8/8/8/8/8。
取文方式按站点能力分流：
  - vivo 参数页、Apple 支持页/新闻稿：服务端直出，urllib 即可
  - 荣耀规格页：数值前端注入，用 dump_rendered.js 渲染后取文
两种方式都要求"证据引用的原文必须出现在文本里"，缺一条即中止。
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
TODAY = "2026-12-04"
VERIFIED = "verified_official_page_reviewed"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

X90 = "https://www.vivo.com.cn/vivo/param/x90"
X200 = "https://www.vivo.com.cn/vivo/param/x200"
A17_SPEC = "https://support.apple.com/zh-cn/125089"
A17_NEWS = "https://www.apple.com.cn/newsroom/2025/09/apple-debuts-iphone-17/"
V6_SPEC = "https://www.honor.com/cn/phones/honor-magic-v6/spec/"
V6_NEWS = "https://www.honor.com/cn/news/honor-magic-v6-launch/"

BATCH: dict[str, dict] = {
    "vivo-x90": {
        "name": "vivo X90",
        "mode": "http",
        "patch": {
            "display": "6.78 英寸 AMOLED · 2800×1260 · 最高 120Hz",
            "chip": "天玑 9200",
            "camera": "5000 万像素 VCS 仿生光谱大底主摄 + 1200 万像素 50mm 定焦人像 + 1200 万像素超低畸变超广角；前置 3200 万像素",
            "battery": "4810mAh（典型，双电芯等效）",
            "charging": "120W 有线（官方页未列无线充电）",
            "weight": "约 200g（至黑、冰蓝）/ 约 196g（华夏红）/ 约 202g（告白）",
            "storage": "8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB",
            "launchMonth": "2022-11",
            "launchDateDisplay": "2022年11月",
            "source": X90, "sourceName": "vivo 官方 X90 规格参数页",
            "priceCN": 3699, "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（8GB+128GB），非当前售价",
            "priceSource": X90, "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": ("6.78 英寸 AMOLED · 2800×1260 · 最高 120Hz",
                     "参数页「屏幕显示」：尺寸 6.78英寸；分辨率 2800 × 1260；屏幕材质 AMOLED；刷新率 最高支持120Hz。",
                     X90, ["6.78英寸", "2800 × 1260", "屏幕材质 AMOLED", "最高支持120Hz"]),
            "处理器": ("天玑 9200", "参数页「处理器」：CPU型号 天玑 9200 旗舰 5G 移动平台。",
                       X90, ["CPU型号 天玑 9200 旗舰 5G 移动平台"]),
            "影像": ("5000 万像素 VCS 仿生光谱大底主摄 + 1200 万像素 50mm 定焦人像 + 1200 万像素超低畸变超广角；前置 3200 万像素",
                     "参数页「拍摄功能」：后置三摄为 5000 万像素 VCS 仿生光谱大底主摄、1200 万像素 50mm 定焦人像、1200 万像素超低畸变超广角；前置 3200 万像素。",
                     X90, ["5000万像素VCS仿生光谱大底主摄", "1200万像素50mm定焦人像摄像头", "前置摄像头像素 3200万像素"]),
            "电池": ("4810mAh（典型，双电芯等效）",
                     "参数页「电池信息」：典型容量 2405mAh(7.78V)，等效于 4810mAh(3.89V)。",
                     X90, ["等效于4810mAh"]),
            "充电": ("120W 有线（官方页未列无线充电）",
                     "参数页「充电规格」：120W；同页未列出无线充电规格。",
                     X90, ["充电规格 120W"]),
            "重量": ("约 200g（至黑、冰蓝）/ 约 196g（华夏红）/ 约 202g（告白）",
                     "参数页「物理规格」：至黑、冰蓝约 200g；华夏红约 196g；告白约 202g。",
                     X90, ["至黑、冰蓝：约200g", "告白：约202g"]),
            "容量组合": ("8GB+128GB / 8GB+256GB / 12GB+256GB / 12GB+512GB",
                         "参数页「建议零售价」按容量列出四种组合。",
                         X90, ["（8GB+128GB）：3699元", "（12GB+512GB）：4999元"]),
            "正式发布/开售日期": ("2022年11月", "参数页「上市时间」：2022年11月。", X90, ["上市时间 2022年11月"]),
            "官方首发起售价": ("¥3,699（8GB+128GB）",
                               "参数页「建议零售价」：vivo X90（8GB+128GB）3699元。",
                               X90, ["（8GB+128GB）：3699元"]),
        },
    },
    "vivo-x200": {
        "name": "vivo X200",
        "mode": "http",
        "patch": {
            "display": "6.67 英寸 AMOLED · 2800×1260 · 120Hz",
            "chip": "天玑 9400",
            "camera": "5000 万像素超感光 VCS 仿生主摄 + 5000 万像素蔡司超级长焦 + 5000 万像素超视野超广角；前置 3200 万像素",
            "battery": "5800mAh（典型，单电芯）",
            "charging": "90W 闪充（官方页未列无线充电）",
            "weight": "202g（宝石蓝、钛色、白月光）/ 197g（辰夜黑）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2024-10",
            "launchDateDisplay": "2024年10月",
            "source": X200, "sourceName": "vivo 官方 X200 规格参数页",
            "priceCN": 4299, "priceType": "official_launch_msrp",
            "priceText": "官方建议零售价（12GB+256GB），非当前售价",
            "priceSource": X200, "priceSourceName": "vivo 官网规格参数页「建议零售价」",
        },
        "fields": {
            "屏幕": ("6.67 英寸 AMOLED · 2800×1260 · 120Hz",
                     "参数页「屏幕显示」：尺寸 6.67英寸；分辨率 2800 × 1260；屏幕材质 AMOLED；刷新率 120Hz。",
                     X200, ["6.67英寸", "2800 × 1260", "屏幕材质 AMOLED", "刷新率 120Hz"]),
            "处理器": ("天玑 9400", "参数页「处理器」：CPU型号 天玑 9400。", X200, ["CPU型号 天玑 9400"]),
            "影像": ("5000 万像素超感光 VCS 仿生主摄 + 5000 万像素蔡司超级长焦 + 5000 万像素超视野超广角；前置 3200 万像素",
                     "参数页「拍摄功能」：后置三摄为 5000 万像素超感光 VCS 仿生主摄、5000 万像素蔡司超级长焦、5000 万像素超视野超广角；前置 3200 万像素。",
                     X200, ["5000万像素超感光VCS仿生主摄", "5000万像素蔡司超级长焦", "前置摄像头像素 3200万像素"]),
            "电池": ("5800mAh（典型，单电芯）",
                     "参数页「电池信息」：典型容量 5800mAh（3.84V）。",
                     X200, ["典型容量：5800mAh"]),
            "充电": ("90W 闪充（官方页未列无线充电）",
                     "参数页「充电规格」：90W 闪充；同页未列出无线充电规格。",
                     X200, ["充电规格 90W闪充"]),
            "重量": ("202g（宝石蓝、钛色、白月光）/ 197g（辰夜黑）",
                     "参数页「物理规格」：宝石蓝、钛色、白月光 202g；辰夜黑 197g。",
                     X200, ["宝石蓝、钛色、白月光：202g", "辰夜黑：197g"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                         "参数页「建议零售价」按容量列出四种组合。",
                         X200, ["（12GB+256GB）：4299.00元", "（16GB+1TB）：5499.00元"]),
            "正式发布/开售日期": ("2024年10月", "参数页「上市时间」：2024年10月。", X200, ["上市时间 2024年10月"]),
            "官方首发起售价": ("¥4,299（12GB+256GB）",
                               "参数页「建议零售价」：vivo X200（12GB+256GB）4299.00元。",
                               X200, ["（12GB+256GB）：4299.00元"]),
        },
    },
    "apple-17": {
        "name": "iPhone 17",
        "mode": "http",
        "patch": {
            "display": "6.3 英寸 OLED · 2622×1206 · ProMotion 最高 120Hz",
            "chip": "A19",
            "camera": "4800 万像素融合式主摄 + 4800 万像素融合式超广角；前置 1800 万像素 Center Stage",
            "battery": "官方未公布 mAh；视频播放最长 30 小时",
            "charging": "MagSafe 无线最高 15W；约 20 分钟充至 50%（需 40W 以上）",
            "weight": "177 克",
            "storage": "256GB / 512GB",
            "launchMonth": "2025-09",
            "launchDateDisplay": "2025年9月10日发布，9月12日预购，9月19日发售",
            "source": A17_SPEC, "sourceName": "Apple 官方技术规格页",
            "priceCN": 5999, "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（256GB），非当前售价",
            "priceSource": A17_NEWS, "priceSourceName": "Apple 中国新闻稿",
        },
        "fields": {
            "屏幕": ("6.3 英寸 OLED · 2622×1206 · ProMotion 最高 120Hz",
                     "技术规格页「显示屏」：6.3 英寸 OLED 全面屏；2622 x 1206 像素；ProMotion 最高 120Hz。",
                     A17_SPEC, ["6.3 英寸 (对角线) OLED 全面屏", "2622 x 1206 像素分辨率", " ProMotion 自适应刷新率技术，最高可达 120Hz"]),
            "处理器": ("A19", "技术规格页「芯片」：A19 芯片。", A17_SPEC, ["A19 芯片"]),
            "影像": ("4800 万像素融合式主摄 + 4800 万像素融合式超广角；前置 1800 万像素 Center Stage",
                     "技术规格页「摄像头」：4800 万像素融合式主摄、4800 万像素融合式超广角；前置 1800 万像素 Center Stage 摄像头。",
                     A17_SPEC, ["4800 万像素融合式主摄", "4800 万像素融合式超广角", "1800 万像素 Center Stage"]),
            "电池": ("官方未公布 mAh；视频播放最长 30 小时",
                     "技术规格页「电源和电池」：视频播放最长可达 30 小时，流媒体视频播放最长可达 27 小时。",
                     A17_SPEC, ["视频播放: 最长可达 30 小时"]),
            "充电": ("MagSafe 无线最高 15W；约 20 分钟充至 50%（需 40W 以上）",
                     "技术规格页：MagSafe 无线充电功率最高 15 瓦；可快速充电 20 分钟最多充至 50% 电量。",
                     A17_SPEC, ["MagSafe 无线充电 (功率最高可达 15 瓦)", "20 分钟最多可充至 50% 电量"]),
            "重量": ("177 克", "技术规格页「尺寸和重量」：重量 177 克。", A17_SPEC, ["重量： 177 克"]),
            "容量组合": ("256GB / 512GB", "技术规格页「容量」：256GB、512GB。", A17_SPEC, ["容量 1 256GB 512GB"]),
            "正式发布/开售日期": ("2025年9月10日发布，9月12日预购，9月19日发售",
                                 "新闻稿：新机型自 9 月 12 日（星期五）起接受预购，9 月 19 日（星期五）起正式发售；新闻稿日期 2025 年 9 月 10 日。",
                                 A17_NEWS, ["2025 年 9 月 10 日", "9 月 12 日（星期五）起接受预购", "9 月 19 日（星期五）起正式发售"]),
            "官方首发起售价": ("¥5,999（256GB）",
                               "新闻稿：iPhone 17 起售价为 RMB 5999，提供 256GB 和 512GB 两种存储容量。",
                               A17_NEWS, ["iPhone 17 起售价为 RMB 5999"]),
        },
    },
    "honor-v6": {
        "name": "荣耀 Magic V6",
        "mode": "render",
        "patch": {
            "display": "内屏 7.95 英寸 2352×2172 / 外屏 6.52 英寸 2420×1080 · OLED",
            "chip": "第五代骁龙 8 至尊版移动平台",
            "camera": "5000 万像素广角（f/1.6）+ 5000 万像素超广角（f/2.2）+ 6400 万像素潜望式长焦（f/2.5）",
            "battery": "6850mAh（典型，16GB+1TB 为 7150mAh）",
            "charging": "80W 有线超级快充 / 66W 无线超级快充",
            "weight": "约 219g（雪域白）/ 约 224g（其他颜色）",
            "storage": "12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
            "launchMonth": "2026-03",
            "launchDateDisplay": "2026年3月10日发布，3月13日开售",
            "source": V6_SPEC, "sourceName": "荣耀中国大陆官方规格页",
            "priceCN": 8999, "priceType": "official_launch_msrp",
            "priceText": "官方首发起售价（12GB+256GB），非当前售价",
            "priceSource": V6_NEWS, "priceSourceName": "荣耀官网 Magic V6 发布稿",
        },
        "fields": {
            "屏幕": ("内屏 7.95 英寸 2352×2172 / 外屏 6.52 英寸 2420×1080 · OLED",
                     "规格页「屏幕尺寸」：内屏 7.95英寸 2352x2172像素；外屏 6.52英寸 2420×1080像素。",
                     V6_SPEC, ["内屏：7.95英寸", "外屏：6.52英寸", "内屏：2352x2172像素", "外屏：2420×1080像素"]),
            "处理器": ("第五代骁龙 8 至尊版移动平台",
                       "规格页「处理器」：CPU型号 第五代骁龙8至尊版移动平台。",
                       V6_SPEC, ["CPU型号", "第五代骁龙", "8至尊版移动平台"]),
            "影像": ("5000 万像素广角（f/1.6）+ 5000 万像素超广角（f/2.2）+ 6400 万像素潜望式长焦（f/2.5）",
                     "规格页「后置摄像头」：5000万广角 f/1.6、5000万超广角 f/2.2、6400万潜望式长焦 f/2.5。",
                     V6_SPEC, ["5000万像素广角摄像头（f/1.6光圈）", "6400万像素潜望式长焦摄像头"]),
            "电池": ("6850mAh（典型，16GB+1TB 为 7150mAh）",
                     "规格页「电池容量」：16GB+1TB 版本 7150mAh，其他版本 6850mAh（均为典型值）。",
                     V6_SPEC, ["16GB+1TB 版本：7150mAh（典型值）", "其他版本：6850mAh（典型值）"]),
            "充电": ("80W 有线超级快充 / 66W 无线超级快充",
                     "规格页「有线快充」80W荣耀超级快充；「无线充电」66W荣耀无线超级快充。",
                     V6_SPEC, ["80W荣耀超级快充", "66W荣耀无线超级快充"]),
            "重量": ("约 219g（雪域白）/ 约 224g（其他颜色）",
                     "规格页「尺寸与重量」：雪域白版本约219克，其他颜色版本约224克（均含电池）。",
                     V6_SPEC, ["雪域白版本：约219克（含电池）", "其他颜色版本：约224克（含电池）"]),
            "容量组合": ("12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
                         "规格页「存储」：12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB。",
                         V6_SPEC, ["12GB+512GB", "16GB+1TB"]),
            "正式发布/开售日期": ("2026年3月10日发布，3月13日开售",
                                 "发布稿：2026年3月10日举办新品发布会；将于3月13日上午10:08正式开售。",
                                 V6_NEWS, ["2026年3月10日", "3月13日"]),
            "官方首发起售价": ("¥8,999（12GB+256GB）",
                               "发布稿：荣耀Magic V6 售价8999元起。",
                               V6_NEWS, ["售价8999元起"]),
        },
    },
}


def http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", body)


def render_text(url: str, out: Path) -> str:
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=180)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}
    tmp = Path(tempfile.mkdtemp(prefix="batch10-"))

    texts: dict[str, str] = {}
    for i, url in enumerate(sorted({u for c in BATCH.values() for (_v, _e, u, _t) in c["fields"].values()})):
        mode = next(c["mode"] for c in BATCH.values() if any(url == u for (_v, _e, u, _t) in c["fields"].values()))
        try:
            texts[url] = render_text(url, tmp / f"p{i}.txt") if mode == "render" else http_text(url)
        except Exception as exc:  # noqa: BLE001
            print(f"[中止] {url}: {exc}")
            return 1
        print(f"[{ '渲染' if mode=='render' else '抓取' }] {url} → {len(texts[url])} 字符")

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
        old_price = p.get("priceCN")
        p.update(cfg["patch"])
        p["fieldAudit"] = [
            {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
             "sourceUrl": u, "evidenceText": e, "note": "已核"}
            for f, (v, e, u, _t) in cfg["fields"].items()
        ]
        p["fieldExemptions"] = []
        p["auditStatus"] = "verified"
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        p["verified"] = True
        p["parameterAuditStatus"] = "verified"
        p["priceAuditStatus"] = "verified"
        p["auditNotes"] = [
            f"{TODAY} 九字段逐项对照厂商官方页面复核，来源与原文证据写入 fieldAudit",
            f"{TODAY} 价格口径：官方首发起售价 {p.get('priceCN')} 元，非当前售价",
        ]
        print(f"[写入] {pid} {p['name']} ¥{old_price} → ¥{p.get('priceCN')}，auditStatus=verified")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
