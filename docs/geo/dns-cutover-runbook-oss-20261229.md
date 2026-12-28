# 生产切换 Runbook v2 —— 阿里云 OSS + CDN（summed-medtech.com）

> **本文取代** `dns-cutover-runbook-20261229.md`（GitHub Pages 路线）。旧文件保留：GitHub Pages 降级为 staging / 源码托管，其 DNS 快照与回滚参数仍然有效，可作参考。
> **拍板来源**：Alex 2026-12-29 item 67 四问（照抄，不得另立口径）：
> 1. 托管 = **阿里云 OSS+CDN**（GitHub Pages 降级为 staging/源码托管）。
> 2. DNS 执行人 = **Alex 本人登录阿里云万网**按本 runbook 改记录（本机无凭据，agent 不代操作）。
> 3. 旧 URL 跳转 = **维持已上线的 meta-refresh 软跳转**（144 stub），本期**不做** CDN 边缘 301。
> 4. 旧新闻正文**不迁移**；newsinfo 旧链接统一落 `/news/`（现 stub 已是此行为）；「正文丢失」写进交付报告（见 §9）。

## 0. 谁做什么

| 角色 | 负责 | 不做 |
|---|---|---|
| **Alex** | 阿里云控制台全部操作：OSS 建桶/上传配置、CDN 加速域名/证书/缓存规则、万网 DNS 改记录、RAM AK 下发、ICP 接入商确认 | —— |
| **Hunter（agent）** | 切前：staging 门禁全绿确认；切后：`dns-cutover-check.sh post` 全清单、IndexNow 提交、GSC 前缀属性验证、交付报告 | 阿里云控制台任何按键（本机无凭据，红线） |

---

## 1. 前置检查（缺一不动 DNS）

| # | 检查 | 做法 | 通过标准 | 状态 |
|---|---|---|---|---|
| P1 | staging 门禁全绿 | `bash tools/gate-all.sh`（18+30+14 PASS）+ `python3 docs/geo/answers-checks.py`（16 PASS） | 全 PASS | □ |
| P2 | stub 跳转层已上线 | `python3 docs/geo/redirect-checks.py` → ALL PASS；144 stub = 48 条旧 URL（25 顶级 + 23 newsinfo）× 3 语言，meta-refresh 落新页/`/news/` | 全 PASS | □ |
| P3 | **ICP 接入商 = 阿里云** | 登录阿里云 → 「ICP 备案」控制台（`beian.aliyun.com`）直接看本账号名下备案；或 beian.miit.gov.cn 信息查询 `浙ICP备2021012962号` → 主办单位「浙江森迈合创医疗科技有限公司」→ 看接入商列 | 接入商 = 阿里云（**未验证-需控制台确认**，见 §8） | □ |
| P4 | 接入备案迁移（仅 P3 不过时） | 阿里云 ICP 控制台提交「新增接入备案」，把接入商变更为阿里云 | 管局审核通过（时限以控制台为准，**未验证**）。审核期间 CDN 加速域名可能无法绑定 → **阻断项，先做** | □ |
| P5 | DNS 快照在手 | `/tmp/dns-backup-20261229.txt` + 本文 §5 表（2026-12-29 02:41 CST 权威 NS 实查） | 两处一致 | ✅ |
| P6 | 计费确认 | OSS 存储+流量、CDN 流量按量计费额度/资源包 | Alex 确认可接受 | □ |

> 备案合规要点：使用阿里云**中国内地** CDN 节点，加速域名必须已有 ICP 备案；备案主体在浙江（浙ICP备2021012962号，真实号，页脚同号）。

---

## 2. OSS：建桶与静态网站托管（Alex，控制台）

入口：`oss.console.aliyun.com` → **Bucket 列表 → 创建 Bucket**。

### 2.1 建桶参数（逐步）

| 项 | 填什么 | 理由/备注 |
|---|---|---|
| Bucket 名称 | `summed-medtech-com`（全局唯一，被占用则加 `-www`） | 与域名强关联，好认 |
| 地域 | **华东1（杭州）cn-hangzhou** | 备案主体在浙江；杭州是离湖州安吉最近的中心 region 之一。备选 华东2（上海）cn-shanghai，二者对访客延迟差异可忽略——**最终以控制台可选区为准** |
| 存储类型 | 标准 | 静态站小文件，低频访问成本差异可忽略 |
| 读写权限 | **公共读**（静态网站托管要求匿名可读） | 更安全的「私有桶+回源鉴权」本期不用，避免复杂化 |
| 其余（版本控制/加密/日志） | 默认关闭 | 静态站不需要 |

