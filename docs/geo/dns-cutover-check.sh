#!/usr/bin/env bash
# dns-cutover-check.sh — 生产 DNS 切换前后验收（Hunter 用）
# 用法: bash docs/geo/dns-cutover-check.sh pre|post
# 退出码: 0 = 全绿; 1 = 有 FAIL
set -uo pipefail
MODE="${1:-post}"
HOST="www.summed-medtech.com"
APEX="summed-medtech.com"
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
PASS=0; FAIL=0
ok(){ printf 'PASS  %s\n' "$1"; PASS=$((PASS+1)); }
no(){ printf 'FAIL  %s\n' "$1"; FAIL=$((FAIL+1)); }

code(){ curl -s -o /dev/null -w '%{http_code}' --max-time 20 -A "$UA" "$1"; }
loc(){ curl -s -o /dev/null -w '%{redirect_url}' --max-time 20 -A "$UA" "$1"; }
body(){ curl -s --max-time 20 -A "$UA" "$1"; }

echo "=== dns-cutover-check mode=$MODE host=$HOST ==="

if [ "$MODE" = "pre" ]; then
  c=$(code "https://$HOST/");  [ "$c" = "200" ] && ok "旧站 $HOST 200 (现 $c)" || no "旧站 $HOST 非 200 ($c)"
  b=$(body "https://$HOST/Injectionpen"); echo "$b" | grep -qi 'Injection pen' && ok "旧站 /Injectionpen 仍 200" || no "旧站 /Injectionpen 已失效"
  mx=$(dig +short MX "$APEX" @dns15.hichina.com | tr '\n' ' ')
  echo "$mx" | grep -q 'mxbiz1.qq.com' && ok "MX 仍在腾讯企业邮 ($mx)" || no "MX 异常 ($mx)"
  echo "--- pre 结束: PASS=$PASS FAIL=$FAIL ---"; [ "$FAIL" = "0" ] || exit 1; exit 0
fi

# ---- post ----
c=$(code "https://$HOST/"); [ "$c" = "200" ] && ok "新站 $HOST 200" || no "新站 $HOST 非 200 ($c)"
b=$(body "https://$HOST/")
echo "$b" | grep -qi 'Anji' && ok "正文含 Anji" || no "正文不含 Anji"
echo "$b" | grep -qi 'Shanghai' && no "正文仍含 Shanghai" || ok "正文无 Shanghai"

r=$(loc "https://$APEX/"); echo "$r" | grep -q "^https://$HOST" && ok "apex 301 → $HOST ($r)" || no "apex 未跳 www ($r)"

c=$(code "https://$HOST/robots.txt"); [ "$c" = "200" ] && ok "robots.txt 200" || no "robots.txt $c"
rb=$(body "https://$HOST/robots.txt")
for bot in OAI-SearchBot PerplexityBot Googlebot Bingbot; do
  echo "$rb" | grep -qi "$bot" && ok "robots 放行 $bot" || no "robots 未提 $bot"
done

c=$(code "https://$HOST/sitemap.xml"); [ "$c" = "200" ] && ok "sitemap.xml 200" || no "sitemap.xml $c"
n=$(body "https://$HOST/sitemap.xml" | grep -c '<loc>'); [ "${n:-0}" -ge 30 ] && ok "sitemap URL $n 条 (>=30)" || no "sitemap URL 仅 ${n:-0} 条"

# 旧 48 条 URL → 必须命中重定向页
OLD="/ /SummedMedTechHome /OurProduct /Product /Injectionpen /Injectionaid /ElectronicDDS /simject /simject1 /Multtipen /Multtipen1 /syrpen /esyrpen /esyrpen1 /syrpen1 /esimject /esimject1 /SimjectEpi /AboutSummed /AboutUs /Contact /ContactUs /SummedNews /New /Recruitment /Recruitment1"
NEWS="1464481 1464562 1464601 2384122 5742230 6192101 6361555 6466983 6997410 7658336 7698331 7726902 7804495 7979302 8399508 8516509 10746787 10752465 11439056 11439112 11439248 11439257 11440447"
miss=0; tot=0
for p in $OLD; do
  [ "$p" = "/" ] && continue
  tot=$((tot+1))
  rb=$(body "https://$HOST$p")
  if ! echo "$rb" | grep -qi 'http-equiv="refresh"'; then miss=$((miss+1)); echo "  MISS $p"; fi
done
for id in $NEWS; do
  tot=$((tot+1))
  rb=$(body "https://$HOST/newsinfo/$id.html")
  echo "$rb" | grep -qi 'http-equiv="refresh"' || { miss=$((miss+1)); echo "  MISS /newsinfo/$id.html"; }
done
[ "$miss" = "0" ] && ok "旧 URL 重定向命中 $tot/$tot" || no "旧 URL 重定向缺 $miss 条 (共 $tot)"

c=$(code "https://$HOST/answers/pen-injector-oem-faq-12-questions/"); [ "$c" = "200" ] && ok "Answer Hub FAQ 页 200" || no "Answer Hub FAQ 页 $c"

mx=$(dig +short MX "$APEX" @dns15.hichina.com | tr '\n' ' ')
echo "$mx" | grep -q 'mxbiz1.qq.com' && ok "MX 仍为腾讯企业邮" || no "MX 异常 ($mx)"
spf=$(dig +short TXT "$APEX" @dns15.hichina.com | tr '\n' ' ')
echo "$spf" | grep -q 'spf.mail.qq.com' && ok "SPF 未被动" || no "SPF 异常 ($spf)"

echo "--- post 结束: PASS=$PASS FAIL=$FAIL ---"
[ "$FAIL" = "0" ] || exit 1
exit 0
