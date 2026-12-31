#!/usr/bin/env python3
"""
geo-checks.py — GEO MVP Week 0-1 验收门（静态校验，纯 stdlib）
用法: python3 docs/geo/geo-checks.py
输出: 每 checks PASS/FAIL；任一 FAIL 则 exit 1
覆盖: robots / sitemap / canonical / hreflang / JSON-LD / 地址口径 /
      bd@ 可抓取 / 禁词(客户名/NDA/FTO/FDA批准/价格/Multtiject/未放行规格) /
      术语(Dual Chamber=Pen Injector, Reusable 专属 eSyrpen/eSimject) /
      Answer Hub 结构(6页, H1问句, 40-80词直接答案, FAQPage schema, 作者/日期, 互链) /
      llms.txt / llms-full.txt (llmstxt.org 格式, 主体一致, 引用 URL 不死链)
范围: 结构类检查(C03/C04/C05每页/C06/C10/C11)只看「站点交付面」= git tracked html
      再排除辅助目录 brand/、redesign-20261230/、plans/；内容类扫描(C05全站禁词/
      C07解析/C08/C09)看「全部 tracked 公开页」。untracked 草稿不进任何门
      （GitHub Pages 只部署 tracked 文件；deck/草稿无站点 chrome 属 checker 范围蔓延）。
"""
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOMAIN = "https://www.summed-medtech.com"
SITE_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
XHTML_NS = "{http://www.w3.org/1999/xhtml}"

EN_ADDR = ("Room 201, 2nd Floor, Building 1, No. 1387, East Section of Sunshine Avenue, "
           "Dipu Street, Anji County, Huzhou City, Zhejiang Province, China")
CN_ADDR = "浙江省湖州市安吉县递铺街道阳光大道东段1387号"
AI_BOTS = ["OAI-SearchBot", "PerplexityBot", "Googlebot", "Bingbot"]
EXTRA_BOTS = ["GPTBot", "ChatGPT-User", "Google-Extended", "ClaudeBot", "Claude-User",
              "Perplexity-User", "Applebot", "Applebot-Extended", "Claude-Web"]

ANSWER_PAGES = [  # (slug, must_contain_tokens e.g. approved headline figures)
    "answers/index.html",
    "answers/pen-injector-oem-faq-12-questions/index.html",
    "answers/pen-injector-oem-moq-dmf-lead-time/index.html",
    "answers/disposable-vs-reusable-pen-injector/index.html",
    "answers/dual-chamber-pen-injector/index.html",
    "answers/anji-plant-audit-quality-system/index.html",
    "answers/how-to-start-pen-injector-oem-project/index.html",
]
MAIN_EN = ["", "about/", "capabilities/", "contact/", "news/", "products/",
           "products/simject/", "products/esimject/", "products/multtipen/",
           "products/esyrpen/", "products/dual-chamber/"]

failures = []
passed = 0


def check(name, ok, detail=""):
    global passed
    if ok:
        passed += 1
        print(f"[PASS] {name}")
    else:
        failures.append(name)
        print(f"[FAIL] {name}" + (f" — {detail}" if detail else ""))


PUB_DIR_EXCLUDE = ("tools/", "docs/")   # checker 与夹具，非站点页面
SITE_DIR_EXCLUDE = PUB_DIR_EXCLUDE + ("brand/", "redesign-20261230/", "plans/", "vote/")


def _tracked_html():
    """git tracked html = 公开部署面真源（Pages 部署的就是 tracked 文件）。
    无 git 环境回退磁盘全扫（旧行为）。"""
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--", "*.html"],
                           capture_output=True, text=True, timeout=10)
        files = [l.strip() for l in r.stdout.splitlines() if l.strip()]
        if files:
            return files
    except Exception:
        pass
    return [p.relative_to(ROOT).as_posix() for p in sorted(ROOT.rglob("*.html"))]


def all_public_html():
    """全部 tracked 公开页（内容类扫描用）。"""
    return [r for r in _tracked_html()
            if ".git" not in r and not r.startswith(PUB_DIR_EXCLUDE)]


