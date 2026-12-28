# GEO 30 天复测 SOP（基线 = 2026-12-29）

> 目的：30 天后用**完全同一套**提示词、同一套引擎、同一套判定口径复跑，产出可对比的
> `docs/geo/geo-report-30d.md`。**改动任何一个变量，复测就作废**（这是本 SOP 存在的唯一理由）。
>
> 基线真源：`docs/geo/geo-baseline.md`（20 提示词 + 40/60 格实测矩阵）
> 原始证据：`docs/geo/evidence/baseline/20261229/`（40 截图 + 40 raw JSON 全文）

---

## 0. 前置检查（不合格就别开始）

```bash
cd ~/Summed/09_Website
# a) 生产域名必须已切到新站（复测的是生产站，不是 staging）
curl -s -o /dev/null -w '%{http_code}\n' -A 'Mozilla/5.0' https://www.summed-medtech.com/
# b) 四门必须全绿（网站侧没退化）
bash tools/gate-all.sh | tail -2
python3 docs/geo/geo-checks.py | tail -2
python3 docs/geo/redirect-checks.py | tail -2
python3 docs/geo/icp-checks.py | tail -2
# c) 生产站 robots.txt 必须仍放行 AI 爬虫
curl -s -A 'Mozilla/5.0' https://www.summed-medtech.com/robots.txt | grep -Ei 'OAI-SearchBot|Googlebot|PerplexityBot|GPTBot|ClaudeBot|Google-Extended'
```

若 a) 还没切生产 → **不要复测**（staging 上的存在不被 AI 引擎计入可见度，跑了也是废数据），
把阻塞写进报告首段，标「未复测 · 原因」。

## 1. 冻结项（复测期间不许改）

| 变量 | 基线值 | 复测时 |
|---|---|---|
| 提示词 | `docs/geo/geo-baseline.md` §1 的 20 条 | **逐字复制**，不许改字、不许调序、不许加词 |
| 引擎 | Google AI Overviews（`hl=en&gl=us`）+ Gemini | 同参数 |
| 每词会话 | Gemini 每条提示词**新开会话** | 同 |
| 判定口径 | `Y` / `partial` / `N` 三档，定义见基线 §2 | 同 |
| 截图命名 | `google-<n>.png` / `gemini-<n>.png` | 同 |
| raw JSON 命名 | `raw-google-<n>.json` / `raw-gemini-<n>.json` | 同 |

## 2. 跑测（通道写法照抄，别自创）

### 2.1 Google AI Overviews

ego-browser：
```
https://www.google.com/search?q=<URL编码后的提示词>&hl=en&gl=us
```
等 4500ms → 读 `document.body.innerText`。

**坑（基线踩过）**：AIO 不是每次都生成。第 12 格首轮返回
`Can't generate an AI overview right now` → **原提示词原地复跑一次**，仍无才记「未生成」。
复跑次数要记进 raw JSON（字段 `reruns`），别悄悄多跑。

### 2.2 Gemini

ego-browser：`https://gemini.google.com/app`

**必须**用 fill，不能 keyboard.type：
```js
await page.fill('css:rich-textarea .ql-editor', '<提示词>')
await page.click('button[aria-label="发送"]')
```
等 ~20s → 取**本次回答容器**全文（`model-response` 最新一条，不含侧栏历史）。

### 2.3 通道阻塞的引擎（只在上次也阻塞时才算「未测」）

| 引擎 | 基线状态 | 处理 |
|---|---|---|
| ChatGPT | ⛔ 403 Cloudflare（VPN 出口 IP 被封） | 若本轮通道已通 → **必须补测**，这是加分项 |
| Perplexity | ⛔ CF 人机验证 | 同上 |
| Bing Copilot | ⛔ 需登录 | 同上；登录需要 Alex 账号 |

⚠️ **口径纪律**：跑不动的格子写「未测 · 通道阻塞 + 具体错误」，**不许用推演/猜测填格**。
若某引擎本轮通了而基线没测 → 该引擎的格子全标「基线未测 · 本轮新增」，不与基线做同比。

## 3. 落盘

```
docs/geo/evidence/baseline/<YYYYMMDD>-retest/
  google-<n>.png  gemini-<n>.png
  raw-google-<n>.json  raw-gemini-<n>.json
```

raw JSON 字段（照基线结构，追加 `reruns`）：
`{engine, n, query, url, body, links, hasAIO, reruns}`

## 4. 出报告 `docs/geo/geo-report-30d.md`

必须含 6 节，缺一不算交付：

1. **结论先行** —— 一句话：本轮比基线「多了/少了/没变」什么，附三引擎非品牌词命中率对比。
2. **同法对比表** —— 20 提示词 × 2 引擎 × (基线 Y/partial/N → 本轮 Y/partial/N)，**变化格加标记**。
3. **变化归因** —— 每个变化格必须归到具体动作（ICP 修正 / 主体名统一 / Answer Hub 上线 /
   台湾污染消除 / DNS 切换 / 目录登记 / 无解释）。**归不了因的写「未解释」**，不许编。
4. **竞品频次对比** —— 基线的 14 家竞品频次表逐行对比（竞品榜位变化比 Summed 自身更重要）。
5. **错误事实账** —— 基线那 5 条风险事实（编造 Jiaxing 实体 / 台湾主体混淆 / Gemini 地点错标
   「China / Malaysia」/ DMF 044730 公开不可证实 / MOQ 1,000 档缺席）**逐条**复核
   「已消失 / 仍在 / 变形」。
6. **遗留与下一步** —— 没解决的是什么、下一步动作、谁负责。

## 5. 完成判据

- [ ] 20 提示词 × 可用引擎全部跑完，截图 + raw JSON 齐全（可数）
- [ ] 未测格子逐个写明原因，无空格
- [ ] 对比表 20 行齐全
- [ ] 每个变化格有归因或标「未解释」
- [ ] 5 条错误事实逐条复核结论
- [ ] 报告里所有数字能从 raw JSON 复算（自检时至少抽 5 格复算）
- [ ] 独立上下文复审（写的人不审自己的）结论贴进报告
