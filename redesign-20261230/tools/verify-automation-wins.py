#!/usr/bin/env python3
"""verify-automation-wins.py — automation-wins-onepager-cai-20261231 验收闸
RED 先行：HTML 未实现时本脚本必须 FAIL；实现后必须全 PASS。
用法: python3 tools/verify-automation-wins.py [HTML路径] [--evidence-out FILE]
"""
import re, sys, os, unicodedata

DEFAULT = os.path.join(os.path.dirname(__file__), "..", "automation-wins-onepager-cai-20261231.html")

def norm(s):
    return unicodedata.normalize("NFKC", s)

def main():
    args = sys.argv[1:]
    out = None
    if "--evidence-out" in args:
        i = args.index("--evidence-out"); out = args[i+1]
        args = args[:i] + args[i+2:]
    path = args[0] if args else DEFAULT
    checks = []
    def chk(name, cond, detail=""):
        checks.append((bool(cond), name, detail))

    exists = os.path.isfile(path)
    chk("HTML 文件存在", exists, path)
    html = ""
    if exists:
        with open(path, encoding="utf-8") as f:
            html = f.read()
    h = norm(html)

    # —— 零外链 / 零依赖
    chk("零外链 (http/https 引用=0)", not re.search(r'(src|href)\s*=\s*["\']https?://', h), "grep 外链")
    chk("零 @import 字体/样式", "@import" not in h)

    # —— Creative Voltage 风格标记（≠ Swiss Modern）
    chk("Creative Voltage: 电蓝 #0066ff", h.lower().count("0066ff") >= 1)
    chk("Creative Voltage: 荧光黄 #d4ff00", h.lower().count("d4ff00") >= 1)
    chk("Creative Voltage: 暗黑 #1a1a2e", h.lower().count("1a1a2e") >= 1)
    chk("非上一页风格: Swiss Modern 橙 #ff4d00 不出现", "ff4d00" not in h.lower())

    # —— 老花大字（deck-qa-alex）
    m22 = re.search(r'--fs-body\s*:\s*(\d+)px', h) or re.search(r'font-size\s*:\s*(\d+)px\s*;?\s*/\*\s*body', h)
    chk("正文≥22px (--fs-body 声明)", bool(m22 and int(m22.group(1)) >= 22), m22.group(0) if m22 else "未找到 --fs-body")
    m52 = re.search(r'--fs-title\s*:\s*(\d+)px', h)
    chk("页标题≥52px (--fs-title 声明)", bool(m52 and int(m52.group(1)) >= 52), m52.group(0) if m52 else "未找到 --fs-title")

    # —— 内容要件（受众=不懂 AI 的蔡总）
    for kw, name in [
        ("数字员工", "白话解释「数字员工」在位"),
        ("名片", "成果块1: CRM 名片"),
        ("400", "名片量级数字 400-500"),
        ("500", "名片量级数字 400-500 (上界)"),
        ("微信", "成果块2: 微信触达"),
        ("圣诞", "成果块3: 节日邮件(圣诞)"),
        ("新年", "成果块3: 节日邮件(新年)"),
        ("能复制到哪些部门", "Tony 安利块标题在位"),
        ("金句", "转述金句区在位"),
        ("初步", "「初步口径」标注在位"),
        ("Tony Tsai", "抬头: 呈蔡总"),
        ("Alex Chong", "抬头: 汇报人"),
        ("2026-12-31", "日期在位"),
    ]:
        chk(f"内容: {name}", kw in h)

    # —— 3 句可原样转述的金句
    quotes = len(re.findall(r'class="quote', h))
    chk("转述金句 ≥3 句", quotes >= 3, f"class=quote×{quotes}")

    # —— 图形优先（style-router 铁律）
    chk("内联 SVG ≥1 (流程图/图元素)", h.count("<svg") >= 1)
    chk("以前→现在 对比元素", ("以前" in h and "现在" in h))

    # —— 术语与禁写死（红线）
    banned = ["Multtipenn", "Simjject", "eSyrpenX", "Multtijectt"]
    chk("无错拼术语", not any(b in h for b in banned))
    chk("禁写死: DMF 不出现", "DMF" not in h)
    chk("禁写死: 8N 不出现", "8N" not in h)
    chk("禁写死: <10s 不出现", ("<10s" not in h and "＜10s" not in h))

    # —— 单文件 + 打印
    chk("@page A4 landscape 打印声明", bool(re.search(r'@page\s*[^}]*size\s*:\s*A4\s*landscape', h)))
    chk("<title> 正确", "自动化" in h and ("成果" in h or "成绩单" in h))
    chk('lang="zh"', 'lang="zh' in h)

    # —— 舞台防溢出（1280×720 stage + 自适应缩放脚本）
    chk("1280×720 舞台类名 .stage", "stage" in h)
    chk("自适应缩放 JS (resize/zoom/scale)", bool(re.search(r'(resize|zoom|scale)', h)))

    passed = sum(1 for c in checks if c[0]); failed = len(checks) - passed
    lines = [f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" :: {d}" if d and not ok else "") for ok, name, d in checks]
    summary = f"VERIFY: {'PASS' if failed == 0 else 'FAIL'} ({passed} passed, {failed} failed)"
    report = "\n".join(lines + [summary])
    print(report)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(report + "\n")
    sys.exit(0 if failed == 0 else 1)

if __name__ == "__main__":
    main()
