# 独立复审报告 — docs/geo/redirect-plan.md（task-gate 门 4）

- 复审人：reviewer（独立上下文 subagent，非交付者，与制作过程零共享）
- 日期：2026-12-29
- 复审对象：branch `AlexCHONG8/geo-redirects`，HEAD = `e6094074770670ff67d992c261dba877c73e299c`（基线即 HEAD，交付物在工作树 + git index 的**未提交**状态）
- 复审方式：不信任交付自述，全部命令在本 worktree 独立重跑取证；环境事实（APFS 大小写不敏感）用探针复验（`mkdir probe && stat PROBE` 命中 → 证实）

---

## 结论（先行）

**可放行。**

- 11 项验收判据 **11/11 PASS**（判据 3 的「144 行 [skip]」预期按物理现实修正为 141，见 P2——不属交付缺陷）。
- 四门全部独立复跑全绿：redirect-checks (14)、geo-checks (30)、gate-all（ALL PASS, exit 0）、design-check（exit 0）。
- 真实页面**零触碰**：唯一对既有文件的改动是 `tools/gate-all.sh`（+9 行，已披露的 stub 跳过段）；`git diff e609407` 无任何 D/R。
- 发现 **7 项问题/建议（无一阻断）+ 1 项流程观察**，见下表。

---

## 证据表（判据 / 命令 / 关键输出 / exit code）

| # | 判据 | 复审命令 | 关键输出 | exit |
|---|---|---|---|---|
| 1 | redirect-checks 14 断言 | `python3 docs/geo/redirect-checks.py` | `141/144 stubs on disk (+3 via git index), 184 html files in scope`；R01–R14 全 `[PASS]`；尾行 `== REDIRECT-CHECKS: ALL PASS (14 passed) ==` | 0 |
| 2 | geo-checks 30 断言 + 禁区未改 | `python3 docs/geo/geo-checks.py`；`git diff e609407 -- docs/geo/geo-checks.py` | `== GEO-CHECKS: ALL PASS (30 passed) ==`；diff 字节数 = 0（未改） | 0 |
| 3 | gate-all 全站门 | `bash tools/gate-all.sh`（独立复跑，约 5 分钟） | `[skip] redirect stub` × **141**；`== ./…` 正常测量 × 43（含 contact / cn/contact / ru/contact 三页真实测量，title 双保险防误跳）；`GATE-ALL: ALL PASS`；无 `GATE FAILED` | 0 |
| 4 | design-check | `bash tools/design-check.sh`；另对 5 个 stub 页单独 `npx impeccable@4.8.0 detect` | exit 0；裸跑仅扫 2 个 css/js（工具自带 undercount 免责声明，GREEN 时代证据同样如此）；stub 页单独扫描 0 findings、exit 0 | 0 |
| 5 | 真实页无 M/D | `git status --porcelain`；`git diff e609407 --name-status` | 状态合计 85 `??` + 3 `A` + 1 `M`；name-status 全清单仅 `A Contact/index.html`、`A cn/Contact/index.html`、`A ru/Contact/index.html`、`M tools/gate-all.sh`（+9 行），**无 D/R，无任何真实页 M** | — |
| 6 | Contact 族 index 内容 + S 标志 | `git show ":Contact/index.html"`；`git ls-files -v \| grep ^S`；`python3 os.listdir` + `find -name Contact` | index 内容正确：canonical `https://www.summed-medtech.com/Contact/`、refresh `/contact/`、hreflang 三语互指；S 标志**恰 3 行**；磁盘 readdir 顶层/cn/ru 均只有小写 `contact`，`find -name Contact` 零命中（磁盘确无大写 Contact 目录） | — |
| 7 | 真实联系页未动 | `git diff e609407 -- contact/index.html cn/contact/index.html ru/contact/index.html`；`cmp` 磁盘 vs 基线 blob | diff 字节数 = 0；`cmp: identical`；磁盘真实页 title 仍为 `Summed Medtech — Contact` | — |
| 8 | sitemap/robots/404 未改 + 无 stub | `git diff e609407 -- sitemap.xml robots.txt 404.html`；`grep -c` | diff 字节数 = 0；sitemap `<loc>` = 40；`newsinfo` / `Injectionpen` / `ContactUs` / `AboutSummed` / `SummedMedTechHome` 在 sitemap 中出现次数全为 0 | — |
| 9 | 抽查 5 条映射（含 newsinfo、cn twin、ru twin、大写、合并型） | 行级抓取比对：`Injectionpen/index.html`、`newsinfo/1464481.html`、`cn/simject/index.html`、`git show :ru/Contact/index.html`、`Recruitment1/index.html` | 5/5 PASS：canonical 自指精确（大写逐字、newsinfo 无尾斜杠）；hreflang 三语互指与 cluster 精确一致；refresh 目标与 MAPPING 一致（`/products/multtipen/`、`/news/`、`/cn/products/simject/`、`/ru/contact/`、`/about/`）；fallback 正文安吉地址（cn 版中文地址、ru 版英文地址与现站 ru 页同规约）+ `bd@summed-medtech.com` + Answers 链接齐全 | — |
| 10 | 禁区核查 | `git diff e609407 --name-status`（全清单）；`git diff e609407 -- answers/ products/` | 不切 DNS（仓库无任何 DNS 操作面）；Answer Hub / 产品页文案零改动；无删移；geo-checks.py、sitemap.xml、robots.txt、404.html 均未动；sitemap 无 stub | — |
| 11 | map.md 结构 | 读文件 + 机械比对 | 行 40–91 为 `<!-- MAP:BEGIN/END -->`；表格 = 表头 2 行 + 数据 48 行 = 50 行；数据行 vs MAPPING 逐条 diff = **0**；144 个 stub 的 refresh 目标 vs MAPPING diff = **0**；行 8–12 为「⚠️ 23 条旧新闻正文未迁移」醒目提醒段 | — |

