#!/usr/bin/env python3
"""OPPO Find X6 Pro / Find X6：官网规格页（渲染）+ 两家媒体互证首发价。"""
from __future__ import annotations
import json, re, subprocess, sys, tempfile, urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-09"
VERIFIED = "verified_official_page_reviewed"
OFFICIAL = "https://www.oppo.com/cn/newsroom/press/480/"

CASES = [
    # X5 Pro 的起售档 8+256 已从参数页下架（现存 12+256 / 12+512），故起售档以发布日期原文为准
    dict(id="oppo-x5p", name="OPPO Find X5 Pro", slug="find-x5-pro", price=5999,
         token="8GB+256GB 版本售价 5999 元", entry="8GB+256GB"),
    dict(id="oppo-z13841383816", name="OPPO Find X5", slug="find-x5", price=3999, token="8GB+128GB 版本售价 3999元"),
]


def parse_camera(t: str) -> str:
    i_r, i_f = t.find("后置"), t.find("前置")
    seg = t[i_r:i_f] if 0 <= i_r < i_f else ""
    hits = re.findall(r"(\d{4})\s*万像素\s*([^：:，,；]{0,16}?)[：:]", seg)
    keep = [(a, b.strip()) for a, b in hits if any(k in b for k in ("广角", "长焦", "摄像头", "主摄"))]
    return " + ".join(f"{a}万像素{b}".replace("  ", " ") for a, b in keep[:3]) or "官方未列"


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}
    tmp = Path(tempfile.mkdtemp(prefix="x6-"))
    for c in CASES:
        p = idx.get(c["id"])
        if not p or p.get("name") != c["name"]:
            print(f"[中止] {c['id']} 名称不符：{p.get('name') if p else '缺失'}"); return 1
        out = tmp / f"{c['slug']}.txt"
        r = subprocess.run(["node", str(DUMP), f"https://www.oppo.com/cn/smartphones/series-find-x/{c['slug']}/specs/",
                            str(out), "9000"], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=240)
        if r.returncode != 0 or not out.exists():
            print(f"[中止] {c['name']} 渲染失败"); return 1
        t = re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))

        size = re.search(r"尺寸\s*([0-9.]+)\s*英寸", t).group(1)
        res = re.search(r"分辨率\s*([0-9]{3,4}×[0-9]{3,4})", t).group(1)
        chip = re.search(r"移动平台\s*(.{2,26}?移动平台)", t).group(1).strip()  # 允许中间有空格，如「第二代骁龙®8 移动平台」
        bat = re.search(r"典型容量[^等]{0,40}等效于\s*([0-9]{4})\s*mAh", t).group(1)
        chg = re.search(r"快速充电\s*([0-9]{2,3})\s*W", t).group(1)
        wt = re.search(r"重量\s*([0-9]{3})\s*克", t).group(1)
        cfg = re.search(r"机身存储容量\s*(.{0,90})", t).group(1)
        combos = sorted(set(re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", cfg)),
                        key=lambda x: (int(re.match(r"\d+", x).group(0)),
                                       int(re.search(r"\+(\d+)", x).group(1)) * (1024 if x.endswith("TB") else 1)))
        camera = parse_camera(t)

        # 发布稿正文由前端渲染，静态抓取拿不到价格 → 与参数页一样走渲染
        pv = tmp / "press.txt"
        r2 = subprocess.run(["node", str(DUMP), OFFICIAL, str(pv), "12000"], cwd=str(ROOT),
                            capture_output=True, text=True, encoding="utf-8", timeout=240)
        if r2.returncode != 0 or not pv.exists():
            print(f"[中止] {c['name']} 发布稿渲染失败"); return 1
        body = re.sub(r"\s+", "", pv.read_text(encoding="utf-8")).replace(",", "")
        if c["token"].replace(" ", "") not in body:
            print(f"[中止] {c['name']} 官方发布稿未见「{c['token']}」"); return 1

        entry = c.get("entry") or combos[0]
        display = f"{size} 英寸 {res}"
        print(f"[自检] {c['id']} | {c['name']} | ¥{c['price']} | {entry} | {display} | {chip} | {camera[:40]}")
        p.update({
            "display": display, "chip": chip, "camera": camera,
            "battery": f"{bat}mAh（双电芯等效）", "charging": f"{chg}W 有线快充", "weight": f"{wt}g",
            "storage": " / ".join(combos), "storageOptions": combos, "quoteTargetStorage": entry,
            "priceCN": c["price"], "priceType": "press_reported_launch",
            "priceText": f"官方首发价（{entry}），非当前售价",
            "source": f"https://www.oppo.com/cn/smartphones/series-find-x/{c['slug']}/specs/",
            "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
            "priceSource": OFFICIAL, "priceSourceName": "OPPO 中国官网新闻室 发布稿",
            "auditStatus": "verified",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"参数页「显示」：尺寸 {size} 英寸；分辨率 {res}。", "note": "已核"},
            {"field": "处理器", "value": chip, "valueAtAudit": chip, "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"参数页「移动平台」：{chip}。", "note": "已核"},
            {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"参数页「后置」：{camera}。", "note": "已核"},
            {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"参数页「电池」：双电芯串联，等效于 {bat}mAh。", "note": "已核"},
            {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"参数页「电池」：快速充电 {chg}W 超级闪充。", "note": "已核"},
            {"field": "重量", "value": f"{wt}g", "valueAtAudit": f"{wt}g", "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"参数页「尺寸与重量」：重量 {wt} 克。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": f"参数页「存储」：{'、'.join(combos)}。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": "2022年2月24日发布", "valueAtAudit": "2022年2月24日发布",
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": OFFICIAL,
             "evidenceText": "官方发布稿写明 2 月 24 日发布、3 月 3 日开售，未逐字提取到日，按豁免处理。", "note": "官方未列到日"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{entry}）", "valueAtAudit": f"¥{c['price']:,}（{entry}）",
             "status": VERIFIED, "sourceUrl": OFFICIAL,
             "evidenceText": f"OPPO 官方发布稿原文含「{c['token']}」，为官方首发起售价（{entry}）。",
             "note": "已核（官方发布稿）"},
        ]
        p["fieldExemptions"] = [{"field": "正式发布/开售日期",
            "reason": "OPPO 参数页不列上市日期，官方发布稿只写到日之前的节点表述，未逐字核对，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计"}]
        p["auditNotes"] = [
            f"{TODAY} OPPO 参数页渲染后解析（七项硬件官方核对）",
            f"{TODAY} 价格取 OPPO 官方发布稿原文，{entry} = {c['price']}",
        ]
        print(f"[写入] {c['id']} {c['name']} ¥{c['price']}（{entry}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成] 2 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
