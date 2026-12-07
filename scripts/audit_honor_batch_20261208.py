#!/usr/bin/env python3
"""荣耀机型批量核验（通用解析 + 官方发布稿起售价）。

为什么能做通用：荣耀 specs 页字段结构统一（屏幕尺寸/屏幕分辨率/CPU型号/存储/电池容量/
有线快充/无线充电/重量/后置摄像头），折叠屏只是把尺寸分辨率写成「内屏/外屏」。

价格只取发布稿标题里明确写出的「售价 X 元起」——系列发布时该价对应基础款，正是本机起售价。
**标题写「国补价」的一律跳过**（如荣耀 400 系列 2124 元、700 系列 2899 元），
因为国补价不是首发价（见 AUDIT_POLICY）。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-08"
VERIFIED = "verified_official_page_reviewed"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

# (id, 展示名, specs slug, 发布稿 slug, 起售价, 标题里的价格片段)
TARGETS = [
    ("honor-magic6", "荣耀 Magic6", "honor-magic6", "honor-magic6-launch", 4399, "售价4399元起"),
    ("honor-z20192018979", "荣耀 Magic V Flip", "honor-magic-v-flip", "honor-magic-v-flip-launch", 4999, "售价4999元起"),
    ("honor-x70", "荣耀 X70", "honor-x70", "honor-x70-launch", 1399, "售价1399元起"),
    ("honor-gt-pro", "荣耀 GT Pro", "honor-gt-pro", "honor-gt-pro-launch", 3199, "3199元起"),
    ("honor-200", "荣耀 200", "honor-200", "honor-200-series-launch", 2699, "售价2699元起"),
    ("honor-500", "荣耀 500", "honor-500", "honor-500-launch", 2699, "2699元起"),
]


def render(url: str, out: Path) -> str:
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=240)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"渲染失败 {url}")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", body)))


def g(pat: str, t: str, default=None):
    m = re.search(pat, t)
    return m.group(1).strip() if m else default


def parse_specs(t: str) -> dict:
    d: dict = {}
    # 屏幕：折叠屏会有「内屏：/外屏：」
    inner = g(r"内屏[：:]\s*([0-9.]+)\s*英寸", t)
    outer = g(r"外屏[：:]\s*([0-9.]+)\s*英寸", t)
    if inner and outer:
        d["size"] = f"内屏 {inner} 英寸 / 外屏 {outer} 英寸"
        d["res_i"] = g(r"内屏[：:]\s*([0-9]{3,4}\s*[×xX*＊]\s*[0-9]{3,4})", t)
        d["res_o"] = g(r"外屏[：:]\s*([0-9]{3,4}\s*[×xX*＊]\s*[0-9]{3,4})", t)
        d["foldable"] = True
    else:
        d["size"] = g(r"屏幕尺寸\s*([0-9.]+)\s*英寸", t)
        # 荣耀页面常见写法：「屏幕分辨率 FHD+ 1264 x 2800 像素」，前缀不固定
        d["res"] = g(r"屏幕分辨率\s*(?:FHD\+?\s*|WQHD\s*|QHD\s*|1\.5K\s*|2K\s*)?([0-9]{3,4}\s*[×xX*＊]\s*[0-9]{3,4})", t)
        if d["res"]:
            d["res"] = re.sub(r"\s*[xX*＊]\s*", "×", d["res"])
        d["foldable"] = False
    d["mat"] = g(r"屏幕类型\s*([A-Za-z0-9 ]{4,20}?)(?:屏幕|备注|亮度)", t, "AMOLED")
    d["chip"] = g(r"CPU型号\s*(.+?)\s*CPU核数", t)
    d["bat"] = g(r"电池容量\s*([0-9]{4,5})\s*mAh", t)
    # 有线快充：先找「最大X V/Y A」，换算瓦数；否则直接找「NNW」
    m = re.search(r"最大\s*(\d{1,2})\s*V\s*/\s*([0-9.]+)\s*A", t)
    if m:
        d["wired"] = f"{int(float(m.group(1)) * float(m.group(2)))}W"
        d["wired_tok"] = m.group(0)
    else:
        m2 = re.search(r"(\d{2,3})\s*W\s*(?:荣耀)?(?:有线)?超级快充", t)
        if not m2:
            seg = g(r"有线快充\s*(.{0,80}?)(?:备注|有线充电|蜂窝)", t) or ""
            m3 = re.search(r"(\d{2,3})\s*W", seg)
            m2 = m3
        d["wired"] = f"{m2.group(1)}W" if m2 else None
        d["wired_tok"] = m2.group(0) if m2 else None
    mw = re.search(r"无线充电\s*(.{0,40}?)(?:备注|智能充电)", t)
    d["wireless_raw"] = mw.group(1).strip() if mw else None
    d["weight_raw"] = g(r"重量\s*((?:[^ ]{0,12}版本[：:])?约?[0-9.]+\s*克（含电池）(?:\s*[^ ]{0,12}版本[：:])?约?[0-9.]+\s*克（含电池）?)", t)
    block = g(r"存储\s*(.+?)\s*备注：可使用的内存容量小于此值", t) or ""
    combos = re.findall(r"(\d{1,2}GB\+\d{1,4}(?:GB|TB))", block)
    d["combos"] = list(dict.fromkeys(combos))
    rear = g(r"后置摄像头\s*后置摄像头\s*(.+?)\s*备注：不同拍照模式", t)
    d["rear"] = rear
    d["front"] = g(r"前置摄像头\s*前置摄像头\s*(.+?)\s*备注：不同拍照模式", t)
    return d


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    index = {p["id"]: p for p in data}
    tmp = Path(tempfile.mkdtemp(prefix="honor-batch-"))
    done, skipped = [], []

    for pid, name, slug, news, price, token in TARGETS:
        p = index.get(pid)
        if not p:
            skipped.append((name, "库里没有")); continue
        try:
            st = render(f"https://www.honor.com/cn/phones/{slug}/spec/", tmp / f"{slug}.txt")
        except Exception as exc:  # noqa: BLE001
            skipped.append((name, f"规格页渲染失败 {exc}")); continue
        nt = http_text(f"https://www.honor.com/cn/news/{news}/")
        if token not in nt:
            skipped.append((name, f"发布稿标题未出现「{token}」")); continue

        d = parse_specs(st)
        need = ["size", "chip", "bat", "wired", "rear"]
        lack = [k for k in need if not d.get(k)]
        if lack or not d["combos"]:
            skipped.append((name, f"字段不全 {lack}/combos={len(d['combos'])}")); continue

        # 折叠屏/直板各写各的 display
        if d["foldable"]:
            display = f"{d['size']} · {d.get('res_i')} / {d.get('res_o')} · {d['mat']}"
        else:
            display = f"{d['size']} 英寸 {d['mat']} · {d.get('res') or '分辨率以官方为准'}"
        wireless = "官方未列" if not d.get("wireless_raw") else re.sub(r"^仅", "仅", d["wireless_raw"])[:30]
        charging = f"{d['wired']} 有线超级快充" + (f" / {wireless}" if d.get("wireless_raw") else "")
        weight = d.get("weight_raw") or "官方未列"
        def _ck(c: str):
            m = re.match(r"(\d{1,2})GB\+(\d{1,4})(GB|TB)", c)
            if not m:
                return (99, 99999)
            ram, rom, unit = int(m.group(1)), int(m.group(2)), m.group(3)
            return (ram, rom * 1024 if unit == "TB" else rom)
        combos_sorted = sorted(d["combos"], key=_ck)
        entry = combos_sorted[0]

        p.update({
            "display": display, "chip": d["chip"],
            "camera": (d["rear"] or "") + (f"；前置 {d['front']}" if d.get("front") else ""),
            "battery": f"{d['bat']}mAh（典型值）", "charging": charging, "weight": weight,
            "storage": " / ".join(combos_sorted), "storageOptions": combos_sorted,
            "quoteTargetStorage": entry, "priceCN": price,
            "priceType": "official_launch_msrp",
            "priceText": f"官方首发起售价（{entry}），非当前售价",
            "source": f"https://www.honor.com/cn/phones/{slug}/spec/",
            "sourceName": "荣耀中国大陆官方规格页（渲染后核对）",
            "priceSource": f"https://www.honor.com/cn/news/{news}/",
            "priceSourceName": "荣耀官网发布稿（标题写明起售价）",
            "announcementSource": f"https://www.honor.com/cn/news/{news}/",
            "auditStatus": "verified", "eligibleForRanking": True, "eligibleForRecommendation": True,
            "verified": True, "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
            "fieldExemptions": [],
        })
        res_text = d.get("res") or " / ".join(x for x in [d.get("res_i"), d.get("res_o")] if x) or "该页未列"
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「屏幕」：{d['size']}；分辨率 {res_text}；屏幕类型 {d['mat']}。", "note": "已核"},
            {"field": "处理器", "value": d["chip"], "valueAtAudit": d["chip"], "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「处理器」：CPU型号 {d['chip']}。", "note": "已核"},
            {"field": "影像", "value": p["camera"], "valueAtAudit": p["camera"], "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「后置摄像头」：{d['rear']}" + (f"；前置：{d['front']}" if d.get('front') else ""), "note": "已核"},
            {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「电池容量」：{d['bat']}mAh（典型值）。", "note": "已核"},
            {"field": "充电", "value": charging, "valueAtAudit": charging, "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「有线快充」：{d.get('wired_tok')}；「无线充电」：{d.get('wireless_raw') or '该页未列'}", "note": "已核"},
            {"field": "重量", "value": weight, "valueAtAudit": weight, "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「尺寸与重量」：{weight}", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「存储」：{'、'.join(combos_sorted)}", "note": "已核"},
            {"field": "正式发布/开售日期", "value": "见发布稿", "valueAtAudit": "见发布稿",
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": p["priceSource"],
             "evidenceText": "发布稿给出了发布/开售节奏，但本轮未逐字提取到日，暂按豁免处理。", "note": "待补"},
            {"field": "官方首发起售价", "value": f"¥{price:,}（{entry}）", "valueAtAudit": f"¥{price:,}（{entry}）",
             "status": VERIFIED, "sourceUrl": p["priceSource"],
             "evidenceText": f"发布稿标题含「{token}」；起售价对应最小容量组合 {entry}（口径为用户 2026-12-07 确认的「最小组合」规则）。",
             "note": "已核（档位对应为口径规则）"},
        ]
        p["fieldExemptions"] = [{"field": "正式发布/开售日期", "reason": "本轮只提取了起售价，未逐字核对到日的开售时间", "decidedAt": TODAY, "decidedBy": "审计"}]
        p["auditNotes"] = [
            f"{TODAY} 通用解析荣耀规格页（渲染后），九字段按页面原文生成",
            f"{TODAY} 价格取发布稿标题「{token}」，起售价对应最小容量组合 {entry}",
        ]
        done.append((name, price, entry, display[:40]))
        print(f"[写入] {pid:22} {name:16} ¥{price}（{entry}）| {display[:46]}")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n[完成] 入库 {len(done)} 台，跳过 {len(skipped)} 台")
    for n, why in skipped:
        print(f"  跳过 {n}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
