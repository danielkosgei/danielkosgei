#!/usr/bin/env python3
"""Add a Gruvbox Dark Hard rounded background to the (transparent) snake SVG."""
import re
import sys

path = sys.argv[1]
svg = open(path).read()
m = re.search(r'viewBox="\s*([-\d.]+)[ ,]+([-\d.]+)[ ,]+([-\d.]+)[ ,]+([-\d.]+)\s*"', svg)
if not m:
    sys.exit("no viewBox found, leaving snake untouched")
x, y, w, h = m.groups()
rect = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#1d2021"/>'
svg = re.sub(r"(<svg\b[^>]*>)", lambda t: t.group(1) + rect, svg, count=1)
open(path, "w").write(svg)
print("background added")
