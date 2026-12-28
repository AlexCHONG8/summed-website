#!/usr/bin/env python3
"""
redirect-gen.py — 旧站 48 URL → 新站静态重定向：映射真源 + 生成器

背景: GitHub Pages legacy（无 Jekyll/无服务端 301），旧 URL 靠目录 + index.html 内
0s meta-refresh 承接。映射以 Alex 2026-12-29 旧站实测（sitemap 49 URL + 逐页 title）；
差额 1 条 = `/`（旧首页）：新站同路径 `/` 直接由新首页承接，无需 stub
为准，本脚本只落地，不改任何一条。

用法:
  python3 docs/geo/redirect-gen.py              # 生成 stub + manifest + 重写 map 表格段
  (redirect-checks.py 以模块方式 import MAPPING 等数据，import 副作用为零)

产物:
  <old>/index.html, cn/<old>/index.html, ru/<old>/index.html   (48 × 3 = 144 个 stub)
  docs/geo/redirect-manifest.txt                               (144 行，gate-all.sh 跳过清单)
  docs/geo/redirect-map.md                                     <!-- MAP:BEGIN/END --> 之间的表格

为何 144 个: geo-checks C04 要求每页 hreflang 三语互指且目标文件真实存在，
故每条旧路径需 cn/ ru/ 双胞胎页（跳到对应语言真页）。不在 sitemap、无站内入口。
"""
import posixpath
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOMAIN = "https://www.summed-medtech.com"
TITLE = "Redirecting — Summed Medtech"
BD_MAIL = "bd@summed-medtech.com"
EN_ADDR = ("Room 201, 2nd Floor, Building 1, No. 1387, East Section of Sunshine Avenue, "
           "Dipu Street, Anji County, Huzhou City, Zhejiang Province, China")
CN_ADDR = "浙江省湖州市安吉县递铺街道阳光大道东段1387号"
# 法律主体 + 备案：stub 页也带，避免爬虫落到旧 URL 时只读到无消歧短名。
# 2026-12-29：原 stub 页脚只有 '© 2026 Summed Medtech. All rights reserved.'，
# 无法律主体全称、无 ICP 锚点 → AI 引擎不执行 JS 而抓 stub 时拿不到实体锚点。
LEGAL_EN = "Zhejiang Summed Medtech Co., Ltd."
LEGAL_CN = "浙江森迈合创医疗科技有限公司"
ICP_NO = "浙ICP备2021012962号"
ICP_LINK = "https://beian.miit.gov.cn/"

# ---- 映射真源 ------------------------------------------------------------
# (旧路径[无前导斜杠, 大写照抄], 新目标[根相对], 旧站 title[Alex 实测], 类型注释)
TOP = [
    ("SummedMedTechHome", "/", "Summed Medtech-Home", "合并（旧首页别名 → 新首页）"),
    ("OurProduct", "/products/", "Product｜Summed Medtech", "合并（旧产品入口 → 产品总览）"),
    ("Product", "/products/", "Summed Medtech-Product", "合并"),
    ("Injectionpen", "/products/multtipen/", "Summed Medtech-Injection pen", "1:1（旧 Injection pen = 今 Multtipen）"),
    ("Injectionaid", "/products/", "Summed Medtech-Injection aid", "合并"),
    ("ElectronicDDS", "/products/esyrpen/", "Summed Medtech-Electronic DDS", "1:1（Electronic DDS = eSyrpen）"),
    ("simject", "/products/simject/", "Summed Medtech-Simject", "1:1"),
    ("simject1", "/products/simject/", "Auto Injector｜Simject", "合并（旧变体页）"),
    ("Multtipen", "/products/multtipen/", "（旧站 title 空）", "1:1"),
    ("Multtipen1", "/products/multtipen/", "Pen Injector｜Multtipen", "合并（旧变体页）"),
    ("syrpen", "/products/esyrpen/", "Summed Medtech-Syrpen", "合并（旧 Syrpen 并入 eSyrpen）"),
    ("esyrpen", "/products/esyrpen/", "Summed Medtech-e-Syrpen", "1:1"),
    ("esyrpen1", "/products/esyrpen/", "Smart E-injector｜e-Syrpen", "合并（旧变体页）"),
    ("syrpen1", "/products/esyrpen/", "Pen Injector｜Syrpen", "合并（旧变体页）"),
    ("esimject", "/products/esimject/", "Summed Medtech-e-Simject", "1:1"),
    ("esimject1", "/products/esimject/", "Smart E-injector｜e-Simject", "合并（旧变体页）"),
    ("SimjectEpi", "/products/simject/", "（旧站 title 空）", "合并（旧 Epi 变体）"),
    ("AboutSummed", "/about/", "About Summed｜Summed Medtech", "合并"),
    ("AboutUs", "/about/", "Summed Medtech-About Us", "合并"),
    ("Contact", "/contact/", "Contact｜Summed Medtech", "1:1"),
    ("ContactUs", "/contact/", "Summed Medtech-Contact", "合并"),
    ("SummedNews", "/news/", "News｜Summed MedTech", "1:1"),
    ("New", "/news/", "Summed Medtech-News", "合并"),
    ("Recruitment", "/about/", "Summed Medtech-Recruitment", "合并（招聘并入 About）"),
    ("Recruitment1", "/about/", "Recruitment｜Summed Medtech", "合并（招聘并入 About）"),
]
NEWSINFO_IDS = [
    "1464481", "1464562", "1464601", "2384122", "5742230", "6192101",
    "6361555", "6466983", "6997410", "7658336", "7698331", "7726902",
    "7804495", "7979302", "8399508", "8516509", "10746787", "10752465",
    "11439056", "11439112", "11439248", "11439257", "11440447",
]
NEWS_TITLE_NOTE = "旧站新闻文章页（标题见旧站 sitemap，正文未迁移，见下）"
NEWSINFO = [(f"newsinfo/{i}.html", "/news/", NEWS_TITLE_NOTE, "合并（新闻正文未迁移，见下）")
            for i in NEWSINFO_IDS]
