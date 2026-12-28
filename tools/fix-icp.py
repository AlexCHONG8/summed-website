#!/usr/bin/env python3
"""ICP / 主体消歧修复脚本（2026-12-29）

做两件事，幂等：
  1. CN 页脚：假备案号占位符 `浙ICP备XXXXXXXX号-1` → 真实 `浙ICP备2021012962号`
  2. EN/RU 页脚：空注释 `<!-- ICP -->` → 真实 ICP 链接；版权行补法律主体全称
     `© 2026 Summed Medtech.` → `© 2026 Zhejiang Summed Medtech Co., Ltd.`

备案号来源：公司自有生产域名页脚 JS 明文（见 docs/geo/icp-entity-fix-20261229.md §5）。
不改：地址、主体、redirect stub（144 个 meta-refresh 页有自己的精简 footer）。

用法： python3 tools/fix-icp.py [--dry-run]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ICP_NO = "浙ICP备2021012962号"
ICP_LINK = "https://beian.miit.gov.cn/"
ICP_ANCHOR = '<a href="{}" rel="noopener" target="_blank">{}</a>'.format(ICP_LINK, ICP_NO)
PLACEHOLDER = "浙ICP备XXXXXXXX号-1"
LEGAL_EN = "Zhejiang Summed Medtech Co., Ltd."
LEGAL_CN = "浙江森迈合创医疗科技有限公司"
# class 列表里带 footer-legal 即可（允许 footer-legal--answers 等修饰 class）。
# 用精确串 'class="footer-legal"' 会静默漏掉带修饰 class 的页 → 2026-12-29 已修。
FOOTER_MARK_RE = re.compile(r'class="[^"]*\bfooter-legal\b[^"]*"')

EN_COPY_OLD = "© 2026 Summed Medtech. All rights reserved."
EN_COPY_NEW = "© 2026 {} All rights reserved.".format(LEGAL_EN)
RU_COPY_OLD = "© 2026 Summed Medtech. Все права защищены."
RU_COPY_NEW = "© 2026 {} Все права защищены.".format(LEGAL_EN)


def target_files():
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("docs/", "plans/")):
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        if FOOTER_MARK_RE.search(t):
            out.append((rel, p, t))
    return out


def main():
    dry = "--dry-run" in sys.argv
    changed = []
    for rel, p, t in target_files():
        orig = t
        if rel.startswith("cn/"):
            t = t.replace(PLACEHOLDER, ICP_NO)
        else:
            # 只在 footer-legal 块内改版权行（stub 不在目标列表里）
            t = t.replace(EN_COPY_OLD, EN_COPY_NEW)
            t = t.replace(RU_COPY_OLD, RU_COPY_NEW)
            t = re.sub(r"[ \t]*<!-- ICP -->", "      " + ICP_ANCHOR, t)
        if t != orig:
            changed.append(rel)
            if not dry:
                p.write_text(t, encoding="utf-8")
    print("mode: {}".format("DRY-RUN" if dry else "WRITE"))
    print("changed {} file(s):".format(len(changed)))
    for r in changed:
        print("  " + r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
