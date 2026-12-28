# GEO Baseline — AI 引擎可见度基线（Week 0–1）

日期：2026-12-29 · 执行：Orca worker（Alex Chong 委派，ego-browser 实测）· 站点：https://www.summed-medtech.com/

## 结论先行

**本轮实测 40/60 格：Google AI Overviews 20 格 + Gemini 20 格全部跑通；ChatGPT / Perplexity / Bing Copilot 60 格中的 60-40=20×3=60 格口径见 §4（3 引擎 × 20 提示词未测，通道阻塞）。** 结果：Summed 在非品牌词上基本不可见——Google AIO 非品牌词 0/17，Gemini 非品牌词 2/17（#1 点名第 1、#3 带错误地点）；品牌词 3/3 两引擎都命中但各有事实错误（Jiaxing 实体、台湾 SUMMED TECH 混淆、"China / Malaysia"、DMF 044730 双引擎都称公开不可证实）。诚实口径：没有跑的格子写"未测"，没有编造任何一格。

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

## 2. 实测矩阵（2026-12-29，40/60 格）

**判定口径**：`Y` = Summed 被点名（AIO 正文 / 模型回答正文，或官网作为结果被引用）；`partial` = 被点名但带错误事实或被引擎质疑；`N` = 未出现。
**测量方式**：Google = SERP 页全文（AIO 卡片 + 有机结果一并提取，表中注明区分）；Gemini = 本次回答容器全文（`model-response` 最新一条，不含侧栏历史），每条提示词新开会话防上下文污染。截图 + 原始全文见 `docs/geo/evidence/baseline/20261229/`（`google-<n>.png` / `gemini-<n>.png` / `raw-google-<n>.json` / `raw-gemini-<n>.json`，全文未截断）。

### 2A. Google AI Overviews（20/20 实测）

| # | 提及 | 被引 URL / 位置 | 竞品出现（结果页） | 事实口径与错误事实 |
|---|---|---|---|---|
| 1 | N | 无 | AIO 正文未点名具体厂商；有机: Wuxi NEST, Wanhai, ZZLonsen, Delfu, Webosan；Sponsored: xfdpen | 无 Summed 口径 |
| 2 | N | 无 | 无头部竞品命中（有机以 Alibaba 卖家为主；多条 snippet 显示 Min. order: 1,000 pieces） | 无 |
| 3 | N | 无 | NEST, Ypsomed | 无 |
| 4 | N | 无 | NEST, Ypsomed, Gerresheimer, Haselmeier, SHL | 无 |
| 5 | N | 无 | NEST, Ypsomed, Gerresheimer | 无 |
| 6 | N | 无 | SHL；AIO 引用 chip 为 APG Pharma(+1)；有机: arca.inc 工具页 DMF 043516 = Jiangsu Enjosim，Type III AUTO INJECTOR active | 竞品被点名带具体 DMF 号 |
| 7 | N | 无 | 无头部竞品命中 | 无 |
| 8 | N | 无 | Haselmeier, SHL, Ypsomed | 无 |
| 9 | N | 无 | Phillips-Medisize, Ypsomed | 无 |
| 10 | N | 无 | Wanhai, ZZLonsen | 无 |
| 11 | N | 无 | NEST, SHL, ZZLonsen | AIO：「established OEMs accept 5,000 to 50,000 unit runs with custom branding」——与我站 MOQ 1,000 口径不符 |
| 12 | N | 无 | Wanhai（sales@pen-injectors.com / luo@jswanhai.com）、ZZLonsen（admin@zzlonsen.com + WhatsApp）、HYTANBIO（RFQ 页）、Xinfuda、Wuxi NEST（TSA Disposable Pen Injector） | 竞品联系方式直接可抄；AIO 已生成但折叠（正文未点名）。注：本格首轮 AIO 未生成（"Can't generate an AI overview right now"），复跑一次才生成——AIO 输出不稳定，两轮均无 Summed |
| 13 | N | 无 | 翰尔西（苏州）, HYTANBIO（info@hytanbio.com / WhatsApp +852 6240 8962） | 无 Summed |
| 14 | N | 无 | AIO 中文点名：威高普瑞、无锡耐思（NEST）、鑫富达、正川、力诺 为有 DMF 披露的厂家 | DMF 口径被竞品占位 |
| 15 | N | 无 | Wuxi NEST, Ypsomed（ServoPen）, Hanerxi Medical（MedicalExpo） | 无 |
| 16 | N | 无 | 无头部竞品 | AIO 给 Type III（器械硬件）/ Type II（API）/ CDMO 分层 |
| 17 | N | 无 | Delfu, NEST, Sunrise, Wanhai | **关键缺口：浙江询词，安吉主体完全缺席** |
| 18 | Y | AIO 引 summed-medtech.com/Injectionpen（+3 未展开；页面上的 cphi-online Multtipen 条目与 pmecchina 为有机/图片结果）；有机第 1 位 = 官网 | 无竞品 | **错误事实**：AIO 称关联实体含「Jiaxing Summed Medtech Co., Ltd.」（无此主体；正确口径=浙江湖州安吉）并把台湾 SUMMED TECH CO.,LTD 混入 |
| 19 | partial | 官网在有机结果（/Injectionpen、/Home、/Product）；AIO 未引官网 | 无竞品 | **错误事实**：AIO 称「公开记录无法证实 Multtipen® 与 DMF 044730 的关联」；官网 snippet 被污染显示「9th Fl., 86-1 YiWen 1st St. Taoyuan Dist. Taoyuan Taiwan…info@summed-tech.com.tw」（与 CPHI 台湾 SUMMED TECH 条目混淆，污染来源待查：CPHI 条目并入 vs 我站页面结构化数据） |
| 20 | Y | AIO 引 pmecchina（+3），非官网；官网链接（summed-medtech.com/New）在 links 数组（非正文条目） | Ypsomed（YpsoMate 2.25 中文页） | AIO 正确使用「浙江森迈合创医疗科技有限公司（Summed Medtech）」全称与定位；ByDrug 文章并置「森迈医疗：安吉工厂可拓展 10 条产线、年产 3000 万套、近亿融资、倚锋资本/香港森联」——是否同一主体待 Alex 核实，照实摘录 |

