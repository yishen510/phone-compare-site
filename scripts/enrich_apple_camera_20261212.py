"""补全 10 台 iPhone 的影像字段（2026-12-12）。

问题：库里这 10 台的 camera 是「后置主摄 1200」这种被截断的串，来源页却是对的
（support.apple.com 技术规格），说明当年只是抽数没抽完 —— 页面上写得很全。
本轮从同一批 support 页重新抽取「摄像头」段，重建影像字段，不改任何来源。

抽取规则（按页面结构来，不猜）：
  「摄像头」标题后到「视频拍摄」之前是一个块，块里：
    第 1 行是系统概述（如「1200 万像素双摄系统：主摄及超广角」）
    含「光圈」「视角」的行是各镜头规格
    含「防抖」的行是防抖规格
  前面若另有「原深感摄像头」段，取它的首行作为前置。
"""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
PROBE = ROOT / "_huawei_probe"
CACHE = PROBE / "apple_spec_pages"
CACHE.mkdir(parents=True, exist_ok=True)

TODAY = "2026-12-12"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
TARGETS = {
    "apple-18p": "https://support.apple.com/zh-cn/148590",
    "apple-18pm": "https://support.apple.com/zh-cn/148591",
    "apple-17pm": "https://support.apple.com/zh-cn/125091",
    "apple-14pm": "https://support.apple.com/zh-cn/111846",
    "apple-17p": "https://support.apple.com/zh-cn/125090",
    "apple-13": "https://support.apple.com/zh-cn/111872",
    "apple-13mini": "https://support.apple.com/zh-cn/111873",
    "apple-14": "https://support.apple.com/zh-cn/111850",
    "apple-14plus": "https://support.apple.com/zh-cn/111854",
    "apple-15plus": "https://support.apple.com/zh-cn/111830",
}


def fetch(url: str) -> str:
    key = url.rstrip("/").split("/")[-1] + ".html"
    p = CACHE / key
    if not p.exists() or p.stat().st_size < 5000:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        raw = urllib.request.urlopen(req, timeout=30).read()
        p.write_bytes(raw)
    return p.read_bytes().decode("utf-8", "ignore")


def lines_of(h: str) -> list[str]:
    t = re.sub(r"<script[\s\S]*?</script>", " ", h)
    t = re.sub(r"<[^>]*>", "\n", t)
    t = html.unescape(t)
    return [re.sub(r"\s+", " ", x).strip() for x in t.split("\n") if x.strip()]


def camera_of(lines: list[str]) -> tuple[str, str]:
    try:
        i = lines.index("摄像头")
    except ValueError:
        raise SystemExit("[中止] 页面没有「摄像头」标题")
    j = next((k for k in range(i + 1, min(i + 60, len(lines))) if lines[k].startswith("视频拍摄")), i + 40)
    block = lines[i + 1 : j]

    head = block[0] if block else ""
    # 只收「镜头规格行」：以数字/主摄/超广角/长焦开头，且带光圈或视角。
    # 否则会把「Pro 级控制选项，可调节镜头光圈…」这种功能描述当成镜头。
    def is_lens(x: str) -> bool:
        if not ("光圈" in x or "视角" in x):
            return False
        if len(x) > 170:
            return False
        if any(w in x for w in ("功能", "控制选项")):
            return False
        return bool(re.match(r"^(\d|主摄|超广角|长焦|潜望|前置|融合式)", x)) or "万像素" in x[:14]

    def pri(x: str) -> int:
        if "主摄" in x:
            return 0
        if "超广角" in x:
            return 1
        if "长焦" in x:
            return 2
        return 3

    # 主摄必须排第一：iPhone 页面里「2 倍长焦」常写在主摄前面，直接取前 4 行会让卡片
    # 只剩长焦和超广角、把 4800 万主摄挤掉（15 Plus 就这样丢过一次）。
    seen, uniq = set(), []
    for x in sorted([x for x in block[1:] if is_lens(x)], key=pri):
        if x in seen:
            continue
        seen.add(x)
        uniq.append(x)
    lens = uniq[:4]
    stab = [x for x in block[1:] if "防抖" in x and "视频" not in x][:1]

    # 前置：优先在「摄像头」块之前的「原深感摄像头」段里找
    front = ""
    for k, x in enumerate(lines):
        if x.startswith("原深感摄像头") and k < i:
            cand = lines[k + 1] if k + 1 < len(lines) else ""
            if "万像素" in cand:
                front = cand
            break

    parts = [head] + lens + stab
    if front:
        parts.append(f"前置 {front}")
    text = "；".join(p for p in parts if p)
    ev = f'技术规格「摄像头」段原文：{head}｜' + "｜".join(lens + stab) + (f'｜前置：{front}' if front else "")
    return text, ev


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r.get("id"): r for r in records}
    todo = []
    for rid, url in TARGETS.items():
        r = by_id.get(rid)
        if not r:
            print(f"[跳过] 库里没有 {rid}")
            continue
        lines = lines_of(fetch(url))
        cam, ev = camera_of(lines)
        # 闸门：重建后的串必须真的变了，且含万像素
        if "万像素" not in cam:
            raise SystemExit(f"[中止] {rid} 抽出的影像串没有万像素：{cam[:60]}")
        if cam == r.get("camera"):
            print(f"[跳过] {rid} 未变化")
            continue
        todo.append((rid, cam, ev, url))

    for rid, cam, ev, url in todo:
        r = by_id[rid]
        old = r.get("camera")
        r["camera"] = cam
        for f in r.get("fieldAudit") or []:
            if f.get("field") == "影像":
                f["value"] = cam
                f["valueAtAudit"] = cam
                f["evidenceText"] = ev
                f["sourceUrl"] = url
        r["auditNotes"] = (r.get("auditNotes") or []) + [
            f"{TODAY} 影像字段原为截断串「{old}」，本轮按同一 support 页面「摄像头」段重建，来源未变"]
        print(f"[ok] {rid}: {old!r} → {cam[:76]}")

    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n共更新 {len(todo)} 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
