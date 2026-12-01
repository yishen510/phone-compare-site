"""把「已核验字段数」写进 index.html 的内联数据。

为什么需要：内联数据里 489 台机型的 fieldAudit 已被裁剪成空数组（省体积），
所以前端算不出「这台核了几项」。卡片要显示「已核 2/9」，就得在构建期算好塞进去。

只存两个字段，控制体积：
    auditVerified       已核验的必需字段数量（0–9）
    auditVerifiedNames  已核字段的短名（仅在 >0 时写入）

用法：python scripts/sync_audit_summary.py [--dry]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
DATA = ROOT / "data" / "phones.json"
MARK = "window.PHONE_DATA="

# 与前端 REQUIRED_FIELDS 一一对应，审计记录里用的是全名
REQUIRED = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
SHORT = {
    "屏幕": "屏幕", "处理器": "处理器", "影像": "影像", "电池": "电池", "充电": "充电",
    "重量": "重量", "容量组合": "容量", "正式发布/开售日期": "发布日期", "官方首发起售价": "价格",
}
VERIFIED = "verified_official_page_reviewed"


def main():
    dry = "--dry" in sys.argv
    html = INDEX.read_text(encoding="utf-8")
    i = html.index(MARK) + len(MARK)
    j = html.index("[", i)
    inline, end = json.JSONDecoder().raw_decode(html, j)
    catalog = {r["id"]: r for r in json.loads(DATA.read_text(encoding="utf-8"))}

    changed = 0
    for rec in inline:
        src = catalog.get(rec.get("id"))
        if not src:
            continue
        ok = [f for f in (src.get("fieldAudit") or [])
              if f.get("status") == VERIFIED and f.get("field") in REQUIRED]
        names = [SHORT[f["field"]] for f in ok]
        # 去重并保持 REQUIRED 的顺序
        names = [n for n in (SHORT[f] for f in REQUIRED) if n in names]
        # 0 项不落库：418 台没有已核字段，逐条写 0 只是白占体积
        if not names:
            if "auditVerified" in rec or "auditVerifiedNames" in rec:
                rec.pop("auditVerified", None)
                rec.pop("auditVerifiedNames", None)
                changed += 1
            continue
        if rec.get("auditVerified") != len(names) or rec.get("auditVerifiedNames") != names:
            rec["auditVerified"] = len(names)
            rec["auditVerifiedNames"] = names
            changed += 1

    print(f"更新 {changed} 条")
    if dry:
        print("（--dry 未写回）")
        return

    html = html[:j] + json.dumps(inline, ensure_ascii=False, separators=(",", ":")) + html[end:]
    INDEX.write_text(html, encoding="utf-8")
    print(f"已写回，index.html {len(html):,} 字符")


if __name__ == "__main__":
    main()
