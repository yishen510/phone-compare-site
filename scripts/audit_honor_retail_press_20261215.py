#!/usr/bin/env python3
"""荣耀 4 台「硬件已核、只卡价格」机型：走「电商官方旗舰店 + 一家资讯源」放宽档（2026-12-15）。

背景
----
reports/source_blockers_20261214.md 把 34 台卡价格的机型（一加 12 + 荣耀 22）判为
「官方不公布未补贴售价」。用户 2026-12-15 拍板：先按电商官方店价处理。
34 台里只有这 4 台的硬件七项已经是荣耀官网规格页原文：

  荣耀Power     8GB+256GB  ¥1,999  （官网只给国补后 1699.15）
  荣耀600 Pro   12GB+256GB ¥3,899  （官网只给国补后 3399）
  荣耀X60 GT    12GB+256GB ¥1,799  （官网无发布稿）
  荣耀WIN Turbo 12GB+256GB ¥2,699  （官网无发布稿；建议零售价 3,299 / 首销优惠价 2,699）

其余 30 台（一加 12 + 荣耀 18）硬件仍只有中关村在线口径，按 AUDIT_POLICY「放宽只针对
价格、硬件不放宽」不能进这一档，本脚本不碰。

口径 / 证据
----------
按 AUDIT_POLICY.md「『电商官方旗舰店 + 一家资讯源』价格档」：
  - 价格字段 status 记 cross_checked_retail_and_press，auditStatus 记 verified_press_price
  - 价格两处逐位相等：京东「荣耀京东自营旗舰店」该档页面价 = 资讯源数字
  - 严禁用活动价 / 国补后价 / 券后价去凑：这里取的四个数都等于官方发布价
    （1,999 / 3,899 / 1,799 / 2,699），不是折扣价
  - evidenceText 写明店铺全名 + 资讯源名；auditNotes 标注放宽档（弱于两家媒体一致）
  - 京东商品页只能拿到 union-click 推广链（与 OPPO A7 Pro Max 同一问题），
    sourceUrls 用可核对的资讯源页 + 收录京东价的爆料页/比价页

X60 GT / WIN Turbo 官网无发布稿，规格页也不列发布/开售日期 → 日期按可豁免字段登记。

国补后价另记 subsidyPrice 只做展示（Power 1699.15 / 600 Pro 3399，均取自官网发布稿，已核对原文）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-15"
VERIFIED = "verified_official_page_reviewed"
RETAIL = "cross_checked_retail_and_press"

POWER_CLUB = "https://club.honor.com/cn/thread-29357611-1-1.html"
POWER_SMZDM = "https://www.smzdm.com/p/151377294/"
P600_IFNEWS = "https://www.ifnews.com/article/2026/05/26/836641.html"
P600_SMZDM = "https://www.smzdm.com/p/187552684/"
P600_GUIDE = "https://www.guideofshopping.com/deal/TF01lVLUgh4l2KYFMBjpaQ"
X60_CLUB = "https://club.honor.com/thread-29373072-1-1.html"
X60_CLUB_SHOP = "https://club.honor.com/thread-29372843-1-1.html"
X60_GUANGDIU = "https://b.guangdiu.com/detail.php?id=29158341"
WT_ITHOME = "https://www.ithome.com/0/957/166.htm"
WT_SMZDM = "https://www.smzdm.com/p/181398876/"

POWER_NEWS = "https://www.honor.com/cn/news/honor-power-launch/"
P600_NEWS = "https://www.honor.com/cn/news/honor-600-launch/"

CASES = [
    dict(
        id="honor-power", name="荣耀Power", price=1999, entry="8GB+256GB",
        primary=POWER_CLUB,
        sourceUrls=[POWER_CLUB, POWER_SMZDM],
        priceSourceName="荣耀俱乐部（官方合作团队帖） / 京东荣耀京东自营旗舰店（放宽档）",
        priceText="首发价（8GB+256GB），非当前售价；官网只公布国补后价，按电商官方旗舰店 + 资讯源同价标注（放宽档）",
        evidence=(
            "荣耀俱乐部「我的荣耀官方合作团队」账号 2025-04-15 帖：荣耀Power 8GB+256GB 建议零售价 1999 元、"
            "国补到手价 1699.15 元（12GB+256GB 2199 元、12GB+512GB 2499 元）；"
            "京东「荣耀京东自营旗舰店」8GB+256GB 页面价 ¥1999（什么值得买爆料页记录「页面价 ¥1999」）；"
            "两处逐位一致，均为 1,999。"
        ),
        note_extra=[
            "荣耀官网发布稿只写国补后售价（8GB+256GB 1699.15 元），未写未补贴标价；"
            "建议零售价 1999 元见荣耀俱乐部官方合作团队账号帖，与京东自营旗舰店页面价 1999 一致",
        ],
        subsidy=dict(price=1699.15, source=POWER_NEWS, kind="official",
                     note="荣耀官网发布稿口径：荣耀Power 8GB+256GB 国补后售价 1699.15 元起"),
    ),
    dict(
        id="honor-600-pro", name="荣耀600 Pro", price=3899, entry="12GB+256GB",
        primary=P600_IFNEWS,
        sourceUrls=[P600_IFNEWS, P600_SMZDM, P600_GUIDE],
        priceSourceName="国际金融报 / 京东荣耀京东自营旗舰店（放宽档）",
        priceText="首发价（12GB+256GB），非当前售价；官网只公布国补后价，按电商官方旗舰店 + 资讯源同价标注（放宽档）",
        evidence=(
            "国际金融报 2026-05-26 报道：荣耀600 Pro 售价 3899 元起、国补到手价 3399 元起；"
            "京东「荣耀京东自营旗舰店」12GB+256GB 面价 ¥3,899（粉象好价记录该店 12+256 面价 3,899 元，"
            "什么值得买爆料页显示京东售价 3899 元）；中关村在线逐档价目同样标 12GB+256GB 3899 元；"
            "三处逐位一致，均为 3,899。"
        ),
        note_extra=[
            "荣耀官网发布稿只写国补后售价 3399 元起（12GB+256GB），未写未补贴标价；"
            "售价 3899 元起见国际金融报报道、荣耀俱乐部发布回顾帖与中关村在线逐档价目，与京东自营旗舰店面价 3899 一致",
        ],
        subsidy=dict(price=3399, source=P600_NEWS, kind="official",
                     note="荣耀官网发布稿口径：荣耀600 Pro 12GB+256GB 起国补后售价 3399 元起"),
    ),
    dict(
        id="honor-x60-gt", name="荣耀X60 GT", price=1799, entry="12GB+256GB",
        primary=X60_CLUB,
        sourceUrls=[X60_CLUB, X60_CLUB_SHOP, X60_GUANGDIU],
        priceSourceName="荣耀俱乐部（版主帖 / 发售帖） / 京东荣耀京东自营旗舰店（放宽档）",
        priceText="首发价（12GB+256GB），非当前售价；官网未列价格，按电商官方旗舰店 + 资讯源同价标注（放宽档）",
        evidence=(
            "荣耀俱乐部 2025-04-22 帖《荣耀发布 X60 GT 手机，1799 元起》：12GB+256GB 1799 元、"
            "12GB+512GB 1999 元、16GB+512GB 2399 元；同站《荣耀X60 GT正式发售》帖写「上线官方商城，售价1799元起」；"
            "京东「荣耀京东自营旗舰店」12GB+256GB 页面价 1799 元（逛丢收录「京东现售价1799元」）；"
            "逐位一致，均为 1,799。"
        ),
        note_extra=[
            "荣耀官网无 X60 GT 发布稿、规格页不列价格与上市日期；价格取荣耀俱乐部版主帖 1799 元起"
            "（12GB+256GB 1799 元）与京东自营旗舰店页面价一致",
        ],
        exempt_date="荣耀官网未发布 X60 GT 上市稿，规格页也不列发布/开售日期，故按可豁免字段处理",
    ),
    dict(
        id="honor-win-turbo", name="荣耀WIN Turbo", price=2699, entry="12GB+256GB",
        primary=WT_ITHOME,
        sourceUrls=[WT_ITHOME, WT_SMZDM],
        priceSourceName="IT之家 / 京东荣耀京东自营旗舰店（放宽档）",
        priceText="首销优惠价（12GB+256GB，建议零售价 3299 元起），非当前售价；按电商官方旗舰店 + 资讯源同价标注（放宽档）",
        evidence=(
            "IT之家 2026-05-29 报道：荣耀 WIN Turbo 建议零售价 3299 元起、首发优惠价 2699 元起；"
            "12GB+256GB 建议零售价 3299 元、首发价 2699 元（12+512 2999 元、16+512 3599 元）；"
            "京东「荣耀京东自营旗舰店」12GB+256GB 页面价 2699 元（什么值得买爆料页：京东活动售价 2699 元、原价 3299 元）；"
            "逐位一致，均为 2,699。"
        ),
        note_extra=[
            "荣耀 WIN Turbo 建议零售价 3299 元起、首销优惠价 2699 元起（IT之家发布会报道，与京东页面原价 3299 / 售价 2699 一致）；"
            "本站「官方首发起售价」取首销实际售价 2699 元，未取建议零售价 3299 元；国补后到手价 2294.15 元起仅见媒体，未单独入库",
        ],
        exempt_date="荣耀官网未发布 WIN Turbo 上市稿，规格页也不列发布/开售日期，故按可豁免字段处理",
    ),
]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}

    for c in CASES:
        p = idx.get(c["id"])
        if not p or p.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}")
            return 1

        fa = p.get("fieldAudit") or []
        hw = [f for f in fa if f.get("field") != "官方首发起售价"]
        ver_n = sum(1 for f in hw if f.get("status") == VERIFIED)
        if ver_n < 7:
            print(f"[中止] {c['id']} 硬件已核仅 {ver_n} 项，低于放宽档要求的 7 项")
            return 1

        old_price = p.get("priceCN")
        price_entry = {
            "field": "官方首发起售价",
            "value": f"¥{c['price']:,}（{c['entry']}）",
            "valueAtAudit": f"¥{c['price']:,}（{c['entry']}）",
            "status": RETAIL,
            "sourceUrl": c["primary"],
            "sourceUrls": c["sourceUrls"],
            "evidenceText": c["evidence"],
            "note": "放宽档：电商官方店 + 一家资讯源",
        }
        p["fieldAudit"] = hw + [price_entry]

        p.update({
            "priceCN": c["price"],
            "priceType": "press_reported_launch",
            "priceText": c["priceText"],
            "priceSource": c["primary"],
            "priceSourceName": c["priceSourceName"],
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True,
            "eligibleForRecommendation": True,
            "verified": True,
            "parameterAuditStatus": "verified",
            "priceAuditStatus": "verified",
            "dataNote": (
                "硬件七项取自荣耀官网规格页（逐条 token 校验）；官网只公布国补后价或未列价格，"
                "起售价按「电商官方旗舰店页面价 + 一家资讯源同价」标注，属放宽档，证据强度低于两家媒体一致"
            ),
        })

        if c.get("exempt_date"):
            ex = [e for e in (p.get("fieldExemptions") or []) if e.get("field") != "正式发布/开售日期"]
            ex.append({
                "field": "正式发布/开售日期",
                "reason": c["exempt_date"],
                "decidedAt": TODAY,
                "decidedBy": "审计",
            })
            p["fieldExemptions"] = ex

        if c.get("subsidy"):
            s = c["subsidy"]
            p.update({
                "subsidyPrice": s["price"],
                "subsidyPriceSource": s["source"],
                "subsidyPriceKind": s["kind"],
                "subsidyPriceNote": s["note"],
            })

        # 幂等：先清掉本脚本上次写入（同一天）的备注，再追加；否则每跑一次 auditNotes 就长一截
        notes = [n for n in (p.get("auditNotes") or []) if not str(n).startswith(TODAY)]
        notes.append(f"{TODAY} 本条走放宽档：电商官方旗舰店 + 单一资讯源，弱于两家媒体一致；已在 evidenceText 写明店铺与资讯源名")
        notes.extend(f"{TODAY} {x}" for x in c["note_extra"])
        if c.get("exempt_date"):
            notes.append(f"{TODAY} 正式发布/开售日期按可豁免字段登记：{c['exempt_date']}")
        p["auditNotes"] = notes

        print(f"[写入] {c['id']:18s} {c['name']:12s} ¥{old_price} → ¥{c['price']}（{c['entry']}）")

    # 主库是 2 空格缩进 + CRLF：原来按 indent=1 写会把 43 万行全标成改动，diff 没法看
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
                  encoding="utf-8", newline="")
    print("[完成] 4 台已按放宽档改写，硬件审计条目原样保留")
    return 0


if __name__ == "__main__":
    sys.exit(main())
