"""补 OPPO 18 台过审机型的影像细节（2026-12-12）。

这批的 source 全是 oppo.com 官方规格页，但字段只抽到像素与镜头类型，
官网页面其实列了 ƒ 值、等效焦距、镜片数、OIS —— 属于「只抽了一半」。

取数方式：oppo.com 的 specs 页是 SPA，curl 只拿到 19KB 骨架，
用 _jst/dump_many.js 一次性渲染 18 页落盘（_huawei_probe/oppo_specs/<id>.txt），
再按文本行解析。渲染产物不入库（.gitignore 已盖 _huawei_probe）。

页面写法与一加一致（行式）：
  5000 万像素广角摄像头：ƒ/1.8，等效焦距 21 毫米，七镜式镜头，支持 AF 自动对焦，支持两轴 OIS 防抖
  800 万像素超广角摄像头：ƒ/2.2，等效焦距 15 毫米，五镜式镜头，支持 AF 自动对焦，116° 广视角

处理：镜头行原文照抄，只规范化开头标签（主/广角摄像头 → 主摄；超广角/长焦摄像头 → 超广角/长焦）。
闸门：新串须含像素与 ƒ 值；旧串的镜头类型新串一个不能少。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
SRC_DIR = ROOT / "_huawei_probe" / "oppo_specs"
TODAY = "2026-12-12"

HEAD_BASES = ("后置", "前置", "后置摄像头", "前置摄像头")


def head_kind(x: str) -> str:
    """标题行判定：容许渲染带出的脚注数字（如「前置3」）。"""
    base = re.sub(r"\s*\d+$", "", x).strip()
    return base if base in HEAD_BASES else ""


LABMAP = {"主": "主摄", "广角": "主摄", "主摄": "主摄", "超广角": "超广角",
          "长焦": "长焦", "潜望式长焦": "长焦", "人像": "人像", "微距": "微距", "黑白": "黑白", "超长焦": "超长焦"}


def is_lens(x: str) -> bool:
    """镜头行：以像素数开头、含「摄像头/镜头」且带 ƒ 值或 FOV。
    OPPO 有的机型不写「摄像头」而写「5000 万主摄镜头」，所以两者都认。"""
    if not re.match(r"^\d+(?:\.\d+)?\s*[万亿]", x):
        return False
    if "摄像头" not in x and "镜头" not in x:
        return False
    return bool(re.search(r"[ƒf]\s*/?\s*\d|FOV", x))


def norm_label(line: str) -> str:
    # 「5000 万像素广角摄像头：…」「5000 万主摄镜头：…」「2 亿像素长焦摄像头：…」
    m = re.match(r"^(\d+(?:\.\d+)?)\s*([万亿])(?:像素)?\s*"
                 r"(主摄|主|广角|超广角|超长焦|长焦|潜望式长焦|潜望|人像|微距|黑白|超清)?\s*(?:摄像头|镜头)\s*[：:]\s*", line)
    if m:
        unit = "亿像素" if m.group(2) == "亿" else "万像素"
        kind = LABMAP.get(m.group(3) or "", "")
        return f"{m.group(1)} {unit}{kind}：" + line[m.end():]
    # 「广角摄像头：4800 万像素，…」标签在前的写法
    line = re.sub(r"^(主|广角)摄像头\s*[：:]\s*", "主摄：", line)
    line = re.sub(r"^超广角摄像头\s*[：:]\s*", "超广角：", line)
    line = re.sub(r"^长焦摄像头\s*[：:]\s*", "长焦：", line)
    return line.strip()


def camera_of(lines: list[str]) -> tuple[str, str]:
    rear = next((k for k, x in enumerate(lines) if head_kind(x) in ("后置", "后置摄像头")), None)
    if rear is None:
        raise SystemExit("[中止] 页面没有「后置」段")
    # 有的页面把前置写在前面（如 Find 系列老页），所以从后置往后找最近的一个前置
    front = next((k for k in range(rear + 1, min(rear + 60, len(lines))) if head_kind(lines[k]) in ("前置", "前置摄像头")), None)
    end = front if front else len(lines)

    lens = [x for x in lines[rear + 1 : end] if is_lens(x)]
    lens = list(dict.fromkeys(norm_label(x) for x in lens))

    f_px = ""
    if front is not None:
        for x in lines[front + 1 : min(front + 8, len(lines))]:
            if re.search(r"\d+\s*[万亿]像素", x):
                f_px = x.strip()
                break
        # 去掉「外屏：」这类前缀，但只在「非数字前缀 + 冒号」时动手（曾经写成 .*?(?=\d) 吃掉了像素首位）
        f_px = re.sub(r"^[^\d]{1,8}[：:]\s*(?=\d)", "", f_px)
        f_px = re.sub(r"^([\d.]+\s*[万亿]像素)摄像头\s*[：:]", r"\1：", f_px)

    parts = lens + ([f"前置 {f_px}"] if f_px else [])
    text = "；".join(parts)
    ev = "官网 specs 页（渲染后）「后置」段原文：" + "｜".join(lens + ([f"前置：{f_px}"] if f_px else []))
    return text, ev


def classes(s: str) -> set[str]:
    got = set()
    for k in ("超广角", "长焦", "前置"):
        if k in s:
            got.add(k)
    if "主摄" in s or "广角" in s or "主" in s:
        got.add("主摄")
    return got


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by = {r["id"]: r for r in recs}
    staged = []

    for path in sorted(SRC_DIR.glob("*.txt")):
        rid = path.stem
        r = by.get(rid)
        if not r:
            print(f"[跳过] 库里没有 {rid}")
            continue
        lines = [x.strip() for x in path.read_text(encoding="utf-8").split("\n") if x.strip()]
        text, ev = camera_of(lines)
        old = r.get("camera") or ""
        if not re.search(r"\d+\s*[万亿]像素", text) or not re.search(r"[ƒf]\s*/?\s*\d", text):
            raise SystemExit(f"[中止] {rid} 抽出的串缺像素或光圈：{text[:80]}")
        lost = classes(old) - classes(text)
        if lost:
            raise SystemExit(f"[中止] {rid} 新串丢了 {lost}\n  旧：{old}\n  新：{text}")
        if text == old:
            continue
        staged.append((rid, r, old, text, ev))

    for rid, r, old, text, ev in staged:
        print("=" * 72)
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
        r["auditNotes"] = (r.get("auditNotes") or []) + [
            f"{TODAY} 影像字段原为「{old}」（只有像素与类型），按官网 specs 页后置段补齐 "
            f"ƒ 值/等效焦距/镜片数/防抖，镜头行原文照抄、仅规范化开头标签；来源未变（{r.get('source')}）"]

    if apply_now:
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写盘 {len(staged)} 台")
    else:
        print(f"\n[预演] {len(staged)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
