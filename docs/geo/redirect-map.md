# 旧站 48 URL 静态 301 跳转映射表（GEO 补单）

> 真源：`docs/geo/redirect-gen.py` 的 `MAPPING`（本表由它生成，勿手改表格段——改映射就改 MAPPING 再重跑）。
> 生成物：141 个 stub 文件落盘 + 3 个 `Contact` 族 stub 经 git plumbing 进 git 树（共 144，48 旧路径 × en/cn/ru）；
> 门禁：`docs/geo/redirect-checks.py`（14 断言）+ `geo-checks`（30 断言）+ `gate-all`（跳过 stub 清单）+ `design-check`。
> 证据：`docs/geo/evidence/`（RED / GREEN / 三门输出）。

## ⚠️ 给 Alex 的醒目提醒：23 条旧新闻正文未迁移

**本任务只做跳转，23 条旧新闻正文（`/newsinfo/<id>.html`）没有迁移到新站**——新站 `/news/` 目前是占位页。
DNS 切到新站后，旧新闻正文在旧站还留着（旧站别下线前仍可回溯），但对外直链全部落到 `/news/` 占位页。
**需要 Alex 决定：Week2 是否补做新闻正文迁移**（迁移后把这 23 条的 refresh 目标从 `/news/` 改指到具体新闻页，重跑生成器即可）。

## 复核说明（与 Alex 12-29 实测的对照结论）

| 维度 | 结论 |
|---|---|
| 大小写 | 48 条旧路径逐字照抄（含 `Injectionpen` / `Multtipen1` / `ElectronicDDS` / `SummedNews` / `New`），GitHub Pages 区分大小写，R13 抽查钉死 |
| 旧 URL 形态 | 顶层旧路径 = 目录 + `index.html`（`/Injectionpen` → 301 尾斜杠 → stub）；newsinfo = **同名 `.html` 文件**（见下方形态说明） |
| 跳转机制 | stub 页 `<meta http-equiv="refresh" content="0; url=…">` + `window.location.replace` 双保险，无 JS 用户有 fallback 正文 |
| 语言 twins | 每条旧路径配 en/cn/ru 三个 stub（geo-checks C04 强制 hreflang 三语互指且目标在盘上）；cn/ru twin 跳对应语言真页 |
| Answers 链接 | cn/ru twin 导航的 Answers 指向 EN hub（`/answers/` 不存在 cn/ru 版本，与现站 CN/RU 页同规约） |
| sitemap/robots | stub **不进** sitemap（避免软 404 语义）、robots.txt 未动 |
| canonical | 每个 stub 一条 canonical 指向自身生产域 URL（文件型无尾斜杠、目录型带尾斜杠），无 github.io 残留 |
| 49→48 差额 | 旧站 sitemap 实测 49 URL（本表落盘当日已抓 `https://www.summed-medtech.com/sitemap.xml` 复核）：48 条进映射，差额 1 条 = `/`（旧首页，新站同路径直接由新首页承接，无需 stub）；MAPPING 与 live sitemap 机械比对零差异 |

### 为什么 newsinfo 是文件而不是 `.html` 目录（与早先方案不同，实测踩坑）

`geo-checks.py` 的 `rglob("*.html")` 会把 `newsinfo/1464481.html/` **目录**也扫进去，`read()` 直接
`IsADirectoryError` 崩溃（geo-checks 不可改）。文件形态 `newsinfo/1464481.html` 同时让旧 URL 单跳直达
（目录形态会先被 GitHub Pages 301 到尾斜杠再进 stub，多一跳）。

### 为什么 3 条 Contact 族 stub 只在 git 树里（不在工作区磁盘上）

本机卷大小写不敏感（APFS 实测探针证实）：`Contact/index.html` 与真实 `contact/index.html`
同名冲突，落盘会**覆盖真实联系页**（cn/ru twin 同理）。处置：这 3 条经
`git hash-object` + `git update-index --cacheinfo` 只写入 git 树（部署真源，GitHub Pages
Linux 大小写敏感，三对文件正常共存），并加 `--skip-worktree` 防 `git add -A` 误覆盖、保持
`git status` 干净。`redirect-checks.py` 对这 3 条改读 git index 验内容。

