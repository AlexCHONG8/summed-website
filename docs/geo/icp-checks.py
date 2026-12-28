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
        if FOOTER_MARK in t and "浙江森迈医疗科技有限公司" not in t:
            cn_bad.append(rel)
    check("T07 CN 页脚保留中文版权行", not cn_bad, "缺: {}".format(cn_bad[:5]))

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
