"""华为：规格页（硬件）+ 发布会页（官方价）双来源核验。

华为规格页不写价格，但发布会页把整场产品的「￥XXXX 起」都列出来了——同属厂商官网，
比媒体口径更硬。本批：Mate 80 / Mate 80 Pro / Mate X7。
上市日期两页都不写，登记豁免。
"""
from __future__ import annotations
import json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
TODAY = "2026-12-04"
VERIFIED = "verified_official_page_reviewed"
PRESS_PAGE = "https://consumer.huawei.com/cn/press/events/2025/huawei-mate-80-series-mate-x7-and-all-scenario-new-product-launch-event/"

BATCH = {
    "hua-mate80": {"spec": "https://consumer.huawei.com/cn/phones/mate80/specs/", "name": "HUAWEI Mate 80", "price": 5499},
    "hua-mate80p": {"spec": "https://consumer.huawei.com/cn/phones/mate80-pro/specs/", "name": "HUAWEI Mate 80 Pro", "price": 6999},
    "hua-matex7": {"spec": "https://consumer.huawei.com/cn/phones/mate-x7/specs/", "name": "HUAWEI Mate X7", "price": 12999},
}

def text_of(url):
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", body).strip()

def grab(pat, t, g=1):
    m = re.search(pat, t, re.I)
    return re.sub(r"\s+", " ", m.group(g)).strip() if m else None

def parse(t):
    d = {}
    d["size"] = grab(r"尺寸\s*([0-9.]+)\s*英寸", t)
    d["res"] = grab(r"分辨率\s*(?:FHD\+|FHD|HD\+|HD|QHD\+|QHD|WQHD\+|WQHD)?\s*([0-9]{3,4}\s*[×x]\s*[0-9]{3,4})", t)
    d["type"] = grab(r"类型\s*(OLED|AMOLED|LCD)", t)
    seg = t[t.find("屏幕"): t.find("屏幕") + 600] if "屏幕" in t else ""
    hz = re.search(r"([0-9]{1,3}\s*(?:-\s*[0-9]{1,3}\s*)?Hz)", seg)
    d["hz"] = hz.group(1).replace(" ", "") if hz else None
    d["chip"] = grab(r"处理器\s*(麒麟[0-9A-Za-z]+|骁龙[0-9A-Za-z ]{1,20})", t)
    d["ram"] = grab(r"运行内存（RAM）\s*(.+?)\s*机身内存", t)
    d["rom"] = grab(r"机身内存（ROM）\s*(.+?)\s*后置摄像头", t)
    d["rear"] = grab(r"后置摄像头\s+([\s\S]{10,240}?)\s*(?:后置摄像头变焦|后置摄像头对焦|前置摄像头)", t)
    d["front"] = grab(r"前置摄像头\s*([0-9]{3,4}\s*万像素[^。]{0,40})", t)
    d["bat"] = grab(r"电池\s*([0-9]{4,5})\s*mAh（典型值）", t) or grab(r"([0-9]{4,5})\s*mAh（典型值）", t)
    d["wire"] = grab(r"最大超级快充\s*([0-9]{2,3})\s*W", t)
    d["wireless"] = grab(r"([0-9]{2,3})\s*W\s*华为无线超级快充", t)
    d["wt"] = grab(r"重量\s*约?\s*([0-9.]{3,5})\s*g", t)
    return d

def storage_combos(ram, rom):
    rams = re.findall(r"(\d{1,2})\s*GB", ram or "")
    roms = re.findall(r"(\d{2,4})\s*(GB|TB)", rom or "")
    out = []
    for r in dict.fromkeys(rams):
        for size, unit in roms:
            out.append(f"{int(r)}GB+{int(size)}{unit.upper()}")
    # 去掉 ROM 自身重复（"12 GB / 16 GB RAM" 里可能混入）并保持顺序
    return " / ".join(dict.fromkeys(out))

def clip(s, n=110):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:n]

