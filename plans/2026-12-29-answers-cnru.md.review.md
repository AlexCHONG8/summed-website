# 独立复审报告 — 2026-12-29-answers-cnru

- 复审人：reviewer-answers（独立 subagent，非实现者）
- 工作树：`/Users/alexm5/orca/workspaces/09_Website/geo-answers-cnru`，分支 `AlexCHONG8/geo-answers-cnru`
- 复审对象：`git diff` 中 answers/ 7 个 EN 页（各 +3 行）+ untracked `cn/answers/`、`ru/answers/` 各 7 页
- 复审方式：只读页面文件 + `git diff` + 自写校验脚本（/tmp/review_answers.py，未入工作树）+ 复跑 4 个冻结/新增检查脚本 + 人工抽查
- 未修改任何页面文件；本文件是唯一新增产物

## 结论：**PASS**（0 blocker / 0 major / 4 minor）

10 项复审范围全部通过；3 条已知决策全部按计划落地；无翻译事实增删、无禁词、无结构缺失、JSON-LD 全部合法。

---

## 逐项核查记录

### 1. EN 7 页 diff 纯度 — PASS
`git diff answers/`：7 文件合计 21 insertions、0 deletions；每页恰好 3 行 `<link rel="alternate" hreflang=...>`，插入位置紧跟 canonical 行；无正文 / lang-switch / canonical 改动。
复证：`git diff --stat` = 7 files changed, 21 insertions(+)；`git diff answers/index.html` 的 + 行仅 3 条 hreflang（canonical 行本身未动）。

### 2. 翻译忠实度抽查 — PASS
**结构对齐**（自写脚本逐页统计，三语完全一致）：

| 页 | H2 数（EN=CN=RU） | 表格行（含表头，EN=CN=RU） |
|---|---|---|
| faq-12-questions | 15 | [13, 6] |
| moq-dmf-lead-time | 5 | [5] |
| disposable-vs-reusable | 4 | [5] |
| dual-chamber | 3 | [4] |
| anji-plant-audit | 4 | [3] |
| how-to-start | 4 | [6] |

**FAQPage 问题数**：EN=CN=RU 逐一相等（12/4/3/3/3/4）。

**数字与事实（逐条对照行号）**：
- MOQ 1,000/50,000：CN faq L264、moq L159/173；RU 用空格分隔 `1 000 / 50 000`（faq L75/264、moq L141/159/173）✓
- 0.75 mL / 0,75 мл：faq CN L318 / RU L318；disposable CN L175 / RU L175 ✓
- ~8 N / 8 Н：faq CN L318 / RU L318（около 8 Н）✓
- <10 s / 10 秒 / менее 10 секунд：同上行 ✓
- 4–6 周 ARO / 4–6 недель ARO：moq CN L160/RU L160；how-to CN L141/RU L141、表格第 5 行 CN L163/RU L163；faq CN L282/RU L282 ✓
- US DMF No. 044730 (Type III)：所有 DMF 出现处均带编号与 Type III；RU 写法 `DMF США № 044730 (Type III)`（faq RU L83/273/147、moq RU L161/182）✓；CN 保留 `US DMF No. 044730 (Type III)` ✓
- <0.5 s / 低于 0.5 秒 / менее чем за 0,5 секунды：disposable CN L176 / RU L176（EN L174 "under 0.5 s"）✓
- 30 多项已授权专利 / более 30 выданных патентов：faq CN L345 / RU L345 ✓
- 2025 年 12 月 A+ 轮 / раунд A+ декабрь 2025：faq CN L345 / RU L345 ✓
- 安吉/嘉善两厂分工：anji CN L151–152（安吉=Multtipen 线、嘉善=Simject 线）/ RU 同构；faq CN L345 / RU L345 ✓
- 韩美客户 GMP 现场审计：anji CN L163 / RU 同段 ✓
- 未发现任何 EN 没有的新增事实；未发现 EN 有而译文缺失的事实。

**minor-1**：CN/RU 的 FAQPage JSON-LD `acceptedAnswer.text` 为浓缩版（如 cn faq L59、L107），非 EN 的「正文逐句复制」模式；浓缩内容均可在对应正文段落找到、无事实增删（抽 Q1/Q4/Q7/Q12 对照）。属样式分歧，非缺陷。

### 3. 禁词红线 — PASS
`grep -rniE "Multtiject|multi-dose|多剂量|cartridge|卡式瓶|已注册|已批准|已上市|上海|Shanghai|Шанха|approved|одобрен"` over cn/answers ru/answers：**零命中**。
- `цена`（价格）子串 3 处命中均为俄文 «сценарий»（场景）一词内部的字母序列（ru dual-chamber L133/149/156，`grep -o` 验证），非价格词。✓
- 价格数字：全文无 ¥/$/CNY/报价数字（moq 页仅陈述「没有价目表」）。✓
- URS 缩写：`grep -rn "URS" cn/answers ru/answers` 零命中。✓
- **minor-2（报备，非违规）**：faq CN/RU L300 出现 SHL、Gerresheimer、Ypsomed——为 EN 源页已有内容（EN L105/298，公开的联网注射平台竞品语境），系忠实翻译；它们不是森迈客户（客户红线针对的是客户名），check_site 强制禁词表（tools/check_site.py L19）亦不含。如 Alex 意图是「新页不出现任何第三方公司名」，EN 页同样携带、需单独立项处理，不属于本单可改范围。

