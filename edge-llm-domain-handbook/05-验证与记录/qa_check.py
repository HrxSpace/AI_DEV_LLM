#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""手册全库自检：内部链接、代码围栏、占位符、关键数字/许可口径、文档统计。

运行：python 05-验证与记录/qa_check.py > 05-验证与记录/qa-report.txt
"""
from __future__ import annotations

import glob
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = sorted(glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True))

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
STALE_PATTERNS = [
    (r"0\.05\s*/\s*0\.24|0\.05 美元/百万输入|0\.05/0\.24", "疑似旧 DeepSeek API 价格（应为 0.30/1.20 峰值）"),
    (r"Qwen2\.5-Omni[^\n]{0,40}(?<!7B 的 )apache-2\.0|Qwen2\.5-Omni[^\n]{0,20}Apache-2\.0", "Qwen2.5-Omni 许可可能误写为 Apache-2.0（3B 应为 qwen-research）"),
    (r"10[–-]12 tok/s", "Jetson Orin Nano 旧速度口径（建议 10–16 并注明条件）"),
    (r"Qwen3\.5-35B-A3B[^\n]{0,80}40\s*KiB", "Qwen3.5-35B-A3B KV 可能误写 40KiB（应为约 20KiB）"),
]
PLACEHOLDER_PATTERNS = [r"TODO", r"TBD", r"待补充", r"lorem ipsum"]


def main() -> int:
    problems = []
    warnings = []
    total_links = 0
    internal = 0
    missing = []
    fence_issues = []
    stale_hits = []
    placeholder_hits = []
    total_chars = 0
    total_han = 0
    for path in MD:
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        is_snapshot = rel.startswith("06-来源存档/snapshots/")
        is_verification = rel.startswith("05-验证与记录/")
        text = open(path, encoding="utf-8", errors="ignore").read()
        total_chars += len(text)
        total_han += len(re.findall(r"[\u4e00-\u9fff]", text))
        # 代码围栏配对
        if (not is_snapshot) and text.count("```") % 2 != 0:
            fence_issues.append(rel)
        # 链接
        in_fence = False
        for line_no, line in enumerate(text.splitlines(), 1):
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for m in LINK_RE.finditer(line):
                target = m.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    total_links += 1
                    continue
                # 跳过模板占位/通配
                if is_snapshot or any(x in target for x in ("{", "}", "<", ">", "*", "[", "URL")):
                    continue
                internal += 1
                target_path = target.split("#")[0]
                if not target_path:
                    continue
                full = os.path.normpath(os.path.join(os.path.dirname(path), target_path))
                if not os.path.exists(full):
                    missing.append((rel, line_no, target))
            for pat, msg in STALE_PATTERNS:
                if is_snapshot or is_verification:
                    continue
                if "qwen-research" in line or "研究许可" in line or "非商用" in line or "20KiB" in line or "20 KiB" in line or "更正" in line:
                    continue
                if "Qwen2.5-Omni" in line and "7B" in line and "3B" not in line:
                    continue
                if re.search(pat, line, re.I):
                    stale_hits.append((rel, line_no, msg, line.strip()[:160]))
            for pat in PLACEHOLDER_PATTERNS:
                if is_snapshot or is_verification or rel.endswith("sources-ops.md"):
                    continue
                if re.search(pat, line, re.I):
                    placeholder_hits.append((rel, line_no, line.strip()[:140]))
    print("== 文档统计 ==")
    print(f"Markdown 文件数：{len(MD)}")
    print(f"总字符：{total_chars:,}；汉字：{total_han:,}")
    print(f"链接总数：{total_links}；内部相对链接：{internal}")
    print("\n== 代码围栏异常 ==")
    print(fence_issues or "无")
    print("\n== 内部链接缺失 ==")
    if missing:
        for rel, ln, target in missing:
            print(f"{rel}:{ln} -> {target}")
    else:
        print("无")
    print("\n== 过时/冲突口径命中 ==")
    if stale_hits:
        for rel, ln, msg, line in stale_hits:
            print(f"{rel}:{ln} [{msg}] {line}")
    else:
        print("无")
    print("\n== 占位符/TODO 命中 ==")
    if placeholder_hits:
        for rel, ln, line in placeholder_hits:
            print(f"{rel}:{ln} {line}")
    else:
        print("无")
    print("\n== 结论 ==")
    ok = not (fence_issues or missing or stale_hits)
    print("PASS" if ok else "CHECK NEEDED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
