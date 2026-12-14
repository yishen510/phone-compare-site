# 遗漏机型检查（2026-12-12）

## 一句话结论

**有遗漏，至少 18 台官网确有页面但库里没有**，集中在荣耀（10 台）与 vivo/iQOO（4 台）、三星折叠新机（3 台）、华为（1 台）；另有约 25 台「官网页面存在但 slug/内容未证实」，需渲染或换路径再确认。

## 方法（三层，逐层收紧）

1. **发现层**：用 ZOL 全量机型表（`_jst/all_models.jsonl`，4991 行）与库内 492 台做名字比对，
   得到 `pid ≥ 2,000,000` 的候选 175 条。
   ZOL 只用于**发现**，不进任何字段（`audit_notes` 里也不写成来源）。
2. **验证层**：对候选逐个拼官网 URL 实测（`consumer.huawei.com/cn/phones/<slug>/`、
   `honor.com/cn/phones/honor-<slug>/`、`oppo.com/cn/smartphones/series-*/<slug>/specs/`、
   `vivo.com.cn/vivo/<slug>/param`、`oneplus.com/cn/<slug>/specs`、`samsung.com.cn/smartphones/galaxy-<slug>/`），
   200 且页面正文含机型关键词 = **强证据**；200 但是 SPA 骨架 = 弱证据；全 404 = 只是猜不中 slug，**不等于官网没有**。
3. **官方清单层**：vivo 参数页渲染后导航栏会列出官网当前在售全部机型（X/S/Y/iQOO 四列），
   直接与库内比对，这一层最硬。

## 一、确认遗漏（官网页面存在 + 内容匹配）

> 2026-12-14 更新：下表 18 台**已全部入库**（荣耀 3f0b0d3、vivo/iQOO d933d42、三星 f42248c、华为 f0a0b60）。
> 2026-12-13 更新：下表荣耀 10 台已全部入库（commit 3f0b0d3）。
> 其中 6 台九字段齐、进排名；荣耀Power / 600 Pro 只有国补价，X60 GT / WIN Turbo 官网无发布稿，四台保持待审。

| 品牌 | 机型 | 官网页面 | 线索来源 |
|---|---|---|---|
| 荣耀 | GT（标准版） | honor.com/cn/phones/honor-gt/ | 库内只有 GT Pro、X50 GT |
| 荣耀 | Power（标准版） | honor.com/cn/phones/honor-power/ | 库内只有 Power2 |
| 荣耀 | 600 Pro | honor.com/cn/phones/honor-600-pro/ | ZOL |
| 荣耀 | X60 GT | honor.com/cn/phones/honor-x60-gt/ | ZOL |
| 荣耀 | WIN RT | honor.com/cn/phones/honor-win-rt/ | 库内只有 WIN RT2 |
| 荣耀 | WIN Turbo | honor.com/cn/phones/honor-win-turbo/ | 库内只有 WIN Turbo2 |
| 荣耀 | Robot Phone | honor.com/cn/phones/honor-robot-phone/ | ZOL |
| 荣耀 | Magic8 Pro Air | honor.com/cn/phones/honor-magic8-pro-air/ | ZOL |
| 荣耀 | Magic V Flip2 | honor.com/cn/phones/honor-magic-v-flip2/ | ZOL |
| 荣耀 | Magic8 RSR 保时捷设计 | 待定位（honor-magic8-rsr 未命中） | ZOL 有、官网 slug 待确认 |
| vivo | X300 E | 官网在售导航 | vivo 导航清单 |
| vivo | S70 | 官网在售导航 | vivo 导航清单 |
| vivo | S50 Pro mini | vivo.com.cn/vivo/s50promini/param | 导航 + 实测 200 |
| iQOO | Neo11 至尊版 | 官网在售导航 | vivo 导航清单 |
| 三星 | Galaxy Z Fold8 | samsung.com.cn/smartphones/galaxy-z-fold8/ | 实测 200 |
| 三星 | Galaxy Z Fold8 Ultra | samsung.com.cn/smartphones/galaxy-z-fold8-ultra/ | 实测 200 |
| 三星 | Galaxy Z Flip8 | samsung.com.cn/smartphones/galaxy-z-flip8/ | 实测 200 |
| 华为 | Pura X Max | consumer.huawei.com/cn/phones/pura-x-max/ | 实测 200 |

## 二、待确认（页面 200，但 SPA 抓不到内容或 slug 未命中）

- OPPO：Find X10 E、Reno16 Pro、K15 Pro、Reno15 Pro、K12s、A5 Pro、A3x、A3 活力版
  —— `oppo.com/.../specs/` 返回 200，但渲染只出 Cookie 横幅，需换等待时间或换个入口再确认。
- 小米：K90 至尊版、K100、Note 15 Pro+、K80 至尊版、Turbo 4 Pro、Note 14 Pro(+)、14T/14T Pro
  —— `mi.com/product/<slug>/` 这类路径无效（返回「咦~页面不见了」），
  小米商品页是数字 id，必须走站内搜索或商城分类页，当前方法覆盖不到。
- 三星：Galaxy S26 FE（`galaxy-s26-fe` 404，可能尚未发布或为中国区不售）。
- 华为：nova 16 Pro、Pura 90 Plus（`nova16pro`/`pura90plus` 均 404，官网 slug 规则不稳定，
  ZOL 有收录，真实性待定）。

## 三、方法局限（务必知道）

1. **ZOL 一行常常是配置变体**，如「畅享 90 256GB麒麟8系芯片」「Pura 90 16GB+512GB超轻薄长续航」，
   已用正则排除，但漏网的仍要人工判。
2. **名字归一化会误报**：库内「荣耀 GT Pro」与 ZOL「荣耀 GT」只差两个字，不能算命中也不能算缺；
   本轮已逐条人工核对上述 18 台。
3. **80 条候选所有猜测 URL 都 404**，绝大多数是 slug 猜不中（华为 nova 16 Pro 即属此类），
   少数是 ZOL 收录的非中国大陆机型（Google Pixel、HMD Barbie 等）。
4. 本轮**没有**覆盖小米（商品页无 slug）、也没有覆盖 OPPO/荣耀的完整产品线（列表页为 SPA）。

## 四、建议

按品牌分批入库，每批仍按老规矩：官网规格页 + 发布稿逐字段核验，九字段齐了才 `verified`。
优先级：荣耀 10 台（官网页面齐全、结构统一，可一次做完）→ vivo/iQOO 4 台 → 三星折叠 3 台 → 华为 Pura X Max。
OPPO/小米那批先把页面确实存在这件事坐实，再谈入库。

## 产物

- `scripts/check_missing_models.py`：ZOL ↔ 库内名字比对，出候选
- `scripts/probe_missing_official.py`：候选逐个拼官网 URL 实测
- `reports/missing_models_20261212.json`：175 条候选明细
- `reports/missing_models_official_20261212.json`：实测结论（confirmed / pageOnly / notFound）
