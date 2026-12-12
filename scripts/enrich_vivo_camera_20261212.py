"""把 29 台 vivo / iQOO 的影像字段从「只有像素数」补到「像素 + 光圈 + 变焦/防抖」。

原来这些机器的 camera 就一句「5000万像素；前置 800万像素」，
而 vivo 官方参数页其实写得很细（后置摄像头数量 / 像素 / 光圈 / 变焦模式 / 前置像素 / 前置光圈）。

数据源没变（还是记录里那条 source，vivo.com.cn/vivo/param/<slug>），
只是把同一页里已经渲染下来的字段重新拼一次，所以来源与可信度都不受影响。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
PAGES = ROOT / "_huawei_probe" / "vivo_pages"

TODAY = "2026-12-12"
DRY = "--dry" in sys.argv

LABELS = ["后置摄像头像素", "后置摄像头光圈", "后置闪光灯", "后置摄像头数量", "传感器", "自动对焦",
          "变焦模式", "拍摄模式", "防抖类型", "前置摄像头像素", "前置摄像头光圈", "前置摄像头", "后置摄像头", "拍摄功能"]


def field_of(text: str, label: str) -> str:
    """取“标签 值”里的值，截到下一個已知标签为止。vivo 参数页是纯文本表，标签可当分隔符。"""
    i = text.find(label)
    if i < 0:
        return ""
    rest = text[i + len(label):]
    cut = len(rest)
    for lab in LABELS:
        j = rest.find(" " + lab)
        if 0 < j < cut:
            cut = j
    seg = rest[:cut].strip(" :：")
    return re.sub(r"\s+", " ", seg)[:120]


def build(text: str) -> tuple[str, str]:
    rear_px = field_of(text, "后置摄像头像素")
    rear_ap = field_of(text, "后置摄像头光圈")
    zoom = field_of(text, "变焦模式")
    stab = field_of(text, "防抖类型")
    front_px = field_of(text, "前置摄像头像素")
    front_ap = field_of(text, "前置摄像头光圈")
    count = field_of(text, "后置摄像头数量")

    parts = []
    if rear_px:
        tail = f"（{rear_ap}）" if rear_ap else ""
        parts.append(f"后置{count and (' ' + count) or ''} {rear_px}{tail}")
    if stab:
        st = stab.split("前置")[0].strip(" ，,")
        if st and len(st) <= 60 and st.upper() not in ("NA", "N/A", "无", "-", "不支持", "无防抖"):
            parts.append(st)
    if zoom:
        z = zoom.split("前置")[0].strip()
        if z:
            parts.append(z)
    if front_px:
        tail = f"（{front_ap}）" if front_ap else ""
        parts.append(f"前置 {front_px}{tail}")
    text_out = "；".join(parts)
    ev = "参数页原文：" + "｜".join(
        f"{k}={v}" for k, v in (("后置摄像头数量", count), ("后置摄像头像素", rear_px),
                                ("后置摄像头光圈", rear_ap), ("防抖类型", stab), ("变焦模式", zoom),
                                ("前置摄像头像素", front_px), ("前置摄像头光圈", front_ap)) if v)
    return text_out, ev


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r.get("id"): r for r in records}
    done = 0
    skipped = []
    for page in sorted(PAGES.glob("*.txt")):
        rid = page.stem
        r = by_id.get(rid)
        if not r:
            continue
        raw = re.sub(r"\s+", " ", page.read_text(encoding="utf-8", errors="ignore"))
        new, ev = build(raw)
        old = str(r.get("camera") or "")
        # 闸门：新串要比旧串信息更多，且不能丢掉旧的像素数字
        # 页面常写「800 万超广角」不带「像素」二字，比较时两边都放宽
        old_px = set(re.findall(r"(\d{3,4})\s*万", old))
        new_px = set(re.findall(r"(\d{3,4})\s*万", new))
        if not new or "万像素" not in new:
            skipped.append((rid, "页面抽不到像素"))
            continue
        if old_px and not old_px <= new_px:
            skipped.append((rid, f"新串缺少旧像素 {sorted(old_px - new_px)}"))
            continue
        if len(new) <= len(old):
            skipped.append((rid, "新串没更长"))
            continue
        if not DRY:
            r["camera"] = new
            for f in r.get("fieldAudit") or []:
                if f.get("field") == "影像":
                    f["value"] = new
                    f["valueAtAudit"] = new
                    f["evidenceText"] = ev
            r["auditNotes"] = (r.get("auditNotes") or []) + [
                f"{TODAY} 影像字段原为「{old}」，本轮按同一 vivo 参数页补全像素/光圈/变焦，来源未变"]
        done += 1
        print(f"[ok] {rid}: {old} → {new[:88]}")

    for rid, why in skipped:
        print(f"[跳过] {rid}: {why}")
    print(f"\n共补 {done} 台" + ("（dry run）" if DRY else ""))
    if not DRY and done:
        CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        print("已写入 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
