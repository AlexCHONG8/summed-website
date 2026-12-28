#!/usr/bin/env python3
"""
redirect-checks.py — 旧站 48 URL 静态重定向门（独立检查器，不碰 geo-checks.py）

用法: python3 docs/geo/redirect-checks.py
输出: 每 R 检查 PASS/FAIL；任一 FAIL 则 exit 1
映射真源: docs/geo/redirect-gen.py 的 MAPPING（import 加载，零副作用）

环境说明: 本机卷大小写不敏感，`Contact/index.html`（cn/ru twin 同）与真实
`contact/index.html` 同名冲突，这 3 条 stub 由 redirect-gen.py 经 git plumbing
只写入 git 树（部署真源，GitHub Pages Linux 大小写敏感）。本检查器对已落盘
stub 读磁盘、对冲突 stub 读 git index（`git show :<path>`），两类都验内容。
"""
import importlib.util
import posixpath
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOMAIN = "https://www.summed-medtech.com"
TITLE = "Redirecting — Summed Medtech"

_spec = importlib.util.spec_from_file_location(
    "redirect_gen", Path(__file__).resolve().parent / "redirect-gen.py")
rg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rg)  # 数据 + 纯函数；main() 有 __main__ 保护，无副作用

STUB_FILES = sorted(rg.stub_file(old, lang) for old, _t, _ti, _k in rg.MAPPING
                    for lang in rg.STUB_LANGS)
CASE_SAMPLES = ["Injectionpen", "Multtipen1", "ElectronicDDS"]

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


def scope_html():
    """与 geo-checks 同口径的 html 清单（排除 tools/ docs/ .git）——只含真实落盘路径"""
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        if not p.is_file():
            continue
        r = p.relative_to(ROOT).as_posix()
        if r.startswith(("tools/", "docs/")) or ".git" in r:
            continue
        out.append(r)
    return out


def read_stub(rel):
    """stub 内容: 优先磁盘；冲突路径（大小写不敏感卷上无法落盘）读 git index"""
    if (ROOT / rel).is_file() and rel in get_scope():
        return (ROOT / rel).read_text(encoding="utf-8")
    r = subprocess.run(["git", "show", f":{rel}"], capture_output=True, text=True)
    if r.returncode == 0:
        return r.stdout
    return None


scope_cache = None


def get_scope():
    global scope_cache
    if scope_cache is None:
        scope_cache = set(scope_html())
    return scope_cache


def resolve_href(file_rel, href):
    """href → repo 相对路径（文件或目录）；外部/锚点/杂协议返回 None。纯字符串，不落盘。"""
    if href.startswith(("mailto:", "tel:", "javascript:", "data:", "#")):
        return None
    if href.startswith(("http://", "https://")):
        if href.startswith(DOMAIN):
            href = href[len(DOMAIN):] or "/"
        else:
            return None
    if href.startswith("/"):
        p = href.lstrip("/")
    else:
        p = posixpath.normpath(posixpath.join(posixpath.dirname(file_rel), href))
    p = p.removeprefix("./")
    return "" if p in (".", "") else p


def is_stub_path(p):
    if p is None:
        return False
    return p in STUB_FILES or (p + "/index.html") in STUB_FILES


# ---------- R01 48 条旧路径 stub 存在（磁盘或 git index） ----------
def r01_dirs():
    missing = [old for old, _t, _ti, _k in rg.MAPPING if read_stub(rg.stub_file(old)) is None]
    check("R01 all 48 old-path stubs exist (dir+index.html; newsinfo as same-name .html file)",
          not missing, f"{len(missing)} missing: {missing[:6]}")


# ---------- R02 cn/ru 双胞胎存在 ----------
def r02_twins():
    missing = [f"{lang}{old}" for old, _t, _ti, _k in rg.MAPPING for lang in ("cn/", "ru/")
               if read_stub(rg.stub_file(old, lang)) is None]
    check("R02 all 96 hreflang twin stubs exist (cn/<old>/, ru/<old>/)",
          not missing, f"{len(missing)} missing: {missing[:6]}")


