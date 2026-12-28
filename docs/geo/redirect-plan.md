# Redirect Plan — 旧站 48 URL → 新站静态重定向（2026-12-29）

任务：DNS 切换前，为旧站 48 条已收录 URL 在新站生成静态 meta-refresh 重定向页 + 独立检查器 + 映射文档。
（task-gate 门 1 计划文件；门 2 证据 `docs/geo/evidence/redirect-checks-{RED,GREEN}.txt`；门 4 复审 `<本文件>.review.md`）

## 目标（一句话）

旧 URL 全部可跳转到对应新页，48 个旧路径的 144 个重定向 stub 落地（顶层旧路径=目录+index.html，newsinfo=同名 .html 文件，Contact 族 3 条仅入 git 树），四道门（geo-checks / gate-all / design-check / redirect-checks）全绿，旧新闻正文未迁移事项显式写进交付。

## 验收判据（可复跑）

| 判据 | 命令 | 期望 |
|---|---|---|
| 48 旧路径重定向页存在且结构正确 | `python3 docs/geo/redirect-checks.py` | `== REDIRECT-CHECKS: ALL PASS (N passed) ==` exit 0 |
| 站点门不破 | `python3 docs/geo/geo-checks.py` | `ALL PASS (30 passed)` exit 0 |
| 页面门不破（内容页） | `bash tools/gate-all.sh` | `GATE-ALL: ALL PASS` exit 0（重定向 stub 按 manifest 跳过并打印） |
| 设计门 | `bash tools/design-check.sh` | exit 0；新页触发项要么修要么 `.impeccable/config.json` 写例外理由 |
| 映射文档 | `docs/geo/redirect-map.md` | 48 行映射 + 旧 title 证据 + 复核说明 + 旧新闻未迁移醒目提醒 |
| 禁区 | git diff 审查 | 不切 DNS、不改 Answer Hub/产品文案、不删移页面、不改 404.html、不改 geo-checks.py、sitemap 不加 stub |

## 映射数据（真源 = docs/geo/redirect-gen.py 内 MAPPING 表）

25 条顶级 + 23 条 newsinfo（`/newsinfo/<id>.html` → `/news/`），逐条旧 title 以任务卡 Alex 12-29 实测为准。
抽查大小写：`Injectionpen` / `Multtipen1` / `ElectronicDDS` 逐字一致。

## 已实测确认的约束（scratch 验证，2026-12-29）

1. **纯任务模板会让 gate-all 变红**：0s meta-refresh 在 `file://` 下使浏览器在测量中途跳走（`EMPTY: visible text 0 chars, 0 elements`，exit 1）；Chromium preload scanner 先于脚本处理 meta，脚本删 meta 救不回来（已实测）。
   → 处置：gate-all.sh 增加 manifest 跳过（`docs/geo/redirect-manifest.txt`，由生成器产出），逐条打印 `[skip]` 保持可审计；stub 结构改由 redirect-checks.py 把关。**这是对 gate-all.sh 的唯一改动，理由如上，向协调者披露。**
2. **geo-checks C04 强制 cn/ru 双胞胎页**：C04 要求每页 hreflang 三语互指且目标文件真实存在 → 每条旧路径需 `cn/<旧路径>/`、`ru/<旧路径>/` 存在 → 48×3=144 页。多余 96 页不在 sitemap、无站内入口，仅承接 hreflang/旧链，cn/ru twin 跳转到对应语言版本真页。此为不修改 geo-checks.py（禁区）前提下的唯一全绿解；披露给协调者。
3. **hreflang href 必须带尾斜杠**（`path_to_url` 保留尾斜杠，无 rstrip 比较）——与全站既有页面一致。
4. **cn/answers、ru/answers 不存在**：cn/ru twin 导航的 Answers 链接指向 EN hub（与现站 CN/RU 页同规约，Gate4 教训）。
5. stub 页需带真实 fallback 正文（moved 提示 + 7 条导航链接 + 安吉地址 + bd@ 邮箱），否则 C05/C06/C11（地址/邮箱/answers 链接，raw 含量判断）会红，同时对无 JS 用户可用。
6. **本机卷大小写不敏感（APFS，已探针证实）**：`Contact/index.html` 与真实 `contact/index.html` 同名冲突（cn/ru twin 同样冲突 ×3）。naive mkdir 会**覆盖真实联系页**。
   → 处置：141 个 stub 正常落盘；3 条 Contact 族 stub 通过 git plumbing（`hash-object -w` + `update-index --cacheinfo` + `--skip-worktree`）只进 git 树（部署产物 = git 树，GitHub Pages Linux 大小写敏感，三对文件正常共存）；redirect-checks 对这 3 条改读 git index 验内容，`git status` 保持干净、`git add -A` 不会误覆盖。
7. **newsinfo 必须是同名 `.html` 文件而非目录**：`geo-checks.py` 的 `rglob("*.html")` 会把 `newsinfo/<id>.html/` 目录也当文件扫，`read()` 直接 `IsADirectoryError` 崩溃（geo-checks 不可改，实测踩坑）。文件形态还让旧 URL 单跳直达（目录形态多一次 GH Pages 尾斜杠 301）。C03/C04 对文件页的期望 URL 无尾斜杠（`path_to_url` 只剥 index.html 后缀），模板按形态分支。
8. gate-all 的 check_site 对 stub 判 EMPTY（0s meta-refresh 跳走，见 #1），故 gate-all.sh 新增按 `docs/geo/redirect-manifest.txt` 跳过 stub 的段落（带 title 双保险：清单过期误指真页仍正常测量）——这是对现有脚本的唯一改动。

## 步骤（每步一个可验证产出）

1. 本计划文件落盘 ✅（本文件）
2. `docs/geo/redirect-checks.py` 先写先跑 → RED 证据（stub 尚不存在，exit≠0）
3. `docs/geo/redirect-gen.py`（映射真源）→ 生成 144 stub + manifest + map 表
4. GREEN：redirect-checks ALL PASS → 证据
5. 四门全跑：geo-checks / gate-all / design-check / redirect-checks → 证据存 `docs/geo/evidence/`
6. `docs/geo/redirect-map.md`：生成表 + 复核说明 + **旧新闻正文未迁移醒目提醒**
7. 门 4 独立复审（新上下文 subagent，禁 fork）→ `redirect-plan.md.review.md`，问题逐条处置
8. 提交（branch AlexCHONG8/geo-redirects，不 push——push 由协调者流程决定）

## 已知风险 / 没把握的点

- GH Pages 对目录型旧 URL（如 `/Injectionpen`）的尾斜杠 301 → stub 两跳行为未实测，staging 上线后抽 1 条目录型 + 1 条文件型（应为单跳）验证。
- 96 个 cn/ru twin 属于"为过 C04 而生"的最小合规页；已尽量做成真实可用（语言对应跳转 + fallback 导航），如 Alex 更倾向改 geo-checks 豁免 redirect 类，可后删 twin。
- `window.location.replace` 目标用根相对路径（任务卡要求）：staging（github.io 子路径）下不生效、仅生产域生效——任务卡已知并接受。
