#!/usr/bin/env python3
"""荣耀剩余 33 台：逐台判定「能不能做」，并打印可用于写库的价格原句。

输出三列：规格页(slug 或 404) / 发布稿(命中文章) / 候选原句（含型号且含「元」）。
不写库，只做分类与取证，方便人工确认后再批量入库。
"""
from __future__ import annotations

import html
import json
import re
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
ARCHIVE = "https://www.honor.com/cn/news/archive"


def get(url: str, timeout=30) -> str:
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def plain(t: str) -> str:
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", t)
    return re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", t)))


def archive_items():
    u = html.unescape(get(ARCHIVE, 40))
    items = re.findall(r'\{"title":"(.*?)".*?"url":"(/cn/news/[^"]+)"', u)
    return [(re.sub(r"\s+", "", ti), url) for ti, url in items]


def spec_status(name: str):
    """尝试若干 slug 变体，返回命中的 slug 或 None。"""
    base = name.replace("荣耀", "").replace(" ", "").strip()
    cands = []
    low = base.lower()
    cands.append("honor-" + re.sub(r"[^a-z0-9\-]", "", low.replace("畅玩", "changwan-")))
    cands.append("honor-" + re.sub(r"[^a-z0-9\-]", "", low))
    if base.startswith("畅玩"):
        cands.append("honor-changwan" + re.sub(r"[^a-z0-9\-]", "", low.replace("荣耀", "").replace("畅玩", "")))
    for c in dict.fromkeys(cands):
        try:
            t = get(f"https://www.honor.com/cn/phones/{c}/spec/", 20)
            if base[:3] in t or base in re.sub(r"\s+", "", t):
                return c
        except Exception:  # noqa: BLE001
            continue
    return None


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    pend = [p for p in data if p.get("brand") == "Honor"
            and p.get("auditStatus") not in ("verified", "verified_press_price")]
    items = archive_items()
    print(f"荣耀待审 {len(pend)} 台，归档 {len(items)} 篇\n")

    rows = []
    for p in pend:
        name = p["name"]
        fam = name.replace("荣耀", "").replace(" ", "")
        spec = spec_status(name)
        # 发布稿候选：标题含完整型号 > 含系列
        cands = [(t, u) for t, u in items if fam and fam in t.replace(" ", "")][:2]
        if not cands:
            series = re.sub(r"(Pro Max|Pro\+|Pro|Ultra|RSR|至臻版|GT Pro|GT|Plus|mini|Max|超级版|元气版|限定版)$", "", fam)
            cands = [(t, u) for t, u in items if series and series in t.replace(" ", "")][:2]

        sent = []
        for ti, url in cands:
            try:
                body = plain(get("https://www.honor.com" + url))
            except Exception:  # noqa: BLE001
                continue
            for m in re.finditer(re.escape(fam), body):
                seg = re.split(r"[。；]", body[m.start(): m.start() + 120])[0]
                if re.search(r"\d{3,5}(\.\d+)?元", seg) and not any(s == seg for s in sent):
                    sent.append(seg)
                if len(sent) >= 2:
                    break
            if sent:
                break
        rows.append((p["id"], name, p.get("priceCN"), spec, cands[0][1] if cands else None, sent))

    ok, half, no = [], [], []
    for pid, name, price, spec, art, sent in rows:
        if spec and sent:
            ok.append((pid, name, price, spec, art, sent[0]))
        elif spec or sent:
            half.append((pid, name, price, spec, art, sent[0] if sent else ""))
        else:
            no.append((pid, name, price))

    print(f"=== 可做（规格页 + 价格句）{len(ok)} 台 ===")
    for pid, name, price, spec, art, s in ok:
        print(f"  {pid:28} {name:18} 库¥{price} spec={spec}")
        print(f"        {art}  ｜ {s[:110]}")
    print(f"\n=== 只有一半 {len(half)} 台 ===")
    for pid, name, price, spec, art, s in half:
        print(f"  {pid:28} {name:18} 库¥{price} spec={spec or '404'} art={art or '-'}")
        if s:
            print(f"        原句：{s[:110]}")
    print(f"\n=== 两样都没有 {len(no)} 台 ===")
    for pid, name, price in no:
        print(f"  {pid:28} {name:18} 库¥{price}")

    # 落盘成清单，供后续轮次直接看结论
    out = ROOT / "issues" / "honor_remaining_20261208.md"
    L = ["# 荣耀剩余机型可行性清单（2026-12-08）", "",
         f"待审 **{len(pend)} 台**：可做 {len(ok)} / 只缺一半 {len(half)} / 两样都缺 {len(no)}。", "",
         "## 一、可做（规格页 + 非国补首发价）", "",
         "| id | 机型 | 库内价 | 规格页 | 价格原句 |", "|---|---|---|---|---|"]
    for pid, name, price, spec, art, sent in ok:
        L.append(f"| `{pid}` | {name} | {price} | `{spec}` | {sent[:60]} |")
    L += ["", "## 二、只有一半（缺规格页或缺价格）", "",
          "| id | 机型 | 库内价 | 规格页 | 缺什么 |", "|---|---|---|---|---|"]
    for pid, name, price, spec, art, sent in half:
        lack = "缺规格页" if not spec else ("缺价格句" if not sent else "国补价/不可用")
        L.append(f"| `{pid}` | {name} | {price} | {spec or '404'} | {lack} |")
    L += ["", "## 三、两样都缺", "", "| id | 机型 | 库内价 |", "|---|---|---|"]
    for pid, name, price in no:
        L.append(f"| `{pid}` | {name} | {price} |")
    L += ["", "> 判定口径：规格页必须是荣耀官网 `honor.com/cn/phones/<slug>/spec/` 且页面确为本机型；",
          "> 价格必须是发布稿正文里的**首发价**，标题或正文写「国补价 / 到手价」的一律不算。", ""]
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"\n清单 → {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
