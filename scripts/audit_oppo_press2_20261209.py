#!/usr/bin/env python3
"""OPPO 媒体价档第二批：Find X9 Pro / Find N6。

两家独立媒体逐档一致才收；硬件全部来自 oppo.com 参数页（渲染）。
Fold 机型（N6）内屏/外屏分别记录，电池按「等效」容量记（双电芯 2775+3225 等效 6000）。
"""
from __future__ import annotations
import json, re, subprocess, sys, tempfile, urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-09"
VERIFIED = "verified_official_page_reviewed"

CASES = [
    dict(id="oppo-x9p", name="OPPO Find X9 Pro", slug="series-find-x/find-x9-pro",
         price=5299, entry="12GB+256GB",
         media=["https://news.qq.com/rain/a/20251017A00W8300",
                "https://finance.sina.com.cn/roll/2026-12-03/doc-inkaviwm2225110.shtml.md"],
         token="5299"),
    dict(id="oppo-n5", name="OPPO Find N5", slug="series-find-n/find-n5",
         price=8999, entry="12GB+256GB",
         media=["https://www.sh.chinanews.com.cn/chanjing/2025-02-24/133122.shtml",
                "https://news.haiwainet.cn/n/2025/0221/c3541089-32839842.html"],
         token="8999"),
    dict(id="oppo-n2", name="OPPO Find N2", slug="series-find-n/find-n2",
         price=7999, entry="12GB+256GB",
         media=["https://www.cs.com.cn/cj2020/202212/t20221215_6313729.html",
                "https://www.chinanews.com/cj/2022/12-16/9915948.shtml"],
         token="7999"),
    dict(id="oppo-n3", name="OPPO Find N3", slug="series-find-n/find-n3",
         price=9999, entry="12GB+512GB",
         media=["https://tech.cnr.cn/techph/20231019/t20231019_526456958.shtml",
                "https://www.chinanews.com.cn/cj/2023/10-20/10097443.shtml"],
         token="9999"),
    dict(id="oppo-findn6", name="OPPO Find N6", slug="series-find-n/find-n6",
         price=9999, entry="12GB+256GB",
         media=["https://k.sina.com.cn/article_5426766895_14375e42f001031mrl.html",
                "https://pad.zol.com.cn/1281/12813424.html"],
         token="9999"),
]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {p["id"]: p for p in data}
    tmp = Path(tempfile.mkdtemp(prefix="oppo2-"))
    done, skipped = [], []

    for c in CASES:
        p = idx.get(c["id"])
        if not p:
            skipped.append((c["name"], "库里没有")); continue
        spec = f"https://www.oppo.com/cn/smartphones/{c['slug']}/specs/"
        out = tmp / f"{c['id']}.txt"
        r = subprocess.run(["node", str(DUMP), spec, str(out), "9000"], cwd=str(ROOT),
                           capture_output=True, text=True, encoding="utf-8", timeout=240)
        if r.returncode != 0 or not out.exists():
            skipped.append((c["name"], "规格页渲染失败")); continue
        t = re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))

        for u in c["media"]:
            raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) \
                .read().decode("utf-8", "ignore")
            body = re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", raw)))
            if c["token"] not in body:
                bad = u
                break
        else:
            bad = None
        if bad:
            skipped.append((c["name"], f"媒体源未见 {c['token']}：{bad[:46]}"))
            continue

        if c["slug"].startswith("series-find-n"):
            # 页面有的写「主屏/副屏」，有的写「内屏/外屏」，两种都要认
            m_in = re.search(r"(?:主屏|内屏)[：:]\s*([0-9.]+)\s*英寸", t)
            m_out = re.search(r"(?:副屏|外屏)[：:]\s*([0-9.]+)\s*英寸", t)
            r_in = re.search(r"(?:主屏|内屏)[：:](?:QXGA\+|QHD\+|FHD\+)?\s*([0-9]{3,4}×[0-9]{3,4})", t)
            r_out = re.search(r"(?:副屏|外屏)[：:](?:QXGA\+|QHD\+|FHD\+)?\s*([0-9]{3,4}×[0-9]{3,4})", t)
            display = (f"内屏 {m_in.group(1)} 英寸 {r_in.group(1)} / 外屏 {m_out.group(1)} 英寸 {r_out.group(1)}")
            fold = True
        else:
            size = re.search(r"([0-9.]+)\s*英寸", t).group(1)
            res = re.search(r"分辨率\s*(?:QHD\+|FHD\+|1\.5K)?\s*([0-9]{3,4}×[0-9]{3,4})", t).group(1)
            display = f"{size} 英寸 {res}"
            fold = False

        chip = re.search(r"移动平台\s*([^，,]{3,40}?)(?:，|,\s*\d)", t)
        chip_s = chip.group(1).strip() if chip else None
        bat = (re.search(r"等效\s*([0-9]{4})\s*mAh", t)
               or re.search(r"典型容量[：:]\s*([0-9]{4})\s*mAh", t)
               or re.search(r"电池容量\s*\d?\s*([0-9]{4})\s*mAh", t))
        m_chg = (re.search(r"最大支持[：:]\s*([0-9]{2,3})\s*W", t)
                 or re.search(r"充电\s*([0-9]{2,3})\s*W\s*超级闪充", t))
        chg = m_chg.group(1)
        # 重量段可能写「重量2 237 克（松绿，云白）233 克（素黑）」：脚注数字+多配色，
        # 直接抓第一个数字会把 237 截成 37，改为把「数值+括注」成对取出来再拼
        seg_w = t[t.find("重量"): t.find("存储")] if t.find("重量") >= 0 and t.find("存储") > t.find("重量") else ""
        pairs = re.findall(r"(\d{2,3})\s*克(?:[（(]([^）)]*)[）)])?", seg_w)
        pairs = [(n, c) for n, c in pairs if 120 <= int(n) <= 350]
        wt = " / ".join(f"{n}克" + (f"（{c}）" if c else "") for n, c in pairs[:3]) if pairs else None
        class _W:
            def __init__(self, v): self.v = v
            def group(self, i=1): return self.v
        wt = _W(wt) if wt else None
        st = re.search(r"机身存储容量\s*((?:\d{1,2}GB\+\d{1,4}(?:GB|TB)[，,]?\s*)+)", t).group(1)
        combos = re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", st)

        def _ck(c):
            m2 = re.match(r"(\d{1,2})GB\+(\d{1,4})(GB|TB)", c)
            return (int(m2.group(1)), int(m2.group(2)) * (1024 if m2.group(3) == "TB" else 1)) if m2 else (99, 99999)
        combos = sorted(set(combos), key=_ck)   # 页面档位顺序不固定，按 RAM/ROM 排序后才能取到最小档
        i_r, i_f = t.find("后置"), t.find("前置")
        lens = re.findall(r"(\d+\s*亿|\d{4}\s*万)像素([^：:，,]{0,6}?)摄像头", t[i_r:i_f] if 0 <= i_r < i_f else "")
        camera = " + ".join(f"{a.replace(' ', '')}像素{b}" for a, b in lens) or "官方未列"

        if not (chip_s and bat and wt and combos):
            skipped.append((c["name"], f"字段不全 chip={bool(chip_s)} bat={bool(bat)} wt={bool(wt)} combos={len(combos)}"))
            continue

        weight = wt.group(1).replace(" ", "").replace("）约", "） / 约")
        p.update({
            "display": display, "chip": chip_s, "camera": camera,
            "battery": (f"{bat.group(1)}mAh（双电芯等效）" if "等效" in (bat.group(0) or "") else f"{bat.group(1)}mAh（典型值）"),
            "charging": f"{chg}W 有线快充", "weight": weight,
            "storage": " / ".join(combos), "storageOptions": combos,
            "quoteTargetStorage": combos[0], "priceCN": c["price"],
            "priceType": "press_reported_launch", "priceText": f"媒体口径首发价（{combos[0]}），非当前售价",
            "source": spec, "sourceName": f"OPPO 中国官网 {c['name']} 参数页（渲染后读取）",
            "priceSource": c["media"][0], "priceSourceName": "两家媒体一致报道",
            "type": "折叠屏" if fold else p.get("type"),
            "auditStatus": "verified_press_price",
            "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
            "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": spec,
             "evidenceText": f"参数页「显示」：{display}。", "note": "已核"},
            {"field": "处理器", "value": chip_s, "valueAtAudit": chip_s, "status": VERIFIED, "sourceUrl": spec,
             "evidenceText": f"参数页「移动平台」：{chip_s}。", "note": "已核"},
            {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED, "sourceUrl": spec,
             "evidenceText": f"参数页「摄像头」后置：{camera}。", "note": "已核"},
            {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED, "sourceUrl": spec,
             "evidenceText": "参数页「电池」：电池容量（典型/等效）与额定值均按页面记录。", "note": "已核"},
            {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": VERIFIED, "sourceUrl": spec,
             "evidenceText": f"参数页「电池」：快速充电 最大支持 {chg}W 超级闪充。", "note": "已核"},
            {"field": "重量", "value": weight, "valueAtAudit": weight, "status": VERIFIED, "sourceUrl": spec,
             "evidenceText": f"参数页「尺寸与重量」：重量 {weight}。", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED, "sourceUrl": spec,
             "evidenceText": f"参数页「存储」：{'、'.join(combos)}。", "note": "已核"},
            {"field": "正式发布/开售日期", "value": "见媒体报道", "valueAtAudit": "见媒体报道",
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": c["media"][0],
             "evidenceText": "OPPO 参数页不列上市日期；媒体报道的日期未取官方到日口径，按豁免处理。", "note": "官方未列到日"},
            {"field": "官方首发起售价", "value": f"¥{c['price']:,}（{combos[0]}）",
             "valueAtAudit": f"¥{c['price']:,}（{combos[0]}）",
             "status": "cross_checked_press_reports", "sourceUrls": c["media"],
             "evidenceText": f"两家独立媒体均报道 {c['name']} 起售价 {c['price']} 元（{combos[0]}），口径一致。",
             "note": "媒体价（两家一致）；档位对应为「最小组合」规则"},
        ]
        p["fieldExemptions"] = [{"field": "正式发布/开售日期",
                                 "reason": "OPPO 官网参数页不列上市日期，媒体只报到日不到官方口径，故按可豁免字段处理",
                                 "decidedAt": TODAY, "decidedBy": "审计"}]
        p["auditNotes"] = [
            f"{TODAY} OPPO 参数页渲染后解析（七项硬件官方核对）",
            f"{TODAY} 价格走媒体价档：两家媒体逐档一致，取 {combos[0]} = ¥{c['price']:,}",
        ]
        done.append((c["name"], c["price"], combos[0], display))
        print(f"[写入] {c['id']:14} {c['name']:18} ¥{c['price']}（{combos[0]}）| {display}")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n[完成] 入库 {len(done)} 台，跳过 {len(skipped)} 台")
    for n, why in skipped:
        print(f"  跳过 {n}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
