#!/usr/bin/env bash
# indexnow-submit.sh — 向 IndexNow (Bing/Yandex 等) 推送 sitemap 全部 URL
# 用法: bash tools/indexnow-submit.sh [sitemap-url]
# 前置: 站点根目录已放 indexnow-<KEY>.txt；KEY 从该文件名读出
# 退出码: 0 = 全部 200/202；1 = 有失败
set -uo pipefail
cd "$(dirname "$0")/.."
SITEMAP="${1:-https://www.summed-medtech.com/sitemap.xml}"
KEYFILE=$(ls indexnow-*.txt 2>/dev/null | head -1)
if [ -z "$KEYFILE" ]; then echo "FAIL: 找不到 indexnow-<KEY>.txt（站点根目录）"; exit 1; fi
KEY=$(cat "$KEYFILE")
echo "IndexNow key=$KEY  sitemap=$SITEMAP"

# 从 sitemap 取全部 <loc>
URLS=$(curl -s --max-time 30 -A 'Mozilla/5.0' "$SITEMAP" | grep -oE '<loc>[^<]+</loc>' | sed 's/<loc>//;s|</loc>||')
COUNT=$(printf '%s\n' "$URLS" | grep -c .)
echo "待推送 URL 数: $COUNT"

fail=0
printf '%s\n' "$URLS" | while read -r u; do
  [ -z "$u" ] && continue
  code=$(curl -s -o /tmp/indexnow-resp.txt -w '%{http_code}' --max-time 20 -X POST "https://api.indexnow.org/indexnow" \
    -H 'Content-Type: application/json; charset=utf-8' \
    -H "X-IndexNow-Key: $KEY" \
    -d "{\"host\":\"www.summed-medtech.com\",\"key\":\"$KEY\",\"url\":\"$u\",\"keyLocation\":\"https://www.summed-medtech.com/indexnow-${KEY}.txt\"}")
  printf '%s %s\n' "$code" "$u"
  case "$code" in 200|202) ;; *) fail=1 ;; esac
done | tee /tmp/indexnow-submit.log

BAD=$(grep -vcE '^(200|202) ' /tmp/indexnow-submit.log || true)
echo "--- IndexNow 提交完成: 非 200/202 行数 = $BAD ---"
[ "$BAD" = "0" ] && exit 0 || exit 1