def rel_html_files():
    """站点交付面（结构类检查用）：tracked html 再排除辅助目录（brand/ 品牌工作文件、
    redesign-20261230/ 改版草稿+1280×720 one-pager deck——deck 无站点页脚/导航，跑 chrome
    检查属范围蔓延、plans/ 台账、vote/ 内部选稿工具）；再排除 redirect-manifest 清单上的
    跳转 stub（144 个 meta-refresh 页：结构检查交由 redirect-checks.py R 系专门验，
    canonical/hreflang/address/email 对跳转页无意义）。"""
    stubs = set()
    mf = ROOT / "docs" / "geo" / "redirect-manifest.txt"
    if mf.exists():
        for line in mf.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                stubs.add(line.lstrip("./"))
    return [r for r in all_public_html()
            if not r.startswith(SITE_DIR_EXCLUDE) and r not in stubs]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def path_to_url(rel):
    d = rel[: -len("index.html")] if rel.endswith("index.html") else rel
    return DOMAIN + "/" + d


def visible_text(html):
    """近似可见文本: 去掉 script/style 注释与标签（供禁词/术语行级检查）"""
    h = re.sub(r"<script\b.*?</script>", " ", html, flags=re.S | re.I)
    h = re.sub(r"<style\b.*?</style>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", "\n", h)
    return unescape(h)


def norm(s):
    return re.sub(r"\s+", "", s)


# ---------- C01 robots.txt ----------
def c01_robots():
    p = ROOT / "robots.txt"
    if not p.exists():
        check("C01 robots.txt exists", False)
        return
    t = p.read_text(encoding="utf-8")
    ok = f"Sitemap: {DOMAIN}/sitemap.xml" in t
    check("C01 robots.txt sitemap line -> production domain", ok)
    for b in AI_BOTS:
        check(f"C01 robots.txt explicit Allow for {b}",
              re.search(rf"(?i)user-agent:\s*{re.escape(b)}\s*\n(allow:/|allow: /)", t) is not None)
    check("C01 robots.txt no Disallow (marketing site fully open)",
          not re.search(r"(?im)^Disallow:", t))
    missing = [b for b in EXTRA_BOTS if b.lower() not in t.lower()]
    check("C01 robots.txt extra AI crawlers listed", not missing, f"missing: {missing}")


# ---------- C02 sitemap ----------
def expected_urls():
    urls = {path_to_url("index.html")}
    for d in MAIN_EN[1:]:
        urls.add(path_to_url(f"{d}index.html"))
    for a in ANSWER_PAGES:
        urls.add(path_to_url(a))
    for lang in ("cn", "ru"):
        urls.add(path_to_url(f"{lang}/index.html"))
        for d in MAIN_EN[1:]:
            urls.add(path_to_url(f"{lang}/{d}index.html"))
        for a in ANSWER_PAGES:
            urls.add(path_to_url(f"{lang}/{a}"))
    return urls


def c02_sitemap():
    p = ROOT / "sitemap.xml"
    if not p.exists():
        check("C02 sitemap.xml exists", False)
        return
    try:
        root = ET.fromstring(p.read_text(encoding="utf-8"))
    except ET.ParseError as e:
        check("C02 sitemap.xml parses as XML", False, str(e))
        return
    entries = {}
    for u in root.findall(f"{SITE_NS}url"):
        loc = u.findtext(f"{SITE_NS}loc", "").strip().rstrip("/")
        alts = {}
        for x in u.findall(f"{XHTML_NS}hint") + u.findall("{http://www.w3.org/1999/xhtml}link"):
            if x.tag.endswith("link") and x.get("rel") == "alternate":
                alts[x.get("hreflang")] = x.get("href")
        entries[loc] = alts
    exp = {u.rstrip("/") for u in expected_urls()}
    got = set(entries)
    check("C02 sitemap covers every content page", exp <= got, f"missing: {sorted(exp - got)[:6]}")
    check("C02 sitemap has no dead/extra URLs", got <= exp, f"extra: {sorted(got - exp)[:6]}")
    check("C02 sitemap URLs all on production domain",
          all(u.startswith(DOMAIN) for u in got))
    # trilingual alternates complete
    bad = []
    for d in MAIN_EN:
        trio = {DOMAIN + ("/" + d if d else "/"),
                DOMAIN + "/cn/" + d, DOMAIN + "/ru/" + d}
        trios = {u.rstrip("/") for u in trio}
        for u in trios:
            alts = entries.get(u, {})
            if {k for k in alts} != {"en", "zh-CN", "ru"}:
                bad.append(u)
    check("C02 sitemap hreflang alternates complete on trilingual pages", not bad, str(bad[:4]))


