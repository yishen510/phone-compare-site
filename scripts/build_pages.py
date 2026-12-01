#!/usr/bin/env python3
"""Build a minimal GitHub Pages artifact and fail closed on catalog/gate issues."""
from __future__ import annotations
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"


def main() -> None:
    catalog_path = ROOT / "data" / "phones.json"
    if not catalog_path.is_file():
        raise SystemExit("FAIL: data/phones.json missing")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    if not isinstance(catalog, list) or not catalog:
        raise SystemExit("FAIL: catalog must be a non-empty JSON array")
    for name in ("index.html", "phone-compare-demo.html"):
        path = ROOT / name
        if not path.is_file():
            raise SystemExit(f"FAIL: {name} missing")
        source = path.read_text(encoding="utf-8")
        if "<html" not in source.lower() or "</html>" not in source.lower():
            raise SystemExit(f"FAIL: {name} does not look like a complete HTML document")
        # index.html 必须内嵌数据；demo 页已改为跳转页，只要有跳转目标即可
        if name == "index.html" and "PHONE_DATA" not in source:
            raise SystemExit(f"FAIL: {name} does not contain embedded PHONE_DATA")
        if name == "phone-compare-demo.html" and "PHONE_DATA" not in source:
            if "location.replace" not in source and "http-equiv=\"refresh\"" not in source:
                raise SystemExit(f"FAIL: {name} 既没有数据，也不是跳转页")
    # Keep private QA data, scripts, API notes and source JSON out of the public artifact.
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in ("index.html", "phone-compare-demo.html", "api-config.js"):
        path = ROOT / name
        if not path.is_file():
            raise SystemExit(f"FAIL: {name} missing")
        shutil.copy2(path, OUT / name)
    # 爬虫与分享：robots / sitemap 缺了站点就只有主页一个入口
    for name in ("robots.txt", "sitemap.xml"):
        path = ROOT / name
        if path.is_file():
            shutil.copy2(path, OUT / name)

    # PWA：manifest / service worker / 图标，缺一个就不能"装到主屏"
    for name in ("manifest.webmanifest", "sw.js"):
        path = ROOT / name
        if not path.is_file():
            raise SystemExit(f"FAIL: {name} missing")
        shutil.copy2(path, OUT / name)
    icons_src = ROOT / "icons"
    if icons_src.is_dir():
        shutil.copytree(icons_src, OUT / "icons")

    # 详情数据按台拆分成 data/detail/，运行时按需拉取，必须一起进产物
    detail_src = ROOT / "data" / "detail"
    if detail_src.is_dir():
        shutil.copytree(detail_src, OUT / "data" / "detail")
    # Pages serves index.html at the project root; no API keys or raw audit files are copied.
    print(f"PASS: catalog={len(catalog)}; artifact files={sorted(p.name for p in OUT.iterdir())}")


if __name__ == "__main__":
    main()
