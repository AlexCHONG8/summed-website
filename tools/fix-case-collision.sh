#!/usr/bin/env bash
# fix-case-collision.sh — auto-discover and repair case-insensitive path collisions
#
# APFS (case-insensitive) cannot keep two tracked paths that differ only by case
# as separate files. The git tree must keep both (Linux deploy + legacy 301
# stubs); the working tree must keep the lowercase canonical page and never let
# the uppercase stub overwrite it.
#
# Discovery: every tracked path/ancestor directory is grouped by lowercase form.
# Any group with more than one spelling is a collision. The all-lowercase member
# is canonical; all other spellings are non-canonical variants.
#
# Usage: bash tools/fix-case-collision.sh [--check]
#   --check  read-only; exit 0 only if disk directory casing, canonical file
#            contents, and skip-worktree flags are all correct
#   default  normalise disk directory casing, restore canonical pages from the
#            index, and mark non-canonical variant files skip-worktree
set -uo pipefail
cd "$(dirname "$0")/.."

CHECK_ONLY=0
case "${1:-}" in
  "") ;;
  --check) CHECK_ONLY=1 ;;
  *) echo "usage: $0 [--check]" >&2; exit 2 ;;
esac

python3 - "$CHECK_ONLY" <<'PY'
import collections
import os
import posixpath
import subprocess
import sys
import uuid

CHECK_ONLY = sys.argv[1] == '1'
ROOT = os.getcwd()


def git(*args, check=True):
    return subprocess.run(['git', *args], capture_output=True, check=check)


def tracked_paths():
    out = git('ls-files', '-z').stdout.decode('utf-8')
    return [p for p in out.split('\0') if p]


def tracked_flags():
    out = git('ls-files', '-v', '-z').stdout.decode('utf-8')
    flags = {}
    for entry in out.split('\0'):
        if not entry:
            continue
        # format: "<flag> <path>"
        flags[entry[2:]] = entry[0]
    return flags


def ancestors(rel):
    parts = rel.split('/')[:-1]
    return ['/'.join(parts[:i]) for i in range(1, len(parts) + 1)]


def discover(paths):
    by_lower_file = collections.defaultdict(set)
    for p in paths:
        by_lower_file[p.lower()].add(p)
    file_items = []
    canonical_file_paths = set()
    variant_file_paths = set()
    for lower, group in sorted(by_lower_file.items()):
        if len(group) < 2:
            continue
        canon = sorted(p for p in group if p == p.lower())
        if len(canon) != 1:
            raise RuntimeError(f'no unique lowercase canonical path for collision group: {sorted(group)}')
        variants = sorted(p for p in group if p != canon[0])
        file_items.append({'canonical': canon[0], 'variants': variants})
        canonical_file_paths.add(canon[0])
        variant_file_paths.update(variants)

    by_lower_dir = collections.defaultdict(set)
    for p in paths:
        for d in ancestors(p):
            by_lower_dir[d.lower()].add(d)
    dir_groups = []
    for lower, spellings in sorted(by_lower_dir.items()):
        if len(spellings) < 2:
            continue
        canon = sorted(d for d in spellings if d == d.lower())
        if len(canon) != 1:
            raise RuntimeError(f'no unique lowercase canonical directory for collision group: {sorted(spellings)}')
        variants = sorted(d for d in spellings if d != canon[0])
        dir_groups.append({'canonical': canon[0], 'variants': variants})

    # Files belonging to colliding directories.
    dir_canonical_files = set()
    dir_variant_files = set()
    for dg in dir_groups:
        c = dg['canonical']
        for p in paths:
            if p.startswith(c + '/'):
                dir_canonical_files.add(p)
        for v in dg['variants']:
            for p in paths:
                if p.startswith(v + '/'):
                    dir_variant_files.add(p)
    canonical_file_paths |= (dir_canonical_files - variant_file_paths)
    variant_file_paths |= (dir_variant_files - canonical_file_paths)

    canonical_dirs = set()
    for item in file_items:
        canonical_dirs.update(ancestors(item['canonical']))
    for dg in dir_groups:
        canonical_dirs.add(dg['canonical'])
        canonical_dirs.update(ancestors(dg['canonical']))

    # A directory collision is reported as its own work item only when it adds
    # variant files not already covered by a file-path collision.
    extra_dir_items = []
    file_canonical_paths = {item['canonical'] for item in file_items}
    for dg in dir_groups:
        d_variants = {p for p in dir_variant_files if any(p.startswith(v + '/') for v in dg['variants'])}
        covered_variants = d_variants & {v for item in file_items for v in item['variants']}
        has_file_item = any(p.startswith(dg['canonical'] + '/') for p in file_canonical_paths)
        if d_variants - covered_variants or not has_file_item:
            extra_dir_items.append(dg)

    return {
        'file_items': file_items,
        'dir_groups': dir_groups,
        'extra_dir_items': extra_dir_items,
        'canonical_files': sorted(canonical_file_paths),
        'variant_files': sorted(variant_file_paths),
        'canonical_dirs': sorted(canonical_dirs),
    }


