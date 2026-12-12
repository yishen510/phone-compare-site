"""给新入库的 10 台荣耀补 specs 参数表（2026-12-13）。

为什么单独一步：`split_detail_data.py` 只会处理带 specs 的记录，没有 specs 的记录
详情页参数表是空的，而且推荐打分依赖 specs（屏幕尺寸/最大像素）。所以入库后必须补。

数据全部取自同一份渲染文本（_huawei_probe/honor10_specs/），不引入新来源。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_honor10_20261213 as A  # noqa: E402

TODAY = "2026-12-13"
IDS = list(A.SPECS.keys())


def specs_of(L: list[str], rec: dict, meta: dict) -> list[dict]:
    v = A.values

    def join(label: str, sep: str = "；") -> str:
        return sep.join(v(L, label))

    size = " / ".join(v(L, "屏幕尺寸"))
    res = " / ".join(v(L, "屏幕分辨率"))
    bright = join("屏幕亮度", " · ")
    eye = join("屏幕护眼", "、")
    refresh = ""
    for x in v(L, "屏幕显示"):
        m = re.search(r"\d+\s*~\s*\d+\s*Hz[^，。]*刷新率", x)
        if m:
            refresh = m.group(0)
            break

    rear_lab = [i for i, x in enumerate(L) if x == "后置摄像头"]
    rear = []
    if len(rear_lab) >= 2:
        for j in range(rear_lab[1] + 1, min(rear_lab[1] + 8, len(L))):
            y = L[j]
            if y in A.LABELS or y.startswith("备注"):
                break
            rear.append(y.strip("。；"))
    front_lab = [i for i, x in enumerate(L) if x == "前置摄像头"]
    front = []
    if len(front_lab) >= 2:
        for j in range(front_lab[1] + 1, min(front_lab[1] + 4, len(L))):
            y = L[j]
            if y in A.LABELS or y.startswith("备注"):
                break
            front.append(y.strip("。；"))

    dims = " × ".join(x for x in (A.first(L, "长度"), A.first(L, "宽度"), A.first(L, "厚度")) if x)
    ip = join("防尘抗水")
    os_ = A.first(L, "操作系统")

    items = [
        ["上市时间", rec["launchDateDisplay"] + ("（荣耀官网发布稿）" if meta["news"] else "（官网未公布）")],
        ["屏幕", f"{size} {A.first(L, '屏幕类型')} · {res}" + (f" · {bright}" if bright else "")],
        ["屏幕刷新率", refresh or "官方规格页未单独列出刷新率参数"],
        ["屏幕护眼", eye or "官方规格页未单独列出"],
        ["处理器", A.first(L, "CPU型号") + "（" + "，".join(
            x for x in (A.first(L, "CPU核数"), A.first(L, "CPU主频"), A.first(L, "GPU")) if x) + "）"],
        ["后置摄像头", "；".join(rear)],
        ["前置摄像头", "；".join(front)],
        ["防抖模式", join("防抖模式") or "官方规格页未列出"],
        ["电池", A.first(L, "电池容量")],
        ["充电", rec["charging"]],
        ["尺寸与重量", f"{dims} · {rec['weight']}"],
        ["存储组合", rec["storage"] + "（官网规格页列出）"],
        ["防尘抗水", ip or "官方规格页未列出"],
        ["操作系统", os_ or "官方规格页未列出"],
        ["官方定位", rec["type"]],
    ]
    return [{"group": "官方规格（已核验字段）", "items": items}]


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(A.CATALOG.read_text(encoding="utf-8"))
    by = {r["id"]: r for r in recs}
    n = 0
    for rid in IDS:
        r, meta = by.get(rid), A.SPECS[rid]
        if not r:
            print(f"[跳过] {rid} 不在库")
            continue
        L = A.lines_of(A.SPEC_DIR / f"{meta['slug']}.txt")
        r["specs"] = specs_of(L, r, meta)
        r["specSource"] = A.HOST + f"/cn/phones/{meta['slug']}/spec/"
        r["specSourceName"] = "荣耀官网产品规格页"
        r["specFieldCount"] = len(r["specs"][0]["items"])
        r["specCollectedAt"] = TODAY
        n += 1
        print(f"[ok] {rid} items={r['specFieldCount']}")
    if apply_now:
        A.CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写入 {n} 台的 specs")
    else:
        print(f"\n[预演] {n} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
