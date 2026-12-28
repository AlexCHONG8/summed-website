# 工作笔记 · 抓取证据底稿（2026-12-29）

本文件是 directory-matrix / earned-media 两份交付件的证据底稿：记录本 worker 实际打开过的页面（工具：curl 带 Chrome UA + ego-browser Chromium 实访）、抓到的原文行，以及**无证据被剔除**的候选。宁缺勿编：凡未打开成功的平台一律不入矩阵。

## 抓取环境说明
- `web_search` 工具当天不可用（DeepSeek HTTP 402 余额不足），搜索改用 curl 抓 Bing / 实访站点完成；部分引擎（Bing curl 版、DDG lite、Mojeek）返回本地化/空结果，已弃用。
- 多数站点有 Cloudflare/DataDome 防护，curl 被拦的改用 ego-browser（本机 Chromium）实访。

## 已打开并取证（入选候选）
| 候选 | 打开方式 | Title（原样） | 关键原文行（原样，含截断） |
|---|---|---|---|
| Google Business Profile | curl 200, 228KB | `Get Listed on Google - Google Business Profile` | `Stand out on Google with a free Business Profile Take control of how your free Business Profile appears on Google Search and Maps.` / `Yes, creating a Business Profile and listing your business on Google is free.` |
| Wikidata 搜索 | curl 200, 72KB | `Search results for "Summed Medtech" - Wikidata` | `There were no results matching the query.`（无现有条目） |
| Go4WorldBusiness | curl 200, 546KB + 会员页 | `go4WorldBusiness \| Global B2B Marketplace for Buyers & Suppliers`；子页 `Find Chinese Members - Manufacturers & Suppliers \| go4WorldBusiness.com` | 页脚：`For Suppliers All Latest Buy Requirements Join Absolutely FREE. Display Your Products Become Premium Member Premium Member Pricing` |
| ThomasNet | ego-browser 实访 | `Thomasnet® - Product Sourcing and Supplier Discovery Platform - Find North American Manufacturers, Suppliers and Industrial Companies` | `Manufacturers For 125+ years, Thomas has connected buyers with trusted suppliers` / `Comprehensive network of 500,000+ trusted Suppliers` / 导航 `Claim Your Company` |
| MEDICA | curl 200, 261KB | `MEDICA \| Trade Fair for Medical Technology & Healthcare - Düsseldorf / Germany` | 导航：`Exhibit Trade Fair Participation Online registration Become an exhibitor Stand Cost Calculator`；`Exhibitors & Products All Exhibitors & Products 2026 Product Categories Interactive hall plan` |
| CPHI | curl 200, 903KB | `CPHI: The Global Pharma Community` | `Be part of CPHI community the global hub for the pharmaceutical industry - connecting the global pharma profession` / `Connect with suppliers, discover events worldwide` / 导航 `CPHI Online Global events Sponsor & Promote` |
| PharmaSources | ego-browser 实访 | `Reliable Pharmaceutical Products & Companies Platform \| PharmaSources` | `CPHI & PMEC China Online Trade Platform for the Pharma Industry` / `Sponsorship & Membership` / `Log in / Register` |
| MedicalExpo | ego-browser 实访 | `MedicalExpo - The B2B marketplace for medical equipment: medical material, medical imagery, hospital furniture, laboratory equipment, etc.` | `EXHIBIT WITH US … 210 000 Medical equipment 1.8 million visitors / month` |
| ONdrugDelivery（站点+目录+杂志） | ego-browser 实访（curl 被 Cloudflare 拦） | 首页 `ONdrugDelivery \| Global Drug Delivery Industry Information & Intelligence`；目录页 `Drug Delivery Companies Directory \| ONdrugDelivery`；投稿页 `Be Seen - Get Involved \| ONdrugDelivery` | 导航含 `COMPANY LISTINGS / OUR AUTHORS / THE MAGAZINE / CONTRIBUTE / MEDIA PACK 2027`；目录页：`COMPANY DIRECTORY All 3 4 A B C D … 3P Innovation … VIEW FULL PROFILE`；投稿页：`there are five sponsored placement packages and various straight advertising options … plus three non-paid article routes, for pharma and biopharma companies, independent experts and early-stage innovators`；`Since 2005 … 14 issues a year, each on a single drug delivery topic >100,000 engaged web visitors including >19,000 opt-in e-issue (emailed issue) recipients`；最近三期：`#191 Oct/Nov 2026 PREFILLED SYRINGES & INJECTION DEVICES191`、`#190 Sep/Oct 2026 DUAL CHAMBER DELIVERY SYSTEMS190`、`#189 Sep 2026 WEARABLE INJECTORS189` |
| Outsourced Pharma | curl 200, 105KB | `Outsourced Pharma, Contract Pharmaceutical, CRO, CMO, Pharmaceutical Drug Development Services` | `Explore CDMO Outsourcing Outsourcing 101 Preparing to Outsource Selecting a CDMO Onboarding & Tech Transfer Managing CDMOs Find Suppliers Bioanalytical Services…`；`Get more pharma outsourcing insight with our FREE newsletter`；导航含 `Editorial Submission Guidelines`（其 guidelines 页 https://www.outsourcedpharma.com/doc/editorial-submission-guidelines-0001 文案为网络模板，开头误印姊妹刊名，仅作「接受客座专栏」参考） |
| Med Device Online | curl 200, 78KB | `Med Device Online: Advancing human health by connecting people, organizations, and ideas in the design and development of medical devices.` | meta：`Med Device Online is a resource for manufacturers involved in medical device design.`；栏目 `Design & Development Regulatory Manufacturing Supply Chain 3D Additive Contract Manuf…`；在发文章样例：`/doc/a-speed-pass-for-combination-products-prefillable-syringe-systems-0001` |
| Medical Design Briefs | ego-browser 实访 | `Home - Medical Design Briefs` | `FEATURES: MEDICAL 2027 Medtech Outlook: Growth With a Higher Bar`；`PODCASTS: MEDICAL Antimicrobial Coatings and the Fight Against Device-Related Infection`；`Medical Podcasts -> medicaldesignbriefs.com/component/content/article/56412-medical-podcasts-mdb-1226` |
| pharmaphorum | curl 200, 115KB + 播客页 107KB | 首页 `pharmaphorum \| News & views on pharma and biotech's evolving future`；播客页 `Podcasts \| Accessible conversations on pharma's hot topics` | 播客页 meta：`Tune in weekly for convivial chats between pharmaphorum editors and pharma industry leaders and experts, focusing on the important and trendy issues of the day.`；近期单集：`In a new episode of the pharmaphorum podcast, host Nicole Raleigh speaks with Dan Onions, global head of data management at Quantexa.` |
| PharmaVoice | ego-browser 实访 | `Pharma Industry News \| PharmaVoice` | 站头 `Informa TechTarget`；栏目 `Voices Q&A Profiles Biotech Spotlight First 90 Days Opinions`；`Newsletter -> pharmavoice.com/signup/…`；近期文章：`10 most read stories on PharmaVoice in 2026` |
| Made-in-China | ego-browser 实访 + curl | `Made-in-China.com - Manufacturers, Suppliers & Products in China` | 首页含 `Join Free` ×2（免费供应商注册入口存在） |

