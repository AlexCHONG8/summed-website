# 计划 — Summed 官网精修（audit + 3 quick wins）

- 任务 ID：`task_6b608b58ed1f` · dispatch `ctx_6aa3f6bfa4e3`
- worktree：`/Users/alexm5/orca/workspaces/09_Website/guitarfish`，分支 `AlexCHONG8/summed-site-refresh`，基线 `0e9ff4f`（= origin/main）
- 交付物：`docs/refine-20261231.md`（≥10 条排序改进，每条 问题/证据/建议/工作量）、3 个快赢落地、证据目录 `docs/refine-20261231/`
- 硬规则来源：`AGENTS.md` 七条（gitignored，不入库）+ `tools/check_site.py` 禁词表 + `~/Summed/00_Executive-Assistant/rules/product-terminology.md`

## 目标（一句话）

在不改视觉品牌 token、不重构、不发布生产的前提下，修复官网最影响转化的 3 类缺陷（联系表单收件人/直达联系方式/语言导航、产品事实与术语合规、正文可读性），并产出可复跑的审计报告与前后对照证据；全门禁绿 → 提交并 push main，由 staging 自动发布。

## 基线勘查（已完成）

1. `bash tools/fix-case-collision.sh` 执行通过，`git ls-files -v | grep -c '^S '` = 3。
2. **本机 APFS 大小写坑**：worktree 磁盘目录落成 `Contact/`，导致 `find`/`rglob` 把真实联系页当成大写旧路径扫描；`geo-checks` C03/C04、`redirect-checks` R04-R11 基线报红（共 5+2 项），而 git 树内容本身正确。已对 `Contact` / `cn/Contact` / `ru/Contact` 做大小写改名（`contact`），未改 git 树；复跑 `geo-checks` 30 PASS、`redirect-checks` 14 PASS、`icp-checks` 18 PASS。将把工具加固写入审计（`tools/fix-case-collision.sh` 不处理目录大小写）。
3. 静态门禁基线：`tools/gate-all.sh` 全量复跑中（日志 `/tmp/refine-gate-before2.log`）。
4. 渲染态基线：`npx impeccable@4.8.0 detect`（带 `.impeccable/config.json`，1440×900 + 390×844）在 57 个内容页全量扫描中（日志 `/tmp/refine-dc-all-before.log`）；关键 11 页已知：2 个 warning（`products/multtipen` 与 `capabilities` 的 `.section-head p` 行宽 ~95-97 字符）+ 多个 `straggler` / `unbalanced-heading` advisory。
5. 静态 `bash tools/design-check.sh` 只扫 2 个 CSS/JS 文件（HTML 被 config 的 `files:["**/*.html"]` 豁免），不能作为 HTML 验收；渲染 URL 模式才是有效口径。

## 3 个快赢（按值得做排序；均有 RED 证据先行）

### 快赢 1 — 转化路径：联系表单收件人 + 直达联系方式 + Answers 语言切换

- 问题：
  - `assets/js/site.js:9` 表单 `mailto:` 收件人写死 `alex.chong@summed-medtech.com`，与 `contact/index.html` 页面/JSON-LD/页脚统一使用的 `bd@summed-medtech.com` 不一致（`docs/geo/external/listing-payload-20261229.md:108` 已记录该差异：对外应为 bd@）。`docs/chrome.md:87` 模板同样残留旧邮箱。
  - `contact/index.html:111` 电话/WhatsApp 为纯文本，移动端不可点；表单 `textarea` 无引导 placeholder、输入框无 autocomplete。
  - 7 个 EN Answers 页（`answers/index.html:109` 与 6 个子页）语言切换只有 `EN`，但同页 hreflang 声明并实际存在 CN/RU 版本；CN/RU 对应页均有三语切换。CN/RU 访客从搜索落到 EN 答案页后无法切回本语言。
- 改动（最小）：
  - `assets/js/site.js:9` 收件人 → `bd@summed-medtech.com`（可用常量 `CONTACT_EMAIL`，与 mailbox 一致）。
  - `docs/chrome.md:87` 同步为 `bd@summed-medtech.com`。
  - `contact/index.html:111` 电话改为 `tel:+8618616990383`，补 WhatsApp `https://wa.me/8618616990383`（`target="_blank" rel="noopener"`）。
  - `contact/index.html` 表单补 `autocomplete`（name/organization/email）与 message placeholder（提示分子/剂型/市场/时间表）。
  - 7 个 EN Answers 页 `lang-switch` 补 CN/RU 两个链接（与 CN/RU 页的 href 互指一致）。
