"""vivo / iQOO 影像字段补齐（2026-12-14）。

这 43 台的 camera 只有「5000万像素蔡司主摄 + 6400万像素长焦」这类像素与镜头名，
没有光圈、焦距、防抖。官网参数页其实都有：
  后置摄像头像素  5000万像素蔡司超感光大底主摄
  后置摄像头光圈  f/1.68（蔡司2亿超级主摄）
  防抖类型        后置主摄和长焦摄像头支持OIS防抖…
  变焦模式        后置长焦摄像头最大支持100x数字变焦

取数：先由 _jst/dump_variant.js 点「规格参数」页签渲染落盘（_huawei_probe/vivoimg/<slug>.txt）。
      老机型用 /vivo/param/<slug>，新机型用 /vivo/<slug>/param，两种路径都能取到同一张表。

闸门：
  1. 新串必须含旧串里出现过的每一个像素数（万/亿 都算），否则中止——补细节不能丢像素；
  2. 新串必须含 f/ 光圈，否则等于没挖到；
  3. 同一 slug 对应多条记录时跳过（参数页只描述一台，串给另一台就是造数据）。

用法：python scripts/enrich_vivo_camera_20261214.py [--apply]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
SRC = ROOT / "_huawei_probe" / "vivoimg"
TODAY = "2026-12-14"

LABELS = {
    "物理规格", "高度", "宽度", "厚度", "重量", "建议零售价", "上市时间", "处理器", "CPU型号",
    "CPU核心数", "CPU主频", "CPU位数", "CPU制程", "GPU（图形处理器）型号", "存储",
    "运行内存（RAM）", "机身存储（ROM）", "RAM类型", "ROM类型", "电池信息", "电池容量",
    "充电规格", "电池类型", "OTG反向充电", "屏幕显示", "尺寸（英寸）", "屏幕比例", "屏占比",
    "分辨率", "屏幕色彩", "HDR技术", "对比度", "屏幕材质", "刷新率", "触摸屏", "色彩饱和度",
    "拍摄功能", "前置摄像头像素", "前置摄像头光圈", "后置摄像头数量", "后置摄像头像素",
    "后置摄像头光圈", "后置闪光灯", "传感器", "防抖类型", "自动对焦", "变焦模式",
    "网络参数", "网络类型", "网络频段", "SIM卡类型", "双卡", "音乐与音响", "音频支持格式",
    "视频支持格式", "铃声", "连接与传输", "WiFi", "蓝牙", "USB接口", "耳机接口", "无线投屏",
    "其他", "内置应用", "服务特色", "包装清单", "机身接口",
}


def lines_of(p: Path) -> list[str]:
    return [re.sub(r"\s+", " ", x).strip() for x in p.read_text(encoding="utf-8").split("\n") if x.strip()]


def vals(L: list[str], label: str, limit: int = 8) -> list[str]:
    for i, x in enumerate(L):
        if x == label:
            out = []
            for j in range(i + 1, min(i + limit, len(L))):
                if L[j] in LABELS:
                    break
                out.append(L[j])
            return out
    return []


def px_tokens(s: str) -> set[str]:
    return {m.group(1) + m.group(2) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(万|亿)", s)}


def split_lenses(px_lines: list[str]) -> list[str]:
    """vivo/iQOO 后置像素有两种写法：一镜一行，或一格写三镜用「+」连接（iQOO 13）。"""
    out: list[str] = []
    for x in px_lines:
        for part in re.split(r"[+＋]", x):
            part = part.strip(" ；;")
            if re.search(r"\d+\s*[万亿]", part):
                out.append(part)
    return out


def build_camera(L: list[str]) -> tuple[str, str] | None:
    px_lines = [x for x in vals(L, "后置摄像头像素", 8) if re.search(r"\d+\s*[万亿]", x)]
    ap_lines = [x for x in vals(L, "后置摄像头光圈", 8) if "f/" in x]
    if not px_lines:
        return None
    lenses = split_lenses(px_lines)
    fvals = re.findall(r"f/[\d.]+", "，".join(ap_lines))
    if len(lenses) == len(fvals):
        rear = "；".join(f"{p}（{f}）" for p, f in zip(lenses, fvals))
    elif lenses:
        rear = "；".join(lenses) + (f"（{'，'.join(fvals)}）" if fvals else "")
    else:
        return None

    fpx = "；".join(vals(L, "前置摄像头像素", 2))
    fap = "；".join(vals(L, "前置摄像头光圈", 2))
    front = f"{fpx}（{fap}）" if fpx and fap else fpx
    stab = "；".join(vals(L, "防抖类型", 1))
    camera = f"后置 {rear}" + (f"；前置 {front}" if front else "") + (f"；防抖 {stab}" if stab else "")
    ev = "｜".join(px_lines + ap_lines + ([f"前置 {fpx}（{fap}）"] if fpx else []) + ([f"防抖 {stab}"] if stab else []))
    return camera, ev


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in recs}

    # 一页多版本的三个页面：默认页签就是标准版（已用 V2 型号与价格核对过），
    # 手工指定记录与文件，避免「一页多记录」被整体跳过。
    MANUAL = {
        "iqoo-neo11": "iqooneo11.txt",              # V2520A 3599 起 = 标准版
        "iqoo-z9-turbo-std": "iqooz9turbo.txt",     # V2352A 1999 起 = 标准版
        "vivo-z14061405721": "x80pro.txt",          # V2185A 骁龙版；天玑9000版未单独切出，本轮不动
    }

    slug_ids: dict[str, list[str]] = {}
    for r in recs:
        m = re.search(r"/vivo/(?:param/)?([a-z0-9]+)/?(?:param)?/?$", (r.get("source") or ""))
        if m:
            slug_ids.setdefault(m.group(1), []).append(r["id"])

    tasks: list[tuple[str, Path]] = [(rid, SRC / f) for rid, f in MANUAL.items() if rid in by_id]
    for p in sorted(SRC.glob("*.txt")):
        ids = [i for i in slug_ids.get(p.stem, []) if i in by_id]
        if len(ids) == 1 and ids[0] not in MANUAL:
            tasks.append((ids[0], p))

    staged, skipped = [], []
    for rid, p in tasks:
        r = by_id[rid]
        old = r.get("camera") or ""
        if not p.exists():
            skipped.append((p.stem, [rid], "文件缺失"))
            continue
        got = build_camera(lines_of(p))
        if not got:
            skipped.append((p.stem, [rid], "页面无后置像素信息"))
            continue
        cam, ev = got
        if "f/" not in cam:
            skipped.append((p.stem, [rid], "新串无光圈"))
            continue
        lost = px_tokens(old) - px_tokens(cam)
        if lost:
            skipped.append((p.stem, [rid], f"新串丢像素 {sorted(lost)}"))
            continue
        if cam == old:
            continue
        staged.append((r, old, cam, ev))

    for r, old, cam, ev in staged:
        print("=" * 70)
        print(f"{r['id']}  {r['name']}  ({len(old)} → {len(cam)} 字)")
        print(f"  旧：{old[:80]}")
        print(f"  新：{cam[:140]}")
    for slug, ids, why in skipped:
        print(f"[跳过] {slug} {ids} —— {why}")

    if apply_now:
        for r, old, cam, ev in staged:
            r["camera"] = cam
            for f in r.get("fieldAudit") or []:
                if f.get("field") == "影像":
                    f["value"] = cam
                    f["valueAtAudit"] = cam
                    f["evidenceText"] = ("官网参数页「拍摄功能」段：" + ev)[:900]
            r["auditNotes"] = (r.get("auditNotes") or []) + [
                f"{TODAY} 影像字段原只有像素与镜头名，按官网参数页补齐光圈/前置/防抖；来源页未变"]
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写入 {len(staged)} 台")
    else:
        print(f"\n[预演] 可写入 {len(staged)} 台，跳过 {len(skipped)} 台；加 --apply 写盘")
    return 0




if __name__ == "__main__":
    sys.exit(main())
