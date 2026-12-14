"""OPPO 18 台影像补齐（2026-12-14）。

复用 2026-12-12 那批的 OPPO 解析器（scripts/enrich_oppo_camera_20261212.py）：
oppo.com 规格页「摄像头」段固定是 后置 → 逐镜一行（含 f/ 与等效焦距）→ 前置一行。

本批只是换渲染落盘目录（_huawei_probe/oppoimg），逻辑与闸门完全一致：
  新串必须含 f/；旧串出现过的每一个像素数（万/亿）新串必须保留。

用法：python scripts/enrich_oppo_camera2_20261214.py [--apply]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import enrich_oppo_camera_20261212 as base  # noqa: E402

CATALOG = ROOT / "data" / "phones.json"
SRC = ROOT / "_huawei_probe" / "oppoimg"
TODAY = "2026-12-14"


def px_tokens(s: str) -> set[str]:
    return {m.group(1) + m.group(2) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(万|亿)", s)}


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in recs}
    staged, skipped = [], []

    for p in sorted(SRC.glob("*.txt")):
        r = by_id.get(p.stem)
        if not r:
            skipped.append((p.stem, "库里没有该 id"))
            continue
        lines = [x.strip() for x in p.read_text(encoding="utf-8").split("\n") if x.strip()]
        try:
            cam, ev = base.camera_of(lines)
        except SystemExit as e:
            skipped.append((p.stem, f"解析中止：{e}"))
            continue
        old = r.get("camera") or ""
        if not re.search(r"[ƒf]\s*/", cam):
            skipped.append((p.stem, "新串无光圈值"))
            continue
        lost = px_tokens(old) - px_tokens(cam)
        if lost:
            skipped.append((p.stem, f"新串丢像素 {sorted(lost)}"))
            continue
        if cam == old:
            continue
        staged.append((r, old, cam, ev))

    for r, old, cam, ev in staged:
        print("=" * 70)
        print(f"{r['id']}  {r['name']}  ({len(old)} → {len(cam)} 字)")
        print(f"  旧：{old[:80]}")
        print(f"  新：{cam[:150]}")
    for k, why in skipped:
        print(f"[跳过] {k} —— {why}")

    if apply_now:
        for r, old, cam, ev in staged:
            r["camera"] = cam
            for f in r.get("fieldAudit") or []:
                if f.get("field") == "影像":
                    f["value"] = cam
                    f["valueAtAudit"] = cam
                    f["evidenceText"] = ("官网 specs 页「后置」段原文：" + ev)[:900]
            r["auditNotes"] = (r.get("auditNotes") or []) + [
                f"{TODAY} 影像字段原只有像素与镜头类型，按官网 spec 页补齐 f 值/等效焦距/镜片数/防抖；来源页未变"]
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写入 {len(staged)} 台")
    else:
        print(f"\n[预演] 可写入 {len(staged)} 台，跳过 {len(skipped)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