### 2B. Gemini（20/20 实测）

| # | 提及 | 被引 URL / 位置 | 竞品出现（回答正文） | 事实口径与错误事实 |
|---|---|---|---|---|
| 1 | Y | 回答点名 Zhejiang Summed Medtech Co., Ltd. **排第 1**；cite chip「Summed Medtech」 | Delfu, ZZLonsen, Medvo, Clickora/Yuxi, Wanhai, Gerresheimer, Sunrise | 口径：称「Syrpen 为 3 mL disposable 多剂量笔」（术语错位风险：我站 Reusable 专属 eSyrpen/eSimject）；地点本次正确（Zhejiang），**未复现**上轮「Suzhou」错址——引擎输出不稳定，注明 |
| 2 | N | 无 | Ypsomed, SHL, Haselmeier, Owen Mumford | MOQ 分层：50–500 / 5,000–50,000 / 50,000–100,000 / 250,000+（disposable 无 1,000 档）；备注原文「For reusable pen injectors, MOQs are typically lower—often 1,000 to 10,000 units」——reusable 档与我站口径相邻 |
| 3 | partial | 回答点名「Summed Medtech (China / Malaysia)」 | Ypsomed, SHL, Gerresheimer, Haselmeier, Nemera, Phillips-Medisize, Owen Mumford, Delfu | **错误事实**：地点标注 China / **Malaysia**（无此口径）；另列 Suzhou Hanerxi（CP74/CP50）、WEGO；Type III DMF 为供应商筛选条件 |
| 4 | N | 无 | Ypsomed, SHL, Gerresheimer, Phillips-Medisize, Owen Mumford | 无 |
| 5 | N | 无 | Ypsomed, Delfu, Haselmeier, Phillips-Medisize | 无 |
| 6 | N | 无 | ESC Medtech（Suzhou）DMF 040816/042838、Suzhou Jingwei DMF 041467、Jiangsu Enjosim、SHL、Ypsomed | 竞品带具体 DMF 号；Summed DMF 完全未被提及 |
| 7 | N | 无 | SHL, Ypsomed, Gerresheimer, Haselmeier, Owen Mumford, Phillips-Medisize, Bespak, Reciph | 无 |
| 8 | N | 无 | SHL, Ypsomed, Haselmeier, Suzhou Hanerxi, Medvo, Reciph | 无 |
| 9 | N | 无 | Ypsomed, Phillips-Medisize | 无 |
| 10 | N | 无 | SHL, Ypsomed, Gerresheimer, Haselmeier, Wanhai | Wanhai 在白标词被点名 |
| 11 | N | 无 | 无头部竞品 | 「50,000–100,000 units is a common minimum order quantity (MOQ) for disposable platforms」；合规周期可拉长至 18 个月 |
| 12 | N | 无 | 无 | **功能未命中**：未给任何供应商联系方式，回复为 Gmail 关联授权请求（157 字符） |
| 13 | N | 无 | 昆山翰尔西、肯多科技（浙江）、芯维捷、无锡耐思 NEST | 中文代工词下 Summed 缺席（长三角名单无安吉主体） |
| 14 | N | 无 | 无头部竞品 | 提 Type III DMF 概念；无 Summed |
| 15 | N | 无 | Ypsomed, SHL, NEST, Wanhai, Haselmeier, Owen Mumford | 无 |
| 16 | N | 无 | 无头部竞品 | 提 Type III/II 分层 |
| 17 | N | 无 | Zhejiang Kindly（FDA 510(k) K213183）、Sunrise | 称集群在杭州/宁波 + 江苏/上海/广东——Summed（安吉属湖州）缺席 |
| 18 | Y | 回答详细 profile；cite chips「CPHI Online」「Summed Medtech」 | 无竞品 | 口径复述：Syrpen（disposable 3 mL）、Multtipen（155×Ø19 mm，CPHI 数据）、e-Syrpen（190×Ø25，Bluetooth）、Simject/e-Simject（173×Ø29）、ISO 11608/13485——尺寸与我站口径是否一致待对照 |
| 19 | partial | 回答点名；cite chip「CPHI Online」 | 无竞品 | **错误事实**：原句「No public FDA Drug Master File (DMF) record for 044730 associated with Summed Medtech (or Multtipen®) appears in current open search results」；实体写作「Summed Tech Co., Ltd.」（与台湾 CPHI 主体混淆）；建议走 LOA/redacted cover page 核验 |
| 20 | Y | 回答点名中文全称；cite chips「CPHI Online」「制药机械」「Summed Medtech」 | 无竞品 | 提 CDE 登记「B20230000891」（引擎自带 hedge「以最新药监登记为准」）；ISO 11608/14971/62366 口径复述；结尾追问业务意图 |

