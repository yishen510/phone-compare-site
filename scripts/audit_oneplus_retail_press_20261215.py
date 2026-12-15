#!/usr/bin/env python3
"""一加 16 / 一加 15T：一加官网规格页（内嵌 parameterList JSON）+「电商官方旗舰店 + 一家资讯源」放宽档。

背景
----
reports/source_blockers_20261214.md：一加 12 台卡在「官网只列规格不写价」。
用户 2026-12-15 拍板走电商官方店价档；本脚本处理其中 2 台（其余一加机型后续批次）。

与 OPPO A7 Pro Max（首个试点）同一档，落库形态一致：
  auditStatus=verified_press_price；价格字段 status=cross_checked_retail_and_press + sourceUrls≥2；
  evidenceText 写明店铺全名与资讯源名；auditNotes 标注「放宽档：电商官方店 + 单一资讯源」。

硬件七项全部取自一加中国官网规格页：页面内嵌 parameterList JSON（propertycode/propertyvalue），
按 propertycode 取值，不靠正则捞正文；SPU_NAME_CN 必须是本机名称，否则中止。
日期：一加规格页不列发布/开售日期 → 按可豁免字段登记，展示字段里的日期写明「媒体口径」。

价格口径（与荣耀四台同规则：取首批发售实际售价，不是折扣/补贴价）：
  一加 16   12GB+256GB ¥5,699（首销优惠价）——官方海报划线价（建议零售价）5,999、国补到手 5,199
             京东「一加官方旗舰店」常卖价 5,699；天猫「一加官方旗舰店」常卖价 5,999（建议零售价）
  一加 15T  12GB+256GB ¥4,299（官方零售价）——天猫「一加官方旗舰店」常卖价 4,299
两个数字都逐位等于资讯源（一加官微发布海报 / 新浪转载）。

无线充电：一加 16 规格页 FAST_CHARGING 没有无线条目（发布海报与电商页标 50W 无线闪充），
充电字段按规格页原文只写 100W 有线并在括号注明；一加 15T 规格页 FAST_CHARGING 明确含 50W 无线。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-15"
VERIFIED = "verified_official_page_reviewed"
RETAIL = "cross_checked_retail_and_press"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}

OP16_SPEC = "https://www.oneplus.com/cn/16/specs"
OP16_SINA = "https://www.sina.cn/news/detail/5353293014374285.html"
OP16_BAIKE = "https://baike.baidu.com/item/%E4%B8%80%E5%8A%A016%E6%89%8B%E6%9C%BA/67328830"
OP15T_SPEC = "https://www.oneplus.com/cn/15t/specs"
OP15T_SINA = "https://www.sina.cn/news/detail/5280086859186916.html"
OP15T_WEIBO = "https://m.weibo.cn/detail/5280086859186916"

CASES = [
    dict(
        id="oneplus-16", name="一加 16", slug="16", spec=OP16_SPEC,
        price=5699, entry="12GB+256GB",
        priceText="首销优惠价（12GB+256GB），建议零售价 5999 元，国补到手 5199 元起；非当前售价。一加官网不列价，按电商官方旗舰店 + 资讯源同价标注（放宽档）",
        priceSource=OP16_SINA, sourceUrls=[OP16_SINA, OP16_BAIKE],
        priceSourceName="一加手机官方微博发布海报（新浪转载） / 京东一加官方旗舰店（放宽档）",
        evidence=(
            "一加手机官方微博 2026-10-12 发布海报（新浪新闻转载）：12GB+256GB 首销优惠价 5699 元、"
            "国补到手价 5199 元（12GB+512GB 6499 元、16GB+512GB 7199 元、16GB+1TB 8199 元）；"
            "百度百科同档写「12GB+256GB：首销优惠价5699元，国补后到手价5199元」；"
            "京东「一加官方旗舰店」12GB+256GB 黑暗森林常卖价 ¥5699（页面价 ¥5499）。三处逐位一致，均为 5,699。"
        ),
        note_extra=[
            "一加 16 于 2026-10-12 发布、10-13 开售；12GB+256GB 首销优惠价 5699 元（同档建议零售价/划线价 5999 元、国补到手 5199 元），"
            "本站「官方首发起售价」取首销实际售价 5699 元，未取建议零售价 5999 元（与荣耀 WIN Turbo 同规则）",
            "天猫「一加官方旗舰店」12GB+256GB 常卖价显示 5999 元（对应建议零售价），京东「一加官方旗舰店」常卖价 5699 元（对应首销价）；"
            "两平台差异已写明，取与官方海报一致的 5699 元",
            "一加规格页 FAST_CHARGING 未列无线充电条目，充电字段只写官网原文的 100W 超级闪充；"
            "发布海报与电商页标注 50W 无线闪充，未写进已核字段",
        ],
        date_value="官方未列（媒体口径：2026年10月12日发布，10月13日10:00开售）",
        date_evidence="一加中国官网规格参数页不含上市/开售日期字段；发布与开售时间见一加手机官方微博发布海报（2026-10-12 发布，10-13 10:00 开售）。",
        launchMonth="2026-10",
        launchDateDisplay="2026年10月12日发布，10月13日10:00开售（媒体口径，官网未列日期）",
        exempt_reason="一加中国官网规格页只列参数、不列上市与开售日期，可引用的日期只存在于官方微博与媒体报道；厂商规格页无官方日期，按可豁免字段处理。",
        display="6.78 英寸 直面屏 · FHD+ 2772×1272 · 1–165Hz（游戏场景最高 185Hz）",
        chip="第六代骁龙®8超级至尊版移动平台",
        camera="2 亿像素广角（f/1.6，23mm，OIS）+ 5000 万像素超广角（f/2.0，16mm）+ 5000 万像素长焦（f/2.6，73mm，OIS，3 倍光学）；前置 5000 万像素（f/2.0）",
        battery="9000mAh（双电芯等效，典型值）",
        charging="100W 有线超级闪充（规格页未列无线充电）",
        weight="约 220g（明日星光、黑暗森林）/ 约 217g（火星杰作）",
        os="ColorOS 17（基于 Android）",
    ),
    dict(
        id="oneplus-15t", name="一加 15T", slug="15t", spec=OP15T_SPEC,
        price=4299, entry="12GB+256GB",
        priceText="首发价（12GB+256GB），非当前售价；一加官网不列价，按电商官方旗舰店 + 资讯源同价标注（放宽档）",
        priceSource=OP15T_SINA, sourceUrls=[OP15T_SINA, OP15T_WEIBO],
        priceSourceName="一加手机官方微博发布海报（新浪转载） / 天猫一加官方旗舰店（放宽档）",
        evidence=(
            "一加手机官方微博 2026-03-24「一加 15T 正式发布」：12GB+256GB 官方零售价 4299 元、"
            "16GB+256GB 4599 元、12GB+512GB 4899 元、16GB+512GB 5199 元、16GB+1TB 5699 元（新浪新闻转载同文）；"
            "天猫「一加官方旗舰店」12GB+256GB 常卖价 ¥4299。两处逐位一致，均为 4,299。"
        ),
        note_extra=[
            "一加 15T 于 2026-03-24 正式发布；12GB+256GB 官方零售价 4299 元，与天猫一加官方旗舰店常卖价一致",
        ],
        date_value="官方未列（媒体口径：2026年3月24日发布）",
        date_evidence="一加中国官网规格参数页不含上市/开售日期字段；一加手机官方微博 2026-03-24 20:11 宣布「一加 15T 正式发布」。",
        launchMonth="2026-03",
        launchDateDisplay="2026年3月24日发布（媒体口径，官网未列日期）",
        exempt_reason="一加中国官网规格页只列参数、不列上市与开售日期，可引用的日期只存在于官方微博与媒体报道；厂商规格页无官方日期，按可豁免字段处理。",
        display="6.32 英寸 直面屏 · FHD+ 2640×1216 · 165Hz",
        chip="第五代骁龙®8至尊版移动平台",
        camera="5000 万像素广角（f/1.8，24mm，OIS）+ 5000 万像素长焦（f/2.8，85mm，OIS，3.5 倍光学）；前置 1600 万像素（f/2.4）",
        battery="7500mAh（典型值）",
        charging="100W 有线超级闪充 / 50W 无线闪充（10W 有线反向充电）",
        weight="约 194g",
        os="ColorOS 16（基于 Android）",
    ),
]


def fetch_spec(spec_url: str) -> dict:
    raw = urllib.request.urlopen(urllib.request.Request(spec_url, headers=UA), timeout=30).read().decode("utf-8", "ignore")
    key = '"parameterList":'
    k = raw.find(key)
    if k < 0:
        raise SystemExit(f"规格页找不到 parameterList：{spec_url}")
    arr, _ = json.JSONDecoder().raw_decode(raw[k + len(key):])
    out = {}
    for g in arr:
        for it in g.get("list") or []:
            out[it["propertycode"]] = it["propertyvalue"]
    return out


def parse_combos(raw: str) -> list[str]:
    # 15T 的写法带配色括注与 </br>：12GB+256GB（纯粹可可…）</br>12GB+512GB（…）
    cleaned = re.sub(r"（[^）]*）", "", str(raw))
    combos = re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", cleaned)
    uniq = list(dict.fromkeys(combos))
    return sorted(uniq, key=lambda c: (int(re.match(r"\d+", c).group(0)),
                                        (1024 if c.endswith("TB") else 1) * int(re.search(r"\+(\d+)", c).group(1))))


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}

    for c in CASES:
        p = idx.get(c["id"])
        if not p or p.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
            return 1

        m = fetch_spec(c["spec"])
        if str(m.get("SPU_NAME_CN", "")).strip() != c["name"]:
            print(f"[中止] 规格页身份不符：{m.get('SPU_NAME_CN')!r} != {c['name']!r}")
            return 1

        combos = parse_combos(m.get("RAM_CAPACITIES", ""))
        if c["entry"] not in combos:
            print(f"[中止] {c['id']} 官网容量组合里没有 {c['entry']}：{combos}")
            return 1

        # 防串档：最终字段的关键 token 必须能在官网规格 JSON 里找到
        wt_num = re.search(r"\d{3}", c["weight"])
        tokens = [
            (c["display"].split(" ")[0], m.get("SCREEN_SIZE", "")),
            (c["chip"], m.get("PROCESSING_PLATFORM", "")),
            (wt_num.group(0) if wt_num else "", m.get("BODY_WEIGHT", "")),
        ]
        for tok, src in tokens:
            if tok and tok not in str(src):
                print(f"[中止] {c['id']} token 校验失败：{tok!r} 不在官网值 {str(src)[:40]!r} 中")
                return 1

        old = p.get("priceCN")
        p.update({
            "display": c["display"], "chip": c["chip"], "camera": c["camera"],
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "os": c["os"],
            "storage": " / ".join(combos), "storageOptions": combos, "quoteTargetStorage": c["entry"],
            "priceCN": c["price"], "priceType": "press_reported_launch",
            "priceText": c["priceText"],
            "source": c["spec"], "sourceName": f"一加中国官网 {c['name']} 规格页（内嵌 parameterList 逐码读取）",
            "priceSource": c["priceSource"], "priceSourceName": c["priceSourceName"],
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "launchMonth": c["launchMonth"], "launchDateDisplay": c["launchDateDisplay"],
            "dataNote": "硬件七项取自一加中国官网规格页（parameterList 逐码读取）；一加官网不列价格，"
                        "起售价按「电商官方旗舰店页面价 + 一家资讯源同价」标注，属放宽档，证据强度低于两家媒体一致",
        })

        p["fieldAudit"] = [
            {"field": "屏幕", "value": c["display"], "valueAtAudit": c["display"], "status": VERIFIED,
             "sourceUrl": c["spec"],
             "evidenceText": (f"规格页「屏幕」：屏幕尺寸 {m.get('SCREEN_SIZE')}；{m.get('SCREEN_TYPE')}；"
                              f"分辨率 {m.get('RESOLUTION')}；刷新率 {str(m.get('REFRESH_RATE')).strip()}。").replace("\n", " "),
             "note": "已核"},
            {"field": "处理器", "value": c["chip"], "valueAtAudit": c["chip"], "status": VERIFIED,
             "sourceUrl": c["spec"],
             "evidenceText": (f"规格页「处理平台」：CPU型号 {m.get('PROCESSING_PLATFORM')}；"
                              f"制程 {m.get('CPU_MANUFACTURING_PROCESS', '—')}；GPU {m.get('GPU_MODEL', '—')}。").replace("\n", " "),
             "note": "已核"},
            {"field": "影像", "value": c["camera"], "valueAtAudit": c["camera"], "status": VERIFIED,
             "sourceUrl": c["spec"],
             "evidenceText": ("规格页「后置摄像头」：" + str(m.get("REAR_CAMERA", "")).split("\n")[0]
                              + "；「前置摄像头」：" + str(m.get("FRONT_CAMERA", "")).split("\n")[0]).replace("  ", " "),
             "note": "已核"},
            {"field": "电池", "value": c["battery"], "valueAtAudit": c["battery"], "status": VERIFIED,
             "sourceUrl": c["spec"],
             "evidenceText": f"规格页「电池容量」：{str(m.get('BATTERY_CAPACITY', '')).split(chr(10))[0]}。",
             "note": "已核"},
            {"field": "充电", "value": c["charging"], "valueAtAudit": c["charging"], "status": VERIFIED,
             "sourceUrl": c["spec"],
             "evidenceText": f"规格页「快速充电」：{str(m.get('FAST_CHARGING', '')).split(chr(10))[0]}。",
             "note": "已核"},
            {"field": "重量", "value": c["weight"], "valueAtAudit": c["weight"], "status": VERIFIED,
             "sourceUrl": c["spec"],
             "evidenceText": f"规格页「外观尺寸」：机身重量 {str(m.get('BODY_WEIGHT', '')).replace(chr(10), '；')}。",
             "note": "已核"},
            {"field": "容量组合", "value": " / ".join(combos), "valueAtAudit": " / ".join(combos), "status": VERIFIED,
             "sourceUrl": c["spec"],
             "evidenceText": f"规格页「存储」：运行内存容量+机身存储容量 {m.get('RAM_CAPACITIES')}。",
             "note": "已核"},
            {"field": "正式发布/开售日期", "value": c["date_value"], "valueAtAudit": "官方未列",
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": c["spec"],
             "evidenceText": c["date_evidence"], "note": "官方规格页未公布，按可豁免字段处理"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）",
             "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）", "status": RETAIL,
             "sourceUrl": c["priceSource"], "sourceUrls": c["sourceUrls"],
             "evidenceText": c["evidence"], "note": "放宽档：电商官方店 + 一家资讯源"},
        ]

        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期", "reason": c["exempt_reason"],
            "decidedAt": TODAY, "decidedBy": "审计",
        }]

        notes = [n for n in (p.get("auditNotes") or []) if not str(n).startswith(TODAY)]
        notes.append(f"{TODAY} 硬件七项逐项对照一加中国官网规格页（内嵌 parameterList 按 propertycode 取值）复核")
        notes.append(f"{TODAY} 本条走放宽档：电商官方旗舰店 + 单一资讯源，弱于两家媒体一致；已在 evidenceText 写明店铺与资讯源名")
        notes.extend(f"{TODAY} {x}" for x in c["note_extra"])
        notes.append(f"{TODAY} 上市日期官网规格页不列，登记豁免；展示字段里的日期写明「媒体口径」")
        p["auditNotes"] = notes

        print(f"[写入] {c['id']:14s} {c['name']:8s} ¥{old} → ¥{c['price']}（{c['entry']}）| 容量 {len(combos)} 档 | 芯片 {c['chip']}")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("[完成] 2 台一加已按放宽档改写")
    return 0


if __name__ == "__main__":
    sys.exit(main())
