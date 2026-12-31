#!/usr/bin/env python3
"""
jsonld-audit.py — JSON-LD 深度审计（geo-checks C07 的增量，纯 stdlib）
背景: C08 只扫 visible_text，JSON-LD 字符串层（FAQ 答案文本、Product description）
      是禁词盲区；@id 断链、主体口径漂移也只有逐节点看才抓得到。
用法: python3 docs/geo/jsonld-audit.py   （任一 FAIL 则 exit 1）
范围: git tracked 公开页（同 geo-checks all_public_html 口径）。
检查:
  J1 每页全部 ld+json 可解析（逐文件定位）
  J2 每个节点带 @type
  J3 @id 引用在本文档内有定义（无断链）
  J4 Organization 节点: 主体一致（浙江森迈合创医疗科技有限公司 / Zhejiang Summed Medtech；
     禁 Shanghai·上海；有 address 必锚 Anji·安吉；有 email 必为 bd@）
  J5 字符串层禁词（C08 盲区补位: FORBIDDEN + NDA/FTO + DMF-as-approval 正则）
  J6 FAQPage: 每个 Question 有非空 name 与 acceptedAnswer.text
  J7 BreadcrumbList: item URL 必为生产域且本地文件存在
  J8 产品详情页 Product 节点带非空 name + description
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOMAIN = "https://www.summed-medtech.com"
FORBIDDEN = ["NEOTYS", "Genepharm", "Estetik", "Multtiject",
             "FDA approved", "FDA cleared", "FDA-approved", "FDA-cleared",
             "已批准", "已上市", "已注册",
             "1.80", "1.40", "18k", "USD 1", "0.6 mL", "0.6mL",
             "guaranteed ranking", "rank #1", "排名第一", "保证推荐"]
ENTITIES = ("浙江森迈合创医疗科技有限公司", "Zhejiang Summed Medtech", "Summed Medtech")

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


def tracked_pages():
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--", "*.html"],
                           capture_output=True, text=True, timeout=10)
        files = [l.strip() for l in r.stdout.splitlines() if l.strip()]
        if files:
            return [f for f in files if not f.startswith(("tools/", "docs/"))]
    except Exception:
        pass
    return [p.relative_to(ROOT).as_posix() for p in sorted(ROOT.rglob("*.html"))
            if not p.relative_to(ROOT).as_posix().startswith(("tools/", "docs/"))]


def blocks_of(html):
    return [json.loads(m) for m in
            re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)]


def walk(node):
    """深搜产出所有 dict（含嵌套 Question/PostalAddress/ListItem 等）。"""
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v)


def nodes_of(doc):
    """顶层语义节点：@graph 展开或单对象。"""
    if isinstance(doc, dict) and "@graph" in doc:
        return doc["@graph"]
    return [doc]


def main():
    pages = tracked_pages()
    print(f"jsonld-audit @ {ROOT} — {len(pages)} tracked public pages\n")
    parse_bad, typed_bad, ref_bad = [], [], []
    org_bad, str_bad, faq_bad, crumb_bad, prod_bad = [], [], [], [], []
    prod_pages = [p for p in pages
                  if re.fullmatch(r"(cn/|ru/)?products/[^/]+/index\.html", p)]
    for rel in pages:
        html = (ROOT / rel).read_text(encoding="utf-8")
        try:
            docs = blocks_of(html)
        except json.JSONDecodeError as e:
            parse_bad.append(f"{rel}: {e}")
            continue
        all_nodes = []
        for doc in docs:
            ns = nodes_of(doc)
            all_nodes += ns
            defined = {n["@id"] for n in walk(doc) if "@id" in n}
            for d in walk(doc):
                if set(d) <= {"@id"} and "@id" in d and d["@id"] not in defined:
                    ref_bad.append(f"{rel}: dangling @id {d['@id']}")
            blob = json.dumps(doc, ensure_ascii=False)
            low = blob.lower()
            for tok in FORBIDDEN:
                if tok.lower() in low:
                    str_bad.append(f"{rel}: {tok}")
            if re.search(r"\bNDA\b", blob):
                str_bad.append(f"{rel}: NDA")
            if re.search(r"\bFTO\b", blob):
                str_bad.append(f"{rel}: FTO")
            if re.search(r"DMF[^\".]{0,120}(approv|获批|批准)", blob, re.I):
                str_bad.append(f"{rel}: DMF-as-approval")
            for n in ns:
                if not isinstance(n, dict) or not n.get("@type"):
                    typed_bad.append(rel)
                    continue
                t = n["@type"]
                ts = t if isinstance(t, list) else [t]
                if "Organization" in ts:
                    s = json.dumps(n, ensure_ascii=False)
                    if "shanghai" in s.lower() or "上海" in s:
                        org_bad.append(f"{rel}: Shanghai in Organization")
                    ln = n.get("legalName", "")
                    if ln and not any(e in ln for e in ENTITIES):
                        org_bad.append(f"{rel}: legalName={ln!r}")
                    addr = n.get("address")
                    if isinstance(addr, dict):
                        ab = json.dumps(addr, ensure_ascii=False)
                        if "anji" not in ab.lower() and "安吉" not in ab:
                            org_bad.append(f"{rel}: Organization address not Anji")
                    em = n.get("email")
                    if em and em != "bd@summed-medtech.com":
                        org_bad.append(f"{rel}: email={em}")
                if "FAQPage" in ts:
                    for q in n.get("mainEntity", []):
                        if not (q.get("name") or "").strip():
                            faq_bad.append(f"{rel}: Question name empty")
                        a = q.get("acceptedAnswer", {})
                        if not (a.get("text") or "").strip():
                            faq_bad.append(f"{rel}: no answer text: {q.get('name', '')[:40]}")
                if "BreadcrumbList" in ts:
                    for it in n.get("itemListElement", []):
                        u = it.get("item")
                        if isinstance(u, dict):
                            u = u.get("@id")
                        if not isinstance(u, str) or not u.startswith(DOMAIN + "/"):
                            crumb_bad.append(f"{rel}: non-production item {u!r}")
                            continue
                        path = u[len(DOMAIN):].split("#")[0]
                        local = ROOT / path.lstrip("/")
                        if not local.exists() and not (local / "index.html").exists():
                            crumb_bad.append(f"{rel}: dead crumb {path}")
        if rel in prod_pages:
            ps = [n for n in all_nodes if isinstance(n, dict)
                  and (n.get("@type") == "Product"
                       or (isinstance(n.get("@type"), list) and "Product" in n["@type"]))]
            if not ps or not all((p.get("name") or "").strip() and (p.get("description") or "").strip()
                                 for p in ps):
                prod_bad.append(rel)
    check("J1 all ld+json blocks parse as JSON", not parse_bad, "; ".join(parse_bad[:3]))
    check("J2 every JSON-LD node carries @type", not typed_bad, str(sorted(set(typed_bad))[:5]))
    check("J3 @id references resolve within their document", not ref_bad, "; ".join(ref_bad[:5]))
    check("J4 Organization nodes: entity/Anji/bd@ consistent, zero Shanghai", not org_bad,
          "; ".join(org_bad[:5]))
    check("J5 JSON string layer: forbidden tokens absent (C08 blind-spot)", not str_bad,
          "; ".join(str_bad[:5]))
    check("J6 FAQPage: every Question has name + answer text", not faq_bad, "; ".join(faq_bad[:5]))
    check("J7 BreadcrumbList: production-domain items, no dead crumbs", not crumb_bad,
          "; ".join(crumb_bad[:5]))
    check(f"J8 Product nodes on {len(prod_pages)} product detail pages carry name+description",
          len(prod_pages) == 15 and not prod_bad, f"pages={len(prod_pages)} bad={prod_bad[:3]}")
    print(f"\n== JSONLD-AUDIT: {'ALL PASS' if not failures else f'{len(failures)} CHECK(S) FAILED'} "
          f"({passed} passed) ==")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