### 2.2 静态网站托管开关

Bucket → **基础设置 → 静态页面**：
- 启用静态网站托管：**开**
- 默认首页：`index.html`（含子目录首页，控制台若分开两栏则都填 `index.html`）
- 默认 404 页：`404.html`（仓库根已有真 404 页）
- ⚠️ 已知坑（阿里云官方文档行为，未在本机复验）：通过 bucket **默认外网域名**访问 html 会被强制下载（Content-Disposition: attachment）；绑自定义域名（CDN）后正常。所以自测跳过 bucket 默认域名，直接进 §3。

### 2.3 上传站点的两条路（二选一，推荐 A）

站点 = 仓库全部静态文件：`*.html` + `assets/` + `404.html` + `CNAME` **不传**（`CNAME` 是 GitHub Pages 专用，OSS 里多余的 CNAME 文件无害但别让它挡住 `index.html`——OSS 默认首页不冲突，忽略即可）+ `sitemap.xml` + `robots.txt` + `google*.html`（若 GSC 验证文件已加）+ `indexnow-*.txt`（若已配 key）。

**路 A · GitHub Action 自动同步（push main 即发布）**
1. 阿里云 RAM 访问控制台 → 创建**子账号**（如 `summed-site-deploy`）→ 仅授该 bucket 的 `oss:PutObject`/`oss:ListObjects`（最小权限，不要主账号 AK）→ 生成 AccessKey。
2. GitHub 仓库 → Settings → Secrets → 添加 `OSS_ACCESS_KEY_ID` / `OSS_ACCESS_KEY_SECRET` / `OSS_BUCKET` / `OSS_ENDPOINT`（`oss-cn-hangzhou.aliyuncs.com`）。
3. 加 workflow `.github/workflows/deploy-oss.yml`：checkout → 装 ossutil → `ossutil sync . oss://$OSS_BUCKET/ --update`（排除 `.git/`、`tools/`、`docs/`、`plans/`）。**该 workflow 文件由 Hunter 起草、Alex merge，本 runbook 不代写死。**
4. 验证：Actions 绿 → OSS 控制台文件列表见 `index.html`。

**路 B · 本机 ossutil 手动推（首次切换用，简单直接）**
1. 本机装 ossutil（`brew install ossutil`）→ `ossutil config`（Alex 粘贴 RAM AK，四项交互）。
2. 在 worktree 根执行：
   ```bash
   ossutil cp -rf . oss://summed-medtech-com/ --update \
     --exclude ".git/*" --exclude "tools/*" --exclude "docs/*" --exclude "plans/*" \
     --exclude "AGENTS.md" --exclude "*.impeccable*"
   ```
3. 验证：OSS 控制台文件列表见 `index.html`、`sitemap.xml`、`news/…`、`answers/…`。

> 两路可以并存：先用 B 完成首切，A 建好后作为常态发布。

---

## 3. CDN：加速域名 + HTTPS + 缓存（Alex，控制台）

入口：`cdn.console.aliyun.com` → **域名管理 → 添加域名**。

### 3.1 www 主域名

| 项 | 填什么 | 备注 |
|---|---|---|
| 加速域名 | `www.summed-medtech.com` | 主路径 |
| 业务类型 | 图片小文件（静态站点类） | 控制台枚举以实际为准（**未验证-需控制台确认**） |
| 源站信息 | OSS 域名 → 选 `summed-medtech-com.oss-cn-hangzhou.aliyuncs.com`（同 region，走内网回源免流量费更优，控制台勾选） | |
| 加速区域 | **仅中国内地** | 内地节点强制要求备案；海外回源走 GitHub Pages 不在本期范围 |
| 端口 | 443 | |

添加后：等状态「已运行」→ 复制系统分配的 **CNAME 值**（形如 `www.summed-medtech.com.w.kunlunsl.com`，以实际为准）→ 填入 §5 DNS 表。

### 3.2 HTTPS 免费证书

域名管理 → 该域名 → **HTTPS 配置 → 开启 → 免费证书**（阿里云 DigiCert 免费版；「自动申请+续期」**未验证**，并入 §7 U4）：
1. 选「免费证书」→ 确认申请（域名验证走阿里云内部，因为域名 DNS 也在阿里云）。
2. 等证书状态「已生效」（通常几分钟到 1 小时；**时限未验证**）。
3. 强制 HTTPS 跳转：开。

### 3.3 缓存规则（Cache 配置 → 添加规则）