def disk_dir_mismatches(rel_dir):
    cur = ROOT
    actual_parts = []
    issues = []
    for comp in rel_dir.split('/'):
        try:
            entries = [e for e in os.listdir(cur)
                       if os.path.isdir(os.path.join(cur, e)) and e.lower() == comp.lower()]
        except FileNotFoundError:
            entries = []
        if not entries:
            issues.append(f'directory casing mismatch: missing parent for "{rel_dir}" at "{"/".join(actual_parts)}/{comp}"')
            return issues
        actual = sorted(entries)[0]
        if actual != comp:
            issues.append(f'directory casing mismatch: expected "{comp}" under "{"/".join(actual_parts) or "."}", disk has "{actual}"')
        actual_parts.append(actual)
        cur = os.path.join(cur, actual)
    return issues


def normalize_dir(rel_dir):
    cur = ROOT
    for comp in rel_dir.split('/'):
        entries = [e for e in os.listdir(cur)
                   if os.path.isdir(os.path.join(cur, e)) and e.lower() == comp.lower()]
        if not entries:
            target = os.path.join(cur, comp)
            os.makedirs(target, exist_ok=True)
            cur = target
            continue
        actual = sorted(entries)[0]
        if actual != comp:
            tmp = os.path.join(cur, f'.casefix-{os.getpid()}-{uuid.uuid4().hex[:8]}')
            os.rename(os.path.join(cur, actual), tmp)
            os.rename(tmp, os.path.join(cur, comp))
            actual = comp
        cur = os.path.join(cur, actual)


def index_blob(path):
    return git('cat-file', 'blob', f':{path}').stdout


def file_issues(path, expect_skip, flags):
    issues = []
    flag = flags.get(path)
    if flag is None:
        issues.append(f'not in index: {path}')
    if expect_skip:
        if flag != 'S':
            issues.append(f'variant not skip-worktree: {path} (flag={flag})')
    else:
        if flag in ('S', 's'):
            issues.append(f'canonical has skip-worktree: {path} (flag={flag})')
        disk = os.path.join(ROOT, *path.split('/'))
        if not os.path.isfile(disk):
            issues.append(f'canonical file missing on disk: {path}')
        else:
            with open(disk, 'rb') as fh:
                disk_bytes = fh.read()
            try:
                idx_bytes = index_blob(path)
            except subprocess.CalledProcessError:
                idx_bytes = None
            if disk_bytes != idx_bytes:
                issues.append(f'canonical content differs from index blob: {path}')
    return issues