# ---------- R03 stub 集合恰为预期（磁盘上无多余 stub） ----------
def r03_exact_set(have):
    stray = [r for r in have if r not in STUB_FILES and TITLE in (ROOT / r).read_text(encoding="utf-8")]
    check("R03 no stray stub-titled files outside the expected 144 (missing covered by R01/R02)",
          not stray, f"stray: {stray[:6]}")


# ---------- R04-R07 head 精确匹配 ----------
def r04_refresh():
    bad = []
    for old, target, _ti, _k in rg.MAPPING:
        for lang in rg.STUB_LANGS:
            f = rg.stub_file(old, lang)
            c = read_stub(f)
            if c is None:
                continue
            tgt = rg.stub_target(old, target, lang)
            want = f'<meta http-equiv="refresh" content="0; url={tgt}">'
            if want not in c:
                bad.append(f"{f}: want {want}")
    check("R04 every stub has <meta http-equiv=refresh content=\"0; url=<mapped target>\">",
          not bad, "; ".join(bad[:4]))


def r05_canonical():
    bad = []
    for old, _t, _ti, _k in rg.MAPPING:
        for lang in rg.STUB_LANGS:
            f = rg.stub_file(old, lang)
            c = read_stub(f)
            if c is None:
                continue
            m = re.findall(r'<link rel="canonical" href="([^"]+)"', c)
            tail = "" if old.startswith("newsinfo/") else "/"
            want = f"{DOMAIN}/{lang}{old}{tail}"
            if len(m) != 1 or m[0] != want:
                bad.append(f"{f}: {m} want [{want}]")
    check("R05 exactly one canonical per stub, self path on production domain (trailing slash)",
          not bad, "; ".join(bad[:4]))


def r06_js():
    bad = []
    for old, target, _ti, _k in rg.MAPPING:
        for lang in rg.STUB_LANGS:
            f = rg.stub_file(old, lang)
            c = read_stub(f)
            if c is None:
                continue
            tgt = rg.stub_target(old, target, lang)
            if f'<script>window.location.replace("{tgt}");</script>' not in c:
                bad.append(f)
    check("R06 every stub has <script>window.location.replace(\"<target>\");</script>",
          not bad, f"{len(bad)} bad: {bad[:6]}")


def r07_hreflang():
    bad = []
    for old, _t, _ti, _k in rg.MAPPING:
        tail = "" if old.startswith("newsinfo/") else "/"
        want = {"en": f"{DOMAIN}/{old}{tail}", "zh-CN": f"{DOMAIN}/cn/{old}{tail}", "ru": f"{DOMAIN}/ru/{old}{tail}"}
        for lang in rg.STUB_LANGS:
            f = rg.stub_file(old, lang)
            c = read_stub(f)
            if c is None:
                continue
            alts = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', c))
            if alts != want:
                bad.append(f"{f}: {alts}")
    check("R07 every stub hreflang trio = self cluster (en/cn/ru of same old path, trailing slash)",
          not bad, "; ".join(bad[:4]))


# ---------- R08/R09 目标真页存在且不成环 ----------
def r08_targets():
    missing, loops = [], []
    for old, target, _ti, _k in rg.MAPPING:
        for lang in rg.STUB_LANGS:
            f = rg.stub_file(old, lang)
            tgt = rg.stub_target(old, target, lang)
            if not rg.real_page_for(tgt).exists():
                missing.append(f"{f} -> {tgt}")
            if is_stub_path(tgt.lstrip("/")):
                loops.append(f"{f} -> {tgt}")
    check("R08 every stub refresh target is a real repo page (no dead targets)",
          not missing, f"{len(missing)} dead: {missing[:5]}")
    check("R09 no stub redirects to another stub (no loops/chains)",
          not loops, str(loops[:5]))


