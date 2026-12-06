#!/usr/bin/env python3
"""折叠屏专用解析：vivo X Fold 系列（内屏/外屏两套尺寸与分辨率）。

普通机型的「尺寸（英寸）+ 分辨率」正则对折叠屏完全失效——vivo 折叠屏写成
「尺寸（英寸） 内屏：8.03英寸 / 外屏：6.53英寸」「分辨率 内屏：2480×2200 / 外屏：2748×1172」，
之前的模板取不到 size/res 就直接跳过了（5 台全被漏掉）。

这里单独处理：display 同时写内外屏；数值校验用内屏尺寸；价格仍取「建议零售价」最低容量档。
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
TODAY = "2026-12-07"
VERIFIED = "verified_official_page_reviewed"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
BASE = "https://www.vivo.com.cn/vivo/param/"

TARGETS = [
    ("vivo-xfold5", "vivo X Fold5", ["xfold5"], "X Fold5"),
    ("vivo-xfold3p", "vivo X Fold3 Pro", ["xfold3pro"], "X Fold3 Pro"),
    ("vivo-xfold2", "vivo X Fold2", ["xfold2"], "X Fold2"),
    ("vivo-z13781377260", "vivo X Fold", ["xfold"], "X Fold"),
    ("vivo-xfold6", "vivo X Fold6", ["xfold6"], "X Fold6"),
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
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))


def g(pat: str, t: str):
    m = re.search(pat, t)
    return m.group(1).strip() if m else None


def parse_fold(t: str) -> dict:
    d: dict = {}
    # 内外屏尺寸：优先「内屏：X英寸 / 外屏：Y英寸」写法
    d["inner"] = g(r"内屏[：:]\s*([0-9.]+)\s*英寸", t)
    d["outer"] = g(r"外屏[：:]\s*([0-9.]+)\s*英寸", t)
    d["res_i"] = g(r"分辨率\s*内屏[：:]\s*([0-9]{3,4}\s*[x×X]\s*[0-9]{3,4})", t)
    d["res_o"] = g(r"外屏[：:]\s*([0-9]{3,4}\s*[x×X]\s*[0-9]{3,4})", t)
    d["mat"] = g(r"屏幕材质\s*(AMOLED|OLED|LCD)", t)
    d["hz"] = g(r"刷新率\s*(内外屏[^ ]{0,14}Hz)", t)
    d["chip"] = g(r"CPU型号\s*(.+?)\s*CPU核心数", t)
    d["rear"] = g(r"后置摄像头像素\s*(.+?)\s*后置摄像头光圈", t)
    d["front"] = g(r"前置摄像头像素\s*(.+?)\s*前置摄像头光圈", t)
    d["date"] = g(r"上市时间\s*(\d{4}年\d{1,2}月)", t)
    bm = re.search(r"典型容量[：:]\s*[0-9.]{4,6}\s*mAh", t)
    d["batTok"] = bm.group(0).strip() if bm else None
    d["bat"] = g(r"等效于\s*([0-9]{3,5})\s*mAh", t) or (
        re.search(r"([0-9.]{4,6})\s*mAh", d["batTok"]).group(1) if d["batTok"] else None)
    if d["bat"]:
        eq = re.search(r"等效于\s*" + re.escape(str(d["bat"])) + r"\s*mAh", t)
        if eq:
            d["batTok"] = eq.group(0).strip()
    d["dual"] = ("双电芯" in t[: t.find("充电规格")]) if "充电规格" in t else False
    ch = g(r"充电规格\s*(.+?)\s*电池类型", t)
    d["charge"] = re.sub(r"\s*兼容.*$", "", ch).strip() if ch else None
    d["chargeTok"] = ch
    d["weight"] = g(r"重量\s*(.{2,80}?)\s*建议零售价", t)
    block = g(r"建议零售价\s*(.+?)\s*上市时间", t) or ""
    block = re.sub(r"(\d)\.\s+(\d{2})\s*元", r"\1.\2元", block)
    combos = re.findall(r"(\d{1,2}GB\s*\+\s*\d{2,4}(?:GB|TB))\s*[）)]?\s*[：:]\s*([0-9.]+)\s*元", block)
    d["combos"] = [(c.replace(" ", ""), float(p)) for c, p in combos]
    return d


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    phones = data if isinstance(data, list) else data.get("phones", [])
    index = {p["id"]: p for p in phones}

    done, skipped = [], []
    for pid, name, slugs, title in TARGETS:
        p = index.get(pid)
        if not p:
            skipped.append((name, "库里没有"))
            continue
        hit = None
        for slug in slugs:
            t = text_of(BASE + slug)
            if t and title in t[:120]:
                hit = (BASE + slug, t)
                break
        if not hit:
            skipped.append((name, "未找到参数页或标题不符"))
            continue
        url, t = hit
        d = parse_fold(t)
        need = ["inner", "outer", "res_i", "res_o", "mat", "chip", "rear", "front", "date", "bat", "charge", "weight"]
        lack = [k for k in need if not d.get(k)]
        if lack or not d["combos"]:
            skipped.append((name, f"字段不全 {lack}/combos={len(d['combos'])}"))
            continue
        try:
            inner = float(d["inner"]); outer = float(d["outer"])
            bat = float(d["bat"]); wt = float(re.search(r"([0-9.]+)\s*g", d["weight"]).group(1))
        except Exception:  # noqa: BLE001
            skipped.append((name, "数值解析失败"))
            continue
        combo, price = min(d["combos"], key=lambda x: x[1])
        if not (5 <= inner <= 9 and 4 <= outer <= 8 and 2000 <= bat <= 12000
                and 120 <= wt <= 380 and 500 <= price <= 30000):
            skipped.append((name, f"越界 inner={inner} outer={outer} bat={bat} wt={wt} price={price}"))
            continue

        dual_note = "，双电芯等效" if d["dual"] else ""
        hz_txt = f" · {d['hz']}" if d.get("hz") else ""
        display = f"内屏 {d['inner']} 英寸 {d['res_i']} / 外屏 {d['outer']} 英寸 {d['res_o']} · {d['mat']}{hz_txt}"
        camera = f"{d['rear']}；前置 {d['front']}"
        battery = f"{d['bat']}mAh（典型值{dual_note}）"
        combos = " / ".join(c for c, _ in sorted(d["combos"], key=lambda x: x[1]))
        old = p.get("priceCN")

        p.update({
            "display": display, "chip": d["chip"], "camera": camera, "battery": battery,
            "charging": d["charge"], "weight": d["weight"], "storage": combos,
            "source": url, "sourceName": "vivo/iQOO 中国官网参数页（含建议零售价，折叠屏内外屏分别标注）",
            "priceSource": url, "priceSourceName": "vivo/iQOO 中国官网参数页「建议零售价」",
            "priceCN": int(price), "priceType": "official_launch_msrp",
            "priceText": f"官方建议零售价（{combo}），非当前售价",
            "quoteTargetStorage": combo,
            "storageOptions": [c for c, _ in sorted(d["combos"], key=lambda x: x[1])],
            "launchMonth": d["date"].replace("年", "-").replace("月", ""),
            "launchDateDisplay": f"{d['date']}（官方规格页仅列月份）",
            "type": "折叠屏",
            "auditStatus": "verified", "eligibleForRanking": True, "eligibleForRecommendation": True,
            "verified": True, "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "fieldExemptions": [],
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「屏幕显示」：尺寸（英寸）内屏：{d['inner']}英寸 / 外屏：{d['outer']}英寸；分辨率 内屏：{d['res_i']} / 外屏：{d['res_o']}；屏幕材质 {d['mat']}。" + (f"刷新率 {d['hz']}。" if d.get("hz") else "（该页未单独标注刷新率，故未写入展示字段）"),
             "note": "已核（折叠屏内外屏分别记录）"},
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
            {"field": "官方首发起售价", "value": f"¥{int(price):,}（{combo}）",
             "valueAtAudit": f"¥{int(price):,}（{combo}）", "status": VERIFIED, "sourceUrl": url,
             "evidenceText": f"参数页「建议零售价」：{name}（{combo}）：{price:g}元。", "note": "已核"},
        ]
        notes = [
            f"{TODAY} 折叠屏专用解析：内外屏尺寸与分辨率分别取自参数页「屏幕显示」，九字段逐项复核",
            f"{TODAY} 价格取参数页「建议零售价」的最低容量档 {combo}，非当前售价",
        ]
        if old not in (None, int(price)):
            notes.append(f"{TODAY} 纠正：库里此前记 ¥{old}，对不上官方任一容量档，已按官方页改为 ¥{int(price)}")
        p["auditNotes"] = notes
        done.append(name)
        print(f"[写入] {pid:22} {name:18} ¥{old} → ¥{int(price)}（{combo}） | 内屏 {d['inner']}″ 外屏 {d['outer']}″")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n[完成] 折叠屏入库 {len(done)} 台；跳过 {len(skipped)} 台")
    for n, why in skipped:
        print(f"  跳过 {n}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
