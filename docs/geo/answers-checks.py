#!/usr/bin/env python3
"""answers-checks.py — Answer Hub CN/RU (Week2) 验收门（静态校验，纯 stdlib）

任务: task_dbb4d6f21333 · 计划: plans/2026-12-29-answers-cnru.md
用法: python3 docs/geo/answers-checks.py   （退出码 0 = 全过）

断言（对应派单验收门 2）:
  A1  21 页存在（14 新页 + 7 EN 页）
  A2  21 页每页恰 3 条 hreflang（en/zh-CN/ru）且指向真实存在的文件
  A3  每页 canonical 恰 1 条、无双斜杠、指向生产域、slug 与目录一致
  A4  内容页有 FAQPage JSON-LD（hub 页除外），Question 数与 EN 对应页一致 + BreadcrumbList
  A5  CN/RU 页 JSON-LD 带 inLanguage（zh-CN / ru）
  A6  每页有 ICP 链接 + 正确法律主体名（CN=浙江森迈合创医疗科技有限公司，EN/RU=Zhejiang Summed Medtech Co., Ltd.）
  A7  全站禁词: 上海总部/Shanghai-based/错体中文名；台湾 token（Taiwan/Taoyuan/summed-tech.com.tw/
      台湾/桃园）只准出现在合法 Taiwan branch 声明里（2026-12-31 item 73），旧站残留写法零容忍；
      21 页另禁 上海/Shanghai 任何写法
  A8  Reusable/可重复使用/многоразов 只归 eSyrpen/eSimject（行级归因启发式，照 geo-checks C09 扩展）
  A9  CN/RU 新页内链不指向 EN 页（唯一豁免: lang-switch 的 EN 按钮指向本页 EN 对应页）；目标文件必须存在
  A10 结构对齐 EN: H1 恰 1 且问句 / H2 数=EN / 表格行数=EN / 作者行 / 日期 2026-12-29 / 产品页+联系页内链
  A11 直接答案长度: CN 60-120 字，RU 40-60 词
  A12 关键数字逐页对照 EN（1,000/50,000/044730/Type III/8 N/0.75/0.5 等，按语言书写约定）
  A13 hub 页列全 6 个内容页入口
  A14 CN/RU 页 lang-switch 三语按钮互通且目标存在
  A16 全站禁挂旧名（item 63，Alex 12-20 定；复审后由 A15 改号去重）：双腔产品商品名=eSimDuo，
      "eSyrpen Dual" / "eSyrpen 双腔" / "eSyrpen двухкамерн" 全站 *.html 0 命中
      （大小写不敏感，口径同 grep -rni；eSyrpen 单独出现仅限可重复使用平台语境）
"""
import json
import posixpath
import re
import sys
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOMAIN = "https://www.summed-medtech.com"
ICP_LINK = "https://beian.miit.gov.cn/"
ICP_NO = "浙ICP备2021012962号"
LEGAL = {"en": "Zhejiang Summed Medtech Co., Ltd.",
         "cn": "浙江森迈合创医疗科技有限公司",
         "ru": "Zhejiang Summed Medtech Co., Ltd."}
DATE = "2026-12-29"
AUTHOR_VP = {"cn": "Vice President, Summed Medtech",
             "ru": "Заместитель генерального директора",
             "en": "Vice President, Summed Medtech"}

SLUGS = [
    "",  # hub
    "pen-injector-oem-faq-12-questions/",
    "pen-injector-oem-moq-dmf-lead-time/",
    "disposable-vs-reusable-pen-injector/",
    "dual-chamber-pen-injector/",
    "anji-plant-audit-quality-system/",
    "how-to-start-pen-injector-oem-project/",
]
PREFIX = {"en": "", "cn": "cn/", "ru": "ru/"}
HREFLANG = {"en": "en", "cn": "zh-CN", "ru": "ru"}

