# 自检清单（task-gate 门③）· eSimDuo 术语统一 + runbook v2 · 2026-12-29 07:09

执行者 lead · 分支 AlexCHONG8/geo-esimduo-term · commit A=3796b29 B=04745f5

## 门① 计划落盘
- plans/2026-12-29-esimduo-term-and-runbook-oss.md @ main 88f36a1（派单规格即计划，随 fetch 合入）

## 开工前置
| 项 | 结果 |
|---|---|
| cp 09_Website/AGENTS.md → ./AGENTS.md | 完成（不入库，check-ignore ✓）|
| bash tools/fix-case-collision.sh | exit 0，git ls-files -v grep -c ^S = 3 |
| git fetch origin && git merge origin/main | Already up to date（HEAD=88f36a1=origin/main）|
| 分支名 | AlexCHONG8/geo-esimduo-term（worktree 原挂同名异后缀分支，git branch -m 改名，无独有 commit）|

### 工况修复（非任务内但必须记录）
- 本 worktree 磁盘目录存储名为大写 Contact（checkout 物化顺序所致），rglob scope 含大写路径 → geo-checks C03/C04 与 redirect-checks R04-R11 基线红（stub 被当真实页读）。
- 处置：mv Contact __tmp__ && mv __tmp__ contact（三处两步改名，仅改磁盘存储名，git 树零改动），改后基线 gate-all 全绿。main worktree 本就是小写。

## 门② 测试先行
- 新增 answers-checks A15（全站禁词 eSyrpen Dual / eSyrpen 双腔 / eSyrpen двухкамерн，大小写不敏感）
- RED: docs/geo/evidence/esimduo-term-A15-RED.txt —— 改前跑，A15 FAIL（404.html 等 5+ 文件命中）
- GREEN: docs/geo/evidence/esimduo-term-A15-GREEN.txt —— 改后 ALL PASS (17 passed)

## 交付件 A 验收（逐条贴证）
```
$ grep -rni "eSyrpen Dual\|eSyrpen 双腔" --include='*.html' . | wc -l
       0
$ python3 docs/geo/answers-checks.py（尾部）
== ANSWERS-CHECKS: ALL PASS (17 passed) ==
answers exit=0
$ bash tools/gate-all.sh（尾部）
== GEO-CHECKS: ALL PASS (30 passed) ==
== REDIRECT-CHECKS: ALL PASS (14 passed) ==
GATE-ALL: ALL PASS
$ bash tools/design-check.sh
exit=0
```

### 双腔三页合规
- 状态表述: en 'In development'×3 · cn '在研'+'研发中' · ru 'В разработке'×3+'в активной разработке'
- 上市时间: 仅『不公布』句（No launch dates… / 现阶段不对外公布任何上市时间 / даты вывода на рынок не раскрываются）
- zero dose-setting / zero dose: 0 命中（三页 grep）
- JSON-LD Product.name 三页均 eSimDuo；DMF 044730 本来就不在该页（口径无需处理）

### 判改口径（grep Dual Chamber 逐条判定）
- 改：凡 eSyrpen 挂双腔（57 html + docs/chrome.md:40）
- 留：裸 Dual Chamber 作类目/项目词（footer 链接、Programs 卡、FAQ 表 eSimDuo Dual Chamber 行、answers 页标题 Dual Chamber Pen Injector）——不挂 eSyrpen 品牌名，符合红线
- 留：'eSyrpen' 平台语境（dual-chamber 页 168 行 'on the eSyrpen reusable platform' 等）——符合 'eSyrpen 仅指可重复使用平台'

## 交付件 B 验收
- docs/geo/dns-cutover-runbook-oss-20261229.md 新建：§0 谁做什么表 / §1 前置 P1-P6 / §2 OSS（region 推荐+两路上传）/ §3 CDN（证书+缓存+apex 三方案）/ §4 DNS 表（旧值快照）/ §5 切后验证 / §6 回滚 / §7 未验证表 U1-U8 / §8 正文丢失声明 / §9 24h 清单
- 旧 runbook 头部已加指路（GitHub Pages 路线降级为历史方案+快照参考）
- 不含客户/NDA/未公开信息（ICP 号=官网页脚公开号；MX/NS=公开 DNS 记录；无个人邮箱写入党 runbook）
- 生产 DNS/OSS 控制台零操作（本机无凭据，红线）；LinkedIn 零触碰

## commit 分工
- A: 3796b29 fix(geo) 61 文件（57 html + chrome.md + answers-checks.py + 2 evidence）
- B: 04745f5 docs(geo) 2 文件（runbook v2 + 旧 runbook 指路）
- 未 push、未 merge（不 push main 红线）；AGENTS.md 未入库

## 遗留/超纲事项
1. 派单写 'answers-checks → 16 PASS'：实测基线 16 项（含 A7/A7b），加禁词检查后 17 项全 PASS——16 是加检查前的基数，非偏差
2. cn 状态词沿用现站 '在研'（nav badge/hero badge），body 含 '研发中'；未统一改成'研发中'（现站全站口径一致性优先）
3. DNS 生产切换本体待 Alex 按 runbook 执行（agent 无凭据，红线）
4. newsinfo 正文数量对账：旧 runbook/派单口径 24 条系对 sitemap 49 的误拆；复审机械对账 48 旧 URL=25 顶级+23 newsinfo（差额='/'）。交付报告按双口径并列
5. （复审 minor#5，遗留）兄弟产品页跨产品卡 h3 仍为裸 'Dual Chamber'（products/{simject,esimject,multtipen,esyrpen}×3 语言，~L139/153）——合规（不挂 eSyrpen 品牌名、不在派单改法清单内），建议下次统一为 eSimDuo

## 门④ 独立复审结论（plans/2026-12-29-esimduo-term-and-runbook-oss.review.md）
- 结论：放行 PASS，0 blocker / 0 major / 5 minor
- minor#1 已修：检查标签 A15→A16（answers-checks.py + 文档头），复跑 17 PASS exit 0
- minor#2/#3 已修：runbook v2 P2/§5/§8 数量口径改为 144=48(25顶级+23 newsinfo)×3，§8 补 '差额=/' 对账
- minor#4 已修：§3.2 '自动申请+续期' 断言撤下，并入 §7 U4 未验证表
- minor#5 未修（记遗留第 5 条，超派单范围且合规）
- 复审真实性证据：RED 用父提交复算 86 命中=86、时间线 RED 07:02→GREEN 07:08→commit 07:08 自洽；复审人未改树（唯一新增=review 报告）
