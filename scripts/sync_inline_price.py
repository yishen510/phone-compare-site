"""把 data/phones.json 里的价格相关字段同步回 index.html 的内联数据。

为什么需要：索引页渲染用的是 index.html 里内联的 PHONE_DATA，
data/phones.json 只是审计留档。改了 JSON 不同步内联，页面看到的还是旧值。
（这次就踩了：来源改了，页面还链着旧链接。）

同步的字段只限价格口径，避免把其它差异一起带过去：
    priceCN / priceType / priceText / priceSource / priceStatus? / fieldAudit / auditStatus

用法：python scripts/sync_inline_price.py [--dry]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
DATA = ROOT / "data" / "phones.json"

# 只同步页面真正渲染的四个价格字段。
# fieldAudit 不能整块搬：内联里绝大多数记录已被裁剪成空数组（省体积），
# 整块写回会把 927KB 的页面撑到 2.3MB（实测过，已回滚）。
FIELDS = ["priceCN", "priceType", "priceText", "priceSource",
          # 准入是显式签核：三个标志必须和审计字段一起同步，否则页面显示"9/9"
          # 但排名 API 仍认为没过审，两套判断打架。
          "auditStatus", "verified", "eligibleForRanking", "eligibleForRecommendation",
          # 豁免要跟着走，否则前端按"缺项"处理，页面显示已通过但准入判不过
          "fieldExemptions"]
MARK = "window.PHONE_DATA="

def main():
    dry = "--dry" in sys.argv
    html = INDEX.read_text(encoding="utf-8")
    i = html.index(MARK) + len(MARK)
    j = html.index("[", i)
    inline, end = json.JSONDecoder().raw_decode(html, j)

    catalog = {r["id"]: r for r in json.loads(DATA.read_text(encoding="utf-8"))}
    changed = []

    for rec in inline:
        src = catalog.get(rec.get("id"))
        if not src:
            continue
        for k in FIELDS:
            if k in src and rec.get(k) != src.get(k):
                rec[k] = src.get(k)
                changed.append((rec["id"], k))
        # 准入机型必须在首屏内联里带完整 fieldAudit：
        # 排名判定 modelPassed 要逐字段查证据，缺了就只能在打开过详情后才有资格，
        # 表现为"首屏推荐里没有它、点过详情后又出现"这种不确定行为。
        # 媒体价档也要带上逐字段明细：前端 modelPassed 依赖它判断哪几项已核
        if src.get("auditStatus") in ("verified", "verified_press_price") and src.get("fieldAudit"):
            if rec.get("fieldAudit") != src["fieldAudit"]:
                rec["fieldAudit"] = src["fieldAudit"]
                changed.append((rec["id"], "fieldAudit(准入必需)"))

        # 内联若保留了审计条目（只有准入机型才留），同步价格那一条的来源与状态
        src_fa = [f for f in (src.get("fieldAudit") or []) if "价" in str(f.get("field", ""))]
        if src_fa and isinstance(rec.get("fieldAudit"), list):
            for f in rec["fieldAudit"]:
                if "价" in str(f.get("field", "")):
                    for k2 in ("sourceUrl", "status", "evidenceText"):
                        if f.get(k2) != src_fa[0].get(k2):
                            f[k2] = src_fa[0].get(k2)
                            changed.append((rec["id"], "fieldAudit." + k2))

    if not changed:
        print("内联与 JSON 已一致，无需同步")
        return

    for rid, k in changed:
        print(f"  {rid:24s} ← {k}")
    print(f"共 {len(changed)} 处")

    if dry:
        print("（--dry 未写回）")
        return

    new_json = json.dumps(inline, ensure_ascii=False, separators=(",", ":"))
    html = html[:j] + new_json + html[end:]
    INDEX.write_text(html, encoding="utf-8")
    print("已写回 index.html")

if __name__ == "__main__":
    main()
