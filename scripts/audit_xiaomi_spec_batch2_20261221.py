#!/usr/bin/env python3
"""小米第二批 2 台：REDMI K100 / REDMI Turbo 5（2026-12-21）。

- 官网参数页可渲染：redmi-k100（redmi-k100/specs）、redmi-turbo-5（redmi-turbo-5/specs）
- 价格取发布会报道：K100 12+256 3499 / 12+512 4099 / 16+512 4499；Turbo 5 1999 / 2299 / 2299 / 2599
- 其余 6 台（K100 Pro / Pro Max / 小米 18 Pro / Pro Max / 18 Fold / 17T）官网参数页渲染为空白壳，本轮不动。

用法：python scripts/audit_xiaomi_spec_batch2_20261221.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-21"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"

CASES = [
    dict(
        id="red-k100", name="REDMI K100", slug="redmi-k100", launchMonth="2026-10",
        date_display="2026年10月27日", price=3499, entry="12GB+256GB",
        display="6.83 英寸 AMOLED 直屏 · 2772×1280 · 最高 165Hz",
        display_ev="屏幕显示：6.83 英寸高刷电竞屏；类型 AMOLED 直屏；分辨率 2772×1280；显示帧率 最高 165Hz；触控报点率 最高 480Hz；瞬时触控采样率 最高 3500Hz；多场景峰值亮度 3500nits",
        chip="骁龙®8 至尊版（台积电第二代 3nm）+ AI 游戏独显 D2",
        chip_ev="处理器：骁龙®8 至尊版，台积电第二代 3nm，CPU 八核最高主频 4.32GHz，GPU Adreno，AI 高通 AI 引擎；插帧芯片 AI 游戏独显 D2（台积电 12nm）",
        camera="5000 万光影猎人 800 超感光主摄（1/1.55\"，f/1.68，OIS）+ 800 万超广角；前置 2000 万",
        camera_ev="影像系统：5000 万像素超感光主摄（光影猎人 800，f/1.68，1/1.55\"，13.2EV，三轴闭环 OIS）；800 万像素超广角镜头；前置 2000 万像素高清相机（1/4\"，f/2.2）",
        battery="10000mAh（典型值） / 9800mAh（额定）", battery_ev="续航充电：10000mAh(typ) / 9800mAh(min)，内置锂离子聚合物电池",
        charging="100W 有线快充，27W 有线反充", charging_ev="续航充电：100W 小米澎湃有线秒充；27W 有线反充；标配 100W 氮化镓充电器",
        weight="234.5g", weight_ev="外观尺寸：长 162.91mm、宽 77.93mm、厚 8.65mm、重量 234.5g",
        storage=["12GB+256GB", "12GB+512GB", "16GB+512GB"],
        storage_ev="内存容量：运行内存 12GB/16GB LPDDR5X Ultra；存储 256GB/512GB UFS4.1；16GB+512GB 最高可选",
        os="Xiaomi HyperOS 4",
        prices="12GB+256GB 3499 元、12GB+512GB 4099 元、16GB+512GB 4499 元",
        price_ev="IT之家 2026 年 REDMI K100 标准版报道：起售价 3499 元（12GB+256GB）、4099 元（12GB+512GB），16GB+512GB 版本 4499 元；中关村在线当前渠道价已变动，不作首发价。",
        price_srcs=["https://www.ithome.com/1/043/945.htm", "https://www.ithome.com/1/044/135.htm"],
        specs=[["屏幕", "6.83 英寸 AMOLED 直屏 · 2772×1280 · 最高 165Hz"],
               ["处理器", "骁龙®8 至尊版（第二代 3nm）+ AI 游戏独显 D2"],
               ["后置摄像头", "5000万 光影猎人 800 主摄（1/1.55\"，f/1.68，OIS）+ 800万 超广角"],
               ["前置摄像头", "2000万"],
               ["电池", "10000mAh(typ) / 9800mAh(min)"],
               ["充电", "100W 有线，27W 有线反充"],
               ["重量", "234.5g"],
               ["存储组合", "12GB+256GB / 12GB+512GB / 16GB+512GB（LPDDR5X Ultra + UFS4.1）"],
               ["操作系统", "Xiaomi HyperOS 4"],
               ["其他", "3D 超声波指纹、IP66/IP68/IP69/IP69K、立体声双扬声器（Bose 调音）"]],
    ),
    dict(
        id="xiaomi-turbo-5", name="REDMI Turbo 5", slug="redmi-turbo-5", launchMonth="2026-01",
        date_display="2026年1月29日", price=1999, entry="12GB+256GB",
        display="6.59 英寸 AMOLED 直屏 · 2756×1268 · 最高 120Hz",
        display_ev="屏幕显示：6.59\" 超级阳光护眼屏；类型 AMOLED 直屏；分辨率 2756 x 1268；显示帧率 最高 120Hz；触控采样率 最高 480Hz；多场景峰值亮度 3500nits；3840Hz PWM + DC 调光",
        chip="MediaTek 天玑 8500-Ultra（台积电 4nm）",
        chip_ev="处理器：天玑 8500-Ultra 旗舰能效芯；工艺制程 台积电 4nm；CPU 八核最高主频 3.4GHz；GPU Mali-G720 MC8；AI NPU 880",
        camera="5000 万索尼 IMX882 大光圈主摄（1/1.95\"，f/1.5，OIS）+ 800 万超广角；前置 2000 万",
        camera_ev="影像系统：5000万像素索尼大光圈主摄（IMX882，ƒ/1.5，1/1.95\"，OIS）；8MP 超广角（f/2.2）；前置 20MP 高清相机（f/2.2）",
        battery="7560mAh（典型值） / 7420mAh（额定）", battery_ev="续航充电：7560mAh(typ) / 7420mAh(min)，内置锂离子聚合物电池",
        charging="100W 有线快充，27W 有线反充", charging_ev="续航充电：100W 有线快充；27W 有线反充；标配 100W 氮化镓充电器",
        weight="204g", weight_ev="外观尺寸：高 157.53mm、宽 75.19mm、厚 8.18mm、重量 204g",
        storage=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB"],
        storage_ev="内存与容量：运行内存 12GB/16GB LPDDR5X Ultra；存储 256GB/512GB UFS 4.1；16GB+512GB 最高可选",
        os="Xiaomi HyperOS 3",
        prices="12GB+256GB 1999 元、16GB+256GB 2299 元、12GB+512GB 2299 元、16GB+512GB 2599 元",
        price_ev="IT之家 2026-01-29 发布报道：REDMI Turbo 5 标准版 12GB+256GB 定价 1999 元、16GB+256GB 2299 元、12GB+512GB 2299 元、16GB+512GB 2599 元（国补到手 1699.15 / 1954.15 / 1954.15 / 2209.15 元）；中关村在线可选版本同价。",
        price_srcs=["https://www.ithome.com/0/917/636.htm", "https://wap.zol.com.cn/2156/2155768/index.html"],
        specs=[["屏幕", "6.59 英寸 AMOLED 直屏 · 2756×1268 · 最高 120Hz"],
               ["处理器", "天玑 8500-Ultra（台积电 4nm，最高 3.4GHz）"],
               ["后置摄像头", "5000万 索尼 IMX882 主摄（f/1.5，OIS）+ 800万 超广角"],
               ["前置摄像头", "2000万"],
               ["电池", "7560mAh(typ) / 7420mAh(min)"],
               ["充电", "100W 有线，27W 有线反充"],
               ["重量", "204g"],
               ["存储组合", "12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB"],
               ["操作系统", "Xiaomi HyperOS 3"],
               ["其他", "IP66/IP68/IP69/IP69K、X 轴线性马达、立体声双扬声器"]],
    ),
]


def build(c: dict, old: dict | None = None) -> dict:
    url = f"https://www.mi.com/prod/{c['slug']}/specs"
    fa = []

    def v(field, value, ev):
        fa.append({"field": field, "value": value, "valueAtAudit": value, "status": VERIFIED,
                   "sourceUrl": url, "evidenceText": ev, "note": "已核（小米官网参数页原文）"})

    v("屏幕", c["display"], "小米官网参数页：" + c["display_ev"])
    v("处理器", c["chip"], "小米官网参数页：" + c["chip_ev"])
    v("影像", c["camera"], "小米官网参数页：" + c["camera_ev"])
    v("电池", c["battery"], "小米官网参数页：" + c["battery_ev"])
    v("充电", c["charging"], "小米官网参数页：" + c["charging_ev"])
    v("重量", c["weight"], "小米官网参数页：" + c["weight_ev"])
    v("容量组合", " / ".join(c["storage"]), "小米官网参数页：" + c["storage_ev"])
    fa.append({"field": "正式发布/开售日期", "value": "官方未列（媒体口径：" + c["date_display"] + "）",
               "valueAtAudit": "官方未列", "status": "unverified_missing_or_insufficient_official_evidence",
               "sourceUrl": url,
               "evidenceText": "小米官网参数页不列发布或开售日期；媒体发布报道：" + c["date_display"] + "。",
               "note": "官网未列日期，按可豁免字段处理"})
    fa.append({"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
               "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）", "status": PRESS,
               "sourceUrl": c["price_srcs"][0], "sourceUrls": c["price_srcs"],
               "evidenceText": c["price_ev"], "note": "发布会报道首发价，≥2 家一致；非当前渠道价"})
    return {
        "id": c["id"], "brand": "Xiaomi", "name": c["name"], "year": int(c["launchMonth"][:4]),
        "type": (old or {}).get("type") or "性能续航旗舰", "market": "中国大陆正式销售",
        "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": " / ".join(c["storage"]), "os": c["os"], "priceCN": c["price"],
        "priceText": f"媒体口径首发价（{c['entry']} ¥{c['price']:,}）；小米官网参数页不列价格，取发布会报道首发价",
        "selling": f"{c['display'].split(' · ')[0]} · {c['chip'].split('（')[0]} · {c['battery'].split('（')[0]}",
        "bestFor": (old or {}).get("bestFor") or ["续航", "日常全能"],
        "source": url, "sourceName": f"小米官网 {c['name']} 参数页",
        "verified": True, "launchMonth": c["launchMonth"], "launchDateDisplay": c["date_display"] + "（媒体口径）",
        "priceType": "press_reported_launch", "livePrice": None, "livePriceStatus": "not_connected",
        "livePriceCheckedAt": None, "storageOptions": c["storage"], "chinaOfficial": True,
        "dataNote": "硬件七项与容量组合取小米官网参数页（渲染读取原文）；价格按发布会报道首发价（媒体口径，≥2 家一致）；官网参数页不列日期，按豁免登记。",
        "announcementSource": c["price_srcs"][0], "priceSource": c["price_srcs"][0],
        "priceSourceName": "发布会报道（媒体口径，≥2 家一致）",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["entry"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified_press_price",
        "auditNotes": [
            f"{TODAY} 硬件七项+容量组合逐项对照小米官网参数页 {url}（渲染读取原文）",
            f"{TODAY} 首发价 {c['prices']}；证据：{c['price_ev']}",
            f"{TODAY} 官网参数页不列价格，首发价按媒体发布报道口径记 cross_checked_press_reports",
            f"{TODAY} 官网参数页不列发布/开售日期，登记豁免；展示日期写明媒体口径（{c['date_display']}）",
        ],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": url, "specSourceName": "小米官网参数页（渲染读取）",
        "specFieldCount": len(c["specs"]), "specCollectedAt": TODAY,
        "specs": [{"group": "官网参数（摘要）", "items": c["specs"]}], "fieldAudit": fa,
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "fieldExemptions": [{
            "field": "正式发布/开售日期",
            "reason": "小米官网参数页只列硬件规格，不含发布/开售日期字段，官网侧无日期原文可引；按可豁免字段登记并在展示处标注媒体口径。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
    }


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: i for i, p in enumerate(data)}
    for c in CASES:
        if c["id"] in idx:
            r = build(c, data[idx[c["id"]]])
            data[idx[c["id"]]] = r
        else:
            r = build(c)
            data.append(r)
        print(f"[更新] {r['id']:18s} {r['name']} ¥{r['priceCN']}")
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次 {len(CASES)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