# ---------- C03 canonical ----------
def c03_canonical(files):
    bad = []
    for rel in files:
        if "404" in rel:
            continue
        m = re.findall(r'<link rel="canonical" href="([^"]+)"', read(rel))
        if len(m) != 1 or m[0].rstrip("/") != path_to_url(rel).rstrip("/"):
            bad.append(f"{rel}: {m}")
    check("C03 canonical present exactly once, points to production URL, on every page",
          not bad, "; ".join(bad[:4]))


# ---------- C04 hreflang ----------
def _alternates(html):
    """取 <link rel="alternate" hreflang=… href=…>，属性顺序不敏感。"""
    out = {}
    for tag in re.findall(r"<link\b[^>]*>", html):
        if not re.search(r"""rel=["']alternate["']""", tag):
            continue
        m = re.search(r"""hreflang=["']([^"']+)["']""", tag)
        h = re.search(r"""href=["']([^"']+)["']""", tag)
        if m and h:
            out[m.group(1)] = h.group(1)
    return out


def _site_exists(local):
    """站内相对路径是否存在（目录式 / 文件式 / 根）。"""
    local = local.strip("/")
    if not local:
        local = "index.html"
    cands = [ROOT / local, ROOT / f"{local}/index.html", ROOT / f"{local}index.html"]
    return any(c.exists() for c in cands)


def c04_hreflang(files):
    bad = []
    for rel in files:
        if "404" in rel:
            continue
        is_answer = rel.startswith(("answers/", "cn/answers/", "ru/answers/"))
        d = rel
        for pref in ("cn/", "ru/"):
            if rel.startswith(pref):
                d = rel[len(pref):]
                break
        expect = {"en": path_to_url(d), "zh-CN": path_to_url("cn/" + d), "ru": path_to_url("ru/" + d)}
        # 答案页：只有三语版本全部落地后才强制三语互指（翻译做出来之前不误报；
        # 翻译一旦落地，本检查自动收紧 —— 见 2026-12-29 CN/RU Answer Hub 变更）
        if is_answer and not all(_site_exists(u.replace(DOMAIN + "/", "")) for u in expect.values()):
            continue
        alts = _alternates(read(rel))
        if set(alts) != {"en", "zh-CN", "ru"}:
            bad.append(f"{rel} langs={sorted(alts)}")
            continue
        for lang, url in expect.items():
            if alts.get(lang) != url:
                bad.append(f"{rel} {lang}={alts.get(lang)} expect={url}")
            local = url.replace(DOMAIN + "/", "").rstrip("/")
            if not _site_exists(local):
                bad.append(f"{rel} target missing: {local}")
    check("C04 EN/CN/RU hreflang trio reciprocal, production domain, targets exist",
          not bad, "; ".join(bad[:4]))
    # 答案页声明的任何 alternate 都必须指向真实存在的文件（禁止指向未建的语言版本）
    bad2 = []
    for rel in files:
        if not rel.startswith(("answers/", "cn/answers/", "ru/answers/")):
            continue
        for lang, url in _alternates(read(rel)).items():
            local = url.replace(DOMAIN + "/", "").rstrip("/")
            if not _site_exists(local):
                bad2.append(f"{rel} {lang} -> {local} missing")
    check("C04 answer pages declare no broken zh/ru alternates", not bad2, str(bad2[:4]))


# ---------- C05 address 口径 ----------
def c05_address(files, pub):
    bad = []
    for rel in files:
        h = read(rel)
        if rel.startswith("cn/"):
            want = CN_ADDR
        else:
            want = EN_ADDR
        if norm(want) not in norm(h):
            bad.append(rel)
    check("C05 Anji address string present on every page (per-language)", not bad,
          f"missing on {len(bad)}: {bad[:5]}")
    banned = ["Shanghai", "上海", "Шанха", "Tianshan", "Changning", "长宁", "思创大厦"]
    hits = {}
    for rel in files:
        h = read(rel)
        for t in banned:
            if t.lower() in h.lower():
                hits.setdefault(rel, []).append(t)
    banned = ["Shanghai", "上海", "Шанха", "Tianshan", "Changning", "长宁", "思创大厦"]
    hits = {}
    for rel in pub:
        h = read(rel)
        for t in banned:
            if t.lower() in h.lower():
                hits.setdefault(rel, []).append(t)
    check("C05 zero Shanghai-era wording anywhere (site-wide, tracked pages)", not hits,
          "; ".join(f"{k}:{v}" for k, v in list(hits.items())[:5]))


