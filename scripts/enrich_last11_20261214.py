"""最后 11 台影像补齐（2026-12-14）：Samsung 2 / Honor 3 / Huawei 5（+ vivo 1 无法切版本，保留）。

三家页面三种写法，分别处理：
  Honor  5000万主摄：1/1.56英寸超感光元件、ƒ/1.9光圈、…（整行自带全部信息）
  Huawei 5000 万像素超感知摄像头（F1.8 光圈，RYYB 传感器）（整行自带，镜头名在括号前）
  Samsung 分辨率与光圈分两行：后置摄像头 - 分辨率 (多重) = 5000万像素+1000万像素+1200万像素
          后置摄像头 - 光圈 (多重) = F1.8 , F2.4 , F2.2 —— 按页面列示顺序逐位对应

闸门：新串必须保留旧串每个像素数，且必须含光圈写法（[ƒf]/ 或 F数字）。
Samsung 的「按顺序对应」在 auditNotes 里写明，避免以后被当成逐镜核验过的证据。

用法：python scripts/enrich_last11_20261214.py [--apply]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_honor10_20261213 as H  # noqa: E402  （复用荣耀页的 values 解析）

CATALOG = ROOT / "data" / "phones.json"
SRC = ROOT / "_huawei_probe" / "last11"
TODAY = "2026-12-14"
HONOR = {"honor-magic8", "honor-magic8-pro", "honor-magic7"}
HUAWEI = {"hua-m80pm", "huawei-changxiang-100-pro", "huawei-changxiang-100-pro-max",
          "huawei-changxiang-90", "huawei-changxiang-90-plus"}
SAMSUNG = {"sam-25", "sam-zf7"}


def lines_of(p: Path) -> list[str]:
    return [re.sub(r"\s+", " ", x).strip() for x in p.read_text(encoding="utf-8").split("\n") if x.strip()]


def px_tokens(s: str) -> set[str]:
    return {m.group(1) + m.group(2) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(万|亿)", s)}


def rear_block(L: list[str], head: str) -> list[str]:
    """取「后置摄像头」标签后的若干行（Honor/Huawei 都是标签后跟一整行镜头描述）。"""
    idx = [i for i, x in enumerate(L) if x == head]
    if not idx:
        return []
    out = []
    for j in range(idx[-1] + 1, min(idx[-1] + 9, len(L))):
        y = L[j]
        if y in H.LABELS or y.startswith("备注") or y in ("前置摄像头", "后置摄像头视频拍摄", "拍摄功能"):
            break
        if re.search(r"\d+\s*[万亿]", y):
            out.append(y.strip("。；"))
    return out


def front_line(L: list[str]) -> str:
    idx = [i for i, x in enumerate(L) if x == "前置摄像头"]
    if not idx:
        return ""
    for j in range(idx[-1] + 1, min(idx[-1] + 5, len(L))):
        y = L[j]
        if y in H.LABELS or y.startswith("备注"):
            break
        if re.search(r"\d+\s*[万亿]", y):
            return y.strip("。；")
    return ""


def build(rid: str, L: list[str], old: str = "") -> tuple[str, str, str]:
    """返回 (camera, evidence, 口径说明)。"""
    if rid in SAMSUNG:
        res = next((L[i + 1] for i, x in enumerate(L) if x == "后置摄像头 - 分辨率 (多重)"), "")
        ap = next((L[i + 1] for i, x in enumerate(L) if x == "后置摄像头 - 光圈 (多重)"), "")
        fpx = next((L[i + 1] for i, x in enumerate(L) if x == "前置摄像头 - 分辨率"), "")
        fap = next((L[i + 1] for i, x in enumerate(L) if x == "前置摄像头 - 光圈"), "")
        lenses = re.split(r"[+＋]", res)
        fvals = [x.strip() for x in ap.split(",")]
        if len(lenses) != len(fvals):
            raise SystemExit(f"[中止] {rid} 分辨率与光圈个数不一致：{res} / {ap}")
        # 规格页的分辨率行只有像素、没有「广角/长焦」类型；旧串里有类型，就按位合并回去，
        # 免得「补了光圈丢了镜头类型」。
        olds = [x.strip() for x in re.split(r"[+＋]", re.split(r"；前置", old)[0].replace("后置", ""))]
        olds = [x for x in olds if px_tokens(x)]
        if len(olds) == len(lenses) and len(olds) > 1:
            merged = []
            for seg, f in zip(olds, fvals):
                merged.append(seg[:-1] + f"，{f}）" if seg.endswith("）") else f"{seg}（{f}）")
            rear = "；".join(merged)
        else:
            rear = "；".join(f"{l.strip()}（{f}）" for l, f in zip(lenses, fvals))
        cam = f"后置 {rear}；前置 {fpx}（{fap}）"
        ev = f"分辨率：{res}｜光圈：{ap}｜前置：{fpx}（{fap}）"
        note = "三星页把分辨率与光圈分两行列示，此处按页面顺序逐位对应（非逐镜核验）"
        return cam, ev, note

    rear = rear_block(L, "后置摄像头")
    if not rear:
        raise SystemExit(f"[中止] {rid} 没有后置镜头行")
    front = front_line(L)
    cam = "后置 " + "；".join(rear) + (f"；前置 {front}" if front else "")
    ev = "｜".join(rear + ([f"前置：{front}"] if front else []))
    return cam, ev, ""


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in recs}
    staged, skipped = [], []

    for p in sorted(SRC.glob("*.txt")):
        rid = p.stem
        r = by_id.get(rid)
        if not r:
            skipped.append((rid, "库里没有"))
            continue
        old = r.get("camera") or ""
        try:
            cam, ev, note = build(rid, lines_of(p), old)
        except SystemExit as e:
            skipped.append((rid, str(e)))
            continue
        if not re.search(r"[ƒf]\s*/?\s*\d|\bF\d", cam):
            skipped.append((rid, "新串无光圈"))
            continue
        lost = px_tokens(old) - px_tokens(cam)
        if lost:
            skipped.append((rid, f"丢像素 {sorted(lost)}"))
            continue
        if cam == old:
            continue
        staged.append((r, old, cam, ev, note))

    for r, old, cam, ev, note in staged:
        print("=" * 72)
        print(f"{r['id']}  {r['name']}  ({len(old)} → {len(cam)} 字)")
        print(f"  旧：{old[:80]}")
        print(f"  新：{cam[:170]}")
        if note:
            print(f"  口径：{note}")
    for k, why in skipped:
        print(f"[跳过] {k} —— {why}")

    if apply_now:
        for r, old, cam, ev, note in staged:
            r["camera"] = cam
            for f in r.get("fieldAudit") or []:
                if f.get("field") == "影像":
                    f["value"] = cam
                    f["valueAtAudit"] = cam
                    f["evidenceText"] = ("官网规格页原文：" + ev)[:900]
            r["auditNotes"] = (r.get("auditNotes") or []) + [
                f"{TODAY} 影像字段补齐光圈/前置；来源页未变" + (f"；{note}" if note else "")]
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写入 {len(staged)} 台")
    else:
        print(f"\n[预演] 可写入 {len(staged)} 台，跳过 {len(skipped)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
