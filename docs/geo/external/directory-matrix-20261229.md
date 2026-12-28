# 免费目录 / 协会 / 展会 / 媒体 · 候选矩阵（2026-12-29）

- 口径：所有提交件统一实体口径见 `listing-payload-20261229.md`；本文档只做候选判断，不含任何已发送动作。
- 状态取值：`已提交（附凭证）` / `待 Alex 开户或登录` / `付费-待拍板` / `不适用`。
- 证据规则：每条候选都在 2026-12-29 被 worker 实际打开取证（curl Chrome-UA 或 ego-browser Chromium 实访），原文行见文末附录与 `evidence-notes-20261229.md`；**打开失败的一律不入表**（Europages / wlw / Kompass / CAMDI / Contract Pharma / MassDevice / Crunchbase / Bing Places，见剔除清单）。

## 计数（任务自检第 2 条）
- 候选总数：**12**（另有 8 个候选因无抓取证据被剔除）
- 相关度=高：**7**（#1 GBP、#2 Wikidata、#4 MEDICA、#6 CPHI、#7 PharmaSources、#9 ODD Company Directory、#10 Outsourced Pharma）
- `待 Alex 开户或登录`：**6**（#1、#2、#3、#6、#7、#12）
- `付费-待拍板`：**5**（#4 MEDICA、#8 MedicalExpo、#9 ONdrugDelivery、#10 Outsourced Pharma、#11 APACMed）
- `不适用`：**1**（#5 ThomasNet，北美供应商限定）
- `已提交（附凭证）`：**0** —— 本批所有可提交平台都要求注册/登录（属「不开户」禁区）或付费；没有任何一个平台能在无账号状态下完成公开提交，故真实计数为 0，不做虚假「已提交」。

## 矩阵