补充计数证据：磁盘 stub-titled 文件 = **141**，仅存 git index 的 stub = **3**（`Contact/index.html`、`cn/Contact/index.html`、`ru/Contact/index.html`），合计 144 = manifest 144 行，三方差集双向为空；`newsinfo/1464481.html` 三语均为**文件形态**（is_file=True，非目录）。RED/GREEN 证据链在案（`redirect-checks-RED.txt`: 4 FAIL/10 PASS/exit 1 → GREEN: 14 PASS/exit 0）。

---

## 问题与处置表（问题 → 处置建议）

| # | 严重度 | 问题 | 处置建议 |
|---|---|---|---|
| P1 | 中（证据质量） | 交付方证据 `docs/geo/evidence/gate-all-POST.txt` **截断**：仅 141 行、只有 106 个 `[skip]`、结尾停在 `== ./ru/about/index.html`，**没有 `GATE-ALL: ALL PASS` 结论行、无 exit code**。四门 POST 证据中唯一缺结论行的一份，不能自证门绿 | 用完整输出重存该证据（本次复审已独立复跑证明门绿：141 skip + 43 测量 + ALL PASS + exit 0，补存即可，非交付缺陷）；以后跑门用 `tee` 全量落盘 |
| P2 | 低（判据口径） | 任务卡判据 3 预期「144 行 `[skip]`」**物理不可达**：大小写不敏感卷上 find/readdir 只能看到小写 `contact` 路径，3 条 Contact 族 stub 永远不会被 find 列出，skip 恒为 141。交付计划文档本身未写 144（无错）。副作用是良性方向：title 双保险使 3 个真实 contact 页被**正常测量**并通过，比跳过更强 | 验收口径改为「`[skip]` = 141 且无 GATE FAILED 且 3 页 contact 正常测量通过」；无需改代码 |
| P3 | 低（死代码） | `redirect-gen.py` L77–79：`def stub_file` 定义了两次，第一个仅一行 docstring，立即被第二个覆盖。无功能影响，属编辑残留 | 删除第一个定义 |
| P4 | 低（注释失实） | `redirect-gen.py` `main()` L231：`real_page_for(...)  # 生成时顺带校验目标真页存在` —— 返回值被丢弃，生成器实际**没有**做存在性校验（真实校验在 redirect-checks R08）。注释会误导维护者高估生成器的防线 | 改为 `assert real_page_for(...).exists()` 或修正注释为「路径推导，存在性由 R08 把关」 |
| P5 | 低（仓库卫生） | `docs/geo/redirect-plan.md`、`redirect-checks.py`、`redirect-gen.py`、`redirect-map.md` 权限 600（其余项目文件 644）。git 不记录普通文件权限位，但多用户工作区 / 打包拷贝可能踩到 | `chmod 644` 对齐仓库惯例 |
| P6 | 低（可追溯性） | `redirect-gen.py` docstring 称映射依据「旧站 sitemap **49** URL + 逐页 title」，但 49→48 的差额（哪 1 条旧 URL 不需要 stub、为什么）全文档无交代；旧站 sitemap 也不在仓库，日后无法复核 | 在 redirect-map.md 复核说明表补一行写明差额去向，或把 Alex 12-29 实测清单归档进 `docs/geo/` |
| P7 | 低（措辞） | `redirect-plan.md` 目标句「48 个重定向**目录**落地」与自文约束 #7「newsinfo 必须是同名 .html 文件而非目录」矛盾——实际是 25 条目录型路径 + 23 条文件型 newsinfo | 措辞改为「48 个重定向落地页（25 目录型 + 23 文件型）」 |
| P8 | 观察（流程状态） | 交付物**未 commit**（HEAD 仍在基线 e609407，改动在工作树 + index）。计划步骤 8「提交（不 push——由协调者流程决定）」尚未执行；3 条 Contact 族 stub 的存在形式完全依赖 git index，未 commit 前任何 `git stash` / 索引重建类操作都可能丢失它们 | 复审通过后尽快 commit（这正是本次复审的放行前置动作之一）；commit 前**不要**对该 worktree 跑 stash/`git reset` 类操作 |

