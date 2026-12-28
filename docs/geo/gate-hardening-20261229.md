# 门禁加固计划（2026-12-29）· 依据两份独立复审

> 触发：Chief 派单 item 63 的独立上下文复审（`geo-entity-review` + `icp-reviewer`）交回两份结论。
> 本文件是**计划落盘**（task-gate 第 ① 门）。每一条都写明「问题 → 证据 → 修法 → 验收」。

## 复审交回的问题清单

| # | 来源 | 级别 | 问题 | 证据 |
|---|---|---|---|---|
| B1 | geo-entity-review | 阻塞 | 目录提交包仍写错的中文主体名 `浙江森迈合创医疗有限公司`（漏「科技」），且 L117 声称「本包采用官网口径『有限公司』」——官网口径已改，提交包即自相矛盾 | `docs/geo/external/listing-payload-20261229.md:12,57,117` |
| B2 | geo-entity-review | 阻塞 | T06 只在 ±120 字符内出现 Changning/Tianshan 时才判 Shanghai；裸写 "Shanghai base" 逃逸。且 `geo-checks.py` / `redirect-checks.py` 根本没接进 `gate-all.sh` → 唯一跑的门是残缺的 | `docs/geo/icp-checks.py:97-105` · `tools/gate-all.sh:19` |
| B3 | icp-reviewer + 本机实测 | **阻塞（新增）** | `FOOTER_MARK = 'class="footer-legal"'` 是精确串。CN/RU Answer Hub 的新页用 `class="footer-legal footer-legal--answers"` → T02/T03/T04/T07 全部**静默跳过这 21 个新页**，ICP 锚点/主体名/版权行一个都不验 | `docs/geo/icp-checks.py:29` · 实测 `grep -c 'class="footer-legal"' cn/answers/index.html` = **0** |
| B4 | icp-reviewer | 非阻塞 | T03b 硬编码 `n_footer == 43`、T09b 硬编码 `n_org == 18` → 加页就打红（且加页后 43 会变 64） | `docs/geo/icp-checks.py:76,137` |
| B5 | icp-reviewer | 非阻塞 | `tools/fix-icp.py:27` 死常量 `CN_COPY` 存着**错的**主体名，一接线就写错 | `tools/fix-icp.py:27` |
| B6 | icp-reviewer | 非阻塞 | `AGENTS.md:33` 仍写「ICP 占位 浙ICP备XXXXXXXX号-1」+ 错主体名 → 下一个 agent 照着写就把占位符写回去 | `AGENTS.md:33`（该文件不入库，需手动同步各 worktree） |
| B7 | geo-entity-review | 非阻塞 | 404 三页无 canonical → geo-checks C03 显式 `if "404" in rel: continue` 跳过，icp T10b 只查总数 → 404 页对两道门都是隐形 | `docs/geo/geo-checks.py:162` |
| B8 | geo-entity-review | 非阻塞 | README 里留着 `alexchong8.github.io` → 正是 T10 要压掉的残留类 | `README.md:5` |
| B9 | geo-entity-review | 非阻塞 | 144 个 redirect stub 页脚只有短名 `© 2026 Summed Medtech.`，无法律主体全称、无 ICP → 爬虫落地旧 URL 拿不到实体锚 | `docs/geo/redirect-gen.py:180` |
| B10 | 本机实测（新增） | 阻塞 | 共享真源 `~/Documents/Craft/shared-harness/memory/CORE.md:13` 写的是 `浙江森迈合创医疗有限公司`（**漏「科技」）**——与全站 43 页页脚 + JSON-LD + 229 份商务文件冲突 | `grep -n 森迈合创 CORE.md` |
| B11 | icp-reviewer | 待 Alex | 「浙ICP备2021012962号」是否带 `-1` 后缀，MIIT 查不到（403 WAF） | 需 Alex 在阿里云备案控制台核 |

## 修法与验收

| # | 修法 | 验收（必须贴出命令输出） |
|---|---|---|
| B1 | 提交包 L12/L57/L117 改成「浙江森迈合创医疗科技有限公司」；L117 改写为「已随 b9ead86 统一，仍待 Alex 按营业执照定稿」 | `grep -rn '浙江森迈合创医疗有限公司' docs/geo/external/ plans/` → 0 命中 |
| B2 | ① `gate-all.sh` 接进 `geo-checks.py` + `redirect-checks.py`（两脚本各 0.2s，无成本）② T06 改为**站点级禁词**：命中 `Shanghai`/`上海`/`Шанха`/`Changning`/`Tianshan`/`长宁`/`思创大厦`/`台北` 一律判红（与 geo-checks C05 同口径） | 注入 "Our Shanghai base" 到真实页 → T06 红；`gate-all.sh` 跑 → `GATE-ALL: FAILED` |
| B3 | `FOOTER_MARK` 从精确串改成正则 `class="[^"]*\bfooter-legal\b` | 把 `class="footer-legal"` 改坏成 `class="footer-legalx"` → T02 红；正常页全绿 |
| B4 | T03b 改「≥43 且每页恰 1 个 ICP 锚点」；T09b 改「>0 且每个 Organization 块都带 legalName」（不写死数字） | 加一个带页脚的页 → 门仍绿；删某页 legalName → T09 红 |
| B5 | 删掉 `tools/fix-icp.py` 的死常量 `CN_COPY` | `grep -n CN_COPY tools/fix-icp.py` → 0 命中 |
| B6 | 改 `AGENTS.md:33` 为「ICP = 浙ICP备2021012962号（真号，非占位符）」+ 正确主体名；同步进各 worktree | `grep -n '浙ICP备X' AGENTS.md` → 0 命中 |
| B7 | 404 三页补 canonical（指向生产域 404 路径）+ `robots noindex`（cn/404.html 已有 noindex，另两页缺） | `grep -c canonical 404.html ru/404.html cn/404.html` → 各 1 |
| B8 | README 去掉裸 github.io 域名，改成「staging = Pages 默认域名（见 runbook）」的指路句 | `grep -rn 'github.io' README.md` → 0 命中 |
| B9 | 144 个 stub 页脚补法律主体全称（EN/CN/RU 三语照旧）+ ICP 锚点；用 `redirect-gen.py` 的模板改，不手改 141 个文件 | `grep -rlc '浙ICP备2021012962号' <stubs>` = 141；T05/T08 仍绿 |
| B10 | 改共享真源 `CORE.md:13` 为 `浙江森迈合创医疗科技有限公司`，跑同步脚本 | `grep -n 森迈合创 CORE.md` → 带「科技」 |
| B11 | 不改代码；写进 item 67 给 Alex 的问题清单（备案号后缀 + 营业执照中文全称 + 桃园办公室性质） | item 67 状态 = needs-you |

