# 计划 · Taiwan branch 进入官网法律主体口径（item 73）

> owner 决定：2026-12-31 Alex 答 item 73 —— 桃园办公室 = **自营分支**，对外写 **Taiwan branch**，
> 进官网法律主体口径。主法律主体不变 = 浙江森迈合创医疗科技有限公司 / Zhejiang Summed Medtech Co., Ltd.
> 红线：零 DNS / 零生产发布 / 零阿里云 / 零邮件·WhatsApp·CRM；只在本 worktree 分支提交 + push 分支 + PR（不 merge）。

## 1. 真实状态（开工前实读）

| 项 | 实况 |
|---|---|
| 页脚法律主体块 `div.footer-legal` | 全站 50 页（EN/CN/RU 各一套） |
| 页脚地址块（`Huzhou City, Zhejiang Province, China`） | 133 页（含 ru/ 镜像与 404） |
| Organization JSON-LD | 39 块，均带 `legalName` + 浙江 `address`，**零** `subOrganization` |
| Contact 页地址 | `contact/` EN 西文、`cn/contact/` 浙江安吉中文、`ru/contact/` EN 西文 |
| 台湾禁词断言 | `docs/geo/icp-checks.py` T05（12 token 命中即红）、`docs/geo/answers-checks.py` A7（`Taiwan`/`Taoyuan` 命中即红）→ 落地后**必须**同步收窄，否则门必红 |
| 基线门 | `icp-checks` 17 PASS / 1 FAIL（T09c：`vote/chooser-archive-20261231-v2.html` 缺 Organization 锚点，12-31 存量，**与本单无关**，见 §5） |

台湾地址西文（旧站原样，`geo-cutover.md` §2 + `geo-status-20261229.md:46` 实抓）：
`4th FL. No.86-2 Yiwen First St. Taoyuan Dist. Taoyuan City, Taiwan` →
对外规范化逗号/空格：`4F., No. 86-2, Yiwen 1st St., Taoyuan Dist., Taoyuan City, Taiwan`（不新增任何登记名/税号/电话）。

## 2. 口径（最小、不编造）

| 语言 | 页脚法律主体行（追加一行，**浙江在前**） |
|---|---|
| EN | `Taiwan branch · 4F., No. 86-2, Yiwen 1st St., Taoyuan Dist., Taoyuan City, Taiwan (branch office of Zhejiang Summed Medtech Co., Ltd.)` |
| CN | `台湾分公司（桃园）· 桃园市桃园区艺文一街86-2号4楼（浙江森迈合创医疗科技有限公司分支）` |
| RU | `Филиал на Тайване · 4F., No. 86-2, Yiwen 1st St., Taoyuan Dist., Taoyuan City, Taiwan (branch of Zhejiang Summed Medtech Co., Ltd.)` |

- 不写注册号、不写台湾公司登记名（无依据）；只用 `branch` 描述性口径。
- 主主体行、ICP 行**一字不改**；台湾行永远在浙江之后。
- Contact 页：地址块增加「亚洲 · 浙江（总部）」与「台北分支（桃园）Taiwan branch」两行，总部第一顺位。
- JSON-LD：Organization 增 `subOrganization`（`@type: Organization`、`name: "Summed Medtech Taiwan branch"`、`address`（台湾）、`parentOrganization {"@type":"Organization","name":LEGAL_CN}`），主 `address` 不动。
- CSS：`.site-footer .footer-legal .footer-branch { flex-basis: 100%; }` 让分支行独占一行。

## 3. 检查先行（RED → GREEN）

`docs/geo/icp-checks.py` 原 T05 由「全站无台湾 token」改为「台湾 token 只准出现在合法分支声明里」：

| 新/改断言 | 判据 |
|---|---|
| T05（改） | 含 `Taiwan`/`Taoyuan`/`台湾`/`桃园` 的文件必须含分支锚点（`Taiwan branch` / `台湾分公司` / `Филиал на Тайване`），且不含旧站违规残留（`summed-tech.com.tw`、`桃園`、`info@summed-tech`、`Yiwen First St`、`No.86-2`） |
| T11 | 全站无「台湾分公司 ≤ 浙江主体」倒序：分支锚点必须在法律主体全称之后 |
| T12 | 页脚法律主体块内出现任一台湾 token → 块内必须有主体全称且主体位置在台湾之前 |
| T13 | Organization JSON-LD：主 `address` 的 `addressCountry` 必须为 `CN`；台湾地址不得出现在主 `address`（JSON 序列化判据） |
| T14 | 带 `subOrganization` 的 Organization：必须 `name`+`address`（`addressCountry: TW`）+`parentOrganization`（→ 浙江主体）；且 `legalName` 仍在 |
| T15 | 三语 Contact 页（`contact/` `cn/contact/` `ru/contact/`）都有台湾分支声明且浙江/主体在前 |
| T16 | 全站不出现 HQ/总部 指台湾（正则：台湾/桃园 邻近 40 字符内出现 `HQ|headquarters|总部|головн`） |
| T17 | 台湾分支锚点数 > 0（证明改动真落地，防空转） |

`docs/geo/answers-checks.py` A7：把裸 `Taiwan`/`Taoyuan`/`台湾` 换成「同 T05 口径」——仍禁旧站残留（`summed-tech.com.tw`、错体中文名、上海 HQ），允许合法分支声明。

`gate-all.sh` 同时接入 `answers-checks.py`（此前未接，runbook 却要求它绿）。

## 4. 验证

```
bash tools/fix-case-collision.sh          # 新 worktree 必做（已跑：CASE-COLLISION: OK）
python3 docs/geo/icp-checks.py            # 期望 ALL PASS（T09c 存量红除外→见 §5）
python3 docs/geo/answers-checks.py        # 期望 ALL PASS
bash tools/gate-all.sh                    # 期望 GATE-ALL: ALL PASS
git ls-files -v | grep -c '^S '           # 期望 3
```

## 5. 已知存量问题（不在本单修，报告里写清）

`vote/chooser-archive-20261231-v2.html` 缺 Organization 锚点 → 开工前 `icp-checks` 就 1 FAIL。
这是 12-31 chooser-archive 交付的遗留（同仓库另一条线），**本单不碰**（避免和 chooser 线的验收互相干扰）。
做法：本单报告同时贴「开工前基线」与「改动后结果」，明确 T09c 为存量红；若 Alex 要全绿，另开小单补该页 JSON-LD。

## 6. 不做

- DNS / GitHub Pages 生产发布 / 阿里云 / 飞书·邮件·WhatsApp / CRM 写入。
- `06_BD-Commercial` 一页报（worker ctx_8393b5f07afb）。
- push main、merge PR。
- 编造台湾登记名/税号/电话。
