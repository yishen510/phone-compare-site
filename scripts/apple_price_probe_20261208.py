#!/usr/bin/env python3
"""Apple 价格探针：找出各代 iPhone 的官方新闻稿并抽取起售价（dry-run）。

Apple 官网产品页已不放价（RMB 0 命中），价格只在 newsroom 新闻稿里。
新闻稿 slug 规律不稳定（有的带 `-cn` 后缀、有的不带），所以用候选矩阵逐个探：
  apple-{debuts|unveils|introduces}-iphone-{N}-[and-iphone-{N}-plus|mini]
  apple-{debuts|unveils|introduces}-iphone-{N}-pro-and-iphone-{N}-pro-max
  ... 再各加一次 `-cn`
命中条件：200 且正文出现「RMB」与对应机型名。
"""
from __future__ import annotations

import re
import sys
import urllib.request
from html import unescape

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
BASE = "https://www.apple.com.cn/newsroom/"

# (代号, 年份集合, 机型主名)
GENS = [
    ("13", ["2021"], "iphone-13"),
    ("14", ["2022"], "iphone-14"),
    ("15", ["2023"], "iphone-15"),
    ("16", ["2024"], "iphone-16"),
    ("17", ["2025"], "iphone-17"),
    ("18", ["2026"], "iphone-18"),
]

VERBS = ["debuts", "unveils", "introduces", "announces"]


def fetch(url: str) -> str | None:
    try:
        req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read().decode("utf-8", "ignore")
    except Exception:  # noqa: BLE001
        return None
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", body)))


def main() -> int:
    found = {}
    for gen, years, base in GENS:
        for year in years:
            for month in ("09", "02", "03"):
                for verb in VERBS:
                    for suffix, tag in (
                        (f"-{base}-pro-and-{base}-pro-max", "pro-max"),
                        (f"-{base}-pro-and-{base}-pro-max-cn", "pro-max-cn"),
                        (f"-{base}-and-{base}-plus", "plus"),
                        (f"-{base}-and-{base}-plus-cn", "plus-cn"),
                        (f"-{base}-and-{base}-mini", "mini"),
                        (f"-{base}-and-{base}-mini-cn", "mini-cn"),
                        (f"-{base}", "solo"),
                        (f"-{base}-cn", "solo-cn"),
                    ):
                        url = f"{BASE}{year}/{month}/apple-{verb}{suffix}/"
                        if url in found:
                            continue
                        txt = fetch(url)
                        if not txt or "RMB" not in txt:
                            continue
                        found[url] = txt
                        hits = re.findall(rf"(iPhone\s?{gen}[^。]{{0,40}}?RMB\s?[0-9,]+)", txt)
                        print(f"[命中] {year}/{month} {verb}{suffix}")
                        for h in hits[:3]:
                            print(f"        {h}")
                        break
                    else:
                        continue
                    break
                else:
                    continue
                break
            else:
                continue
            break
    print(f"\n累计命中文章 {len(found)} 篇")
    return 0


if __name__ == "__main__":
    sys.exit(main())
