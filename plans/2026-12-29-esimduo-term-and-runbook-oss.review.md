# 独立复审报告 — 2026-12-29-esimduo-term-and-runbook-oss

- 复审人：reviewer-esimduo（独立 subagent，全新上下文，非实现者）
- 工作树：`/Users/alexm5/orca/workspaces/09_Website/hammerhead`，分支 `AlexCHONG8/geo-esimduo-term`（HEAD = `04745f5`）
- 复审对象：`3796b29`（item 63 术语统一）+ `04745f5`（item 67 runbook v2），验收标准 = `plans/2026-12-29-esimduo-term-and-runbook-oss.md`
- 复审方式：只读 + `git show` 父提交复算 RED + 复跑 answers-checks / gate-all / design-check + 全站 grep 逐处人工判断
- 未改动任何业务文件；本文件是唯一新增产物。未执行 checkout/stash/reset/fix-case-collision，未 push；`git ls-files -v | grep -c '^S '` = **3**（skip-worktree 完好）。

## 结论：**放行（PASS）** — 0 blocker / 0 major / 5 minor（建议修，均不阻断）

12 项复审范围全部 PASS。术语统一干净（html 0 命中、RED 证据经父提交复算属实）、runbook v2 结构完整且未验证项纪律良好、三门复跑全绿。发现 5 条 minor 均为文档表述/一致性级别，不影响发布与切换安全。

---

## 逐项核查记录

### A. 术语统一（item 63，commit 3796b29）

#### A1 全站禁词 grep — PASS

```
$ grep -rni "eSyrpen Dual\|eSyrpen 双腔" --include='*.html' .
(无输出) exit=1   → html 0 命中 ✅
```

非 html 命中逐处判断（全仓 grep，共 12 行）——全部属合规语境，无产品名残留：

| 文件 | 性质 | 判定 |
|---|---|---|
| `plans/2026-12-29-esimduo-term-and-runbook-oss.md`（5 行） | 派单规格本身（把禁词写成规则），`88f36a1` 引入，不在本 commit 范围 | 合规 |
| `plans/…-oss.selfcheck.md`（3 行） | task-gate ③ 自检单，描述检查 | 合规 |
| `docs/geo/evidence/esimduo-term-A15-RED/GREEN.txt` | RED/GREEN 证据（RED 记录改前 FAIL） | 合规 |
| `docs/geo/answers-checks.py` L23/L441 | 检查脚本 token 本体 | 合规 |

`docs/chrome.md`：L40 导航 Innovation 组 label 已 = `eSimDuo`（含 `drop-new In development`）；L77 `Dual Chamber` 为 footer Reusable 组分类链接（见 A4）。sitemap.xml 无产品名（仅 URL）；py 脚本仅检查 token。

#### A2 三页 dual-chamber 核验 — PASS

| 项 | en | cn | ru |
|---|---|---|---|
| 产品名 | L6 title / L139 等均 eSimDuo | L6「eSimDuo 双腔注射笔」 | L6「eSimDuo, умная двухкамерная шприц-ручка」 |
| 状态 | L71 badge `In development`；L167 h2；L168 "in active development" | L48 `在研`；L7 meta「研发中」；L168「开发中」 | L48/L71 `В разработке`；L168「в активной разработке」 |
| 上市时间 | L168 "No launch dates are being communicated" | L168「现阶段不对外公布任何上市时间」 | L168「даты вывода на рынок не раскрываются」 |
| zero dose-setting | `grep -rni "zero dose\|dose-setting"` 三页 **0 命中**（ru 仅有普通叙述「доза/дозировку」，非 Multtipen 卖点话术） | 同 | 同 |
| JSON-LD | L225 `"name": "eSimDuo"`；L246 `"alternateName": "Smart dual-chamber pen injector"`（三页一致，已无 eSyrpen 字样）；`@type: Product`，brand/manufacturer = Summed Medtech（legalName 全称正确） | 同 | 同 |

日期扫描：三页仅 footer © 2026 与 ICP 号（站壳 chrome，非产品日期），符合 AGENTS.md 规则 4。

#### A3 eSyrpen 残留逐处判断 — PASS

dual-chamber 三页中 eSyrpen 仅 3 类出现处，全部属「可重复使用平台」合规语境：

- L44：导航 Reusable 组 → `../esyrpen/index.html` 链接（chrome.md L38：Reusable 组**只有** eSyrpen；eSimDuo 在 Innovation 组并带 In development 徽标，未混入 Reusable 组 ✅）
- L168：状态句主语 eSimDuo + 平台归属「on the eSyrpen reusable platform / 基于 eSyrpen 可重复使用平台开发中 / на многоразовой платформе eSyrpen」——正是规格允许的平台语境
- L198：footer 相关产品链接

