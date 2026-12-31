#!/usr/bin/env python3
"""
gen_sitemap.py — regenerate sitemap.xml from the actual page set.
URL 口径 = 生产域 https://www.summed-medtech.com/（DNS 切换后即为真实地址）。
EN/CN/RU 对应页输出 xhtml:link hreflang alternates；answers 三语版均不加 alternates
（与 2026-12-29 手改版一致：answers 条目纯 loc+lastmod；2026-12-31 修复漂移：生成器补上
cn/ru answers，重跑不再冲掉手加的 14 条）。
用法: python3 tools/gen_sitemap.py
"""
import sys
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "https://www.summed-medtech.com"
LASTMOD = date.today().isoformat()

MAIN = ["", "about/", "capabilities/", "contact/", "news/", "products/",
        "products/simject/", "products/esimject/", "products/multtipen/",
        "products/esyrpen/", "products/dual-chamber/"]
ANSWERS = ["answers/",
           "answers/pen-injector-oem-faq-12-questions/",
           "answers/pen-injector-oem-moq-dmf-lead-time/",
           "answers/disposable-vs-reusable-pen-injector/",
           "answers/dual-chamber-pen-injector/",
           "answers/anji-plant-audit-quality-system/",
           "answers/how-to-start-pen-injector-oem-project/"]


def url_entry(path, alts):
    loc = DOMAIN + "/" + path
    xs = ""
    if alts:
        for lang, target in alts:
            xs += (f'\n    <xhtml:link rel="alternate" hreflang="{lang}" href="{escape(target)}"/>')
    return (f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{LASTMOD}</lastmod>"
            f"{xs}\n  </url>")


def trio(path):
    return [("en", DOMAIN + "/" + path), ("zh-CN", DOMAIN + "/cn/" + path),
            ("ru", DOMAIN + "/ru/" + path)]


entries = []
for p in MAIN:
    alts = trio(p)
    for lang, target in alts:
        path = target[len(DOMAIN) + 1:]
        entries.append(url_entry(path, alts))
for pref in ("", "cn/", "ru/"):
    entries += [url_entry(pref + p, None) for p in ANSWERS]

xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
       'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
       + "\n".join(entries) + "\n</urlset>\n")
(ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
print(f"sitemap.xml written: {len(entries)} URLs "
      f"({len(MAIN) * 3} trilingual + {len(entries) - len(MAIN) * 3} answers trilingual)")
