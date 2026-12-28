# GEO MVP 状态板（2026-12-29 04:0x CST）

> 单页汇总。给 Chief 验收 / Alex 拍板用。细节在 `docs/geo/` 各文件里，本文只给**数**和**结论**。

## 一、结论先行

**网站侧已把「AI 认识我们是谁」的所有可控信号补齐**（真备案号、统一法律主体名、legalName、Answer Hub、robots 放行、跳转页、sitemap、外部印证文档）。
**剩下 3 件事卡在需要 Alex 的权限/事实/账户上**：① 桃园办公室性质（事实）② 阿里云 DNS + 托管选型（权限）③ 免费目录开户（账户）。
**AI 可见度本身还是弱**：Google AIO 非品牌词 **0/17**，Gemini 非品牌词 **2/17** —— 这不是网站能单方面解决的，需要 AI 引擎侧的实体认可 + 第三方印证。

## 二、四门现状（可复跑）

```
bash tools/gate-all.sh          → GATE-ALL: ALL PASS
python3 docs/geo/geo-checks.py  → GEO-CHECKS: ALL PASS (30 passed)
python3 docs/geo/redirect-checks.py → REDIRECT-CHECKS: ALL PASS (14 passed)
python3 docs/geo/icp-checks.py  → ICP-CHECKS: ALL PASS (14 passed)
```

> ⚠️ **新 worktree 第一件事**：`bash tools/fix-case-collision.sh`。
> 本机 APFS 大小写不敏感，git 树里 `Contact/`（旧站跳转 stub，部署需要）与 `contact/`（真实联系页）同名共存；任何 checkout / merge / stash 都会让大写路径覆盖小写真页，三门同时变红。
> `skip-worktree` 是**每个 worktree 各自的本地索引标记、不进 git** → 新 worktree 必须自己重设（验收：`git ls-files -v | grep -c '^S '` 应为 3）。已写进 `09_Website/AGENTS.md` 硬规则第 7 条。

## 三、本轮（Week1 之后）已交付

| # | 交付 | commit | 证据 |
|---|---|---|---|
| 1 | 大小写冲突修复（merge geo-redirects 打断 3 门后自愈） | `09a1884` | `tools/fix-case-collision.sh` · git 树 6 个 Contact 大小写路径齐全 |
| 2 | **真 ICP 备案号**（替掉假占位符 `浙ICP备XXXXXXXX号-1`） | `cb23eaf` | 43 页脚位 · `浙ICP备2021012962号` |
| 3 | **中文法律主体名统一**（官网原先在发布第三个名字） | `b9ead86` | 三变体 → `浙江森迈合创医疗科技有限公司` + 18 个 Organization JSON-LD 补 `legalName` |
| 4 | 外部印证 4 件（目录矩阵 / 提交包 / earned media / LinkedIn 核对） | merge `213088f` | `docs/geo/external/` · 12 候选带实抓 URL 证据 |
| 5 | **canonical 双斜杠修复**（`/answers//` → `/answers/`） | `ae61287` | `icp-checks` 加 T10/T10b 断言守住这类笔误 |
| 6 | **30 天复测 SOP**（提示词/引擎/判定口径全冻结） | `0c4f2bd` | `docs/geo/geo-retest-sop.md` |
| 7 | 30 天复测 automation 已建 | `c72910ec` | 2027-01-28 09:00 CST 一次性唤醒，链 item 63 |
| 8 | CN/RU Answer Hub（14 页） | ⏳ worker `ctx_9b2afeb3c42e` | 进行中 |
| 9 | ICP 检查器 RED/GREEN 证据（补 task-gate 缺口） | `ec64af8` | `docs/geo/evidence/icp-checks-{RED,GREEN}.txt`（RED = 修前树复现，7 FAILED exit 1） |
| 10 | **C04 hreflang 门禁改口径**（答案页三语互指） | `d4e8514` | 老规则会判死正确的 CN/RU 实现；新规则三语兄弟页落地后才强制，已做负向测试证明会红 |

## 四、三条关键发现（本轮实测，改变优先级）

### ① 「台湾主体污染」＝ 我们自己的旧站 `/Contact` 页

