"""把「ZOL 有、库里没有」的候选逐条拿去官网验证（2026-12-12）。

为什么要这一步：ZOL 一行常常是**配置变体**（如「畅享 90 256GB麒麟8系芯片」），
不是独立机型；也可能 ZOL 收了官网根本没有的型号。所以候选必须回官网验证。

判定分三档：
  official_confirmed —— 官网对应 URL 返回 200，且页面内容里出现机型关键词（强证据）
  official_page_only —— 官网对应 URL 返回 200，但页面是 SPA 骨架、抓不到关键词（页面存在，弱证据）
  not_found         —— 所有猜测的 URL 都 404（**不等于官网没有**，只等于猜不中 slug）

用法：python scripts/probe_missing_official.py [--min-pid 2050000]
输出：reports/missing_models_official_20261212.json
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "reports" / "missing_models_20261212.json"
OUT = ROOT / "reports" / "missing_models_official_20261212.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# 明显是「配置/卖点变体」而不是机型名的行，直接排除，别浪费请求
VARIANT = re.compile(r"\d+\s*(?:GB|TB)\s*[+＋/]|超长续航|巨鲸|金沙江|骁龙|天玑|麒麟|芯片|电池|屏幕|高刷|典藏版|联名")


def slug(s: str) -> str:
    s = s.lower().replace("+", " plus ")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def urls_for(brand: str, name: str) -> list[str]:
    s = slug(name)
    # 去掉可能的系列词重复，例如 "galaxy s26 fe" → "s26-fe"
    core = s[7:] if s.startswith("galaxy-") else s
    table = {
        "HUAWEI": [f"https://consumer.huawei.com/cn/phones/{s}/"],
        "Honor": [f"https://www.honor.com/cn/phones/honor-{s}/",
                  f"https://www.honor.com/cn/phones/{s}/"],
        "OPPO": [f"https://www.oppo.com/cn/smartphones/series-find-x/{s}/specs/",
                 f"https://www.oppo.com/cn/smartphones/series-find-n/{s}/specs/",
                 f"https://www.oppo.com/cn/smartphones/series-reno/{s}/specs/",
                 f"https://www.oppo.com/cn/smartphones/series-k/{s}/specs/",
                 f"https://www.oppo.com/cn/smartphones/series-a/{s}/specs/"],
        "vivo": [f"https://www.vivo.com.cn/vivo/{s.replace('-', '')}/param"],
        "iQOO": [f"https://www.vivo.com.cn/vivo/{s.replace('-', '')}/param"],
        "OnePlus": [f"https://www.oneplus.com/cn/{s}/specs"],
        "Samsung": [f"https://www.samsung.com.cn/smartphones/galaxy-{core}/",
                    f"https://www.samsung.com.cn/smartphones/{core}/"],
        "Xiaomi": [f"https://www.mi.com/product/{s}/"],
    }
    return table.get(brand, [])


def fetch(url: str) -> tuple[int, str]:
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=20)
        return r.status, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""


def main() -> int:
    min_pid = 2_050_000
    for i, a in enumerate(sys.argv):
        if a == "--min-pid":
            min_pid = int(sys.argv[i + 1])

    data = json.loads(SRC.read_text(encoding="utf-8"))
    items = [x for x in data["items"] if x["name"].strip()]
    items = [x for x in items if not VARIANT.search(x["name"])]
    items = [x for x in items if x["pid"] >= min_pid]
    print(f"待验证候选 {len(items)} 条（已排除配置变体与非近期 pid）")

    out = []
    for n, x in enumerate(items, 1):
        cands = urls_for(x["brand"], x["name"])
        verdict, hit_url, note = "not_found", "", ""
        tokens = [t for t in re.split(r"[\s\-]+", x["name"]) if len(t) >= 2][:3]
        for u in cands:
            code, body = fetch(u)
            if code == 200:
                ok = all(t in body for t in tokens) if body else False
                verdict = "official_confirmed" if ok else "official_page_only"
                hit_url = u
                break
        out.append({**x, "verdict": verdict, "url": hit_url})
        print(f"[{n}/{len(items)}] {x['brand']:8s}{x['name'][:26]:28s}{verdict}")

    body = {"minPid": min_pid, "count": len(out),
            "confirmed": [o for o in out if o["verdict"] == "official_confirmed"],
            "pageOnly": [o for o in out if o["verdict"] == "official_page_only"],
            "notFound": [o for o in out if o["verdict"] == "not_found"]}
    OUT.write_text(json.dumps(body, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n官网确认存在 {len(body['confirmed'])}、页面存在但抓不到关键词 {len(body['pageOnly'])}、"
          f"猜不中 URL {len(body['notFound'])}")
    print(f"明细 → {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
