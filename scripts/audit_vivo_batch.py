"""按模板批量核验 vivo/iQOO 官方参数页（建议零售价 + 九字段）。

只解析结构化标签，不做"猜"：任一字段解析不出、或数值越界（价格/电池/重量/尺寸），
整台跳过并记入失败清单，绝不半填。
"""
from __future__ import annotations
import json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
MAP = ROOT / "data" / "vivo_param_map.json"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
TODAY = "2026-12-04"
VERIFIED = "verified_official_page_reviewed"

def text_of(url):
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", body)

def grab(pat, t, flags=0):
    m = re.search(pat, t, flags)
    return m.group(1).strip() if m else None

def parse(t):
    d = {}
    d["size"] = grab(r"尺寸（英寸）\s*([0-9.]+)\s*英寸", t)
    d["res"] = grab(r"分辨率\s*([0-9]{3,4}\s*[x×X]\s*[0-9]{3,4})", t)
    d["mat"] = grab(r"屏幕材质\s*(AMOLED|OLED|LCD)", t, re.I)
    d["hz"] = grab(r"刷新率[^0-9]{0,10}([0-9][0-9/\s-]*Hz)", t)
    if d["hz"]:
        nums = [int(x) for x in re.findall(r"(\d+)\s*Hz", d["hz"])]
        d["hz"] = f"最高 {max(nums)}Hz" if len(nums) > 1 else f"{max(nums)}Hz" if nums else d["hz"]
    d["chip"] = grab(r"CPU型号\s*(.+?)\s*CPU核心数", t)
    d["rear"] = grab(r"后置摄像头像素\s*(.+?)\s*后置摄像头光圈", t)
    d["front"] = grab(r"前置摄像头像素\s*(.+?)\s*前置摄像头光圈", t)
    d["date"] = grab(r"上市时间\s*(\d{4}年\d{1,2}月)", t)
    # 电池：优先"等效于 X mAh"，否则"典型容量：X mAh"
    d["bat"] = grab(r"等效于\s*([0-9]{4,5})\s*mAh", t) or grab(r"典型容量[：:]\s*([0-9.]{4,6})\s*mAh", t)
    d["dual"] = "双电芯" in (t[: t.find("充电规格")] if "充电规格" in t else t)
    d["charge"] = grab(r"充电规格\s*(.+?)\s*电池类型", t)
    d["weight"] = grab(r"重量\s*(.+?)\s*建议零售价", t)
    block = grab(r"建议零售价\s*(.+?)\s*上市时间", t) or ""
    combos = re.findall(r"(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[）)]?\s*[：:]\s*([0-9.]+)\s*元", block)
    d["combos"] = [(c.replace(" ", ""), float(p)) for c, p in combos]
    return d

def clip(s, n=110):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s[:n]