| # | 平台/目录 | 类型 | URL | 免费登记？ | 需账号？ | 相关度（Summed 采购人群） | 我们现有账号能用？ | 提交字段清单 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Google Business Profile | 搜索引擎实体档案（GEO 基建） | https://www.google.com/business/ | 是（官方原文 free） | 是（Google 账号 + 地址验证） | 高 — Google 知识面板是 AI 搜索引用实体时的第一锚点 | 未知，需 Alex 查是否已有档案 | 名称 Summed Medtech / EN+CN 地址 / 电话 / 网站https / 类目 Medical equipment manufacturer / logo | 待 Alex 开户或登录 |
| 2 | Wikidata | 开源知识图谱（AI 直接抓取） | https://www.wikidata.org/w/index.php?search=Summed+Medtech&title=Special%3ASearch | 是 | 是（创建条目需登录账号） | 高 — 无现有条目（"There were no results"），建条目=给 AI 引擎一张实体身份证 | 无 | instance of=business / 官网 / 坐标 / EN+CN 地址 / 产品 5 平台 / DMF / 成立年份（需 Alex 给数） | 待 Alex 开户或登录 |
| 3 | Go4WorldBusiness | 出口 B2B 目录 | https://www.go4worldbusiness.com/ | 是（页脚 "Join Absolutely FREE"；Premium 另付费） | 是 | 中 — 新兴市场买家 RFQ 集散地，医疗器械有类目但质量参差 | 无 | 统一提交包全字段 + 产品图 | 待 Alex 开户或登录 |
| 4 | MEDICA（Düsseldorf） | 展会（世界最大医疗设备展） | https://www.medica-tradefair.com/ | 否（展位付费，站内有 Stand Cost Calculator） | 展商登记需合同 | 高 — 器械买家/分销商密度最高，展商名录本身被 AI 大量抓取 | 无 | 展位申请（Stand Cost Calculator 报价） | 付费-待拍板 |
| 5 | ThomasNet | 北美工业采购目录 | https://www.thomasnet.com/ | 免费但限北美公司 | 是 | 不适用 — 平台自我定位为 North American Manufacturers，中国供应商不可登记 | 无 | — | 不适用 |
| 6 | CPHI Online（Informa） | 制药行业社区/平台 | https://www.cphi.com/ | 基础社区账号免费；供应商曝光位走 Sponsor & Promote（付费） | 是 | 高 — 药企采购/外包决策人群主阵地 | 无 | 社区档案：统一提交包全字段；曝光位另谈 | 待 Alex 开户或登录 |
| 7 | PharmaSources.com | 制药在线贸易平台（CPHI & PMEC China 官方英文平台） | https://www.pharmasources.com/ | 基础注册免费（站内 Log in / Register）；Sponsorship & Membership 付费 | 是 | 高 — 制药采购人群，给药器械有对口类目 | 无 | 统一提交包全字段 + 产品链接 | 待 Alex 开户或登录 |
| 8 | MedicalExpo | 医疗设备 B2B 市场目录 | https://www.medicalexpo.com/ | 否（EXHIBIT WITH US，VirtualExpo 订阅制） | 是 | 中 — 流量大（1.8M 访客/月）但泛目录，采购意向不如垂直渠道 | 无 | 统一提交包全字段 + 产品图册 | 付费-待拍板 |
| 9 | ONdrugDelivery Company Directory | 行业媒体公司名录 | https://ondrugdelivery.com/companies/ | 否（名录档案随赞助包走） | 是 | 高 — 给药器械垂直读者=精准药企人群；另有 3 条非付费文章通道（见 earned-media 文档） | 无 | 公司简介档案（含 VIEW FULL PROFILE 全文简介） | 付费-待拍板 |
| 10 | Outsourced Pharma 供应商目录 | 制药外包媒体+供应商目录 | https://www.outsourcedpharma.com/ | 否（Find Suppliers 目录为媒体销售产品） | 是 | 高 — 读者正是「药企选 CDMO/给药装置外包伙伴」的人 | 无 | 目录收录走销售；客座专栏通道免费（见 earned-media 文档） | 付费-待拍板 |
| 11 | APACMed | 行业协会（亚太医疗技术协会） | https://apacmed.org/membership/membership-categories-and-benefits/ | 否（Corporate 会员制） | 是 | 中 — 行业话语权/政策通道，不直接带采购流量，GEO 增益低 | 无 | 入会申请（会员类别 Corporate） | 付费-待拍板 |
| 12 | Made-in-China.com | 泛工业品 B2B 市场 | https://www.made-in-china.com/ | 是（首页有 "Join Free" 入口）；优先级最低，可不做 | 是 | 低 — 泛工业品市场，pen injector OEM 买家极少在此寻源 | 无 | 统一提交包全字段 | 待 Alex 开户或登录 |

## 筛除说明（打开无证据，宁缺勿编）
Europages（反爬白屏）、wlw（同）、Kompass（challenge）、CAMDI 官网（证书异常打不开）、Contract Pharma（Cloudflare）、MassDevice/DeviceTalks（Cloudflare）、Crunchbase（DataDome）、Bing Places（本地化空壳）——全部因**未实际打开**不入矩阵，详见 `evidence-notes-20261229.md`。凑数项一个没加。