- 验收：`grep -rn 'alex.chong@' assets contact docs/chrome.md` 仅剩外部证据文档；7 个 EN Answers 页各 3 个语言链接；`check_site.py contact/index.html` ALL PASS；链接完整性脚本 broken=0（tools/fixtures 除外）。

### 快赢 2 — 产品事实与术语校准（EN 可见文案 + 平台数 + eSimDuo 归属表述）

- 问题：
  - 平台数陈旧：`products/index.html:7,11,101`、`cn/products/index.html:7,11,101`、`ru/products/index.html:7,11,101` 写 Four/四大/Четыре，但页面本身已列 5 张平台卡（含 eSimDuo）；`about/index.html:124`、`cn/about/index.html:124`、`ru/about/index.html:124` 同陈旧。
  - 可见产品描述缺术语三元素（`product-terminology.md` §1/§2）：Multtipen 可见文案只写 "Single-patient-use pen injector"（`products/multtipen/index.html:7,11,72`；`index.html:107`；`products/index.html:114,126`；交叉卡 `products/esyrpen/index.html:129`、`products/esimject/index.html:129`），而 JSON-LD `:221` 已是合规标准句 "Single patient use, adjustable multi dose, disposable pen injector"；Simject 可见文案缺 disposable/multi dose（`products/simject/index.html:7,11,72`；`index.html:96`；`products/index.html:114`；交叉卡多处），JSON-LD `:213` 已合规。eSyrpen 可见描述缺 "electronic smart"（`products/esyrpen/index.html:7,11,72`、`index.html:129`、`products/index.html:132`、交叉卡）。
  - eSimDuo 归属表述越红线：`products/dual-chamber/index.html:168`（及 CN/RU 同位置）写 "in active development on the eSyrpen reusable platform"；`products/esyrpen/index.html:140`（及 CN/RU）写 "built on the eSyrpen platform"。与术语表 §3 注 "reusable 不适用于 eSimDuo"、§3.1 "eSimDuo 只讲 3-step workflow / in development"、本次任务红线 "Reusable ONLY eSyrpen/eSimject" 冲突。注：该句是 item 63（commit 3796b29）有意保留的 "eSyrpen 平台语境"，本次按最新红线收窄为仅保留 in development + 3-step 文案，需在审计中标注对 item 63 的收窄。
- 改动（最小、仅 EN 可见文案；CN/RU 术语因禁词冲突单列审计）：
  - Four→Five / 四大→五大 / Четыре→Пять（6 文件 12 行；`products/index.html` meta/og 同时把 "single-patient-use and reusable" 改为 "single patient use and reusable"）。
  - EN 可见描述对齐 JSON-LD 标准句：
    - Multtipen: "Single patient use, adjustable multi dose, disposable pen injector ..."（meta/og/hero + 首页卡 + products 卡/badge + 交叉卡）。
    - Simject: "Single patient use, disposable, multi dose auto-injector platform ..."（同上位置）。
    - eSyrpen: "Reusable electronic smart pen injector ..."（meta/og/hero + 首页/products 卡 + 交叉卡）。
    - 注意：`tools/check_site.py:19` 禁用 `multi-dose`（连字符）但允许 `multi dose`（空格，JSON-LD 同款）；不得引入 `multi-dose` / `多剂量` / `cartridge` / `卡式瓶` / 禁词清单首项（未公告项目）。
  - eSimDuo：三语 `products/dual-chamber/index.html:168` 删除 "on the eSyrpen reusable platform / 基于 eSyrpen 可重复使用平台 / на многоразовой платформе eSyrpen"，保留 in development + no launch dates；三语 `products/esyrpen/index.html:140` 删除 "built on the eSyrpen platform / 基于 eSyrpen 平台打造 / на базе платформы eSyrpen"，保留 "Two molecules, one pen, three steps" + "in development"。