| 优先级 | 规则对象 | CDN 缓存时间 | 源站行为 |
|---|---|---|---|
| 1 | `*.html` + 根目录默认页 | **短**（60–300 秒） | 遵循源站/覆盖均可，取短 |
| 2 | `assets/css/*`, `assets/js/*` | **长**（30 天） | 覆盖 |
| 3 | `assets/img/*` | **长**（30 天） | 覆盖 |
| 4 | `sitemap.xml`, `robots.txt` | 短（300 秒） | 覆盖 |

⚠️ 本站无文件名 hash（`site.css` 恒名），css/img 长缓存 = 发布后必须**刷新 CDN 目录**（域名 → 缓存刷新 → 目录 `https://www.summed-medtech.com/assets/`）。把「发布后刷新 assets」写进路 A workflow 的最后一步（人工或 ossutil 后 `cdn` API 刷目录）。

### 3.4 apex `summed-medtech.com` 怎么接

| 方案 | 做法 | 状态 |
|---|---|---|
| **A · CDN 加速裸域** | CDN 再添加一条加速域名 `summed-medtech.com`（同源站）→ apex CNAME 指向其分配 CNAME。阿里云云解析对根域名 CNAME 的支持度：万网控制台 `@` 记录允许类型 CNAME 与否**以控制台实际可保存为准**；根域名已有 MX/SPF TXT，CNAME 与之**理论冲突**（RFC 上 CNAME 不得与其它记录共存），阿里云权威侧是否放行 **未验证-需控制台确认** | 首选，若控制台放行 |
| **B · 显性 URL 转发** | 云解析 `@` 加「显性 URL」记录 → `https://www.summed-medtech.com/`。是否返回 **301**（而非 302）**未验证-需控制台确认**；对 SEO 可接受（旧站 apex 权重低，Google 会跟随） | fallback，A 不放行时用 |
| C · 不接 apex | 旧站 apex 有解析记录（140.207.190.x + CNAME kunluncan），完全裸放 = apex 不可达 | 不推荐：品牌输入裸域的用户会失败 |

> 两条路线**互斥，选一条**。apex 与 MX（腾讯企业邮）共存的约束：方案 A 里 CNAME 与 MX 同名共存依赖解析商放行；方案 B（URL 转发）不触碰 MX/TXT，最干净。**无论如何 MX、SPF TXT、NS 一律不动（§5）。**

---

## 4. 万网 DNS 记录变更表（Alex，控制台）

入口：`dns.console.aliyun.com` → 域名解析（万网）→ `summed-medtech.com` → 解析设置。
旧值快照 = 权威 NS `dns15.hichina.com` 2026-12-29 02:41 CST 实查（`/tmp/dns-backup-20261229.txt` 同源）。

| 主机记录 | 类型 | 旧值（快照） | 新值 | TTL | 动作 |
|---|---|---|---|---|---|
| `www` | CNAME | `www.summed-medtech.com.w.kunlunle.com`（另挂解析 A `140.207.247.169`） | CDN 分配的 CNAME（§3.1） | 600 | **改** |
| `@` | CNAME/URL | `summed-medtech.com.w.kunluncan.com` + 解析 A `140.207.190.138–145` | §3.4 方案 A 或 B | 600 | **改**（二选一） |
| `@` | MX 10 | `mxbiz1.qq.com.` / `mxbiz2.qq.com.` | —— | —— | **不动**（腾讯企业邮） |
| `@` | TXT | `v=spf1 include:spf.mail.qq.com -all` | —— | —— | **不动** |
| NS | —— | `dns15/dns16.hichina.com` | —— | —— | **不动** |

操作顺序：先改 `www`（主路径）→ 验证 200 → 再改 `@`（apex）→ 存盘。每条改完截图留证（旧 runbook 同规矩）。
生效：TTL 600 → 常规 5–30 分钟，最长 2 小时。

---

## 5. 切换后验证（Hunter，命令贴证）

```bash
bash docs/geo/dns-cutover-check.sh post      # 全绿才算切成功
```

`post` 清单（脚本已固化）：`https://www.summed-medtech.com/` 200 且含 Anji 无 Shanghai；apex 301 → www；robots.txt 放行 OAI-SearchBot/PerplexityBot/Googlebot/Bingbot；sitemap ≥30 URL；48 条旧 URL（25 顶级 + 23 newsinfo）逐条命中 meta-refresh stub；FAQ 页 200；MX 仍 `mxbiz1.qq.com`；SPF 未动；TLS 有效。

