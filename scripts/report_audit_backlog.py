"""生成「待补核验清单」：按价位段列出候选机型、当前已核项、缺哪些字段。

为什么要有：493 台里绝大多数缺 5 项以上，人工核验必须有序。
排序规则是"离达标最近的先做"——差 2 项的补完就是一台可上榜机型。

用法：
    python scripts/report_audit_backlog.py                 # 默认两个价位段
    python scripts/report_audit_backlog.py 3000 3999 5000 5999
输出：reports/audit-backlog.md（同时打印摘要）
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "phones.json"
OUT = ROOT / "reports" / "audit-backlog.md"

REQUIRED = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
SHORT = {"屏幕": "屏幕", "处理器": "处理器", "影像": "影像", "电池": "电池", "充电": "充电",
         "重量": "重量", "容量组合": "容量", "正式发布/开售日期": "日期", "官方首发起售价": "价格"}
VERIFIED = "verified_official_page_reviewed"
TARGET_PER_BAND = 5


def coverage(rec):
    """返回 (已核数量, 缺的字段全名列表)"""
    status = {f.get("field"): f.get("status") for f in (rec.get("fieldAudit") or [])}
    ok = [f for f in REQUIRED if status.get(f) == VERIFIED]
    miss = [f for f in REQUIRED if status.get(f) != VERIFIED]
    return len(ok), miss


def main():
    args = sys.argv[1:]
    if args and len(args) % 2 == 0:
        pairs = [(int(args[i]), int(args[i + 1])) for i in range(0, len(args), 2)]
    else:
        # 默认覆盖全部价位段：榜单要能回答"任何预算买什么"
        pairs = [(0, 2999), (3000, 3999), (4000, 4999), (5000, 5999), (6000, 999999)]

    rows = json.loads(DATA.read_text(encoding="utf-8"))
    lines = ["# 待补核验清单", "",
             "按「离达标最近」排序：差 1–2 项的优先补，补完即可上榜。", ""]
    summary = []

    for lo, hi in pairs:
        band = [r for r in rows if r.get("priceCN") and lo <= float(r["priceCN"]) <= hi]
        gated = [r for r in band if r.get("auditStatus") == "verified"]
        scored = []
        for r in band:
            n, miss = coverage(r)
            scored.append((n, miss, r))
        scored.sort(key=lambda x: (-x[0], float(x[2]["priceCN"])))
        need = max(0, TARGET_PER_BAND - len(gated))

        if hi >= 999999:
            title = f"¥{lo:,} 以上" if lo else "全部价位"
        else:
            title = f"¥{lo:,}–{hi:,}"
        lines += [f"## {title}", "",
                  f"库内 {len(band)} 台，已过审 {len(gated)} 台，距目标（{TARGET_PER_BAND} 台）还差 **{need} 台**。", ""]
        if gated:
            lines += ["已过审：" + "、".join(r["name"] for r in gated), ""]

        # 只列"还没过审"的：已过审机型（含豁免放行的）再列进候选表，
        # 会让人以为它还差几项，其实已经能上榜了。
        pick = [s for s in scored if s[0] > 0 and s[2].get("auditStatus") != "verified"][:8]
        lines += ["| 机型 | 价格 | 已核 | 缺项 | 建议 |", "| --- | --- | --- | --- | --- |"]
        for n, miss, r in pick:
            if n == 9:
                advice = "已达标，待签核"
            elif n >= 7:
                advice = "优先补 ★"
            elif n >= 5:
                advice = "次批"
            else:
                advice = "成本高"
            exempt = {e.get("field") for e in (r.get("fieldExemptions") or [])}
            parts = []
            for m in miss:
                parts.append(SHORT[m] + ("(豁免)" if m in exempt else ""))
            miss_txt = "、".join(parts) or "—"
            lines.append(f"| {r['name']} | ¥{int(float(r['priceCN'])):,} | {n}/9 | {miss_txt} | {advice} |")
        lines.append("")
        summary.append((title, len(band), len(gated), need, pick[:3]))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    for title, total, gated, need, top in summary:
        print(f"{title}：库内 {total} 台，已过审 {gated} 台，还差 {need} 台")
        for n, miss, r in top:
            print(f"   {n}/9  {r['name']}  ¥{int(float(r['priceCN'])):,}  缺 {'、'.join(SHORT[m] for m in miss)}")
    print(f"\n清单写入 {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