MAPPING = TOP + NEWSINFO  # 48 条

STUB_LANGS = ("", "cn/", "ru/")  # EN 旧路径本尊 + hreflang 双胞胎


def stub_file(old, lang=""):
    """stub 的仓库相对路径。两种形态:
    - 顶层旧路径: 目录 + index.html（/Injectionpen → Injectionpen/index.html）
    - newsinfo: 同名 .html 文件（/newsinfo/<id>.html → newsinfo/<id>.html）
      ★ 必须是文件而非 .html 目录——geo-checks.py 的 rglob("*.html") 会匹配到
        .html 目录并 IsADirectoryError 崩溃（geo-checks 不可改，实测踩坑）；
        文件形态同时让旧 URL 单跳直达（无 GH Pages 尾斜杠 301）。"""
    return f"{lang}{old}" if old.startswith("newsinfo/") else f"{lang}{old}/index.html"


def stub_target(old, target, lang=""):
    """该 stub 的 meta-refresh 目标（根相对）: twin 跳对应语言真页"""
    if not lang:
        return target
    return (f"/{lang.rstrip('/')}" if target == "/" else f"/{lang}{target.lstrip('/')}")


def real_page_for(target):
    """根相对目标 → repo 内应存在的文件路径"""
    t = target.lstrip("/")
    return Path(ROOT / (t + ("index.html" if t.endswith("/") or t == "" else "")))


# ---- 页面模板 ------------------------------------------------------------
COPY = {
    "": {  # EN
        "lang": "en", "addr": EN_ADDR, "lp": "",
        "h1": "This page has moved",
        "moved": "This page has moved. You should be taken to",
        "moved_a": "automatically.",
        "cont": "If you are not redirected within a few seconds, use the links below.",
        "foot": "Injection devices, engineered for your molecule.",
        "copy": "© 2026 {} All rights reserved.".format(LEGAL_EN),
    },
    "cn/": {
        "lang": "zh-CN", "addr": CN_ADDR, "lp": "cn/",
        "h1": "此页面已迁移",
        "moved": "此页面已迁移。您应被自动带往新页面",
        "moved_a": "。",
        "cont": "如数秒后仍未跳转，请通过下方链接继续访问，或直接访问产品与新闻板块获取最新内容。",
        "foot": "为您的分子而生的注射装置。",
        "copy": "© 2026 {} 版权所有".format(LEGAL_CN),
    },
    "ru/": {
        "lang": "ru", "addr": EN_ADDR, "lp": "ru/",
        "h1": "Страница переехала",
        "moved": "Эта страница переехала. Вы будете перенаправлены на",
        "moved_a": "автоматически.",
        "cont": "Если переадресация не сработала за несколько секунд, продолжите по ссылкам ниже.",
        "foot": "Инъекционные устройства, созданные под вашу молекулу.",
        "copy": "© 2026 {} Все права защищены.".format(LEGAL_EN),
    },
}