answers 三语双腔页：eSyrpen 仅出现在导航（L132/134）与 footer（L222）链接，正文产品指称全部 = eSimDuo（hero L160、FAQ L65 JSON-LD、对比表 L176 表头、L192 结论段）。术语真源 §3.1「eSyrpen 只指可重复使用平台/平台家族」逐处满足。

#### A4 裸 "Dual Chamber" 残留判断 — PASS（附 1 条 minor 建议修）

全站 60 行含 "Dual Chamber"，其中 54 行不带 eSimDuo 上下文。分类判定：

| 语境 | 位置 | 判定 |
|---|---|---|
| footer Programs 链接 `<li><a …>Dual Chamber</a></li>` | 全站每页（235/186/223 等行） | **可留**：类目/项目词，不挂 eSyrpen 品牌，与 URL slug `dual-chamber` 一致 |
| 面包屑 JSON-LD `ListItem name: "Dual Chamber"` | answers/dual-chamber L41 | **可留**：分类词 |
| answers 页 title「Dual Chamber Pen Injector: …」 | L6/L11 | **可留**：产品类目描述词（§3.1 描述符本身即 smart dual-chamber pen injector） |
| Programs 卡「Dual Chamber development」（en L200）/「Разработка Dual Chamber」（ru L200）/「双腔注射笔开发」（cn L200） | index.html | **可留**：项目词 |
| FAQ 对比表行「eSimDuo Dual Chamber」 | faq-12-questions L388 | **可留**：产品名 eSimDuo + 类目词并写，无品牌错挂 |

**minor-5（建议修，不阻断）**：4 个兄弟产品页的跨产品卡标题未随首页/总览卡一起改——`products/{esimject,esyrpen,multtipen,simject}/index.html` ×3 语言 = **12 处** `<h3>Dual Chamber</h3>`（约 L153/139）。首页产品卡与总览卡同类组件均已改 `eSimDuo`（index.html L139、products/index.html L137），站内同类卡出现两套叫法。因该卡不挂 eSyrpen 品牌、目标页正确命名 eSimDuo、且派单规格第 2 条未把兄弟产品页列入必改范围，判**建议修**：下一次界面改动顺手统一为 `eSimDuo`。

#### A5 URL/路径/sitemap/hreflang/stub 零改动 — PASS

- `git show 3796b29 --name-status`：59 M + 2 A（evidence 文件），**无 R/D**，无路径移动。
- 57 个 html 全部为纯 label 文本行改动；`git show 3796b29 -- '*.html' | grep -E "^[+-].*(hreflang=|rel=\"canonical\"|<loc>)"` = **0 行**（此前 grep 到的 hreflang PASS 行均来自新增 evidence 文本文件）。
- `git show 3796b29 04745f5 -- sitemap.xml robots.txt CNAME` = **0 行 diff**。
- stub：diff 中 newsinfo/Contact 大写 stub **0 触碰**（grep 命中的 contact 三页为小写真页，且改动仅为导航 label）；`skip-worktree` 计数 = 3 完好。
- diff 构成与 commit message 吻合：57 html + chrome.md + answers-checks.py + 2 evidence = 61 files。

#### A6 answers-checks.py 17 项 + RED/GREEN 真实性 — PASS

复审人本机复跑：

```
$ python3 docs/geo/answers-checks.py
… [PASS] ×17 …
== ANSWERS-CHECKS: ALL PASS (17 passed) ==   EXIT=0
```

RED 证据真实性（对父提交 `3796b29^` = 改前状态机械复算）：

| RED 声称 | 复审人复算 | 一致 |
|---|---|---|
| grep html 命中 86 行 | `git grep -i -c "eSyrpen Dual\|eSyrpen 双腔" 3796b29^ -- '*.html'` → **86** | ✅ |
| FAIL 行列 404.html / about / anji / dual-chamber-answers 等含 'eSyrpen Dual' | `git show 3796b29^:<file>` 逐一 grep → 均 ≥1 命中 | ✅ |
| 1 FAIL / 16 passed | RED 文件如此记载；时间线 RED 07:02:22 → GREEN 07:08:23 → commit 07:08:51 自洽（测试先行成立） | ✅ |

GREEN 证据与本机复跑完全一致（17 PASS、gate-all 全绿、design exit 0、禁词 0）。

**minor-1（建议修）**：检查标签冲突——`answers-checks.py` L333（资产深度检查）与 L449（本次新增禁词检查）**都叫 A15**，输出里出现两行 A15。规格与 commit message 引用「新增 A15」会产生歧义。建议新检查改称 A16（或旧检查改名），下次动该脚本时顺手处理。

