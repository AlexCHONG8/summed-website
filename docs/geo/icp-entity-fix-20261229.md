# ICP / 主体消歧修复计划（2026-12-29）

**触发**：GEO 基线实测发现「台湾主体污染」（Google AIO #19 snippet 含 `summed-tech.com.tw` + 桃园地址）。

## 1. 根因（已实测，非推演）

旧站 `/Contact` 页正文实抓（`https://img.wanwang.xin/pubsf/10238/10238982/cdn-static-pages/pages/pc/1648144_en-us.html.Body.js`）：

```
Add: 4th FL. No.86-2 Yiwen First St. Taoyuan Dist. Taoyuan City, Taiwan
Tel: 03-326...
Mail: info@summed-tech.com.tw
Add: 11d. No.3, Lane 600, Tianshan Rd. Changning Dist. Shanghai, China
```

旧站页脚实抓：`icp: "浙ICP备2021012962号", ga: '沪公网安备31010702004236号', copyright: 'Zhejiang Summed Medtech Co., Ltd.'`

→ **台湾地址排第一**，AI 引擎抓 Googlebot 版本时先读到台湾地址 + 台湾域名邮箱 → 判定 Summed = 台湾公司。
→ 旧站页脚同时挂着 **浙ICP备2021012962号**（浙江主体）—— 两个信号打架，AI 取了先出现的。

**新站现状**：`cn/*` 12 页写的是假占位符 `浙ICP备XXXXXXXX号-1`（无效备案号）；EN/RU 31 页写 `<!-- ICP -->` 空注释。
新站地址口径正确（安吉工厂，无台湾），但**没有 ICP、没有法律主体全称** → AI 无法把 "Summed Medtech" 锚到 "Zhejiang Summed Medtech Co., Ltd."。

## 2. 目标

1. 全站 43 个页脚位填入真实备案号 `浙ICP备2021012962号`，链接到 `https://beian.miit.gov.cn/`。
2. EN/RU 页脚补上法律主体全称 `Zhejiang Summed Medtech Co., Ltd.`（消歧锚点）。
3. 自动化断言，防止再退回占位符 / 再混入台湾地址 / 再出现 "Shanghai-based" 表述。

## 3. 不做什么（越界项，留给 Alex 拍板）

- **不删、不提旧站台湾办公室**：旧站是否真实设有桃园办公室 / 该地址是否为代理商 = 事实问题，只有 Alex 能答。修复只保证**新站**主体口径干净（安吉工厂 + 浙江主体 + 真实 ICP）。若 Alex 认定桃园是自营分支，须在新站页脚/联系页明确标注「Taiwan branch · operated by …」，否则 AI 仍会把 Summed 判成台湾公司。
- **不加 `沪公网安备31010702004236号`**：新站托管在 GitHub Pages（境外），公安备案针对境内服务器，挂在境外站上不合规。旧站挂着是因为旧站托管在阿里云境内。
- **不碰 IP / 主体地址本身**（安吉地址口径来自 `company-info.md` 真源，未改）。

## 4. 验收（自动化）

`python3 docs/geo/icp-checks.py` → 全过；再跑 `bash tools/gate-all.sh` + `python3 docs/geo/geo-checks.py` + `python3 docs/geo/redirect-checks.py` 全绿。

## 5. 证据来源（备案号出处）

本机 `curl https://www.summed-medtech.com/` 取到旧站生产页脚 JS 明文 `浙ICP备2021012962号`（公司自有域名自有页脚 = 第一手）。
工信部官方查询接口 `hlwicpfwc.miit.gov.cn/icpproject_query/...` 实测 **403（WAF 拦截）**，第三方镜像站 `beianx.cn` 已被抢注成体育站 —— 两者都拿不到。
→ 备案号取自公司自有生产页脚；**建议 Alex 在阿里云备案控制台再核一眼**，本修复不依赖第三方镜像。
