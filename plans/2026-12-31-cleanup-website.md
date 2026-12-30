# 计划 — Summed 官网清理轮（audit #8/#9/#13/#15/#16/#17/#18/#20）

- 任务 ID：`task_5637367e8f6e` · dispatch `ctx_af71c0eed066`
- worktree：`/Users/alexm5/orca/workspaces/09_Website/guitarfish`，分支 `AlexCHONG8/summed-site-refresh`，基线 `dc875f33ef9d7feb289eb9edc6606e57af3b495a`（= origin/main）
- 证据目录：`docs/cleanup-20261231/`
- 硬规则：`/Users/alexm5/Summed/09_Website/AGENTS.md`（gitignored，不入库）· `tools/check_site.py` 禁词门 · `~/Summed/00_Executive-Assistant/rules/product-terminology.md` · 未公告项目代号不得写入任何新增文档/计划/自检/对外文本

## 目标（一句话）

在不改生产 DNS、不削弱禁词门、不引入第三方表单服务的前提下，关闭审计清单 #8/#9/#13/#15/#16/#17/#18/#20（并顺手清理 3 语 eSimDuo URS 腔体措辞），全门禁复绿、证据入 `docs/cleanup-20261231/`、经独立复审 PASS 后提交推送 main。

## 关键决策（先定后做）

| 项 | 决策 |
|---|---|
| #8 公开夹具 | 删除 `tools/fixtures/bad_content.html`；`tools/test_check_site.py` 改为用 `check_site.FORBIDDEN[0]` / `FORBIDDEN[-1]` 动态生成系统临时目录样本跑门禁；新增回归断言仓库内不存在该夹具。新增文件不得出现未公告项目代号字面量。 |
| #9 CN/RU 术语与禁词门冲突 | **门优先**：不改 `tools/check_site.py` 的禁词表、不加 whitelist；采用等价且不含禁词的本地化标准描述并回填 CN/RU 可见产品页/交叉卡/首页（见 `docs/cleanup-20261231/terminology-decision.md`）。中文：Multtipen = 单患者使用、剂量可调节、抛弃式笔式注射器；eSyrpen = 可重复使用电子智能笔式注射器/平台；Simject = 单患者使用、抛弃式、多剂次自动注射器平台。俄文：Multtipen = шприц-ручка одноразового применения для одного пациента с регулируемой дозой；eSyrpen = многоразовая электронная умная шприц-ручка；Simject = автоинжектор для одного пациента, одноразового применения, многодозовый。外部术语真源不在本仓库，本单只落网站口径与决策文档，不直接改外部规则文件。 |
| #13 对比度 | 保留锁定品牌 token 不变，新增文字安全派生色 `--brand-text: #006DA3`（白底 5.65:1 / 米白 5.45:1 / 浅蓝 4.96:1），用于 `a:hover`、`.section-kicker`、`.btn--primary` 背景、`.step .step-n`；`.form-error` 改 `#A55212`（白底 5.5:1）。从 `.impeccable/config.json` 删除 `low-contrast` 全局豁免；用渲染态全量扫描确认 0 低对比度。 |
| #15 预测批准日期 | 删除 capabilities 两处月份预测，改为无日期的 review 状态：「Customer combination product registration — FDA review in progress」「Simject program, English notified body — review in progress」。 |
| #16 裸 Dual Chamber | 全站清除所有大写空格形式 `Dual Chamber`（共 60 处）：英文导航/页脚/交叉卡/Programs/FAQ/面包屑/正文标签改为 `Pen Injector`；标题改为 `eSimDuo smart dual-chamber pen injector` 标准描述；RU/CN 同步本地化（RU 用 `Умная двухкамерная шприц-ручка`/`eSimDuo` 等，CN 保留合规的「双腔注射笔」）。允许小写连字符描述 `dual-chamber pen injector`。在 `docs/geo/geo-checks.py` C09 增加硬断言 `\bDual Chamber\b` 不得出现，先拿 RED 再清零。 |
| #17 联系表单（静态站） | 不接第三方表单服务。保留 `mailto:bd@summed-medtech.com` 提交并预填 subject/body（改为按语言/公司预填并兼容旧字段）；新增显式邮箱展示 + 一键复制邮箱按钮 + 一键复制完整询盘（Subject/Body）按钮，剪贴板不可用时降级提示；三语同改，状态文案 `aria-live`。 |
| #18 大小写冲突工具 | 重写 `tools/fix-case-collision.sh`：用 Python 内嵌逻辑从 `git ls-files` 自动发现全部文件/目录大小写冲突（不写死 3 对），修复模式设置非规范变体 skip-worktree、从索引还原规范小写文件、把磁盘目录 casing 归一化为小写；`--check` 同时校验 disk 目录 casing、规范文件内容与 skip-worktree 标志。新增临时 git 仓库回归测试。 |
| #20 未合并分支 | 不合并任何旧分支。逐支检查并落 `docs/cleanup-20261231/branch-review.md`：`origin/AlexCHONG8/geo-week1` 已是 main 祖先（已合入）；`site-refresh-geo` 为 12-29 旧设计替代稿，被当前 main 取代且重跑会引入旧资产/冲突；UIUX fix/evidence 为 11 月旧设计/旧截图，被当前重设计取代；全部保留原分支不删。 |
| 可选 URS 腔体措辞 | 去掉 3 语 `answers/dual-chamber-pen-injector` URS 句与 FAQ JSON-LD 中 `chamber volumes/chambers/腔室/объёмы камер`，只保留 dose format + human factors。 |