## 证据附录（URL + 页面标题 + 关键原文行，2026-12-29 抓取）
1. **Google Business Profile** — https://www.google.com/business/ — `Get Listed on Google - Google Business Profile` — "Stand out on Google with a free Business Profile… Yes, creating a Business Profile and listing your business on Google is free."
2. **Wikidata** — https://www.wikidata.org/w/index.php?search=Summed+Medtech&title=Special%3ASearch — `Search results for "Summed Medtech" - Wikidata` — "There were no results matching the query."
3. **Go4WorldBusiness** — https://www.go4worldbusiness.com/ — `go4WorldBusiness | Global B2B Marketplace for Buyers & Suppliers` — 页脚 "For Suppliers … Join Absolutely FREE. Display Your Products Become Premium Member Premium Member Pricing"；子页 https://www.go4worldbusiness.com/browse/china/members.html — `Find Chinese Members - Manufacturers & Suppliers | go4WorldBusiness.com`
4. **MEDICA** — https://www.medica-tradefair.com/ — `MEDICA | Trade Fair for Medical Technology & Healthcare - Düsseldorf / Germany` — 导航 "Exhibit Trade Fair Participation Online registration Become an exhibitor Stand Cost Calculator"；"Exhibitors & Products All Exhibitors & Products 2026 Product Categories Interactive hall plan"
5. **ThomasNet** — https://www.thomasnet.com/ — `Thomasnet® - Product Sourcing and Supplier Discovery Platform - Find North American Manufacturers, Suppliers and Industrial Companies` — "For 125+ years, Thomas has connected buyers with trusted suppliers"；"network of 500,000+ trusted Suppliers"；导航 "Claim Your Company"
6. **CPHI** — https://www.cphi.com/ — `CPHI: The Global Pharma Community` — "Be part of CPHI community the global hub for the pharmaceutical industry - connecting the global pharma profession"；导航 "CPHI Online Global events Sponsor & Promote"
7. **PharmaSources** — https://www.pharmasources.com/ — `Reliable Pharmaceutical Products & Companies Platform | PharmaSources` — "CPHI & PMEC China Online Trade Platform for the Pharma Industry"；"Sponsorship & Membership"；"Log in / Register"
8. **MedicalExpo** — https://www.medicalexpo.com/ — `MedicalExpo - The B2B marketplace for medical equipment…` — "EXHIBIT WITH US … 210 000 Medical equipment 1.8 million visitors / month"
9. **ONdrugDelivery** — https://ondrugdelivery.com/companies/ — `Drug Delivery Companies Directory | ONdrugDelivery` — "COMPANY DIRECTORY All 3 4 A B C D E F G … VIEW FULL PROFILE"；投稿页 https://ondrugdelivery.com/participate-future-issues-ondrugdelivery-magazine/ — `Be Seen - Get Involved | ONdrugDelivery` — "five sponsored placement packages … plus three non-paid article routes"；最近一期 https://ondrugdelivery.com/magazines/prefilled-syringes-injection-devices191/ — `#191 Oct/Nov 2026 PREFILLED SYRINGES & INJECTION DEVICES191`
10. **Outsourced Pharma** — https://www.outsourcedpharma.com/ — `Outsourced Pharma, Contract Pharmaceutical, CRO, CMO, Pharmaceutical Drug Development Services` — "Explore CDMO Outsourcing Outsourcing 101 Preparing to Outsource Selecting a CDMO … Find Suppliers"；"Get more pharma outsourcing insight with our FREE newsletter"
11. **APACMed** — https://apacmed.org/membership/membership-categories-and-benefits/ — `Membership Categories and Benefits - APACMed` — "APACMed represents the voice of the MedTech industry in the Asia Pacific region. Be part of a collective voice focused on improving the standards of care… Membership Categories Corporate Corporations ma…"
12. **Made-in-China** — https://www.made-in-china.com/ — `Made-in-China.com - Manufacturers, Suppliers & Products in China` — 首页 "Join Free"（免费注册入口存在）

## 给 Alex 的下一步（拍板项）
1. **免费开户批处理**（一次 30 分钟可做完 6 个）：Google 账号（有无现成？）→ GBP + Wikidata + Go4WB + CPHI 社区 + PharmaSources（+ 可选 Made-in-China）。开户时用统一提交包（`listing-payload-20261229.md`）直接粘贴。
2. **付费拍板**：MEDICA 展位（询 Stand Cost Calculator）、MedicalExpo 订阅、ODD 名录+赞助包（找 Publisher Guy Furness 要 Media Pack）、Outsourced Pharma 目录收录报价、APACMed 会员——本 worker 判断优先级：CPHI/PharmaSources 免费档案 > ODD 非付费文章通道（0 元，见 earned-media）> MEDICA（预算充足再议）> 其余缓。
3. **不适用确认**：ThomasNet（北美限定）无需动作。