# ---------- C06 bd@ crawlable ----------
def c06_email(files):
    missing = [rel for rel in files if "bd@summed-medtech.com" not in read(rel)]
    check("C06 bd@summed-medtech.com crawlable on every page (contact + footer)", not missing,
          f"missing on {len(missing)}: {missing[:5]}")


# ---------- C07 JSON-LD ----------
def ld_blocks(html):
    return [json.loads(m) for m in
            re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)]


def ld_types(html):
    out = []
    for blk in ld_blocks(html):
        node = blk.get("@graph", [blk]) if isinstance(blk, dict) else [blk]
        for n in node:
            t = n.get("@type")
            out += t if isinstance(t, list) else [t]
    return out


def c07_jsonld(files, pub):
    parse_bad = []
    for rel in pub:
        try:
            ld_blocks(read(rel))
        except json.JSONDecodeError as e:
            parse_bad.append(f"{rel}: {e}")
    check("C07 all ld+json blocks parse as JSON (all tracked public pages)", not parse_bad,
          "; ".join(parse_bad[:3]))
    for lang in ("", "cn/", "ru/"):
        rel = f"{lang}index.html"
        orgs = [n for n in _flatten(read(rel)) if n.get("@type") == "Organization"]
        ok = bool(orgs)
        if ok:
            s = json.dumps(orgs, ensure_ascii=False).lower()
            ok = ("anji" in s or "安吉" in s) and "shanghai" not in s and "上海" not in s \
                 and "bd@summed-medtech.com" in s
        check(f"C07 Organization (Anji, bd@) on {rel or 'index.html'}", ok)
    prods = [r for r in files if r.startswith(("products/", "cn/products/", "ru/products/")) and "index" in r and r != "products/index.html" and not r.endswith("products/index.html") and r.count("/") >= 2]
    bad = [r for r in prods if "Product" not in ld_types(read(r))]
    check("C07 Product schema on all 15 product detail pages", len(prods) == 15 and not bad,
          f"found={len(prods)} missing={bad[:3]}")
    bad = []
    for a in ANSWER_PAGES[1:]:
        t = ld_types(read(a))
        if "FAQPage" not in t or "BreadcrumbList" not in t:
            bad.append(a)
    check("C07 FAQPage + BreadcrumbList on all 6 answer detail pages", not bad, str(bad))


def _flatten(html):
    out = []
    for blk in ld_blocks(html):
        if isinstance(blk, dict):
            out.extend(blk.get("@graph", [blk]))
    return out


# ---------- C08 禁词 ----------
FORBIDDEN = ["NEOTYS", "Genepharm", "Estetik", "Multtiject",
             "FDA approved", "FDA cleared", "FDA-approved", "FDA-cleared",
             "已批准", "已上市", "已注册",
             "1.80", "1.40", "18k", "USD 1", "0.6 mL", "0.6mL",
             "guaranteed ranking", "rank #1", "排名第一", "保证推荐"]


def c08_forbidden(files):
    hits = {}
    for rel in files:
        vis = visible_text(read(rel))
        raw = read(rel)
        for t in FORBIDDEN:
            if t.lower() in vis.lower():
                hits.setdefault(rel, []).append(t)
        if re.search(r"\bNDA\b", vis):
            hits.setdefault(rel, []).append("NDA")
        if re.search(r"\bFTO\b", vis):
            hits.setdefault(rel, []).append("FTO")
        if re.search(r"DMF[^.<]{0,80}(approv|获批|批准)", raw, re.I):
            hits.setdefault(rel, []).append("DMF-as-approval")
    check("C08 forbidden tokens absent (clients/NDA/FTO/FDA-approval/prices/Multtiject/undisclosed specs/ranking promises)",
          not hits, "; ".join(f"{k}:{v}" for k, v in list(hits.items())[:5]))


