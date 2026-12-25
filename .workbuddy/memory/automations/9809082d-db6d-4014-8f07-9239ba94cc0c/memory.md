# 新发布机型自动监测 — 执行记录

## 2026-12-26 01:08
- runId 20261226-010817-a2d8，status=partial_success，脚本退出码 1（有错误），耗时约 46.7s。
- 到期判断命中（距上次成功 >24h）。
- 14 个来源启用：9 成功 / 5 失败（zol-xiaomi、zol-oppo、zol-realme、zol-nubia、zol-apple 均 HTTP 502，重试 2 次失败，phase=fetch）。
- 抓取 338 条、候选 0、新增入库 0（duplicatesSkipped 99，excludedBundle 4），writtenRecords=0 → 未执行下游同步/构站步骤。
- 结果文件：reports/new_model_watch/latest.json（同 runId 快照）；错误追加在 logs/new_model_watch_errors.log（含 12-24 历史记录，未清空）。
- 下一步建议：ZOL 对部分品牌 502 属上游不稳定，可等下次调度自动重试，或单独复测 5 个失败来源。
