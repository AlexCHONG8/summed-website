# 生产 DNS 切换 Runbook（summed-medtech.com → GitHub Pages）

> ⚠️ **本方案已被 v2 取代**（item 67，Alex 2026-12-29 拍板：托管 = 阿里云 OSS+CDN，GitHub Pages 降级为 staging/源码托管）。
> **现行版本：`docs/geo/dns-cutover-runbook-oss-20261229.md`**。本文件保留，作 GitHub Pages 路线历史方案 + 旧 DNS 记录快照（§2）与回滚参数（§5）参考。

**状态：** 待执行 · **授权：** item 63 禁区节「公开/不可逆动作仅限 Alex 已批准范围：① 生产 DNS 切换」；Alex 2026-12-29「按这个走，安吉工厂」。
**执行人：** 阿里云控制台操作需 Alex（本机无阿里云凭据：keychain / `~/.aliyun` / env 均为空，实测 `dns.console.aliyun.com` 停在登录页）。
**前置条件（缺一不动 DNS）：**
1. 301 重定向页（48 条旧 URL）已上线并在 staging 实测 200/跳转正确 —— 派单 `ctx_19861bcf62bf`。
2. `CNAME` 文件 + GitHub Pages custom domain 已配置（我执行，见 §3）。
3. 旧 DNS 记录已备份 —— ✅ 见 §2（`/tmp/dns-backup-20261229.txt` + 本文件）。

---

## 1. 为什么必须切（已实测，非推演）

| 事实 | 证据 |
|---|---|
| 旧站已收录 49 条 URL（25 顶级 + 24 `newsinfo/*.html`） | `https://www.summed-medtech.com/sitemap.xml` 实抓 |
| 旧站与新站**路径零重叠** | 旧 `/Injectionpen` `/Product` `/syrpen` `/esimject` 在新站 staging **全部 404**（12-29 实测） |
| Google AI Overviews 品牌词已引用旧站 URL | ego-browser 实跑 `Summed Medtech pen injector` → 引用 `…/Injectionpen` `…/syrpen` `…/esimject` `…/Product` |
| 不切 = 旧权重继续挂在旧壳站；切了不重定向 = 一次性 404 掉全部 | 结论：切 DNS **必须**配套 301 表，否则比不切更差 |

## 2. 切换前旧记录（权威 NS `dns15.hichina.com` 实查，2026-12-29 02:41 CST）

```
## apex summed-medtech.com
CNAME  summed-medtech.com.w.kunluncan.com          ← 阿里云 CDN
A(解析) 140.207.190.138/139/140/141/142/143/144/145
MX      10 mxbiz1.qq.com. / 10 mxbiz2.qq.com.       ← 腾讯企业邮
TXT     "v=spf1 include:spf.mail.qq.com -all"
## www
CNAME  www.summed-medtech.com.w.kunlunle.com        ← 阿里云 CDN
A(解析) 140.207.247.169
## NS
dns15.hichina.com. / dns16.hichina.com.
## 其它
_dmarc  无 TXT 记录（DMARC 未配，与冷邮 DKIM/DMARC 伤口是同一件事，另案）
```

**邮件不受影响**：切 DNS 只动 apex/www 的 A/CNAME，MX 与 SPF TXT 是同 zone 的独立记录，不删不改 → 腾讯企业邮收发照旧。

## 3. 我（Hunter）执行的部分

| 步 | 动作 | 命令/证据 |
|---|---|---|
| D1 | 确认 staging 全绿 | `python3 docs/geo/geo-checks.py` → ALL PASS；`bash tools/gate-all.sh` → ALL PASS；staging `/`、`/robots.txt`、`/sitemap.xml`、`/answers/` 全 200 |
| D2 | 确认 48 条重定向页在 staging 全部 200 且跳对 | `python3 docs/geo/redirect-checks.py` → ALL PASS + 逐条 curl 实跳 |
| D3 | 仓库根加 `CNAME` 文件（内容 `www.summed-medtech.com`）并 push main | GitHub Pages 自动认领 custom domain |
| D4 | `gh api PATCH repos/AlexCHONG8/summed-website/pages -f cname=www.summed-medtech.com` | 读回 `cname` = `www.summed-medtech.com` |
| D5 | 等 GitHub 证书 + 部署（`status: built`, `https_enforced: true`） | `gh api repos/AlexCHONG8/summed-website/pages` |
| ⚠️ D3/D4 之后 | staging `https://alexchong8.github.io/summed-website/` 会 301 到 custom domain → **此刻之后 staging 不再可用作独立验收入口**，验收改在 `https://www.summed-medtech.com/` 做 | 故 D3 必须排在 D2 之后 |