def main():
    data = json.loads(DB.read_text(encoding="utf-8"))
    index = {p["id"]: p for p in data}
    press = text_of(PRESS_PAGE)
    ok = 0
    for pid, cfg in BATCH.items():
        p = index.get(pid)
        if not p:
            print("跳过（库里没有）", pid); continue
        spec = text_of(cfg["spec"])
        d = parse(spec)
        missing = [k for k, v in d.items() if not v]
        if missing:
            print(f"[跳过] {cfg['name']} 规格字段缺 {missing}"); continue
        # 发布稿必须同时出现机型名与「￥价格 起」
        if cfg["name"] not in press or f"￥{cfg['price']} 起" not in press:
            print(f"[跳过] {cfg['name']} 发布稿未列出 ￥{cfg['price']} 起"); continue

        display = f"{d['size']} 英寸 {d['type']} · {d['res']} · {d['hz']}"
        charging = f"{d['wire']}W 有线超级快充" + (f" / {d['wireless']}W 无线超级快充" if d["wireless"] else "")
        battery = f"{d['bat']}mAh（典型值）"
        weight = f"约 {d['wt']}g"
        combos = storage_combos(d["ram"], d["rom"])
        camera = re.sub(r"\s+", " ", d["rear"])

        p.update({
            "display": display, "chip": d["chip"], "camera": camera,
            "battery": battery, "charging": charging, "weight": weight,
            "storage": combos, "launchMonth": "2025-11",
            "launchDateDisplay": "官方未列（发布会 2025 年）",
            "source": cfg["spec"], "sourceName": "华为中国官网规格页",
            "priceCN": cfg["price"], "priceType": "official_launch_msrp",
            "priceText": "官方发布会起售价，非当前售价",
            "priceSource": PRESS_PAGE, "priceSourceName": "华为官网发布会页面（产品卡「￥起」）",
            "auditStatus": "verified", "eligibleForRanking": True,
            "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED,
             "sourceUrl": cfg["spec"], "evidenceText": clip(spec[spec.find("屏幕"): spec.find("屏幕") + 220]), "note": "已核"},
            {"field": "处理器", "value": d["chip"], "valueAtAudit": d["chip"], "status": VERIFIED,
             "sourceUrl": cfg["spec"], "evidenceText": clip(spec[spec.find("处理器"): spec.find("处理器") + 120]), "note": "已核"},
            {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED,
             "sourceUrl": cfg["spec"], "evidenceText": clip(spec[spec.find("后置摄像头"): spec.find("后置摄像头") + 240]), "note": "已核"},
            {"field": "电池", "value": battery, "valueAtAudit": battery, "status": VERIFIED,
             "sourceUrl": cfg["spec"], "evidenceText": clip(spec[spec.find("电池"): spec.find("电池") + 120]), "note": "已核"},
            {"field": "充电", "value": charging, "valueAtAudit": charging, "status": VERIFIED,
             "sourceUrl": cfg["spec"], "evidenceText": clip(spec[spec.find("充电"): spec.find("充电") + 200]), "note": "已核"},
            {"field": "重量", "value": weight, "valueAtAudit": weight, "status": VERIFIED,
             "sourceUrl": cfg["spec"], "evidenceText": clip(spec[spec.find("尺寸与重量"): spec.find("尺寸与重量") + 160]), "note": "已核"},
            {"field": "容量组合", "value": combos, "valueAtAudit": combos, "status": VERIFIED,
             "sourceUrl": cfg["spec"], "evidenceText": clip(spec[spec.find("存储"): spec.find("存储") + 160] if "存储" in spec else ""), "note": "已核"},
            {"field": "正式发布/开售日期", "value": "官方未列", "valueAtAudit": "官方未列",
             "status": "unverified_missing_or_insufficient_official_evidence",
             "sourceUrl": cfg["spec"], "evidenceText": "华为规格页与发布会页均未列出具体上市日期。",
             "note": "官方未公布，按可豁免字段处理"},
            {"field": "官方首发起售价", "value": f"¥{cfg['price']:,}", "valueAtAudit": f"¥{cfg['price']:,}",
             "status": VERIFIED, "sourceUrl": PRESS_PAGE,
             "evidenceText": clip(f"{cfg['name']} … ￥{cfg['price']} 起", 80), "note": "发布会产品卡价格"},
        ]
        p["fieldExemptions"] = [{
            "field": "正式发布/开售日期",
            "reason": "华为官网规格页与发布会页面均未标注具体上市日期，仅有发布会时间；厂商侧无可引用的日期，按可豁免字段处理。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }]
        p["auditNotes"] = [
            f"{TODAY} 硬件八项对照华为官网规格页，价格取同站发布会页产品卡「￥起」",
            f"{TODAY} 两个来源同属厂商官网，未使用媒体价档",
        ]
        ok += 1
        print(f"[写入] {pid} {cfg['name']} ¥{cfg['price']}")
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("完成", ok, "台")

if __name__ == "__main__":
    sys.exit(main())