### 4. 术语归属 — PASS
全量上下文扫描（body 内每一处 可重复使用 / многоразов*）：
- 归 eSyrpen/eSimject/电子家族（электронное семейство）：cn faq L300/336/359–360、cn disposable L153–154/165/177、cn how-to 卡片；ru faq L107/139/300/336/359–360、ru disposable L153–154/165/177 ✓
- 导航 drop-label「可重复使用/Многоразовые」下方仅 eSyrpen 链接（全站既有模式，与 EN "Reusable" 一致）✓
- disposable 页 H2/H1 的「可重复使用/многоразовая」出现在术语讨论问句中，与 EN "Disposable or reusable" 同构 ✓
- **Multtipen 零违规**：CN=「单患者使用、剂量可调节、抛弃式」（faq L309、disposable L175、how-to L174 剂量可调节注射笔）；RU=«одноразовая … одиночного применения с регулируемой дозой»（faq L309、disposable L175）；Simject 同为单患者使用/抛弃式。两语均无 多剂量/многоразов 落在 Multtipen/Simject 上。✓

### 5. 三语互通 — PASS（附说明）
- **canonical**：21 页每页恰好 1 条、自指、无双斜杠（脚本 CHECK A 全过；例：cn faq L14 = `https://www.summed-medtech.com/cn/answers/pen-injector-oem-faq-12-questions/`）。
- **hreflang**：21 页均 3 条齐全且顺序 en→zh-CN→ru，URL 与页面路径逐条一致（脚本逐页比对 = 期望三元组，0 偏差）。
- **lang-switch**：CN/RU 14 页均为三按钮（EN/中文/RU），`aria-current="page"` 落在本语按钮，互指目标全部存在。人工解析抽查 3 页：
  1. cn hub：`../../answers/index.html`、`index.html`(self)、`../../ru/answers/index.html` → 全 EXISTS
  2. ru anji：`../../../answers/anji...`、`../../../cn/answers/anji...`、`index.html`(self) → 全 EXISTS
  3. cn moq：`../../../answers/moq...`、`index.html`(self)、`../../../ru/answers/moq...` → 全 EXISTS
- **说明（不是缺陷）**：EN 7 页 lang-switch 保持原有单按钮（EN-only）——这正是「EN 页只加 3 行 head」约束的必然结果；EN 页对本组的「互指」由 hreflang 三条承担（CN/RU 按钮 → EN 页，EN hreflang → CN/RU 页，回路闭合）。给 EN 页补三按钮需动 body，超出本单允许的 diff 范围，应另立任务。

### 6. JSON-LD — PASS
- 14 个新页共 26 个 `<script type="application/ld+json">` 块，正则逐块抽取后 `json.loads` **全部合法，0 失败**。
- 内容页均为 BreadcrumbList + FAQPage 两块；hub 页 1 块 BreadcrumbList（照 EN hub 模式）。
- `inLanguage`：CN 页两块均 "zh-CN"（含 hub，cn hub L25）；RU 页两块均 "ru"（ru hub L25）。EN 页 JSON-LD 无 inLanguage——EN 原样未动，正确。
- FAQPage 问题数与 EN 对应页一致（见第 2 项表）。

### 7. CN/RU 内链 — PASS
- 脚本全量解析 21 页所有相对/绝对 href：**0 条死链**；CN/RU body 内链 100% 落在本语言树（head 里的 hreflang alternate 是唯一跨树引用，属豁免）。
- 相对深度抽查 5 条手工解析，全 EXISTS：cn moq `../../products/multtipen/`（→cn/products）、cn moq `../../contact/`（→cn/contact）、cn moq `../pen-injector-oem-faq-12-questions/`（→cn/answers）、ru how-to `../../products/esimject/`（→ru/products）、ru how-to `../disposable-vs-reusable-pen-injector/`（→ru/answers）。资产路径深度正确（hub `../assets`、内容页 `../../../assets`）。

### 8. hero-sub 文案长度 — PASS
脚本逐页计数：CN 7 页 = 97/82/110/119/86/118/107 字（全部落在 60–120）；RU 7 页 = 41/40/45/49/47/50/51 词（全部落在 40–60，faq=40 恰在下限、按闭区间计）。
人工复核 2 页口径：
- cn moq hero（L141）：去空白含标点/拉丁口径 = **110 字**（若只数汉字为 53——复核确认脚本口径为前者，数字/单位计入；此口径应保持一致，勿中途换尺）。
- ru faq hero（L205）：`str.split()` = **40 词**。
- **minor-3**：cn disposable hero 实测 119 字，计划执行记录写 117 字——仍在 60–120 内，属计数口径尾差，无事实差异。

