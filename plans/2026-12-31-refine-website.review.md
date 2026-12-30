# 独立复审报告（终审）— Summed 官网精修（`c951a84` → `bb89e55` → `73193fa`）

- 复审日期：2026-12-31
- 复审者：独立只读 reviewer（subagent `reviewer`，未参与实现）
- 复审对象：已推送树 **G = `73193faf0b5d07e3a4c1739b0e8c48c36016dd19`**；首轮 `c951a84`（初判 BLOCK）；整改 **F = `bb89e55b65bd349a4d22b00bac9ebb361bf39926`**；证据收尾 **G = `73193fa`**
- 分支 / Worktree：`AlexCHONG8/summed-site-refresh` / `/Users/alexm5/orca/workspaces/09_Website/guitarfish`
- 基线：`0e9ff4f`（原 `origin/main`）
- 终审判定：**PASS**（初判 2 个 blocker B1/B2 与 4 项 S1–S4 均已闭合；无剩余阻断项）

## 0. 范围、限制与工作树状态

- 本地只读复审；除本文件外未写任何文件，未改站点/文档/证据、未提交、未 push、未派 subagent。
- 复核时 `HEAD` = `origin/main`（本地 tracking ref）= `73193fa`；`git status --short` 仅有 `?? plans/2026-12-31-refine-website.review.md`（即本文件）。
- 本 reviewer 独立重跑：`bash tools/gate-all.sh`、`python3 tools/check-links.py .`、`bash tools/fix-case-collision.sh --check`、`git diff --check`、B1 禁词/残留全站扫描、F/G diff 审阅、全部审计/selfcheck/证据文件逐项核对与原始渲染日志重新计数。
- 未重跑 `npx impeccable detect`（渲染证据以原始日志重新计数复核）；未重跑基线链接快照（`links-before.txt` 为 F 记录值）；未做远端网络抓取/HTTP 复测。Push 状态据 lead 通知与本地证据：`c951a84` retry 3、`bb89e55` 2026-12-30 08:02 CST attempt 1、`73193fa` 08:06 CST attempt 1；staging 在 F 后的 12 页/contact/site.js 验证记录见 `git-log-push.txt`。

## 1. 终审结论

**PASS**。`bb89e55`（F）已清除三语 12 页的 eSimDuo 腔体内部表述并补齐证据/工具/自检；`73193fa`（G）已把 F push 日志、staging 验证与最终统计入库。审计 §4 规则 4、selfcheck 与证据文件现与提交树事实一致。当前树通过全部门禁、链接与红线复核。

**H 收尾要求（不构成内容阻断）**：将本复审报告与最终 Gate 4/selfcheck 更新（写明 G SHA 及终审 PASS）提交为 H 并 push；同时把 G push（`73193fa`，08:06 CST）记录补入 `git-log-push.txt`（H 自身 push 记录在交付回执/最终自检中注明即可，提交无法包含自身 SHA）。

## 2. 初判 Blocker 闭合核对