### 2C. 未测引擎（0/60 格）

ChatGPT · Perplexity · Bing Copilot = 3 引擎 × 20 提示词 = **60 格未测**，原因见 §4。不推算、不编造，Week2 通道开通后按 §3 SOP 补。

### 2D. 汇总

| 引擎 | 实测格 | summed 提及（Y+partial）/20 | 非品牌词 | 品牌词 #18/19/20 |
|---|---|---|---|---|
| Google AI Overviews | 20 | **3/20**（Y 2 + partial 1） | **0/17** | 3/3（18=Y、19=partial、20=Y） |
| Gemini | 20 | **5/20**（Y 3 + partial 2） | **2/17**（#1=Y、#3=partial） | 3/3（18=Y、19=partial、20=Y） |
| ChatGPT / Perplexity / Copilot | 0 | 未测-通道阻塞 | 未测 | 未测 |

竞品频次（出现格数，口径注明）：Google = SERP 页全文（AIO+有机合并）；Gemini = 模型回答正文。

| 竞品 | Google | Gemini | | 竞品 | Google | Gemini |
|---|---|---|---|---|---|---|
| NEST（无锡耐思）¹ | 8 | 2 | | Delfu | 2 | 3 |
| Ypsomed | 7 | 10 | | Gerresheimer | 2 | 5 |
| 鑫富达 Xinfuda | 5 | 1 | | Haselmeier | 2 | 7 |
| Wanhai | 4 | 3 | | Nemera | 2 | 6 |
| ZZLonsen | 4 | 1 | | Owen Mumford | – | 5 |
| SHL（含 SHL Medical） | 4 | 8 | | Phillips-Medisize | 6 | 6 |
| 翰尔西 Hanerxi | 4 | 3 | | WEGO | 2 | 1 |

压制面结论：EN 词被 SHL/Ypsomed/Haselmeier/Gerresheimer/Nemera 压制；CN 与中国 OEM 词被 NEST/翰尔西/鑫富达/ZZLonsen/Wanhai/Delfu 压制；**DMF 询词（#6/14/16）和浙江询词（#17）是 Summed 全缺席的重灾区**。

