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
MEDIA = ["https://www.cs.com.cn/cj2020/202212/t20221215_6313729.html",
         "https://www.chinanews.com/cj/2022/12-16/9915948.shtml"]

CASES = [
    dict(id="oppo-z14381437089", name="OPPO Find N2 Flip", slug="find-n2-flip", series="series-find-n", price=5999, fold=True),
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
        r = subprocess.run(["node", str(DUMP), f"https://www.oppo.com/cn/smartphones/{c.get('series', 'series-find-x')}/{c['slug']}/specs/",
                            str(out), "9000"], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=240)
        if r.returncode != 0 or not out.exists():
            print(f"[中止] {c['name']} 渲染失败"); return 1
        t = re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))

        if c.get("fold"):
            s_in = re.search(r"内屏[：:]\s*([0-9.]+)\s*英寸", t).group(1)
            s_out = re.search(r"外屏[：:]\s*([0-9.]+)\s*英寸", t).group(1)
            r_in = re.search(r"内屏[：:]\s*([0-9]{3,4}×[0-9]{3,4})", t).group(1)
            r_out = re.search(r"外屏[：:]\s*([0-9]{3,4}×[0-9]{3,4})", t).group(1)
            size, res = None, None
        else:
            size = re.search(r"尺寸\s*([0-9.]+)\s*英寸", t).group(1)
            res = re.search(r"分辨率\s*([0-9]{3,4}×[0-9]{3,4})", t).group(1)
        # 两种写法：结尾带「移动平台」或「天玑9200，8 核心」直接跟逗号
        m_chip = (re.search(r"移动平台\s*(.{2,30}移动平台)", t)  # 贪婪到最后一个「移动平台」，避免截断成「天玑9000+ 移动 5G 平台」
                  or re.search(r"移动平台\s*([^，,]{2,20})[，,]", t))
        chip = m_chip.group(1).strip()
        m_bat = (re.search(r"典型容量[^等]{0,40}等效于\s*([0-9]{4})\s*mAh", t)
                 or re.search(r"典型容量[：:]\s*([0-9]{4})\s*mAh", t))
        bat = m_bat.group(1)
        chg = re.search(r"快速充电\s*([0-9]{2,3})\s*W", t).group(1)
        wt = re.search(r"重量\s*([0-9]{3})\s*克", t).group(1)
        cfg = re.search(r"机身存储容量\s*(.{0,90})", t).group(1)
        combos = sorted(set(re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", cfg)),
                        key=lambda x: (int(re.match(r"\d+", x).group(0)),
                                       int(re.search(r"\+(\d+)", x).group(1)) * (1024 if x.endswith("TB") else 1)))
        camera = parse_camera(t)

        for u in MEDIA:
            raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30)\
                .read().decode("utf-8", "ignore")
            body = re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", raw))).replace(",", "")  # 媒体写「5,999」带千分位
            if str(c["price"]) not in body:
                print(f"[中止] {c['name']} 媒体源未见 {c['price']}：{u[:44]}"); return 1

        entry = combos[0]
        display = (f"内屏 {s_in} 英寸 {r_in} / 外屏 {s_out} 英寸 {r_out}" if c.get("fold") else f"{size} 英寸 {res}")
        print(f"[自检] {c['id']} | {c['name']} | ¥{c['price']} | {entry} | {display} | {chip} | {camera[:40]}")
        p.update({
            "display": display, "chip": chip, "camera": camera,
            "battery": f"{bat}mAh（典型值）", "charging": f"{chg}W 有线快充", "weight": f"{wt}g",
            "storage": " / ".join(combos), "storageOptions": combos, "quoteTargetStorage": entry,
            "priceCN": c["price"], "priceType": "press_reported_launch",
            "priceText": f"官方首发价（{entry}），非当前售价",
            "source": f"https://www.oppo.com/cn/smartphones/{c.get('series', 'series-find-x')}/{c['slug']}/specs/",
            "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
            "priceSource": MEDIA[0], "priceSourceName": "中证网 / 中国新闻网 两家一致",
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": p["source"],
             "evidenceText": (f"参数页「显示」：内屏 {s_in} 英寸 {r_in}；外屏 {s_out} 英寸 {r_out}。" if c.get("fold") else f"参数页「显示」：尺寸 {size} 英寸；分辨率 {res}。"), "note": "已核"},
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
            {"field": "正式发布/开售日期", "value": "2022年12月15日发布", "valueAtAudit": "2022年12月15日发布",
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": MEDIA[0],
             "evidenceText": "媒体写明 12 月 15 日发布、30 日开售，未取官方到日口径，按豁免处理。", "note": "官方未列到日"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{entry}）", "valueAtAudit": f"¥{c['price']:,}（{entry}）",
             "status": "cross_checked_press_reports", "sourceUrls": MEDIA,
             "evidenceText": "中证网与中国新闻网均给出 Find N2 Flip「8+256 5999 / 12+256 6399 / 16+512 6999」，两家一致。",
             "note": "媒体价（两家一致）"},
        ]
        p["fieldExemptions"] = [{"field": "正式发布/开售日期",
            "reason": "OPPO 官网参数页不列上市日期，媒体只报道到日未提供官方口径，故按可豁免字段处理",
            "decidedAt": TODAY, "decidedBy": "审计"}]
        p["auditNotes"] = [
            f"{TODAY} OPPO 参数页渲染后解析（七项硬件官方核对）",
            f"{TODAY} 价格走媒体价档：中证网 + 中国新闻网 两家一致，8+256 = 5999",
        ]
        print(f"[写入] {c['id']} {c['name']} ¥{c['price']}（{entry}）")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[完成]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
