"""三星存量转官方·第一批（2026-12-14）：只做规格页与购买页都真正加载出来的 4 台。

为什么只有 4 台：三星中国站的老机型 /specs/ 页面返回 200，但渲染后只有导航（约 3.3KB），
表格根本没出来；购买页同理。32 台里能同时拿到「规格表 + 官方售价」的只有
S26、S26 Ultra、Z Flip7、Z Flip7 FE。

更新方式：逐字段把 status 从第三方改成 verified_official_page_reviewed，并写官方 URL 与原文；
拿不到官方原文的字段（处理器要看产品页句子、日期要看新闻稿）**保持原状态不动**，
所以这 4 台里通常只有 S26 能凑满九项。

闸门：购买页价格必须与库内 priceCN 一致，不一致说明是促销价，不采信。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
SRC = ROOT / "_huawei_probe" / "sam32"
TODAY = "2026-12-14"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

TARGETS = {
    "sam-26": dict(slug="galaxy-s26", name="Galaxy S26"),
    "sam-26u": dict(slug="galaxy-s26-ultra", name="Galaxy S26 Ultra"),
    "sam-zflip7": dict(slug="galaxy-z-flip7", name="Galaxy Z Flip7"),
    "samsung-galaxy-z-flip7-fe": dict(slug="galaxy-z-flip7-fe", name="Galaxy Z Flip7 FE"),
}
NEWS = {"sam-26": "galaxy-s26"}


def lines_of(p: Path) -> list[str]:
    return [re.sub(r"\s+", " ", x).strip() for x in p.read_text(encoding="utf-8").split("\n") if x.strip()]


def val(L: list[str], label: str) -> str:
    for i, x in enumerate(L):
        if x == label and i + 1 < len(L):
            return L[i + 1]
    return ""


def page_text(url: str) -> list[str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    h = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    t = unescape(re.sub(r"<[^>]+>", "\n", re.sub(r"<script[\s\S]*?</script>", " ", h)))
    return [re.sub(r"\s+", " ", x).strip() for x in t.split("\n") if x.strip()]


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in recs}
    log = []

    for rid, meta in TARGETS.items():
        r = by_id.get(rid)
        if not r:
            continue
        L = lines_of(SRC / f"{rid}__specs.txt")
        spec_url = f"https://www.samsung.com.cn/smartphones/{meta['slug']}/specs/"
        buy_url = f"https://www.samsung.com.cn/smartphones/{meta['slug']}/buy/"
        home_url = f"https://www.samsung.com.cn/smartphones/{meta['slug']}/"

        size, res, panel = val(L, "尺寸"), val(L, "分辨率"), val(L, "类型")
        hz = val(L, "最高刷新率")
        display = f"{size} {panel} · {res} · {hz}"

        rear_px = val(L, "后置摄像头 - 分辨率 (多重)")
        rear_ap = val(L, "后置摄像头 - 光圈 (多重)")
        ois = val(L, "后置摄像头 - OIS")
        f_px, f_ap = val(L, "前置摄像头 - 分辨率"), val(L, "前置摄像头 - 光圈")
        lenses = [x.strip() for x in re.split(r"[+＋]", rear_px) if x.strip()]
        fvals = [x.strip() for x in rear_ap.split(",")]
        olds = [x.strip() for x in re.split(r"[+＋]", re.split(r"；前置", r.get("camera") or "")[0].replace("后置", "")) if x.strip()]
        olds = [x for x in olds if re.search(r"\d", x)]
        if len(lenses) == len(fvals) and len(olds) == len(lenses):
            rear = "；".join(a[:-1] + f"，{f}）" if a.endswith("）") else f"{a}（{f}）" for a, f in zip(olds, fvals))
        else:
            rear = "；".join(f"{p}（{f}）" for p, f in zip(lenses, fvals))
        camera = f"后置 {rear}；前置 {f_px}（{f_ap}）" + (f"（{'支持 OIS' if ois == '支持' else '无 OIS'}）" if ois else "")

        battery = f"{val(L, '电池容量 (mAh, 典型值)')}mAh（典型值）"
        weight = f"{val(L, '重量 (g)')}g"
        dims = val(L, "尺寸 (高*宽*厚, mm)")
        mem, rom = val(L, "内存(GB)"), val(L, "存储 (GB)")

        updates = {
            "屏幕": (display, f"尺寸：{size}｜分辨率：{res}｜类型：{panel}｜最高刷新率：{hz}", spec_url),
            "影像": (camera, f"后置：{rear_px}（{rear_ap}）｜前置：{f_px}（{f_ap}）", spec_url),
            "电池": (battery, f"电池容量 (mAh, 典型值)：{val(L, '电池容量 (mAh, 典型值)')}", spec_url),
            "重量": (weight, f"重量 (g)：{val(L, '重量 (g)')}｜尺寸：{dims}", spec_url),
        }
        if mem and rom:
            combo = f"{mem}GB+{rom}GB"
            if combo not in (r.get("storageOptions") or []):
                r["storageOptions"] = [combo] + (r.get("storageOptions") or [])
            updates["容量组合"] = (r.get("storage") or combo, f"内存(GB)：{mem}｜存储 (GB)：{rom}", spec_url)

        # 处理器：产品页必须出现「机型名 + 骁龙/Exynos」的同一句
        chip = r.get("chip") or ""
        try:
            sents = page_text(home_url)
            hit = next((x for x in sents if ("骁龙" in x or "Exynos" in x) and meta["name"].split()[-1] in x), "")
        except Exception:
            hit = ""
        if hit and chip:
            updates["处理器"] = (chip, hit[:300], home_url)

        # 价格：购买页整机价必须与库内 priceCN 一致（排除促销价）
        try:
            P = lines_of(SRC / f"{rid}__buy.txt")
            prices = []
            for x in P:
                if "每期" in x:
                    continue
                prices += [int(v.replace(",", "")) for v in re.findall(r"[¥￥]\s*([\d,]+)\.00", x)]
            price = min(prices) if prices else None
        except Exception:
            price = None
        if price and r.get("priceCN") and price == r["priceCN"]:
            updates["官方首发起售价"] = (f"{price} 元", f"官方购买页整机价：¥{price:,}.00", buy_url)

        # 日期：仅 S26 有官方新闻稿
        if rid in NEWS:
            try:
                N = page_text(f"https://www.samsung.com.cn/news/product/{NEWS[rid]}/")
                sent = next((x for x in N if re.search(r"20\d\d年\d{1,2}月\d{1,2}日", x) and ("发布" in x or "推出" in x)), "")
            except Exception:
                sent = ""
            if sent:
                updates["正式发布/开售日期"] = (r.get("launchDateDisplay") or sent[:40], sent[:300],
                                        f"https://www.samsung.com.cn/news/product/{NEWS[rid]}/")

        print("=" * 70)
        print(f"{rid} {r['name']}  可升级 {len(updates)} 个字段")
        for k in updates:
            print(f"   ✓ {k}")
        log.append((rid, list(updates)))

        if not apply_now:
            continue
        fa = r.setdefault("fieldAudit", [])
        for field, (value, ev, url) in updates.items():
            item = next((f for f in fa if f.get("field") == field), None)
            if item is None:
                item = {"field": field}
                fa.append(item)
            item.update({"value": value, "valueAtAudit": value,
                         "status": "verified_official_page_reviewed",
                         "sourceUrl": url, "evidenceText": ev[:900], "note": f"已核（{TODAY} 转官方来源）"})
        r["auditNotes"] = (r.get("auditNotes") or []) + [
            f"{TODAY} 三星存量转官方第一批：{'/'.join(updates)} 改为官网规格页/产品页/购买页证据"]

    if apply_now:
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已更新 {len(log)} 台")
    else:
        print(f"\n[预演] {len(log)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
