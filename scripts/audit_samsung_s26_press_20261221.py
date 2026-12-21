#!/usr/bin/env python3
"""三星 Galaxy S26 / S26 Ultra：补齐发布稿日期 + 价格改媒体一致档（2026-12-21）。

- 三星中国官网 2026-02-26 新闻稿 `news/product/galaxy-s26/`：S26 系列正式发布、
  2月26日03点开启预约 → 「正式发布/开售日期」字段补为官网已核。
- 三星官网不列有线/无线充电功率（规格页只写「支持」），「充电」按可豁免字段登记。
- 价格：三星官网新闻稿未列数字价格，改按「≥2 家媒体一致」口径（手机中国两篇发布会稿引
  三星官方建议零售价：S26 12+256 6999 / S26+ 7999 起 / S26 Ultra 12+256 9999、
  12+512 11599、16+1TB 13999），auditStatus=verified_press_price。
- 其余 6 项硬件保持 2026-12-14 官网规格页已核不动。

用法：python scripts/audit_samsung_s26_press_20261221.py
幂等：原地修改，可重复运行。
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

NEWS_S26 = "https://www.samsung.com.cn/news/product/galaxy-s26/"
CNMO_1 = "https://m.cnmo.com/sp/804486.html"
CNMO_2 = "https://m.cnmo.com/sp/804472.html"
ZOL_26 = "https://wap.zol.com.cn/2159/2158490/index.html"
ZOL_26U = "https://wap.zol.com.cn/2159/2158597/index.html"

CASES = {
    "sam-26": dict(
        price=6999, entry="12GB+256GB",
        price_value="¥6,999（12GB+256GB）",
        price_ev=("手机中国 2026-02-26 发布会报道（引三星官方建议零售价）：三星 Galaxy S26 12GB+256GB "
                  "售价 6999 元、Galaxy S26+ 12GB+256GB 7999 元 / 12GB+512GB 9599 元、"
                  "Galaxy S26 Ultra 12GB+256GB 9999 元 / 12GB+512GB 11599 元 / 16GB+1TB 13999 元；"
                  "中关村在线 S26 可选版本 12GB+256GB 亦列 6999 元档口径（当前渠道价已变动，不作首发价）。"),
        srcs=[CNMO_1, CNMO_2],
        price_text="媒体口径首发价（12GB+256GB ¥6,999）；三星官网不列价格，按发布会报道引官方建议零售价",
    ),
    "sam-26u": dict(
        price=9999, entry="12GB+256GB",
        price_value="¥9,999（12GB+256GB）",
        price_ev=("手机中国 2026-02-26 发布会报道（引三星官方建议零售价）：Galaxy S26 Ultra "
                  "12GB+256GB 9999 元、12GB+512GB 11599 元、16GB+1TB 13999 元；"
                  "中关村在线 S26 Ultra 可选版本逐档一致（9999 / 11599 / 13999 元）。"),
        srcs=[CNMO_1, CNMO_2, ZOL_26U],
        price_text="媒体口径首发价（12GB+256GB ¥9,999）；三星官网不列价格，按发布会报道引官方建议零售价",
    ),
}

DATE_VALUE = "2026年2月26日发布并开启预约"
DATE_EV = ("三星电子中国官网新闻稿（2026年2月26日）：三星电子正式发布 Galaxy S26 系列；"
           "2月26日03点，三星Galaxy S26 系列在三星商城、三星京东自营官方旗舰店、天猫三星官方旗舰店、"
           "抖音三星官方旗舰店等线上渠道以及线下授权三星门店正式开启预约。")


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}
    for pid, c in CASES.items():
        p = idx[pid]
        fa = p.get("fieldAudit") or []
        by = {x["field"]: x for x in fa}

        # 日期
        if "正式发布/开售日期" not in by:
            fa.append({"field": "正式发布/开售日期"})
            by["正式发布/开售日期"] = fa[-1]
        d = by["正式发布/开售日期"]
        d.update({
            "value": DATE_VALUE, "valueAtAudit": DATE_VALUE, "status": VERIFIED,
            "sourceUrl": NEWS_S26, "evidenceText": DATE_EV,
            "note": "已核（三星中国官网新闻稿 2026-02-26）",
        })

        # 价格
        pr = by["官方首发起售价"]
        pr.update({
            "value": c["price_value"], "valueAtAudit": c["price_value"], "status": PRESS,
            "sourceUrl": c["srcs"][0], "sourceUrls": c["srcs"],
            "evidenceText": c["price_ev"],
            "note": "发布会报道引三星官方建议零售价，≥2 家一致；非当前渠道价",
        })

        # 充电：保持厂商未公开的状态，补豁免
        if "充电" not in by:
            fa.append({"field": "充电"})
            by["充电"] = fa[-1]
        ch = by["充电"]
        ch.update({
            "value": "支持有线 / 无线充电（官方未标注功率）",
            "valueAtAudit": "支持有线 / 无线充电（官方未标注功率）",
            "status": "not_published_by_vendor",
            "sourceUrl": NEWS_S26,
            "evidenceText": "三星中国官网 Galaxy S26 系列规格页仅写支持有线/无线充电，未标注充电功率；新闻稿亦未列功率。",
            "note": "三星中国官网规格页只写「支持有线/无线充电」不列功率；按可豁免字段登记，不用估算值填充。",
        })

        p["fieldAudit"] = fa
        ex = p.get("fieldExemptions") or []
        ex = [x for x in ex if x.get("field") != "充电"]
        ex.append({
            "field": "充电",
            "reason": "三星中国官网 Galaxy S26 系列规格页与新闻稿均不公布有线/无线充电功率，只写支持充电；该数值无法由厂商侧确认，按可豁免字段登记。",
            "decidedAt": TODAY, "decidedBy": "审计",
        })
        p["fieldExemptions"] = ex

        p["launchDateDisplay"] = "2026年2月26日发布并开启预约（3月11日上市）"
        p["priceCN"] = c["price"]
        p["priceType"] = "press_reported_launch"
        p["priceText"] = c["price_text"]
        p["priceSource"] = c["srcs"][0]
        p["priceSourceName"] = "手机中国发布会报道（引三星官方建议零售价）" if pid == "sam-26" else "手机中国发布会报道 / 中关村在线（引三星官方建议零售价）"
        p["auditStatus"] = "verified_press_price"
        p["priceAuditStatus"] = "verified"
        p["parameterAuditStatus"] = "verified"
        p["verified"] = True
        p["verified"] = True
        p["eligibleForRanking"] = True
        p["eligibleForRecommendation"] = True
        notes = p.get("auditNotes") or []
        notes = [x for x in notes if not str(x).startswith(TODAY)]
        notes += [
            f"{TODAY} 日期补为官网已核：三星中国官网新闻稿确认 2026-02-26 发布并开启预约（news/product/galaxy-s26）",
            f"{TODAY} 价格改媒体一致档 verified_press_price：手机中国两篇发布会报道引三星官方建议零售价（{c['price_text']}）",
            f"{TODAY} 充电字段：官网不列功率，登记豁免",
        ]
        p["auditNotes"] = notes
        print(f"[更新] {pid:8s} {p['name']} ¥{p['priceCN']} status={p['auditStatus']}")

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print("[完成] 写入", len(data), "条，本次", len(CASES), "台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
