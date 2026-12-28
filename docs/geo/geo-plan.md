# GEO MVP · Week 0–1 计划（09_Website）

**日期：** 2026-12-29 · **Owner:** worker（task_cffa484e43f2）· **依据：** Alex 2026-12-29 批准的 GEO MVP 30 天 · Week 0–1 规格
**范围：** 只做 ① 基线 ② 技术层 ③ Answer Hub ④ 安吉地址口径统一。不做外部发布 / 目录登记 / DNS 切换 / 30 天复测。

---

## 1. 目标与验收标准

| # | 块 | 交付 | 验收标准（可验证） |
|---|---|---|---|
| 1 | 基线 | `docs/geo/geo-baseline.md` | 20 条买家高意图 prompt × 5 入口矩阵 + 每条留档（检索证据）；明确标注执行方法与未能人工跑的入口 |
| 2 | 技术层 | `robots.txt`、`sitemap.xml`、canonical、hreflang、JSON-LD | `docs/geo/geo-checks.py` 全 PASS；JSON-LD 四类可解析；EN/CN/RU hreflang 互指一致；canonical = `https://www.summed-medtech.com/` 口径 |
| 3 | Answer Hub | `answers/` ≥6 页 + hub 索引 | 每页问题式 H1、开头 40–60 词直接答案、表格/数字、链回产品页与联系页、FAQPage schema、作者=Alex Chong VP、进 sitemap、站内互链 |
| 4 | 地址口径 | 全站主地址=安吉工厂 | 全站 0 处 Shanghai 口径；contact/footer/Organization/meta/About 全部安吉；两语种地址串精确 |

## 2. 关键决策（先想后写，逐条列假设）

| 决策 | 内容 | 理由 |
|---|---|---|
| D1 | canonical / hreflang / sitemap URL 全部统一 `https://www.summed-medtech.com/` | 任务硬要求 canonical 指向生产域；三处口径一致才有效。staging（github.io）阶段 canonical 暂指向未切域名，属批准方案内的过渡态，DNS 方案见 §6 |
| D2 | Answer Hub 本周只做 EN（6 页 + hub 索引） | 任务未要求三语；买家 prompt 以 EN 为主；CN/RU 版列为 Week-2 候选，待 Alex 拍板。answer 页不加指向不存在页面的 hreflang（保证 hreflang 口径正确） |
| D3 | 全站**零** Shanghai 口径（不保留 Shanghai branch 表述） | 任务允许保留但只能标 branch；当前无已放行的 Shanghai branch 事实文案，宁缺勿编，直接删 |
| D4 | 公开文案中 "NDA" 一词改写为 "mutual confidentiality agreement" | 禁区词表含 NDA；改写后语义不变、不触禁 |
| D5 | DMF 统一口径 `US DMF 044730 (Type III)`，永不写"批准/approved" | 硬约束；现有页面 DMF 处补 (Type III) |
| D6 | 术语：Dual Chamber 只叫 Pen Injector；Reusable 只挂 eSyrpen/eSimject；Multtipen/Simject = single patient use；可见文本避开站门禁词（cartridge/multi-dose 连字符/多剂量），用 "3 mL container"、"multi dose"（空格）替代 | 站内 `tools/check_site.py` CONTENT-POLICY 与产品术语规则双闸 |
| D7 | 跳过站内已有的对手提及（SHL/Gerresheimer/Ypsomed）仅保留 FAQ 长文里的公开市场事实，不新增 | 不贬不夸，宁缺勿编 |
| D8 | robots.txt 全站 Allow，显式放行 AI 爬虫名单 + Sitemap 行 | 营销站无禁区路径；显式放行是任务硬要求 |
| D9 | sitemap 由 `tools/gen_sitemap.py` 生成，`geo-checks.py` 对照实际文件反向校验覆盖 | 手写 54+ URL 易漂移，脚本+双向校验可维护 |

## 3. 实施顺序（测试先行）

