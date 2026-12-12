"""补一加剩余 5 台的影像细节（2026-12-12，第二批）。

五台分两种取数方式：
  一加 13 / 12 / 10 Pro —— 官网 specs 页静态可抓
  Ace 7 / Ace 7 Pro      —— specs 页是 SPA，curl 只拿到 51 行骨架，
                            先用 _jst/dump_variant.js 渲染成文本再解析

页面写法（行式）：
  一加 13：  5000 万像素主摄像头：ƒ/1.6，等效焦距 23 毫米，七镜式镜头，支持 AF，支持两轴 OIS
  一加 10 Pro：广角摄像头：4800 万像素，IMX789，1/1.43"，1.12μm，7P，光圈：f/1.8，OIS，等效焦距：23mm
  Ace 7：    2 亿像素广角摄像头：f/1.8，等效焦距 23 毫米，6P 镜头，支持 AF 自动对焦，支持两轴 OIS 防抖

处理原则：**镜头行原文照抄**，只把开头标签规范化
（主摄像头/广角摄像头 → 主摄；超广角摄像头 → 超广角；长焦摄像头 → 长焦），
不删传感器型号、不重排数值 —— 站内其它机型的字段也是这么来的，可回溯。

闸门：新串必须含「万像素」和 f 值；旧串里的镜头类型（超广角/长焦/前置/主摄或广角）
新串一个不能少，否则中止不写盘。

用法：python scripts/enrich_oneplus_camera2_20261212.py [--apply]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import enrich_oneplus_camera_20261212 as base  # noqa: E402  复用 fetch / lines_of

CATALOG = ROOT / "data" / "phones.json"
RENDER = ROOT / "_huawei_probe" / "oneplus_render"
TODAY = "2026-12-12"

# id -> (来源 URL, 渲染文本 or None)
TARGETS = {
    "op-13": ("https://www.oneplus.com/cn/13/specs", None),
    "op-12": ("https://www.oneplus.com/cn/12/specs", None),
    "op-10pro": ("https://www.oneplus.com/cn/10-pro/specs", None),
    "oneplus-ace7": ("https://www.oneplus.com/cn/ace-7/specs", RENDER / "ace7.txt"),
    "oneplus-ace7-pro": ("https://www.oneplus.com/cn/ace-7-pro/specs", RENDER / "ace7pro.txt"),
}

HEAD_REAR = ("后置摄像头", "后置")
HEAD_FRONT = ("前置摄像头", "前置")


def norm_label(line: str) -> str:
    # 「5000 万像素主摄像头：…」→「5000 万像素主摄：…」；「2 亿像素广角摄像头：…」同理
    line = re.sub(r"^(\d+\s*[万亿]像素)(主|广角)摄像头\s*[：:]", r"\1主摄：", line)
    line = re.sub(r"^(\d+\s*[万亿]像素)超广角摄像头\s*[：:]", r"\1超广角：", line)
    line = re.sub(r"^(\d+\s*[万亿]像素)长焦摄像头\s*[：:]", r"\1长焦：", line)
    # 「广角摄像头：4800 万像素，…」→「主摄：4800 万像素，…」
    line = re.sub(r"^(主|广角)摄像头\s*[：:]\s*", "主摄：", line)
    line = re.sub(r"^超广角摄像头\s*[：:]\s*", "超广角：", line)
    line = re.sub(r"^长焦摄像头\s*[：:]\s*", "长焦：", line)
    return line.strip()


def camera_of(lines: list[str]) -> tuple[str, str]:
    rear = next((k for k, x in enumerate(lines) if x in HEAD_REAR), None)
    if rear is None:
        raise SystemExit("[中止] 页面没有「后置/后置摄像头」段")
    front = next((k for k in range(rear + 1, len(lines)) if lines[k] in HEAD_FRONT), None)
    rear_end = front if front else len(lines)

    lens = [x for x in lines[rear + 1 : rear_end] if "摄像头" in x and re.search(r"\d+\s*[万亿]像素", x)]
    lens = list(dict.fromkeys(norm_label(x) for x in lens))

    f_px = ""
    if front is not None:
        for x in lines[front + 1 : min(front + 6, len(lines))]:
            if "万像素" in x:
                f_px = x.strip()
                break

    f_px = re.sub(r"^([\d.]+\s*[万亿]像素)摄像头\s*[：:]", r"\1：", f_px)
    parts = lens + ([f"前置 {f_px}"] if f_px else [])
    text = "；".join(parts)
    ev = "官网规格页原文：" + "｜".join(lens + ([f"前置：{f_px}"] if f_px else []))
    return text, ev


def classes(s: str) -> set[str]:
    got = set()
    if "超广角" in s:
        got.add("超广角")
    if "长焦" in s:
        got.add("长焦")
    if "前置" in s:
        got.add("前置")
    if "主摄" in s or "广角" in s or "主" in s:
        got.add("主摄")
    return got


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by = {r["id"]: r for r in recs}
    staged = []

    for rid, (url, rendered) in TARGETS.items():
        r = by.get(rid)
        if not r:
            raise SystemExit(f"[中止] 库里没有 {rid}")
        if rendered and rendered.exists():
            lines = [x.strip() for x in rendered.read_text(encoding="utf-8").split("\n") if x.strip()]
        else:
            lines = base.lines_of(base.fetch(url))
        text, ev = camera_of(lines)
        old = r.get("camera") or ""

        if not re.search(r"\d+\s*[万亿]像素", text) or not re.search(r"[ƒf]\s*/?\s*\d", text):
            raise SystemExit(f"[中止] {rid} 抽出的串缺像素或光圈：{text[:80]}")
        lost = classes(old) - classes(text)
        if lost:
            raise SystemExit(f"[中止] {rid} 新串丢了 {lost}\n  旧：{old}\n  新：{text}")
        if text == old:
            print(f"[同] {rid}")
            continue
        staged.append((rid, r, old, text, ev, url))

    for rid, r, old, text, ev, url in staged:
        print("=" * 70)
        print(f"{rid}  ({len(old)} → {len(text)} 字)")
        print(f"  旧：{old}")
        print(f"  新：{text}")
        if not apply_now:
            continue
        r["camera"] = text
        for f in r.get("fieldAudit") or []:
            if f.get("field") == "影像":
                f["value"] = text
                f["valueAtAudit"] = text
                f["evidenceText"] = ev[:1200]
                f["sourceUrl"] = url
        r["auditNotes"] = (r.get("auditNotes") or []) + [
            f"{TODAY} 影像字段原为「{old}」（只有像素与类型），按官网规格页相机段补齐 ƒ 值/等效焦距/镜片数/OIS，"
            f"镜头行原文照抄、仅规范化开头标签；来源未变（{url}）"]

    if apply_now:
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写盘 {len(staged)} 台")
    else:
        print(f"\n[预演] {len(staged)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
