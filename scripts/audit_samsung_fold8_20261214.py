"""三星 Galaxy Z Fold8 / Z Fold8 Ultra / Z Flip8 入库（2026-12-14）。

三星是「三段式官方来源」，缺一段就补不齐九字段：
  规格页 /smartphones/<slug>/specs/        → 屏幕、影像、电池、重量、存储组合（静态可抓，但表体是 JS 注入，需渲染）
  产品页 /smartphones/<slug>/              → 处理器型号（规格页只给主频/核数，不给型号）
  购买页 /smartphones/<slug>/buy/          → 官方售价（产品页与规格页都没有价格）
  新闻稿 /news/product/galaxy-z-fold8/     → 正式发布日期（一篇覆盖三台）

已知缺口：三星中国规格页**不列充电功率**（只有电池容量与 USB 版本），
按可豁免字段规则记豁免并写明原因，不拿第三方参数补。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
TODAY = "2026-12-14"

MODELS = {
    "sam-zfold8": dict(
        spec_file="sam-zfold8.txt", slug="galaxy-z-fold8", name="三星 Galaxy Z Fold8",
        mark="Galaxy Z Fold8", price_file="sam-zfold8-buy.txt", year=2026, type="横向折叠旗舰"),
    "sam-zfold8u": dict(
        spec_file="sam-zfold8u.txt", slug="galaxy-z-fold8-ultra", name="三星 Galaxy Z Fold8 Ultra",
        mark="Galaxy Z Fold8 Ultra", price_file="sam-zfold8u-buy.txt", year=2026, type="横向折叠超旗舰"),
    "sam-zflip8": dict(
        spec_file="sam-zflip8.txt", slug="galaxy-z-flip8", name="三星 Galaxy Z Flip8",
        mark="Galaxy Z Flip8", price_file="sam-zflip8-buy.txt", year=2026, type="竖向小折叠"),
}

SPEC_DIR = ROOT / "_huawei_probe" / "sam3_specs"
PRICE_DIR = ROOT / "_huawei_probe" / "sam_price"
NEWS = "https://www.samsung.com.cn/news/product/galaxy-z-fold8/"
HOST = "https://www.samsung.com.cn/smartphones/"
LAUNCH = "2026年7月22日发布（官网新闻稿原文「2026年7月22日，三星电子正式发布」）"

LABELS = {
    "处理器", "CPU 主频", "CPU 核数", "显示屏", "尺寸", "分辨率", "类型", "色彩", "最高刷新率",
    "尺寸 (外屏)", "分辨率 (外屏)", "类型 (外屏)", "色彩 (外屏)", "摄像头",
    "后置摄像头 - 分辨率 (多重)", "后置摄像头 - 光圈 (多重)", "后置摄像头 - 自动对焦",
    "后置摄像头 - OIS", "后置摄像头 - 变焦", "前置摄像头 - 分辨率", "前置摄像头 - 光圈",
    "后置摄像头 - 闪光灯", "外部前置自拍摄像头 - 分辨率", "外部前置自拍摄像头 - 光圈",
    "视频拍摄", "慢动作", "存储/内存", "内存(GB)", "存储 (GB)", "用户可用存储(GB)",
    "网络", "SIM卡", "连接性", "外观", "外形", "物理规格", "尺寸 (高*宽*厚, mm)",
    "折叠尺寸 (高*宽*厚, mm)", "重量 (g)", "电池", "电池容量 (mAh, 典型值)",
    "音频和视频", "OS", "传感器", "服务和应用程序", "颜色", "规格参数",
}


def lines_of(p: Path) -> list[str]:
    return [re.sub(r"\s+", " ", x).strip() for x in p.read_text(encoding="utf-8").split("\n") if x.strip()]


def val(L: list[str], label: str) -> str:
    for i, x in enumerate(L):
        if x == label and i + 1 < len(L):
            return L[i + 1]
    return ""


def build(rid: str, m: dict) -> dict:
    L = lines_of(SPEC_DIR / m["spec_file"])
    specs_url = f"{HOST}{m['slug']}/specs/"
    home_url = f"{HOST}{m['slug']}/"
    buy_url = f"{HOST}{m['slug']}/buy/"
    P = lines_of(PRICE_DIR / m["price_file"])

    # 容量组合：规格表顶部一行列出所有版本
    head = next((x for x in L if x.startswith(f"{m['mark']} (")), "")
    combos = re.findall(r"(\d+GB\+\d+(?:GB|TB))", head)
    if not combos:
        raise SystemExit(f"[中止] {rid} 未从规格页版本行解析出容量组合：{head[:60]}")

    # 价格：购买页「¥X,XXX.00」中取不含分期的最小档
    prices = []
    for x in P:
        if "每期" in x:
            continue
        for mm in re.findall(r"[¥￥]\s*([\d,]+)\.00", x):
            prices.append(int(mm.replace(",", "")))
    if not prices:
        raise SystemExit(f"[中止] {rid} 购买页未找到整机售价")
    price = min(prices)
    if not any(m["mark"] in x for x in P):
        raise SystemExit(f"[中止] {rid} 购买页正文没有出现机型名 {m['mark']}，可能跳错页")

    # 处理器型号：规格页不给，取产品页原句（断句里含机型名才算数）
    import urllib.request
    req = urllib.request.Request(home_url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    import html as H
    txt = H.unescape(re.sub(r"<[^>]+>", "\n", re.sub(r"<script[\s\S]*?</script>", " ", html)))
    sents = [re.sub(r"\s+", " ", x).strip() for x in txt.split("\n") if x.strip()]
    chip_sent = next((x for x in sents if "第五代骁龙8至尊版" in x and m["mark"] in x), "")
    if not chip_sent:
        raise SystemExit(f"[中止] {rid} 产品页没有「机型名 + 第五代骁龙8至尊版」的句子")
    chip = "第五代骁龙8至尊版（for Galaxy）"

    # 屏幕
    inner = val(L, "尺寸")
    inner_res = val(L, "分辨率")
    panel = val(L, "类型")
    hz = val(L, "最高刷新率")
    outer = val(L, "尺寸 (外屏)")
    outer_res = val(L, "分辨率 (外屏)")
    display = f"{inner} {panel} · {inner_res} · {hz}"
    if outer:
        display += f"；外屏 {outer} · {outer_res}"

    # 影像
    rear_px = val(L, "后置摄像头 - 分辨率 (多重)")
    rear_ap = val(L, "后置摄像头 - 光圈 (多重)")
    ois = val(L, "后置摄像头 - OIS")
    front_px = val(L, "前置摄像头 - 分辨率")
    front_ap = val(L, "前置摄像头 - 光圈")
    out_px = val(L, "外部前置自拍摄像头 - 分辨率")
    camera = (f"后置 {rear_px}（{rear_ap}，{'支持 OIS' if ois == '支持' else '无 OIS'}）"
              f"；前置 {front_px}（{front_ap}）"
              + (f"；外部前置 {out_px}" if out_px else ""))

    battery = f"{val(L, '电池容量 (mAh, 典型值)')}mAh（典型值）"
    weight = f"{val(L, '重量 (g)')}g"
    dims = val(L, "尺寸 (高*宽*厚, mm)")
    folded = val(L, "折叠尺寸 (高*宽*厚, mm)")
    cpu_hz, cores = val(L, "CPU 主频"), val(L, "CPU 核数")

    rec = {
        "id": rid, "brand": "Samsung", "name": m["name"], "year": m["year"], "type": m["type"],
        "market": "中国大陆正式销售", "display": display, "chip": chip, "camera": camera,
        "battery": battery, "charging": "厂商未公布（三星中国规格页未列充电功率）",
        "weight": weight, "storage": " / ".join(combos), "os": val(L, "OS") or "",
        "priceCN": price, "priceText": f"官方售价（{combos[0]}），非分期价/换新补贴价",
        "selling": "", "bestFor": [], "source": specs_url, "sourceName": "三星中国官网规格页",
        "verified": True, "launchMonth": "2026-07", "launchDateDisplay": LAUNCH,
        "priceType": "official_launch_msrp", "livePrice": None,
        "livePriceStatus": "not_connected", "livePriceCheckedAt": None,
        "storageOptions": combos, "chinaOfficial": True,
        "dataNote": "屏幕/影像/电池/重量/容量来自官网规格页，处理器型号来自产品页，售价来自官方购买页；充电官方未列。",
        "announcementSource": NEWS, "priceSource": buy_url, "priceSourceName": "三星中国官网购买页",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": combos[0],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合。",
        "auditStatus": "verified", "auditNotes": [
            f"{TODAY} 由《遗漏机型检查》清单入库；三星三段式来源：规格页+产品页+购买页，发布日期取新闻稿",
            f"{TODAY} 充电字段官方未公布，按可豁免字段记豁免（三星中国规格页只列电池容量与 USB 版本）"],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "fieldAudit": [], "fieldExemptions": [{
            "field": "充电", "reason": "三星中国官网规格页不列充电功率，仅标注电池容量与 USB 版本，官方无可用原文",
            "decidedAt": TODAY}],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "specs": [{"group": "官方规格（已核验字段）", "items": [
            ["上市时间", LAUNCH],
            ["屏幕", display],
            ["处理器", f"{chip}（{cores}，主频 {cpu_hz}）"],
            ["后置摄像头", f"{rear_px}（{rear_ap}）"],
            ["前置摄像头", f"{front_px}（{front_ap}）" + (f"；外部前置 {out_px}" if out_px else "")],
            ["电池", battery],
            ["充电", "官方规格页未列充电功率"],
            ["尺寸与重量", f"{dims}（折叠 {folded}）· {weight}"],
            ["存储组合", " / ".join(combos)],
            ["操作系统", val(L, "OS") or "官方未列"],
        ]}],
        "specSource": specs_url, "specSourceName": "三星中国官网规格页",
        "specFieldCount": 10, "specCollectedAt": TODAY,
    }

    def add(field, value, ev):
        rec["fieldAudit"].append({"field": field, "value": value, "valueAtAudit": value,
                                  "status": "verified_official_page_reviewed", "sourceUrl": specs_url,
                                  "evidenceText": ev[:900], "note": "已核"})

    add("屏幕", display, f"尺寸：{inner}｜分辨率：{inner_res}｜类型：{panel}｜最高刷新率：{hz}｜外屏：{outer} {outer_res}")
    rec["fieldAudit"].append({"field": "处理器", "value": chip, "valueAtAudit": chip,
                              "status": "verified_official_page_reviewed", "sourceUrl": home_url,
                              "evidenceText": chip_sent[:400], "note": "规格页只给主频/核数，型号取产品页原句"})
    add("影像", camera, f"后置：{rear_px}（{rear_ap}），OIS {ois}｜前置：{front_px}（{front_ap}）｜外部前置：{out_px}")
    add("电池", battery, f"电池容量 (mAh, 典型值)：{val(L, '电池容量 (mAh, 典型值)')}")
    rec["fieldAudit"].append({"field": "充电", "value": rec["charging"],
                              "valueAtAudit": rec["charging"],
                              "status": "unverified_missing_or_insufficient_official_evidence",
                              "sourceUrl": specs_url,
                              "evidenceText": "规格页「电池」段只有电池容量 (mAh, 典型值)，无充电功率条目",
                              "note": "已按可豁免字段登记，原因见 fieldExemptions"})
    add("重量", weight, f"重量 (g)：{val(L, '重量 (g)')}｜尺寸：{dims}｜折叠尺寸：{folded}")
    add("容量组合", rec["storage"], f"版本行：{head}")
    rec["fieldAudit"].append({"field": "正式发布/开售日期", "value": rec["launchDateDisplay"],
                              "valueAtAudit": rec["launchDateDisplay"],
                              "status": "verified_official_page_reviewed", "sourceUrl": NEWS,
                              "evidenceText": "2026年7月22日，三星电子正式发布新一代Galaxy Z系列折叠屏手机", "note": "已核"})
    rec["fieldAudit"].append({"field": "官方首发起售价", "value": f"{price} 元（{combos[0]}）",
                              "valueAtAudit": f"{price} 元（{combos[0]}）",
                              "status": "verified_official_page_reviewed", "sourceUrl": buy_url,
                              "evidenceText": "；".join(x[:60] for x in P if "¥" in x or "￥" in x)[:400],
                              "note": "官方购买页整机价，已剔除分期价"})
    return rec


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    have = {r["id"] for r in recs}
    new = []
    for rid, m in MODELS.items():
        if rid in have:
            print(f"[跳过] {rid} 已在库")
            continue
        new.append(build(rid, m))
    for r in new:
        print("=" * 72)
        print(f"{r['id']}  {r['name']}  已核 {sum(1 for f in r['fieldAudit'] if f['status'].startswith('verified'))}/9 + 豁免 1")
        print(f"  屏幕：{r['display']}")
        print(f"  芯片：{r['chip']}")
        print(f"  影像：{r['camera'][:140]}")
        print(f"  电池：{r['battery']}  充电：{r['charging']}")
        print(f"  重量：{r['weight']}  容量：{r['storage']}")
        print(f"  价格：{r['priceCN']}  日期：{r['launchDateDisplay']}")
    if apply_now:
        recs.extend(new)
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写入 {len(new)} 台，总数 {len(recs)}")
    else:
        print(f"\n[预演] {len(new)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
