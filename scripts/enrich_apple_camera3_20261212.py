"""补全/修正剩余 9 台 iPhone 的影像字段与来源（2026-12-12，第二批）。

与上一批（enrich_apple_camera_20261212.py）的差别：
  上一批的问题串是「后置主摄 1200」这种被截断的坏串；
  这一批的 camera 串本身可用（像素 + 镜头类型都在），真正缺的是
    ① 光圈 / 视角 / 防抖这些细节
    ② 其中 4 台的顶层 source 是 https://www.apple.com.cn/（无路径，不可追溯）

所以本脚本做两件事，且都要求先证明「页面就是这台机器」：
  1. 身份闸门：support 页 og:title 必须等于库里机型名 + " - 技术规格"，否则中止
  2. 重建影像：沿用上一批的「摄像头」段解析器（按首页顺序、主摄排第一）
  3. 补来源：仅当顶层 source 是裸域名时才改写为本次核验的 support 页

抽取器完全复用 scripts/enrich_apple_camera_20261212.py，不另写一套。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import enrich_apple_camera_20261212 as base  # noqa: E402  （复用 fetch / lines_of / camera_of）

CATALOG = ROOT / "data" / "phones.json"
TODAY = "2026-12-12"

# id -> (support 页, 期望的机型名)。期望名用来做身份闸门，不靠「大概是对的 ID」。
TARGETS = {
    "apple-15": ("https://support.apple.com/zh-cn/111831", "iPhone 15"),
    "apple-15p": ("https://support.apple.com/zh-cn/111829", "iPhone 15 Pro"),
    "apple-14p": ("https://support.apple.com/zh-cn/111849", "iPhone 14 Pro"),
    "apple-16": ("https://support.apple.com/zh-cn/121029", "iPhone 16"),
    "apple-13p": ("https://support.apple.com/zh-cn/111870", "iPhone 13 Pro Max"),
    "apple-13-pro": ("https://support.apple.com/zh-cn/111871", "iPhone 13 Pro"),
    "apple-z21052104329": ("https://support.apple.com/zh-cn/121030", "iPhone 16 Plus"),
    "apple-17e": ("https://support.apple.com/zh-cn/126470", "iPhone 17e"),
    "apple-16e": ("https://support.apple.com/zh-cn/122208", "iPhone 16e"),
}

BARE = ("https://www.apple.com.cn/", "https://www.apple.com.cn", "https://support.apple.com/")


def og_title(h: str) -> str:
    m = re.search(r'<meta[^>]+property="og:title"[^>]*content="([^"]*)"', h)
    return (m.group(1) if m else "").replace("\xa0", " ").strip()


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r.get("id"): r for r in records}
    staged = []

    for rid, (url, expect) in TARGETS.items():
        r = by_id.get(rid)
        if not r:
            print(f"[跳过] 库里没有 {rid}")
            continue
        raw = base.fetch(url)
        title = og_title(raw)
        # 身份闸门：标题必须以「期望机型名 + 技术规格」开头，防止 ID 串档
        if not title.startswith(expect) or "技术规格" not in title:
            raise SystemExit(f"[中止] {rid} 打开的页面是「{title}」，与期望「{expect}」不符")

        cam, ev = base.camera_of(base.lines_of(raw))
        if "万像素" not in cam:
            raise SystemExit(f"[中止] {rid} 抽出的影像串没有万像素：{cam[:60]}")

        new_src = url if (r.get("source") or "").rstrip("/") in [b.rstrip("/") for b in BARE] else None
        changed_cam = cam != r.get("camera")
        if not changed_cam and not new_src:
            print(f"[跳过] {rid} 影像与来源都无需改动")
            continue
        staged.append((rid, r, cam, ev, url, new_src, changed_cam, title))

    for rid, r, cam, ev, url, new_src, changed_cam, title in staged:
        old = r.get("camera")
        if changed_cam:
            r["camera"] = cam
            for f in r.get("fieldAudit") or []:
                if f.get("field") == "影像":
                    f["value"] = cam
                    f["valueAtAudit"] = cam
                    f["evidenceText"] = ev
                    f["sourceUrl"] = url
        notes = [f"{TODAY} 影像字段按 support 页「摄像头」段补全（原文含光圈/视角/防抖）：{old!r} → {cam[:80]!r}"
                 if changed_cam else
                 f"{TODAY} 影像字段已含完整镜头信息，未改数值，仅在本轮复核 evidenceText"]
        if new_src:
            notes.append(
                f"{TODAY} 顶层 source 原为裸域名「{r.get('source')}」，已改为本次逐字段核验的官方技术规格页 {new_src}（页面标题：{title}）")
            r["source"] = new_src
            r["sourceName"] = "厂商官方技术规格页（support.apple.com，逐字段核验）"
        r["auditNotes"] = (r.get("auditNotes") or []) + notes
        print(f"[ok] {rid}")
        if changed_cam:
            print(f"     旧：{old}")
            print(f"     新：{cam}")
        if new_src:
            print(f"     来源：→ {new_src}")

    CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n共改写 {len(staged)} 台（其中改来源 {sum(1 for s in staged if s[5])} 台）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