## 4. Alex 在阿里云控制台执行（每条都要截图留证）

入口：`https://dns.console.aliyun.com/` → 域名解析 **万网** → `summed-medtech.com` → **解析设置**。

**步 1 · 改 `www` 记录**（原：CNAME `www.summed-medtech.com.w.kunlunle.com`）
- 类型保持 **CNAME**，主机记录 `www`，记录值改为 **`alexchong8.github.io`**，TTL `600`（或最短 300）。
- ⚠️ 别填 `https://`，别填斜杠；GitHub Pages 的 CNAME 目标就是 `<owner>.github.io`。

**步 2 · 改 apex 记录**（原：CNAME `summed-medtech.com.w.kunluncan.com`）
- 主机记录 `@`，类型改 **A**，加 **4 条**，TTL `600`：
  - `185.199.108.153`
  - `185.199.109.153`
  - `185.199.110.153`
  - `185.199.111.153`
- **不要动**：`@` 的 MX 两条、`@` 的 SPF TXT、`_dmarc`（本来就没有）、NS。
- 说明：GitHub Pages 配了 `www` custom domain 后，apex 命中这四个 IP 会由 GitHub 自动 **301 到 www**（GitHub 内建 apex→www 跳转），即卡片要求的「apex 跳 www」。
- 备选（若 A 记录不生效）：`@` 改 CNAME → `www.summed-medtech.com`（阿里云万网支持 apex CNAME 平铺）。两条路线**互斥，选一条**。

**步 3 · 存盘**，等解析生效（TTL 600 → 常规 5–30 分钟，最长 2 小时）。

**步 4（可选但建议）** 阿里云 CDN 里如果还有 `summed-medtech.com` 的 CDN 配置/回源规则，**先留着别删** —— 回滚要用。

## 5. 回滚（任一条不达标就回滚）

**回滚动作（阿里云控制台，2 分钟）**
1. `@` 恢复为 CNAME `summed-medtech.com.w.kunluncan.com`（或恢复 8 条 A：140.207.190.138–145）。
2. `www` 恢复为 CNAME `www.summed-medtech.com.w.kunlunle.com`。
3. TTL 调回原值。

**回滚触发条件（任一命中即回滚）**
- `https://www.summed-medtech.com/` 非 200 或白屏/资源 404；
- 旧 48 条 URL 跳转错或成环；
- `bd@summed-medtech.com` 收发异常（收信丢信 = MX 被误动，立即回滚）；
- 证书未签发超过 2 小时。

**回滚成本**：DNS 生效 ≈ 5–30 分钟；旧站是阿里云 CDN 缓存站，回滚后通常几分钟内恢复（CDN 可能缓存旧 HTML，回滚后若仍异常 → 在 CDN 控制台刷新缓存）。

## 6. 切后验收（我执行，命令贴证）

```bash
bash docs/geo/dns-cutover-check.sh post      # 全绿才算切成功
```
验收项：
1. `https://www.summed-medtech.com/` → 200 + 正文含 "Anji"、不含 "Shanghai"；
2. `https://summed-medtech.com/` → 301 → `https://www.summed-medtech.com/`；
3. `https://www.summed-medtech.com/robots.txt` → 200，含 OAI-SearchBot / PerplexityBot / Googlebot / Bingbot 放行；
4. `https://www.summed-medtech.com/sitemap.xml` → 200，40+ URL；
5. 旧 48 条 URL 逐条：命中重定向页且 canonical 指 `https://www.summed-medtech.com/`，目标新页 200；
6. `dig MX summed-medtech.com @dns15.hichina.com` → 仍为 `mxbiz1/2.qq.com`（邮件未动）；
7. `https://www.summed-medtech.com/answers/pen-injector-oem-faq-12-questions/` → 200；
8. TLS：`https://www.summed-medtech.com` 证书 valid 且覆盖 www。

## 7. 切后 24 小时内必做（我）

1. GSC 提交 sitemap：现有账号 `alexchongfookcheong@gmail.com` **零个已验证属性**（12-29 实测），域名属性 `sc-domain:summed-medtech.com` 无权限 → 改用**网址前缀属性** `https://www.summed-medtech.com/` + **文件验证**（仓库加 `googleXXXXXXX.html`）→ 不需要阿里云权限。
2. 编辑已发布的 LinkedIn Article，正文末尾补深链 `https://www.summed-medtech.com/answers/pen-injector-oem-faq-12-questions/`（切 DNS 前是 404，故意没写；证据见 `docs/geo/evidence/linkedin/20261229/receipt.md`）。
3. Bing Webmaster Tools：当前未登录 → 阻塞项，等 Alex。
4. IndexNow：需密钥，可申请（免费）→ 可做。