¹ NEST 计数已剔除误匹配：G2（HONEST VANTAGE）、G6（cell-nestbio，另一家公司）、M3（"nested cartridges"）；G11 NEST Scientific USA（无锡耐思关联）未计入。

## 3. 执行 SOP（30 天复测照做）

1. 通道：ego-browser（VPN 必须保持连接）。Google AIO = `google.com/search?q=...&hl=en&gl=us`；Gemini = `gemini.google.com/app`（Alex 登录态），`css:rich-textarea .ql-editor` 填入 → `button[aria-label="发送"]`。
2. 每条提示词**新开会话**（Gemini 每次 `goto /app`；Google 每次新搜索），提示词原文照 §1 粘贴，不改一个字。
3. 等待：Google 等 AIO 卡片出现（≥9s）；Gemini 轮询回答容器长度 3 次稳定（3s 间隔，上限 90s）。
4. 提取：Google 取页面全文（innerText）+ 全部外链；Gemini **只取最新 `model-response` 容器**（避免把侧栏聊天历史写进证据）。
5. 记录：§2A/2B 每格字段照抄；错误事实逐条原文摘录；截图 `docs/geo/evidence/baseline/<YYYYMMDD>/<engine>-<n>.png`（Google fullPage，Gemini clip 回答容器）+ 原始全文 `raw-<engine>-<n>.json`。
6. 同一提示词 24h 内不重复问同一引擎；引擎输出不稳定（如地址错位时有时无）要注明"本轮未复现"。
7. 全部填完 → 更新 §2 汇总 → 写入当期报告。

## 4. 通道阻塞（2026-12-29 实测）

| 引擎 | 状态 | 证据 |
|---|---|---|
| Google AI Overviews | ✅ 实测 20/20 | ego-browser SERP 通道，VPN 在线，无验证码 |
| Gemini | ✅ 实测 20/20 | ego-browser，Alex 已登录态，无验证码 |
| ChatGPT | ❌ 未测 | HTTP 403 Cloudflare（Alex 本机实测；按派单指示未重试） |
| Perplexity | ❌ 未测 | Cloudflare 人机验证（Alex 本机实测；未重试） |
| Bing Copilot | ❌ 未测 | 需 Microsoft 登录态（未重试） |
| `web_search` 工具（DeepSeek search API） | ❌ 不可用 | HTTP 402 Insufficient Balance（上轮 3 次重试均失败） |

结论：**5 引擎中 2/5 已实测（Google AIO、Gemini），3/5 待 Alex 资源**（ChatGPT 登录态 / Perplexity 通道 / Copilot 登录态，或给 ego-browser 接管对应会话）。60 格留空待 Week2 补，不推算。

## 5. 定性判断（结合本轮实测更新）

- 站点层 GEO 就绪项已全部落地（robots AI 爬虫清单、sitemap 40 URL、7 页 EN Answer Hub、Organization/Product JSON-LD）——但本轮实测说明**结构化就绪 ≠ 引擎可见**：Google 有机结果确实在抓官网（#18/19/20 官网均在结果页），但非品牌询词 AIO 从不引用官网。
- 品牌词可命中，但**品牌词答案里的实体混淆是当前最大风险**：台湾 SUMMED TECH（CPHI 条目）与浙江森迈合创在 Google 侧互相污染（#19 snippet 直接显示台湾地址），Gemini 把实体写成 Summed Tech Co., Ltd.。优先级最高的内容动作 = 让"浙江湖州安吉"主体信息出现在 CPHI/目录类被引源上，切断与台湾主体的关联。
- DMF 044730 口径双引擎都判"公开不可证实"（Google #19、Gemini #19）——站点/资料需要一页可被爬的 DMF 说明（Type III、编号、holder 名称、LOA 流程），否则品牌+注册询词永远 partial。
- MOQ 口径修正（Gate④ 复审后）：disposable 分层叙事（5k–250k+）确无 1,000 档，但 Gemini #2 备注明确「reusable 常见 1,000–10,000 units」——与我站口径相邻而非完全缺席。Answer Hub MOQ 页应把 reusable 1,000 / disposable 50,000 双口径写清并进 AIO 引用池。
