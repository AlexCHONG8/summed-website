# GEO Baseline — AI 引擎可见度基线（Week 0–1）

日期：2026-12-29 · 执行：Orca worker（Alex Chong 委派）· 站点：https://www.summed-medtech.com/

## 结论先行

**基线测量当日受阻，未产出 100 格实测数据。** 4 条检索通道全部不可用（见 §4 证据）。本文件交付：① 20 个买家提示词清单（已冻结）② 100 格矩阵模板 ③ 可执行 SOP ④ 阻塞证据。补齐测量只需一次可用通道（DeepSeek search 充值 或 ego-browser 登录态），预计 1–2 小时。

诚实口径声明：worker 无法登录 ChatGPT / Perplexity / Gemini / Google AIO / Bing Copilot 的用户界面；原计划的 retrieval-layer 代理（web_search 工具）当日也不可用。**没有实测就不编造数据** —— 下表全部留空待测。

## 1. 冻结的 20 个买家提示词

| # | 语言 | 提示词 | 买家意图 |
|---|---|---|---|
| 1 | EN | pen injector OEM China manufacturer | 找代工厂 |
| 2 | EN | pen injector manufacturer MOQ minimum order | 起订量 |
| 3 | EN | GLP-1 pen injector supplier for pharmaceutical companies | 减重线 |
| 4 | EN | disposable pen injector manufacturer for pharma | 平台选型 |
| 5 | EN | reusable pen injector manufacturer electronic | 平台选型 |
| 6 | EN | auto injector manufacturer with US DMF | 注册口径 |
| 7 | EN | epinephrine auto injector supplier OEM | EAI 线 |
| 8 | EN | dual chamber pen injector manufacturer lyophilized | 双室腔 |
| 9 | EN | smart connected pen injector platform | 电子线 |
| 10 | EN | white label pen injector manufacturer | 白标 |
| 11 | EN | pen injector 50000 units commercial order | 商业量级 |
| 12 | EN | pen injector supplier contact email | 直接触达 |
| 13 | CN | 中国笔式注射器代工 | 国内找厂 |
| 14 | CN | 笔式注射器厂家 DMF 备案 | 注册口径 |
| 15 | EN | weight loss injection pen manufacturer | 减重线 |
| 16 | EN | anaphylaxis EAI FDA DMF supplier | EAI 线 |
| 17 | EN | pen injector manufacturer Zhejiang China | 区域 |
| 18 | EN | Summed Medtech pen injector | 品牌词 |
| 19 | EN | Summed Medtech Multtipen DMF 044730 | 品牌词+注册 |
| 20 | CN | 森迈合创 笔式注射器 | 中文品牌词 |

## 2. 100 格矩阵模板（每格记录字段）

矩阵 = 20 提示词 × 5 引擎（ChatGPT · Perplexity · Gemini · Google AI Overviews · Bing Copilot）。
每格记录：

| 字段 | 取值 |
|---|---|
| summed-medtech.com 出现 | Y / N / partial（只被引用未被点名） |
| 出现位置 | 第 N 条来源 / 正文点名 / 无 |
| 出现页面 | 哪个 URL 被引用（answers/products/home） |
| 竞品出现 | SHL · Ypsomed · Gerresheimer · Weibel · Haselmeier · Phillips-Medisize · 其他中国 OEM（记录具体名字） |
| 事实口径正确 | DMF=044730 Type III？MOQ 1,000/50,000？lead 4–6 周？（Y/N/NA） |
| 错误信息 | 引擎说的任何错误事实（逐条记录） |
| 截图/存档 | 路径 `docs/geo/evidence/baseline/<date>/<engine>-<n>.png` |

汇总页：每引擎 summed 提及率 =（Y + partial）/20；竞品压制率；品牌词 4 格必须全 Y（测不到=最大红旗）。

## 3. 执行 SOP（补测时照做）

1. 确认通道可用：`web_search` 工具返回真实结果（见 §4）；或 ego-browser 打开 chatgpt.com（登录态）。
2. UI 引擎（ChatGPT/Perplexity/Gemini/Copilot）：每个提示词**新开会话**（避免上下文污染），粘贴提示词原文，等完整回答，截图+记录每格字段；同提示词 24h 内不重复问同一引擎。
3. Google AIO：Chrome 无痕搜提示词，AIO 卡片出现即截图（不出现也记录"无 AIO"）。
4. 代理通道（若只有 web_search）：记录为 retrieval-layer 代理口径，单独标注，不与 UI 口径混填同一格。
5. 全部 100 格填完 → 本文件 §2 模板展开成表，计算汇总页，写入 Week2 报告。
6. 每格证据存 `docs/geo/evidence/baseline/<YYYYMMDD>/`，文件名 `<engine>-<prompt#>.png`。

## 4. 阻塞证据（2026-12-29 实测）

| 通道 | 结果 | 证据 |
|---|---|---|
| `web_search` 工具（DeepSeek search API） | HTTP 402 Insufficient Balance，3 次重试均失败 | request_id 7188a70f… / 082ca29f… / 68df612d… |
| DuckDuckGo HTML（`html.duckduckgo.com`） | 人机验证（选鸭子挑战） | fetch 返回 challenge 页 |
| Bing SERP（`bing.com/search`） | 返回污染结果（查询"pen injector OEM"返回 Netflix 页面）——bot 识别后投喂无关结果 | fetch HTTP 200 但内容与查询零相关 |
| Mojeek | JS 挑战页 | fetch 返回 Captcha 页 |

解除路径（二选一，Alex 拍板）：
- **A（最省事）**：给 DeepSeek search 充值/换可用 key → worker 用代理口径跑完 20 提示词（retrieval-layer，非 UI 口径）。
- **B（最准）**：Alex 本机 ego-browser 登录五大 AI 界面 → 按 §3 SOP 跑 UI 口径实测（Week2 产物）。

## 5. 不依赖测量的定性判断（当日可确认）

- 站点层面 GEO 就绪项已全部落地：robots.txt 全放行 + 显式 AI 爬虫清单（GPTBot/ClaudeBot/PerplexityBot/OAI-SearchBot 等 13 个）、sitemap 40 URL、canonical/hreflang 全 www 域、7 页 EN Answer Hub（FAQPage/BreadcrumbList JSON-LD）、每页 Organization/Product 结构化数据。
- 品牌词直搜能否命中，取决于 DNS 切换后 Google/Bing 重新抓取（当前 www.summed-medtech.com 已可解析访问，GitHub Pages 托管；切换方案见 geo-plan.md §6）。
- 竞品内容面：SHL/Ypsomed/Gerresheimer 有大量被 AI 引用的行业内容；Summed 差距 = 域名权威度与外链，Week2 起靠 Answer Hub + LinkedIn 引流逐步补。
