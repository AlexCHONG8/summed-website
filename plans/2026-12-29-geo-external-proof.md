# Plan · GEO 外部印证补单（免费目录 / 协会 / 展会 / 媒体）2026-12-29

## 目标一句话
产出 4 份落盘交付物（目录矩阵 / 统一提交包 / earned media 两稿 / LinkedIn 一致性核对），全部只用统一实体口径与允许事实，不注册任何账号、不付费、不发送任何外部消息，且不破坏现有质量门。

## 验收判据（可复跑）
1. `ls docs/geo/external/` 含 4 个 `*-20261229.md` 交付文件 + `AGENTS.md`（新目录规则）。
2. 禁词自查 0 命中：
   `grep -nE '\bNEOTYS\b|\bGenepharm\b|\bEstetik\b|\bNDA\b|\bFTO\b|\bURS\b|\bUrs\b|\bMulttiject\b|FDA approved|FDA cleared|Shanghai-based' docs/geo/external/*.md` → 无输出，exit 1（grep 无命中）。
3. 实体口径 diff 证据：payload 中 Name/Address/Email 与 `~/Summed/02_LisaLucy-Simject/Commercial/templates/company-info.md` 逐字符 diff 贴入交付件附录（差异如实列出：bd@ vs alex.chong@、No. 1387 空格 → 以官网口径为准，差异上报 Alex）。
4. `python3 docs/geo/geo-checks.py` → `ALL PASS (30 passed)`，exit 0。
5. `bash tools/gate-all.sh` → `GATE-ALL: ALL PASS`，exit 0。
6. 矩阵中每个目录候选 ≥1 条真实抓取证据（本 worker 实际 web_fetch 打开过的 URL + 页面标题 + 原文行）；没打开过的不写。
7. earned media 每稿 ≥3 个真实媒体/播客候选，各带 URL + 最近一期/文章链接证据。

## 步骤
- [x] S0 读真源：company-info.md / me.md / product-terminology.md / 官网 JSON-LD（已完成，口径已取）
- [x] S1 门2 RED 证据：`ls docs/geo/external/` → "No such file or directory"；禁词 grep 无文件可查（exit 2）——已记录于本计划与交付自检
- [x] S2 基线：geo-checks → ALL PASS (30 passed) exit 0；gate-all → GATE-ALL: ALL PASS exit 0（job bash-857f5c78d8854e95）
- [x] S3 研究：web_search/web_fetch 当天故障（DeepSeek 402），改用 curl Chrome-UA + ego-browser Chromium 实访取证；URL+标题+原文行落盘 `docs/geo/external/evidence-notes-20261229.md`（含 8 个无证据剔除候选）
- [x] S4 写 `directory-matrix-20261229.md`（≥10 候选，含状态字段，宁缺勿编） （12 候选：高相关 7 / 待开户 6 / 付费待拍板 5 / 不适用 1 / 已提交 0）
- [x] S5 写 `listing-payload-20261229.md`（EN+CN 统一提交包） （desc 783 字符 / short 222 / 简介 77 词 / company-info.md 逐字符 diff 附录）
- [x] S6 写 `earned-media-20261229.md`（guest article 800–1000 词 + podcast/newsletter pitch，均不发送） （文章实测 856 词；A/B 各 3–4 个已取证目标；均未发送）
- [x] S7 写 `linkedin-consistency-20261229.md`（差异清单 + 四类授权修正执行情况 + Headline/Featured before→after 待批清单） （admin 权限缺失 → 执行 0 项，全部 before→after 待批；Open-to-work 公开已上报）
- [x] S8 门3 自检：判据1 ls 含 5 文件 ✓；判据2 禁词 grep exit=1（0 命中）✓；判据3 diff 证据在 payload 附录A ✓；判据4 geo-checks ALL PASS (30) exit 0 ✓；判据5 gate-all ALL PASS exit 0（job bash-11967f0ed10a41a6）✓；判据6 矩阵 12 候选全带证据 ✓；判据7 A 稿 3 目标 / B 稿 4 目标带 URL+近期证据 ✓
- [x] S9 门4 独立复审：geo-reviewer（全新上下文 subagent）→ 9 判据 8 PASS+1 部分，唯一实质问题（矩阵枚举 #5↔#10）+3 观察项已全部处置，记录见 `<本计划>.review.md` 处置段
- [x] S10 回报 coordinator：worker_done 已送达（msg_f357255949ca，outcome=succeeded，三句+4路径+计数+自检+阻塞清单）

## 边界（重申，越界即作废）
- 不开户、不付费、不发送；只改 LinkedIn 四类纯口径（官网链接/产品名拼写/安吉地址/去 Shanghai-based）且仅限已有账号可用时；Headline/Featured 只列 before→after。
- 不写客户名/NDA/FTO/URS/价格/Multtiject/FDA approved/Shanghai-based；Reusable 只归 eSyrpen/eSimject；DMF 只写 `US DMF No. 044730 (Type III)`。
- 不改官网代码、不切 DNS；`docs/geo/external/` 新增 markdown 不碰任何 html。

## 风险 / 没把握的点
- 多数平台抓取层有 JS/反爬：抓不到实页的候选 = 没证据 = 不入矩阵（宁缺勿编），改列「无证据剔除」说明。
- LinkedIn 公共页可能 authwall：先试公开抓取，不行再评估本机已有登录态的浏览器；再不行全部列入待 Alex 清单。
- company-info.md 与官网口径有 2 处字符级差异（邮箱、No.1387 空格）：以任务统一口径（=官网）为准，diff 证据如实贴，差异上报。
- 若免费真凑不满 10 个高相关，写实际数 + 筛除说明，不硬凑。
