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
FOOTER_MARK = 'class="footer-legal"'

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def html_files():
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("docs/", "plans/")):
            continue
        out.append((rel, p))
    return out


def read(p):
    return p.read_text(encoding="utf-8", errors="replace")


def main():
    files = html_files()
    check("T00 文件清单非空", len(files) > 0, "{} 个 html".format(len(files)))

    # T01 占位符清零
    bad = [rel for rel, p in files if PLACEHOLDER in read(p)]
    check("T01 无假备案号占位符", not bad, "残留: {}".format(bad[:5]))

    # T02 / T03 页脚 ICP
    missing, wrong, n_footer = [], [], 0
    icp_re = re.compile(
        r'<a[^>]+href="' + re.escape(ICP_LINK) + r'"[^>]*>\s*' + re.escape(ICP_NO)
    )
    for rel, p in files:
        t = read(p)
        if FOOTER_MARK not in t:
            continue
        n_footer += 1
        if ICP_LINK not in t or ICP_NO not in t:
            missing.append(rel)
        elif not icp_re.search(t):
            wrong.append(rel)
    check("T02 每个 footer-legal 都有 ICP 链接", not missing, "缺: {}".format(missing[:5]))
    check("T03 ICP 链接与号码格式正确", not wrong, "格式错: {}".format(wrong[:5]))
    check("T03b footer-legal 页面数 = 43", n_footer == 43, "实际 {}".format(n_footer))

    # T04 EN/RU 法律主体全称
    no_legal = []
    for rel, p in files:
        t = read(p)
        if FOOTER_MARK not in t or rel.startswith("cn/"):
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

    # T06 Shanghai 表述
    sh = []
    for rel, p in files:
        t = read(p)
        for m in re.finditer(r"Shanghai", t):
            seg = t[max(0, m.start() - 120): m.start() + 120]
            if "Changning" in seg or "Tianshan" in seg:
                sh.append("{}:{}".format(rel, seg[:80]))
    check("T06 全站无 Shanghai 公司地址表述", not sh, "残留: {}".format(sh[:5]))

    # T07 CN 版权行
    cn_bad = []
    for rel, p in files:
        if not rel.startswith("cn/"):
            continue
        t = read(p)
        if FOOTER_MARK in t and LEGAL_CN not in t:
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
    for rel, p in files:
        t = read(p)
        for m in re.finditer(r'"@type":\s*"Organization"', t):
            n_org += 1
            seg = t[m.start(): m.start() + 600]
            if '"legalName"' not in seg:
                org_no_legal.append(rel)
    check("T09 Organization JSON-LD 均带 legalName", not org_no_legal,
          "缺: {}".format(sorted(set(org_no_legal))[:5]))
    check("T09b Organization 块数 = 18", n_org == 18, "实际 {}".format(n_org))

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