<!-- MAP:BEGIN -->
| 旧 URL（大小写照抄） | 旧站 title（Alex 12-29 实测） | → 新 URL | 类型复核 |
|---|---|---|---|
| `/SummedMedTechHome` | Summed Medtech-Home | `/` | 合并（旧首页别名 → 新首页） |
| `/OurProduct` | Product｜Summed Medtech | `/products/` | 合并（旧产品入口 → 产品总览） |
| `/Product` | Summed Medtech-Product | `/products/` | 合并 |
| `/Injectionpen` | Summed Medtech-Injection pen | `/products/multtipen/` | 1:1（旧 Injection pen = 今 Multtipen） |
| `/Injectionaid` | Summed Medtech-Injection aid | `/products/` | 合并 |
| `/ElectronicDDS` | Summed Medtech-Electronic DDS | `/products/esyrpen/` | 1:1（Electronic DDS = eSyrpen） |
| `/simject` | Summed Medtech-Simject | `/products/simject/` | 1:1 |
| `/simject1` | Auto Injector｜Simject | `/products/simject/` | 合并（旧变体页） |
| `/Multtipen` | （旧站 title 空） | `/products/multtipen/` | 1:1 |
| `/Multtipen1` | Pen Injector｜Multtipen | `/products/multtipen/` | 合并（旧变体页） |
| `/syrpen` | Summed Medtech-Syrpen | `/products/esyrpen/` | 合并（旧 Syrpen 并入 eSyrpen） |
| `/esyrpen` | Summed Medtech-e-Syrpen | `/products/esyrpen/` | 1:1 |
| `/esyrpen1` | Smart E-injector｜e-Syrpen | `/products/esyrpen/` | 合并（旧变体页） |
| `/syrpen1` | Pen Injector｜Syrpen | `/products/esyrpen/` | 合并（旧变体页） |
| `/esimject` | Summed Medtech-e-Simject | `/products/esimject/` | 1:1 |
| `/esimject1` | Smart E-injector｜e-Simject | `/products/esimject/` | 合并（旧变体页） |
| `/SimjectEpi` | （旧站 title 空） | `/products/simject/` | 合并（旧 Epi 变体） |
| `/AboutSummed` | About Summed｜Summed Medtech | `/about/` | 合并 |
| `/AboutUs` | Summed Medtech-About Us | `/about/` | 合并 |
| `/Contact` | Contact｜Summed Medtech | `/contact/` | 1:1 |
| `/ContactUs` | Summed Medtech-Contact | `/contact/` | 合并 |
| `/SummedNews` | News｜Summed MedTech | `/news/` | 1:1 |
| `/New` | Summed Medtech-News | `/news/` | 合并 |
| `/Recruitment` | Summed Medtech-Recruitment | `/about/` | 合并（招聘并入 About） |
| `/Recruitment1` | Recruitment｜Summed Medtech | `/about/` | 合并（招聘并入 About） |
| `/newsinfo/1464481.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/1464562.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/1464601.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/2384122.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/5742230.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/6192101.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/6361555.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/6466983.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/6997410.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/7658336.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/7698331.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/7726902.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/7804495.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/7979302.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/8399508.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/8516509.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/10746787.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/10752465.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/11439056.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/11439112.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/11439248.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/11439257.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
| `/newsinfo/11440447.html` | 旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下） | `/news/` | 合并（新闻正文未迁移，见下） |
<!-- MAP:END -->

## 环境依赖与已知未改项

1. **GH Pages 对目录型旧 URL 的尾斜杠 301 行为未实测**（`/Injectionpen` → 301 `/Injectionpen/` → stub 双跳）；
   staging 上传后抽 1 条目录型 + 1 条文件型（应为单跳）验证即可。
   gate-all 证据里 `[skip]` = 141 而非 144：3 条 Contact 族 stub 只在 git 树，大小写不敏感卷上
   find 物理扫不到，故不被跳过也不被测量（真实 contact 三页反而被正常测量并通过）。
2. cn/ru twin 属于过 C04 的最小合规解；若 Alex 选择给 geo-checks 加 stub 豁免，可删 96 个 twin（384→144 文件量级减半以上）。
3. `tools/gate-all.sh` 本次新增 manifest 跳过段（带 title 双保险，清单过期误指真页时仍正常测量）——唯一脚本改动，已披露。