# 每内容页在 EN 真源中出现的关键数字 token -> CN/RU 页必须按本语言约定复现
FIGS = {
    "pen-injector-oem-faq-12-questions/":
        {"en": ["1,000", "50,000", "044730", "Type III"],
         "cn": ["1,000", "50,000", "044730", "Type III"],
         "ru": ["044730", "Type III"], "ru_any": [["1 000", "1,000"], ["50 000", "50,000"]]},
    "pen-injector-oem-moq-dmf-lead-time/":
        {"en": ["1,000", "50,000", "044730", "Type III"],
         "cn": ["1,000", "50,000", "044730", "Type III"],
         "ru": ["044730", "Type III"], "ru_any": [["1 000", "1,000"], ["50 000", "50,000"]]},
    "disposable-vs-reusable-pen-injector/":
        {"en": ["8 N", "0.75 mL"], "cn": ["8 N", "0.75"], "ru": [], "ru_any": [["0,75", "0.75"]]},
    "dual-chamber-pen-injector/": {"en": [], "cn": [], "ru": [], "ru_any": []},
    "anji-plant-audit-quality-system/":
        {"en": ["044730", "Type III"], "cn": ["044730", "Type III"], "ru": ["044730", "Type III"],
         "ru_any": []},
    "how-to-start-pen-injector-oem-project/":
        {"en": ["4", "6"], "cn": ["4", "6"], "ru": [], "ru_any": []},
}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def rel_for(lang, slug):
    return f"{PREFIX[lang]}answers/{slug}index.html"


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def exists(rel):
    return (ROOT / rel).is_file()


def visible_text(html):
    h = re.sub(r"<script\b.*?</script>", " ", html, flags=re.S | re.I)
    h = re.sub(r"<style\b.*?</style>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", "\n", h)
    return unescape(h)


def ld_blocks(html):
    out = []
    for m in re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S):
        try:
            out.append(json.loads(m))
        except json.JSONDecodeError:
            out.append(None)
    return out


def page_dir_of(page_rel):
    return page_rel.rsplit("/", 1)[0] if "/" in page_rel else ""


def resolve(page_rel, href):
    """相对 href -> repo 相对路径（目录则补 /index.html）；外部/锚点返回 None。"""
    if href.startswith(("mailto:", "tel:", "javascript:", "data:", "#")):
        return None
    if href.startswith(("http://", "https://")):
        if not href.startswith(DOMAIN):
            return None
        href = href[len(DOMAIN):]
    if href.startswith("/"):
        parts = href.lstrip("/").split("/")
    else:
        parts = page_dir_of(page_rel).split("/") + href.split("/")
    out = []
    for seg in parts:
        if seg in ("", "."):
            continue
        if seg == "..":
            if out:
                out.pop()
            continue
        out.append(seg)
    p = "/".join(out)
    p = p.removesuffix("/")
    if p == "" or p.endswith(".html"):
        return p or None
    return p + "/index.html"


