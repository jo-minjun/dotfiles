#!/usr/bin/env python3
"""두 색의 WCAG 대비 값을 출력한다. 사용: contrast.py '#글자색' '#바탕색' [...쌍 반복]"""
import sys


def luminance(hex_color):
    h = hex_color.lstrip("#")
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(fg, bg):
    hi, lo = sorted([luminance(fg), luminance(bg)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or len(args) % 2:
        sys.exit("사용: contrast.py '#글자색' '#바탕색' [...쌍 반복]")
    for fg, bg in zip(args[::2], args[1::2]):
        print(f"{fg} on {bg}: {contrast(fg, bg):.2f}")
