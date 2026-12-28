# 回执 · LinkedIn Article 发布（2026-12-29）

**状态：** 已发布（不可逆公开动作）· **授权：** item 63 禁区节「公开/不可逆动作仅限 Alex 已批准范围：② LinkedIn Article 与站内 FAQ/Answer Hub 发布」；Alex 2026-12-29「按这个走，安吉工厂」。

| 项 | 值 |
|---|---|
| 公开 URL | https://www.linkedin.com/pulse/pen-injector-oem-12-questions-buyers-ask-summed-medtech-alex-chong-cuxdc/ |
| 标题 | Pen Injector OEM: 12 Questions Buyers Ask Summed Medtech |
| 作者 | Alex Chong（Individual article，个人号） |
| 可见性 | Post to Anyone（公开） |
| 封面图 | `assets/img/multtipen-hero.jpg`（自有多品图，无客户品牌） |
| 正文结构 | H3 × 13（12 问 + Platform map）· P × 17 · UL 1（li × 5） |
| 正文字数 | 5 951 字符（编辑器回读 == 落盘底稿，逐字符相等） |
| 落盘底稿 | `/tmp/linkedin_article_body.txt`（正文唯一真源） |
| 截图凭证 | `docs/geo/evidence/linkedin/20261229/linkedin-article-published.png` |

## 正文内容口径（与官网 Answer Hub FAQ 逐句一致，勿改口）
- DMF 口径：`US DMF No. 044730 (Type III)`——不写批准/cleared。
- 地址口径：安吉工厂 `Room 201, 2nd Floor, Building 1, No. 1387, East Section of Sunshine Avenue, Dipu Street, Anji County, Huzhou City, Zhejiang Province, China`。
- 术语：Multtipen / Simject / eSyrpen / eSimject / eSimDuo Dual Chamber；Reusable 只归 eSyrpen / eSimject。
- 禁入项自查：无客户名、无价格、无 NDA/FTO/URS、无 Multtiject、未写 FDA 批准、无 AI 推荐承诺。
- 第三方印证句（来自 2026-12-23 已批稿，保留匿名不点名）：`A Chinese dual-chamber pre-filled syringe manufacturer publicly states that its paired auto-injector pen was developed by Summed Medtech.`
- 帖文 caption（LinkedIn post 文案，236 字符）：含 `pen injector OEM / MOQ / US DMF 044730 (Type III) / clinical lead time / dual chamber / qualify a China pen injector supplier / Alex Chong, Vice President, Summed Medtech`。

## 爬虫可引用性实测（LinkedIn robots.txt，2026-12-29 抓 `https://www.linkedin.com/robots.txt`，4 947 行）

| 爬虫 | robots 规则 | 对 /pulse/ 的后果 |
|---|---|---|
| Googlebot | /pulse 不在 Disallow 列表 | ✅ 可索引 → Google AI Overviews 可引用 |
| OAI-SearchBot（OpenAI 搜索索引） | /pulse 不在 Disallow 列表 | ✅ 可索引 → ChatGPT 搜索可引用 |
| LinkedInBot | `Allow: /` | ✅ |
| PerplexityBot | `Disallow: /` | ❌ 全站不可抓 → Perplexity 引不到本文 |
| ClaudeBot / anthropic-ai | `Disallow: /` | ❌ |
| Google-Extended | `Disallow: /` | ❌（Gemini 训练/grounding 不抓） |
| GPTBot / ChatGPT-User / CCBot / __usage_ai-training | `Disallow: /` | ❌（训练与用户态抓取全禁） |

**结论（影响 GEO 排期）**：LinkedIn Article = **Google 系（Search + AI Overviews）+ OpenAI 搜索系** 的可引用资产；对 Perplexity / Claude 无效 → 这两条线的可引用性必须由**自建官网**承担（本站 robots 已显式放行 AI 爬虫）。这与基线实测「Perplexity 被 Cloudflare 挡」是同一堵墙的两面。

## 遗留（待 DNS 切换后补）
1. 正文末尾只有裸域名 `www.summed-medtech.com`；Answer Hub 深链 `https://www.summed-medtech.com/answers/pen-injector-oem-faq-12-questions/` 在切 DNS 前是 404，故未写入正文 → **DNS 切换完成后编辑本文补上深链**（LinkedIn 文章可编辑）。
2. 待切 DNS 后补：GSC 提交 sitemap。