# ---------- R10 canonical 域名 / 无 staging 残留 ----------
def r10_domain():
    bad, gh = [], []
    for f in STUB_FILES:
        c = read_stub(f)
        if c is None:
            continue
        if not re.findall(r'<link rel="canonical" href="' + re.escape(DOMAIN) + r'/', c):
            bad.append(f)
        if "github.io" in c:
            gh.append(f)
    check("R10 stub canonicals all on https://www.summed-medtech.com/, zero github.io residue",
          not bad and not gh, f"wrong-domain: {bad[:4]} github.io: {gh[:4]}")


# ---------- R11 title 统一 ----------
def r11_title():
    want = f"<title>{TITLE}</title>"
    bad = [f for f in STUB_FILES
           if (c := read_stub(f)) is not None and want not in c]
    check("R11 every stub title is exactly 'Redirecting — Summed Medtech' (uniform, EN)",
          not bad, f"{len(bad)} bad: {bad[:6]}")


# ---------- R12 真实页面不得链接进 stub 集合 ----------
def r12_real_pages(have):
    real = [r for r in have if r not in STUB_FILES]
    hits = []
    for rel in real:
        for href in re.findall(r'href="([^"]+)"', (ROOT / rel).read_text(encoding="utf-8")):
            if is_stub_path(resolve_href(rel, href)):
                hits.append(f"{rel} -> {href}")
    check("R12 no real page links into the stub set (all site links go to real paths)",
          not hits, f"{len(hits)}: {hits[:5]}")


# ---------- R13 大小写抽查 ----------
def r13_case():
    mapped = {old for old, _t, _ti, _k in rg.MAPPING}
    bad = []
    for name in CASE_SAMPLES:
        c = read_stub(rg.stub_file(name))
        if name not in mapped:
            bad.append(f"{name}: not in MAPPING verbatim")
        elif c is None or f"/{name}/" not in c:
            bad.append(f"{name}: canonical/hreflang lacks exact-case /{name}/")
        else:
            # git 索引/未跟踪清单存的是精确字节大小写，整表精确行匹配才是大小写铁证
            ls = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                                capture_output=True, text=True)
            if f"{name}/index.html" not in ls.stdout.splitlines():
                bad.append(f"{name}: git index lacks exact-case {name}/index.html")
    check("R13 case sampling verbatim per mapping: Injectionpen / Multtipen1 / ElectronicDDS (MAPPING + canonical + git index)",
          not bad, f"case-mismatch or missing: {bad}")


# ---------- R14 manifest 与 gate-all 跳过清单一致 ----------
def r14_manifest():
    mf = ROOT / "docs/geo/redirect-manifest.txt"
    if not mf.is_file():
        check("R14 redirect-manifest.txt exists and equals the 144 stub paths", False, "manifest missing")
        return
    got = [l.strip() for l in mf.read_text(encoding="utf-8").splitlines() if l.strip()]
    want = sorted("./" + f for f in STUB_FILES)
    check("R14 redirect-manifest.txt exactly lists the 144 stub paths (gate-all skip list)",
          sorted(got) == want, f"manifest {len(got)} lines, diff: {sorted(set(got) ^ set(want))[:6]}")


def main():
    have = scope_html()
    n_disk = sum(1 for f in STUB_FILES if f in get_scope())
    print(f"redirect-checks @ {ROOT} — {n_disk}/{len(STUB_FILES)} stubs on disk "
          f"(+{len(STUB_FILES) - n_disk} via git index), {len(have)} html files in scope\n")
    r01_dirs()
    r02_twins()
    r03_exact_set(have)
    r04_refresh()
    r05_canonical()
    r06_js()
    r07_hreflang()
    r08_targets()
    r10_domain()
    r11_title()
    r12_real_pages(have)
    r13_case()
    r14_manifest()
    print(f"\n== REDIRECT-CHECKS: {'ALL PASS' if not failures else f'{len(failures)} CHECK(S) FAILED'} "
          f"({passed} passed) ==")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
