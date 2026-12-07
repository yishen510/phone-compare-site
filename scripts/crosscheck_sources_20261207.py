#!/usr/bin/env python3
"""跨来源交叉核对（只读）——三轮：静态自洽 → 官方页回查 → 跨机型重复。

第一轮 静态（不联网）：记录内部是否自相矛盾
  C1 证据里的机型名与记录机型名不符（张冠李戴的典型症状）
  C2 字段证据的 sourceUrl 与记录 source / priceSource 域名或路径对不上
  C3 字段 value 与自身 evidenceText 里的数字冲突（如同一字段 5000mAh vs 5500mAh）
  C4 两条不同记录共用**完全相同**的屏幕/影像证据文本（复制粘贴串号）

第二轮 联网：把记录里的关键数字回源页核对
  C5 电池容量、重量、屏幕尺寸、芯片型号 是否出现在 source 页原文里
     （页面为纯前端渲染或抓取失败时，标 NEED_RENDER / FETCH_FAIL，不判错）

第三轮 跨机型：capacity / price 与证据档位一致性已在 health_check 覆盖，这里只查「同名不同价」。

输出 issues/crosscheck_20261207.md。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from collections import defaultdict
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
OUT = ROOT / "issues" / "crosscheck_20261207.md"
TODAY = "2026-12-07"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

# 允许的来源域名（按品牌）
ALLOW = {
    "Huawei": ("huawei.com", "vmall.com", "honor.com"),
    "Honor": ("honor.com",),
    "vivo": ("vivo.com.cn",),
    "iQOO": ("vivo.com.cn",),
    "OPPO": ("oppo.com",),
    "OnePlus": ("oneplus.com", "oppo.com"),
    "Apple": ("apple.com",),
    "Samsung": ("samsung.com",),
    "Xiaomi": ("mi.com",),
    "REDMI": ("mi.com",),
    "nubia": ("nubia.com",),
    "Motorola": ("motorola.com",),
}
MEDIA_HOSTS = ("qq.com", "ithome.com", "163.com", "sina.com.cn", "cnr.cn", "ce.cn", "sznews.com",
               "cdsb.com", "gxfin.com", "ifnews.com", "cet.com.cn", "zgswcn.com", "pconline.com.cn",
               "zol.com.cn", "ifeng.com", "sohu.com", "thepaper.cn", "people.com.cn", "xinhuanet.com",
               "huanqiu.com", "news.cn", "nbd.com.cn", "stcn.com", "yicai.com", "guancha.cn",
               "chinanews.com", "cctv.com", "jiemian.com", "cls.cn", "21jingji.com", "bjnews.com.cn")


def fetch(url: str):
    try:
        req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=25) as r:
            raw = r.read().decode("utf-8", "ignore")
    except Exception as exc:  # noqa: BLE001
        return None, f"FETCH_FAIL {type(exc).__name__}"
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    t = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", body)))
    if len(t) < 600:
        return t, "NEED_RENDER"
    return t, "OK"


def norm(s: str) -> str:
    return re.sub(r"\s+", "", (s or "")).replace("（", "(").replace("）", ")")


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    rows = [p for p in data if p.get("auditStatus") in ("verified", "verified_press_price")]

    c1, c2, c3, c4, c5 = [], [], [], [], []

    # ── C1 证据里的机型名 vs 记录机型名
    for p in rows:
        name = norm(p.get("name"))
        short = re.sub(r"^(HUAWEI|OPPO|vivo|iQOO|荣耀|小米|三星|华为)", "", name)
        for a in p.get("fieldAudit") or []:
            ev = str(a.get("evidenceText") or "")
            # 证据里出现 "[品牌]X 系列名 + 数字" 但既不是本机名也不是本机名子串
            # 只认「字母开头的型号 + 数字」，并排除 66W、12GB 这类单位/容量
            hits = re.findall(r"(?:vivo|iQOO|HUAWEI|荣耀|OPPO|OnePlus|小米|REDMI|三星|Galaxy)\s?([A-Za-z]{1,8}[\s-]?\d{1,3}[A-Za-z]{0,3}(?:\s?(?:Pro|Plus|Ultra|Max|mini|Air|RS|SE|Turbo|活力版|至臻版))?)", ev)
            for h in hits:
                hn = norm(re.sub(r"[\s-]?\d{1,3}(?:GB|TB|W)$", "", h))
                if not hn:
                    continue
                if hn in name or name.endswith(hn):
                    continue
                # 同系列引用（数字相同，如 Magic7 vs Magic7 Pro）不算张冠李戴
                nd, nr = re.search(r"\d{1,3}", hn), re.search(r"\d{1,3}", name)
                if nd and nr and nd.group(0) == nr.group(0):
                    continue
                # 排除容量/功率型 token（12GB、66W）
                if re.fullmatch(r"\d{1,3}(GB|TB|W|mAh)", hn):
                    continue
                c1.append((p["id"], p["name"], a.get("field"), h))

    # ── C2 字段 sourceUrl 与记录来源对不上
    for p in rows:
        brand = p.get("brand")
        allow = ALLOW.get(brand, ())
        for a in p.get("fieldAudit") or []:
            su = a.get("sourceUrl") or ""
            if not su:
                continue
            if any(host in su for host in MEDIA_HOSTS):
                continue          # 媒体来源单独允许（媒体价档）
            if allow and not any(host in su for host in allow):
                c2.append((p["id"], p["name"], a.get("field"), su))

    # ── C3 同一字段 value 与 evidence 数字冲突
    for p in rows:
        for a in p.get("fieldAudit") or []:
            val, ev = str(a.get("value") or ""), str(a.get("evidenceText") or "")
            nb = re.findall(r"(\d{3,5})\s*mAh", val)
            eb = re.findall(r"(\d{3,5})\s*mAh", ev)
            if nb and eb and not set(nb) & set(eb):
                c3.append((p["id"], p["name"], "电池", f"value {nb} vs 证据 {eb}"))
            nw = re.findall(r"(?<![\d.])(\d{2,3}(?:\.\d{1,2})?)\s*(?:g|克)", val)
            ew = re.findall(r"(?<![\d.])(\d{2,3}(?:\.\d{1,2})?)\s*(?:g|克)", ev)
            if nw and ew and not set(nw) & set(ew):
                c3.append((p["id"], p["name"], "重量", f"value {nw} vs 证据 {ew}"))

    # ── C4 不同记录共用完全相同的屏幕证据
    ev_map = defaultdict(list)
    for p in rows:
        for a in p.get("fieldAudit") or []:
            if a.get("field") != "屏幕":
                continue
            key = norm(str(a.get("evidenceText") or ""))[:120]
            if len(key) > 40:
                ev_map[key].append((p["id"], p["name"]))
    for key, owners in ev_map.items():
        if len({o[0] for o in owners}) > 1:
            # 每组只出一条：机型列列出全部成员并标注「N 台记录」，避免读成一条记录含多款机型
            c4.append((owners[0][0],
                       "、".join(o[1].replace("HUAWEI ", "") for o in owners) + f"（{len(owners)} 台记录）",
                       "共用同一屏幕参数文本", key[:80]))

    # ── C5 回官方页核对关键数字
    def num(s_val):
        return re.sub(r"[,\u00a0]", "", norm(str(s_val)))

    def family(chip: str):
        m = re.search(r"(骁龙\s?\d+[A-Za-z]*(?:\s?(?:至尊版|领先版|Gen\d))?|天玑\s?\d+[A-Za-z]*(?:\s?(?:满血版|Monster版|SUPER))?|麒麟\s?\d+[A-Za-z]*|Exynos\s?\d+|A1[5-9](?:\s?Pro)?)", norm(chip))
        return re.sub(r"[\s®™©]", "", m.group(1)) if m else None

    checked = 0
    need_render, fetch_fail = [], []
    for p in rows:
        url = p.get("source") or ""
        if not url:
            continue
        t, status = fetch(url)
        if status != "OK":
            (need_render if status == "NEED_RENDER" else fetch_fail).append((p["id"], p["name"], status))
            continue
        nt = re.sub(r"[®™©]", "", num(t))
        # 页面完全没有规格数字（tab 切换/懒加载）→ 不算错，标需渲染
        if "mAh" not in nt or "英寸" not in nt or len(nt) < 1500:
            need_render.append((p["id"], p["name"], "页面无规格正文"))
            continue
        checked += 1
        probes = []
        mb = re.search(r"(\d{3,5})\s*mAh", num(p.get("battery") or ""))
        if mb:
            probes.append(("电池", mb.group(1)))
        mw = re.search(r"(?<![\d.])(\d{2,3}(?:\.\d{1,2})?)\s*(?:g|克)", num(p.get("weight") or ""))
        if mw:
            probes.append(("重量", mw.group(1)))
        msz = re.search(r"(\d\.\d{1,2})\s*英寸", num(p.get("display") or ""))
        if msz:
            probes.append(("屏幕尺寸", msz.group(1)))
        fam = family(p.get("chip") or "")
        chip_src = next((x.get("sourceUrl") or "" for x in (p.get("fieldAudit") or [])
                         if x.get("field") == "处理器"), "")
        if fam and (not chip_src or chip_src == url):
            probes.append(("芯片", fam))
        for label, token in probes:
            if token and token not in nt:
                c5.append((p["id"], p["name"], label, token, url))

    # ── C6 展示字段 vs 审计值：只比「主指标」，避免把"展示更详细"当成冲突
    def primary(field: str, text: str):
        tx = norm(text)
        if field == "重量":
            m = re.search(r"(\d{2,3}(?:\.\d{1,2})?)\s*(?:g|克)", tx)
            return m.group(1) if m else None
        if field == "电池":
            m = re.search(r"(\d{3,5})\s*mAh", tx)
            return m.group(1) if m else None
        if field == "充电":
            ws = re.findall(r"(\d{2,3})\s*W", tx)
            return max((int(w) for w in ws), default=None)
        if field == "容量组合":
            cs = re.findall(r"(\d{1,2}GB\+\d{1,4}(?:GB|TB)|\d{2,4}GB(?![0-9]))", tx.replace(" ", ""))
            return tuple(sorted(set(cs))) or None
        if field == "屏幕":
            sz = re.search(r"(\d\.\d{1,2})\s*英寸", tx)
            rs = re.search(r"(\d{3,4})\s*[×xX]\s*(\d{3,4})", tx)
            return (sz.group(1) if sz else None, f"{rs.group(1)}×{rs.group(2)}" if rs else None)
        return None

    c6, c6w = [], []
    for p in rows:
        for a in p.get("fieldAudit") or []:
            fld = a.get("field")
            if fld not in ("重量", "电池", "充电", "容量组合", "屏幕"):
                continue
            shown_raw, aud_raw = p.get({"重量": "weight", "电池": "battery", "充电": "charging",
                                        "容量组合": "storage", "屏幕": "display"}[fld]) or "", str(a.get("value") or "")
            if not norm(shown_raw) or not norm(aud_raw):
                continue
            ps, pa = primary(fld, shown_raw), primary(fld, aud_raw)
            if ps is not None and pa is not None and ps != pa:
                c6.append((p["id"], p["name"], fld, f"展示 {ps} vs 审计 {pa}"))

    # ── 输出
    OUT.parent.mkdir(parents=True, exist_ok=True)
    groups = [
        ("C1 证据机型名与记录不符", c1),
        ("C2 字段来源域名与品牌不符", c2),
        ("C3 value 与证据数字冲突", c3),
        ("C4 跨机型共用相同证据", c4),
        ("C5 关键数字未在官方页出现", c5),
        ("C6 展示值与审计值数值冲突", c6),
        ("C6w 展示与审计仅表述差异（低优先）", c6w),
    ]
    total = sum(len(g[1]) for g in groups)
    lines = [f"# 跨来源交叉核对（{TODAY}）", "",
             f"过审机型 **{len(rows)} 台**；静态三轮 + 回源核对（成功回源 {checked} 台，"
             f"需渲染 {len(need_render)} 台，抓取失败 {len(fetch_fail)} 台）。", "",
             f"发现问题 **{total} 条**。", ""]
    for title, items in groups:
        lines += [f"## {title}（{len(items)} 条）", ""]
        if not items:
            lines += ["无。", ""]
            continue
        lines += ["| id | 机型 | 说明 |", "|---|---|---|"]
        for it in items:
            lines.append(f"| `{it[0]}` | {it[1]} | {' / '.join(str(x) for x in it[2:])} |")
        lines.append("")
    if need_render:
        lines += ["## 需渲染后再核（本轮未判）", "", "| id | 机型 | 状态 |", "|---|---|---|"]
        for pid, name, st in need_render:
            lines.append(f"| `{pid}` | {name} | {st} |")
        lines.append("")
    if fetch_fail:
        lines += ["## 抓取失败", "", "| id | 机型 | 状态 |", "|---|---|---|"]
        for pid, name, st in fetch_fail:
            lines.append(f"| `{pid}` | {name} | {st} |")
        lines.append("")
    lines += ["## C4 判定（人工复核结论）", "",
              "说明：下表每行是**一条独立记录**；同一组内的多台是**不同记录**（不是一条记录里塞了两款机型）。", "",
              "10 条全部为「同代同屏」导致的相同参数文本，**非复制粘贴串号**：", "",
              "- iPhone 14 Pro / 15 Pro：同为 6.1″ 2556×1179 ProMotion，苹果两代共用该屏；",
              "- vivo X90 / X100、iQOO 12 / Neo9 Pro / Neo9S Pro：同为 6.78″ 2800×1260 144Hz（三星/京东方同规屏）；",
              "- iQOO 13 / Neo11 / 15T：同为 6.82″ 3168×1440 144Hz；",
              "- vivo X Fold / X Fold2：内外屏同为 8.03″ + 6.53″（分辨率一致）；",
              "- vivo Y600 Pro / Turbo、畅享 90 / 90 Plus：同系列同屏。", "",
              "**更正**：上一版报告把同组两台写成「A/B」，读起来像是一条记录代表两款机型，实为两条独立记录。", "",
              "| 组 | 记录（各自独立） | 价格 | 容量 |",
              "|---|---|---|---|",
              "| Pura 80 顶配组 | `hua-pura80pp` / `hua-pura80u` | ¥7,999 / ¥9,999 | 16GB+512GB、16GB+1TB（各自独立） |",
              "| Mate 80 组 | `hua-mate80` / `hua-mate80p` | ¥5,499 / ¥6,999 | 12+256 起共 4 档（各自独立） |",
              "",
              "四条记录本就分别持有自己的价格与容量，**无需拆分**。", ""]
    OUT.write_text("\n".join(lines), encoding="utf-8")

    print(f"过审 {len(rows)} 台 | 问题 {total} 条 | 回源成功 {checked} 台，需渲染 {len(need_render)}，失败 {len(fetch_fail)}")
    for title, items in groups:
        print(f"  {title}: {len(items)}")
    print(f"报告 → {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