旧站正文实抓（`img.wanwang.xin/.../1648144_en-us.html.Body.js`）：

```
Add: 4th FL. No.86-2 Yiwen First St. Taoyuan Dist. Taoyuan City, Taiwan
Mail: info@summed-tech.com.tw
```

台湾地址排**第一**，浙江 ICP 挂页脚**最后** → Googlebot 先读台湾 → AI 判 Summed＝台湾公司。
**切 DNS + `/Contact` 跳新站即自愈**（新站已零台湾残留，`icp-checks` T05 守住）。

### ② 官网曾在发布第三个中文法律主体名

| 写法 | 位置 | 全树佐证 |
|---|---|---|
| `浙江森迈医疗科技有限公司`（漏「合创」） | 官网 13 页脚 + 2 meta | 仅 3 份 legacy/trash DHF 模板 |
| `浙江森迈合创医疗有限公司`（漏「科技」） | JSON-LD alternateName | — |
| **`浙江森迈合创医疗科技有限公司`** ← 真源 | 已统一 | **229 份在用商务文件**；`company-info.md` 合同抬头＝开票主体＝银行开户名 |

官网主体名与开票主体不一致 = AI 无法解析实体 —— 与台湾污染同类。

### ③ 生产站在**阿里云 CDN** 后面（不是裸源站）

`Tengine` / `Ali-Swift` / `kunlunle.com`；ICP `浙ICP备2021012962号` + `沪公网安备31010702004236号`。
→ 真 301：标准 CDN「访问 URL 重写」**只出 302**，要 301 得走 ESA「重定向规则」或 EdgeRoutine(EdgeJS)。
→ 托管选型要重新掂量：旧站在境内（可达 + ICP 合规），GitHub Pages 是境外边缘（`x-github-edge-region: uksouth`）。

## 五、待 Alex 拍板（item 67，4 问）

| # | 问 | 我的建议 |
|---|---|---|
| 1 | 新站托管：GitHub Pages 直挂 vs 阿里云 OSS+CDN | **后者**（境内可达 + 真 301 + ICP 合规） |
| 2 | DNS 切换谁执行 | Alex 登录万网按 runbook 改 2 条（我备好了回滚 + 验收脚本） |
| 3 | 跳转：meta-refresh 软跳转 vs CDN 边缘真 301 | 先用已上线并实测通过的软跳转（Google 官方：永久跳转最终效果相同） |
| 4 | 旧 24 条新闻正文要不要迁移 | 倾向迁（newsinfo 是旧站仅有的正文型资产） |

**另需一个事实答案**：桃园办公室是我们自营分支还是代理商？若自营，新站要写明「Taiwan branch · operated by …」。

## 六、AI 基线（我从 40 份 raw JSON 亲自复算）

| 引擎 | 品牌词 | 非品牌词 |
|---|---|---|
| Google AI Overviews | 3/3 | **0/17** |
| Gemini | 3/3 | **2/17** |

未测：ChatGPT（403 CF）/ Perplexity（CF 人机验证）/ Bing Copilot（需登录）—— 通道能给才补测，不编格。

**5 条风险事实**（基线核实成立，逐条复测时复核）：编造 Jiaxing 实体 / 台湾主体混淆 / Gemini 地点错标「China / Malaysia」/ DMF 044730 公开不可证实 / MOQ 1,000 档缺席。

## 七、下一动作

1. Alex 回 item 67 的 4 问 + 桃园事实 → 我跑 `dns-cutover-check.sh pre` → merge main → staging 实测跳转 → 配 GitHub Pages custom domain → 交 Alex 改 2 条 DNS → 切后跑 `post` 验收。
2. 切后 24h 内：GSC 点验证（meta 标签已在三语首页）+ 提交 sitemap；编辑 LinkedIn Article 补 Answer Hub 深链；跑 `tools/indexnow-submit.sh`（key 文件已在仓库根，key 就绪）；Bing Webmaster = 阻塞（未登录）。
3. 免费目录登记（6 个需 Alex 开户 + 5 个付费待拍板）→ 见 `docs/geo/external/directory-matrix-20261229.md`。