## 不做（明确划界）

- 不碰生产 DNS（未获 Alex 批准）。
- 不碰 LinkedIn（红线：纯手动）。
- 不写 CRM 生产表。
- 不改 stub 的 meta-refresh / canonical 目标（redirect-checks R13/R14 依赖）。
- 不给 43 页补 `og:url` / `sameAs`（复审列为建议项，但那是新增功能、需独立评审，本轮不夹带）。
- 不改 `~/Summed` 里 18 份历史商务文件（合同/报价/旧邮件草稿）里的中文主体名 —— 合同签约方名必须以营业执照为准，属 B11 待 Alex 拍板项，不在本轮单方面改。

## 执行结果（2026-12-29 06:0x）

| # | 状态 | 验收实测 |
|---|---|---|
| B1 | ✅ 已修 | `grep -rn '浙江森迈合创医疗有限公司' docs/geo/external/ plans/` → **0 命中**（`docs/geo/icp-checks.py:27` 的 `STALE_CN_VARIANTS` 禁用清单、`docs/geo/evidence/icp-checks-RED.txt` 历史 RED 证据、本文件自身除外） |
| B2 | ✅ 已修 | 注入 `Our Shanghai base` 到 `about/index.html` → T06 红；`gate-all.sh` 现在跑三门：`ICP-CHECKS 17` + `GEO-CHECKS 30` + `REDIRECT-CHECKS 14` → `GATE-ALL: ALL PASS` |
| B3 | ✅ 已修 | `class="footer-legal"` → `class="footer-legal footer-legal--answers"` 后，旧精确串命中 **0**、新正则命中 **1**；再删掉 ICP 锚点 → T02/T03b/T03c 同时红（锚点 42 vs 页脚页数 43） |
| B4 | ✅ 已修 | T03b = 「每页恰 1 个 ICP 锚点」；T03c = 「全站锚点数 == footer-legal 页数」；T09b = 「有 Organization 块 + Brand 块不带 legalName」（真 JSON 解析，非正则窗口） |
| B5 | ✅ 已修 | `grep -n CN_COPY tools/fix-icp.py` → **0 命中**；`python3 tools/fix-icp.py` → `changed 0 file(s)`（幂等） |
| B6 | ✅ 已修 | `grep -n '浙ICP备X' AGENTS.md` → **0 命中**（`AGENTS.md` 不入库，已手动同步各 worktree） |
| B7 | ✅ 已修 | `grep -c canonical 404.html ru/404.html cn/404.html` → 各 1；`grep -c noindex` → 各 1；新增 T10c/T10d 两道门把 404 页纳入检查 |
| B8 | ✅ 已修 | `grep -rn 'github.io' README.md` → **0 命中**（改为指路句，指向 runbook） |
| B9 | ✅ 已修 | 144 个 stub 全部带法律主体全称 + ICP 锚点（按 manifest 逐个核，含 3 个 git-index-only 大小写冲突页）：**缺 ICP: 0**；全站 on-disk 184 页 = footer-legal 184 页 = ICP 锚点 184 个 |
| B10 | ✅ 已修 | `grep -n 森迈合创 ~/Documents/Craft/shared-harness/memory/CORE.md` → 带「科技」；`sync-shared.py` → 5 个 harness 副本 `OK(已一致)` |
| B11 | ⏳ 待 Alex | 见 item 67 决策卡（备案号后缀 / 营业执照中文全称 / 桃园办公室性质） |

## 本轮门禁改动的负例证据（证明新检查有牙齿，不是空跑）

| 注入的缺陷 | 期望 | 实测 |
|---|---|---|
| `about/index.html` 注入 `Our Shanghai base` | T06 红 | `[FAIL] T06 … 残留: ["about/index.html:['Shanghai']"]` |
| `cn/about/index.html` 页脚 class 加修饰 `--answers` | 旧实现漏检、新实现命中 | 旧精确串 **0** 命中 / 新正则 **1** 命中 |
| 同上页删掉 ICP 锚点 | T02 + T03b + T03c 红 | 3 条全红（`锚点 42 vs 页脚页数 43`） |

三处负例全部还原后 `gate-all.sh` → `ALL PASS`。
