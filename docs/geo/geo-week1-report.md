# GEO Week 0–1 交付报告

日期：2026-12-29 · 分支 `AlexCHONG8/geo-week1` · Staging：https://alexchong8.github.io/summed-website/

## 结论先行

Week 0–1 六项交付全部落地，三道闸全绿，已推 staging。**站点侧 GEO 就绪度：100%（计划内项）**；**测量侧：AI 引擎基线当日受阻**（4 条检索通道全部不可用，已留 SOP+模板，见 geo-baseline.md）。待 Alex 拍板 3 项、外部阻塞 1 项。

## 一、交付清单与状态

| # | 交付物 | 状态 | 位置 |
|---|---|---|---|
| Gate① | GEO 计划（决策 D1–D9 + DNS 切换/回滚方案 §6） | ✅ | `docs/geo/geo-plan.md` |
| Gate② | 11 组检查器（C01–C11）+ RED→GREEN 证据 | ✅ | `docs/geo/geo-checks.py` · `docs/geo/evidence/geo-checks-RED.txt`（exit 1）→ `geo-checks-GREEN.txt`（exit 0，29 passed） |
| 3 | 全站迁移：Shanghai→Anji（EN/CN/RU 页脚+联系块+首页 meta/og+新闻卡）、canonical/hreflang 切 www 域、DMF (Type III) 口径统一 | ✅ | 37 文件，+788/−180 行（`git diff --stat HEAD`） |
| 4 | robots.txt（全放行 + 13 个 AI 爬虫显式清单 + Sitemap 行） | ✅ | `robots.txt` |
| 5 | sitemap.xml 40 URL（11 路径 × 三语 33 + 7 EN answers） | ✅ | `sitemap.xml` · 生成器 `tools/gen_sitemap.py` |
| 6 | Answer Hub：1 hub + 6 页长答（EN，FAQPage+BreadcrumbList JSON-LD、作者行、40–80 词直答） | ✅ | `answers/index.html` + `answers/*/index.html` ×6 |
| 7 | AI 引擎基线 | ⛔ 受阻 | `docs/geo/geo-baseline.md`（20 提示词冻结 + 100 格模板 + SOP + 阻塞证据） |
| 8 | 本报告 | ✅ | `docs/geo/geo-week1-report.md` |

## 二、闸门证据（结论可复验）

| 闸门 | 命令 | 结果 | 证据文件 |
|---|---|---|---|
| GEO 检查器 | `python3 docs/geo/geo-checks.py` | exit 0，`== GEO-CHECKS: ALL PASS (29 passed) ==` | `docs/geo/evidence/geo-checks-GREEN.txt` |
| 全站渲染闸（5 视口/页） | `bash tools/gate-all.sh` | exit 0，`GATE-ALL: ALL PASS` | `docs/geo/evidence/gate-all-GREEN.txt` |
| 设计闸 Impeccable | `bash tools/design-check.sh` | exit 0 | `docs/geo/evidence/design-check-GREEN.txt` · 例外理由见 `.impeccable/config.json` |

修复记录（RED→GREEN 过程中真实发现）：
1. 12-FAQ 页曾含可见 "NDA" 与 "cartridge-based" —— 已改为 "mutual confidentiality agreement" 与 "3 mL containers"（检查器 C08 拦截，答案页生成后复跑发现）。
2. 4 列平台表在 390px 视口溢出（scrollWidth 442/457）—— `site.css` 增加 ≤640px 表格紧凑规则后 `GATE-ALL: ALL PASS`。
3. news 三语页缺 Answers 链接 —— 导航+页脚补链（C11）。
4. sitemap 曾缺 cn/ru 独立 URL 条目 —— 生成器改为每语言一条 `<url>`（40 条）。

设计闸例外说明：kicker-above-heading / low-contrast / side-tab / oversized-h1 命中的全部是本分支既有设计语言与共享 `site.css` 品牌色板（GEO Week1 未引入新增命中；answer hub 长标题 H1 已按 52px 修复）。逐条理由与归属（uiux 分支 `agent/uiux-fix-pass-75c0db7d0767`）写入 `.impeccable/config.json`。

## 三、口径与红线核对

| 项 | 口径 | 核对结果 |
|---|---|---|
| DMF | 只写 `US DMF No. 044730 (Type III)`，从不写 approval/cleared | ✅ C08 正则全站 PASS |
| 禁词 | NDA / FTO / 客户名 / 价格 / Multtiject / ranking promises 可见文本为零 | ✅ C08 PASS |
| check_site 禁词 | cartridge / multi-dose(连字符) / 已注册 / 已批准 / 已上市 等可见为零 | ✅ gate-all PASS |
| 术语 | Dual Chamber=Pen Injector；reusable 仅 eSyrpen/eSimject；Multtipen 三要素 "single patient use, adjustable multi dose, disposable" | ✅ C09 PASS（归因式检查升级：60 字符窗口内 reusable 误挂 Multtipen/Simject 才报） |
| 地址 | Anji EN/CN 全站统一，零 Shanghai | ✅ C05 PASS |
| DNS | 无任何 DNS 改动；canonical/hreflang/sitemap 全 `https://www.summed-medtech.com/`（D1） | ✅ C03/C04 PASS |
| Answer Hub | EN only，无 hreflang（D2） | ✅ C10 PASS |

## 四、待 Alex 拍板

| # | 事项 | 选项 | 建议 |
|---|---|---|---|
| 1 | **DNS 切换**：www.summed-medtech.com 从现托管切到 GitHub Pages（方案+回滚：geo-plan.md §6，先加 `gh-pages` 验证 DNS，5min 内可回滚） | 批准切 / 等 Week2 | 建议 Week2 首日切，切完 48h 后跑基线 |
| 2 | **基线通道**：给 DeepSeek search 充值（retrieval-layer 口径）或 ego-browser 登录五引擎（UI 口径，最准） | A / B / 都做 | 建议 B 为主 A 为辅，照 geo-baseline.md §3 SOP 执行 |
| 3 | **CN/RU Answer Hub**（Week2 计划内）：6 页中文+俄文翻译与部署 | 批准排期 | 建议 Week2，先 CN 后 RU |

## 五、阻塞（不可内部解除）

1. **AI 引擎基线实测**：web_search 工具 HTTP 402（DeepSeek 余额）×3 次；DuckDuckGo/Mojeek 人机验证；Bing 返回污染结果。详见 geo-baseline.md §4 证据表。解除依赖拍板项 #2。
2. LinkedIn / 外链等站外动作不在 worker 权限内（对外署名与账号属 Alex），Week2 需 Alex 亲自或另行授权。

## 六、下一步（Week2 建议）

1. 拍板 #1 → DNS 切换 → Search Console 提交 sitemap（Alex 账号操作，worker 出步骤清单）。
2. 基线 100 格补测（SOP 就绪）→ 产出竞品压制率与品牌词命中率。
3. CN/RU Answer Hub 翻译（内容已冻结，翻译即可部署）。
4. 每周复跑 `docs/geo/geo-checks.py` + `tools/gate-all.sh` 防回归（闸已可一键复验）。
