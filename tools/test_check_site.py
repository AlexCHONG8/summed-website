#!/usr/bin/env python3
"""Tests for tools/check_site.py — run from repo root: python3 tools/test_check_site.py"""
import ast
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def checker_forbidden():
    tree = ast.parse((REPO / 'tools/check_site.py').read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', '') == 'FORBIDDEN' for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError('FORBIDDEN list not found in check_site.py')


class TestChecker(unittest.TestCase):
    def run_checker(self, page):
        r = subprocess.run(
            [sys.executable, 'tools/check_site.py', page],
            capture_output=True, text=True, timeout=180, cwd=REPO,
        )
        return r.returncode, r.stdout

    def test_good_page_passes(self):
        code, out = self.run_checker('tools/fixtures/good.html')
        self.assertEqual(code, 0, f"exit {code}\n{out}")
        self.assertIn('ALL PASS', out)

    def test_horizontal_overflow_fails(self):
        code, out = self.run_checker('tools/fixtures/bad_overflow.html')
        self.assertEqual(code, 1, f"exit {code}\n{out}")
        self.assertIn('H-OVERFLOW', out)

    def test_no_forbidden_fixture_in_repo(self):
        self.assertFalse((REPO / 'tools/fixtures/bad_content.html').exists(),
                         'forbidden-term fixture must not live in the published repo')

    def test_forbidden_content_fails(self):
        forbidden = checker_forbidden()
        # Build the sample in a system temp dir from the checker's own list,
        # so no forbidden-term page is ever published from this repository.
        body = ' '.join(['Sample page content for the policy test.'] * 12)
        html = (
            '<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Dynamic policy fixture</title></head><body><main>'
            '<h1>Dynamic policy fixture</h1>'
            f'<p>{forbidden[0]}</p>'
            f'<p>{forbidden[-1]}</p>'
            f'<p>{body}</p>'
            '</main></body></html>'
        )
        with tempfile.TemporaryDirectory() as td:
            page = Path(td) / 'bad_content.html'
            page.write_text(html, encoding='utf-8')
            code, out = self.run_checker(str(page))
        self.assertEqual(code, 1, f"exit {code}\n{out}")
        self.assertIn('CONTENT-POLICY', out)
        self.assertIn(f'forbidden term: {forbidden[0]}', out)
        self.assertIn(f'forbidden term: {forbidden[-1]}', out)

    def test_broken_image_fails(self):
        code, out = self.run_checker('tools/fixtures/bad_img.html')
        self.assertEqual(code, 1, f"exit {code}\n{out}")
        self.assertIn('IMG', out)


if __name__ == '__main__':
    unittest.main()
