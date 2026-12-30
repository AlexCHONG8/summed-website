# SPEC · automation-wins-onepager-cai-20261231（owner item：蔡总 08:00 第二页）

## 0. 一句话
同一场 08:00 蔡总演示的**第二页**：Hunter 近 30 天「AI+智能体」自动化**初步成果单**，中文一页 HTML，风格与今早 exec-onepager（Swiss Modern）**完全不同**，让不懂 AI 的 Tony 看完**能鼓起劲、并能原话转述给其他部门**。

## 1. 受众铁律（最重要）
- 蔡总 Tony Tsai **不懂 AI**：禁止堆 AI 黑话；「AI 智能体」全页只白话解释一次——「会自己干活的数字员工」。
- 业务结果先行：先讲「省了多少事/覆盖了多少人/多及时」，再讲「怎么做到的」。
- 给 Tony 话柄：他要在会上向其他部门安利，页里必须有「下一步能复制到哪些部门」+ **3 句可原样转述的中文金句**（短、口语、不带术语）。

## 2. 内容三块（Alex 2026-12-31 口头口径，禁编精确数字，用「约」并标口径）
1. **CRM 名片录入自动化**：一个月约 400-500 张名片自动进 CRM（口径：Alex 口头约数·初步统计）。
2. **微信触达自动化**：客户微信互动/维护由 AI 智能体协助完成。
3. **圣诞/新年节日邮件自动发送**：批量个性化节日问候，AI 起草+自动发。
- 数字全部标「初步口径」，精确统计后续核——正文用一行小字注，不藏不吹。
- 禁止出现：DMF / 8N / <10s / 任何产品性能 TBD 数字（本页不涉及）。

## 3. 叙事结构
- governing thought 一句（大字）：例「过去 30 天，一支『数字员工』小队已经在 Summed 干活了」。
- 三块支撑（对应 §2 三项，每块：结果大数字/图标 + 一句白话「以前怎么做→现在怎么做」对比）。
- 第四块：「能复制到哪些部门」——给 Tony 的安利话柄（例：市场部展会名片、销售部跟进提醒、行政部通知群发——写「候选方向」勿写成已承诺）。
- 底条：风险与下一步（数字初步口径待核 → 选 1-2 个部门试点 → 08:00 演示后定稿）。

## 4. 风格与图形（style-router 铁律）
- 预设：**Creative Voltage**（里程碑/成果能量感）；**禁用** Swiss Modern、Paper & Ink（近两次已用）。读 `frontend-slides-zara/STYLE_PRESETS.md` 落 CSS 变量，禁手搓。
- 图形优先：至少一个流程图（以前人肉 5 步 → 现在 AI 1 步）或三张结果大数字卡；内联 SVG，线粗节点大，标签≥22px。

## 5. deck-qa-alex 硬标准（全过才算交付）
正文≥22px、页标题≥52px；24 项溢出检查全绿；零外链（grep=0）；术语对照 `~/Summed/00_Executive-Assistant/rules/product-terminology.md`；A4 横向打印 1 页（打印 CSS）。

## 6. 四道门（task-gate）
① 本文件即计划落盘（worker 补 plan.md 细化可） ② verify 脚本 **RED 先行**（先写检查拿 RED 证据再实现） ③ SELF-CHECK 逐条贴证据 ④ 独立上下文复审（写者不自审），Gate-4 证据文件首行带对象 sha256。

## 7. 产出与落点
- 主落点：`~/Summed/09_Website/redesign-20261230/automation-wins-onepager-cai-20261231.html`
- 配套：verify py、QA 截图（1280x720 / 1280x800 / 1920x1080）、A4 横向 1 页 PDF、SYNC/证据文件。
- 同步：目标树 + jawfish worktree + iCloud `Chief-iPad收件/`；git commit（只暂存本任务文件）。
- 正式回报必须含：verify 重跑数字（passed/failed）、Gate-4 结论、commit sha、
  回执格式：`风格=Creative Voltage · 上次风格=Swiss Modern（已轮换） · QA=<N> 项 0 溢出 · 图元素=<…>`。

## 8. 期限
**05:30 硬期限**（08:00 会议）。四门不许砍；先过闸最小版再补装饰。
