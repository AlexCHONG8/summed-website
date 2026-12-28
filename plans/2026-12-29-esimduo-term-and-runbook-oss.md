# 派单：eSimDuo 术语统一 + 切换 runbook v2（阿里云 OSS+CDN）· 2026-12-29

> 两个交付件，一个 worker，一个分支。来源：Chief handoff（eSimDuo，Alex 12-20 已定）+ item 67 Alex 12-29 拍板（托管/执行/跳转/新闻四问）。
> 硬约束：模型 `glm-coding/glm-5.3-flash`；**不 push main**；生产 DNS / OSS 控制台一个键都不碰（只写文档）；LinkedIn 不碰。

## 开工前两件事（顺序固定）

1. `cp /Users/alexm5/Summed/09_Website/AGENTS.md ./AGENTS.md`（不入库，每个 worktree 都没有；含禁区+术语红线）。
2. `bash tools/fix-case-collision.sh`，验收 `git ls-files -v | grep -c '^S '` = **3**。
3. `git fetch origin && git merge origin/main`（main 已推进：`ee067a2` 全站 Organization 锚点 + T09c、`e1a80a1` stub 页脚实体、`360a436` 门禁加固、answers 三语合入）。

## 交付件 A：eSimDuo 术语统一（item 63）

### 事实与规则（Chief handoff 原文口径，Alex 12-20 定）

- 双腔产品对外**一律写 eSimDuo**（en: `eSimDuo` · smart dual-chamber pen injector；cn: `eSimDuo` 双腔注射笔；ru: `eSimDuo` — ум двухкамерная инъекционная ручка? 以现译法为准，产品名保留 eSimDuo 拉丁原文）。
- **不得写** Multtipen 指双腔；**不得套用** Multtipen 的 zero dose-setting 话术。
- `eSyrpen` 仅指可重复使用平台/平台家族 —— 凡「eSyrpen Dual Chamber / eSyrpen 双腔注射笔 / eSyrpen двухкамерная」字样一律清除。
- 状态仍写 **in development**（cn: 研发中；ru: в разработке）；**不公布上市时间**；现有 US DMF 044730 (Type III) 口径若在该页出现则保持不动。

### 现状（lead 实测）

- `products/dual-chamber/index.html`（en/cn/ru 三页）现用「eSyrpen Dual Chamber / eSyrpen 双腔注射笔」。
- 首页/产品总览卡、`answers/dual-chamber-pen-injector/` 三语页、JSON-LD `name` 字段、sitemap title 需逐一排查。
- 全站 grep：`grep -rn "eSyrpen Dual\|eSyrpen 双腔\|Dual Chamber" --include='*.html' .` 逐条判改。

### 改法

1. **测试先行（task-gate ②）**：先写断言再改 —— 在 `docs/geo/answers-checks.py`（或 geo-checks.py，你选更贴的）加一条站点级禁词检查：`eSyrpen Dual Chamber` / `eSyrpen 双腔注射笔` / 俄语对应串 全站 0 命中；先跑出 RED 证据存 `docs/geo/evidence/`。
2. 改三语 dual-chamber 页 + 首页卡 + 总览卡 + answers 双腔页 + JSON-LD name（如含旧名）。
3. eSyrpen 字样只允许出现在「可重复使用平台」语境；每处改动在 PR 描述里列行号。
4. 不改 URL/路径/sitemap 结构（C04 hreflang 不动）；不动 stub。
5. **不碰** `~/Summed/00_Executive-Assistant/rules/product-terminology.md`（lead 自己改）。

### 验收（贴输出）

- 新禁词检查 RED→GREEN 证据各一份。
- `bash tools/gate-all.sh` → 18+30+14 全 PASS；`python3 docs/geo/answers-checks.py` → 16 PASS；`bash tools/design-check.sh` → exit 0。
- `grep -rni "eSyrpen Dual\|eSyrpen 双腔" --include='*.html' .` → 0 命中。
- 双腔三页均含 in development 研发中表述、无上市时间、无 zero dose-setting。

## 交付件 B：切换 runbook v2 —— 阿里云 OSS+CDN（item 67）

### Alex 12-29 拍板（照抄，不得另立口径）

1. 托管 = **阿里云 OSS+CDN**（GitHub Pages 降级为 staging/源码托管）。
2. DNS 执行人 = **Alex 本人登录阿里云万网**按 runbook 改记录（本机无凭据，agent 不代操作）。
3. 旧 URL 跳转 = **维持已上线的 meta-refresh 软跳转**（144 stub），本期不做 CDN 边缘 301。
4. 旧新闻正文**不迁移**；newsinfo 旧链接统一落 `/news/`（现 stub 已是此行为）；「正文丢失」写进交付报告。

### 要写什么

新文件 `docs/geo/dns-cutover-runbook-oss-20261229.md`（旧 runbook 保留，头部加指路），给 Alex 的**控制台逐步操作单**：

- OSS：bucket 建哪个 region（给推荐+理由：备案主体在浙江，cn-hangzhou/cn-shanghai 邻近；内地节点必须绑已备案域名）、静态网站托管开关、默认首页/404、上传方式（GitHub Action 同步 or ossutil，给两条路）。
- CDN：添加 `www.summed-medtech.com`（CNAME 加速）、HTTPS 免费证书申请流程、缓存规则（html 短缓存+css/img 长缓存）、**apex `summed-medtech.com` 怎么接**：阿里云云解析根域名 CNAME 的支持度、与 MX（腾讯企业邮 mxbiz1/2.qq.com）共存的约束、显性 URL 转发 301 是否可作 fallback —— **每一条标注「已验证 / 未验证-需控制台确认」**，不许编。
- 万网 DNS 记录表：改哪几条、旧值快照（`/tmp/dns-backup-20261229.txt` 有 apex/www 旧 CNAME；MX/SPF 不动）。
- ICP 合规检查项：浙ICP备2021012962号的**接入商**是否阿里云（旧站即阿里云智能站，大概率是；若不是需先做接入备案迁移 —— 列为前置检查步骤）。
- 切换后验证：复用 `docs/geo/dns-cutover-check.sh` 的 post 清单 + IndexNow（`tools/indexnow-submit.sh`）+ GSC 前缀属性验证。
- 回滚：旧 DNS 记录还原步骤。
- 顶部加「谁做什么」表：Alex=控制台操作；Hunter=切后验证+IndexNow+GSC+报告。

### 验收（贴输出）

- runbook v2 每一步都有控制台路径级描述；「未验证」项单独成表列明。
- 不含任何客户/NDA/未公开信息；术语红线逐词对照 AGENTS.md。
- 交付报告里单列「旧新闻正文丢失」声明（24 条 newsinfo 正文不再可达，仅落 /news/）。

## 流程门

- 分支 `AlexCHONG8/geo-esimduo-term`，commit 清晰分 A/B；**不 push main、不 merge**。
- task-gate 四门：计划落盘（本文件已在 main）→ RED 证据 → 自检清单 → 独立复审（subagent 全新上下文，复审报告落 plans/）。
- 完成后 worker_done 报 commit 哈希 + 四门输出 + 遗留清单。
