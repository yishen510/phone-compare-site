"""荣耀 WIN RT2 / WIN Turbo2 转官方（2026-12-14）。

这两台此前未过审，原因同「证据来自第三方」。本轮把它们做成官方九字段：
  硬件  ← honor.com/cn/phones/<slug>/spec/（渲染后取，脚本用 dump_many 落盘）
  价格  ← honor.com/cn/shop/list-36 卡片「预估到手价 ¥到手 起 ¥标价 多款可选」，
          取**第二个数（未补贴指示价）**；这是荣耀 700 那批验证过的口径
  日期  ← honor.com/cn/news/honor-win2-series/（「10月21日…发布会」「发布即首销」）

WIN Turbo2 在官网**没有任何发布稿**（归档 287 条全扫），发布日期无官方原文，
按可豁免字段登记，写明原因与决定日期。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_honor10_20261213 as H  # noqa: E402

CATALOG = ROOT / "data" / "phones.json"
SRC = ROOT / "_huawei_probe" / "honor2"
TODAY = "2026-12-14"
SHOP = "https://www.honor.com/cn/shop/list-36"
NEWS = "https://www.honor.com/cn/news/honor-win2-series/"
VER = "verified_official_page_reviewed"

MODELS = {
    "honor-win-rt2": dict(slug="honor-win-rt2", price=4499, price_ev="荣耀WIN RT2｜预估到手价 ¥3799 起 ¥4499 多款可选",
                          date="2026年10月21日发布并首销",
                          date_ev="10月21日，以“荣耀WIN电竞宇宙嘉年华”为主题的荣耀新品发布会在杭州举行……发布即首销",
                          exempt_date=False),
    "honor-win-turbo2": dict(slug="honor-win-turbo2", price=3499,
                             price_ev="荣耀WIN Turbo2｜预估到手价 ¥2699 起 ¥3499 多款可选",
                             date="厂商未公布", date_ev="荣耀官网无 WIN Turbo2 发布稿（归档 287 条全扫），仅商城有标价",
                             exempt_date=True),
}


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in recs}

    for rid, m in MODELS.items():
        r = by_id.get(rid)
        if not r:
            print(f"[跳过] {rid} 不在库")
            continue
        L = H.lines_of(SRC / f"{rid}.txt")
        spec = f"https://www.honor.com/cn/phones/{m['slug']}/spec/"

        size = "；".join(H.values(L, "屏幕尺寸"))
        res = "；".join(H.values(L, "屏幕分辨率"))
        typ = H.first(L, "屏幕类型")
        display = f"{size} {typ} · {res}"
        chip = H.first(L, "CPU型号")
        battery = H.first(L, "电池容量")
        wired = H.first(L, "有线快充")
        weight = H.first(L, "重量").replace("g（", "g（")
        combos = [x for x in H.values(L, "存储") if "GB+" in x]
        rear_i = [i for i, x in enumerate(L) if x == "后置摄像头"]
        rear = [z for z in L[rear_i[-1] + 1: rear_i[-1] + 5] if "万像素" in z or "亿像素" in z]
        front_i = [i for i, x in enumerate(L) if x == "前置摄像头"]
        front = L[front_i[-1] + 1] if len(front_i) >= 2 else ""
        camera = "后置 " + "；".join(x.strip("。；") for x in rear) + (f"；前置 {front.strip('。；')}" if front else "")

        import re
        w = re.search(r"(\d{2,3})\s*W", wired)
        charging = f"{w.group(1)}W 有线超级快充" + ("（官网未列无线充电）" if not H.values(L, "无线充电") else "")
        storage = " / ".join(combos)

        print("=" * 70)
        print(f"{rid}  {r['name']}")
        print(f"  屏幕：{display}\n  芯片：{chip}\n  影像：{camera[:110]}")
        print(f"  电池：{battery}  充电：{charging}\n  重量：{weight}  容量：{storage}")
        print(f"  价格：{m['price']}（商城指示价）  日期：{m['date']}")

        if not apply_now:
            continue

        r.update(display=display, chip=chip, camera=camera, battery=battery, charging=charging,
                 weight=weight, storage=storage, storageOptions=combos,
                 priceCN=m["price"], priceText=f"官方商城指示价（{combos[0]}），非国补到手价",
                 priceType="official_retail_msrp", priceSource=SHOP, priceSourceName="荣耀商城手机分类页",
                 source=spec, launchDateDisplay=m["date"])
        fa = {f.get("field"): f for f in r.setdefault("fieldAudit", [])}
        ups = {"屏幕": (display, f"屏幕尺寸：{size}｜分辨率：{res}｜类型：{typ}", spec),
               "处理器": (chip, f"CPU型号：{chip}", spec),
               "影像": (camera, "｜".join(rear) + (f"｜前置：{front}" if front else ""), spec),
               "电池": (battery, f"电池容量：{battery}", spec),
               "充电": (charging, f"有线快充：{wired}", spec),
               "重量": (weight, f"重量：{weight}", spec),
               "容量组合": (storage, "存储：" + "；".join(combos), spec),
               "官方首发起售价": (f"{m['price']} 元", m["price_ev"], SHOP)}
        for k, (v, ev, url) in ups.items():
            item = fa.get(k) or {"field": k}
            item.update(value=v, valueAtAudit=v, status=VER, sourceUrl=url, evidenceText=ev[:900], note="已核")
            if k not in fa:
                r["fieldAudit"].append(item)
        if m["exempt_date"]:
            item = fa.get("正式发布/开售日期") or {"field": "正式发布/开售日期"}
            item.update(value=m["date"], valueAtAudit=m["date"],
                        status="unverified_missing_or_insufficient_official_evidence",
                        sourceUrl=spec, evidenceText=m["date_ev"], note="按可豁免字段登记")
            if "正式发布/开售日期" not in fa:
                r["fieldAudit"].append(item)
            r["fieldExemptions"] = [{"field": "正式发布/开售日期",
                                     "reason": "荣耀官网无 WIN Turbo2 发布稿，商城仅有标价，发布日期无官方原文",
                                     "decidedAt": TODAY}]
        else:
            item = fa.get("正式发布/开售日期") or {"field": "正式发布/开售日期"}
            item.update(value=m["date"], valueAtAudit=m["date"], status=VER,
                        sourceUrl=NEWS, evidenceText=m["date_ev"], note="已核")
            if "正式发布/开售日期" not in fa:
                r["fieldAudit"].append(item)
            r["fieldExemptions"] = []
        r["launchMonth"] = "2026-10"
        r["eligibleForRanking"] = True
        r["eligibleForRecommendation"] = True
        r["verified"] = True
        r["verified"] = True
        r["auditStatus"] = "verified"
        r["auditNotes"] = (r.get("auditNotes") or []) + [
            f"{TODAY} 转官方来源：硬件取官网规格页，价格取荣耀商城指示价（非国补价），"
            + ("日期取 WIN2 系列发布稿" if not m["exempt_date"] else "日期无官方原文，按可豁免登记")]

    if apply_now:
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print("\n已写盘")
    else:
        print("\n[预演] 加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