def check_state(data, flags):
    lines = []
    fail = 0
    for item in data['file_items']:
        issues = []
        parent = posixpath.dirname(item['canonical'])
        if parent:
            issues += disk_dir_mismatches(parent)
        issues += file_issues(item['canonical'], False, flags)
        for v in item['variants']:
            issues += file_issues(v, True, flags)
        if issues:
            fail = 1
            lines.append(f"[FIX]  {item['canonical']} | variants: {', '.join(item['variants'])} — {'; '.join(issues)}")
        else:
            lines.append(f"[OK]   {item['canonical']} canonical on disk; variant(s) in git tree only: {', '.join(item['variants'])}")

    for dg in data['extra_dir_items']:
        issues = disk_dir_mismatches(dg['canonical'])
        d_variants = sorted(p for p in data['variant_files']
                            if any(p.startswith(v + '/') for v in dg['variants']))
        for p in d_variants:
            issues += file_issues(p, True, flags)
        d_canon = sorted(p for p in data['canonical_files']
                         if p.startswith(dg['canonical'] + '/'))
        for p in d_canon:
            issues += file_issues(p, False, flags)
        if issues:
            fail = 1
            lines.append(f"[FIX]  {dg['canonical']}/ | variant dir(s): {', '.join(dg['variants'])} — {'; '.join(issues)}")
        else:
            lines.append(f"[OK]   {dg['canonical']}/ canonical on disk; variant dir(s) in git tree only: {', '.join(dg['variants'])}")

    # Anything not covered by an item line still has to satisfy its constraint.
    covered = set()
    for item in data['file_items']:
        covered.add(item['canonical']); covered.update(item['variants'])
    for dg in data['extra_dir_items']:
        covered.update(p for p in data['variant_files'] if any(p.startswith(v + '/') for v in dg['variants']))
        covered.update(p for p in data['canonical_files'] if p.startswith(dg['canonical'] + '/'))
    for p in data['canonical_files']:
        if p in covered:
            continue
        issues = file_issues(p, False, flags)
        if issues:
            fail = 1
            lines.append(f"[FIX]  {p} — {'; '.join(issues)}")
    for p in data['variant_files']:
        if p in covered:
            continue
        issues = file_issues(p, True, flags)
        if issues:
            fail = 1
            lines.append(f"[FIX]  {p} — {'; '.join(issues)}")
    for d in data['canonical_dirs']:
        issues = disk_dir_mismatches(d)
        if issues:
            fail = 1
            lines.append(f"[FIX]  {d}/ — {'; '.join(issues)}")
    return fail, lines


def main():
    try:
        paths = tracked_paths()
        data = discover(paths)
    except RuntimeError as exc:
        print(f'[ERROR] {exc}')
        print('CASE-COLLISION: BROKEN')
        return 1

    flags = tracked_flags()
    if CHECK_ONLY:
        fail, lines = check_state(data, flags)
        for line in lines:
            print(line)
        n = len(data['file_items']) + len(data['extra_dir_items'])
        if fail:
            print('CASE-COLLISION: BROKEN')
            return 1
        print(f'CASE-COLLISION: OK ({n} pair{"s" if n != 1 else ""} clean)')
        return 0

    # Fix mode: normalize canonical directory casing first, then restore
    # canonical pages and mark all variant paths skip-worktree.
    try:
        for d in data['canonical_dirs']:
            normalize_dir(d)
        for p in data['variant_files']:
            git('update-index', '--skip-worktree', '--', p)
        for p in data['canonical_files']:
            git('update-index', '--no-skip-worktree', '--', p)
            dest = os.path.join(ROOT, *p.split('/'))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, 'wb') as fh:
                fh.write(index_blob(p))
        flags = tracked_flags()
        fail, lines = check_state(data, flags)
        if fail:
            for line in lines:
                print(line)
            print('CASE-COLLISION: BROKEN')
            return 1
        for item in data['file_items']:
            print(f"[OK]   {item['canonical']} restored; variant(s) skip-worktree: {', '.join(item['variants'])}")
        for dg in data['extra_dir_items']:
            print(f"[OK]   {dg['canonical']}/ normalised; variant dir(s) skip-worktree: {', '.join(dg['variants'])}")
        n = len(data['file_items']) + len(data['extra_dir_items'])
        print('--- 已修复（git 树未改动，只修磁盘与 index 标志）---')
        print(f'CASE-COLLISION: OK ({n} pair{"s" if n != 1 else ""} clean)')
        return 0
    except Exception as exc:
        print(f'[ERROR] {exc}')
        print('CASE-COLLISION: BROKEN')
        return 1


sys.exit(main())
PY
