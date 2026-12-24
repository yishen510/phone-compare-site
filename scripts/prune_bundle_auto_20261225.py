#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""剔除 2026-12-25 自动监测首批入库里的配件/捆绑套装条目（只保留纯机型）。

背景：ZOL 把 摄影师套装 / 哈苏大师套装 / 手写笔套装 / 灵盾防窥屏 等配件捆绑
也列为独立产品页；按用户 2026-12-25 口径「那 13 条先按纯机型入库，捆绑的剔除」删除。
同时已在 config/new_model_watch.json 的 filters.excludeNamePatterns 加入对应规则，
避免下次监测再次入库。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "phones.json"
DETAIL_DIR = ROOT / "data" / "detail"
STATE_PATH = ROOT / "data" / "new_model_watch_state.json"

REMOVE_IDS = {
    "auto-huawei-2177208": "HUAWEI Mate XT 2 非凡大师 手写笔套装 灵盾防窥屏",
    "auto-huawei-2177207": "HUAWEI Mate XT 2 非凡大师 灵盾防窥屏",
    "auto-oppo-2164066": "OPPO Find X9 Ultra 卫星通信版 哈苏大师套装",
    "auto-vivo-2161771": "vivo X300 Ultra 摄影师套装",
    "auto-vivo-2161777": "vivo X300s 摄影师套装",
}


def main() -> int:
    phones = json.loads(DB_PATH.read_text(encoding="utf-8"))
    kept, removed = [], []
    for r in phones:
        if r.get("id") in REMOVE_IDS:
            removed.append((r["id"], r.get("name")))
        else:
            kept.append(r)
    if [x[0] for x in removed] != list(REMOVE_IDS):
        # 已删除或 id 不匹配时保持幂等：只处理当前存在的
        pass
    DB_PATH.write_text(
        json.dumps(kept, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    for rid, _ in removed:
        df = DETAIL_DIR / f"{rid}.json"
        if df.exists():
            df.unlink()
    if STATE_PATH.exists():
        st = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        disc = st.get("discovered") or {}
        st["discovered"] = {k: v for k, v in disc.items() if v.get("recordId") not in REMOVE_IDS}
        STATE_PATH.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"删除 {len(removed)} 条，保留 {len(kept)} 条")
    for rid, name in removed:
        print(f"  - {rid}: {name}")
    missing = sorted(set(REMOVE_IDS) - {rid for rid, _ in removed})
    if missing:
        print(f"注意：以下 id 已不在库中（可能上次已删）：{missing}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
