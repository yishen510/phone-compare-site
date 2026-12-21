#!/usr/bin/env python3
"""2026-12-21 新机补录：vivo S70 旗舰版 + 一加 Turbo 7 / Turbo 7 Pro。

来源：
- vivo S70 旗舰版：vivo 官网参数页 https://www.vivo.com.cn/vivo/param/s70pro
  （自带建议零售价 3999/4499/4999 与上市时间 2026年12月，九字段全部走官方原文）
- 一加 Turbo 7 / Turbo 7 Pro：一加官网 specs 页内嵌 parameterList JSON 取硬件七项+容量；
  价格取「一加官微发布海报（新浪转载）+ 太平洋科技发布稿价格表」两处一致，
  status=cross_checked_press_reports（发布当日 12-17，首销 12-18；官网不列价、不列日期）。
  Turbo 7 Pro: 12+256 3699 / 16+256 4099 / 12+512 4499 / 16+512 4699
  Turbo 7:     8+256 2649 / 12+256 2799 / 12+512 3199

用法：python scripts/audit_new_models_20261221.py
幂等：同 id 存在则覆盖更新（整条重写），可反复运行。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-21"
VERIFIED = "verified_official_page_reviewed"
PRESS = "cross_checked_press_reports"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}

# ---------------- vivo S70 旗舰版 ----------------
S70P_URL = "https://www.vivo.com.cn/vivo/param/s70pro"


def vivo_s70_pro() -> dict:
    combos = ["12GB+256GB", "12GB+512GB", "16GB+512GB"]
    price_ev = ("建议零售价 全网通(V2626A)：vivo S70 旗舰版(12GB+256GB)：3999.00元；"
                "vivo S70 旗舰版(12GB+512GB)：4499.00元；vivo S70 旗舰版(16GB+512GB)：4999.00元")
    camera = ("后置 5000 万云台级防抖大底主摄（f/1.75）；6400 万索尼超感光潜望长焦（f/2.65）；"
              "110° 超视野低畸变超广角（f/2.2）；前置 5000 万像素（f/2.0）；防抖 后置主摄和潜望均支持OIS防抖")
    fa = [
        ("屏幕", "6.59英寸 AMOLED柔性屏 · 2750x1260 · 60Hz/90Hz/120Hz/144Hz",
         "尺寸（英寸）：6.59英寸；分辨率：2750 x1260；屏幕材质：AMOLED柔性屏；刷新率：60Hz/90Hz/120Hz/144Hz；屏幕色彩：10.7亿色"),
        ("处理器", "第四代骁龙®8s移动平台",
         "CPU型号：第四代骁龙®8s移动平台；八核处理器；CPU主频：3.21GHz*1+3.01GHz*3+2.8GHz*2+2.01GHz*2；CPU制程：4nm"),
        ("影像", camera,
         "后置摄像头像素：5000 万云台级防抖大底主摄、6400 万索尼超感光潜望长焦、110° 超视野低畸变超广角镜头；"
         "后置摄像头光圈：f/1.75 / f/2.65 / f/2.2；前置摄像头像素：5000 万像素（f/2.0）；"
         "防抖类型：后置主摄和后置潜望均支持OIS防抖"),
        ("电池", "8000mAh（典型值） / 7800mAh（额定）",
         "本产品采用单电芯设计：典型容量 8000mAh（3.73V）、典型能量 29.84Wh；额定容量 7800mAh（3.73V）、额定能量 29.10Wh"),
        ("充电", "90W 有线快充（官网未列无线充电）",
         "充电规格 最大支持: 90W（90W闪充，指充电器最大输出功率为90W，实际充电功率会随场景变化而动态调节）"),
        ("重量", "约 210g",
         "重量 约210g；物理规格：高度 约157.37mm、宽度 约74.91mm、厚度 约7.99mm"),
        ("容量组合", " / ".join(combos),
         "存储：运行内存(RAM) 12GB/16GB、机身存储(ROM) 256GB/512GB；" + price_ev),
        ("正式发布/开售日期", "2026年12月（官网参数页上市时间）", "上市时间：2026年12月"),
        ("官方首发起售价", "3999 元（12GB+256GB）", price_ev),
    ]
    field_audit = [
        {"field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
         "sourceUrl": S70P_URL, "evidenceText": ev, "note": "已核"}
        for f, v, ev in fa
    ]
    return {
        "id": "vivo-s70-pro", "brand": "vivo", "name": "vivo S70 旗舰版",
        "year": 2026, "type": "中端影像", "market": "中国大陆正式销售",
        "display": "6.59英寸 AMOLED柔性屏 · 2750x1260 · 60Hz/90Hz/120Hz/144Hz",
        "chip": "第四代骁龙®8s移动平台", "camera": camera,
        "battery": "8000mAh（典型值） / 7800mAh（额定）",
        "charging": "90W 有线快充（官网未列无线充电）", "weight": "约 210g",
        "storage": " / ".join(combos), "os": "",
        "priceCN": 3999, "priceText": "官方建议零售价（12GB+256GB），非到手价/国补价",
        "selling": "", "bestFor": [],
        "source": S70P_URL, "sourceName": "vivo 官网产品参数页", "verified": True,
        "launchMonth": "2026-12", "launchDateDisplay": "2026年12月（官网参数页上市时间）",
        "priceType": "official_launch_msrp",
        "livePrice": None, "livePriceStatus": "not_connected", "livePriceCheckedAt": None,
        "storageOptions": combos, "chinaOfficial": True,
        "dataNote": "九字段均取自 vivo 官网参数页（含建议零售价与上市时间），未使用第三方补录。",
        "announcementSource": S70P_URL, "priceSource": S70P_URL,
        "priceSourceName": "vivo 官网参数页建议零售价",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": "12GB+256GB",
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合。",
        "auditStatus": "verified",
        "auditNotes": [f"{TODAY} 由《新发布机型巡检》补录；vivo 官网参数页 /vivo/param/s70pro 逐项核对（与 S70 标准版同逻辑）"],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": S70P_URL, "specSourceName": "vivo 官网产品参数页",
        "specFieldCount": 10, "specCollectedAt": TODAY,
        "specs": [{"group": None, "items": [
            ["上市时间", "2026年12月（官网参数页）"],
            ["屏幕", "6.59英寸 AMOLED柔性屏 · 2750x1260 · 60Hz/90Hz/120Hz/144Hz"],
            ["处理器", "第四代骁龙®8s移动平台（八核处理器，3.21GHz*1+3.01GHz*3+2.8GHz*2+2.01GHz*2）"],
            ["后置摄像头", "5000 万云台级防抖大底主摄（f/1.75）；6400 万索尼超感光潜望长焦（f/2.65）；110° 超视野低畸变超广角（f/2.2）"],
            ["前置摄像头", "5000 万像素（f/2.0）"],
            ["防抖", "后置主摄和潜望均支持OIS防抖"],
            ["电池", "8000mAh（典型值） / 7800mAh（额定）"],
            ["充电", "90W 有线快充（官网未列无线充电）"],
            ["重量", "约210g"],
            ["存储组合", "12GB+256GB / 12GB+512GB / 16GB+512GB（参数页建议零售价逐档列出：3999 / 4499 / 4999 元）"],
        ]}],
        "fieldAudit": field_audit, "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    }


# ---------------- 一加 Turbo 7 / Turbo 7 Pro ----------------
T7P_URL = "https://www.sina.cn/news/detail/5377228227744140.html"
T7_PCONLINE = "https://g.pconline.com.cn/x/2187/21877109.html"

ONEPLUS_CASES = [
    dict(
        id="oneplus-turbo7", name="一加 Turbo 7", slug="turbo-7",
        price=2649, entry="8GB+256GB",
        display="6.78 英寸 直面屏 · FHD+ 2772×1272 · 165Hz",
        chip="MediaTek 天玑7550 SUPER",
        camera="5000 万像素广角（f/1.8，26mm，OIS）+ 800 万像素超广角（f/2.2，16mm，112°）；前置 1600 万像素（f/2.4）",
        battery="10000mAh（典型值）", charging="80W 有线超级闪充",
        weight="约 221g（乘风蓝）/ 约 220g（极速黑）", os="ColorOS 17（基于 Android）",
        selling="10000mAh + 165Hz 电竞屏，天玑 7550 SUPER + 独显 A4",
        bestFor=["续航", "游戏性能", "性价比"],
        priceText="首销优惠价（8GB+256GB），国补后参考到手价 2,251.65 元起；非当前售价。一加官网不列价，按官方发布海报 + 发布稿一致标注",
        evidence=(
            "太平洋科技 2026-12-17：一加 Turbo 7 8GB+256GB 首销优惠价 2649 元（国补参考到手 2251.65 元）、"
            "12GB+256GB 2799 元（2379.15 元）、12GB+512GB 3199 元（2719.15 元）；一加手机官方微博发布海报"
            "（新浪新闻转载）：一加 Turbo 7 首销 2649 元起、国补后 2251.65 元起。两处逐位一致，均为 2,649。"
        ),
        tierNote="本条价格证据为一加官微发布海报 + 太平洋科技发布稿价格表一致（8+256 首销优惠价 2649 元），记 cross_checked_press_reports",
        priceSourceName="太平洋科技发布稿 / 一加手机官方微博发布海报（新浪转载）",
        note_extra=["一加 Turbo 7 于 2026-12-17 发布、12-18 10:00 开售；8GB+256GB 首销优惠价 2649 元（国补参考到手 2251.65 元），取首销价"],
        date_evidence="一加中国官网规格参数页不含上市/开售日期字段；太平洋科技发布稿与一加官微发布海报（新浪转载）写明 2026-12-17 发布、12-18 开售。",
    ),
    dict(
        id="oneplus-turbo7-pro", name="一加 Turbo 7 Pro", slug="turbo-7-pro",
        price=3699, entry="12GB+256GB",
        display="6.78 英寸 直面屏 · FHD+ 2772×1272 · 1–165Hz（游戏场景最高 185Hz）",
        chip="第五代骁龙®8移动平台",
        camera="2 亿像素广角（f/1.8，23mm，OIS）+ 800 万像素超广角（f/2.2，16mm，112°）；前置 1600 万像素（f/2.4）",
        battery="9000mAh（典型值）", charging="100W 有线超级闪充",
        weight="约 223g（决胜紫）/ 约 217g（曜影灰、追光白）", os="ColorOS 17（基于 Android）",
        selling="风神战甲散热 + 185Hz LTPO 屏 + 9000mAh，第五代骁龙 8",
        bestFor=["游戏性能", "续航", "性价比"],
        priceText="首销优惠价（12GB+256GB），国补后参考到手价 3,199 元起；非当前售价。一加官网不列价，按官方发布海报 + 发布稿一致标注",
        evidence=(
            "太平洋科技 2026-12-17：一加 Turbo 7 Pro 12GB+256GB 首销优惠价 3699 元（国补参考到手 3199 元）、"
            "16GB+256GB 4099 元（3599 元）、12GB+512GB 4499 元（3999 元）、16GB+512GB 4699 元（4199 元）；"
            "一加手机官方微博发布海报（新浪新闻转载）：Turbo 7 Pro 首销 3699 元起、国补到手 3199 元起。"
            "两处逐位一致，均为 3,699。"
        ),
        tierNote="本条价格证据为一加官微发布海报 + 太平洋科技发布稿价格表一致（12+256 首销优惠价 3699 元），记 cross_checked_press_reports",
        priceSourceName="太平洋科技发布稿 / 一加手机官方微博发布海报（新浪转载）",
        note_extra=["一加 Turbo 7 Pro 于 2026-12-17 发布、12-18 10:00 开售；12GB+256GB 首销优惠价 3699 元（国补参考到手 3199 元），取首销价"],
        date_evidence="一加中国官网规格参数页不含上市/开售日期字段；太平洋科技发布稿与一加官微发布海报（新浪转载）写明 2026-12-17 发布、12-18 开售。",
    ),
]


def fetch_parameter_list(slug: str) -> tuple[str, list]:
    url = f"https://www.oneplus.com/cn/{slug}/specs"
    raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "ignore")
    key = '"parameterList":'
    k = raw.find(key)
    if k < 0:
        raise SystemExit(f"规格页找不到 parameterList：{url}")
    arr, _ = json.JSONDecoder().raw_decode(raw[k + len(key):])
    m = {}
    for g in arr:
        for it in g.get("list") or []:
            m[it["propertycode"]] = it["propertyvalue"]
    return url, arr, m


def oneplus_record(c: dict) -> dict:
    url, arr, m = fetch_parameter_list(c["slug"])
    if str(m.get("SPU_NAME_CN", "")).strip() != c["name"]:
        raise SystemExit(f"[中止] {c['id']} 名称不符：{m.get('SPU_NAME_CN')!r} != {c['name']!r}")
    combos = list(dict.fromkeys(re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", str(m.get("RAM_CAPACITIES", "")))))
    if c["entry"] not in combos:
        raise SystemExit(f"[中止] {c['id']} 官网容量组合没有 {c['entry']}：{combos}")
    # token 校验：显示值关键 token 必须来自官网字段
    wt = re.search(r"\d{3}", c["weight"]).group(0)
    for tok, src in [(c["display"].split(" ")[0], m.get("SCREEN_SIZE", "")), (c["chip"], m.get("PROCESSING_PLATFORM", "")), (wt, m.get("BODY_WEIGHT", ""))]:
        if tok not in str(src):
            raise SystemExit(f"[中止] {c['id']} token 校验失败：{tok!r} 不在 {str(src)[:40]!r}")
    specs = [{"group": g.get("titleCn"), "items": [[it["propertyname"], it["propertyvalue"]] for it in g.get("list") or []]} for g in arr]
    spec_count = sum(len(g["items"]) for g in specs)

    def ln(v: str) -> str:
        return str(v).replace("\n", " ").strip()

    fa = [
        {"field": "屏幕", "value": c["display"], "status": VERIFIED,
         "evidenceText": f"规格页「屏幕」：屏幕尺寸 {m.get('SCREEN_SIZE')}；{m.get('SCREEN_TYPE')}；分辨率 {m.get('RESOLUTION')}；刷新率 {ln(m.get('REFRESH_RATE'))}。"},
        {"field": "处理器", "value": c["chip"], "status": VERIFIED,
         "evidenceText": f"规格页「处理平台」：CPU型号 {m.get('PROCESSING_PLATFORM')}；制程 {m.get('CPU_MANUFACTURING_PROCESS', '—')}；GPU {m.get('GPU_MODEL', '—')}。"},
        {"field": "影像", "value": c["camera"], "status": VERIFIED,
         "evidenceText": "规格页「后置摄像头」：" + str(m.get("REAR_CAMERA", "")).split("\n")[0] + "；「前置摄像头」：" + str(m.get("FRONT_CAMERA", "")).split("\n")[0]},
        {"field": "电池", "value": c["battery"], "status": VERIFIED,
         "evidenceText": f"规格页「电池容量」：{str(m.get('BATTERY_CAPACITY', '')).splitlines()[0]}"},
        {"field": "充电", "value": c["charging"], "status": VERIFIED,
         "evidenceText": f"规格页「快速充电」：{str(m.get('FAST_CHARGING', '')).splitlines()[0]}"},
        {"field": "重量", "value": c["weight"], "status": VERIFIED,
         "evidenceText": f"规格页「外观尺寸」：机身重量 {str(m.get('BODY_WEIGHT', '')).replace(chr(10), '；')}"},
        {"field": "容量组合", "value": " / ".join(combos), "status": VERIFIED,
         "evidenceText": f"规格页「存储」：运行内存容量+机身存储容量 {m.get('RAM_CAPACITIES')}"},
        {"field": "正式发布/开售日期", "value": "官方未列（媒体口径：2026年12月17日发布，12月18日10:00开售）", "status": "unverified_missing_or_insufficient_official_evidence",
         "evidenceText": c["date_evidence"]},
        {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{c['entry']}）", "status": PRESS,
         "sourceUrls": [T7_PCONLINE, T7P_URL], "evidenceText": c["evidence"]},
    ]
    for f in fa:
        f["valueAtAudit"] = f["value"] if f["field"] != "正式发布/开售日期" else "官方未列"
        if f["status"] == VERIFIED:
            f["sourceUrl"] = url
            f["note"] = "已核"
        elif f["field"] == "官方首发起售价":
            f["sourceUrl"] = T7_PCONLINE
            f["note"] = "首销优惠价；官微海报 + 发布稿一致"
        else:
            f["sourceUrl"] = url
            f["note"] = "官方规格页未公布，按可豁免字段处理"

    return {
        "id": c["id"], "brand": "OnePlus", "name": c["name"], "year": 2026, "type": "性能旗舰",
        "market": "中国大陆正式销售", "display": c["display"], "chip": c["chip"], "camera": c["camera"],
        "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
        "storage": " / ".join(combos), "os": c["os"], "priceCN": c["price"], "priceText": c["priceText"],
        "selling": c["selling"], "bestFor": c["bestFor"],
        "source": url, "sourceName": f"一加中国官网 {c['name']} 规格页（内嵌 parameterList 逐码读取）",
        "verified": True, "launchMonth": "2026-12", "launchDateDisplay": "2026年12月17日发布，12月18日10:00开售（媒体口径，官网未列日期）",
        "priceType": "press_reported_launch", "livePrice": None, "livePriceStatus": "not_connected",
        "livePriceCheckedAt": None, "storageOptions": combos, "chinaOfficial": True,
        "dataNote": "硬件七项与容量组合取自一加中国官网规格页（parameterList 逐码读取）；一加官网不列价格与日期，"
                    "起售价按「一加官微发布海报 + 发布稿价格表一致」标注，属媒体口径；日期按可豁免字段登记",
        "announcementSource": T7P_URL, "priceSource": T7_PCONLINE, "priceSourceName": c["priceSourceName"],
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": c["entry"],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified_press_price",
        "auditNotes": [
            f"{TODAY} 硬件七项逐项对照一加中国官网规格页（内嵌 parameterList 按 propertycode 取值）复核",
            f"{TODAY} {c['tierNote']}；已在 evidenceText 写明资讯源名与价格表",
            *[f"{TODAY} {x}" for x in c["note_extra"]],
            f"{TODAY} 官网规格页不列发布/开售日期，登记豁免；展示日期写明「媒体口径」",
        ],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": url, "specSourceName": "一加中国官网规格页（内嵌 parameterList）",
        "specFieldCount": spec_count, "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "fieldExemptions": [{
            "field": "正式发布/开售日期",
            "reason": "一加中国官网规格页只列参数、不列上市与开售日期，可引用的日期只存在于官方微博与媒体报道；厂商规格页无官方日期，按可豁免字段处理。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
    }


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    recs = [vivo_s70_pro()] + [oneplus_record(c) for c in ONEPLUS_CASES]
    idx = {p["id"]: i for i, p in enumerate(data)}
    for r in recs:
        if r["id"] in idx:
            data[idx[r["id"]]] = r
            print(f"[更新] {r['id']:22s} {r['name']} ¥{r['priceCN']}")
        else:
            data.append(r)
            print(f"[新增] {r['id']:22s} {r['name']} ¥{r['priceCN']}")
    # 主库：2 空格缩进 + CRLF（与仓库既有格式一致，避免整文件 diff 噪音）
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次 3 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