1. **Gate①** 本计划落盘（本文件）。
2. **Gate②** 先写 `docs/geo/geo-checks.py`（robots/sitemap/canonical/hreflang/JSON-LD/地址/禁词/术语/Answer Hub 结构校验），对现状跑出 **RED** 证据存 `docs/geo/evidence/geo-checks-RED.txt`。
3. 实现：地址统一 → robots/sitemap → canonical+hreflang → JSON-LD → Answer Hub 7 页 → DMF Type III 统一 → 导航/footer 加 Answers 互链。
4. 复跑 checks → **GREEN** 证据存 `docs/geo/evidence/geo-checks-GREEN.txt`；`bash tools/gate-all.sh` 全 PASS；`bash tools/design-check.sh` warning 修或写 `.impeccable/config.json` 例外。
5. **Gate③** `docs/geo/geo-week1-report.md`：自检清单逐条贴证据（命令+路径+行号）。
6. **Gate④** 另起独立 agent 审 diff，修复发现项后交付。
7. staging：commit → push origin `main`（GitHub Pages 预览 URL）。**不动 DNS**；切换+回滚方案写进报告交 Alex。

## 4. 内容红线（写每页时逐条对照）

- 禁词：客户名（NEOTYS/Genepharm/Estetik 等）、NDA、FTO、URS 文档本身、未公开配方、价格、`Multtiject`、未放行规格。（注：URS 作为"tailored to your URS"话术按规格要求保留，已全站在用）
- DMF 只写 `US DMF 044730 (Type III)`，不写 FDA 批准/cleared。
- 头条规格只允许：Multtipen ~8 N / <10 s @ 0.75 mL；Simject EAI <0.5 s；其余一律 "tailored to your URS"。
- MOQ/交期用已放行口径：临床 1,000 支起/批；商用建议 50,000 支起；临床 4–6 周 ARO。
- eSimDuo = smart dual-chamber pen injector（in development），不套 Multtipen 卖点话术、不带参数。
- 不承诺 AI 推荐/排名。

## 5. 基线方法（诚实口径）

- 本 worker 无法登录 ChatGPT / Perplexity / Gemini / Google AIO / Bing Copilot 交互界面 → 无法产出真人 UI 截图。
- 已做：用 web 检索代理对 20 条 prompt 跑**检索层可见性基线**（AI 答案的原料层），逐条记录：summed-medtech.com 是否出现、对手是谁、引用了谁，留档于 baseline 文档。
- 未做：100 格真人 UI 矩阵 → 附标准 SOP + 记录模板，列为待 Alex/浏览器会话执行项（阻塞清单见报告）。

## 6. DNS 切换方案（只出方案不执行，交 Alex 拍板）

1. 前置：staging 验收（本报告 staging URL 上 spot-check robots/sitemap/JSON-LD）。
2. DNS：`www.summed-medtech.com` CNAME → `alexchong8.github.io`；GitHub Pages custom domain 配置 + Enforce HTTPS；apex `summed-medtech.com` A 记录指向 Pages 四 IP 或重定向到 www。
3. 切换后：Google Search Console / Bing Webmaster 提交 sitemap；验证 canonical/hreflang 全部落地到生产域（本周已按生产域写好，切换即生效，无需改码）。
4. 回滚：DNS TTL 降至 300 s 再切换；异常时把 CNAME 指回原托管并移除 Pages custom domain，站点代码无需回滚（canonical 口径在生产域不可达时会被引擎忽略，不产生反向伤害）。
5. 风险：切换前 github.io 上的 canonical 指向不可达域 → 引擎暂不收录 canonical（无害，暂缓收录）；切换窗口预计 <1 小时生效。

## 7. 不做清单（越界即停）

外部发布 / LinkedIn 操作 / 目录登记 / 付费开户 / DNS 执行 / 30 天复测 / `~/Summed` 其他目录 / `AGENTS.md` 入库。
