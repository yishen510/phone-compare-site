"""两处展示层数据修正（2026-12-14）。

① 三台华为畅享的价格文本残留旧来源
   priceCN 与 fieldAudit 都是官网口径（已回官网核到「¥ 1799 / 1299 / 1799 * 起」），
   但 priceText 还写着「中关村在线参考报价…版本 2199 元起」，priceSourceName 也是「中关村在线商品页参考价」。
   页面会把这段话直接显示给用户，等于一边标「官方已核」一边说是第三方参考价 —— 自相矛盾。
   只改文本与来源名，不动数值。

② 重量写法统一
   33 台写成「约196g」，其余写「约 196g」。统一成带空格。

用法：python scripts/fix_price_text_and_units_20261214.py [--apply]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
TODAY = "2026-12-14"

PRICE_FIX = {
    "huawei-changxiang-100-pro": (1799, "https://consumer.huawei.com/cn/phones/changxiang-100-pro/"),
    "huawei-changxiang-90": (1299, "https://consumer.huawei.com/cn/phones/changxiang-90/"),
    "huawei-changxiang-90-plus": (1799, "https://consumer.huawei.com/cn/phones/changxiang-90-plus/"),
}


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in recs}
    log = []

    for rid, (price, url) in PRICE_FIX.items():
        r = by_id.get(rid)
        if not r:
            continue
        old = r.get("priceText") or ""
        if "中关村在线" not in old and "版本" not in old:
            continue
        new = f"官方起售价（官网产品页「¥ {price} * 起」），非当前售价"
        print(f"[价格文本] {rid}\n  旧：{old[:70]}\n  新：{new}")
        log.append(("price", rid))
        if apply_now:
            r["priceText"] = new
            r["priceSource"] = url
            r["priceSourceName"] = "华为官网产品页"
            r["priceAuditStatus"] = "verified"
            r["auditNotes"] = (r.get("auditNotes") or []) + [
                f"{TODAY} 价格文本残留第三方来源表述（原文写「中关村在线参考报价…版本 2199 元起」），"
                f"已按官网产品页「¥ {price} * 起」改写；数值未动"]

    w_fixed = 0
    for r in recs:
        w = r.get("weight") or ""
        m = re.match(r"^约(\d)", w)
        if not m:
            continue
        nw = "约 " + w[1:]
        if apply_now:
            r["weight"] = nw
            for f in r.get("fieldAudit") or []:
                if f.get("field") == "重量" and (f.get("value") or "") == w:
                    f["value"] = nw
                    f["valueAtAudit"] = nw
        w_fixed += 1
    print(f"\n重量写法统一：{w_fixed} 台")

    if apply_now:
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"已写盘：价格 {len(log)} 台、重量 {w_fixed} 台")
    else:
        print(f"[预演] 价格 {len(log)} 台、重量 {w_fixed} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
