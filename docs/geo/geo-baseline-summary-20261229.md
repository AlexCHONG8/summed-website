# GEO Baseline Summary — 给 Alex 的一页结论（2026-12-29）

实测 40/60 格（Google AIO 20 + Gemini 20；ChatGPT/Perplexity/Copilot 未测-通道阻塞）。原始证据：`docs/geo/evidence/baseline/20261229/`（40 截图 + 40 raw JSON 全文）。明细表：`docs/geo/geo-baseline.md` §2。

## 1. Summed 提及率（Y+partial）/20

| 引擎 | 提及率 | Y | partial | 非品牌词（#1–17） | 品牌词（#18/19/20） |
|---|---|---|---|---|---|
| Google AI Overviews | **3/20** | 2（#18、#20） | 1（#19） | **0/17** | 3/3 |
| Gemini | **5/20** | 3（#1、#18、#20） | 2（#3、#19） | **2/17**（#1 点名第 1；#3 带错地点） | 3/3 |

- 非品牌询词 Google AIO 全军覆没（0/17）；Gemini 只在 #1 泛 OEM 词把 Summed 排第 1。
- 品牌词都能命中，但 **#19（品牌+DMF）两个引擎都是 partial**——都被判"DMF 044730 公开不可证实"。

## 2. 竞品频次（出现格数；Google=SERP 全文，Gemini=回答正文）

| EN 词压制面 | Google | Gemini | | CN/OEM 压制面 | Google | Gemini |
|---|---|---|---|---|---|---|
| Ypsomed | 7 | 10 | | NEST（无锡耐思）¹ | 8 | 2 |
| SHL | 4 | 8 | | 鑫富达 | 5 | 1 |
| Haselmeier | 2 | 7 | | 翰尔西（苏州/昆山） | 4 | 3 |
| Nemera | 2 | 6 | | Wanhai | 4 | 3 |
| Gerresheimer | 2 | 5 | | ZZLonsen | 4 | 1 |
| Owen Mumford | – | 5 | | Delfu | 2 | 3 |
| Phillips-Medisize | 6 | 6 | | WEGO | 2 | 1 |

¹ NEST 计数已剔除误匹配（HONEST VANTAGE G2 / cell-nestbio G6 / "nested cartridges" M3；G11 NEST Scientific USA 未计入）；Gate④ 独立复审后修正。

DMF 询词被竞品带号占位：Google #6 引 DMF 043516（Jiangsu Enjosim）；Gemini #6 列 ESC Medtech 040816/042838、Suzhou Jingwei 041467。**浙江询词（#17）两引擎都没提 Summed**——安吉主体在自己省份词上隐形。

## 3. 品牌词 4 格明细

| 格 | Google | Gemini |
|---|---|---|
| #18 Summed Medtech pen injector | Y：AIO 引官网 /Injectionpen，官网为有机第 1；但 AIO 编造关联实体「Jiaxing Summed Medtech」 | Y：完整 profile，Multtipen/e-Syrpen/Simject 参数+ISO 口径基本复述正确 |
| #19 …Multtipen DMF 044730 | partial：AIO 称「公开记录无法证实 044730 关联」；官网 snippet 被台湾 SUMMED TECH 数据污染（桃园地址+summed-tech.com.tw） | partial：「查无公开 DMF 记录」；实体写成 Summed Tech Co., Ltd. |
| #20 森迈合创 笔式注射器 | Y：AIO 正确用中文全称（引 pmecchina，未引官网） | Y：中文全称 profile（引 CPHI/制药机械）；提 CDE 登记 B20230000891（自带 hedge） |

## 4. Top 5 错误/风险事实（原文逐条）

1. **主体混淆（最重）**：Google #19 官网 snippet 显示「Address: 9th Fl., 86-1 YiWen 1st St. Taoyuan Dist. Taoyuan Taiwan…Email: info@summed-tech.com.tw」挂在 summed-medtech.com 结果下——与 CPHI 台湾 SUMMED TECH CO.,LTD 条目混淆（污染源待查：CPHI 并入 vs 我站页面结构化数据）。
2. **编造关联实体**：Google #18 AIO「also associated with Zhejiang Summed Medtech Co., Ltd. / **Jiaxing Summed Medtech Co., Ltd.** and SUMMED TECH CO.,LTD」——Jiaxing 主体不存在，正确口径=浙江湖州安吉。
3. **地点错标**：Gemini #3「Summed Medtech (**China / Malaysia**)」。注：本轮 Gemini #1 地点正确（Zhejiang），上轮 Alex 看到的「Suzhou」未复现——引擎输出不稳定。
4. **DMF 不可证实**：Google #19「Public web records do not verify a specific link between Summed Medtech's Multtipen® and FDA Drug Master File (DMF) 044730」；Gemini #19「No public FDA Drug Master File (DMF) record for 044730 … appears in current open search results」。
5. **MOQ 口径部分缺席（Gate④ 复审修正）**：Gemini #2 的 disposable 分层（5,000–250,000+）、#11「50,000–100,000 units is a common minimum order quantity (MOQ)」、Google #11「established OEMs accept 5,000 to 50,000」里都没有 1,000 档；但 Gemini #2 备注明确「For reusable pen injectors, MOQs are typically lower—often 1,000 to 10,000 units」——reusable 档与我站口径相邻。

附带记录：Gemini #12（supplier contact email）没答任何供应商，回复了 Gmail 关联授权请求；Gemini #1 把「Syrpen」说成 disposable 多剂量笔（我站 Reusable 专属 eSyrpen/eSimject）——术语错位风险。

## 5. 本轮没测的与下一步

- **未测**：ChatGPT / Perplexity / Bing Copilot × 20 提示词（403 Cloudflare / CF 验证 / 需登录），`web_search` 工具 402。60 格中 20 格（3 引擎）留空待 Alex 给通道。
- **待 Alex 核实 1 条**：ByDrug（2026-01-27）写「森迈医疗：安吉工厂可拓展 10 条产线、年产 3000 万套、近亿融资、倚锋资本/香港森联」——与浙江森迈合创是否同一主体，照实摘录待确认。
- **Week2 动作（另一单）**：① DMF 说明页（Type III、044730、holder、LOA 流程）进 Answer Hub；② CPHI/目录侧主体信息统一为浙江湖州安吉，切断台湾主体关联；③ MOQ 1,000 页做进 AIO 引用池；④ 30 天后按 geo-baseline.md §3 SOP 复测。

## 6. 复现命令

```bash
# Google AIO（ego-browser，VPN 在线）
ego-browser nodejs   # goto https://www.google.com/search?q=<prompt>&hl=en&gl=us ，等 AI Overview 卡片，取 body.innerText + 截图 fullPage
# Gemini（ego-browser，Alex 登录态）
ego-browser nodejs   # goto https://gemini.google.com/app ，fill css:rich-textarea .ql-editor → click button[aria-label="发送"] ，
                     # 轮询最新 model-response innerText 3 次稳定（3s 间隔，上限 90s），clip 截图
# 证据：docs/geo/evidence/baseline/20261229/{google,gemini}-<n>.png + raw-{google,gemini}-<n>.json
```