---

## 复审人独立声明

1. 本人未参与本交付的任何制作环节；本报告全部证据由本人在 `/Users/alexm5/orca/workspaces/09_Website/geo-redirects` 独立执行命令取得，未采信任何交付自述。
2. 复审过程**只新增了本文件**（`redirect-plan.md.review.md`），未改动、未删除、未重新生成任何交付文件（未重跑 `redirect-gen.py`，避免触碰交付物）。
3. 环境事实自行复验：临时目录建 `probe` 后 `stat PROBE` 命中 → 本机卷确为大小写不敏感；`ls -d Contact` 会误命中真实 `contact/`，故判据 6 的磁盘验证改用 readdir（`os.listdir`）与 `find -name`（大小写敏感）双通道取证。
4. gate-all 独立复跑全量输出暂存 `/tmp/review-gate-all-POST.txt`（会话外不持久），关键数字已录本报告证据表；正式证据补存由交付方按 P1 处置。
5. 复审基线 = 未提交工作树（HEAD e609407）；若协调者在复审后对工作树做过变更，本结论对变更后状态不自动生效，需重跑四门。

---

## 交付方处置记录（复审后逐条执行，全部复验）

| # | 处置 | 复验 |
|---|---|---|
| P1 | 证据文件在复审人读取时 gate-all 仍在后台写入（读到中间态）；写完后磁盘上是完整输出。已复核现文件：141 `[skip]` + 43 测量 + `GATE-ALL: ALL PASS` + `GATE-ALL EXIT: 0` 尾行俱全，无需重跑 | `tail -3 evidence/gate-all-POST.txt` |
| P2 | 验收口径采纳：`[skip]`=141 + 无 GATE FAILED + 真实 contact 三页正常测量通过；已在 redirect-map.md「已知未改项」补记原因 | map.md 已更新 |
| P3 | 删除 L77-79 死代码（第一个 `def stub_file` 残留） | 重跑生成器 exit 0 |
| P4 | `main()` 改为真实校验：`if not tp.exists(): sys.exit(...)`（注释同步改实） | 重跑生成器 144 stub 无告警 exit 0 |
| P5 | `chmod 644` 四份 docs/geo 文件 | `stat -f %Lp` 全 644 |
| P6 | 抓取 live 旧站 sitemap（www.summed-medtech.com/sitemap.xml，HTTP 200）机械比对：49 URL − 48 映射 = `{/}`（旧首页，新站同路径由新首页承接）；零其他差异。已写入 redirect-map.md 复核说明 + gen docstring | 比对脚本输出留本表 |
| P7 | plan「48 个重定向目录」改为「48 个旧路径的 144 个重定向 stub（顶层=目录+index.html，newsinfo=同名 .html 文件，Contact 族 3 条仅入 git 树）」；风险行同步改为目录型/文件型双抽查 | plan.md 已更新 |
| P8 | 本 commit 即 P8 处置（见 git log）；commit 前未对 worktree 做任何 stash/reset | `git show HEAD:Contact/index.html` 可验 |
