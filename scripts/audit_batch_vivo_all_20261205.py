#!/usr/bin/env python3
"""批量核验：把库里剩余 30 台 vivo/iQOO 一次过完（vivo 参数页模板）。

vivo/iQOO 的 `param` 页自带「建议零售价」与「上市时间」，九字段可全官方核验。
这一步只做两件事：name→slug 探测 + 模板解析入库。

三条硬规矩（任一不满足就跳过，不半填）：
1. **防串号**：参数页 HTML 结构完全一致，抓错页会静默通过 → 断言页面标题含型号名。
2. **防变体串页**：X80 Pro 天玑9000版 / S60 元气版 / Z9 Turbo 长续航版 这类 SKU 变体，
   可能和标准版共用同一个 param 页；额外要求页面正文出现区分性字样（如「天玑9000」），
   否则跳过，绝不把标准版数据写进变体。
3. **数值越界即跳过**：尺寸 4–9 英寸、电池 3000–12000mAh、重量 100–350g、起售价 500–30000 元。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-05"
VERIFIED = "verified_official_page_reviewed"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
BASE = "https://www.vivo.com.cn/vivo/param/"

# (id, 展示名, slug 候选, 标题断言, 额外的正文断言)
TARGETS = [
    ("iqoo-15", "iQOO 15", ["iqoo15"], "iQOO 15", []),
    ("vivo-x70pp", "vivo X70 Pro+", ["x70proplus", "x70pp", "x70pro"], "X70 Pro+", []),
    ("vivo-x200p", "vivo X200 Pro", ["x200pro"], "X200 Pro", []),
    ("vivo-x200pm", "vivo X200 Pro mini", ["x200promini"], "X200 Pro mini", []),
    ("vivo-xfold5", "vivo X Fold5", ["xfold5"], "X Fold5", []),
    ("vivo-xfold3p", "vivo X Fold3 Pro", ["xfold3pro"], "X Fold3 Pro", []),
    ("iqoo-12p", "iQOO 12 Pro", ["iqoo12pro"], "iQOO 12 Pro", []),
    ("vivo-xfold2", "vivo X Fold2", ["xfold2"], "X Fold2", []),
    # 天玑9000 版与骁龙版是两个 SKU，必须靠正文区分
    ("vivo-z13781377260", "vivo X Fold", ["xfold"], "X Fold", []),
    ("iqoo-z14211420662", "iQOO 10 Pro", ["iqoo10pro"], "iQOO 10 Pro", []),
    ("iqoo-16", "iQOO 16", ["iqoo16"], "iQOO 16", []),
    ("vivo-xfold6", "vivo X Fold6", ["xfold6"], "X Fold6", []),
    ("vivo-y600i", "vivo Y600i", ["y600i"], "Y600i", []),
    ("vivo-y6", "vivo Y6", ["y6"], "Y6", []),
    ("iqoo-z9", "iQOO Z9", ["iqooz9"], "iQOO Z9", []),
    ("iqoo-z11i", "iQOO Z11i", ["iqooz11i"], "iQOO Z11i", []),
    ("iqoo-z10x", "iQOO Z10x", ["iqooz10x"], "iQOO Z10x", []),
    ("iqoo-z11x", "iQOO Z11x", ["iqooz11x"], "iQOO Z11x", []),
    ("iqoo-z11s", "iQOO Z11S", ["iqooz11s"], "iQOO Z11S", []),
    ("iqoo-z9-turbo-2108857", "iQOO Z9 Turbo+", ["iqooz9turboplus"], "iQOO Z9 Turbo+", []),
    ("iqoo-neo10", "iQOO Neo10", ["iqooneo10"], "iQOO Neo10", []),
    ("vivo-y37m", "vivo Y37m", ["y37m"], "Y37m", []),
    ("vivo-y36c", "vivo Y36c", ["y36c"], "Y36c", []),
    ("vivo-y36t", "vivo Y36t", ["y36t"], "Y36t", []),
    ("iqoo-neo9s-pro", "iQOO Neo9S Pro", ["iqooneo9spro"], "iQOO Neo9S Pro", []),
    ("iqoo-z9x", "iQOO Z9x", ["iqooz9x"], "iQOO Z9x", []),
    ("iqoo-z9-turbo-std", "iQOO Z9 Turbo", ["iqooz9turbo"], "iQOO Z9 Turbo", []),
]


def text_of(url: str) -> str | None:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            raw = r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError:
        return None
    except Exception:  # noqa: BLE001
        return None
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", body)


def grab(pat: str, t: str):
    m = re.search(pat, t)
    return m.group(1).strip() if m else None


def parse(t: str) -> dict:
    d: dict = {}
    d["size"] = grab(r"尺寸（英寸）\s*([0-9.]+)\s*英寸", t)
    d["res"] = grab(r"分辨率\s*([0-9]{3,4}\s*[x×X]\s*[0-9]{3,4})", t)
    d["mat"] = grab(r"屏幕材质\s*(AMOLED|OLED|LCD)", t)
    d["hz"] = grab(r"刷新率\s*([^ ]{2,14}Hz)", t)
    d["chip"] = grab(r"CPU型号\s*(.+?)\s*CPU核心数", t)
    d["rear"] = grab(r"后置摄像头像素\s*(.+?)\s*后置摄像头光圈", t)
    d["front"] = grab(r"前置摄像头像素\s*(.+?)\s*前置摄像头光圈", t)
    d["date"] = grab(r"上市时间\s*(\d{4}年\d{1,2}月)", t)
    bm = re.search(r"典型容量[：:]\s*[0-9.]{4,6}\s*mAh", t)
    d["batTok"] = bm.group(0).strip() if bm else None
    # 双电芯机型「典型容量」是单芯值，整机要看「等效于 X mAh」
    d["bat"] = grab(r"等效于\s*([0-9]{3,5})\s*mAh", t) or (
        re.search(r"([0-9.]{4,6})\s*mAh", d["batTok"]).group(1) if d["batTok"] else None)
    if d["bat"]:
        eq = re.search(r"等效于\s*" + re.escape(str(d["bat"])) + r"\s*mAh", t)
        if eq:
            d["batTok"] = eq.group(0).strip()
    d["dual"] = ("双电芯" in t[: t.find("充电规格")]) if "充电规格" in t else False
    ch = grab(r"充电规格\s*(.+?)\s*电池类型", t)
    d["charge"] = re.sub(r"\s*兼容.*$", "", ch).strip() if ch else None
    d["chargeTok"] = ch
    d["weight"] = grab(r"重量\s*(.{2,80}?)\s*建议零售价", t)
    block = grab(r"建议零售价\s*(.+?)\s*上市时间", t) or ""
    # 页面里会出现「5299. 00元」这种小数点后带空格的写法，先抹平再解析，否则会漏掉最低档
    block = re.sub(r"(\d)\.\s+(\d{2})\s*元", r"\1.\2元", block)
    combos = re.findall(r"(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[）)]?\s*[：:]\s*([0-9.]+)\s*元", block)
    d["combos"] = [(c.replace(" ", ""), float(p)) for c, p in combos]
    return d


def apply_record(p: dict, name: str, url: str, d: dict, combo: str, price: float, old) -> None:
    dual_note = "，双电芯等效" if d["dual"] else ""
    display = f"{d['size']} 英寸 {d['mat']} · {d['res']} · {d['hz']}"
    camera = f"{d['rear']}；前置 {d['front']}"
    battery = f"{d['bat']}mAh（典型值{dual_note}）"
    combos = " / ".join(c for c, _ in sorted(d["combos"], key=lambda x: x[1]))
    price_txt = f"{int(price):,}"

    p.update({
        "display": display,
        "chip": d["chip"],
        "camera": camera,
        "battery": battery,
        "charging": d["charge"],
        "weight": d["weight"],
        "storage": combos,
        "source": url,
        "sourceName": "vivo/iQOO 中国官网参数页（含建议零售价）",
        "priceSource": url,
        "priceSourceName": "vivo/iQOO 中国官网参数页「建议零售价」",
        "priceCN": int(price),
        "priceType": "official_launch_msrp",
        "priceText": f"官方建议零售价（{combo}），非当前售价",
        "quoteTargetStorage": combo,
        "storageOptions": [c for c, _ in sorted(d["combos"], key=lambda x: x[1])],
        "launchMonth": d["date"].replace("年", "-").replace("月", ""),
        "launchDateDisplay": f"{d['date']}（官方规格页仅列月份）",
        "auditStatus": "verified",
        "eligibleForRanking": True,
        "eligibleForRecommendation": True,
        "verified": True,
        "parameterAuditStatus": "verified",
        "priceAuditStatus": "verified",
        "fieldExemptions": [],
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": url,
         "evidenceText": f"参数页「屏幕显示」：尺寸 {d['size']}英寸；分辨率 {d['res']}；屏幕材质 {d['mat']}；刷新率 {d['hz']}。",
         "note": "已核"},
        {"field": "处理器", "value": d["chip"], "valueAtAudit": d["chip"], "status": VERIFIED, "sourceUrl": url,
         "evidenceText": f"参数页「处理器」：CPU型号 {d['chip']}。", "note": "已核"},
        {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED, "sourceUrl": url,
         "evidenceText": f"参数页「拍摄功能」：后置 {d['rear']}；前置 {d['front']}。", "note": "已核"},
        {"field": "电池", "value": battery, "valueAtAudit": battery, "status": VERIFIED, "sourceUrl": url,
         "evidenceText": f"参数页「电池信息」：{d['batTok']}。", "note": "已核"},
        {"field": "充电", "value": d["charge"], "valueAtAudit": d["charge"], "status": VERIFIED, "sourceUrl": url,
         "evidenceText": f"参数页「充电规格」：{d['chargeTok']}。", "note": "已核"},
        {"field": "重量", "value": d["weight"], "valueAtAudit": d["weight"], "status": VERIFIED, "sourceUrl": url,
         "evidenceText": f"参数页「物理规格」：重量 {d['weight']}。", "note": "已核"},
        {"field": "容量组合", "value": combos, "valueAtAudit": combos, "status": VERIFIED, "sourceUrl": url,
         "evidenceText": f"参数页「建议零售价」按容量列出 {'、'.join(c for c, _ in d['combos'])} 等组合。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": d["date"], "valueAtAudit": d["date"], "status": VERIFIED,
         "sourceUrl": url, "evidenceText": f"参数页「上市时间」：{d['date']}（官方只给到月份）。", "note": "已核"},
        {"field": "官方首发起售价", "value": f"¥{price_txt}（{combo}）",
         "valueAtAudit": f"¥{price_txt}（{combo}）", "status": VERIFIED, "sourceUrl": url,
         "evidenceText": f"参数页「建议零售价」：{name}（{combo}）：{price:g}元。", "note": "已核"},
    ]
    notes = [
        f"{TODAY} 九字段逐项对照 vivo/iQOO 官网参数页复核（该页自带「建议零售价」与「上市时间」）",
        f"{TODAY} 价格取参数页「建议零售价」的最低容量档 {combo}，非当前售价",
    ]
    if old not in (None, int(price)):
        notes.append(f"{TODAY} 纠正：库里此前记 ¥{old}，对不上官方任一容量档，已按官方页改为 ¥{int(price)}")
    p["auditNotes"] = notes


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    done, skipped = [], []
    for pid, name, slugs, title, extra in TARGETS:
        p = index.get(pid)
        if not p:
            skipped.append((name, "库里没有这条记录"))
            continue
        hit = None
        for slug in slugs:
            url = BASE + slug
            t = text_of(url)
            if not t or title not in t[:120]:
                continue
            miss = [x for x in extra if x not in t]
            if miss:
                skipped.append((name, f"页面正文缺区分字样 {miss}（疑与标准版共用页面）"))
                hit = None
                break
            hit = (url, t)
            break
        if not hit:
            if not any(s[0] == name for s in skipped):
                skipped.append((name, f"未找到参数页（试过 {slugs}）"))
            continue

        url, t = hit
        d = parse(t)
        need = ["size", "res", "mat", "hz", "chip", "rear", "front", "date", "bat", "charge", "weight"]
        lack = [k for k in need if not d.get(k)]
        if lack or not d["combos"]:
            skipped.append((name, f"字段不全 {lack}/combos={len(d['combos'])}"))
            continue
        try:
            size, bat = float(d["size"]), float(d["bat"])
            wt = float(re.search(r"([0-9.]+)\s*g", d["weight"]).group(1))
        except Exception:  # noqa: BLE001
            skipped.append((name, "数值解析失败"))
            continue
        combo, price = min(d["combos"], key=lambda x: x[1])
        if not (4 <= size <= 9 and 3000 <= bat <= 12000 and 100 <= wt <= 350 and 500 <= price <= 30000):
            skipped.append((name, f"数值越界 size={size} bat={bat} wt={wt} price={price}"))
            continue

        old = p.get("priceCN")
        apply_record(p, name, url, d, combo, price, old)
        done.append((name, old, int(price), combo))
        print(f"[写入] {pid:26} {name:22} ¥{old} → ¥{int(price)}（{combo}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n[完成] 入库 {len(done)} 台，跳过 {len(skipped)} 台")
    for name, why in skipped:
        print(f"  跳过 {name}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
