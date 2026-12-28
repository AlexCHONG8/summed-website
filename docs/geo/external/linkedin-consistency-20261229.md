# LinkedIn 一致性核对（2026-12-29）

> 抓取方式：ego-browser（本机 Chromium，Alex 已登录态）实访个人页与公司页，原文行见 `evidence-notes-20261229.md`。
> 结论先行：**公司页与本账号个人页均未发现「上海为总部」类英文短语明文**；但公司页缺地址、缺产品名、缺 DMF 等核心 GEO 事实，且**本账号没有公司页管理员权限**——授权的四类纯口径修正全部无法代执行，转待 Alex。个人页 Headline/About 有一处事实口径问题（COO vs VP）与多处口径升级空间，拟改文本已列 before → after，等 Alex 点头。

## 1. 公司页快照（linkedin.com/company/summed-tech/）

| 字段 | 现状（2026-12-29 实抓原文） | 与官网口径 | 是否要改 |
|---|---|---|---|
| 页面名 | `Summed Tech` | 与品牌名 `Summed Medtech` 不一致 | 要改，但**改公司名属禁区**（明令禁止），且改名需 admin + LinkedIn 审核 → 列待 Alex 决策 |
| 简介 Tagline | `Summed Tech is a designing, developing and manufacturing company of high quality drug delivery system.` | 用了旧名 Summed Tech；语法欠顺 | 拟改（before→after 见 §4-A，需 admin + Alex 批） |
| Website | `http://www.summed-medtech.com/`（**http 非 https**） | 官网是 https | **授权范围内**（官网链接口径修正），但无 admin 权限执行 → 待 Alex |
| Industry | `Medical Equipment Manufacturing` | 一致 ✓ | 不改 |
| Company size | `11-50 employees` | 无冲突（payload 引用此口径） | 不改 |
| Type | `Self Owned` | 中性 | 不改 |
| 地址/HQ | **无地址字段** | 缺安吉口径 | 拟加（before→after 见 §4-B，需 admin + Alex 批） |
| 产品名 | 无任何产品信息 | 缺 5 平台产品 | 拟加 specialties（见 §4-C，需 admin + Alex 批） |
| Shanghai 表述 | 无 | — | 无需去除（本来就没有） |
| 粉丝/关联 | `26 followers · 1 associated member` | — | 仅记录 |

**Admin 权限核验**：本账号访问 `/company/summed-tech/admin/` → 跳 `/company/unavailable/`，页面原文 `This LinkedIn Page isn't available. The page you're searching for no longer exists.` → **无管理员权限**。因此「我授权你改四类纯口径」虽已获批，但执行通道不存在：需要 Alex 找到该页的管理账号（`1 associated member` 持有者），或走 LinkedIn 页面支持/认领流程，拿到权限后按 §4 清单一分钟改完。

## 2. 个人页快照（linkedin.com/in/alex-chong-8a507a13/）

| 字段 | 现状（实抓原文） | 与官网口径 | 是否要改 |
|---|---|---|---|
| 名字 | `Alex Chong` | 一致 ✓ | 不改 |
| 现职 Title | `COO` @ `Summed Tech` | 对外署名口径 = `Vice President`（副总/VP） | Headline 级改动 → 拟改见 §4-D，等 Alex 点头 |
| Location | `Changning District, Shanghai, China` | 个人办公地（上海分公司）属实；但易被 AI/读者读成「公司在上海」 | 地点字段本身是个人事实，**不代改**；建议通过 §4-D/E 的 Headline/About 把「浙江总部」事实带上，稀释 Shanghai 暗示 |
| About | `Alex Chong \| Business Development & Marketing Leader \| MedTech Solutions for Pharma \| Expanding Global Markets in Russia, Brazil, MEA & South Asia \| Co-Founder at Summed Medtech` ＋ `Let's connect. WeChat: 18616990383 \| WhatsApp: +60147235386` | "Co-Founder at Summed Medtech" 用对了品牌名 ✓；但缺 Anji/Jiashan 双厂、5 平台、DMF 等可引用事实；公司名一处写 Summed Tech 一处 Summed Medtech 混用 | 拟改见 §4-E，等 Alex 点头 |
| Featured | 本次抓取**未渲染/未发现**该区块 | 已发布的 LinkedIn Article（官网外唯一长文）未确认是否在 Featured | 待 Alex 自查；拟改见 §4-F |
| Open to work | `Open to work · Everyone on LinkedIn`＋`Shanghai \| On-site · Hybrid` **公开** | 与「公司 VP」对外身份强冲突，且会让 AI 归因混乱 | 高优先提示：建议 Alex 自行关闭或改 recruiters-only（非授权范围，不动） |
| 最新帖子 | 抓取时 7 分钟前：`Pen injector OEM questions, answered with the numbers behind them: MOQ, US DMF 0…` | 与官网口径一致 ✓ | 不改 |
| 联系方式 | WeChat / WhatsApp 手机号公开在 About | 口径外的个人联系方式 | 仅提示，不动（禁改邮箱/电话） |

