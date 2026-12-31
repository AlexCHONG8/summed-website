#!/usr/bin/env python3
"""ICP / 主体消歧断言（2026-12-29）

覆盖：
  T00 站点 html 文件清单非空
  T01 全站无假备案号占位符
  T02 每个有 footer-legal 的页面都挂了真实 ICP 链接
  T03 ICP 链接与号码格式正确
  T04 EN/RU 页脚含法律主体全称
  T05 全站无台湾地址/域名残留
  T06 全站无 Shanghai 公司地址表述
  T07 CN 页脚保留中文版权行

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
# 页脚主体块：class 里带 footer-legal 即可（允许 footer-legal--answers 等修饰 class）。
# 2026-12-29：原实现用精确串 'class="footer-legal"'，CN/RU Answer Hub 的
# 'class="footer-legal footer-legal--answers"' 全部静默漏检 → 21 个新页的
# ICP 锚点 / 主体名 / 版权行一个都不验。改为正则匹配 class 列表。
FOOTER_MARK_RE = re.compile(r'class="[^"]*\bfooter-legal\b[^"]*"')
# 上海时期表述：站点级禁词（与 geo-checks C05 同口径）。
# 2026-12-29：原实现只在 ±120 字符内出现 Changning/Tianshan 时才判红，
# 裸写 "Our Shanghai base" 逃逸 → 改为命中任一 token 即判红。
SHANGHAI_TOKENS = ["Shanghai", "上海", "Шанха", "Changning", "Tianshan",
                   "长宁", "思创大厦", "台北", "台北市"]


results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def html_files():
    """2026-12-31: 改为 git tracked 公开页（与 geo-checks all_public_html 同口径）。
    旧 rglob 全盘扫会把 untracked 草稿（brand/ 品牌稿、redesign-20261230/ 改版草稿、
    无 footer 的 deck）当站点页验 footer/ICP/主体 → 5 个假 FAIL。Pages 只部署 tracked
    文件，交付面以 git 为真源；无 git 环境回退磁盘全扫（旧口径）。"""
    import subprocess
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--", "*.html"],
                           capture_output=True, text=True, timeout=10)
        tracked = [l.strip() for l in r.stdout.splitlines() if l.strip()]
        if tracked:
            # brand/（untracked 品牌稿，双保险）、redesign-20261230/（改版草稿+one-pager
            # deck：slide 无站点 chrome，非交付页）、vote/（内部选稿工具）——
            # 与 geo-checks SITE_DIR_EXCLUDE 同口径。
            return [(rel, ROOT / rel) for rel in tracked
                    if not rel.startswith(("docs/", "tools/", "brand/",
                                           "redesign-20261230/", "vote/"))
                    and ".git" not in rel]
    except Exception:
        pass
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

    # T05 台湾残留
    tw = []
    for rel, p in files:
        t = read(p)
        hits = [k for k in TAIWAN_TOKENS if k in t]
        if hits:
            tw.append("{}:{}".format(rel, hits))
    check("T05 全站无台湾地址/域名残留", not tw, "残留: {}".format(tw[:5]))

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