def stub_html(old, target, lang=""):
    c = COPY[lang]
    is_file = old.startswith("newsinfo/")
    tail = "" if is_file else "/"           # 文件型 URL 无尾斜杠，目录型带尾斜杠
    page_rel = f"{lang}{old}" if is_file else f"{lang}{old}/index.html"
    dirpart = posixpath.dirname(page_rel)
    d = dirpart.count("/") + 1 if dirpart else 0   # 页面所在目录深度
    up = "../" * d                          # 相对链接上跳深度
    rel_target_file = (target.lstrip("/") + "index.html") if target != "/" else "index.html"
    canon = f"{DOMAIN}/{lang}{old}{tail}"
    cluster = (f'{DOMAIN}/{old}{tail}', f'{DOMAIN}/cn/{old}{tail}', f'{DOMAIN}/ru/{old}{tail}')
    tgt = stub_target(old, target, lang)
    nav = [
        ("Home", f"{up}{c['lp']}index.html"),
        ("Products", f"{up}{c['lp']}products/index.html"),
        ("Answers", f"{up}answers/index.html"),  # answers 仅 EN，指向 EN hub
        ("News", f"{up}{c['lp']}news/index.html"),
        ("About", f"{up}{c['lp']}about/index.html"),
        ("Contact", f"{up}{c['lp']}contact/index.html"),
        ("Capabilities", f"{up}{c['lp']}capabilities/index.html"),
    ]
    nav_lis = "\n".join(f'<li><a href="{h}">{t}</a></li>' for t, h in nav)
    return f'''<!DOCTYPE html>
<html lang="{c["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="{cluster[0]}">
<link rel="alternate" hreflang="zh-CN" href="{cluster[1]}">
<link rel="alternate" hreflang="ru" href="{cluster[2]}">
<meta http-equiv="refresh" content="0; url={tgt}">
<script>window.location.replace("{tgt}");</script>
<style>body{{font-family:system-ui,-apple-system,sans-serif;margin:0;color:#16202a}}header,main,footer{{max-width:40rem;margin:0 auto;padding:1.25rem}}a{{color:#0080c0}}</style>
</head>
<body>
<div>
<header><p>Summed Medtech</p></header>
<main>
<h1>{c["h1"]}</h1>
<p>{c["moved"]} <a href="{up}{rel_target_file}">{tgt}</a> {c["moved_a"]}</p>
<p>{c["cont"]}</p>
<nav aria-label="Site sections"><ul>
{nav_lis}
</ul></nav>
<address>{c["addr"]}</address>
<p><a href="mailto:{BD_MAIL}">{BD_MAIL}</a></p>
<hr>
</main>
<footer><p>{c["foot"]}</p><div class="footer-legal"><span>{c["copy"]}</span> <a href="{ICP_LINK}" rel="noopener" target="_blank">{ICP_NO}</a></div></footer>
</div>
</body>
</html>
'''


def gen_map_table():
    rows = ["| 旧 URL（大小写照抄） | 旧站 title（Alex 12-29 实测） | → 新 URL | 类型复核 |",
            "|---|---|---|---|"]
    for old, target, title, kind in MAPPING:
        rows.append(f"| `/{old}` | {title} | `{target}` | {kind} |")
    return "\n".join(rows)


def disk_scope():
    """当前真实落盘的 html（大小写敏感的真实路径），与 redirect-checks 同口径"""
    out = set()
    for p in ROOT.rglob("*.html"):
        if not p.is_file():
            continue
        r = p.relative_to(ROOT).as_posix()
        if r.startswith(("tools/", "docs/")) or ".git" in r:
            continue
        out.add(r)
    return out


def is_collision_path(rel):
    """大小写不敏感卷上无法落盘的 stub 路径（如 Contact/ ↔ 真实 contact/）：
    路径 stat 命中了别的真实文件，而 rglob 里没有这个精确大小写的路径。"""
    return (ROOT / rel).exists() and rel not in disk_scope()


def stage_via_git(rel, content):
    """冲突路径只进 git 树（部署真源），不落盘；skip-worktree 防误覆盖/保持 status 干净"""
    sha = subprocess.run(["git", "hash-object", "-w", "--stdin"], input=content,
                         check=True, capture_output=True, text=True).stdout.strip()
    subprocess.run(["git", "update-index", "--add", "--cacheinfo", f"100644,{sha},{rel}"],
                   check=True)
    subprocess.run(["git", "update-index", "--skip-worktree", rel], check=True)


def main():
    written, staged = [], []
    scope_cache = None
    for old, target, _t, _k in MAPPING:
        for lang in STUB_LANGS:
            rel = stub_file(old, lang)
            content = stub_html(old, target, lang)
            tp = real_page_for(stub_target(old, target, lang))
            if not tp.exists():  # 生成器自校验 refresh 目标真页存在（R08 再独立把关一遍）
                sys.exit(f"redirect-gen: refresh target missing on disk: {tp}")
            if scope_cache is None:
                scope_cache = disk_scope()
            if is_collision_path(rel):
                stage_via_git(rel, content)  # 大小写冲突：只进 git 树，绝不碰真实页面
                staged.append(rel)
            else:
                f = ROOT / rel
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(content, encoding="utf-8")
                written.append(f"./{rel}")
    for rel in staged:
        written.append(f"./{rel}")
    manifest = ROOT / "docs/geo/redirect-manifest.txt"
    manifest.write_text("\n".join(sorted(written)) + "\n", encoding="utf-8")
    map_md = ROOT / "docs/geo/redirect-map.md"
    if map_md.exists():
        txt = map_md.read_text(encoding="utf-8")
        beg, end = txt.find("<!-- MAP:BEGIN -->"), txt.find("<!-- MAP:END -->")
        if beg != -1 and end != -1:
            txt = txt[:beg] + "<!-- MAP:BEGIN -->\n" + gen_map_table() + "\n<!-- MAP:END -->" + txt[end + len("<!-- MAP:END -->"):]
            map_md.write_text(txt, encoding="utf-8")
    print(f"redirect-gen: {len(written)} stubs written; manifest {len(written)} lines; "
          f"map table {'updated' if map_md.exists() else 'SKIPPED (redirect-map.md not present yet)'}")


if __name__ == "__main__":
    sys.exit(main())