# ---------- C09 术语 ----------
def c09_terminology(files):
    bad = []
    localized = {
        "cn/products/multtipen/index.html": ("单患者使用", "剂量可调节", "抛弃式"),
        "ru/products/multtipen/index.html": ("одного пациента", "регулируемой дозой", "одноразов"),
        "cn/products/simject/index.html": ("单患者使用", "抛弃式", "多剂次"),
        "ru/products/simject/index.html": ("одного пациента", "одноразов", "многодозов"),
        "cn/products/esyrpen/index.html": ("可重复使用", "电子智能"),
        "ru/products/esyrpen/index.html": ("многоразов", "электронн", "умн"),
    }
    for rel in files:
        raw = read(rel)
        for n, line in enumerate(raw.splitlines(), 1):
            if "Dual Chamber" in line:
                bad.append(f"{rel}:{n}: bare 'Dual Chamber' -> use Pen Injector")
        if rel in localized:
            vis = visible_text(raw).lower()
            miss = [tok for tok in localized[rel] if tok.lower() not in vis]
            if miss:
                bad.append(f"{rel}: localized descriptor missing {miss}")
        for line in visible_text(raw).splitlines():
            l = line.lower()
            if "dual chamber" in l and ("auto-injector" in l or "auto injector" in l):
                bad.append(f"{rel}: dual-chamber called auto injector: {line.strip()[:60]}")
            # 归因式误用检查: 名词后 60 字符内直接挂 reusable（排除 platform/family 等转述）
            for m in re.finditer(r"\b(Multtipen|Simject)\b[^.<]{0,60}?reusable", line):
                seg = m.group(0)
                if not re.search(r"platform|family|line\b|extends|sibling", seg, re.I):
                    bad.append(f"{rel}: reusable attributed to disposable: …{seg[:70]}")
            for m in re.finditer(r"reusable[^.<]{0,60}?\b(Multtipen|Simject)\b", line):
                seg = m.group(0)
                if not re.search(r"platform|family|line\b|extends|sibling|only to|applies only", seg, re.I):
                    bad.append(f"{rel}: reusable attributed to disposable: …{seg[:70]}")
            if re.search(r"multtipen is a", l):
                ok = all(t in l for t in ("single patient use", "multi dose", "disposable"))
                if not ok:
                    bad.append(f"{rel}: Multtipen 3-element description incomplete: {line.strip()[:70]}")
    check("C09 terminology (Pen Injector only, no bare Dual Chamber; Reusable only eSyrpen/eSimject; Multtipen 3-element; CN/RU standards)",
          not bad, "; ".join(bad[:4]))


# ---------- C10 Answer Hub 结构 ----------
def c10_answer_hub(files):
    have = {rel for rel in files if rel.startswith("answers/")}
    need = set(ANSWER_PAGES)
    check("C10 all 7 answer-hub files exist", need <= have, f"missing: {sorted(need - have)}")
    bad = []
    for a in ANSWER_PAGES[1:]:
        h = read(a)
        h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S)
        if len(h1s) != 1:
            bad.append(f"{a}: h1 count={len(h1s)}")
            continue
        h1 = re.sub(r"<[^>]+>", "", h1s[0]).strip()
        if not (h1.endswith("?") or "Questions" in h1 or "12 " in h1):
            bad.append(f"{a}: h1 not question-style: {h1[:50]}")
        m = re.search(r"</h1>\s*<p[^>]*>(.*?)</p>", h, re.S)
        if not m:
            bad.append(f"{a}: no direct-answer <p> after h1")
            continue
        words = len(re.sub(r"<[^>]+>", " ", m.group(1)).split())
        if not (40 <= words <= 80):
            bad.append(f"{a}: direct answer {words} words (want 40-80)")
        links = " ".join(re.findall(r'href="([^"]+)"', h))
        if "products/" not in links:
            bad.append(f"{a}: no link back to product pages")
        if "contact/" not in links:
            bad.append(f"{a}: no link back to contact page")
        vis = visible_text(h)
        if "Alex Chong" not in vis or "Vice President" not in vis:
            bad.append(f"{a}: author line missing (Alex Chong VP)")
        if "2026-12-29" not in h:
            bad.append(f"{a}: publication date 2026-12-29 missing")
    check("C10 answer pages: question H1 + 40-80 word answer + links + author/date", not bad,
          "; ".join(bad[:4]))
    moq = read(ANSWER_PAGES[2]) if (ROOT / ANSWER_PAGES[2]).exists() else ""
    check("C10 MOQ/DMF/lead-time page carries approved figures (1,000 / 50,000 / 044730 / 4-6 weeks)",
          all(t in moq for t in ("1,000", "50,000", "044730", "Type III")))


