"""修复已过审机型里「容量组合 / 报价档 / 发布月份」三类字段走形（2026-12-12）。

体检脚本 check_field_consistency.py 报出 56 条问题，逐条核过后只有三类是真的、且可机械修：

A. storageOptions 与 storage 字符串对不上（35 条）
   `storage` 是页面展示用的原文串（审计证据也按它写），`storageOptions` 是给报价检索用的列表。
   历次脚本手写列表时容易漏掉最小容量档，典型：
     vivo X200s     storage 有 12GB+256GB，选项里没有 → 报价档 12+256 落空
     iQOO Neo11     storage 有 12GB+256GB，选项里没有
     vivo Y600 Pro  storage 有 8GB+128GB，选项里没有
   修法：只要 storage 是「纯组合串」（能被 ^\\d+GB\\+\\d+(GB|TB)$ 完全切干净），就按它重建选项。
   带散文的（如 sam-zf7「1TB版本见新闻稿升杯说明…」）跳过，留给人工。

B. quoteTargetStorage 不在选项内（4 条）+ priceText 档位与报价档不一致（2 条）
   核过这 6 台的 audit 证据：记录的 priceCN 全部对应**最小容量档**，是选项列表里漏了那一档导致的连带错。
   修法：重建选项后，若报价档不在其中，就取最小档（RAM 升序、同 RAM 按 ROM 升序），并同步改写 priceText 的档位。

C. honor-magic7 的 launchMonth=2024-11，但审计证据原文是「2024年10月30日开启预售」→ 改为 2024-10。
   （Pura 80 / S60元气版 的 launchMonth 与展示日期之差是「发布月 vs 开售日」的语义差别，不是错，不动。）

用法：python scripts/fix_field_consistency.py [--dry]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
DRY = "--dry" in sys.argv

VERIFIED = ("verified", "verified_press_price")
COMBO_RE = re.compile(r"^(\d+)GB\+(\d+)(GB|TB)$")


def combos_of(s: str) -> list[str] | None:
    """把 storage 串切成组合列表；只要有一项切不干净就返回 None（说明是散文，别动）。"""
    s = str(s or "")
    s = re.sub(r"（[^）]*）", "", s)          # 去掉「（厂商未公布运存）」这类注
    parts = [p.strip() for p in re.split(r"[/、]", s) if p.strip()]
    out: list[str] = []
    for p in parts:
        p = p.replace(" ", "")
        p = re.sub(r"^(\d+)G(?!B)$", r"\1GB", p)   # 128G -> 128GB
        if not COMBO_RE.match(p):
            return None
        out.append(p)
    return out or None


def sort_key(c: str):
    m = COMBO_RE.match(c)
    if not m:
        return (999, 9999)
    rom = int(m.group(2)) * (1024 if m.group(3) == "TB" else 1)
    return (int(m.group(1)), rom)


def main() -> int:
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    changed = 0
    log: list[str] = []

    for r in records:
        if r.get("auditStatus") not in VERIFIED:
            continue
        rid = r.get("id")
        combos = combos_of(r.get("storage"))
        if not combos:
            continue
        old_opts = [str(x).replace(" ", "") for x in (r.get("storageOptions") or [])]
        if sorted(old_opts) != sorted(combos):
            # 谁对？拿审计证据（官网原文）当裁判：哪个列表在和原文里被点名的更多，就用哪个
            ev = ""
            for f in r.get("fieldAudit") or []:
                if f.get("field") == "容量组合":
                    ev = str(f.get("evidenceText") or "")
                    break
            def support(lst):
                return sum(1 for c in lst if c and c in ev)
            so, sc = support(old_opts), support(combos)
            if sc > so:
                r["storageOptions"] = combos
                log.append(f"{rid}: storageOptions {old_opts} → {combos}（证据支持 {sc}>{so}）")
                changed += 1
            elif so > sc:
                log.append(f"[跳过] {rid}: 证据更支持现有选项 {old_opts}（{so}>{sc}），未改")
            else:
                log.append(f"[存疑] {rid}: storage={combos} options={old_opts} 证据支持相当({so}/{sc})，未改")

        # 报价档与选项的一致性：先看「价格证据里点名的档」——那是最强约束
        opts_now = [str(x).replace(" ", "") for x in (r.get("storageOptions") or []) if x]
        q = str(r.get("quoteTargetStorage") or "").replace(" ", "")
        pf = next((f for f in (r.get("fieldAudit") or []) if f.get("field") == "官方首发起售价"), {})
        pev = str(pf.get("value") or "") + " " + str(pf.get("evidenceText") or "")
        if q and q not in opts_now and q in pev:
            # 价格证据明确按这一档报价 → 是选项漏档，把档补进去，而不是把报价档挪走
            opts_now = sorted(set(opts_now + [q]), key=sort_key)
            r["storageOptions"] = opts_now
            log.append(f"{rid}: 选项漏档，补入 {q}（价格证据点名）→ {opts_now}")
            changed += 1
        # 价格证据点了哪一档，报价档就该是哪一档
        named = [c for c in opts_now if c and c in pev]
        if q and named and q not in named and len(named) == 1:
            r["quoteTargetStorage"] = named[0]
            pt = str(r.get("priceText") or "")
            if q in pt:
                r["priceText"] = pt.replace(q, named[0])
            log.append(f"{rid}: 报价档按价格证据改 {q} → {named[0]}；priceText={r['priceText']}")
            changed += 1
            q = named[0]
        elif opts_now:
            small = min(opts_now, key=sort_key)
            if not q or q not in opts_now:
                r["quoteTargetStorage"] = small
                pt = str(r.get("priceText") or "")
                if q and q in pt:
                    r["priceText"] = pt.replace(q, small)
                log.append(f"{rid}: 报价档 {q or '空'} → {small}；priceText={r['priceText']}")
                changed += 1

    # D. 只公布 ROM 的机型：选项被写成占位串「以在售版本为准」，换成实际 ROM 档
    for r in records:
        if r.get("auditStatus") not in VERIFIED:
            continue
        st = str(r.get("storage") or "")
        if "厂商未公布运存" not in st:
            continue
        roms = [x.strip().replace(" ", "") for x in re.sub(r"（[^）]*）", "", st).split("/") if x.strip()]
        roms = [re.sub(r"^(\d+)G$", r"\1GB", x) for x in roms]
        opts = [str(x) for x in (r.get("storageOptions") or [])]
        if roms and any("以在售版本为准" in o or not o for o in opts + ["以在售版本为准"] if opts):
            if opts != roms:
                r["storageOptions"] = roms
                log.append(f'{r.get("id")}: 占位选项 {opts} → {roms}（ROM 档）')
                changed += 1

    # C. 单独一条
    m7 = next((r for r in records if r.get("id") == "honor-magic7"), None)
    if m7 and m7.get("launchMonth") != "2024-10":
        log.append(f"honor-magic7: launchMonth {m7.get('launchMonth')} → 2024-10（证据为 2024年10月30日预售）")
        m7["launchMonth"] = "2024-10"
        changed += 1

    for line in log:
        print(" -", line)
    print(f"\n共 {changed} 处改动" + ("（dry run，未写盘）" if DRY else ""))
    if not DRY and changed:
        CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        print("已写入 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