## 打开失败 / 无证据剔除（宁缺勿编）
| 候选 | 现象 | 处置 |
|---|---|---|
| Europages（europages.co.uk / .com advertise 页） | curl 0 字节；ego-browser title/body 全空（反爬白屏） | 剔除，无证据不入矩阵 |
| wlw.com | curl 0 字节；ego-browser 全空 | 剔除 |
| Kompass（kompass.com/en） | curl 771B challenge；ego-browser title=`kompass.com` body 空 | 剔除 |
| CAMDI（www.camdi.org） | curl DNS/TLS 失败；ego-browser `隐私设置错误`（证书异常） | 剔除；如需协会背书另找可核验渠道 |
| Contract Pharma（contractpharma.com） | curl 与 ego-browser 均 Cloudflare 安全验证页 | 剔除 |
| MassDevice / DeviceTalks | curl 与 ego-browser 均 Cloudflare 验证页 | 剔除（播客候选改用 pharmaphorum / MDB / PharmaVoice） |
| Crunchbase（/organization/summed-medtech） | ego-browser DataDome `We must verify your session…` | 剔除；「Summed 是否已有档案」待 Alex 登录自查 |
| Bing Places | 重定向到本地化空壳页 | 剔除 |
| MedicalExpo 详情之外（报价页） | 展位模式属 VirtualExpo 订阅制，未取到价目页 | 状态记「付费-待拍板」，价格待询 |

## LinkedIn（ego-browser 实访，Alex 已登录态）
- 个人页 `linkedin.com/in/alex-chong-8a507a13/`：名片 `Alex Chong / COO / Changning District, Shanghai, China / Summed Tech / 中欧国际工商学院 / 500+ connections`；`Open to work · Everyone on LinkedIn / Shanghai | On-site · Hybrid`；About：`Alex Chong \| Business Development & Marketing Leader \| MedTech Solutions for Pharma \| Expanding Global Markets in Russia, Brazil, MEA & South Asia \| Co-Founder at Summed Medtech`＋`Let's connect. WeChat: 18616990383 \| WhatsApp: +60147235386`；最新动态（抓取时 7 分钟前）：`Pen injector OEM questions, answered with the numbers behind them: MOQ, US DMF 0…`（与官网口径一致）。Featured 区块本次抓取未渲染，无法确认是否存在。
- 公司页 `linkedin.com/company/summed-tech/about/`：`Summed Tech is a designing, developing and manufacturing company of high quality drug delivery system.`；`Website http://www.summed-medtech.com/`（http 非 https）；`Industry Medical Equipment Manufacturing`；`Company size 11-50 employees`；`Type Self Owned`；`26 followers · 1 associated member`；无地址字段、无产品名、无 specialties、无 Shanghai 字样。
- admin 权限：访问 `/company/summed-tech/admin/` 跳 `/company/unavailable/`，文案 `This LinkedIn Page isn't available. The page you're searching for no longer exists.` → **该账号无公司页管理员权限**，四类授权修正（官网链接等）无法代执行，全部转待 Alex。
