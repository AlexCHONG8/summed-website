# Taiwan branch 法律主体口径落地（item 73）

**日期**：2026-12-31 · **拍板**：Alex（Chief item 73）· **分支**：`AlexCHONG8/taiwan-branch-20261231`

## 一、结论

桃园办公室按 **自营分支** 口径写进全站法律主体表述，三语一致；主法律主体不变，浙江永远第一顺位。

| 项目 | 结果 | 证据 |
|---|---|---|
| 页脚分支声明 | **198 页**已写入 | `grep -rl 'class="footer-branch"' --include=*.html` → 198 |
| Organization JSON-LD `subOrganization` | **39 块**已写入，全部可 `json.loads` | 全站 93 个 ld+json 块，`bad 0` |
| 三语 Contact 页 | **3 页**（EN/CN/RU）已写入 | T15 PASS |
| `icp-checks.py` | **24 PASS / 1 FAIL** | 唯一 FAIL = 既有问题，见 §五 |
| `answers-checks.py` | **ALL PASS (17)** | A7 口径已收窄 |
| `geo-checks.py` | 25 PASS / 5 FAIL | 5 个 FAIL 全在同一个既有问题文件，见 §五 |
| DNS / 生产发布 / 部署 / 阿里云 | **零操作** | 本次只改仓库文件，未触任何线上 |

## 二、owner 决策与口径

**决策**：桃园办公室（旧站地址 `4F., No.86-2, Yiwen 1st St., Taoyuan Dist., Taoyuan City, Taiwan`）= 森迈**自营分支**，不是总部、不是代理、不是合资厂。

**铁律（写进断言，不靠人记）**：

1. 主法律主体永远是 `浙江森迈合创医疗科技有限公司` / `Zhejiang Summed Medtech Co., Ltd.`，浙江居首。
2. 台湾只准以「分支」出现，必须排在浙江主体之后。
3. 台湾 token（Taiwan / Taoyuan / 台湾 / 桃园 / 桃園 / summed-tech.com.tw）只准出现在分支声明语境里。
4. 旧站污染写法（`summed-tech.com.tw` / `桃園` / `info@summed` / `Yiwen First St` / `No.86-2`）零容忍。
5. 台湾/桃园不得被写成 HQ / 总部 / головной офис。

**刻意不写的东西**（不编造）：台湾登记名、统一编号/税号、台湾电话、台湾邮箱、台湾域名。旧站那组联系方式未经 owner 复核，一律不搬。分支只给「地址 + 从属关系」两种事实。

## 三、三语文案（逐字，已落地）

**EN**（`contact/index.html` + 各页页脚）
```
Taiwan branch
4F., No. 86-2, Yiwen 1st St., Taoyuan Dist.,
Taoyuan City, Taiwan
Branch office of Zhejiang Summed Medtech Co., Ltd. — not the registered head office.
```
页脚单行版：`Taiwan branch · 4F., No. 86-2, Yiwen 1st St., Taoyuan Dist., Taoyuan City, Taiwan · branch, not the registered head office; parent: Zhejiang Summed Medtech Co., Ltd.`

**CN**（`cn/contact/index.html` + `cn/` 页脚）
```
台湾分公司（桃园）
桃园市桃园区艺文一街86-2号4楼
浙江森迈合创医疗科技有限公司分支机构，非注册总部。
```
页脚单行版：`台湾分公司（桃园）· 桃园市桃园区艺文一街86-2号4楼（浙江森迈合创医疗科技有限公司分支，非注册总部）`

**RU**（`ru/contact/index.html` + `ru/` 页脚）
```
Филиал на Тайване
4F., No. 86-2, Yiwen 1st St., Taoyuan Dist.,
Taoyuan City, Taiwan
Филиал Zhejiang Summed Medtech Co., Ltd. — не головной офис.
```

## 四、JSON-LD 结构（54 块 = 39 顶层 + 15 产品页嵌套）

每个 Organization 块在原 `address`（浙江安吉，`addressCountry: CN`）之后新增：

```json
"subOrganization": {
  "@type": "Organization",
  "name": "Summed Medtech Taiwan branch",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "4F., No. 86-2, Yiwen 1st St., Taoyuan Dist.",
    "addressLocality": "Taoyuan City",
    "addressCountry": "TW"
  },
  "parentOrganization": {
    "@type": "Organization",
    "name": "浙江森迈合创医疗科技有限公司",
    "legalName": "浙江森迈合创医疗科技有限公司"
  }
}
```

主 `address` / `legalName` / `url` 一字未动 —— 用文本插入而非整体重序列化，避免无意义 diff。

