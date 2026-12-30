#!/usr/bin/env python3
"""apply-taiwan-branch.py — 把 Taiwan branch 声明写进页脚法律主体块 + Contact 页 + Organization JSON-LD

背景（Chief item 73，Alex 2026-12-31 拍板）：桃园办公室（旧站地址
4F., No.86-2, Yiwen First St., Taoyuan Dist., Taoyuan City, Taiwan）= 自营分支，
对外须写明 Taiwan branch。主法律主体仍是 浙江森迈合创医疗科技有限公司 /
Zhejiang Summed Medtech Co., Ltd.，顺序永远是「浙江在前、台湾分支在后」。

做法（幂等，可重复跑）：
  1. 每个 `<div class="footer-legal">`：在主体 `<span>© …</span>` 之后插入一行
     `<span class="footer-branch">…</span>`，语言按页面路径判定（cn/ ru/ 其余 en）。
  2. Contact 页（contact/ cn/contact/ ru/contact/）：浙江地址块之后追加分支块，
     浙江第一顺位、分支第二顺位，并明写「非注册总部」。
  3. Organization JSON-LD：原块尾部插入 `subOrganization`（name + 台湾 PostalAddress
     + addressCountry TW + parentOrganization 指回浙江主体）；主 `address`/`legalName` 一字不动。

不编造：不写台湾登记名、登记号、税号、电话、邮箱（旧站那组字号口径未经 owner 复核）。

用法:
  python3 tools/apply-taiwan-branch.py --dry-run
  python3 tools/apply-taiwan-branch.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEGAL_CN = "浙江森迈合创医疗科技有限公司"
LEGAL_EN = "Zhejiang Summed Medtech Co., Ltd."

TW_STREET = "4F., No. 86-2, Yiwen 1st St., Taoyuan Dist."
TW_CITY = "Taoyuan City"
BRANCH_NAME = "Summed Medtech Taiwan branch"

TEXT = {
    "en": ('<span class="footer-branch">Taiwan branch · ' + TW_STREET + ', ' + TW_CITY
           + ', Taiwan · branch, not the registered head office; parent: ' + LEGAL_EN
           + "</span>"),
    "cn": ('<span class="footer-branch">台湾分公司（桃园）· 桃园市桃园区艺文一街86-2号4楼（'
           + LEGAL_CN + "分支，非注册总部）</span>"),
    "ru": ('<span class="footer-branch">Филиал на Тайване · ' + TW_STREET + ', ' + TW_CITY
           + ', Taiwan · филиал, не головной офис; головная организация: ' + LEGAL_EN
           + "</span>"),
}

BRANCH_MARK = 'class="footer-branch"'
PRODUCTS_RE = re.compile(r"<(div|p)[^>]*class=\"[^\"]*footer-legal[^\"]*\"[^>]*>(.*?)</\1>", re.S)
LD_RE = re.compile(r'(<script type="application/ld\+json">\s*)(.*?)(\s*</script>)', re.S)

# 文本里不出现花括号，避免 format 转义问题；组装时再拼。
SUB_BLOCK_LINES = [
    ',',
    '  "subOrganization": {',
    '    "TAG": "Organization",',
    '    "name": "NAME",',
    '    "address": {',
    '      "TAG": "PostalAddress",',
    '      "streetAddress": "STREET",',
    '      "addressLocality": "LOCALITY",',
    '      "addressCountry": "TW"',
    '    },',
    '    "parentOrganization": {',
    '      "TAG": "Organization",',
    '      "name": "LEGAL",',
    '      "legalName": "LEGAL"',
    '    }',
    '  }',
]


def sub_block():
    body = "\n".join(SUB_BLOCK_LINES)
    return (body.replace("NAME", BRANCH_NAME).replace("STREET", TW_STREET)
            .replace("LOCALITY", TW_CITY).replace("LEGAL", LEGAL_CN)
            .replace("TAG", "@type"))


def lang_of(rel):
    return "cn" if rel.startswith("cn/") else "ru" if rel.startswith("ru/") else "en"


def html_files():
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("docs/", "plans/", "tools/")):
            continue
        out.append((rel, p))
    return out


def patch_footer(html, lang):
    """在 footer-legal 块内、主体 span 之后插入分支行（浙江主体在前）。"""
    if BRANCH_MARK in html:
        return html, False

    def repl(m):
        block = m.group(0)
        sp = re.search(r"<span>.*?</span>", block, re.S)
        if not sp:
            return block
        return block[:sp.end()] + "\n      " + TEXT[lang] + block[sp.end():]

    new = PRODUCTS_RE.sub(repl, html, count=1)
    return new, new != html


def patch_jsonld(html):
    """给 Organization 块补 subOrganization。

    两种形态都要管（2026-12-31 复审补）：
      ① 顶层 {"@type": "Organization"}（首页 / about 等 39 页）
      ② 产品页的 Organization 嵌在 Product.manufacturer 里（EN/CN/RU 各 5 页，
         2026-12-29 前既有写法）。原实现只看顶层，这 15 页被整块漏掉。
    """
    changed = [False]

    def repl(m):
        raw = m.group(2)
        try:
            blk = json.loads(raw)
        except json.JSONDecodeError:
            return m.group(0)
        if not isinstance(blk, dict):
            return m.group(0)
        if blk.get("@type") == "Organization":
            if blk.get("subOrganization"):
                return m.group(0)
            idx = raw.rfind("}")
        else:
            # 非顶层 Organization（Product.manufacturer 等）：必须插到**那个嵌套
            # 对象自己的**闭合 `}` 之前。原来沿用 raw.rfind("}") 会落到最外层
            # Product 的 `}` 上，把 subOrganization 变成 Product 的兄弟字段 ——
            # JSON 仍然合法，所以 json.loads 校验通不出来，只有逐节点断言能抓。
            idx = _nested_org_close_index(raw, blk)
            if idx is None:
                return m.group(0)
        if idx < 0:
            return m.group(0)
        # 插在原块最后一个 `}` 之前，保留原有排版（不整体重序列化，避免 39 块无意义 diff）
        new_raw = raw[:idx].rstrip() + sub_block() + "\n" + raw[idx:]
        try:
            json.loads(new_raw)
        except json.JSONDecodeError:
            return m.group(0)
        changed[0] = True
        return m.group(1) + new_raw + m.group(3)

    return LD_RE.sub(repl, html), changed[0]


def _find_nested_org(node):
    """在非顶层块里找唯一那个 Organization（通常是 Product.manufacturer）。"""
    found = []

    def walk(n):
        if isinstance(n, dict):
            if n.get("@type") == "Organization":
                found.append(n)
                return
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)

    walk(node)
    # 只处理「恰好一个」的确定形态，多个就跳过交给断言报红，不猜
    return found[0] if len(found) == 1 else None


def _nested_org_close_index(raw, blk):
    """定位嵌套 Organization 对象自身的闭合 `}` 在原文里的下标。

    做法：把原文按 `{`/`}` 扫描成带深度的结构（跳过字符串内的括号），找出
    所有「深度最深的、且解析后是一个 dict 且 @type == Organization」的 span，
    取唯一那个。不重序列化，保留原排版。
    """
    spans = []
    depth = 0
    in_str = False
    esc = False
    stack = []
    for i, c in enumerate(raw):
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == "{":
            stack.append(i)
        elif c == "}":
            if stack:
                spans.append((stack.pop(), i))
    hits = []
    for a, b in spans:
        try:
            obj = json.loads(raw[a:b + 1])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and obj.get("@type") == "Organization":
            hits.append(b)
    # 只处理唯一形态；多个就交给断言报红，不猜
    return hits[0] if len(hits) == 1 else None


# Contact 页：浙江地址块之后追加分支块（浙江=总部第一顺位，台湾=分支第二）
CONTACT_ANCHOR = {
    "contact/index.html": "Zhejiang Province, China</p>",
    "ru/contact/index.html": "Zhejiang Province, China</p>",
    "cn/contact/index.html": "浙江省湖州市安吉县递铺街道阳光大道东段1387号</p>",
}
CONTACT_BLOCK = {
    "contact/index.html": (
        '\n        <p class="mt-24" style="font-size:17px"><strong>Taiwan branch</strong><br>'
        + TW_STREET + ",<br>" + TW_CITY + ", Taiwan<br>"
        "Branch office of " + LEGAL_EN + " — not the registered head office.</p>"),
    "ru/contact/index.html": (
        '\n        <p class="mt-24" style="font-size:17px"><strong>Филиал на Тайване</strong><br>'
        + TW_STREET + ",<br>" + TW_CITY + ", Taiwan<br>"
        "Филиал " + LEGAL_EN + " — не головной офис.</p>"),
    "cn/contact/index.html": (
        '\n        <p class="mt-24" style="font-size:17px"><strong>台湾分公司（桃园）</strong><br>'
        "桃园市桃园区艺文一街86-2号4楼<br>"
        + LEGAL_CN + "分支机构，非注册总部。</p>"),
}


def main():
    dry = "--dry-run" in sys.argv
    n_footer = n_ld = n_contact = 0
    for rel, p in html_files():
        t = p.read_text(encoding="utf-8")
        new, a = patch_footer(t, lang_of(rel))
        new, b = patch_jsonld(new)
        if rel in CONTACT_ANCHOR:
            head = new.split("<footer")[0]
            if "台湾分公司（桃园）</strong>" in head or "Taiwan branch</strong>" in head \
               or "Филиал на Тайване</strong>" in head:
                pass  # 已打过
            elif CONTACT_ANCHOR[rel] in new:
                new = new.replace(CONTACT_ANCHOR[rel],
                                  CONTACT_ANCHOR[rel] + CONTACT_BLOCK[rel], 1)
                n_contact += 1
            else:
                # 2026-12-31 复审 D5a：地址块若被改版（换行/加 class/改标点），
                # 锚点会静默失效、分支块被漏打且无任何提示。这里必须出声。
                print("WARN {}: Contact 锚点未命中（{}），分支块未写入".format(
                    rel, CONTACT_ANCHOR[rel][:30]))
        n_footer += a
        n_ld += b
        if not dry and new != t:
            p.write_text(new, encoding="utf-8")
    print("页脚分支行: {} 页 · Organization subOrganization: {} 块 · Contact 页: {} 页{}".format(
        n_footer, n_ld, n_contact, " (dry-run)" if dry else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
