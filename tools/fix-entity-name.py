#!/usr/bin/env python3
"""法律主体名统一（2026-12-29）

背景：全树 229 份在用商务文件（NDA / DHF / 合同 / BD 文档）用的中文主体名是
      「浙江森迈合创医疗科技有限公司」（真源：02_LisaLucy-Simject/Commercial/templates/company-info.md，
      合同抬头 = 开票主体 = 银行开户名 = AGENTS.md）。
      官网 13 处写成「浙江森迈医疗科技有限公司」（漏「合创」）—— 该写法在整个 Summed 树里
      只出现在 3 份 legacy/trash 的 DHF 模板里，判定为抄写笔误。
      JSON-LD 的 alternateName 又写成「浙江森迈合创医疗有限公司」（漏「科技」）—— 第三个变体。

做三件事，幂等：
  1. 全站 `浙江森迈医疗科技有限公司` → `浙江森迈合创医疗科技有限公司`
  2. JSON-LD `alternateName` → `浙江森迈合创医疗科技有限公司`
  3. Organization JSON-LD 加 `legalName` 字段（AI 引擎实体锚点）

用法： python3 tools/fix-entity-name.py [--dry-run]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

LEGAL_CN = "浙江森迈合创医疗科技有限公司"
STALE_CN = "浙江森迈医疗科技有限公司"          # 漏「合创」
STALE_ALT = "浙江森迈合创医疗有限公司"          # 漏「科技」

NAME_LINE = '      "name": "Summed Medtech",\n'
LEGAL_LINE = '      "legalName": "{}",\n'.format(LEGAL_CN)


def target_files():
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("docs/", "plans/")):
            continue
        out.append((rel, p))
    return out


def main():
    dry = "--dry-run" in sys.argv
    changed = []
    stats = {"stale_name": 0, "stale_alt": 0, "legal_added": 0}
    for rel, p in target_files():
        t = p.read_text(encoding="utf-8", errors="replace")
        orig = t

        stats["stale_name"] += t.count(STALE_CN)
        t = t.replace(STALE_CN, LEGAL_CN)

        stats["stale_alt"] += t.count(STALE_ALT)
        t = t.replace(STALE_ALT, LEGAL_CN)

        # Organization 块里加 legalName（只在还没有 legalName 时加，避免重复）
        # 注意：Brand 块里也有 "name": "Summed Medtech"，必须只改 Organization 块内的那个
        out_parts = []
        pos = 0
        while True:
            m = re.search(r'"@type":\s*"Organization"', t[pos:])
            if not m:
                out_parts.append(t[pos:])
                break
            start = pos + m.start()
            # 找这个 Organization 块里第一处 "name": "Summed Medtech",
            nm = re.compile(r'([ \t]*)"name":\s*"Summed Medtech",').search(t, start)
            out_parts.append(t[pos:start])
            if nm and '"legalName"' not in t[start:nm.end() + 400]:
                out_parts.append(t[start:nm.end()])
                out_parts.append('\n{}"legalName": "{}",'.format(nm.group(1), LEGAL_CN))
                stats["legal_added"] += 1
                pos = nm.end()
            else:
                out_parts.append(t[start:nm.end()] if nm else t[start:start])
                pos = nm.end() if nm else start
        t = "".join(out_parts)

        if t != orig:
            changed.append(rel)
            if not dry:
                p.write_text(t, encoding="utf-8")
    print("mode: {}".format("DRY-RUN" if dry else "WRITE"))
    print("stats: {}".format(stats))
    print("changed {} file(s)".format(len(changed)))
    for r in changed:
        print("  " + r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
