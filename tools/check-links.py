#!/usr/bin/env python3
"""Check local href/src targets across all site HTML files.

Usage: python3 tools/check-links.py [repo_root]

Excludes tools/fixtures (intentionally broken test fixture), .git and *.bak files.
Prints a one-line summary: files=<n> checked=<n> broken=<n>
"""
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
htmls = sorted(
    p
    for p in root.rglob("*.html")
    if "tools/fixtures" not in p.as_posix()
    and ".git" not in p.parts
    and ".bak" not in p.name
)
skip_re = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//|#)")
attr_re = re.compile(r'\b(?:href|src)\s*=\s*"([^"]*)"', re.I)
checked = 0
broken = []
for p in htmls:
    txt = p.read_text(errors="replace")
    for m in attr_re.finditer(txt):
        raw = m.group(1).strip()
        if not raw or skip_re.match(raw):
            continue
        u = urlsplit(raw)
        path = unquote(u.path)
        if not path:
            continue
        checked += 1
        target = root / path.lstrip("/") if path.startswith("/") else p.parent / path
        try:
            target = Path(os.path.normpath(target))
        except Exception:
            pass
        cands = [target]
        if str(target).endswith("/"):
            cands = [target / "index.html"]
        elif not target.suffix:
            cands = [target, target.with_suffix(".html"), target / "index.html"]
        if not any(c.exists() for c in cands):
            broken.append(f"{p.relative_to(root)} -> {raw}")
print(f"files={len(htmls)} checked={checked} broken={len(broken)}")
for b in broken[:20]:
    print("BROKEN", b)
