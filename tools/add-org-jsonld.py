#!/usr/bin/env python3
"""
add-org-jsonld.py — 给每个「可索引内容页」补 Organization JSON-LD 实体块

背景（2026-12-29）：全站只有 18 页（首页 + 5 个产品页 × EN/CN/RU）带 Organization
JSON-LD；about / capabilities / contact / news / products 总览 / 404 之外的 21 页
Answer Hub 全都没有。AI 引擎从任意 URL 落地时读不到 legalName → 实体消歧断链。
GEO 的基本盘是「从任何一�� URL 都能把这一页绑回 Summed Medtech 这个法律主体」。

做法：复制首页那份 Organization 块（schema 完全一致，只换页内上下文不变的 url），
插到 </head> 前。幂等：已有 Organization 的页跳过。

不碰：
  - redirect stub（144 个）—— 0s meta-refresh 跳转页，页脚已有法律主体全称 + ICP 锚点
  - 404 页 —— noindex，不该背实体标记
  - docs/ plans/ tools/

用法:
  python3 tools/add-org-jsonld.py            # 写入
  python3 tools/add-org-jsonld.py --dry-run   # 只报不改
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "https://www.summed-medtech.com"
LEGAL_CN = "浙江森迈合创医疗科技有限公司"

ORG_BLOCK = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "Summed Medtech",
    "legalName": LEGAL_CN,
    "alternateName": LEGAL_CN,
    "url": DOMAIN + "/",
    "logo": DOMAIN + "/assets/img/summed-logo.png",
    "email": "bd@summed-medtech.com",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "No. 1387, East Section of Sunshine Avenue, Dipu Street, Building 1, Room 201",
        "addressLocality": "Anji County, Huzhou City",
        "addressRegion": "Zhejiang",
        "addressCountry": "CN",
    },
    "contactPoint": {
        "@type": "ContactPoint",
        "contactType": "sales",
        "email": "bd@summed-medtech.com",
        "availableLanguage": ["en", "zh-CN", "ru"],
    },
}

LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def is_404_page(rel):
    return Path(rel).name == "404.html"


def stub_paths():
    """redirect stub 清单（与 redirect-checks 同口径，读 manifest）"""
    mf = ROOT / "docs/geo/redirect-manifest.txt"
    if not mf.exists():
        return set()
    out = set()
    for line in mf.read_text(encoding="utf-8").splitlines():
        rel = line.strip()
        if not rel:
            continue
        rel = rel.lstrip("./")
        if rel.endswith("/"):
            rel += "index.html"
        out.add(rel)
    return out


def has_organization(text):
    """JSON-LD 树里任意深度出现 Organization 就算有实体锚点。

    产品页把 Organization 嵌在 Product.manufacturer 里（2026-12-29 前既有写法），
    那同样是有效实体锚点，不重复塞顶层块。"""
    def walk(node):
        if isinstance(node, dict):
            if node.get("@type") == "Organization":
                return True
            return any(walk(v) for v in node.values())
        if isinstance(node, list):
            return any(walk(v) for v in node)
        return False

    for m in LD_RE.finditer(text):
        raw = m.group(1).strip()
        try:
            data = json.loads(raw)
        except Exception:
            continue
        if walk(data):
            return True
    return False


def targets():
    stubs = stub_paths()
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("docs/", "plans/", "tools/")) or ".git" in rel:
            continue
        if rel in stubs or is_404_page(rel):
            continue
        out.append((rel, p))
    return out


def inject(text):
    block = (
        '<script type="application/ld+json">\n'
        + json.dumps(ORG_BLOCK, ensure_ascii=False, indent=2)
        + "\n</script>\n"
    )
    idx = text.rfind("</head>")
    if idx == -1:
        raise SystemExit("add-org-jsonld: no </head> found")
    return text[:idx] + block + text[idx:]


def main():
    dry = "--dry-run" in sys.argv
    changed, skipped = [], []
    for rel, p in targets():
        t = p.read_text(encoding="utf-8", errors="replace")
        if has_organization(t):
            skipped.append(rel)
            continue
        if dry:
            changed.append(rel)
            continue
        p.write_text(inject(t), encoding="utf-8")
        changed.append(rel)
    mode = "DRY-RUN" if dry else "WRITE"
    print("mode: {}".format(mode))
    print("changed {} file(s):".format(len(changed)))
    for rel in changed:
        print("  + {}".format(rel))
    print("skipped (already has Organization): {}".format(len(skipped)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