- 验收：`grep -rnE 'Single-patient-use|Four injection|Four platforms|四大注射|四大平台|Четыре платформ|Четыре платформы'` 在 EN/CN/RU 内容页 0 命中（answers 表格的 "Single patient use, disposable" 与 CN/RU 其他保留项除外，逐项列证据）；`grep -rn 'eSyrpen.*reusable platform\|eSyrpen 可重复使用平台\|многоразовой платформе eSyrpen'` 0 命中；`gate-all` 全绿。

### 快赢 3 — 正文可读性（行宽 + balance/pretty）

- 问题：`.impeccable` 渲染扫描 2 个 warning 均来自 `.section-head p` 行宽 ~95-97 字符（`assets/css/site.css:69-70` 未限行宽；`products/multtipen` section 3、`capabilities` section 2）；全站还有大量 `straggler`（段末孤词）与 `unbalanced-heading`（标题末行过短）advisory。`h1,h2,h3` 未设 `text-wrap: balance`，正文未设 `text-wrap: pretty`。
- 改动（仅 `assets/css/site.css`，不改品牌 token）：
  - 标题规则块加 `text-wrap: balance;`
  - 新增 `p, li { text-wrap: pretty; }`
  - `.section-head p` 加 `max-width: 62ch`（按渲染复测微调 58–65ch，直至两个 line-length warning 清零）
- 验收：渲染 URL 模式（带 config）复扫关键页 + 全量 57 页：warning 0；advisory 数量较基线下降；`bash tools/design-check.sh` exit 0（并注明其静态扫描局限）；如仍有无法清零的 warning，才在 `.impeccable/config.json` 记最小范围 exception 并说明理由。

## 不做（本轮范围外，写入审计排序清单）

- eSimDuo "Dual Chamber" 裸称（footer/Programs 卡/FAQ 表/answers 标题）— item 63 有意保留的类目词，需 Alex 最终确认，不盲改。
- CN/RU 产品术语与 checker 禁词冲突（`多剂量`/`multi-dose`）— 需先改 checker 或由 Alex 定中文/俄文标准句，不绕过门禁。
- Capabilities 页对外披露客户组合产品注册预计批准时间（`capabilities/index.html:193,197`）— 需 Alex/RA 确认，不擅删。
- News 占位页、skip-link 缺失、表单错误无障碍播报、mailto 无后端、UIUX audit 分支未合并等 — 列入 `docs/refine-20261231.md` 排序清单与建议，不做无关重构。
- 不合并 `site-refresh-geo` / UIUX 分支；不动 production DNS / 不开 production PR。

## 步骤与门禁

1. 门 1：本计划文件落盘。
2. 门 2（RED）：生成 `docs/refine-20261231/RED-evidence.txt`（grep 计数、渲染 warning/advisory、`site.js:9` 等），写入 `docs/refine-20261231.md` 初稿（≥10 条排序改进）。
3. 实现快赢 1–3（precise diff；不引入禁词；先备份无需，均为文本替换且 git 可回滚）。
4. 验证：`bash tools/gate-all.sh` → ALL PASS；`bash tools/design-check.sh` → exit 0；渲染 URL 复扫；链接检查 broken=0；grep 复核；对关键页做 before/after 截图或 checker 对比（`docs/refine-20261231/`）。
5. 提交（排除 AGENTS.md、.bak、临时文件）并 `git push origin HEAD:main`；记录 staging URL `https://alexchong8.github.io/summed-website/`。
6. 门 3：`plans/2026-12-31-refine-website.selfcheck.md` 逐条贴证据自检。
7. 门 4：独立 subagent（非 fork、未见本会话）只读复审 → `plans/2026-12-31-refine-website.review.md`；blocker 清零后收尾。
8. `worker_done`（task-id task_6b608b58ed1f，dispatch-id ctx_6aa3f6bfa4e3，outcome succeeded，真实 `--files-modified`），杀本地 HTTP server。

## 风险与缓解

- 本机大小写不敏感目录 → gate 假红：已修目录 casing；验证 `bash tools/fix-case-collision.sh --check` OK；审计中记录工具加固建议。
- 与未合并 `site-refresh-geo` 分支文本重叠（contact email、Multtipen 术语、dual-chamber 状态句）：在审计中显式标注重叠，提醒合并顺序；本轮只改 main，不碰该分支。
- 禁词门禁：任何新文案先 grep 禁词表；CN 术语不引入 `多剂量`。
- 链接/语言切换回归：改后跑内部链接脚本 + `check_site.py` 全部页 + gate-all。