### B. runbook v2（item 67，commit 04745f5）

#### B1 结构完整性（每步控制台路径级）— PASS

`docs/geo/dns-cutover-runbook-oss-20261229.md`（197 行）逐节核对：

| 规格 要求 | 落点 | 判定 |
|---|---|---|
| 谁做什么表 | §0：Alex=控制台全部操作；Hunter=门禁+切后验证+IndexNow+GSC+报告，明确「控制台任何按键」为红线 | ✅ |
| OSS 建桶 region 推荐+理由 | §2.1：cn-hangzhou，理由=备案主体浙江/离安吉近，备选 cn-shanghai，「以控制台可选区为准」 | ✅ |
| 静态托管开关 | §2.2：开、默认首页 index.html、404 页 404.html；含 bucket 默认域名强制下载坑（标注未本机复验） | ✅ |
| 上传两条路 | §2.3：路 A GitHub Action（RAM 子账号最小权限 + Secrets + workflow 由 Hunter 起草不代写死）、路 B ossutil 命令级，含 exclude 清单 | ✅ |
| CDN 加速域名/免费证书/缓存规则 | §3.1（源站选 OSS 同 region、加速区域仅中国内地+备案理由）、§3.2（免费证书步骤+强制 HTTPS）、§3.3（html 60–300s / css·img 30 天 / sitemap 300s + 发布后刷目录纪律） | ✅ |
| apex 三方案 | §3.4 A 裸域 CNAME（标注理论 RFC 冲突、未验证）/ B 显性 URL 转发（301/302 未验证）/ C 不接（含旧站 apex 解析事实），互斥说明+MX 共存约束 | ✅ |
| DNS 记录表含旧值快照 | §4：www/apex 旧值（kunlunle/kunluncan + A 段）、MX mxbiz1/2.qq.com、SPF TXT、NS 均列旧值；动作列明确 www=改、@=改(二选一)、MX/TXT/NS=不动；操作顺序 www→验证→@；TTL 600 | ✅（快照与旧 runbook §2 同源同值） |
| ICP 接入商前置检查 | §1 P3（两个核实入口）+ P4（迁移阻断项，标「先做」）+ §7 U1 | ✅ |
| 切后验证复用 | §5：`dns-cutover-check.sh post` 全清单展开 + IndexNow（tools/indexnow-submit.sh 退码 0）+ GSC 前缀属性（含 12-29 实测「现账号零验证属性」依据）+ stub 抽查 3+3 | ✅ |
| 回滚节 | §6：触发条件四条（与旧 runbook 同口径）+ 逆向步骤 + 「只停用不删除」纪律 + 成本 | ✅ |

#### B2 未验证项单独成表、无「未验证写成已验证」 — PASS

- §7 独立表 U1–U8，逐条带影响与核实入口。
- 正文口吻复核（grep 全部「未验证/需控制台确认/以实际为准」分布 L25/26/43/54/89/94/100/118/119/183）：每个不确定点在正文位置均有就地标注，P5（DNS 快照）是唯一标 ✅ 的项且有 `/tmp/dns-backup-20261229.txt` 实据支撑。
- **minor-4（建议修）**：§3.2「（阿里云 DigiCert 免费版，自动申请+续期）」中「自动申请+续期」为平铺断言，U4 只覆盖「申请入口/签发时限」未覆盖「自动续期」。建议把续期子项并入 U4，控制台核实前不当既定事实引用。

#### B3 无客户/NDA/未公开信息 + 术语红线逐词 — PASS

- 禁词/未公告项目：`grep -in "multtiject|innogen|cassette"` = **0 命中**；客户名/NDA 词扫描 = 0 命中。
- 产品名拼写：runbook 全文**不含任何产品名**（Multtipen/Simject/eSyrpen/eSimject/eSimDuo/Summed Medtech 计数全 0；grep 自检通过：Alex=14、阿里云=18），从根上消除拼错面。全文提及的主体只有 浙ICP备2021012962号（真号）+「浙江森迈合创医疗科技有限公司」（全称正确，L25）+ Anji 工厂（L150，公开信息）+ 腾讯企业邮 MX（基础设施事实）。无 Reusable 归属问题（无产品话术）。ICP 占位符已废除的规则未违反。

#### B4 旧 runbook 保留+指路；数字口径 — PASS（附 2 条 minor 建议修）

- 旧 runbook 保留，头部 3 行指路（「本方案已被 v2 取代…作历史方案 + DNS 快照(§2)与回滚参数(§5)参考」），指向正确。
- **数字口径机械对账**（复审人逐条实数）：

