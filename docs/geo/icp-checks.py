#!/usr/bin/env python3
"""ICP / 主体消歧断言（2026-12-29）

覆盖：
  T00 站点 html 文件清单非空
  T01 全站无假备案号占位符
  T02 每个有 footer-legal 的页面都挂了真实 ICP 链接
  T03 ICP 链接与号码格式正确
  T04 EN/RU 页脚含法律主体全称
  T05 台湾 token 只准出现在合法 Taiwan branch 声明里（旧站残留仍零容忍）
  T06 全站无 Shanghai 公司地址表述
  T07 CN 页脚保留中文版权行
  T11 分支声明必须在浙江主法律主体之后（禁止台湾抢第一顺位）
  T12 页脚法律主体块内：主体全称在台湾 token 之前
  T13 Organization 主 address 不得是台湾（addressCountry 必须 CN）
  T14 subOrganization 分支块合法（name + TW address + parentOrganization→浙江主体，法定名称仍在）
  T15 三语 Contact 页都有台湾分支声明且浙江在前
  T16 台湾/桃园不得被写成 HQ/总部/головной офис
  T17 分支声明已落地（页数 > 0 且 JSON-LD subOrganization > 0）

用法： python3 docs/geo/icp-checks.py   （退出码 0 = 全过）
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

ICP_NO = "浙ICP备2021012962号"
ICP_LINK = "https://beian.miit.gov.cn/"
LEGAL_EN = "Zhejiang Summed Medtech Co., Ltd."
LEGAL_CN = "浙江森迈合创医疗科技有限公司"
STALE_CN_VARIANTS = ["浙江森迈医疗科技有限公司", "浙江森迈合创医疗有限公司"]
PLACEHOLDER = "浙ICP备XXXXXXXX"
TAIWAN_TOKENS = ["Taoyuan", "Taiwan", "summed-tech.com.tw", "台湾", "桃園", "桃园"]
# 2026-12-31（Chief item 73，Alex 拍板：桃园 = 自营分支）：T05 口径由「全站零台湾 token」
# 改为「台湾 token 只准出现在合法分支声明里」。旧站污染写法仍零容忍，与分支声明分开判。
BRANCH_ANCHORS = ["Taiwan branch", "台湾分公司", "Тайване"]
TAIWAN_LEGACY_BAD = ["summed-tech.com.tw", "桃園", "info@summed", "Yiwen First St", "No.86-2"]
# "головная организация"=母公司（合法），故 RU 只禁 "головной офис"。
HQ_TOKENS = ["HQ", "headquarters", "总部", "головной офис"]
LEGAL_NAMES = [LEGAL_EN, LEGAL_CN]
# 页脚主体块：class 里带 footer-legal 即可（允许 footer-legal--answers 等修饰 class）。
# 2026-12-29：原实现用精确串 'class="footer-legal"'，CN/RU Answer Hub 的
# 'class="footer-legal footer-legal--answers"' 全部静默漏检 → 21 个新页的
# ICP 锚点 / 主体名 / 版权行一个都不验。改为正则匹配 class 列表。
FOOTER_MARK_RE = re.compile(r'class="[^"]*\bfooter-legal\b[^"]*"')
# 2026-12-31 item 73：分支声明 span 标记（逐页落地检查用）
# 浙江总部地址关键片段：contact 页正文先给 HQ 地址、再给台湾分支，该形态合法
HQ_ADDR_TOKENS = ["Anji County", "安吉县", "Аньцзи", "Zhejiang Province, China", "浙江省湖州市"]
BRANCH_MARK_RE = re.compile(r'class="[^"]*\bfooter-branch\b[^"]*"')
# 上海时期表述：站点级禁词（与 geo-checks C05 同口径）。
# 2026-12-29：原实现只在 ±120 字符内出现 Changning/Tianshan 时才判红，
# 裸写 "Our Shanghai base" 逃逸 → 改为命中任一 token 即判红。
SHANGHAI_TOKENS = ["Shanghai", "上海", "Шанха", "Changning", "Tianshan",
                   "长宁", "思创大厦", "台北", "台北市"]


results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def html_files():
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("docs/", "plans/", "tools/")):
            continue
        out.append((rel, p))
    return out


def read(p):
    return p.read_text(encoding="utf-8", errors="replace")


def is_404_page(rel):
    """真正的 404 页面。

    不能用 `'404' in rel` —— newsinfo/11440447.html 这类旧新闻 ID 里含 '404'
    但它是跳转 stub，不是 404 页。只认 basename 恰为 404.html。
    """
    return rel.rsplit("/", 1)[-1] == "404.html"


def ld_nodes(html):
    """解析所有 ld+json 块，返回节点列表（递归展开 @graph）。"""
    out = []
    for m in re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S):
        try:
            blk = json.loads(m)
        except json.JSONDecodeError:
            continue
        out.extend(blk.get("@graph", [blk]) if isinstance(blk, dict) else [blk])
    return out


def visible_only(html):
    """近似可见文本：去掉 script/style/注释/标签（顺序类断言只该看这一层）。"""
    h = re.sub(r"<script\b.*?</script>", " ", html, flags=re.S | re.I)
    h = re.sub(r"<style\b.*?</style>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    return re.sub(r"<[^>]+>", " ", h)


def _walk(node):
    """深度优先遍历 JSON-LD 节点树（含嵌套的 brand 等对象）。"""
    if isinstance(node, dict):
        yield node
        for v in node.values():
            for x in _walk(v):
                yield x
    elif isinstance(node, list):
        for v in node:
            for x in _walk(v):
                yield x


def stub_paths():
    """redirect stub 清单（redirect-manifest.txt 是唯一真源，144 行）。
    stub 是 0s 跳转页，不该背 Organization 实体块；页脚法律主体全称已由
    redirect-gen.py 模板保证（T02/T03c 全站口径覆盖到它们）。"""
    mf = ROOT / "docs" / "geo" / "redirect-manifest.txt"
    if not mf.exists():
        return set()
    out = set()
    for line in mf.read_text(encoding="utf-8").splitlines():
        rel = line.strip().lstrip("./")
        if not rel:
            continue
        out.add(rel + "index.html" if rel.endswith("/") else rel)
    return out


def main():
    files = html_files()
    check("T00 文件清单非空", len(files) > 0, "{} 个 html".format(len(files)))

    # T01 占位符清零
    bad = [rel for rel, p in files if PLACEHOLDER in read(p)]
    check("T01 无假备案号占位符", not bad, "残留: {}".format(bad[:5]))

    # T02 / T03 页脚 ICP
    missing, wrong, n_footer, multi_anchor = [], [], 0, []
    icp_re = re.compile(
        r'<a[^>]+href="' + re.escape(ICP_LINK) + r'"[^>]*>\s*' + re.escape(ICP_NO)
    )
    for rel, p in files:
        t = read(p)
        if not FOOTER_MARK_RE.search(t):
            continue
        n_footer += 1
        if ICP_LINK not in t or ICP_NO not in t:
            missing.append(rel)
        elif not icp_re.search(t):
            wrong.append(rel)
        if t.count(ICP_LINK) != 1:
            multi_anchor.append("{}:{} 处 ICP 锚点".format(rel, t.count(ICP_LINK)))
    check("T02 每个 footer-legal 都有 ICP 链接", not missing, "缺: {}".format(missing[:5]))
    check("T03 ICP 链接与号码格式正确", not wrong, "格式错: {}".format(wrong[:5]))
    # T03b 不写死页数：任何新增页都会合法地推高计数，写死等于给后来人埋雷。
    # 改为断言「每个 footer-legal 页恰有 1 个 ICP 锚点」+「全站 ICP 锚点数 == footer-legal 页数」。
    check("T03b 每个 footer-legal 页恰有 1 个 ICP 锚点", not multi_anchor,
          "异常: {}".format(multi_anchor[:4]))
    n_anchor_total = sum(read(p).count(ICP_LINK) for _rel, p in files)
    check("T03c 全站 ICP 锚点总数 == footer-legal 页数（无游离锚点）",
          n_anchor_total == n_footer,
          "锚点 {} vs 页脚页数 {}".format(n_anchor_total, n_footer))

    # T04 EN/RU 法律主体全称
    no_legal = []
    for rel, p in files:
        t = read(p)
        if not FOOTER_MARK_RE.search(t) or rel.startswith("cn/"):
            continue
        if LEGAL_EN not in t:
            no_legal.append(rel)
    check("T04 EN/RU 页脚含法律主体全称", not no_legal, "缺: {}".format(no_legal[:5]))

    # T05 台湾口径：token 只准出现在分支声明语境；旧站残留写法零容忍
    # 2026-12-31 复审修订：原实现「没有台湾 token 就 continue」→ 功能整个缺失时
    # 零命中零判红，空跑即通过（vacuous PASS）。改为：凡有 footer-legal 的页，
    # 必须同时具备「台湾 token + 分支锚点」，缺一即判红；并与页脚页数对账。
    footer_pages = [rel for rel, p in files if FOOTER_MARK_RE.search(read(p))]
    tw, legacy, branch_pages = [], [], 0
    for rel, p in files:
        t = read(p)
        bad = [k for k in TAIWAN_LEGACY_BAD if k in t]
        if bad:
            legacy.append("{}:{}".format(rel, bad))
        has_tw = any(k in t for k in TAIWAN_TOKENS)
        has_anchor = any(a in t for a in BRANCH_ANCHORS)
        if has_tw and has_anchor:
            branch_pages += 1
        if FOOTER_MARK_RE.search(t):
            if not has_tw:
                tw.append("{}: 页脚页无台湾 token（分支声明缺失）".format(rel))
            elif not has_anchor:
                tw.append("{}: 页脚页有台湾 token 但无分支声明".format(rel))
        elif has_tw and not has_anchor:
            tw.append("{}: 无页脚页出现台湾 token 且无分支声明".format(rel))
    check("T05 台湾 token 只出现在 Taiwan branch 声明里（旧站残留必须为 0，分支页数对账）",
          not tw and not legacy and branch_pages == len(footer_pages) and branch_pages > 0,
          "异常: {} 旧站残留: {} 分支页 {}/{} 页脚页".format(
              tw[:4], legacy[:4], branch_pages, len(footer_pages)))

    # T06 上海时期表述：站点级禁词，命中任一 token 即判红（不再依赖邻近词）
    sh = []
    for rel, p in files:
        t = read(p)
        hits = [k for k in SHANGHAI_TOKENS if k.lower() in t.lower()]
        if hits:
            sh.append("{}:{}".format(rel, hits))
    check("T06 全站无 Shanghai/上海时期表述（站点级禁词）", not sh, "残留: {}".format(sh[:5]))

    # T07 CN 版权行
    cn_bad = []
    for rel, p in files:
        if not rel.startswith("cn/"):
            continue
        t = read(p)
        if FOOTER_MARK_RE.search(t) and LEGAL_CN not in t:
            cn_bad.append(rel)
    check("T07 CN 页脚保留中文版权行", not cn_bad, "缺: {}".format(cn_bad[:5]))

    # T08 中文法律主体名全站唯一（不留漏「合创」/漏「科技」的变体）
    stale = []
    for rel, p in files:
        t = read(p)
        hits = [k for k in STALE_CN_VARIANTS if k in t]
        if hits:
            stale.append("{}:{}".format(rel, hits))
    check("T08 无错误中文主体名变体", not stale, "残留: {}".format(stale[:5]))

    # T09 Organization JSON-LD 带 legalName（AI 实体锚点）
    org_no_legal, n_org = [], 0
    brand_with_legal = []
    for rel, p in files:
        t = read(p)
        # 用真 JSON 解析，不用正则窗口 —— 正则会跨节点串味
        # （例如 Product.brand 的 Brand 节点后面 600 字符内出现 Organization 的 legalName，
        #   就会把 Brand 误判成「带了 legalName」）。
        for node in ld_nodes(t):
            ty = node.get("@type")
            tys = ty if isinstance(ty, list) else [ty]
            if "Organization" in tys:
                n_org += 1
                if "legalName" not in node:
                    org_no_legal.append(rel)
            if "Brand" in tys and "legalName" in node:
                brand_with_legal.append(rel)
    check("T09 Organization JSON-LD 均带 legalName", not org_no_legal,
          "缺: {}".format(sorted(set(org_no_legal))[:5]))
    # T09b 不写死块数（加页会合法推高计数）。改为断言「存在 Organization 块」，
    # 并加一条反向断言：Brand 块不得带 legalName（schema.org 的 Brand 没有 legalName 属性）。
    check("T09b 存在 Organization 块且 Brand 块不带 legalName",
          n_org > 0 and not brand_with_legal,
          "org={} brand误带={}".format(n_org, sorted(set(brand_with_legal))[:4]))
    # T09c 每个可索引内容页（非 stub 非 404）都必须有 Organization 实体锚点。
    # 嵌在 Product.manufacturer 里的也算（老产品页的既有写法）。
    # AI 引擎从任意 URL 落地都要能把这一页绑回法律主体 —— 这是 GEO 的基本盘。
    stubs = stub_paths()
    no_anchor = []
    for rel, p in files:
        if rel in stubs or is_404_page(rel):
            continue
        t = read(p)
        found = False
        for node in ld_nodes(t):
            for x in _walk(node):
                ty = x.get("@type")
                tys = ty if isinstance(ty, list) else [ty]
                if "Organization" in tys:
                    found = True
                    break
            if found:
                break
        if not found:
            no_anchor.append(rel)
    check("T09c 每个可索引内容页都有 Organization 实体锚点", not no_anchor,
          "缺: {}".format(sorted(no_anchor)[:6]))

    # T10 canonical 规范：无双斜杠、无 github.io 残留、指向生产域
    canon_bad = []
    n_canon = 0
    for rel, p in files:
        t = read(p)
        for m in re.finditer(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', t):
            n_canon += 1
            u = m.group(1)
            if "//" in u[len("https://"):]:
                canon_bad.append("{}:双斜杠 {}".format(rel, u))
            elif "github.io" in u:
                canon_bad.append("{}:github.io {}".format(rel, u))
            elif not u.startswith("https://www.summed-medtech.com"):
                canon_bad.append("{}:非生产域 {}".format(rel, u))
    check("T10 canonical 规范（无双斜杠/无 github.io/指向生产域）", not canon_bad,
          "异常: {}".format(canon_bad[:5]))
    check("T10b canonical 数量 > 0", n_canon > 0, "实际 {}".format(n_canon))
    # T10c 404 页也必须有 canonical 且指向生产域 404 路径。
    # 旧实现：geo-checks C03 显式跳过 404、T10b 只查总数 → 404 页对两道门都是隐形，
    # 既可以没有 canonical，也可以挂非生产域。这里补上。
    bad404 = []
    for rel, p in files:
        if not is_404_page(rel):
            continue
        t = read(p)
        cs = re.findall(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', t)
        if len(cs) != 1:
            bad404.append("{}: canonical 数={}".format(rel, len(cs)))
        elif not cs[0].startswith("https://www.summed-medtech.com"):
            bad404.append("{}: 非生产域 {}".format(rel, cs[0]))
    check("T10c 404 页有 canonical 且指向生产域", not bad404, "异常: {}".format(bad404[:4]))
    # T10d 404 页必须 noindex（否则软 404 会被索引）
    bad404i = []
    for rel, p in files:
        if not is_404_page(rel):
            continue
        if "noindex" not in read(p):
            bad404i.append(rel)
    check("T10d 404 页带 robots noindex", not bad404i, "缺: {}".format(bad404i[:4]))

    # ---------- 2026-12-31 item 73：Taiwan branch 进法律主体口径 ----------
    # 铁律：主法律主体永远是浙江；台湾只能以「分支」出现，且必须排在浙江之后。
    #
    # 顺序判定口径（2026-12-31 复审修订）：
    #   原实现取 min(find())，问的是「各 token 各自最早出现在哪」，答不了
    #   「浙江是否严格排在所有台湾出现之前」——分支 span 里合法引用了浙江全称时
    #   会误判为「浙江在前」（假过），且对第二次出现的「Taiwan HQ」完全失明。
    #   改为：last_legal_pos = 浙江最后一次出现；first_tw_pos = 台湾最早一次出现；
    #   要求 last_legal_pos < first_tw_pos（严格领先，任何台湾出现都不得越过浙江）。
    def first_legal_pos(s):
        pos = [s.find(n) for n in LEGAL_NAMES if n in s]
        return min(pos) if pos else -1

    def first_tw_pos(s):
        pos = []
        for k in TAIWAN_TOKENS:
            i = s.find(k)
            if i >= 0:
                pos.append(i)
        return min(pos) if pos else -1

    def order_ok(s):
        """浙江全称的首次出现必须早于台湾 token 的首次出现。

        注意这里是「首次 vs 首次」，不是「末次 vs 首次」：页脚分支声明本身会
        在台湾之后合法地再提一次浙江（"… parent: Zhejiang Summed Medtech Co.,
        Ltd."），用末次位置比会让正确文案假红。要抓的是「台湾被排到了主体前」。
        """
        ft = first_tw_pos(s)
        if ft < 0:
            return True, ""
        # 浙江的「前导证据」有两种合法形态，取最早者：
        #   ① 主法律主体全称（页脚版权行 / 分支句的 parent）
        #   ② 浙江总部地址（contact 页正文里先给安吉 HQ 地址，再给台湾分支；
        #      此时全称出现在分支句内、位置在台湾之后，属正常排版）
        fl = first_legal_pos(s)
        fh = -1
        for a in HQ_ADDR_TOKENS:
            i = s.find(a)
            if i >= 0 and (fh < 0 or i < fh):
                fh = i
        cands = [x for x in (fl, fh) if x >= 0]
        if not cands:
            return False, "有台湾 token 但无主体全称/浙江总部地址"
        if min(cands) > ft:
            return False, "台湾出现在主体全称与浙江总部地址之前"
        return True, ""

    # T11 可见文本顺序：浙江主体必须出现在台湾 token 之前
    # 2026-12-31 复审修订：原实现扫整篇原文，JSON-LD 的 subOrganization.name
    # （"Summed Medtech Taiwan branch"）会排在 legalName 之前，造成结构性假红。
    # 顺序是「给人看的排位」，只能在可见文本里判；JSON-LD 的顺序由 T13/T14 管。
    order_bad = []
    for rel, p in files:
        t = read(p)
        if not any(a in t for a in BRANCH_ANCHORS):
            continue
        vis = visible_only(t)
        ok, why = order_ok(vis)
        if not ok:
            order_bad.append("{}: {}".format(rel, why))
    check("T11 分支声明排在浙江主法律主体之后", not order_bad,
          "异常: {}".format(order_bad[:4]))

    # T12 页脚法律主体块：#XXX 每页必须自带分支声明；主体全称严格在台湾之前；
    #     且分支句不得把台湾说成独立公司/自主主体（复审 D3）
    BRANCH_NEG_BAD = ["independent", "not affiliated", "unrelated", "partner of its own",
                      "独立法人", "无关", "不属于", "合作伙伴",
                      "независимая", "не связан", "партнёр"]
    foot_bad = []
    for rel, p in files:
        t = read(p)
        for m in FOOTER_MARK_RE.finditer(t):
            end = t.find("</div>", m.end())
            blk = t[m.start():end if end > 0 else len(t) + 1]
            # 每个 footer-legal 页都必须自带分支声明；只有 JSON-LD/其他区块里有声明、
            # 页脚却没有 = 漏打（回归），必须判红。
            if not any(a in blk for a in BRANCH_ANCHORS):
                foot_bad.append("{}: 页脚无分支声明".format(rel))
                continue
            low = blk.lower()
            neg = [n for n in BRANCH_NEG_BAD if n.lower() in low]
            if neg:
                foot_bad.append("{}: 分支句含否定从属词 {}".format(rel, neg))
                continue
            ok, why = order_ok(blk)
            if not ok:
                foot_bad.append("{}: {}".format(rel, why))
    check("T12 页脚法律主体块内主体全称在台湾之前", not foot_bad,
          "异常: {}".format(sorted(set(foot_bad))[:4]))

    # T13/T14 Organization JSON-LD：主地址不得是台湾；子机构必须 TW 且挂回浙江主体
    addr_bad, sub_bad, n_sub = [], [], 0
    for rel, p in files:
        for node in ld_nodes(read(p)):
            # 只判「顶层」Organization：subOrganization / parentOrganization 里的分支节点
            # 自己就是 TW 地址（T14 单独验），不能被当主地址判红。
            nested = set()
            for x in _walk(node):
                for key in ("subOrganization", "parentOrganization"):
                    v = x.get(key)
                    for s in (v if isinstance(v, list) else [v]):
                        if isinstance(s, dict):
                            nested.add(id(s))
            for x in _walk(node):
                ty = x.get("@type")
                tys = ty if isinstance(ty, list) else [ty]
                if "Organization" not in tys or id(x) in nested:
                    continue
                if not isinstance(x.get("address"), dict) and "legalName" not in x:
                    continue  # 纯引用节点（无地址、无法定名称），不是实体块
                addr = x.get("address") if isinstance(x.get("address"), dict) else {}
                if addr.get("addressCountry") != "CN":
                    addr_bad.append("{}: 主地址 country={}".format(rel, addr.get("addressCountry")))
                elif any(k in json.dumps(addr, ensure_ascii=False) for k in TAIWAN_TOKENS):
                    addr_bad.append("{}: 主地址含台湾".format(rel))
                subs = x.get("subOrganization")
                if not subs:
                    continue
                n_sub += len(subs) if isinstance(subs, list) else 1
                for s in (subs if isinstance(subs, list) else [subs]):
                    sad = s.get("address") if isinstance(s.get("address"), dict) else {}
                    sblob = json.dumps(s, ensure_ascii=False)
                    parent = json.dumps(s.get("parentOrganization") or {}, ensure_ascii=False)
                    if not s.get("name") or sad.get("addressCountry") != "TW" \
                       or not any(k in sblob for k in TAIWAN_TOKENS):
                        sub_bad.append("{}: 子机构 name/TW address 不全".format(rel))
                    elif not any(n in parent for n in LEGAL_NAMES):
                        sub_bad.append("{}: parentOrganization 未指向浙江主体".format(rel))
                    if "legalName" not in x:
                        sub_bad.append("{}: 带子机构的 Organization 丢了 legalName".format(rel))
    check("T13 Organization 主 address 不是台湾（addressCountry=CN）", not addr_bad,
          "异常: {}".format(addr_bad[:4]))
    check("T14 subOrganization 分支合法（name+TW+parent→浙江主体）", not sub_bad,
          "异常: {}".format(sub_bad[:4]))

    # T15 三语 Contact 页必须有分支声明，且浙江在前
    contact_bad = []
    for rel in ("contact/index.html", "cn/contact/index.html", "ru/contact/index.html"):
        p = ROOT / rel
        if not p.exists():
            contact_bad.append("{}: 缺文件".format(rel))
            continue
        t = read(p)
        if not any(a in t for a in BRANCH_ANCHORS):
            contact_bad.append("{}: 无分支声明".format(rel))
        elif first_legal_pos(t) > first_tw_pos(t):
            contact_bad.append("{}: 台湾先于主体".format(rel))
    check("T15 三语 Contact 页有台湾分支声明且浙江在前", not contact_bad,
          "异常: {}".format(contact_bad[:4]))

    # T16 台湾不得被写成 HQ / 总部（前后 40 字符窗口）
    # 2026-12-31 复审修订：原实现把否定短语整段抹成空格再扫窗口，抹掉的 30 字符
    # 会把窗口里真正的违规词一起吞掉 →「…is not the registered head office of X
    # **but Taiwan headquarters**」可以假过。改为不抹任何文本：命中 HQ 词时，
    # 只在同一子句（按标点切）内往前找否定词，找得到才算「正当否定」，否则判红。
    # 否定词按「词」列，不要求与 HQ 词连写（子句切分会把 "не" 与 "головной" 分开）
    NEG_HQ = ["not the registered", "not a ", "not ", "не ", "非注册", "不是", "并非", "не является"]
    CLAUSE_SEP = r"[,.;。；，、—–|:：\n]"
    hq_bad = []
    for rel, p in files:
        low = read(p).lower()
        for k in TAIWAN_TOKENS:
            for m in re.finditer(re.escape(k.lower()), low):
                for h in HQ_TOKENS:
                    # 窗口以 TW token 为中心 ±40，但 HQ 词可能贴着窗口边缘、否定
                    # 词又在其前一句 → 回看必须越过窗口边界，取到上一个子句分隔为止。
                    lo = max(0, m.start() - 40)
                    hi = m.end() + 40
                    for hm in re.finditer(re.escape(h.lower()), low[lo:hi]):
                        # 否定可以出现在 HQ 词之前（"not the head office"）或之后
                        # （"... филиал, не головной офис" 里 HQ 词先被否定词跟着），
                        # 两侧都看，但都只在同一子句内。
                        seg = low[lo:hi]
                        before = seg[:hm.start()]
                        after = seg[hm.end():]
                        clause_b = re.split(CLAUSE_SEP, before)[-1]
                        clause_a = re.split(CLAUSE_SEP, after)[0]
                        if any(n.lower() in clause_b or n.lower() in clause_a for n in NEG_HQ):
                            continue
                        hq_bad.append("{}: {} 邻近 HQ 词 {}（同子句无否定）".format(rel, k, h))
    check("T16 台湾/桃园不得被写成 HQ/总部", not hq_bad, "异常: {}".format(hq_bad[:4]))

    # T17 落地证明（逐页，不是全局求和）
    # 2026-12-31 复审修订：原实现只验「全站总数 > 0」，删掉 197/198 页仍 PASS。
    # 改为：每个 footer-legal 页都必须自带 footer-branch span，且其 Organization
    # 必须带 subOrganization —— 单页漏打即红。
    miss_span, miss_sub = [], []
    for rel, p in files:
        t = read(p)
        if not FOOTER_MARK_RE.search(t):
            continue
        if BRANCH_MARK_RE.search(t) is None:
            miss_span.append(rel)
        orgs = []
        for node in ld_nodes(t):
            for x in _walk(node):
                if not isinstance(x, dict):
                    continue
                ty = x.get("@type")
                if "Organization" in (ty if isinstance(ty, list) else [ty]):
                    orgs.append(x)
        # 404 / redirect stub 不强求 JSON-LD（T09c 同口径：stub 不背实体块）
        if orgs and not any(x.get("subOrganization") for x in orgs):
            miss_sub.append(rel)
    check("T17 台湾分支声明逐页已落地（每页 footer-branch + subOrganization）",
          not miss_span and not miss_sub and n_sub > 0,
          "缺 footer-branch: {} 缺 subOrganization: {} 总计 {}".format(
              miss_span[:4], miss_sub[:4], n_sub))

    failed = [r for r in results if not r[1]]
    for name, ok, detail in results:
        print("[{}] {}".format("PASS" if ok else "FAIL", name) + ("" if ok else " — " + detail))
    print()
    print("== ICP-CHECKS: {} ({} passed) ==".format(
        "ALL PASS" if not failed else "{} FAILED".format(len(failed)),
        len(results) - len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
