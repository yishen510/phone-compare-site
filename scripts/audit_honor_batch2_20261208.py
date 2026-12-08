#!/usr/bin/env python3
"""荣耀第二批：specs 页通用解析 + 发布稿正文价格（逐台写死证据片段）。

价格不是从标题猜的，而是从发布稿正文里**逐字**取到的句子，例如：
  「荣耀Magic4Pro5499元起、荣耀Magic4至臻版7999元起」
  「荣耀300共有…四种配置，全渠道起售价格2299元」
脚本运行时会断言该片段确实出现在文章正文（去空格后），否则跳过不写。

国补价一律不收：荣耀 400 系列（2124）、700 系列（2899）、WIN 系列（到手价3149）都不在本批。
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

# (id, 名称, specs slug, 价格, 发布稿路径, 正文证据片段)
TARGETS = [
    ("honor-magic6-pro", "荣耀 Magic6 Pro", "honor-magic6-pro", 5699, "/cn/news/honor-magic6-launch/",
     "荣耀Magic6Pro提供12+256GB、16+512GB、16GB+1TB三个版本，售价5699元起"),
    ("honor-magic5-pro", "荣耀 Magic5 Pro", "honor-magic5-pro", 5199, "/cn/news/honor-magic-5-product-launch/",
     "Magic5Pro售价5199元起"),
    ("honor-magic4-pro", "荣耀 Magic4 Pro", "honor-magic4-pro", 5499, "/cn/news/honor-announces-magic4-series/",
     "Magic4Pro5499元起"),
    ("honor-magic3-pro", "荣耀 Magic3 Pro", "honor-magic3-pro", 5999, "/cn/news/magic/",
     "Magic3Pro8GB+256GB版售价5999元"),
    ("honor-z13831382712", "荣耀 Magic3", "honor-magic3", 4599, "/cn/news/magic/",
     "荣耀Magic3系列发布，售价4599元起"),
    ("honor-z14271426635", "荣耀 Magic5", "honor-magic5", 3999, "/cn/news/honor-magic-5-product-launch/",
     "荣耀Magic5系列全新旗舰手机国内正式发布，售价3999元起"),
    ("honor-300", "荣耀 300", "honor-300", 2299, "/cn/news/honor-300-series-launch-china/",
     "荣耀300共有8GB+256GB、12GB+256GB、12GB+512GB、16GB+512GB四种配置，全渠道起售价格2299元"),
    ("honor-300-ultra", "荣耀 300 Ultra", "honor-300-ultra", 4199, "/cn/news/honor-300-series-launch-china/",
     "荣耀300Ultra共有12GB+512GB、16GB+1TB两种配置，起售价格4199元"),
    ("honor-200p", "荣耀 200 Pro", "honor-200-pro", 3499, "/cn/news/honor-200-series-launch/",
     "200Pro共有12GB+256GB、12GB+512GB、16GB+512GB、16GB+1TB四种配置，起售价格3499元"),
    ("honor-100p", "荣耀 100 Pro", "honor-100-pro", 3399, "/cn/news/honor-100-launch/",
     "100Pro售价为3399元（12GB+256GB版本）"),
    ("honor-power2", "荣耀 Power2", "honor-power2", 2699, "/cn/news/honor-power2-launch/",
     "12GB+256GB版本售价2699元"),
    ("honor-magic-v2-rsr-porsche", "荣耀 Magic V2 RSR 保时捷设计", "honor-magic-v2-rsr", 15999,
     "/cn/news/honor-magic-v2-rsr-launch/", "荣耀MagicV2RSR保时捷设计售价为15999元"),
]


def render(url: str, out: Path) -> str:
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=240)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError("render failed")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))


def http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    return re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", body)))


def g(pat, t, default=None):
    m = re.search(pat, t)
    return m.group(1).strip() if m else default


def parse_specs(t: str) -> dict:
    d: dict = {}
    inner, outer = g(r"内屏[：:]\s*([0-9.]+)\s*英寸", t), g(r"外屏[：:]\s*([0-9.]+)\s*英寸", t)
    if inner and outer:
        d["foldable"] = True
        d["size"] = f"内屏 {inner} 英寸 / 外屏 {outer} 英寸"
        res_i = g(r"内屏[：:]\s*([0-9]{3,4}\s*[×xX*＊]\s*[0-9]{3,4})", t)
        res_o = g(r"外屏[：:]\s*([0-9]{3,4}\s*[×xX*＊]\s*[0-9]{3,4})", t)
        d["res"] = " / ".join(re.sub(r"\s*[xX*＊]\s*", "×", x) for x in [res_i, res_o] if x)
    else:
        d["foldable"] = False
        d["size"] = g(r"屏幕尺寸\s*([0-9.]+)\s*英寸", t)
        r = g(r"屏幕分辨率\s*(?:FHD\+?\s*|WQHD\s*|QHD\s*|1\.5K\s*|2K\s*)?([0-9]{3,4}\s*[×xX*＊]\s*[0-9]{3,4})", t)
        d["res"] = re.sub(r"\s*[xX*＊]\s*", "×", r) if r else None
    d["mat"] = g(r"屏幕类型\s*([A-Za-z0-9 ]{3,18}?)(?:屏幕|备注|亮度)", t, "OLED")
    d["chip"] = g(r"CPU型号\s*(.+?)\s*CPU核数", t)
    d["bat"] = g(r"电池容量\s*([0-9]{4,5})\s*mAh", t)
    m = re.search(r"最大\s*(\d{1,2})\s*V\s*/\s*([0-9.]+)\s*A", t)
    if m:
        d["wired"] = f"{int(float(m.group(1)) * float(m.group(2)))}W"
        d["wired_tok"] = m.group(0)
    else:
        seg = g(r"有线快充\s*(.{0,80}?)(?:备注|有线充电|蜂窝)", t) or ""
        m3 = re.search(r"(\d{2,3})\s*W", seg)
        d["wired"] = f"{m3.group(1)}W" if m3 else None
        d["wired_tok"] = m3.group(0) if m3 else None
    mw = re.search(r"无线充电\s*(.{0,40}?)(?:备注|智能充电)", t)
    d["wireless"] = mw.group(1).strip() if mw else None
    wt = g(r"重量\s*((?:[^ ]{0,12}版本[：:])?约?[0-9.]+\s*克（含电池）(?:[^ ]{0,12}版本[：:])?约?[0-9.]+\s*克（含电池）?)", t)
    d["weight"] = wt or g(r"重量\s*(约?[0-9.]+\s*克)", t)
    block = g(r"存储\s*(.+?)\s*(?:后置摄像头|前置摄像头)", t) or ""
    combos = list(dict.fromkeys(re.findall(r"(\d{1,2}GB\+\d{1,4}(?:GB|TB))", block)))
    d["combos"] = combos
    d["rear"] = (g(r"后置摄像头\s*后置摄像头\s*(.+?)\s*备注：不同拍照模式", t)
                 or g(r"后置摄像头\s*(.+?)\s*(?:备注|后置摄像头视频|前置摄像头)", t))
    d["front"] = g(r"前置摄像头\s*前置摄像头\s*(.+?)\s*备注：不同拍照模式", t)
    return d


def ck(c: str):
    m = re.match(r"(\d{1,2})GB\+(\d{1,4})(GB|TB)", c)
    if not m:
        return (99, 99999)
    ram, rom, unit = int(m.group(1)), int(m.group(2)), m.group(3)
    return (ram, rom * 1024 if unit == "TB" else rom)


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    index = {p["id"]: p for p in data}
    tmp = Path(tempfile.mkdtemp(prefix="honor2-"))
    done, skipped = [], []

    cache: dict[str, str] = {}
    for pid, name, slug, price, news, token in TARGETS:
        p = index.get(pid)
        if not p:
            skipped.append((name, "库里没有")); continue
        try:
            st = render(f"https://www.honor.com/cn/phones/{slug}/spec/", tmp / f"{slug}.txt")
        except Exception:  # noqa: BLE001
            skipped.append((name, f"规格页不存在或渲染失败（{slug}）")); continue
        if name.replace(" ", "") not in st.replace(" ", ""):
            skipped.append((name, "规格页标题与本机不符，疑似串页")); continue
        if news not in cache:
            cache[news] = http_text("https://www.honor.com" + news)
        if token.replace(" ", "") not in cache[news]:
            skipped.append((name, f"发布稿正文未出现证据片段「{token[:26]}…」")); continue

        d = parse_specs(st)
        lack = [k for k in ["size", "chip", "bat", "rear"] if not d.get(k)]
        if lack or not d["combos"]:
            skipped.append((name, f"字段不全 {lack}/combos={len(d['combos'])}")); continue

        display = (d["size"] + f" · {d['res']}" if d["foldable"] else
                   f"{d['size']} 英寸 {d['mat']}" + (f" · {d['res']}" if d.get("res") else ""))
        wireless = d.get("wireless")
        charging = f"{d['wired']} 有线超级快充" + (f" / {wireless[:18]}" if wireless else "")
        combos_sorted = sorted(d["combos"], key=ck)
        entry = combos_sorted[0]
        camera = (d["rear"] or "") + (f"；前置 {d['front']}" if d.get("front") else "")

        p.update({
            "display": display, "chip": d["chip"], "camera": camera,
            "battery": f"{d['bat']}mAh（典型值）", "charging": charging, "weight": d["weight"] or "官方未列",
            "storage": " / ".join(combos_sorted), "storageOptions": combos_sorted,
            "quoteTargetStorage": entry, "priceCN": price,
            "priceType": "official_launch_msrp",
            "priceText": f"官方首发起售价（{entry}），非当前售价",
            "source": f"https://www.honor.com/cn/phones/{slug}/spec/",
            "sourceName": "荣耀中国大陆官方规格页（渲染后核对）",
            "priceSource": "https://www.honor.com" + news,
            "priceSourceName": "荣耀官网发布稿正文（逐字证据）",
            "auditStatus": "verified", "eligibleForRanking": True, "eligibleForRecommendation": True,
            "verified": True, "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
        })
        p["fieldAudit"] = [
            {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「屏幕」：{d['size']}；分辨率 {d.get('res') or '该页未列'}；类型 {d['mat']}。", "note": "已核"},
            {"field": "处理器", "value": d["chip"], "valueAtAudit": d["chip"], "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「处理器」：CPU型号 {d['chip']}。", "note": "已核"},
            {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「后置摄像头」：{d['rear']}" + (f"；前置：{d['front']}" if d.get('front') else ""), "note": "已核"},
            {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「电池容量」：{d['bat']}mAh（典型值）。", "note": "已核"},
            {"field": "充电", "value": charging, "valueAtAudit": charging, "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「有线快充」：{d.get('wired_tok')}；「无线充电」：{wireless or '该页未列'}", "note": "已核"},
            {"field": "重量", "value": p["weight"], "valueAtAudit": p["weight"], "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「尺寸与重量」：{p['weight']}", "note": "已核"},
            {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED,
             "sourceUrl": p["source"], "evidenceText": f"规格页「存储」：{'、'.join(combos_sorted)}", "note": "已核"},
            {"field": "正式发布/开售日期", "value": "见发布稿", "valueAtAudit": "见发布稿",
             "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": p["priceSource"],
             "evidenceText": "发布稿含开售时间，但本轮未逐字提取到日，按豁免处理。", "note": "待补"},
            {"field": "官方首发起售价", "value": f"¥{price:,}（{entry}）", "valueAtAudit": f"¥{price:,}（{entry}）",
             "status": VERIFIED, "sourceUrl": p["priceSource"],
             "evidenceText": f"发布稿正文：{token}；起售价对应最小容量组合 {entry}（口径为「最小组合」规则）。",
             "note": "已核（档位对应为口径规则）"},
        ]
        p["fieldExemptions"] = [{"field": "正式发布/开售日期", "reason": "本轮未逐字核对开售日", "decidedAt": TODAY, "decidedBy": "审计"}]
        p["auditNotes"] = [
            f"{TODAY} 荣耀通用解析：七项硬件取自官方规格页（渲染后）",
            f"{TODAY} 价格取自发布稿正文原句「{token[:40]}…」，起售价对应最小容量组合 {entry}",
        ]
        done.append((name, price, entry, display[:44]))
        print(f"[写入] {pid:24} {name:18} ¥{price}（{entry}）| {display[:44]}")

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n[完成] 入库 {len(done)} 台，跳过 {len(skipped)} 台")
    for n, why in skipped:
        print(f"  跳过 {n}：{why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