## 3. 差异清单（字段 / 现状 / 应为 / 是否要改）

| # | 字段 | 现状 | 应为（官网口径） | 要改？ | 谁执行 |
|---|---|---|---|---|---|
| 1 | 公司页 Website | `http://www.summed-medtech.com/` | `https://www.summed-medtech.com/` | 要（已授权四类之一） | Alex（无 admin） |
| 2 | 公司页名称 | `Summed Tech` | `Summed Medtech` | 要，但**禁改公司名**，走 LinkedIn 改名审核 | Alex 拍板后走官方流程 |
| 3 | 公司页地址 | 无 | `Anji County, Huzhou City, Zhejiang, China`（HQ） | 要（已授权四类之一：地址口径安吉） | Alex（无 admin） |
| 4 | 公司页产品 | 无 | 5 平台产品名 | 建议（拟文本见 §4-C） | Alex |
| 5 | 公司页简介 | 旧名+语法欠顺 | §4-A 文本 | 建议 | Alex |
| 6 | 个人 Title | `COO` | `Vice President` | 要（Headline 级，待批） | Alex |
| 7 | 个人 About | 缺可引用事实 | §4-E 文本 | 建议 | Alex |
| 8 | 个人 Featured | 未确认 | 放 LinkedIn Article + 官网 | 待 Alex 自查 | Alex |
| 9 | 「上海为总部」英文短语 | 公司页无明文；个人 Location=上海（个人事实） | 不写「上海总部」 | 无需删改明文；用 §4-D/E 增补浙江事实 | Alex |

## 4. 拟改文本 before → after（全部**未执行**，等 Alex 点头）

**A. 公司页简介（Tagline/About）**
- before: `Summed Tech is a designing, developing and manufacturing company of high quality drug delivery system.`
- after: `Summed Medtech is a pen injector OEM and white-label manufacturer based in Zhejiang, China. Five platform devices — Multtipen, Simject, eSyrpen, eSimject, eSimDuo Dual Chamber — across mechanical and electronic formats, with plants in Anji and Jiashan, more than 30 granted patents, and US DMF No. 044730 (Type III).`

**B. 公司页 HQ/Locations**
- before: （无地址字段）
- after: `Headquarters: Room 201, 2nd Floor, Building 1, No. 1387, East Section of Sunshine Avenue, Dipu Street, Anji County, Huzhou City, Zhejiang Province, China`（如 LinkedIn 只收城市：`Anji County, Huzhou City, Zhejiang, China`）

**C. 公司页 Specialties**
- before: （空）
- after: `Pen Injector` / `Auto Injector` / `Drug Delivery Devices` / `Medical Device Contract Manufacturing` / `White Label Medical Devices` / `OEM` / `Dual Chamber Pen Injector`

**D. 个人现职 Title（Headline 级）**
- before: `COO`（@ Summed Tech）
- after: `Vice President`（@ Summed Medtech，若公司名暂不改则保留 Summed Tech）

**E. 个人 About 首行**
- before: `Alex Chong | Business Development & Marketing Leader | MedTech Solutions for Pharma | Expanding Global Markets in Russia, Brazil, MEA & South Asia | Co-Founder at Summed Medtech`
- after: `Alex Chong | Vice President at Summed Medtech, a pen injector OEM & white-label manufacturer in Zhejiang, China | Five platform devices, more than 30 granted patents, US DMF No. 044730 (Type III) | Plants in Anji and Jiashan | Serving pharma partners across Russia, Brazil, MEA & South Asia`
- （WeChat/WhatsApp 行保留与否由 Alex 定，未列入 after。）

**F. 个人 Featured**
- before: 未确认（本次抓取未见）
- after: 加入两条——已发布的 LinkedIn Article（pen injector OEM 12 questions）＋ 官网 `www.summed-medtech.com`

## 5. 需 Alex 做的事（阻塞清单）

1. **找公司页 admin**（`1 associated member` 持有者）或走 LinkedIn 页面认领/支持流程，拿到 admin 后按 §4-A/B/C/D 逐条改（§4 全部是复制粘贴级操作）。
2. 拍板「Summed Tech → Summed Medtech」页面改名（需走 LinkedIn 审核流程，改后历史 URL 会跳转）。
3. 自查个人页：`Open to work` 公开开关是否要关；Featured 是否要加 Article + 官网（§4-F）。
4. 确认个人 About 里 WeChat/WhatsApp 手机号是否保留公开。

## 6. 边界确认

- 未改头像 / 未改公司名 / 未发帖 / 未评论 / 未点赞 / 未关注 / 未改任何联系方式 — 全程只读抓取。
- 四类授权修正（官网链接/产品名拼写/安吉地址/去上海总部表述）：因 admin 权限缺失，**执行 0 项**，全部转入 §4 待批清单——不是不做，是没有执行通道。