**另一种形态（12-31 复审补上）**：`products/*` 15 页（EN/CN/RU 各 5）的 Organization
不在顶层，而是嵌在 `Product.manufacturer` 里，最初一版 apply 脚本只看顶层，这 15 页被整块漏掉。
补法见 `tools/apply-taiwan-branch.py` 的 `_nested_org_close_index()`：扫描原文括号结构定位
**那个嵌套对象自己的** `}`。
> 踩过的坑：第一版沿用 `raw.rfind("}")`，把 `subOrganization` 插到了最外层 Product 的 `}` 前面，
> 结果 subOrganization 变成 Product 的兄弟字段 —— **JSON 仍然合法，`json.loads` 校验通不出来**，
> 只有逐节点断言（T17）才抓得到。第二版又用 `name` 做锚点，撞上同为 "Summed Medtech" 的 Brand 节点。
> 最终用 `@type: "Organization"` + 括号配平扫描，现 54 块全部落在正确的对象层级内。

## 五、既有失败（**不是本任务引入，不修**）

`vote/chooser-archive-20261231-v2.html` 缺 canonical / hreflang / Organization / 安吉地址 / bd@ 邮箱 / answers 内链。该文件来自 12-31 chooser-archive 工作，与本任务无关。

**证明**：在**未打本次改动的干净树**（`git archive HEAD` 解包到 /tmp）里跑同一批检查：

```
== GEO-CHECKS: 5 CHECK(S) FAILED (25 passed) ==
== ICP-CHECKS: 1 FAILED (17 passed) ==
```

HEAD 上就已经是 5+1 个失败，改动后仍是 5+1（icp 从 17 涨到 24 passed 是因为新增了 7 条断言）。`git status vote/` 为空 —— 本次没碰该文件。

## 六、改了什么 / 没改什么

| 文件 | 改动 | 行数 |
|---|---|---|
| `*.html`（198 页 + 54 JSON-LD + 3 Contact） | 页脚分支行 / subOrganization / Contact 分支块 | +1435 −154 |
| `assets/css/site.css` | `.footer-legal .footer-branch { flex-basis: 100% }` 独占一行 | +4 |
| `docs/geo/icp-checks.py` | T05 重写 + 新增 T11–T17 | +155 −6 |
| `docs/geo/answers-checks.py` | A7 口径收窄（同 T05） | +16 −3 |
| `tools/gate-all.sh` | 接入 `answers-checks.py`（runbook 要求但此前未接） | +1 |
| `tools/apply-taiwan-branch.py`（新） | 幂等 apply 脚本，`--dry-run`；含嵌套 Organization 处理 + Contact 锚点失效告警 | 新增 |
| `docs/geo/evidence/taiwan-branch-{RED,GREEN}-20261231.log` | RED/GREEN 证据 | 新增 |

**没改**：`06_BD-Commercial` 一页纸（另有人在动）、任何 DNS / CNAME / Pages 配置、`vote/chooser-archive-20261231-v2.html`。

## 七、验证命令与输出

```bash
python3 tools/apply-taiwan-branch.py --dry-run       # 幂等：0/0/0
python3 docs/geo/icp-checks.py                       # 24 passed / 1 FAIL(既有)
python3 docs/geo/answers-checks.py                   # ALL PASS (17)
bash tools/gate-all.sh                               # 仅 chooser-archive 相关 FAIL
bash tools/fix-case-collision.sh                     # CASE-COLLISION: OK (3 pairs clean)
```

完整输出见 `docs/geo/evidence/taiwan-branch-GREEN-20261231.log`。

**渲染核验（D6 复审要求，Chrome headless DOM 实测，不是看代码猜）**：

```
contact/index.html  -> display=flex  flex-wrap=wrap  flex-basis=100%  opacity=0.82
                       版权行 top=1500   分支行 top=1537（独占一行）  legalW=branchW=1280
```

截图 `/tmp/probe2/crop.png`：分支行独立成一行，位于版权行下方、ICP 备案号上方，字色略淡。

**变异测试**（证明断言真会抓回归，不是橡皮章）：

| # | 人为注入的回归 | 是否被抓 |
|---|---|---|
| M1 | 把台湾地址写进 Organization 主 `address` | ✅ T13 FAIL |
| M2 | 删掉首页页脚分支行 | ✅ T12 / T17 FAIL |
| M3 | `Taiwan branch` → `Taiwan headquarters` | ✅ T16 FAIL |
| M4 | 复审给的绕过句式：`… is not the registered head office … but Taiwan headquarters …` | ✅ T16 FAIL（**修复前可绕过**） |
| M5 | 分支句里塞 `independent company, not affiliated` | ✅ T12 FAIL（**修复前可绕过**） |
| M6 | **198 页全删** footer-branch（空跑检测） | ✅ T05 / T17 FAIL（**修复前 PASS = 空跑**） |

