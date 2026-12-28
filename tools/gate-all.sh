#!/bin/bash
# gate-all.sh — run check_site.py over every HTML page; exit 1 on any failure
cd "$(dirname "$0")/.."
fail=0
# geo-redirects: 静态跳转 stub 页按清单跳过（meta 0s 跳走会让 check_site 判 EMPTY）。
# 清单 docs/geo/redirect-manifest.txt 由 redirect-gen.py 生成、redirect-checks.py R14 校验；
# 双保险: 仅当文件 title 确为 stub 模板才跳过，清单过期误指真页时仍正常测量。
MANIFEST="docs/geo/redirect-manifest.txt"
while IFS= read -r f; do
  if [ -f "$MANIFEST" ] && grep -qxF "$f" "$MANIFEST" \
     && grep -q "<title>Redirecting — Summed Medtech</title>" "$f"; then
    echo "[skip] redirect stub $f"
    continue
  fi
  echo "== $f"
  /usr/bin/python3 tools/check_site.py "$f" | tail -1 | grep -q "ALL PASS" || { echo "GATE FAILED: $f"; fail=1; }
done < <(find . -name "*.html" -not -path "./.superpowers/*" -not -path "./tools/fixtures/*" | sort)
# geo-icp: 备案号 / 法律主体消歧断言（防占位符回流、防台湾地址混入）
python3 docs/geo/icp-checks.py | tail -1 | grep -q "ALL PASS" || { echo "GATE FAILED: icp-checks"; fail=1; }
[ "$fail" -eq 0 ] && echo "GATE-ALL: ALL PASS" || echo "GATE-ALL: FAILED"
exit $fail