### 9. 已知决策验证 — 三条全部按计划落地
- **(a) footer**：14 页均带 `class="footer-legal footer-legal--answers"`（如 cn faq L410、ru faq L410）；ICP 链接 `https://beian.miit.gov.cn/` + `浙ICP备2021012962号` 14/14；CN 页主体名「浙江森迈合创医疗科技有限公司」（cn faq L411）、RU/EN 页 "Zhejiang Summed Medtech Co., Ltd."（ru faq L411）。复跑 `icp-checks.py` → **ALL PASS (14 passed)，T03b「footer-legal 页面数 = 43」PASS**，修饰类方案生效。
- **(b) sitemap**：`git status --porcelain` 无 sitemap.xml，文件未动；新 URL 未加入（预期风险，见遗留风险）。
- **(c) geo-checks**：复跑 = **29 passed + 1 failed**，唯一失败即 C04（列出 7 个 EN answers 页），与计划「冲突 1」完全一致；C04 主断言（hreflang 三语互指+落点存在）在 answers-checks A14 中 PASS，说明 bad2 防的「死链」事实不存在，纯属旧断言过时。脚本未改动。✓

### 10. 翻译质量粗筛 — PASS
- RU 正面术语到位：шприц-ручка（全站）、преднаполненный шприц（faq 表格 L358、disposable L176）、лиофилизат + растворитель（dual-chamber RU L96/165）、спецификация требований пользователя（how-to RU L141/165 及表格第 3 行）；URS 缩写 0 处。✓
- CN 正面术语到位：注射笔 / 自动注射器（导航组标签）/ 预灌封注射器 / 用户需求规范（how-to CN L141 与表格第 3 行）/ 双腔注射笔（dual-chamber 页通篇、产品导航）；URS 缩写 0 处。✓
- 产品名不翻译：Multtipen / Simject / eSyrpen / eSimject / eSimDuo / eHealthSync 全部原样 ✓
- 作者行：CN/EN 页 `Alex Chong · Vice President, Summed Medtech · 2026-12-29`；RU 页 `Alex Chong · Заместитель генерального директора, Summed Medtech · Опубликовано 2026-12-29`（7/7 RU 页一致，如 ru faq L365、ru anji、ru hub）✓
- **minor-4**：ru how-to 表格第 3 行 «Спецификация по вашей спецификации требований пользователя» 为 URS 全称直译，读感略重复；忠实无歧义，可留待 _OWNER_ 润色。

### 附加：门禁复跑记录（复审人独立执行）
- `answers-checks.py` → ALL PASS (15 passed)
- `geo-checks.py` → 29 passed + C04 bad2 1 failed（预期）
- `redirect-checks.py` → ALL PASS (14 passed)
- `icp-checks.py` → ALL PASS (14 passed)
- `gate-all.sh`：首跑（复审人后台并发跑其它脚本时）报 ru/disposable 与 ru/faq 2 页 GATE FAILED；两页单独跑 check_site 均 **ALL PASS**，随后整树重跑 `gate-all.sh` → **GATE-ALL: ALL PASS**。判定为 Playwright 负载抖动，非页面缺陷（证据：单独 ALL PASS + 全树复跑 ALL PASS）。

---

## 问题分级汇总

| 级别 | 数量 | 明细 |
|---|---|---|
| blocker | 0 | — |
| major | 0 | — |
| minor | 4 | ①CN/RU FAQPage JSON-LD 答案为浓缩版（EN 为正文逐句），样式分歧；②faq CN/RU L300 携带 EN 源页已有的竞品名 SHL/Gerresheimer/Ypsomed（非客户名，如需全清除需 EN 同步立项）；③cn disposable hero 119 字 vs 计划记录 117 字（口径尾差，仍在限内）；④ru how-to «спецификация по … спецификации» 重复读感 |

## 遗留风险确认（均为计划已记录的既定决策，非本次缺陷）
1. **sitemap.xml 缺 14 个新 URL**：C02 白名单 `expected_urls()` 硬编码冲突，加入即双红；_OWNER_ 需扩白名单/`tools/gen_sitemap.py` 后补录。GEO 收录会慢于三语页面上线节奏。
2. **geo-checks C04 bad2 过时断言**：每跑必红 1 条，直到 _OWNER_ 把断言改为「zh/ru alternate 指向必须存在」。
3. **icp-checks T03b 基线 43**：修饰类写法使新 14 页不计入；_OWNER_ 择机改 57 并回收 `footer-legal--answers` 修饰类。
4. **EN 页单按钮 lang-switch**：三语切换在 EN 侧仅靠 hreflang；如需可见三按钮，须单独改动 EN body（本单禁止）。
5. **CN hero 计数口径**：60–120 字按「去空白含标点/拉丁」口径成立；仅数汉字口径下数字密集页会低于 60，后续修改页面时须沿用现口径，避免误报。

## 复审方法与证据可复跑
- 自写校验脚本（本次复审专用，/tmp/review_answers.py）：lang/canonical/hreflang/lang-switch/JSON-LD/H2/表格行/内链解析/hero 计数/页脚/数字平价，21 页 × 9 类检查。
- 人工抽查：lang-switch 解析 3 页、内链解析 5 条、hero 口径复核 2 页、禁词逐模式排查、术语归属全量上下文扫描。
- 检查脚本复跑：见「附加」节命令与输出。