增量三项（脚本外，Hunter 手工）：
1. **IndexNow**：站点根放 `indexnow-<KEY>.txt`（key 免费申请）→ `bash tools/indexnow-submit.sh` → 退出码 0（全 200/202）。
2. **GSC**：网址前缀属性 `https://www.summed-medtech.com/` → 文件验证（仓库加 `googleXXXX.html`，走发布管线上线）→ 提交 sitemap。12-29 实测：现账号零验证属性、无域名属性权限 → 前缀属性是唯一不依赖阿里云的路。
3. **stub 抽查**：任取 3 条 `/newsinfo/*.html` → meta-refresh 目标 = `/news/`；任取 3 条旧顶级 URL → 目标新页 200。

---

## 6. 回滚（任一触发即回）

**触发条件**（同旧 runbook）：www 非 200/白屏/资源 404；旧 URL 跳转错或成环；`bd@summed-medtech.com` 收发异常（=MX 被误动，立即回）；证书 2 小时未签发。

**回滚动作（Alex，控制台，约 2 分钟）**——按 §4 表逆向：
1. `www` CNAME 恢复 `www.summed-medtech.com.w.kunlunle.com`。
2. `@` 恢复 CNAME `summed-medtech.com.w.kunluncan.com`（或补回解析 A `140.207.190.138–145`）。
3. TTL 调回原值；MX/SPF/NS 全程未动无需恢复。
4. 阿里云 CDN/旧站缓存配置**只停用不删除**（旧 runbook §4 步 4 同款纪律），回滚即刻可用。

成本：DNS 生效 5–30 分钟；旧站为阿里云 CDN 缓存壳站，回滚后若仍显示新内容 → CDN 控制台刷新缓存。

---

## 7. 「未验证-需控制台确认」清单（不许编，逐条现场核实）

| # | 事项 | 影响 | 核实入口 |
|---|---|---|---|
| U1 | 浙ICP备2021012962号 **接入商是否阿里云**（旧站即阿里云智能站，大概率是；本机 MIIT 接口 500/403 查不了） | 不是 → 先走 P4 接入备案迁移，阻断内地 CDN | 阿里云 ICP 备案控制台 / beian.miit.gov.cn |
| U2 | 万网控制台 `@`（apex）**CNAME 类型是否放行**（与 MX/SPF TXT 共存的权威侧行为） | 决定 §3.4 走 A 还是 B | 云解析控制台试保存一条 `@` CNAME |
| U3 | 「显性 URL」转发返回 **301 还是 302** | 影响 SEO 信号 | 配完 `curl -sI https://summed-medtech.com/` 看 status |
| U4 | CDN 免费证书申请入口/签发时限/「自动申请+续期」行为（现控制台版本措辞） | §3.2 时间预估与续期预期 | CDN 域名 → HTTPS 配置 |
| U5 | CDN「业务类型」枚举措辞（图片小文件/静态站点） | §3.1 填单 | CDN 添加域名页 |
| U6 | OSS 静态页面开关的控制台字段名（默认首页/404/子目录首页分栏） | §2.2 填单 | Bucket → 基础设置 |
| U7 | bucket 默认域名访问 html 强制下载（官方文档行为，未本机复验） | 自测路径选择 | OSS 控制台文件详情外链 |
| U8 | 接入备案迁移审核时限（若 U1 触发） | P4 计划 | 阿里云 ICP 控制台工单 |

## 8. 数据迁移边界（Alex 拍板第 4 条落档）

- **旧新闻正文不迁移**：旧站 sitemap 实抓 49 条 = 「/」+ 48 条旧 URL；48 = 25 顶级 + **23 条 `newsinfo/*.html` 正文页**（复审机械对账：redirect-manifest / redirect-map / dns-cutover-check.sh 三方一致；旧 runbook §1 写「24 条 newsinfo」是对 49 的误拆，差额即 `/` 本身）。正文页在现站**不再可达**——`newsinfo/*` 全部为 meta-refresh stub、统一落到 `/news/`（23 id × 3 语言 = 69 文件）。**「正文丢失」已列入交付报告声明**；如未来要找回，唯一来源是旧站 CDN 源/互联网存档快照，另行立项。
- 跳转形态维持 **meta-refresh 软跳转**（Alex 拍板第 3 条）；CDN 边缘 301 本期不做，U3 的 apex URL 转发是唯一的服务端跳转点。

## 9. 切换后 24 小时清单（Hunter）

1. `dns-cutover-check.sh post` 全绿（§5）。
2. IndexNow 提交 + 日志存 `docs/geo/evidence/dns/`。
3. GSC 前缀属性验证 + sitemap 提交截图。
4. Bing Webmaster Tools：待 Alex 登录（12-29 实测未登录，阻塞项）。
5. LinkedIn 深链补充：**LinkedIn 不在本任务范围，不动**（旧 runbook §7 第 2 条由 Alex 另行处理）。