def main():
    pages = [(lang, slug, rel_for(lang, slug)) for lang in ("en", "cn", "ru") for slug in SLUGS]

    # ---------- A1 存在性 ----------
    missing = [rel for _, _, rel in pages if not exists(rel)]
    check("A1 all 21 answer-hub files exist (14 new + 7 EN)", not missing, f"missing: {missing}")
    if missing:
        # 后续检查需要文件内容；RED 阶段直接在此终止，保持输出可读
        for n, ok, detail in results:
            print("[{}] {}".format("PASS" if ok else "FAIL", n) + (f" — {detail}" if detail else ""))
        print()
        print("== ANSWERS-CHECKS: {} FAILED ({} passed) ==".format(
            sum(1 for _, ok, _ in results if not ok),
            sum(1 for _, ok, _ in results if ok)))
        return 1

    # ---------- A2 hreflang 三语互指且目标存在 ----------
    bad = []
    for lang, slug, rel in pages:
        html = read(rel)
        alts = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', html))
        want = {HREFLANG[l]: DOMAIN + "/" + rel_for(l, slug).removesuffix("index.html")
                for l in ("en", "cn", "ru")}
        if set(alts) != {"en", "zh-CN", "ru"}:
            bad.append(f"{rel}: langs={sorted(alts)}")
            continue
        for hl, url in want.items():
            if alts.get(hl) != url:
                bad.append(f"{rel}: {hl}={alts.get(hl)} want={url}")
            local = url.replace(DOMAIN + "/", "") + "index.html"
            if not exists(local):
                bad.append(f"{rel}: hreflang target missing {local}")
    check("A2 hreflang trio (en/zh-CN/ru) on all 21 pages, exact URLs, targets exist", not bad,
          "; ".join(bad[:6]))

    # ---------- A3 canonical ----------
    bad = []
    for lang, slug, rel in pages:
        m = re.findall(r'<link rel="canonical" href="([^"]+)"', read(rel))
        want = DOMAIN + "/" + rel.replace("index.html", "")
        if len(m) != 1:
            bad.append(f"{rel}: count={len(m)}")
        elif "//" in m[0][len("https://"):]:
            bad.append(f"{rel}: double slash {m[0]}")
        elif not m[0].startswith(DOMAIN):
            bad.append(f"{rel}: non-production {m[0]}")
        elif m[0] != want:
            bad.append(f"{rel}: {m[0]} want {want}")
    check("A3 canonical exactly once, production domain, no double slash, slug == dir", not bad,
          "; ".join(bad[:6]))

    # ---------- A4/A5 JSON-LD ----------
    bad4, bad5 = [], []
    for lang, slug, rel in pages:
        html = read(rel)
        blocks = [b for b in ld_blocks(html) if isinstance(b, dict)]
        types = []
        for b in blocks:
            t = b.get("@type")
            if isinstance(t, str):
                types.append(t)
        if slug == "":
            if "BreadcrumbList" not in types:
                bad4.append(f"{rel}: no BreadcrumbList")
        else:
            if "BreadcrumbList" not in types:
                bad4.append(f"{rel}: no BreadcrumbList")
            faqs = [b for b in blocks if b.get("@type") == "FAQPage"]
            if len(faqs) != 1:
                bad4.append(f"{rel}: FAQPage count={len(faqs)}")
                continue
            en_rel = rel_for("en", slug)
            en_faqs = [b for b in ld_blocks(read(en_rel)) if isinstance(b, dict)
                       and b.get("@type") == "FAQPage"]
            n_loc = len(faqs[0].get("mainEntity", []))
            n_en = len(en_faqs[0].get("mainEntity", [])) if en_faqs else -1
            if n_loc != n_en or n_loc == 0:
                bad4.append(f"{rel}: FAQ questions {n_loc} != EN {n_en}")
            q_ok = all(q.get("@type") == "Question" and
                       isinstance(q.get("acceptedAnswer"), dict)
                       for q in faqs[0].get("mainEntity", []))
            if not q_ok:
                bad4.append(f"{rel}: FAQ entries malformed")
        if lang in ("cn", "ru"):
            want_lang = "zh-CN" if lang == "cn" else "ru"
            if not any(b.get("inLanguage") == want_lang for b in blocks):
                bad5.append(f"{rel}: JSON-LD inLanguage != {want_lang}")
    check("A4 FAQPage JSON-LD on content pages (question count == EN) + BreadcrumbList everywhere",
          not bad4, "; ".join(bad4[:6]))
    check("A5 JSON-LD inLanguage correct (zh-CN / ru) on CN/RU pages", not bad5,
          "; ".join(bad5[:6]))

    # ---------- A6 ICP + 法律主体 ----------
    bad = []
    for lang, slug, rel in pages:
        h = read(rel)
        if ICP_LINK not in h or ICP_NO not in h:
            bad.append(f"{rel}: ICP link/number missing")
        if LEGAL[lang] not in h:
            bad.append(f"{rel}: legal entity {LEGAL[lang]} missing")
    check("A6 ICP link + correct legal entity name on all 21 pages", not bad, "; ".join(bad[:6]))

    # ---------- A7 全站禁词 ----------
    # 2026-12-31（item 73，Alex 拍板：桃园 = 自营分支）：台湾 token 由「全站禁」改为
    # 「只准出现在分支声明语境」，与 icp-checks T05/T11 同口径；旧站污染写法仍零容忍。
    site_bad, pages_bad = [], []
    tokens = ["上海总部", "Shanghai-based", "浙江森迈医疗科技有限公司",
              "浙江森迈合创医疗有限公司"]
    tw_tokens = ["Taiwan", "Taoyuan", "summed-tech.com.tw", "台湾", "桃园", "桃園"]
    branch_anchors = ["Taiwan branch", "台湾分公司", "Тайване"]
    tw_legacy_bad = ["summed-tech.com.tw", "桃園", "info@summed", "Yiwen First St", "No.86-2"]
    files = [p.relative_to(ROOT).as_posix() for p in sorted(ROOT.rglob("*.html"))
             if not p.relative_to(ROOT).as_posix().startswith(("tools/", "docs/", "plans/"))]
    for rel in files:
        t = read(rel)
        hits = [k for k in tokens if k in t]
        tw = [k for k in tw_tokens if k in t]
        if tw and not any(a in t for a in branch_anchors):
            hits.append("台湾 token 无分支声明:" + str(tw))
        legacy = [k for k in tw_legacy_bad if k in t]
        if legacy:
            hits.append("旧站残留:" + str(legacy))
        if hits:
            site_bad.append(f"{rel}:{hits}")
    for _, _, rel in pages:
        h = read(rel)
        hits = [k for k in ("上海", "Shanghai", "Шанха") if k in h]
        if hits:
            pages_bad.append(f"{rel}:{hits}")
    check("A7 全站禁词（错体中文名 / 台湾 token 只准在分支声明里 / 旧站残留）",
          not site_bad, "; ".join(site_bad[:5]))
    check("A7b 21 answer pages mention no Shanghai wording at all", not pages_bad,
          "; ".join(pages_bad[:5]))

    # ---------- A8 Reusable 归属启发式 ----------
    bad = []
    rx_attr = re.compile(
        r"\b(Multtipen|Simject)\b[^.<\n。]{0,60}?(reusable|可重复使用|многоразов)", re.I)
    rx_rev = re.compile(
        r"(reusable|可重复使用|многоразов)[^.<\n。]{0,60}?\b(Multtipen|Simject)\b", re.I)
    esc = re.compile(r"platform|family|line\b|extends|sibling|only to|applies only"
                     r"|家族|平台|产品线|仅|只|семейств|платформ|лини|только", re.I)
    for lang, slug, rel in pages:
        for line in visible_text(read(rel)).splitlines():
            for rx in (rx_attr, rx_rev):
                m = rx.search(line)
                if m and not esc.search(m.group(0)):
                    bad.append(f"{rel}: reusable attributed to disposable: …{m.group(0)[:70]}")
    check("A8 reusable/可重复使用/многоразов only attributed to eSyrpen/eSimject (heuristic)",
          not bad, "; ".join(bad[:5]))

    # ---------- A9 新页内链不指向 EN + 目标存在 ----------
    bad = []
    for lang in ("cn", "ru"):
        for slug in SLUGS:
            rel = rel_for(lang, slug)
            for anchor in re.findall(r'<a\b[^>]*>', read(rel)):
                mh = re.search(r'href="([^"]+)"', anchor)
                if not mh:
                    continue
                href = mh.group(1)
                target = resolve(rel, href)
                if target is None:
                    continue  # 外部（mailto/beian）或锚点
                if not exists(target):
                    bad.append(f"{rel} -> {href} (missing)")
                    continue
                if 'hreflang="' in anchor:
                    pass  # lang-switch 三按钮（EN/中文/RU 互指）：语言切换本身豁免语种检查，存在性已验
                elif target.startswith("answers/"):
                    # 豁免: lang-switch 的 EN 按钮 -> 本页 EN 对应页
                    counterpart = target == f"answers/{slug}index.html"
                    is_en_btn = 'hreflang="en"' in anchor and counterpart
                    if not is_en_btn:
                        bad.append(f"{rel} -> {href} points at EN page (not lang-switch)")
                elif lang == "cn" and not (target.startswith("cn/") or target == ""):
                    bad.append(f"{rel} -> {href} leaves cn/ tree")
                elif lang == "ru" and not (target.startswith("ru/") or target == ""):
                    bad.append(f"{rel} -> {href} leaves ru/ tree")
    check("A9 CN/RU new-page internal links stay in-language (only lang-switch EN exempt) and resolve",
          not bad, "; ".join(bad[:6]))

    # ---------- A15 本地 src/href 资产与链接全部解析到存在文件（含 CSS/JS/IMG 深度） ----------
    bad = []
    rx_ref = re.compile(r'\b(?:href|src)="([^"]+)"')
    rx_ogimg = re.compile(r'property="og:image"\s+content="([^"]+)"')
    for lang in ("cn", "ru"):
        for slug in SLUGS:
            rel = rel_for(lang, slug)
            html = read(rel)
            refs = rx_ref.findall(html) + rx_ogimg.findall(html)
            base = posixpath.dirname(rel)
            for ref in refs:
                if ref.startswith(("http", "mailto:", "tel:", "javascript:", "data:", "#")):
                    continue  # 外链/语言切换绝对 URL 的存在性由 A2/A9/A14 覆盖
                target = posixpath.normpath(posixpath.join(base, ref))
                if not (ROOT / target).is_file() and not (ROOT / target / "index.html").is_file():
                    bad.append(f"{rel}: {ref} -> missing {target}")
    check("A15 every local href/src/content ref on new pages resolves to an existing file (asset depth)",
          not bad, "; ".join(bad[:6]))

    # ---------- A10 结构对齐 EN ----------
    bad = []
    for lang, slug, rel in pages:
        h = read(rel)
        h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S)
        if len(h1s) != 1:
            bad.append(f"{rel}: h1 count={len(h1s)}")
            continue
        if slug:
            h1 = re.sub(r"<[^>]+>", "", h1s[0]).strip()
            if not (h1.endswith("？") or h1.endswith("?") or "12" in h1):
                bad.append(f"{rel}: h1 not question-style: {h1[:40]}")
            h2_loc = len(re.findall(r"<h2[ >]", h))
            h2_en = len(re.findall(r"<h2[ >]", read(rel_for("en", slug))))
            if h2_loc != h2_en:
                bad.append(f"{rel}: h2 count {h2_loc} != EN {h2_en}")
            tr_loc = len(re.findall(r"<tr[ >]", h))
            tr_en = len(re.findall(r"<tr[ >]", read(rel_for("en", slug))))
            if tr_loc != tr_en:
                bad.append(f"{rel}: table rows {tr_loc} != EN {tr_en}")
            vis = visible_text(h)
            if "Alex Chong" not in vis:
                bad.append(f"{rel}: author missing")
            if AUTHOR_VP[lang] not in h:
                bad.append(f"{rel}: VP title missing ({AUTHOR_VP[lang]})")
            if DATE not in h:
                bad.append(f"{rel}: date {DATE} missing")
            links = " ".join(re.findall(r'href="([^"]+)"', h))
            if "products/" not in links:
                bad.append(f"{rel}: no products link")
            if "contact/" not in links:
                bad.append(f"{rel}: no contact link")
    check("A10 structure parity with EN (H1 question / H2 count / table rows / author / date / links)",
          not bad, "; ".join(bad[:6]))

    # ---------- A11 直接答案长度 ----------
    bad = []
    for lang, slug, rel in pages:
        if slug == "":
            continue
        h = read(rel)
        m = re.search(r"</h1>\s*<p[^>]*>(.*?)</p>", h, re.S)
        if not m:
            bad.append(f"{rel}: no direct-answer <p> after h1")
            continue
        text = re.sub(r"<[^>]+>", " ", m.group(1)).strip()
        if lang == "cn":
            n = len(re.sub(r"\s", "", text))
            if not (60 <= n <= 120):
                bad.append(f"{rel}: CN direct answer {n} chars (want 60-120)")
        else:
            n = len(re.sub(r"<[^>]+>", " ", m.group(1)).split())
            if not (40 <= n <= 60):
                bad.append(f"{rel}: RU direct answer {n} words (want 40-60)")
    check("A11 direct answer length (CN 60-120 chars, RU 40-60 words)", not bad,
          "; ".join(bad[:6]))

    # ---------- A12 关键数字 ----------
    bad = []
    for slug, spec in FIGS.items():
        for lang in ("cn", "ru"):
            h = visible_text(read(rel_for(lang, slug)))
            for tok in spec.get(lang, []):
                if tok not in h:
                    bad.append(f"{lang}/answers/{slug}: figure token missing: {tok}")
            for alts in spec.get("ru_any", []) if lang == "ru" else []:
                if not any(a in h for a in alts):
                    bad.append(f"ru/answers/{slug}: figure variant missing: {alts}")
    check("A12 approved figures carried over from EN per language convention", not bad,
          "; ".join(bad[:6]))

    # ---------- A13 hub 列全 6 个内容页 ----------
    bad = []
    for lang in ("cn", "ru"):
        h = read(rel_for(lang, ""))
        for slug in SLUGS[1:]:
            if slug not in h:
                bad.append(f"{lang}/answers/: hub missing link to {slug}")
        if len(re.findall(r'href="[^"]*' + r'answers/', h)) < 6:
            bad.append(f"{lang}/answers/: hub has fewer than 6 answer links")
    check("A13 hub pages list all 6 content pages", not bad, "; ".join(bad[:5]))

    # ---------- A14 lang-switch 互通 ----------
    bad = []
    for lang in ("cn", "ru"):
        for slug in SLUGS:
            rel = rel_for(lang, slug)
            h = read(rel)
            m = re.search(r'<div class="lang-switch">(.*?)</div>', h, re.S)
            if not m:
                bad.append(f"{rel}: no lang-switch")
                continue
            seg = m.group(1)
            langs_seen = re.findall(r'hreflang="([^"]+)"', seg)
            if set(langs_seen) != {"en", "zh-CN", "ru"}:
                bad.append(f"{rel}: lang-switch langs={sorted(langs_seen)}")
            for href in re.findall(r'href="([^"]+)"', seg):
                t = resolve(rel, href)
                if t is None or not exists(t):
                    bad.append(f"{rel}: lang-switch target missing: {href}")
    check("A14 CN/RU lang-switch trio interoperable (EN <-> 中文 <-> RU), targets exist", not bad,
          "; ".join(bad[:6]))

    # ---------- A15 eSimDuo 术语：全站禁挂旧名（item 63） ----------
    term_bad = []
    term_tokens = ["eSyrpen Dual", "eSyrpen 双腔", "eSyrpen двухкамерн"]
    term_files = [p.relative_to(ROOT).as_posix() for p in sorted(ROOT.rglob("*.html"))
                  if not p.relative_to(ROOT).as_posix().startswith(("tools/", "docs/", "plans/"))]
    for rel in term_files:
        t = read(rel)
        hits = [k for k in term_tokens if k.lower() in t.lower()]
        if hits:
            term_bad.append(f"{rel}:{hits}")
    check("A16 site-wide banned legacy dual-chamber name absent (product = eSimDuo)",
          not term_bad, "; ".join(term_bad[:5]))

    failed = [n for n, ok, _ in results if not ok]
    for n, ok, detail in results:
        print("[{}] {}".format("PASS" if ok else "FAIL", n) + (f" — {detail}" if detail else ""))
    print()
    print("== ANSWERS-CHECKS: {} ({} passed) ==".format(
        "ALL PASS" if not failed else f"{len(failed)} CHECK(S) FAILED",
        len(results) - len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
