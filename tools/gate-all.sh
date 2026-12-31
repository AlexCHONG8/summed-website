#!/bin/bash
# gate-all.sh — run check_site.py over every HTML page + the four static checkers; exit 1 on any failure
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
# 2026-12-31: brand/、redesign-20261230/、plans/、vote/ 为辅助工作目录（品牌稿/改版草稿/台账/内部选稿工具），
# 非 Pages 交付面，不进逐页渲染门（与 geo-checks.py 的 SITE_DIR_EXCLUDE 同口径）。
done < <(find . -name "*.html" -not -path "./.superpowers/*" -not -path "./tools/fixtures/*" \
             -not -path "./brand/*" -not -path "./redesign-20261230/*" -not -path "./plans/*" \
             -not -path "./vote/*" | sort)

# ---- 五道静态门（2026-12-29 复审后补齐；2026-12-31 增 jsonld-audit）----
# 此前只有 icp-checks 接入 gate-all，geo-checks / redirect-checks 从未跑过 →
# 「上海时期表述」「canonical 双斜杠」「死链」「sitemap 覆盖」全部逃逸出唯一入口。
# 现在四门全接：任何一道红 → GATE-ALL: FAILED → 退出码 1。
run_gate () {
  local script="$1" label="$2"
  local out
  out="$(/usr/bin/python3 "$script" 2>&1)"
  local rc=$?
  echo "$out" | tail -1
  if [ $rc -ne 0 ] || ! echo "$out" | tail -1 | grep -q "ALL PASS"; then
    echo "GATE FAILED: $label"
    echo "$out" | grep "^\[FAIL\]" | head -8
    fail=1
  fi
}
run_gate docs/geo/icp-checks.py     icp-checks      # 备案号 / 法律主体消歧 / 台湾·上海残留
run_gate docs/geo/geo-checks.py     geo-checks      # canonical / hreflang / sitemap / 禁词 / Answer Hub / llms.txt
run_gate docs/geo/jsonld-audit.py   jsonld-audit    # JSON-LD 深审: @type/@id/主体一致性/字符串层禁词
run_gate docs/geo/redirect-checks.py redirect-checks # 144 跳转 stub 的大小写与清单一致性

[ "$fail" -eq 0 ] && echo "GATE-ALL: ALL PASS" || echo "GATE-ALL: FAILED"
exit $fail