| 口径出处 | 拆分 | 实测 |
|---|---|---|
| 旧 runbook §1 | 49 = 25 顶级 + **24** newsinfo | — |
| redirect-map.md 行25 | 48 进映射，差额 1 = `/` | — |
| manifest/map 表/dns-cutover-check.sh 三方一致 | 48 = **25 顶级 + 23 newsinfo** | manifest 144 行 = 75(25×3)+69(23×3)；map 表 48 行=25+23；check 脚本 OLD 26 项(含 `/`，跳过)=25 + NEWS 23 个 id；仓库 newsinfo 23 id ×3 语言=69 实数 |

  三方机械清单完全一致，**无 stub 缺口**；49−48 的差额按 redirect-map 行 25 = `/`（新首页同路径承接，无需 stub）。即：旧 runbook §1「24 条 newsinfo」是对 49 的误拆（应为 25顶级+`/`+23 newsinfo），v2 §8 沿用了这个 24，又与同句「去重 23 个 id × 3」并置。
  **怎么读**：以 48×3=144 与 check 脚本 NEWS 23 个 id 为准；「24」不作事实引用。
- **minor-2（建议修）**：v2 P2/§5 措辞「144 stub（48 旧顶级 URL + newsinfo）」不准——48 已含 newsinfo（25+23）。建议改为「144 stub = 48 条旧 URL（25 顶级 + 23 newsinfo）× 3 语言」。
- **minor-3（建议修）**：v2 §8 建议补一句「49−48 差额 = `/`（新首页承接），newsinfo 实为 23 条（redirect-map 行 25 机械比对零差异）」，消除「第 24 条新闻没 stub」误读。（复审人尝试抓线上旧站 sitemap 复核原 24 出处：HTTP 429 限流无法取证，不影响上述仓库内三方一致结论。）
- §8 其余口径（正文不迁移、唯一找回来源=旧站 CDN 源/存档、meta-refresh 维持、CDN 边缘 301 不做）与 Alex 四问拍板逐条对齐，无冲突。§9 明确 LinkedIn 不在本任务范围。

### C. 门禁复跑（复审人本机） — PASS

```
$ bash tools/gate-all.sh          # exit 0
== ICP-CHECKS: ALL PASS (18 passed) ==
== GEO-CHECKS: ALL PASS (30 passed) ==
== REDIRECT-CHECKS: ALL PASS (14 passed) ==
GATE-ALL: ALL PASS

$ bash tools/design-check.sh      # exit 0（输出见 /tmp/review-design-check.txt 尾部 2 files scanned…）
```

复审全程未触碰工作树业务文件；门禁为只读检查。

---

## 发现的问题清单

**必须修（blocker/major）：无。**

**建议修（minor，均不阻断，可下次顺手）：**

1. **answers-checks.py A15 标签冲突**：L333 资产深度检查与 L449 新增禁词检查同名 A15，输出/证据出现两行 A15，引用有歧义。建议新检查改 A16。
2. **v2 runbook P2/§5 stub 口径措辞**：「144 stub（48 旧顶级 URL + newsinfo）」应为「48 条旧 URL = 25 顶级 + 23 newsinfo ×3 语言 = 144」。
3. **v2 §8 「24 条 newsinfo」沿用旧 runbook 误拆**：与同句「23 个 id ×3」并置矛盾；建议补「差额 1 = `/`」说明（redirect-map 行25）。线上旧站 sitemap 429 无法复核原出处，仓库内三方机械清单一致、无缺口。
4. **§3.2 「自动申请+续期」断言未入 U4**：免费证书续期策略未经控制台核实，建议并入 U4 未验证清单。
5. **12 处兄弟产品页跨产品卡 `<h3>Dual Chamber</h3>`**（products/{esimject,esyrpen,multtipen,simject} ×3 语言，约 L153/139）：首页/总览同类卡已改 eSimDuo，站内不一致；不挂 eSyrpen 品牌，建议下次界面改动统一。

**观察（不在本两 commit 范围，报备 lead）：** plans/ 目录（含派单 spec 中的禁词字样）会随 GitHub Pages 直出 repo 文件——属 main 既有结构决策（`88f36a1` 引入，本单之前），如需收敛另行立项。

## 最终结论：**放行**

两个 commit 忠实落地派单规格全部验收点；测试先行证据真实（父提交复算吻合）；URL/sitemap/hreflang/stub 零改动；runbook v2 未验证项纪律良好、不含敏感信息；三门全绿。5 条 minor 建议随下次改动顺手处理，不构成本单打回理由。