| ID | 初判问题 | F/G 修复 | 独立复核结果 | 判定 |
|---|---|---|---|---|
| B1 | 三语 FAQ（可见 + JSON-LD）、dual-chamber 答案页、首页 alt、answers 索引仍写 eSimDuo 腔体内部（`in one chamber…in the other` / `分驻两腔` / `в отдельных камерах` 等），与审计/selfcheck ✅ 声明矛盾 | `bb89e55` 对 12 个 HTML 页（EN/CN/RU × FAQ、dual-chamber 答案页、answers 索引、首页）做最小清洗：保留 3 步故事（mix, purge, inject / 混匀、排气、注射 / смешивание, удаление воздуха, введение）、`in development`、无日期、既有规格口径；不改规格数字与对比段 | 对 F 的 12 页与全站扫描：EN 明确腔体布局短语 = 0；CN 禁用词 = 0；RU 禁用词 = 0；原 12 页中 `one chamber/other chamber/separate chambers/分驻两腔/两个腔室/в отдельных камерах/две камеры` 等全部消失；清理后页面保持 3 步 + in development；F 新增 HTML 行无新增日期/规格数字。审计 §4 规则 4 证据范围已改为 12 页口径；`greps-after.txt` 明确 scope 并解释对比表/剂型问句中的 format wording；`design-rendered-b1-changed.txt` = 12 页 × 2 视口（24 section），0 finding；全量 `design-rendered-after.txt` = 114 section、0 finding。 | **已闭合** |
| B2 | `c951a84` 缺 `diff-stat.txt`、`git-log-push.txt`、`links-before.txt`；selfcheck 仍写 `commit PENDING`；链接检查不可复跑；audit 格式破损；修正仅在未提交工作树 | F 新增 `links-before.txt`、`diff-stat.txt`、`git-log-push.txt`、`tools/check-links.py`、`design-rendered-b1-changed.txt` 并更新 audit/selfcheck/`links-after.txt`/`greps-after.txt`；G 更新 audit/selfcheck/diff-stat/git-log-push（F push + staging + 最终统计） | G 树 `docs/refine-20261231/` 共 16 个证据文件，审计 §8 与 selfcheck §3.4 列出的证据文件全部存在；selfcheck 无 `PENDING`；audit 第 87/90/96 行 markdown 破损已修；`links-after.txt` = `files=198 checked=3243 broken=0`（与重跑一致），`links-before.txt` = `files=198 checked=3229 broken=0`；`python3 tools/check-links.py .` 可在当前树复跑并输出 `files=198 checked=3243 broken=0`（仅本地文件、排除 fixtures/.git/*.bak，无网络）。 | **已闭合** |

**B1 残留说明（非阻断）**：`answers/dual-chamber-pen-injector/` 三语 URS 配置句仍含泛化词 "chamber volume / 腔室容积 / объёмы камер"（`0e9ff4f` 起既有，非 F 引入，也不是“粉末/稀释液分装哪一腔”的机构内部描述）；FAQ/对比表中的 "dual chamber (powder + diluent)" 属剂型/对照表标签。按红线 "NO chamber internals" 判定为可接受；若 Alex 要求零 "chamber" 词汇，可另做小清洗。

## 3. S1–S4 闭合核对

| ID | 初判问题 | 复核结果 | 判定 |
|---|---|---|---|
| S1 | selfcheck totals 漏算新增文件 | 已改：首轮 `c951a84` = 56 files, +2521/−136（41 M + 15 A）；F = 23 files, +284/−49；累计 `0e9ff4f..bb89e55` = 65 files, +2772/−152；`diff-stat.txt` 含首轮、F、累计三个 scope，`git diff --shortstat` 逐项一致。G 自身 4 files +131/−7；`base..G` = 65 files, +2896/−152（H 最终数字待 H 提交后刷新）。 | **已闭合** |
| S2 | 链接检查不可复跑/缺基线 | `tools/check-links.py` 已入库（52 行），含用法与排除规则；`links-before.txt` 已入库；当前树重跑结果与 `links-after.txt` 一致。 | **已闭合** |
| S3 | 审计 markdown 格式破损 | G 树 `docs/refine-20261231.md` 对应行已修（表格与行内代码完整）；`git diff --check` exit 0。 | **已闭合** |
| S4 | eSimDuo JSON-LD 证据 scope 过宽 | `greps-after.txt` 已限定 12 页 scope，单列 FAQ 对比表/剂型问句 format wording 与答案页对照说明；三语 FAQ JSON-LD/可见答案均无腔体布局词。 | **已闭合** |

## 4. G 树独立验证记录

| 检查 | 命令 / 证据 | 结果 |
|---|---|---|
| 提交与范围 | `git rev-parse HEAD origin/main`；`git diff --shortstat` 各区间 | `HEAD = origin/main = 73193fa`；F `c951a84..bb89e55` = 23 files +284/−49（12 HTML + 10 docs/evidence + `tools/check-links.py`）；G `bb89e55..HEAD` = 4 files +131/−7（audit、diff-stat、git-log-push、selfcheck）；`base..F` = 65 files +2772/−152；`base..G` = 65 files +2896/−152 |
| 敏感边界 | `git diff --name-only c951a84 HEAD -- tools/fixtures AGENTS.md '*.bak*' assets/css/site.css contact cn/contact ru/contact` | 输出为空（F/G 未改夹具、AGENTS、备份、CSS、contact） |
| 门禁 | 本 reviewer 在 G 重跑 `bash tools/gate-all.sh` | `GATE-ALL: ALL PASS`，exit 0；`ICP-CHECKS: ALL PASS (18 passed)`、`GEO-CHECKS: ALL PASS (30 passed)`、`REDIRECT-CHECKS: ALL PASS (14 passed)` |
| 链接 | `python3 tools/check-links.py .`（当前 G 树） | `files=198 checked=3243 broken=0`，与 `links-after.txt` 一致；`links-before.txt` 记录基线 3229（F 记录，未独立重跑） |
| 工作区卫生 | `git diff --check`；`bash tools/fix-case-collision.sh --check`；`git status --short` | diff-check exit 0；`CASE-COLLISION: OK (3 pairs clean)`；status 仅 `?? plans/2026-12-31-refine-website.review.md` |
| B1 禁词 | 全站 HTML（排除 `tools/fixtures`）三语扫描 + 12 页逐行复核 | 12 页腔体布局短语 0；F 改动仅文案清洗，无新增日期/规格数字；3-step 与 `in development` 保留 |
| 渲染证据 | 重新计数 `design-rendered-after.txt`、`design-rendered-b1-changed.txt` | after：4 行文件头 + 114 section + `DONE`，0 warning/0 advisory；b1-changed：24 section（与 F 12 个页面逐一对应）+ `DONE`，0 warning/0 advisory |
| 证据完整性 | `git ls-tree -r --name-only HEAD -- docs/refine-20261231`；引用核对 | 16 个文件全部存在且被 selfcheck §3.4/审计 §8 覆盖；`plans/...review.md` 为待 H 入库的本文件；审计/selfcheck 无 `PENDING` |
| 禁词红线 | 取夹具首项 token 在 docs/plans/evidence/新工具与渲染 HTML 中扫描（不输出字面量） | 渲染站点 HTML = 0；本轮新增 audit/selfcheck/review/证据 = 0；既有命中仅在已捕获的 `three-gates-before/after.txt`（geo-checks 输出）与未改夹具 `tools/fixtures/bad_content.html:12`（open item #8） |
| 回归项 | contact、answers、CSS/行宽、Reusable 归属 | contact ×3 语 `wa.me/8618616990383`、tel 链接与 `site.js` `bd@summed-medtech.com` 保留；旧 `alex.chong@` 运行时 0；EN answers 7 页语言链接/hreflang 未被 F/G 改动；`max-width:56ch` = 63、`70ch` = 0；`Reusable` 仍仅 eSyrpen/eSimject；eSimDuo 为 3-step + in development |

## 5. 非阻断观察项 / H 收尾清单

1. **H 入库**：提交本 `review.md` + 最终 Gate 4/selfcheck 更新（写入 G SHA 与复审 PASS），push `origin/main`；在 `git-log-push.txt` 追加 G push（`73193fa`，08:06 CST attempt 1）及对应 staging 状态，并刷新 audit 第 5 行「最终证据 commit」表述与 selfcheck 最终 commit/push 说明（H 自身 SHA 在最终回执注明）。
2. **样式用词**：审计 §4 表头仍写「改后（工作树）」，建议 H 顺手改为「改后（提交树）」。
3. **泛化 chamber 词**：`answers/dual-chamber` 三语 URS 配置句的泛化 "chamber volume / 腔室容积 / объёмы камер" 与对比表剂型标签属既有/非机构内部表述；本轮不阻断。若需彻底零 "chamber" 词汇，可另开小修（需重跑 `design-rendered-b1-changed` 对应页与禁词扫描）。
4. **远端验证限制**：本 reviewer 未做网络抓取；G push 与 F 后 staging 12 页验证据 lead 报告及 `git-log-push.txt` 记录，本地 `origin/main` tracking ref 已指向 G。
5. **既有 open items**：排名 8（staging 夹具暴露首项禁词，需 Alex/Chief 决策）、#9 术语冲突、#13 对比度、#15–#18、#20 均保持原状，不属本轮 B1/B2 范围。

## 6. 约束遵守声明

- 仅写入/修改 `plans/2026-12-31-refine-website.review.md`（本文件）；未改任何其他文件。
- 未提交、未 push、未创建 subagent、未执行网络检查；未在文件中写入禁词表首项字面量。
- 本报告为 Gate 4 独立复审的终审结论：**PASS**；H 可按 §5 收尾。
