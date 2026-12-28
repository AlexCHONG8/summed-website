#!/usr/bin/env bash
# fix-case-collision.sh — 修复大小写不敏感卷上的 Contact/ ↔ contact/ 同名冲突
#
# 背景（2026-12-29 实测，APFS 大小写不敏感）：
#   git 树里同时存在 6 条路径，分 3 组冲突：
#     Contact/index.html   ← 旧站 /Contact 的 301 stub（部署需要，Linux 大小写敏感可共存）
#     contact/index.html   ← 新站真实联系页
#     cn/Contact/index.html ↔ cn/contact/index.html
#     ru/Contact/index.html ↔ ru/contact/index.html
#   任何 checkout / merge / pull 把 Contact/ 写到磁盘时，会直接覆盖磁盘上的 contact/
#   → 真实联系页内容被 stub 顶掉，gate-all / geo-checks / redirect-checks 三门同时变红。
#
# 处置（与 docs/geo/redirect-gen.py 的 stage_via_git 配套）：
#   1) 大写 stub 路径设 --skip-worktree → git 永不在磁盘上物化它（只在 git 树里，部署照常生效）
#   2) 小写真实页从 git 索引还原到磁盘 → 磁盘恢复正确内容
#
# 用法: bash tools/fix-case-collision.sh [--check]
#   --check 只报告状态不改文件（退出 0 = 磁盘正确；1 = 冲突存在）
set -uo pipefail
cd "$(dirname "$0")/.."

CHECK_ONLY=0
[ "${1:-}" = "--check" ] && CHECK_ONLY=1

# 大写 stub（只在 git 树） ↔ 小写真实页（落磁盘）
PAIRS=(
  "Contact/index.html|contact/index.html"
  "cn/Contact/index.html|cn/contact/index.html"
  "ru/Contact/index.html|ru/contact/index.html"
)

fail=0
for pair in "${PAIRS[@]}"; do
  STUB="${pair%%|*}"; REAL="${pair##*|}"

  # 1) stub 设 skip-worktree
  if [ "$CHECK_ONLY" = "0" ]; then
    git update-index --skip-worktree "$STUB" 2>/dev/null
  fi
  FLAG=$(git ls-files -v "$STUB" 2>/dev/null | awk '{print $1}')

  # 2) 真实页从索引还原到磁盘
  if [ "$CHECK_ONLY" = "0" ]; then
    git cat-file blob ":$REAL" > "$REAL" 2>/dev/null
  fi

  DISK_TITLE=$(grep -m1 -o '<title>[^<]*</title>' "$REAL" 2>/dev/null | sed 's/<[^>]*>//g')
  STUB_TITLE=$(git cat-file blob ":$STUB" 2>/dev/null | grep -m1 -o '<title>[^<]*</title>' | sed 's/<[^>]*>//g')
  STUB_IN_INDEX=$(git cat-file -e ":$STUB" 2>/dev/null && echo yes || echo no)

  if [ "${FLAG}" = "S" ] && [ "${STUB_IN_INDEX}" = "yes" ] && [ "${DISK_TITLE}" != "${STUB_TITLE}" ]; then
    echo "[OK]   ${REAL} = ${DISK_TITLE} | ${STUB} 仅在 git 树 (flag=${FLAG})"
  else
    echo "[FIX]  ${REAL} = ${DISK_TITLE} | ${STUB} flag=${FLAG} in_index=${STUB_IN_INDEX}"
    fail=1
  fi
done

if [ "$CHECK_ONLY" = "1" ]; then
  [ "$fail" = "0" ] && echo "CASE-COLLISION: OK (3 pairs clean)" || echo "CASE-COLLISION: BROKEN"
  exit "$fail"
fi
echo "--- 已修复（git 树未改动，只修磁盘与 index 标志）---"
exit 0