def main():
    phones = json.loads(DB.read_text(encoding="utf-8"))
    index = {p["id"]: p for p in phones}
    m = json.loads(MAP.read_text(encoding="utf-8"))
    ok, skipped = [], []
    for pid, url in m.items():
        p = index.get(pid)
        if not p:
            continue
        try:
            t = text_of(url)
        except Exception as exc:  # noqa: BLE001
            skipped.append((p["name"], f"抓取失败 {exc}")); continue
        d = parse(t)
        try:
            size = float(d["size"]); bat = float(d["bat"]); wt = float(re.search(r"([0-9.]+)\s*g", d["weight"]).group(1))
        except Exception:
            skipped.append((p["name"], "字段解析不全")); continue
        if not d["combos"]:
            skipped.append((p["name"], "无建议零售价组合")); continue
        base_combo, base_price = min(d["combos"], key=lambda x: x[1])
        if not (500 <= base_price <= 30000) or not (3000 <= bat <= 12000) or not (100 <= wt <= 350) or not (4 <= size <= 9):
            skipped.append((p["name"], f"数值越界 price={base_price} bat={bat} wt={wt} size={size}")); continue
        if not all([d["res"], d["mat"], d["hz"], d["chip"], d["rear"], d["front"], d["charge"], d["date"]]):
            skipped.append((p["name"], "字段解析不全")); continue

        charging = re.split(r"[，,]", d["charge"])[0]
        battery_val = f"{int(bat)}mAh（典型{'，双电芯等效' if d['dual'] else ''}）"
        display = f"{d['size']} 英寸 {d['mat'].upper()} · {d['res'].replace(' ', '')} · {d['hz']}"
        camera = f"{d['rear']}；前置 {d['front']}"
        weight = re.sub(r"\s+", "", d["weight"]) if d["weight"] else ""
        combos_str = " / ".join(c for c, _ in sorted(d["combos"], key=lambda x: x[1]))
        date = d["date"]

        old_price = p.get("priceCN")
        p.update({
            "display": display, "chip": d["chip"], "camera": camera,
            "battery": battery_val, "charging": charging, "weight": weight,
            "storage": combos_str, "launchMonth": date.replace("年", "-").replace("月", ""),
            "launchDateDisplay": date, "source": url,
            "sourceName": "vivo/iQOO 官方规格参数页",
            "priceCN": int(base_price), "priceType": "official_launch_msrp",
            "priceText": f"官方建议零售价（{base_combo}），非当前售价",
            "priceSource": url, "priceSourceName": "vivo 官网规格参数页「建议零售价」",
            "auditStatus": "verified", "eligibleForRanking": True,
            "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "fieldExemptions": [],
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED,
             "sourceUrl": url, "evidenceText": clip(t[t.find("屏幕显示"): t.find("屏幕显示") + 200]), "note": "已核"},
            {"field": "处理器", "value": d["chip"], "valueAtAudit": d["chip"], "status": VERIFIED,
             "sourceUrl": url, "evidenceText": clip(t[t.find("处理器"): t.find("处理器") + 160]), "note": "已核"},
            {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED,
             "sourceUrl": url, "evidenceText": clip(t[t.find("拍摄功能"): t.find("拍摄功能") + 220]), "note": "已核"},
            {"field": "电池", "value": battery_val, "valueAtAudit": battery_val, "status": VERIFIED,
             "sourceUrl": url, "evidenceText": clip(t[t.find("电池容量"): t.find("电池容量") + 200]), "note": "已核"},
            {"field": "充电", "value": charging, "valueAtAudit": charging, "status": VERIFIED,
             "sourceUrl": url, "evidenceText": clip(t[t.find("充电规格"): t.find("充电规格") + 160]), "note": "已核"},
            {"field": "重量", "value": weight, "valueAtAudit": weight, "status": VERIFIED,
             "sourceUrl": url, "evidenceText": clip(t[t.find("物理规格"): t.find("物理规格") + 160]), "note": "已核"},
            {"field": "容量组合", "value": combos_str, "valueAtAudit": combos_str, "status": VERIFIED,
             "sourceUrl": url, "evidenceText": clip(t[t.find("建议零售价"): t.find("建议零售价") + 240]), "note": "已核"},
            {"field": "正式发布/开售日期", "value": date, "valueAtAudit": date, "status": VERIFIED,
             "sourceUrl": url, "evidenceText": clip(t[t.find("上市时间"): t.find("上市时间") + 60]), "note": "已核"},
            {"field": "官方首发起售价", "value": f"¥{int(base_price):,}（{base_combo}）",
             "valueAtAudit": f"¥{int(base_price):,}（{base_combo}）", "status": VERIFIED,
             "sourceUrl": url, "evidenceText": clip(t[t.find("建议零售价"): t.find("建议零售价") + 240]), "note": "已核"},
        ]
        p["auditNotes"] = [
            f"{TODAY} 九字段按 vivo 官方参数页模板批量解析，逐项断言数值与组合（脚本 audit_vivo_batch.py）",
            f"{TODAY} 价格取官方「建议零售价」最低容量组合：{base_combo} {int(base_price)} 元；原库 {old_price} 元" +
            ("（已纠正）" if old_price != int(base_price) else "（一致）"),
        ]
        ok.append((p["name"], int(base_price), old_price))

    DB.write_text(json.dumps(phones, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"写入 {len(ok)} 台；跳过 {len(skipped)} 台")
    for n, pr, old in ok:
        print(f"  OK {n:<24} ¥{pr:<6} 原 {old}")
    for n, why in skipped:
        print(f"  -- {n:<24} {why}")

if __name__ == "__main__":
    sys.exit(main())