## 步骤（每步可验证）

1. **基线/RED 证据**：跑并存 `gate-before.txt`、`links-before.txt`、`case-check-before.txt`、`terms-before.txt`（含 60 处计数）、`contrast-before.txt`、`dates-before.txt`、`fixture-before.txt`（仓库存在 + staging HTTP 状态）、`branches-before.txt`、`c09-before.txt`（新增 C09 规则后 RED）。
2. **测试先行**：先改 `tools/test_check_site.py` 动态夹具 + 缺夹具断言（RED）；先加 `geo-checks.py` C09 裸称检查（RED）；先写大小写工具回归测试（RED）；写联系表单验证脚本（RED：当前无复制按钮/本地化预填）。
3. **实现 #8/#13/#15/#16/#9/#17/#18/#20/可选 URS**：按上表最小改动；不新增未公告 token 字面量；不动品牌锁定 token；不接外部表单服务。
4. **工具自检**：跑 `bash tools/fix-case-collision.sh` 与 `--check`、`python3 tools/test_fix_case_collision.py`、`python3 tools/test_check_site.py`、联系表单 Playwright/node 测试。
5. **全量门禁与扫描**：`bash tools/gate-all.sh`、`python3 tools/check-links.py .`、`git diff --check`、三语禁词 grep、`Dual Chamber` grep、对比度计算、`impeccable@4.8.0 detect` 渲染态全量扫描（低对比度 0）、日期 grep，输出存 `*-after.txt`。
6. **提交/推送/Staging 验证**：commit 实现+证据；push `origin HEAD:main`（直接重试 loop）；curl 验证 staging `/contact/`、`/products/`、`/answers/pen-injector-oem-faq-12-questions/` 200、`/tools/fixtures/bad_content.html` 404，记录 `push-and-staging.txt`。
7. **门 3 自检 + 门 4 独立复审**：写 `plans/2026-12-31-cleanup-website.selfcheck.md`（逐条贴命令输出）；派全新独立上下文 reviewer（禁止 fork）按判据复审，结论落 `plans/2026-12-31-cleanup-website.review.md`；修到 PASS，回执落盘并提交推送。

## 验收判据（可复跑）

1. `bash tools/gate-all.sh` → `ALL PASS`；`python3 tools/check-links.py .` → `broken=0`；`git diff --check` → exit 0。
2. `python3 tools/test_check_site.py` 全过；`test -e tools/fixtures/bad_content.html` 为假；`git ls-files tools/fixtures/bad_content.html` 为空；新增文档/测试无未公告项目代号字面量。
3. `grep -RIn --include='*.html' '\bDual Chamber\b' . --exclude-dir=.git --exclude-dir=tools` 输出 0；GEO C09 PASS；CN/RU 三语 `多剂量|multi-dose|卡式瓶|cartridge` 可见文本 0。
4. CN/RU 产品页标准描述三元素齐全且包含「电子智能」/电子 умная；无新增禁词。
5. 对比度脚本所有文字组合 ≥4.5:1（大字 ≥3:1）；`.impeccable/config.json` 无 `low-contrast` 豁免；渲染态全扫 `low-contrast` 0。
6. `grep -nE 'Mar 2027|2027|estimated approval|approval expected' capabilities/index.html` 输出 0。
7. 三语联系页含显式 `bd@summed-medtech.com` 与复制按钮；`composeContactMailto`/payload 预填 subject/body 测试通过；无第三方表单 action/endpoint。
8. `bash tools/fix-case-collision.sh --check` → `CASE-COLLISION: OK`；`git ls-files -v | grep -c '^S '` = 3；磁盘 `contact`/`cn/contact`/`ru/contact` 小写；临时仓库大小写回归测试通过。
9. `docs/cleanup-20261231/branch-review.md` 覆盖全部 5 个远端/本地未合并分支并给出结论；主分支未 merge 任何旧分支（`git log --merges main..HEAD` 不含本轮 merge）。
10. Staging：`/contact/` `/products/` FAQ 200；被删夹具 URL 404；无生产 DNS 改动。
11. 独立复审结论 `PASS` 落盘 `plans/2026-12-31-cleanup-website.review.md`；最终 H SHA 与 push 记录在 `docs/cleanup-20261231/push-and-staging.txt`。

## 已知风险 / 边界

- 品牌浅蓝 `#0080C0` 仍保留为装饰色（渐变/边框/focus ring），文字场景改用 `--brand-text`；需用渲染扫描确认无残留 low-contrast。
- Dual Chamber 改名为大面积三语替换，注意不要误改 URL、CSS 类、注释、`dual-chamber` 小写描述及结构化数据 URL；改后逐项 diff 与门禁复核。
- `tools/check_site.py` / `docs/geo/geo-checks.py` 既有未公告 token 字面量属历史公开工具文件，本单只删公开夹具、不在新文件复述该 token，不做历史清洗。
- 外部术语规则文件不改；CN/RU 本地化标准句以门禁等价表述落网站，并在决策文档中写明给规则 owner 的同步建议。
- 旧分支仅记录保留理由，不删除、不合并；无生产 DNS/ICP 变更。