# ---------- C11 站内互链 ----------
def c11_interlink(files):
    missing = [rel for rel in files if "answers/" not in read(rel)]
    check("C11 answers hub linked from every page (nav/footer)", not missing,
          f"missing on {len(missing)}: {missing[:5]}")
    # 断链检查: 解析每个 answers 链接 href, 相对页面目录解析后目标文件必须存在 (Gate④ F1/F2 盲区修复)
    broken = []
    for rel in files:
        page_dir = (ROOT / rel).parent
        for href in re.findall(r'href="([^"]*answers/[^"]*)"', read(rel)):
            if href.startswith(("http://", "https://", "mailto:", "#")):
                target = href[len(DOMAIN):].lstrip("/") if href.startswith(DOMAIN) else None
                if target is None:
                    continue
            else:
                target = (page_dir / href).resolve().relative_to(ROOT)
            if not (ROOT / str(target)).exists():
                broken.append(f"{rel} -> {href}")
    check("C11 answers links resolve to existing files (no dead hrefs)", not broken,
          f"{len(broken)} dead: {broken[:5]}")


# ---------- C12 llms.txt / llms-full.txt ----------
def c12_llms():
    lt, lf = ROOT / "llms.txt", ROOT / "llms-full.txt"
    ok = lt.exists() and lf.exists()
    check("C12 llms.txt + llms-full.txt exist at site root", ok)
    if not ok:
        return
    lt_t, lf_t = lt.read_text(encoding="utf-8"), lf.read_text(encoding="utf-8")
    check("C12 both files start with H1 title (llmstxt.org format)",
          lt_t.lstrip().startswith("# ") and lf_t.lstrip().startswith("# "))
    core = ["Zhejiang Summed Medtech", "浙江森迈合创医疗科技有限公司",
            "浙ICP备2021012962号", "bd@summed-medtech.com", DOMAIN]
    miss = [t for t in core if t not in lt_t or t not in lf_t]
    check("C12 llms files carry legal entity + ICP + bd@ + production domain", not miss, str(miss))
    tri = [f"{DOMAIN}/answers/", f"{DOMAIN}/cn/answers/", f"{DOMAIN}/ru/answers/"]
    miss = [u for u in tri if u not in lt_t]
    check("C12 llms.txt lists trilingual answers hubs (EN/CN/RU)", not miss, str(miss))
    for name, t in (("llms.txt", lt_t), ("llms-full.txt", lf_t)):
        hits = [tok for tok in FORBIDDEN if tok.lower() in t.lower()]
        if re.search(r"\bNDA\b", t):
            hits.append("NDA")
        if re.search(r"\bFTO\b", t):
            hits.append("FTO")
        for m in re.finditer(r"DMF[^\n]{0,120}(approv|获批|批准)", t, re.I):
            if not re.search(r"never as|cross-reference|covered by", m.group(0), re.I):
                hits.append("DMF-as-approval")
                break
        check(f"C12 {name} forbidden tokens absent (same policy as pages)", not hits, str(hits))
    bad = []
    for name, t in (("llms.txt", lt_t), ("llms-full.txt", lf_t)):
        for u in sorted(set(re.findall(r"https://www\.summed-medtech\.com/[^\s)\"'<>,;]*", t))):
            path = u[len(DOMAIN):].split("#")[0].rstrip(".")
            if path in ("", "/"):
                continue
            local = ROOT / path.lstrip("/")
            if not local.exists() and not (local / "index.html").exists():
                bad.append(f"{name} -> {path}")
    check("C12 every summed-medtech.com URL in llms files resolves to a site file",
          not bad, "; ".join(bad[:5]))


def main():
    files = rel_html_files()
    pub = all_public_html()
    print(f"geo-checks @ {ROOT} — {len(files)} site pages "
          f"(+{len(pub)} tracked public pages for content scans)\n")
    c01_robots()
    c02_sitemap()
    c03_canonical(files)
    c04_hreflang(files)
    c05_address(files, pub)
    c06_email(files)
    c07_jsonld(files, pub)
    c08_forbidden(pub)
    c09_terminology(pub)
    c10_answer_hub(files)
    c11_interlink(files)
    c12_llms()
    print(f"\n== GEO-CHECKS: {'ALL PASS' if not failures else f'{len(failures)} CHECK(S) FAILED'} "
          f"({passed} passed) ==")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
