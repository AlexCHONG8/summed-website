#!/usr/bin/env python3
"""Regression tests for tools/fix-case-collision.sh on a throwaway git repo.

Run from repo root: python3 tools/test_fix_case_collision.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / 'tools/fix-case-collision.sh'


def git(root, *args, input_text=None, check=True):
    return subprocess.run(
        ['git', '-C', str(root), *args],
        input=input_text, text=True, capture_output=True, check=check,
    )


def add_tracked(root, rel, content, blob_only=False):
    """Write a working-tree file (unless blob_only) and put content in the index."""
    if not blob_only:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        git(root, 'add', '--', rel)
        return
    blob = subprocess.run(
        ['git', '-C', str(root), 'hash-object', '-w', '--stdin'],
        input=content, text=True, capture_output=True, check=True,
    ).stdout.strip()
    git(root, 'update-index', '--add', '--cacheinfo', f'100644,{blob},{rel}')


def init_repo(root):
    git(root, 'init', '-q')
    git(root, 'config', 'user.email', 'test@example.com')
    git(root, 'config', 'user.name', 'Case Test')
    (root / 'tools').mkdir()
    shutil.copy2(SCRIPT, root / 'tools/fix-case-collision.sh')


def commit(root):
    git(root, 'commit', '-q', '-m', 'fixture')


def actual_dir_casing(root, rel_dir):
    """Return the actual on-disk spelling of a directory path, or None."""
    cur = root
    parts = []
    for part in rel_dir.split('/'):
        entries = [e for e in os.listdir(cur)
                   if os.path.isdir(os.path.join(cur, e)) and e.lower() == part.lower()]
        if not entries:
            return None
        actual = sorted(entries)[0]
        parts.append(actual)
        cur = os.path.join(cur, actual)
    return '/'.join(parts)


def make_contact_repo(root):
    """Three Contact/ vs contact/ pairs with stubs in the git tree."""
    init_repo(root)
    for prefix in ('', 'cn/', 'ru/'):
        add_tracked(root, f'{prefix}contact/index.html',
                    f'<title>Real {prefix}contact</title>\n<p>real</p>\n')
        add_tracked(root, f'{prefix}Contact/index.html',
                    f'<title>Stub {prefix}contact</title>\n<p>stub</p>\n', blob_only=True)
    commit(root)
    # Start from the healthy index state then break disk casing/content.
    for prefix in ('', 'cn/', 'ru/'):
        git(root, 'update-index', '--skip-worktree', f'{prefix}Contact/index.html')


class TestFixCaseCollision(unittest.TestCase):
    def test_check_detects_directory_casing_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_contact_repo(root)
            # APFS preserves the real bytes but the directory entry became Contact.
            os.rename(root / 'contact', root / 'Contact')
            self.assertEqual(actual_dir_casing(root, 'contact'), 'Contact')
            r = subprocess.run(['bash', 'tools/fix-case-collision.sh', '--check'],
                               cwd=root, text=True, capture_output=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn('directory casing', r.stdout)

    def test_fix_normalizes_dirs_restores_canonical_and_flags_variants(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_contact_repo(root)
            # Simulate an APFS checkout: uppercase dir holds the stub over the real page.
            for prefix in ('', 'cn/', 'ru/'):
                os.rename(root / f'{prefix}contact', root / f'{prefix}Contact')
                (root / f'{prefix}Contact/index.html').write_text(
                    f'<title>Stub {prefix}contact</title>\n<p>stub</p>\n', encoding='utf-8')
            r = subprocess.run(['bash', 'tools/fix-case-collision.sh'],
                               cwd=root, text=True, capture_output=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            chk = subprocess.run(['bash', 'tools/fix-case-collision.sh', '--check'],
                                 cwd=root, text=True, capture_output=True)
            self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
            self.assertIn('CASE-COLLISION: OK', chk.stdout)
            flags = git(root, 'ls-files', '-v').stdout.splitlines()
            for prefix in ('', 'cn/', 'ru/'):
                self.assertIn(f'S {prefix}Contact/index.html', flags)
                self.assertEqual(actual_dir_casing(root, f'{prefix}contact'), f'{prefix}contact')
                got = (root / f'{prefix}contact/index.html').read_text(encoding='utf-8')
                self.assertEqual(got, f'<title>Real {prefix}contact</title>\n<p>real</p>\n')

    def test_auto_discovers_collision_outside_hardcoded_pairs(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            init_repo(root)
            # A directory-only coercion with different filenames: Docs/note.html vs docs/other.html.
            add_tracked(root, 'docs/other.html', '<title>Real other</title>\n')
            # APFS normalises git add's on-disk casing, so add the variant path
            # directly to the index to model a Linux-authored git tree.
            add_tracked(root, 'Docs/note.html', '<title>Variant note</title>\n', blob_only=True)
            commit(root)
            # Put the directory on disk under the non-canonical spelling.
            os.rename(root / 'docs', root / 'Docs')
            r = subprocess.run(['bash', 'tools/fix-case-collision.sh', '--check'],
                               cwd=root, text=True, capture_output=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn('Docs', r.stdout)
            fix = subprocess.run(['bash', 'tools/fix-case-collision.sh'],
                                 cwd=root, text=True, capture_output=True)
            self.assertEqual(fix.returncode, 0, fix.stdout + fix.stderr)
            chk = subprocess.run(['bash', 'tools/fix-case-collision.sh', '--check'],
                                 cwd=root, text=True, capture_output=True)
            self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
            self.assertEqual(actual_dir_casing(root, 'docs'), 'docs')
            flags = git(root, 'ls-files', '-v').stdout.splitlines()
            self.assertIn('S Docs/note.html', flags)


if __name__ == '__main__':
    unittest.main(verbosity=2)
