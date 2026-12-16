#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""推送前体检：检测清渊文档中的固定字符替换错字。
依据：2026-10-24 连续三轮出现 薇→藄、悖→帚 的等长固定替换，
证明漂移不是随机噪声，是可复现的固定偏差。可复现即可机制化。
用法：python3 工具/push_guard.py 文件1 [文件2 ...]  —— 有命中返回 1，干净返回 0
"""
import sys

# 已知固定错字对：(错, 对, 说明)
RE_BAD = [(r'周文([2-9][0-9])：', None, '周文0\\1：')]  # 前导零丢失
BAD = [
    ("藄", "薇", "希薇被写成希藄"),
    ("帚", "悖", "悖论被写成帚论"),
    ("郷", "（", "左括号被写成郷"),
    ("藄", "薇", "重复守卫(占位，防表被误删)"),
]

def scan(path):
    try:
        s = open(path, encoding="utf-8").read()
    except Exception as e:
        print(f"[UNAVAILABLE] {path}: {e}")
        return None
    hits = []
    import re as _re
    for pat, _x, hint in RE_BAD:
        for ln, line in enumerate(s.splitlines(), 1):
            for m in _re.finditer(pat, line):
                hits.append((ln, m.group(0), hint, "前导零丢失", line.strip()[:60]))
    for bad, good, note in BAD:
        if bad in s:
            for ln, line in enumerate(s.splitlines(), 1):
                if bad in line:
                    hits.append((ln, bad, good, note, line.strip()[:60]))
    return hits

def main(paths):
    total = 0
    for p in paths:
        hits = scan(p)
        if hits is None:
            total += 1
            continue
        for ln, bad, good, note, ctx in hits:
            print(f"[FAIL] {p}:{ln} 「{bad}」应为「{good}」（{note}） → {ctx}")
            total += 1
        if not hits:
            print(f"[OK] {p}")
    return 1 if total else 0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1:]))