M4/M5/M6 就是复审抓到的 BLOCKER + NIT：断言「写了但从不验功能是否在场」，删掉全部证据仍然绿灯。
修复后（T05 改为逐页要求、T17 改为逐页对账）三种绕过全部转红。

## 七之二、独立复审结论与处置

独立上下文 reviewer 判定 **CHANGES REQUIRED**：1 BLOCKER + 6 NIT。逐条处置：

| ID | 发现 | 状态 | 证据 |
|---|---|---|---|
| D1 | T05/T17/A7 功能缺失时空跑通过（删 197/198 页仍 PASS） | ✅ 已修 | M6 现在 FAIL；T05 要求 `branch_pages == len(footer_pages)`，T17 逐页 |
| D2 | T16 的否定词抹除逻辑会吞掉窗口内真违规 | ✅ 已修 | M4 现在 FAIL |
| D3 | T12 只做子串匹配，不验「分支」语义 | ✅ 已修 | M5 现在 FAIL（`BRANCH_NEG_BAD` 词表） |
| D4 | `first_legal_pos`/`first_tw_pos` 用 `min()` 问了错的问题 | ✅ 已修 | 改为「浙江首次 vs 台湾首次」；T05/T17 改在可见文本上判 |
| D5a | Contact 锚点未命中时静默跳过 | ✅ 已修 | 加 `WARN … 分支块未写入` |
| D5b | `PRODUCTS_RE` 的 `count=1` | ⏭ 未改 | 单页只有一个 `products` 页脚块，`count=1` 是刻意的防重复插入；加断言成本高于收益 |
| D6 | CSS 只覆盖 57/198 页（141 页无 `.site-footer`） | ✅ 已修（口径+选择器） | 选择器放宽到 `.footer-legal .footer-branch`；Chrome 几何核验 + 截图 |

**D6 的真实情况（原记录有夸大）**：141 页不是「缺样式规则」，而是**根本不加载 `site.css`**
（`<footer>` 无 class、无任何 stylesheet，纯文本回退）。对这 141 页改 CSS 无意义 ——
分支行作为块级元素本来就独占一行。已在 §七 的渲染核验里注明。

**复审漏报但确实存在的问题（我自己补上）**：15 个产品页的 `subOrganization` 从未落地
（Organization 嵌在 `Product.manufacturer` 里，脚本只看顶层）—— 见 §四。

## 八、两个需要后续注意的口径风险

**1. 198 页 vs 计划里写的 50 页**：`footer-legal` 实际出现在 **198 个文件**（50 个内容页 + 148 个跳转 stub）。stub 与内容页共用同一段页脚模板，脚本按「有 footer-legal 就打」统一处理。
判断：**无害且更一致** —— stub 也是可被爬到的 HTML，写着分支声明比不写更安全；T05/T12 已覆盖它们。若 owner 要求 stub 保持极简，改 `tools/apply-taiwan-branch.py` 的 `html_files()` 过滤即可，`tools/redirect-gen.py` 模板也要同步。

**2. `tools/add-org-jsonld.py` 有回退风险**：该生成器是把首页的 Organization 块**复制**到其他页。若之后有人在没有 `subOrganization` 的版本上重跑它，会把无分支声明的块铺回全站。
判断：**暂不改代码**（改生成器超出本任务范围且会加大 diff）；已由断言兜底 —— 重跑后 T14/T17 立刻变红。**下一步建议**：把 `subOrganization` 提到首页模板/生成器源里，让复制天然带上。

**3. 141 页没有样式表也有分支行**：这 141 页是以 `<footer>` 无 class、不加载 `site.css` 的老页/跳转
stub。分支行以纯文本形式出现，可被爬虫读到、不破坏布局（块级自然断开）。若日后给这些页补样式，
`.footer-legal .footer-branch` 规则已就位、无需再改。

## 九、影响面与红线

- **生产影响：零。** 只改了 git 分支上的静态文件，未部署、未改 DNS、未动 GitHub Pages 设置、未操作阿里云。
- **客户通信影响：零。** 未发任何邮件 / WhatsApp / CRM 写入。
- **上线前置**：本分支合入并部署后，台湾分支声明才会对外可见；SEO 侧 `subOrganization` 让 Google 把桃园识别为浙江主体的子机构，而非独立公司 —— 这正是本次要解决的问题（旧站 Taiwan 地址被误读为独立实体）。
