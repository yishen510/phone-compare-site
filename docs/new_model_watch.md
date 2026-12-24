# 新发布机型自动监测与入库（new_model_watch）

脚本：`scripts/new_model_watch.py`
配置：`config/new_model_watch.json`

## 它做什么
1. 按配置抓取各来源的机型列表（ZOL 品牌年款页会自动翻页，识别 `class="small-page-next"` 链接）；
2. 与 `data/phones.json` 现有记录做归一化比对（键为「品牌组|型号核心」：保留品牌组防止跨品牌同型号误判，
   去掉容量/括号/空白/标点，`+`→`plus`，合并 红米/REDMI、努比亚红魔/红魔 等别名写法；
   括号里的版本名（典藏版/卫星通信版/摄影师套装/限定版…）保留为型号一部分，只丢弃容量与网络描述词）；
3. 只把库里不存在的候选写入数据库：生成 `pending` 记录（`auditStatus=needs_parameter_price_audit`、
   `priceType=price_pending`、9 个字段 `fieldAudit` 全为未核验占位、不参与排名/推荐），
   同时写 `data/detail/<id>.json`；
4. 幂等：库内比对 + 本批去重 + 确定性 id + `data/new_model_watch_state.json`；重复跑不会重复入库；
5. 全程日志：`logs/new_model_watch.log`（事件 JSONL）、
   `logs/new_model_watch_errors.log`（失败上下文 + traceback JSONL）、
   `reports/new_model_watch/<runId>.json`（报告，`latest.json` 为最近一次）。

## 配置说明（config/new_model_watch.json）
- `schedule.intervalHours`：检查周期（小时）。`--due` 模式下距上次成功不足该值时直接跳过；
- `schedule.cron/timezone`：给外部调度器/WorkBuddy 自动化使用的周期参考（默认每日 09:00）；
- `paths.*`：数据库、详情目录、日志、报告、下载缓存、状态文件、锁文件；
- `filters.requireDigit`：候选型号名必须含数字（过滤列表里的占位/无效条目）；
- `filters.excludeNamePatterns`：配件/捆绑套装类标题正则（默认 `套装 / 防窥屏 / 手写笔 / 保护壳 / 贴膜 / 充电器 / 数据线 / 耳机 / 礼盒`），
  命中则**不入库**，记入报告 `excludedSample` 与日志（`ZOL` 会把 摄影师套装、哈苏大师套装、灵盾防窥屏 等捆绑包列为独立产品页，它们不是独立机型）；
- `sources[]`：机型数据来源，`enabled` 可单独开关，支持三种类型：
  - `zol_brand_year`：中关村在线品牌页的**当年度筛选入口**（自动识别 `2026年` 链接，次年自动切换）；
    字段：`brand`（规范品牌名）、`brandId`、`brandAliases`、`namePrefix`、`idPrefix`、
    `year`（`current` 或指定年份）、`maxPages`。
    对每个候选会再抓 ZOL 参数页读取「国内发布时间」二次校验年份，同时带出 `launchMonth`
    （防止年款筛选页混入旧机型，例如魅族旧款）。
  - `json_list`：`{"items":[{"id":"..","name":"..","url":".."}]}` 形式的 JSON 列表（适配自建 API）
  - `rss`：RSS 新闻线索源（默认关闭；标题正则抽取型号名，命名精度低，建议作为补充并人工复核）

## 用法
```bash
python scripts/new_model_watch.py --dry-run   # 只检测，不写库，产出报告与日志
python scripts/new_model_watch.py             # 检测并把新增机型写入数据库
python scripts/new_model_watch.py --due       # 距上次成功不足 intervalHours 则直接跳过
python scripts/new_model_watch.py --force     # 忽略周期判断强制检查
```
入库后如要让站点生效，按项目构建链执行：
`sync_html_data.py → split_detail_data.py → sync_audit_summary.py → sync_inline_price.py → build_pages.py`
（自动监测只负责「发现 + 入库登记」，新机型参数/价格/日期仍需后续按官网/媒体人工审计；
单条自动记录在 `check_audit_compliance` 中合法性要求：9 字段占位齐全、detail 文件非空 specs 占位。）

## 失败与排查
- 抓取失败（超时/HTTP 4xx/5xx）：该来源记为 `failed`，其他来源继续；错误写入 errors 日志（带 URL 与 traceback）；
- 解析失败（页面结构变化/无年度筛选入口/JSON 或 XML 解析异常）：记为 `parse` 错误并保留上下文；
- 写入失败（读库/详情写入/主库原子写入/状态或报告写入）：原子替换保证旧库不损坏；详情先写失败会回滚已建详情文件；
  错误带 `write` 阶段与路径；脚本退出码为 2；
- 锁文件 `data/.new_model_watch.lock` 防止并发运行；持有进程已退出或锁超过 `schedule.lockStaleHours`（默认 2 小时）
  会自动判定为失效锁并回收，不会因一次崩溃永久挡住后续运行；回收动作为 `WARN` 事件写入日志；
- 退出码：`0` 全部成功；`1` 部分来源失败或有候选级错误（`--due` 不会把这种运行记为「上次成功」，下次触发会重试）；
  `2` 配置错误 / 致命异常 / 写库失败；`3` 已有另一个监测任务在运行（锁被活跃进程持有）；
- 日志不回滚：每次运行 append，`runId` 可把 log / errors / report 串起来查；
- 回归测试：`python tests/test_new_model_watch.py`（覆盖归一化键、版本名、翻页、幂等、锁回收、缺 schedule、写入失败保留 traceback 等）。

## 定期执行
- `schedule.intervalHours` 与 `--due` 负责脚本侧防重复触发；
- WorkBuddy 自动化任务（每日 09:00）执行 `python scripts/new_model_watch.py --due`；
  如需系统级定时任务，可用 Windows 任务计划程序 / cron 指向同一命令。
